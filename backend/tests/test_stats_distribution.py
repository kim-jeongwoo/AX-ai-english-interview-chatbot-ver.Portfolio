"""Phase 3(정규분포 뷰) 서버 집계 테스트 — /stats/distribution.

- _dist_params: 평균/표본표준편차/표본 수 계산
- score_distribution: score_breakdown 항목별 집계, 0~1 구버전 값 정규화, 빈 DB 처리

test_followup_dynamic.py와 같은 방식(asyncio.run + 인메모리 SQLite)을 쓴다.
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from database import Base
from interview.router import _dist_params, score_distribution
from models.db_model import InterviewResult


def _run(coro):
    return asyncio.run(coro)


async def _make_sessionmaker():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    return async_sessionmaker(engine, expire_on_commit=False)


def _result_row(total: int, breakdown: dict | None) -> InterviewResult:
    return InterviewResult(
        total_score=total, cefr_grade="B1", cefr_label="중급",
        evaluations=[], strengths="s", weaknesses="w", score_breakdown=breakdown,
    )


class TestDistParams:
    def test_empty_returns_none(self):
        assert _dist_params([]) is None

    def test_single_value_zero_std(self):
        assert _dist_params([70.0]) == {"mean": 70.0, "std": 0.0, "n": 1}

    def test_sample_std(self):
        # 표본표준편차(n-1): [60, 80] → 평균 70, std ≈ 14.1
        p = _dist_params([60.0, 80.0])
        assert p["mean"] == 70.0
        assert p["n"] == 2
        assert abs(p["std"] - 14.1) < 0.05


class TestScoreDistribution:
    def test_empty_db(self):
        async def body():
            sm = await _make_sessionmaker()
            async with sm() as db:
                res = await score_distribution(db)
                assert res["count"] == 0
                assert res["metrics"] == {}
                assert res["total"] is None
        _run(body())

    def test_aggregates_metrics_and_total(self):
        async def body():
            sm = await _make_sessionmaker()
            async with sm() as db:
                db.add(_result_row(60, {"fluency": 50, "grammar": 70}))
                db.add(_result_row(80, {"fluency": 90, "grammar": 70}))
                await db.commit()

                res = await score_distribution(db)
                assert res["count"] == 2
                assert res["metrics"]["fluency"]["mean"] == 70.0
                assert res["metrics"]["fluency"]["n"] == 2
                assert res["metrics"]["grammar"]["std"] == 0.0
                assert res["total"] == {"mean": 70.0, "std": 14.1, "n": 2}
                # 메타 키('_' 접두)나 미측정 항목은 집계에 나타나지 않는다
                assert "intonation" not in res["metrics"]
        _run(body())

    def test_legacy_ratio_values_normalized(self):
        """구버전 0~1 비율 값은 0~100으로 정규화해 섞어 집계한다 (프론트 norm()과 동일 규칙)."""
        async def body():
            sm = await _make_sessionmaker()
            async with sm() as db:
                db.add(_result_row(50, {"fluency": 0.5}))
                db.add(_result_row(70, {"fluency": 70}))
                await db.commit()

                res = await score_distribution(db)
                assert res["metrics"]["fluency"]["mean"] == 60.0
        _run(body())

    def test_rows_without_breakdown_skipped(self):
        async def body():
            sm = await _make_sessionmaker()
            async with sm() as db:
                db.add(_result_row(40, None))
                db.add(_result_row(60, {"fluency": 60}))
                await db.commit()

                res = await score_distribution(db)
                # score_breakdown 없는 행은 목록 자체에서 제외 (current-average와 동일)
                assert res["count"] == 1
                assert res["total"]["n"] == 1
        _run(body())
