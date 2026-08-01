"""골든셋 채점 러너 (Phase C) — STT를 우회해 전사 텍스트를 직접 채점한다.

수현님 피드백 대응: STT 품질과 채점 품질을 분리 진단하기 위한 개발용 도구.
서비스 DB를 건드리지 않고 evaluate_answer()만 단독 호출한다.

사용:
  python scripts/golden_eval.py                          # 골든셋 전체, 3회 반복
  python scripts/golden_eval.py --repeats 1 --case low-01
  python scripts/golden_eval.py --out /tmp/report.md
  python scripts/golden_eval.py --text "I like coding." --question "Why us?"   # 단일 텍스트 디버그

원칙: 결과가 기대 라벨과 달라도 채점 로직/라벨을 임의 수정하지 말 것 —
불일치는 점수 근거와 함께 리포트로 남기고 판정은 사람(팀 교차 리뷰)이 한다.
"""
import argparse
import asyncio
import json
import os
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

GRADES = ["A1", "A2", "B1", "B2", "C1", "C2"]
GOLDEN_PATH = Path(__file__).parent.parent / "tests" / "golden" / "golden_set.json"


def _grade_idx(g: str) -> int:
    return GRADES.index(g) if g in GRADES else -1


async def _score_once(question: str, answer: str):
    from evaluation.evaluate_service import evaluate_answer
    from evaluation.schema import EvaluateRequest, QAPair
    res = await evaluate_answer(EvaluateRequest(qa_list=[QAPair(question=question, answer=answer)]))
    return res


async def run_case(case: dict, repeats: int) -> dict:
    runs = []
    for _ in range(repeats):
        r = await _score_once(case["question"], case["answer"])
        runs.append({
            "total": r.total_score,
            "grade": r.cefr_grade,
            "strengths": r.strengths,
            "weaknesses": r.weaknesses,
            "reasons": [e.reason or e.feedback for e in r.evaluations],
        })
    scores = [r["total"] for r in runs]
    lo, hi = _grade_idx(case["expected_min"]), _grade_idx(case["expected_max"])
    in_range = [lo <= _grade_idx(r["grade"]) <= hi for r in runs]
    return {
        "id": case["id"],
        "level": case["level"],
        "expected": f'{case["expected_min"]}~{case["expected_max"]}',
        "runs": runs,
        "scores": scores,
        "grades": [r["grade"] for r in runs],
        "spread": max(scores) - min(scores),
        "stdev": round(statistics.pstdev(scores), 1) if len(scores) > 1 else 0.0,
        "match": all(in_range),
        "partial": any(in_range) and not all(in_range),
    }


def render_report(results: list[dict], repeats: int) -> str:
    n_match = sum(1 for r in results if r["match"])
    n_partial = sum(1 for r in results if r["partial"])
    lines = [
        "# 골든셋 채점 리포트 (Phase C)",
        "",
        f"- 케이스 {len(results)}개 × {repeats}회 반복 · 일치 {n_match} / 부분 일치 {n_partial} / 불일치 {len(results) - n_match - n_partial}",
        "- 부분 일치 = 반복 중 일부만 기대 범위. 불일치 케이스는 하단 상세의 채점 근거를 보고 **사람이 판정**한다 (로직/라벨 임의 수정 금지).",
        "",
        "| 케이스 | 기대 | 실제 등급 (점수) | 점수 편차(max-min) | 판정 |",
        "|---|---|---|---|---|",
    ]
    for r in results:
        obs = ", ".join(f'{g}({s})' for g, s in zip(r["grades"], r["scores"]))
        verdict = "✅ 일치" if r["match"] else ("🟡 부분" if r["partial"] else "❌ 불일치")
        lines.append(f'| {r["id"]} | {r["expected"]} | {obs} | {r["spread"]} | {verdict} |')

    mismatches = [r for r in results if not r["match"]]
    if mismatches:
        lines += ["", "## 불일치/부분 일치 상세 (사람 판정용 근거)"]
        for r in mismatches:
            lines += [f'', f'### {r["id"]} — 기대 {r["expected"]}, 실제 {r["grades"]}']
            run = r["runs"][0]
            lines.append(f'- 강점: {run["strengths"][:300]}')
            lines.append(f'- 개선점: {run["weaknesses"][:300]}')
            for reason in run["reasons"][:1]:
                lines.append(f'- 채점 근거: {reason[:400]}')
    spreads = [r["spread"] for r in results]
    if spreads and repeats > 1:
        lines += [
            "",
            "## 반복 편차 요약 (LLM 비결정성)",
            f"- 점수 편차(max-min): 평균 {statistics.mean(spreads):.1f} · 최대 {max(spreads)} · 편차 0인 케이스 {sum(1 for s in spreads if s == 0)}/{len(spreads)}",
        ]
    return "\n".join(lines)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--case", help="특정 케이스 id만 실행")
    ap.add_argument("--out", help="마크다운 리포트 저장 경로")
    ap.add_argument("--text", help="단일 답변 텍스트 디버그 채점")
    ap.add_argument("--question", default="Tell me about a challenging project you worked on.")
    args = ap.parse_args()

    if args.text:
        r = await _score_once(args.question, args.text)
        print(json.dumps({
            "total": r.total_score, "grade": r.cefr_grade, "pass_fail": r.pass_fail,
            "breakdown": r.score_breakdown.model_dump(exclude_none=True) if r.score_breakdown else None,
            "weights_used": r.weights_used, "english_ratio": r.english_ratio,
            "strengths": r.strengths, "weaknesses": r.weaknesses,
        }, ensure_ascii=False, indent=2))
        return

    cases = json.load(open(GOLDEN_PATH, encoding="utf-8"))["cases"]
    if args.case:
        cases = [c for c in cases if c["id"] == args.case]
    results = []
    for i, case in enumerate(cases):
        r = await run_case(case, args.repeats)
        results.append(r)
        status = "일치" if r["match"] else ("부분" if r["partial"] else "불일치")
        print(f'[{i+1}/{len(cases)}] {r["id"]}: 기대 {r["expected"]} → {r["grades"]} {r["scores"]} 편차{r["spread"]} [{status}]', flush=True)

    report = render_report(results, args.repeats)
    if args.out:
        Path(args.out).write_text(report, encoding="utf-8")
        print(f"\n리포트 저장: {args.out}")
    else:
        print("\n" + report)


if __name__ == "__main__":
    asyncio.run(main())
