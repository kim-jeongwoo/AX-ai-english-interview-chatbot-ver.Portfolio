"""
validate_diversity.py (다양화 규칙 검증) 테스트

실행: backend/ 디렉토리에서 `pytest tests/` 또는 `python -m pytest tests/`
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from questions.generation.generate_base import generate_category
from questions.generation.validate_diversity import (
    _adaptive_threshold,
    build_report,
    check_leaf_topic_cap,
    check_near_duplicates,
    check_opening_pattern_distribution,
    similarity,
)


def _q(id_, topic, text="", pattern="experience_elicit"):
    return {"id": id_, "topic": topic, "question_en": text, "opening_pattern": pattern}


class TestSimilarity:
    def test_identical_strings_are_1(self):
        assert similarity("hello world", "hello world") == 1.0

    def test_completely_different_strings_are_low(self):
        assert similarity("abcdefgh", "zyxwvuts") < 0.3


class TestAdaptiveThreshold:
    def test_short_sentence_uses_075(self):
        short = "What is your approach to finance?"  # <= 12 words
        assert _adaptive_threshold(short, short) == 0.75

    def test_medium_sentence_uses_082(self):
        medium = " ".join(["word"] * 15)  # 13~19 words
        assert _adaptive_threshold(medium, medium) == 0.82

    def test_long_sentence_uses_090(self):
        long_sentence = " ".join(["word"] * 25)  # >= 20 words
        assert _adaptive_threshold(long_sentence, long_sentence) == 0.90

    def test_boundary_at_20_words_is_long_tier(self):
        exactly_20 = " ".join(["word"] * 20)
        assert _adaptive_threshold(exactly_20, exactly_20) == 0.90

    def test_true_paraphrase_duplicates_still_caught_at_090(self):
        """20단어 이상인데 의미상 동일한 질문(표현만 다름) 쌍은 0.90에서도 여전히 잡혀야 한다."""
        pairs = [
            (
                "Reflecting on your experience with industry-specific AI application and regulation, "
                "how did finance influence your handling of data residency? What steps would you take?",
                "Looking back on your experience with industry-specific AI application and regulation, "
                "how did finance shape your handling of data residency? What steps would you take?",
            ),
            (
                "Suppose finance became a critical constraint in a business value measurement initiative "
                "— how would that change your handling of customer satisfaction?",
                "Imagine finance became a critical constraint in a business value measurement initiative "
                "— how would that change your approach to handling customer satisfaction?",
            ),
            (
                "If finance were neglected in a industry-specific AI application and regulation initiative, "
                "what consequences would you expect for data residency? What trade-offs would you consider?",
                "If finance were overlooked in a industry-specific AI application and regulation initiative, "
                "what consequences would you anticipate for data residency? What trade-offs would you consider?",
            ),
        ]
        for text_a, text_b in pairs:
            assert max(len(text_a.split()), len(text_b.split())) >= 20
            assert similarity(text_a, text_b) >= _adaptive_threshold(text_a, text_b)


class TestCheckLeafTopicCap:
    def test_exactly_10_is_not_a_violation(self):
        questions = [_q(f"id{i}", "topic-x") for i in range(10)]
        assert check_leaf_topic_cap(questions) == []

    def test_11_is_a_violation(self):
        questions = [_q(f"id{i}", "topic-x") for i in range(11)]
        violations = check_leaf_topic_cap(questions)
        assert len(violations) == 1
        assert violations[0]["topic"] == "topic-x"
        assert violations[0]["count"] == 11

    def test_different_topics_counted_separately(self):
        questions = [_q(f"a{i}", "topic-a") for i in range(11)] + [_q(f"b{i}", "topic-b") for i in range(5)]
        violations = check_leaf_topic_cap(questions)
        assert len(violations) == 1
        assert violations[0]["topic"] == "topic-a"


class TestCheckNearDuplicates:
    def test_identical_short_sentences_flagged(self):
        questions = [
            _q("id1", "topic-x", "What is AI?"),
            _q("id2", "topic-x", "What is AI?"),
        ]
        violations = check_near_duplicates(questions)
        assert len(violations) == 1

    def test_different_topics_never_compared(self):
        questions = [
            _q("id1", "topic-x", "What is AI?"),
            _q("id2", "topic-y", "What is AI?"),
        ]
        assert check_near_duplicates(questions) == []

    def test_sufficiently_different_long_sentences_not_flagged(self):
        questions = [
            _q("id1", "topic-x", "Describe a time when you had to resolve a conflict between two senior engineers over architecture."),
            _q("id2", "topic-x", "What do you think about the long-term impact of foundation models on enterprise hiring strategies?"),
        ]
        assert check_near_duplicates(questions) == []


class TestCheckOpeningPatternDistribution:
    def test_exact_30_30_20_20_is_not_a_violation(self):
        questions = (
            [_q(f"e{i}", "t", pattern="experience_elicit") for i in range(30)]
            + [_q(f"m{i}", "t", pattern="methodology") for i in range(30)]
            + [_q(f"h{i}", "t", pattern="hypothetical") for i in range(20)]
            + [_q(f"o{i}", "t", pattern="opinion_judgment") for i in range(20)]
        )
        assert check_opening_pattern_distribution(questions) == []

    def test_exceeding_cap_is_flagged(self):
        questions = (
            [_q(f"e{i}", "t", pattern="experience_elicit") for i in range(60)]
            + [_q(f"m{i}", "t", pattern="methodology") for i in range(20)]
            + [_q(f"h{i}", "t", pattern="hypothetical") for i in range(10)]
            + [_q(f"o{i}", "t", pattern="opinion_judgment") for i in range(10)]
        )
        violations = check_opening_pattern_distribution(questions)
        assert len(violations) == 1
        assert violations[0]["pattern"] == "experience_elicit"

    def test_empty_list_has_no_violations(self):
        assert check_opening_pattern_distribution([]) == []


class TestBuildReportOnGeneratedCategory:
    """generate_base.py 실제 출력에 대해, 구조적으로 보장되는 두 항목(leaf 캡 / 오프닝 패턴)은
    항상 통과해야 한다는 것을 회귀 테스트로 고정한다 (근접 중복은 규칙기반 생성기의 알려진 한계라
    이 테스트에서는 다루지 않는다)."""

    def test_c06_leaf_cap_and_pattern_distribution_always_pass(self):
        result = generate_category("C06")
        report = build_report(result["questions"], "C06")
        assert report["leaf_cap_violation_count"] == 0
        assert report["opening_pattern_violation_count"] == 0

    def test_report_shape(self):
        result = generate_category("C06")
        report = build_report(result["questions"], "C06")
        assert report["question_count"] == result["question_count"]
        assert "passed" in report
