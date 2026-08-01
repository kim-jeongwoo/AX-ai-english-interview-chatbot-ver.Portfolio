"""
generate_base.py (질문 풀 베이스 생성 오케스트레이션) 테스트

실행: backend/ 디렉토리에서 `pytest tests/` 또는 `python -m pytest tests/`
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from questions.generation.generate_base import (
    AXIS_DISPLAY_LABELS,
    CEFR_LEVELS,
    PATTERN_KEYS,
    _assign_level_pattern_slots,
    _humanize,
    generate_category,
    generate_questions_for_leaf,
)
from questions.generation.templates import AXIS_DEFINITIONS, generate_leaf_topics


class TestHumanizeDisplayLabels:
    def test_known_abbreviation_uses_display_label(self):
        assert _humanize("r_and_d") == "R&D"
        assert _humanize("exaone_llm") == "ExaOne LLM"
        assert _humanize("in_house_dev_team") == "in-house dev team"

    def test_unregistered_value_falls_back_to_underscore_replacement(self):
        assert _humanize("data_residency") == "data residency"

    def test_all_display_label_keys_are_real_axis_values(self):
        """display_label 키에 오타가 있으면 조용히 무시되고 아무 효과도 없으므로,
        실제 axis 값 집합과 어긋나는 키가 없는지 확인한다."""
        real_values = set()
        for entry in AXIS_DEFINITIONS.values():
            real_values.update(entry["axis_A"]["values"])
            real_values.update(entry["axis_B"]["values"])
        unknown_keys = set(AXIS_DISPLAY_LABELS) - real_values
        assert not unknown_keys, unknown_keys


class TestGenerateQuestionsForLeaf:
    def _one_leaf(self):
        leaf = generate_leaf_topics("C05-Q19")[0]
        return leaf

    def test_generates_exactly_10_questions(self):
        leaf = self._one_leaf()
        questions = generate_questions_for_leaf("C05-Q19", leaf, {}, "C05")
        assert len(questions) == 10

    def test_level_distribution_is_3_3_2_2(self):
        leaf = self._one_leaf()
        questions = generate_questions_for_leaf("C05-Q19", leaf, {}, "C05")
        counts = {level: 0 for level in CEFR_LEVELS}
        for q in questions:
            counts[q["cefr_level"]] += 1
        assert counts == {"A2": 3, "B1": 3, "B2": 2, "C1": 2}

    def test_ids_are_unique_and_follow_scheme(self):
        leaf = self._one_leaf()
        questions = generate_questions_for_leaf("C05-Q19", leaf, {}, "C05")
        ids = [q["id"] for q in questions]
        assert len(ids) == len(set(ids))
        for q in questions:
            assert q["id"].startswith(f"Q-POOL-C05-{q['cefr_level']}-")

    def test_topic_field_matches_leaf_topic_id(self):
        leaf = self._one_leaf()
        questions = generate_questions_for_leaf("C05-Q19", leaf, {}, "C05")
        assert all(q["topic"] == leaf["topic_id"] for q in questions)

    def test_question_ko_particle_ignores_trailing_parenthesis(self):
        leaf = self._one_leaf()
        questions = generate_questions_for_leaf("C05-Q19", leaf, {}, "C05")
        # axis_A 값 "data_anonymization" -> 마지막 글자 'n' -> 받침 있음 -> "은"
        assert all("data anonymization은" in q["question_ko"] for q in questions)

    def test_no_exact_duplicate_question_en_within_leaf(self):
        """같은 leaf 안에서 pattern+template이 겹치면 문장이 그대로 중복되는 회귀 방지."""
        leaf = self._one_leaf()
        questions = generate_questions_for_leaf("C05-Q19", leaf, {}, "C05")
        texts = [q["question_en"] for q in questions]
        assert len(texts) == len(set(texts))

    def test_axis_fields_exposed_and_match_leaf(self):
        leaf = self._one_leaf()
        questions = generate_questions_for_leaf("C05-Q19", leaf, {}, "C05")
        for q in questions:
            assert q["axis_a_name"] == leaf["axis_A"]["name"]
            assert q["axis_a_value"] == leaf["axis_A"]["value"]
            assert q["axis_b_name"] == leaf["axis_B"]["name"]
            assert q["axis_b_value"] == leaf["axis_B"]["value"]

    def test_no_duplicate_level_pattern_combo_within_leaf(self):
        """leaf 안에서 (level, opening_pattern) 조합이 중복되면 Layer 2가 완전히
        동일한 문장을 만들어내는 문제로 이어졌던 버그의 회귀 방지."""
        leaf = self._one_leaf()
        questions = generate_questions_for_leaf("C05-Q19", leaf, {}, "C05")
        combos = [(q["cefr_level"], q["opening_pattern"]) for q in questions]
        assert len(combos) == len(set(combos))

    def test_pattern_distribution_is_3_3_2_2(self):
        leaf = self._one_leaf()
        questions = generate_questions_for_leaf("C05-Q19", leaf, {}, "C05")
        counts = {p: 0 for p in PATTERN_KEYS}
        for q in questions:
            counts[q["opening_pattern"]] += 1
        assert sorted(counts.values(), reverse=True) == [3, 3, 2, 2]

    def test_id_counter_is_shared_and_incremented_across_calls(self):
        leaf1, leaf2 = generate_leaf_topics("C05-Q19")[:2]
        counter = {}
        q1 = generate_questions_for_leaf("C05-Q19", leaf1, counter, "C05")
        q2 = generate_questions_for_leaf("C05-Q19", leaf2, counter, "C05")
        all_ids = [q["id"] for q in q1 + q2]
        assert len(all_ids) == len(set(all_ids)), "leaf가 달라도 id_counter를 공유하면 id가 중복되지 않아야 한다"


class TestAssignLevelPatternSlots:
    def test_no_duplicate_combo(self):
        for topic_id in [f"topic-{i}" for i in range(20)]:
            slots = _assign_level_pattern_slots(topic_id)
            assert len(slots) == len(set(slots)), topic_id

    def test_level_and_pattern_margins_are_3_3_2_2(self):
        for topic_id in [f"topic-{i}" for i in range(20)]:
            slots = _assign_level_pattern_slots(topic_id)
            level_counts = {}
            pattern_counts = {}
            for level, pattern in slots:
                level_counts[level] = level_counts.get(level, 0) + 1
                pattern_counts[pattern] = pattern_counts.get(pattern, 0) + 1
            assert sorted(level_counts.values(), reverse=True) == [3, 3, 2, 2], topic_id
            assert sorted(pattern_counts.values(), reverse=True) == [3, 3, 2, 2], topic_id

    def test_deterministic_across_calls(self):
        assert _assign_level_pattern_slots("some-topic") == _assign_level_pattern_slots("some-topic")

    def test_varies_across_topics(self):
        results = {tuple(_assign_level_pattern_slots(f"topic-{i}")) for i in range(10)}
        assert len(results) > 1, "topic마다 항상 같은 배정이면 다양성이 없다"


class TestNoDuplicateLevelPatternAcrossAllCategories:
    def test_every_leaf_in_every_category_has_unique_combos(self):
        """10개 카테고리 확장 전 전수 검증: 모든 leaf에서 (level, pattern) 중복이 0건이어야 한다."""
        for category in [f"C{i:02d}" for i in range(1, 11)]:
            result = generate_category(category)
            by_topic = {}
            for q in result["questions"]:
                by_topic.setdefault(q["topic"], []).append((q["cefr_level"], q["opening_pattern"]))
            for topic, combos in by_topic.items():
                assert len(combos) == len(set(combos)), f"{category}/{topic}"


class TestGenerateCategory:
    def test_c04_leaf_and_question_totals(self):
        result = generate_category("C04")
        assert result["leaf_topic_count"] == 320
        assert result["question_count"] == 3200

    def test_all_questions_have_required_fields(self):
        result = generate_category("C04")
        required = {
            "id", "category", "part", "job_role", "cefr_level", "topic",
            "axis_a_name", "axis_a_value", "axis_b_name", "axis_b_value",
            "question_en", "question_ko", "explanation_ko",
            "model_answer_keywords", "follow_up_triggers",
        }
        for q in result["questions"][:50]:
            assert required.issubset(q.keys())

    def test_all_question_ids_unique_within_category(self):
        result = generate_category("C04")
        ids = [q["id"] for q in result["questions"]]
        assert len(ids) == len(set(ids))

    def test_unknown_category_raises(self):
        import pytest

        with pytest.raises(ValueError):
            generate_category("C99")

    def test_generation_is_deterministic_across_calls(self):
        first = generate_category("C09")
        second = generate_category("C09")
        assert first["questions"] == second["questions"]

    def test_all_ids_use_q_pool_namespace_not_q_dev(self):
        """구형 수동 20문항(backend/evaluation/data/followups_c01.json)이 Q-DEV- 네임스페이스를
        쓰고 있어, 신규 대량 생성 pool과 ID가 겹쳐 실제로 충돌했던 버그의 회귀 방지."""
        result = generate_category("C04")
        ids = [q["id"] for q in result["questions"]]
        assert all(i.startswith("Q-POOL-") for i in ids)
        assert not any(i.startswith("Q-DEV-") for i in ids)

    def test_id_seq_is_4_digits(self):
        result = generate_category("C04")
        for q in result["questions"][:20]:
            seq = q["id"].rsplit("-", 1)[-1]
            assert len(seq) == 4 and seq.isdigit(), q["id"]

    def test_no_overlap_with_legacy_followups_c01_ids(self):
        """followups_c01.json의 구형 20개 question_id와 신규 pool ID 교집합이 0이어야 한다."""
        import json
        from pathlib import Path

        legacy_path = (
            Path(__file__).resolve().parent.parent / "evaluation" / "data" / "followups_c01.json"
        )
        legacy_ids = set(json.loads(legacy_path.read_text(encoding="utf-8")).keys())

        result = generate_category("C01")
        new_ids = {q["id"] for q in result["questions"]}

        assert legacy_ids, "테스트 전제가 깨짐: followups_c01.json이 비어있음"
        assert legacy_ids.isdisjoint(new_ids)
