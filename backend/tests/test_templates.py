"""
axis 조합형 leaf topic 생성(templates.py) 테스트

실행: backend/ 디렉토리에서 `pytest tests/` 또는 `python -m pytest tests/`
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from questions.generation.templates import (
    AXIS_DEFINITIONS,
    OPENING_PATTERNS,
    category_leaf_topic_count,
    generate_leaf_topics,
    leaf_topic_count,
)

# QUESTION_RULES.md 9절(v2)에서 확정한 카테고리별 leaf topic 합계
EXPECTED_CATEGORY_LEAF_COUNTS = {
    "C01": 221, "C02": 260, "C03": 264, "C04": 320, "C05": 320,
    "C06": 160, "C07": 140, "C08": 140, "C09": 140, "C10": 201,
}


class TestAxisDefinitionsCoverage:
    def test_all_60_seed_questions_defined(self):
        found = sorted(key.split("-")[1] for key in AXIS_DEFINITIONS)
        expected = sorted(f"Q{i:02d}" for i in range(1, 61))
        assert found == expected

    def test_every_entry_has_axis_a_and_axis_b_with_name_and_values(self):
        for key, axes in AXIS_DEFINITIONS.items():
            assert "axis_A" in axes and "axis_B" in axes, key
            for axis_key in ("axis_A", "axis_B"):
                axis = axes[axis_key]
                assert "name" in axis and "values" in axis, f"{key}.{axis_key}"
                assert len(axis["values"]) >= 3, f"{key}.{axis_key} has too few values"
                assert len(axis["values"]) == len(set(axis["values"])), (
                    f"{key}.{axis_key} has duplicate values"
                )


class TestGenerateLeafTopics:
    def test_leaf_count_equals_product_of_axis_sizes(self):
        for key in AXIS_DEFINITIONS:
            leaves = generate_leaf_topics(key)
            assert len(leaves) == leaf_topic_count(key)

    def test_topic_ids_are_unique_within_question(self):
        for key in AXIS_DEFINITIONS:
            leaves = generate_leaf_topics(key)
            topic_ids = [leaf["topic_id"] for leaf in leaves]
            assert len(topic_ids) == len(set(topic_ids)), key

    def test_topic_id_format(self):
        leaves = generate_leaf_topics("C01-Q01")
        sample = leaves[0]
        assert sample["topic_id"].startswith("C01-Q01-")
        assert sample["category_question_id"] == "C01-Q01"

    def test_unknown_question_id_raises(self):
        import pytest

        with pytest.raises(KeyError):
            generate_leaf_topics("C99-Q99")


class TestCategoryLeafTopicCounts:
    def test_matches_question_rules_v2_totals(self):
        for category, expected in EXPECTED_CATEGORY_LEAF_COUNTS.items():
            assert category_leaf_topic_count(category) == expected, category

    def test_c07_c08_c09_hit_exact_140_target(self):
        for category in ("C07", "C08", "C09"):
            assert category_leaf_topic_count(category) == 140


class TestOpeningPatterns:
    def test_four_patterns_defined(self):
        assert len(OPENING_PATTERNS) == 4

    def test_cap_ratios_sum_to_one(self):
        total = sum(p["cap_ratio"] for p in OPENING_PATTERNS.values())
        assert abs(total - 1.0) < 1e-9

    def test_each_pattern_has_at_least_one_template(self):
        for name, pattern in OPENING_PATTERNS.items():
            assert pattern["templates"], name
            for template in pattern["templates"]:
                assert "{context}" in template, f"{name}: {template!r}"
