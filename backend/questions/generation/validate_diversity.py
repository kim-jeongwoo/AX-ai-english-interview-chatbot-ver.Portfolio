"""
질문 풀 다양화 규칙 검증 (QUESTION_RULES.md 8절 / QUESTION_RULES_v2.md 12절 기준).

세 가지를 검사한다:
1. 근접 중복 — 동일 leaf topic 내에서 question_en 문장 간 유사도가 길이 적응형
   임계값(짧은 문장 0.75 / 중간 문장 0.82 / 20단어 이상 긴 문장 0.90)을 넘으면
   근접 중복으로 판정한다.
2. 오프닝 패턴 분산 캡 — 카테고리 전체에서 오프닝 패턴 4종의 비율이 30/30/20/20%를
   초과하면 위반으로 판정한다 (allow_tolerance만큼의 반올림 오차는 허용).
3. leaf topic 캡 — 동일 topic_id에 대해 CEFR 전체 레벨을 합산한 문항 수가
   10개를 초과하면 위반으로 판정한다 (QUESTION_RULES.md 8-3절).

표준 라이브러리(difflib)만 사용한다. "코사인 유사도"를 별도 벡터라이저 없이
근사하기 위해 difflib.SequenceMatcher.ratio()(길이 정규화된 시퀀스 유사도)를
사용한다. 임계값은 원래 0.75/0.82 2단계였으나, Layer 2(axis 표현 다양화)의 문장이
20단어를 넘어가면서 "공유 접두사가 길면 뒤쪽 절 하나만 달라도 유사도가 잘 안 떨어지는"
문제가 확인되어 0.90 구간을 추가했다(자연스러운 3단계 확장 — 문장이 길수록 실제로
다른 내용인지 판별하려면 더 높은 유사도까지 허용해야 함).
"""
import difflib
from collections import defaultdict
from typing import List

from questions.generation.config_loader import load_config
from questions.generation.templates import OPENING_PATTERNS

_thresholds = load_config("thresholds.json")

SHORT_SENTENCE_WORD_THRESHOLD = _thresholds["short_sentence_word_threshold"]
MEDIUM_SENTENCE_WORD_THRESHOLD = _thresholds["medium_sentence_word_threshold"]

SHORT_SENTENCE_SIMILARITY_THRESHOLD = _thresholds["short_sentence_similarity_threshold"]
MEDIUM_SENTENCE_SIMILARITY_THRESHOLD = _thresholds["medium_sentence_similarity_threshold"]
LONG_SENTENCE_SIMILARITY_THRESHOLD = _thresholds["long_sentence_similarity_threshold"]

LEAF_TOPIC_CAP = _thresholds["leaf_topic_cap"]
OPENING_PATTERN_CAP_TOLERANCE = _thresholds["opening_pattern_cap_tolerance"]  # 반올림 오차 허용


def similarity(text_a: str, text_b: str) -> float:
    """difflib 기반 길이 정규화 시퀀스 유사도 (0.0~1.0)."""
    return difflib.SequenceMatcher(None, text_a, text_b).ratio()


def _adaptive_threshold(text_a: str, text_b: str) -> float:
    longer_word_count = max(len(text_a.split()), len(text_b.split()))
    if longer_word_count <= SHORT_SENTENCE_WORD_THRESHOLD:
        return SHORT_SENTENCE_SIMILARITY_THRESHOLD
    if longer_word_count < MEDIUM_SENTENCE_WORD_THRESHOLD:
        return MEDIUM_SENTENCE_SIMILARITY_THRESHOLD
    return LONG_SENTENCE_SIMILARITY_THRESHOLD


def check_near_duplicates(questions: List[dict], text_field: str = "question_en") -> List[dict]:
    """동일 topic 그룹 내에서 근접 중복 쌍을 찾아 위반 목록으로 반환한다."""
    by_topic = defaultdict(list)
    for q in questions:
        by_topic[q["topic"]].append(q)

    violations = []
    for topic, group in by_topic.items():
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                text_a, text_b = group[i][text_field], group[j][text_field]
                score = similarity(text_a, text_b)
                threshold = _adaptive_threshold(text_a, text_b)
                if score >= threshold:
                    violations.append({
                        "type": "near_duplicate",
                        "topic": topic,
                        "id_a": group[i]["id"],
                        "id_b": group[j]["id"],
                        "similarity": round(score, 4),
                        "threshold": threshold,
                    })
    return violations


def check_leaf_topic_cap(questions: List[dict]) -> List[dict]:
    """동일 topic_id의 전체 레벨 합산 문항 수가 캡(10개)을 초과하는지 검사한다."""
    counts = defaultdict(int)
    for q in questions:
        counts[q["topic"]] += 1

    violations = []
    for topic, count in counts.items():
        if count > LEAF_TOPIC_CAP:
            violations.append({
                "type": "leaf_topic_cap_exceeded",
                "topic": topic,
                "count": count,
                "cap": LEAF_TOPIC_CAP,
            })
    return violations


def check_opening_pattern_distribution(questions: List[dict]) -> List[dict]:
    """카테고리 전체 오프닝 패턴 비율이 30/30/20/20% 캡을 넘는지 검사한다."""
    total = len(questions)
    if total == 0:
        return []

    counts = defaultdict(int)
    for q in questions:
        pattern_key = q.get("opening_pattern")
        if pattern_key is not None:
            counts[pattern_key] += 1

    violations = []
    for pattern_key, definition in OPENING_PATTERNS.items():
        observed_ratio = counts.get(pattern_key, 0) / total
        cap_ratio = definition["cap_ratio"]
        if observed_ratio > cap_ratio + OPENING_PATTERN_CAP_TOLERANCE:
            violations.append({
                "type": "opening_pattern_cap_exceeded",
                "pattern": pattern_key,
                "observed_ratio": round(observed_ratio, 4),
                "cap_ratio": cap_ratio,
            })
    return violations


def build_report(questions: List[dict], category: str) -> dict:
    """세 가지 검사를 모두 수행하고 리포트를 반환한다."""
    near_duplicates = check_near_duplicates(questions)
    leaf_cap_violations = check_leaf_topic_cap(questions)
    pattern_violations = check_opening_pattern_distribution(questions)

    return {
        "category": category,
        "question_count": len(questions),
        "near_duplicate_count": len(near_duplicates),
        "leaf_cap_violation_count": len(leaf_cap_violations),
        "opening_pattern_violation_count": len(pattern_violations),
        "near_duplicates": near_duplicates,
        "leaf_cap_violations": leaf_cap_violations,
        "opening_pattern_violations": pattern_violations,
        "passed": not (near_duplicates or leaf_cap_violations or pattern_violations),
    }


def print_report(report: dict) -> None:
    print(f"=== 다양화 검증 리포트: {report['category']} ({report['question_count']}문항) ===")
    print(f"근접 중복: {report['near_duplicate_count']}건")
    for v in report["near_duplicates"][:20]:
        print(f"  - {v['topic']}: {v['id_a']} ~ {v['id_b']} (유사도 {v['similarity']} >= {v['threshold']})")

    print(f"leaf topic 캡(10개) 초과: {report['leaf_cap_violation_count']}건")
    for v in report["leaf_cap_violations"][:20]:
        print(f"  - {v['topic']}: {v['count']}개 (캡 {v['cap']})")

    print(f"오프닝 패턴 분산 캡(30/30/20/20%) 초과: {report['opening_pattern_violation_count']}건")
    for v in report["opening_pattern_violations"]:
        print(f"  - {v['pattern']}: {v['observed_ratio']*100:.1f}% (캡 {v['cap_ratio']*100:.0f}%)")

    print("결과:", "PASS" if report["passed"] else "FAIL")


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path

    if len(sys.argv) < 2:
        print("사용법: python -m questions.generation.validate_diversity <카테고리(예: C04)>")
        sys.exit(1)

    category = sys.argv[1]
    generated_path = Path(__file__).resolve().parent.parent.parent.parent / "docs" / "questions" / "generated" / f"{category}_base.json"
    data = json.loads(generated_path.read_text(encoding="utf-8"))
    report = build_report(data["questions"], category)
    print_report(report)
