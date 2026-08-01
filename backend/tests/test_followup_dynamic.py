"""Phase 3(꼬리질문 1~3개 동적 생성 + 설정 범위화) 테스트.

- should_continue_followup: min/max 경계와 답변 내용 기반 판단
- select_followup_from_pool: FUQ 체인 조회, 세션 내 재사용 방지, 후보 소진 시 None
- _with_range_defaults: 구버전 config 마이그레이션

test_question_pool.py와 같은 방식(asyncio.run + 인메모리 SQLite)을 쓴다.
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from database import Base
from evaluation.question_service import should_continue_followup
from models.db_model import InterviewSession, QuestionAnswer, QuestionPool
from questions.service import _with_range_defaults, select_followup_from_pool


def _run(coro):
    return asyncio.run(coro)


async def _make_sessionmaker():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    return async_sessionmaker(engine, expire_on_commit=False)


# 15단어 이상 + PSM(문제-해결-성과) 완결 답변 — "더 물을 것 없음" 케이스
COMPLETE_ANSWER = (
    "We faced a serious problem with data quality, so I built a validation "
    "pipeline and used stricter checks, and as a result we improved accuracy "
    "by twenty percent and learned to monitor data early."
)
SHORT_ANSWER = "I used Python."


class TestShouldContinueFollowup:
    def test_below_min_always_continues(self):
        # depth 0 < min 1 → 완결 답변이어도 무조건 계속
        assert should_continue_followup(COMPLETE_ANSWER, depth=0, f_min=1, f_max=3) is True

    def test_at_max_always_stops(self):
        assert should_continue_followup(SHORT_ANSWER, depth=3, f_min=1, f_max=3) is False

    def test_between_short_answer_continues(self):
        assert should_continue_followup(SHORT_ANSWER, depth=1, f_min=1, f_max=3) is True

    def test_between_complete_answer_stops(self):
        assert should_continue_followup(COMPLETE_ANSWER, depth=1, f_min=1, f_max=3) is False

    def test_between_incomplete_long_answer_continues(self):
        # 15단어 이상이지만 PSM 미완결(성과 없음) → 계속
        answer = (
            "I worked on the recommendation system for a long time with many "
            "different teammates across several departments in the company."
        )
        assert should_continue_followup(answer, depth=1, f_min=1, f_max=3) is True

    def test_min_zero_complete_answer_stops_immediately(self):
        assert should_continue_followup(COMPLETE_ANSWER, depth=0, f_min=0, f_max=3) is False


class TestRangeConfigMigration:
    def test_legacy_config_gets_range_defaults(self):
        cfg = _with_range_defaults({"interviewCount": 5, "maxFollowupsPerInterview": 2})
        assert cfg["commonQuestionsMin"] == 5
        assert cfg["commonQuestionsMax"] == 5
        # min 0: 주제 이탈 답변이면 꼬리질문 없이 넘어갈 수 있어야 한다 (관련성 게이트)
        assert cfg["followupsPerQuestionMin"] == 0
        assert cfg["followupsPerQuestionMax"] == 3

    def test_existing_range_values_survive(self):
        cfg = _with_range_defaults({
            "interviewCount": 5,
            "commonQuestionsMin": 3,
            "commonQuestionsMax": 7,
            "followupsPerQuestionMin": 2,
            "followupsPerQuestionMax": 2,
        })
        assert cfg["commonQuestionsMin"] == 3
        assert cfg["commonQuestionsMax"] == 7
        assert cfg["followupsPerQuestionMin"] == 2
        assert cfg["followupsPerQuestionMax"] == 2


def _fuq_row(i: int, root: str) -> dict:
    return dict(
        question_id=f"FUQ-POOL-{root}-{i}",
        category="C01",
        cefr_level="B1",
        layer=3,
        question_text=f"Follow-up {i} for {root}",
        parent_id=root,
    )


class TestSelectFollowupFromPool:
    def test_picks_unused_fuq_and_avoids_reuse(self):
        async def body():
            sm = await _make_sessionmaker()
            root = "Q-POOL-C01-B1-0001-V1"
            async with sm() as db:
                db.add(InterviewSession(id=1))
                for i in range(1, 4):
                    db.add(QuestionPool(**_fuq_row(i, root)))
                await db.commit()

                picked_ids = set()
                # 3개 전부 소진될 때까지 뽑으면 중복이 없어야 한다
                for _ in range(3):
                    pick = await select_followup_from_pool(db, 1, root)
                    assert pick is not None
                    assert pick["question_id"] not in picked_ids
                    picked_ids.add(pick["question_id"])
                    db.add(QuestionAnswer(
                        session_id=1, question_index=0, question_text=pick["question_text"],
                        is_followup=True, question_id=pick["question_id"], parent_question_id=root,
                    ))
                    await db.commit()

                # 소진 후에는 None → 호출부가 규칙/LLM 생성으로 폴백
                assert await select_followup_from_pool(db, 1, root) is None
        _run(body())

    def test_returns_none_without_root_or_candidates(self):
        async def body():
            sm = await _make_sessionmaker()
            async with sm() as db:
                assert await select_followup_from_pool(db, 1, None) is None
                assert await select_followup_from_pool(db, 1, "Q-POOL-NOPE") is None
        _run(body())

    def test_parent_chain_recorded_for_deep_followups(self):
        """꼬리질문 2~3개가 이어져도 전부 같은 root parent로 기록되는지 (민재 스키마 정합)."""
        async def body():
            sm = await _make_sessionmaker()
            root = "Q-POOL-C01-B1-0002-V1"
            async with sm() as db:
                db.add(InterviewSession(id=1))
                for i in range(1, 6):
                    db.add(QuestionPool(**_fuq_row(i, root)))
                await db.commit()

                for depth in range(3):
                    pick = await select_followup_from_pool(db, 1, root)
                    assert pick is not None
                    db.add(QuestionAnswer(
                        session_id=1, question_index=depth, question_text=pick["question_text"],
                        is_followup=True, question_id=pick["question_id"], parent_question_id=root,
                    ))
                    await db.commit()

                from sqlalchemy import select as sa_select
                rows = (await db.execute(
                    sa_select(QuestionAnswer).where(QuestionAnswer.session_id == 1)
                )).scalars().all()
                assert len(rows) == 3
                assert all(r.parent_question_id == root for r in rows)
                assert all(r.is_followup for r in rows)
        _run(body())


class TestScoringFairness:
    """Phase 1 채점 공정성 — 영어 비율/실측 보간 곡선."""

    def test_english_ratio(self):
        from evaluation.evaluate_service import _english_ratio_of
        assert _english_ratio_of("I built a pipeline") == 1.0
        assert _english_ratio_of("안녕하세요 반갑습니다") == 0.0
        mixed = _english_ratio_of("I built 파이프라인 and 검증 로직 quickly")
        assert 0.4 < mixed < 0.8

    def test_speech_rate_curve_peaks_at_normal_pace(self):
        from evaluation.evaluate_service import SPEECH_RATE_POINTS
        from evaluation import scoring_rules
        assert scoring_rules._interpolate(130, SPEECH_RATE_POINTS) == 100
        assert scoring_rules._interpolate(40, SPEECH_RATE_POINTS) == 20
        # 과속도 감점된다
        assert scoring_rules._interpolate(220, SPEECH_RATE_POINTS) < 60

    def test_pronunciation_curve(self):
        from evaluation.evaluate_service import PRONUNCIATION_POINTS
        from evaluation import scoring_rules
        assert scoring_rules._interpolate(-0.1, PRONUNCIATION_POINTS) == 100
        assert scoring_rules._interpolate(-1.5, PRONUNCIATION_POINTS) == 20

    def test_passing_score_default_raised(self):
        from questions.service import _with_range_defaults
        cfg = _with_range_defaults({"interviewCount": 3})
        assert cfg["passingScore"] >= 51
