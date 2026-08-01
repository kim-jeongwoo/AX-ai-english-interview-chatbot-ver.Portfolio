"""
Phase 1(질문 pool SQLite 적재 + 세션 내 반복방지 선택) 테스트.

pytest-asyncio가 설치되어 있지 않아, 각 테스트는 동기 함수 안에서 asyncio.run()으로
비동기 본문을 실행한다. 실제 interview.db 파일을 건드리지 않도록 매 테스트마다
독립된 인메모리 SQLite 엔진을 새로 만든다.

실행: backend/ 디렉토리에서 `pytest tests/` 또는 `python -m pytest tests/`
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from database import Base
from models.db_model import InterviewConfig, InterviewSession, QuestionAnswer, QuestionPool
from questions.service import INTRO_QUESTIONS, select_pool_question, select_pool_questions_for_session


async def _make_engine_and_sessionmaker():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    return engine, async_sessionmaker(engine, expire_on_commit=False)


def _pool_row(i: int, category: str = "C04", level: str = "A2") -> dict:
    return dict(
        question_id=f"Q-POOL-{category}-{level}-{i:04d}",
        category=category,
        cefr_level=level,
        layer=1,
        question_text=f"Sample question {i} for {category}/{level}",
        axis_a_name="industry",
        axis_a_value=f"industry_{i}",
        axis_b_name="impact_factor",
        axis_b_value=f"impact_{i}",
        topic_id=f"{category}-Q01-industry_{i}-impact_{i}",
    )


def _run(coro):
    return asyncio.run(coro)


class TestSelectPoolQuestion:
    def test_returns_none_when_pool_empty_for_combo(self):
        async def body():
            engine, Session = await _make_engine_and_sessionmaker()
            async with Session() as db:
                result = await select_pool_question(db, session_id=1, category="C04", cefr_level="A2")
                assert result is None
            await engine.dispose()

        _run(body())

    def test_returns_a_question_with_expected_fields(self):
        async def body():
            engine, Session = await _make_engine_and_sessionmaker()
            async with Session() as db:
                db.add(QuestionPool(**_pool_row(1)))
                await db.commit()

                result = await select_pool_question(db, session_id=1, category="C04", cefr_level="A2")
                assert result is not None
                assert result["question_id"] == "Q-POOL-C04-A2-0001"
                assert result["axis_a_value"] == "industry_1"
                assert result["axis_b_value"] == "impact_1"
                assert result["question_text"]
            await engine.dispose()

        _run(body())

    def test_no_repeat_within_session_across_20_calls(self):
        """세션 내에서 20번 연속 호출해도 question_id가 겹치지 않아야 한다."""
        async def body():
            engine, Session = await _make_engine_and_sessionmaker()
            async with Session() as db:
                for i in range(1, 31):  # pool 30개, 20개만 뽑는다
                    db.add(QuestionPool(**_pool_row(i)))
                session = InterviewSession(status="pending")
                db.add(session)
                await db.commit()
                await db.refresh(session)

                drawn = []
                for idx in range(20):
                    result = await select_pool_question(db, session.id, "C04", "A2")
                    assert result is not None, f"{idx}번째 호출에서 pool이 고갈됨"
                    drawn.append(result["question_id"])
                    # 실제 흐름 흉내: 뽑은 문항을 저장해야 다음 호출에서 제외된다
                    db.add(QuestionAnswer(
                        session_id=session.id, question_index=idx,
                        question_text=result["question_text"],
                        question_id=result["question_id"], topic_id=result["topic_id"],
                    ))
                    await db.commit()

                assert len(drawn) == len(set(drawn)), "세션 내에서 question_id가 중복됨"
            await engine.dispose()

        _run(body())

    def test_pool_exhausted_within_session_returns_none(self):
        async def body():
            engine, Session = await _make_engine_and_sessionmaker()
            async with Session() as db:
                for i in range(1, 6):  # pool 5개
                    db.add(QuestionPool(**_pool_row(i)))
                session = InterviewSession(status="pending")
                db.add(session)
                await db.commit()
                await db.refresh(session)

                for idx in range(5):
                    result = await select_pool_question(db, session.id, "C04", "A2")
                    assert result is not None
                    db.add(QuestionAnswer(
                        session_id=session.id, question_index=idx,
                        question_text=result["question_text"], question_id=result["question_id"],
                    ))
                    await db.commit()

                sixth = await select_pool_question(db, session.id, "C04", "A2")
                assert sixth is None
            await engine.dispose()

        _run(body())

    def test_usage_in_one_category_does_not_affect_another(self):
        async def body():
            engine, Session = await _make_engine_and_sessionmaker()
            async with Session() as db:
                db.add(QuestionPool(**_pool_row(1, category="C04", level="A2")))
                db.add(QuestionPool(**_pool_row(1, category="C05", level="A2")))
                session = InterviewSession(status="pending")
                db.add(session)
                await db.commit()
                await db.refresh(session)

                r1 = await select_pool_question(db, session.id, "C04", "A2")
                db.add(QuestionAnswer(
                    session_id=session.id, question_index=0,
                    question_text=r1["question_text"], question_id=r1["question_id"],
                ))
                await db.commit()

                r2 = await select_pool_question(db, session.id, "C05", "A2")
                assert r2 is not None, "다른 카테고리는 세션 내 사용 이력과 무관하게 뽑혀야 함"
            await engine.dispose()

        _run(body())

    def test_different_session_ids_do_not_share_usage_history(self):
        async def body():
            engine, Session = await _make_engine_and_sessionmaker()
            async with Session() as db:
                db.add(QuestionPool(**_pool_row(1)))
                s1 = InterviewSession(status="pending")
                s2 = InterviewSession(status="pending")
                db.add(s1)
                db.add(s2)
                await db.commit()
                await db.refresh(s1)
                await db.refresh(s2)

                r1 = await select_pool_question(db, s1.id, "C04", "A2")
                db.add(QuestionAnswer(
                    session_id=s1.id, question_index=0,
                    question_text=r1["question_text"], question_id=r1["question_id"],
                ))
                await db.commit()

                # 다른 세션(s2)은 s1의 사용 이력과 무관하게 같은 문항을 뽑을 수 있어야 한다
                r2 = await select_pool_question(db, s2.id, "C04", "A2")
                assert r2 is not None
                assert r2["question_id"] == r1["question_id"]
            await engine.dispose()

        _run(body())


def _seed_full_pool(db, categories=("C02", "C01", "C05", "C03"), levels=("A2", "B1", "B2", "C1")):
    """_balanced_category_order()가 요구하는 카테고리들에 레벨별로 pool row를 채워 넣는다.
    layer!=3 필터를 확인할 수 있도록 layer=1(정상)과 layer=3(제외 대상) 둘 다 넣는다."""
    seq = 0
    for category in categories:
        for level in levels:
            seq += 1
            db.add(QuestionPool(**_pool_row(seq, category=category, level=level)))
            # 같은 조합에 layer=3(꼬리질문) row도 하나 끼워 넣어 제외되는지 검증
            fuq_row = _pool_row(seq, category=category, level=level)
            fuq_row["question_id"] = f"FUQ-POOL-{fuq_row['question_id']}-1"
            fuq_row["layer"] = 3
            db.add(QuestionPool(**fuq_row))


class TestSelectPoolQuestionsForSession:
    def test_first_slot_is_always_intro_question(self):
        async def body():
            engine, Session = await _make_engine_and_sessionmaker()
            async with Session() as db:
                _seed_full_pool(db)
                session = InterviewSession(status="pending")
                db.add(session)
                await db.commit()
                await db.refresh(session)

                questions = await select_pool_questions_for_session(db, session.id, count=3)
                assert questions[0]["question_id"] == INTRO_QUESTIONS[0]["id"]
                assert questions[0]["category"] == "C00"
                assert "{role}" not in questions[0]["questionEN"]
                assert len(questions) == 3
            await engine.dispose()

        _run(body())

    def test_intro_question_recorded_in_questions_answers(self):
        async def body():
            engine, Session = await _make_engine_and_sessionmaker()
            async with Session() as db:
                _seed_full_pool(db)
                session = InterviewSession(status="pending")
                db.add(session)
                await db.commit()
                await db.refresh(session)

                await select_pool_questions_for_session(db, session.id, count=3)

                result = await db.execute(
                    select(QuestionAnswer).where(
                        QuestionAnswer.session_id == session.id,
                        QuestionAnswer.question_id == INTRO_QUESTIONS[0]["id"],
                    )
                )
                qa = result.scalar_one_or_none()
                assert qa is not None
                assert qa.question_index == 0
            await engine.dispose()

        _run(body())

    def test_remaining_slots_are_pool_based_and_exclude_layer3(self):
        async def body():
            engine, Session = await _make_engine_and_sessionmaker()
            async with Session() as db:
                _seed_full_pool(db)
                session = InterviewSession(status="pending")
                db.add(session)
                await db.commit()
                await db.refresh(session)

                questions = await select_pool_questions_for_session(db, session.id, count=3)
                pool_questions = questions[1:]
                assert len(pool_questions) == 2
                for q in pool_questions:
                    assert q["question_id"].startswith("Q-POOL-")
                    assert not q["question_id"].startswith("FUQ-POOL-")
            await engine.dispose()

        _run(body())

    def test_role_placeholder_filled_when_job_role_given(self):
        async def body():
            engine, Session = await _make_engine_and_sessionmaker()
            async with Session() as db:
                _seed_full_pool(db)
                session = InterviewSession(status="pending")
                db.add(session)
                await db.commit()
                await db.refresh(session)

                questions = await select_pool_questions_for_session(db, session.id, count=1, job_role="백엔드 개발자")
                assert "백엔드 개발자" in questions[0]["questionEN"]
            await engine.dispose()

        _run(body())

    def test_role_placeholder_stripped_when_job_role_empty(self):
        async def body():
            engine, Session = await _make_engine_and_sessionmaker()
            async with Session() as db:
                _seed_full_pool(db)
                session = InterviewSession(status="pending")
                db.add(session)
                await db.commit()
                await db.refresh(session)

                questions = await select_pool_questions_for_session(db, session.id, count=1)
                assert "{role}" not in questions[0]["questionEN"]
                assert "  " not in questions[0]["questionEN"]
            await engine.dispose()

        _run(body())

    def test_start_level_follows_difficulty(self):
        async def body():
            engine, Session = await _make_engine_and_sessionmaker()
            async with Session() as db:
                _seed_full_pool(db)
                config = InterviewConfig(job_title="백엔드 개발자", difficulty="hard", common_questions=[])
                db.add(config)
                await db.commit()
                await db.refresh(config)

                session = InterviewSession(status="pending", config_id=config.id)
                db.add(session)
                await db.commit()
                await db.refresh(session)

                questions = await select_pool_questions_for_session(db, session.id, count=2)
                # count=2 -> 도입 1개 + pool 1개(첫 카테고리 C02), difficulty=hard -> 시작 레벨 B2
                assert questions[1]["cefr_level"] == "B2"
            await engine.dispose()

        _run(body())

    def test_raises_valueerror_for_missing_session(self):
        async def body():
            engine, Session = await _make_engine_and_sessionmaker()
            async with Session() as db:
                _seed_full_pool(db)
                await db.commit()
                try:
                    await select_pool_questions_for_session(db, session_id=999, count=3)
                    assert False, "존재하지 않는 session_id인데 예외가 안 났음"
                except ValueError:
                    pass
            await engine.dispose()

        _run(body())
