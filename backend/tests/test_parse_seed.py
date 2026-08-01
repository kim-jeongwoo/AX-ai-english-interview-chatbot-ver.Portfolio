"""
시드 질문(interview-question-guide-part1/2.md) 파싱 로직 테스트

실행: backend/ 디렉토리에서 `pytest tests/` 또는 `python -m pytest tests/`
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from questions.generation.parse_seed import (
    CEFR_LEVELS,
    load_all_seed_questions,
    load_seed_questions_by_category,
)

EXPECTED_CATEGORY_COUNTS = {
    "C01": 6, "C02": 5, "C03": 4, "C04": 3, "C05": 2,
    "C06": 10, "C07": 8, "C08": 8, "C09": 8, "C10": 6,
}


class TestLoadAllSeedQuestions:
    def test_total_count_is_60(self):
        seeds = load_all_seed_questions()
        assert len(seeds) == 60

    def test_ids_are_q01_through_q60_in_order(self):
        seeds = load_all_seed_questions()
        assert [s.id for s in seeds] == [f"Q{i:02d}" for i in range(1, 61)]

    def test_category_counts_match_question_rules(self):
        seeds = load_all_seed_questions()
        counts = {}
        for s in seeds:
            counts[s.category] = counts.get(s.category, 0) + 1
        assert counts == EXPECTED_CATEGORY_COUNTS

    def test_every_question_has_all_six_cefr_levels(self):
        seeds = load_all_seed_questions()
        for s in seeds:
            assert set(s.cefr_answers.keys()) == set(CEFR_LEVELS), (
                f"{s.id} missing levels: {set(CEFR_LEVELS) - set(s.cefr_answers.keys())}"
            )

    def test_every_answer_is_non_empty(self):
        seeds = load_all_seed_questions()
        for s in seeds:
            for level, answer in s.cefr_answers.items():
                assert answer.strip(), f"{s.id} {level} answer is empty"

    def test_question_text_has_no_leading_hash_or_trailing_whitespace(self):
        seeds = load_all_seed_questions()
        for s in seeds:
            assert not s.question_text.startswith("#")
            assert s.question_text == s.question_text.strip()

    def test_q01_content_matches_known_source(self):
        seeds = load_all_seed_questions()
        q01 = seeds[0]
        assert q01.category == "C01"
        assert "AI/ML technology trend" in q01.question_text
        assert "large language models" in q01.cefr_answers["B1"]

    def test_q16_is_first_question_of_c04(self):
        seeds = load_seed_questions_by_category("C04")
        assert seeds[0].id == "Q16"
        assert all(s.category == "C04" for s in seeds)
        assert len(seeds) == 3


class TestLoadSeedQuestionsByCategory:
    def test_unknown_category_returns_empty_list(self):
        assert load_seed_questions_by_category("C99") == []

    def test_returns_only_matching_category(self):
        for category, expected_count in EXPECTED_CATEGORY_COUNTS.items():
            seeds = load_seed_questions_by_category(category)
            assert len(seeds) == expected_count
            assert all(s.category == category for s in seeds)
