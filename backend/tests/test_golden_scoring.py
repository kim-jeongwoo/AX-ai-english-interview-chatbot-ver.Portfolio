"""Phase C 골든셋 회귀 테스트 — 기대 등급 범위 이탈 케이스를 리포트한다.

로컬 LLM(Ollama) 실채점이 필요해 기본 테스트 수트에서는 스킵된다:
  RUN_GOLDEN=1 pytest tests/test_golden_scoring.py -s

원칙(지시서): 등급 불일치는 테스트 실패가 아니라 **사람 판정 대상**이다 —
이 테스트는 불일치를 리포트로 출력만 하고, 채점 파이프라인 자체가 깨졌을 때
(예외/무효 등급)만 실패한다. 결과에 맞춰 채점 로직이나 기대 라벨을 임의로
수정하지 말 것. 상세 리포트는 scripts/golden_eval.py 사용.
"""
import asyncio
import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

GRADES = ["A1", "A2", "B1", "B2", "C1", "C2"]
GOLDEN_PATH = Path(__file__).parent / "golden" / "golden_set.json"

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_GOLDEN") != "1",
    reason="로컬 LLM 실채점 필요 — RUN_GOLDEN=1 로 명시 실행",
)


def test_golden_set_scoring_reports_mismatches():
    from evaluation.evaluate_service import evaluate_answer
    from evaluation.schema import EvaluateRequest, QAPair

    cases = json.load(open(GOLDEN_PATH, encoding="utf-8"))["cases"]
    mismatches = []
    for case in cases:
        res = asyncio.run(evaluate_answer(EvaluateRequest(
            qa_list=[QAPair(question=case["question"], answer=case["answer"])]
        )))
        # 파이프라인 무결성만 단언 — 등급 판정은 사람 몫
        assert res.cefr_grade in GRADES, f'{case["id"]}: 무효 등급 {res.cefr_grade}'
        assert 0 <= res.total_score <= 100, f'{case["id"]}: 점수 범위 밖 {res.total_score}'
        lo = GRADES.index(case["expected_min"])
        hi = GRADES.index(case["expected_max"])
        if not (lo <= GRADES.index(res.cefr_grade) <= hi):
            mismatches.append(f'{case["id"]}: 기대 {case["expected_min"]}~{case["expected_max"]} → {res.cefr_grade}({res.total_score})')

    if mismatches:
        print("\n[골든셋 불일치 — 사람 판정 필요, 로직/라벨 임의 수정 금지]")
        for m in mismatches:
            print(" -", m)
