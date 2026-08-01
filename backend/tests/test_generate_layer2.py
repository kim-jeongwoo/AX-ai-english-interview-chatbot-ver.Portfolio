"""
Layer 2(axis 표현 다양화 기반 topic 변형) 테스트

실행: backend/ 디렉토리에서 `pytest tests/` 또는 `python -m pytest tests/`
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from questions.generation.generate_base import generate_and_save_category, generate_category
from questions.generation.generate_layer2 import (
    _seed_key_from_topic,
    generate_layer2_category,
    generate_layer2_variants,
)
from questions.generation.templates import LAYER2_FRAME_ORDER


def _one_base_question(category="C05"):
    result = generate_category(category)
    return result["questions"][0]


class TestSeedKeyFromTopic:
    def test_extracts_category_and_seed_id(self):
        assert _seed_key_from_topic("C04-Q16-finance-data_residency", "C04", "finance", "data_residency") == "C04-Q16"

    def test_axis_values_with_multiple_underscores(self):
        topic = "C05-Q19-training_data_memorization-third_party_review"
        result = _seed_key_from_topic(topic, "C05", "training_data_memorization", "third_party_review")
        assert result == "C05-Q19"

    def test_mismatched_topic_raises(self):
        import pytest

        with pytest.raises(ValueError):
            _seed_key_from_topic("C04-Q16-finance-data_residency", "C05", "finance", "data_residency")


class TestGenerateLayer2Variants:
    def test_produces_exactly_5_variants(self):
        base = _one_base_question()
        variants = generate_layer2_variants(base)
        assert len(variants) == 5

    def test_variant_ids_follow_v1_to_v5_scheme(self):
        base = _one_base_question()
        variants = generate_layer2_variants(base)
        assert [v["id"] for v in variants] == [f"{base['id']}-V{i}" for i in range(1, 6)]

    def test_all_5_frames_used_and_distinct(self):
        base = _one_base_question()
        variants = generate_layer2_variants(base)
        assert [v["sentence_frame"] for v in variants] == LAYER2_FRAME_ORDER

    def test_all_5_question_en_are_distinct(self):
        """단어 치환이 아니라 문장 구조 자체가 달라야 하므로, 5개 문장이 전부 달라야 한다."""
        base = _one_base_question()
        variants = generate_layer2_variants(base)
        texts = [v["question_en"] for v in variants]
        assert len(texts) == len(set(texts))

    def test_axis_values_preserved_in_every_variant(self):
        base = _one_base_question()
        variants = generate_layer2_variants(base)
        axis_a_human = base["axis_a_value"].replace("_", " ")
        axis_b_human = base["axis_b_value"].replace("_", " ")
        for v in variants:
            assert axis_a_human in v["question_en"]
            assert axis_b_human in v["question_en"]

    def test_base_metadata_preserved(self):
        base = _one_base_question()
        variants = generate_layer2_variants(base)
        for v in variants:
            assert v["category"] == base["category"]
            assert v["cefr_level"] == base["cefr_level"]
            assert v["topic"] == base["topic"]
            assert v["base_question_id"] == base["id"]
            assert v["layer"] == 2

    def test_same_frame_differs_across_cefr_levels_within_same_leaf_topic(self):
        """CEFR 레벨 소실 버그 회귀 방지: 같은 leaf topic, 같은 프레임(V1)이라도
        A2/B1/B2/C1 base 문항에서 나온 결과가 서로 완전히 동일하면 안 된다."""
        result = generate_category("C05")
        by_topic = {}
        for q in result["questions"]:
            by_topic.setdefault(q["topic"], []).append(q)
        topic, base_questions_in_leaf = next(iter(by_topic.items()))
        assert len(base_questions_in_leaf) == 10

        v1_texts_by_level = {}
        for base in base_questions_in_leaf:
            variants = generate_layer2_variants(base)
            v1 = next(v for v in variants if v["sentence_frame"] == "narrative")
            v1_texts_by_level.setdefault(base["cefr_level"], set()).add(v1["question_en"])

        all_v1_texts = [text for texts in v1_texts_by_level.values() for text in texts]
        # A2는 여러 base가 있어도 level_clause가 빈 문자열이라 서로 같을 수 있지만,
        # 최소한 A2 텍스트와 B1/B2/C1 텍스트는 달라야 한다 (level_clause 차이).
        a2_texts = v1_texts_by_level.get("A2", set())
        non_a2_texts = set().union(*(texts for level, texts in v1_texts_by_level.items() if level != "A2"))
        assert not (a2_texts & non_a2_texts), "A2와 B1/B2/C1의 level_clause가 달라야 하는데 문장이 동일함"
        assert len(non_a2_texts) >= 1

    def test_same_frame_differs_across_opening_patterns_within_same_level_and_leaf(self):
        """오프닝 패턴 소실 버그 회귀 방지: 같은 leaf topic, 같은 CEFR 레벨, 같은 프레임(V1)이라도
        Layer 1 원본의 오프닝 패턴이 다르면 Layer 2 변형이 100% 동일하면 안 된다."""
        result = generate_category("C05")
        by_topic = {}
        for q in result["questions"]:
            by_topic.setdefault(q["topic"], []).append(q)
        topic, base_questions_in_leaf = next(iter(by_topic.items()))

        # 같은 CEFR 레벨(A2)인 base 문항들 중, 오프닝 패턴이 서로 다른 쌍을 찾는다
        a2_bases = [b for b in base_questions_in_leaf if b["cefr_level"] == "A2"]
        distinct_patterns = {b["opening_pattern"] for b in a2_bases}
        assert len(distinct_patterns) >= 2, "테스트 전제가 깨짐: 같은 레벨 내 오프닝 패턴이 다양해야 함"

        v1_by_pattern = {}
        for base in a2_bases:
            v1 = next(v for v in generate_layer2_variants(base) if v["sentence_frame"] == "narrative")
            v1_by_pattern.setdefault(base["opening_pattern"], set()).add(v1["question_en"])

        all_texts = [t for texts in v1_by_pattern.values() for t in texts]
        assert len(all_texts) == len(set(all_texts)), (
            "같은 레벨·같은 프레임인데 오프닝 패턴이 다른 base 문항의 Layer 2 결과가 동일함"
        )

    def test_level_verb_appears_in_middle_of_sentence(self):
        """근접중복 원인 B(긴 문장에서 끝부 절 하나로는 유사도가 잘 안 떨어짐) 회귀 방지:
        문장 중간에 (레벨, 패턴)별 동사구(LEVEL_PATTERN_MID_PHRASE)가 실제로 들어가야 한다."""
        from questions.generation.generate_base import LEVEL_PATTERN_MID_PHRASE

        base = _one_base_question()
        expected_verb = LEVEL_PATTERN_MID_PHRASE[(base["cefr_level"], base["opening_pattern"])]
        variants = generate_layer2_variants(base)
        for v in variants:
            assert expected_verb in v["question_en"], (base["cefr_level"], base["opening_pattern"], v["question_en"])

    def test_mid_phrase_differs_across_levels_for_same_pattern(self):
        """원인 B 핵심 회귀 테스트: 같은 leaf·같은 오프닝 패턴·같은 프레임이라도 레벨이 다르면
        시작부(opening_marker)만이 아니라 실제 생성된 문장의 중간부(level_verb)도 달라야 한다."""
        from questions.generation.generate_base import LEVEL_PATTERN_MID_PHRASE

        result = generate_category("C05")
        by_topic = {}
        for q in result["questions"]:
            by_topic.setdefault(q["topic"], []).append(q)
        topic, base_questions_in_leaf = next(iter(by_topic.items()))

        # 같은 오프닝 패턴을 쓰면서 레벨이 다른 base 문항 쌍을 찾는다
        by_pattern = {}
        for b in base_questions_in_leaf:
            by_pattern.setdefault(b["opening_pattern"], []).append(b)
        pattern, bases_same_pattern = next(
            (p, bs) for p, bs in by_pattern.items() if len({b["cefr_level"] for b in bs}) >= 2
        )
        levels_present = sorted({b["cefr_level"] for b in bases_same_pattern})
        assert len(levels_present) >= 2, "테스트 전제가 깨짐: 같은 패턴 내 레벨이 다양해야 함"

        mid_phrases_in_text = {}
        for base in bases_same_pattern:
            expected_verb = LEVEL_PATTERN_MID_PHRASE[(base["cefr_level"], pattern)]
            variant = next(v for v in generate_layer2_variants(base) if v["sentence_frame"] == "narrative")
            assert expected_verb in variant["question_en"]
            mid_phrases_in_text.setdefault(base["cefr_level"], set()).add(expected_verb)

        all_verbs = [v for verbs in mid_phrases_in_text.values() for v in verbs]
        assert len(all_verbs) == len(set(all_verbs)), "같은 패턴인데 레벨이 달라도 중간부 동사구가 동일함"

    def test_unknown_seed_key_raises(self):
        base = _one_base_question()
        broken = dict(base)
        broken["topic"] = "C99-Q99-finance-data_residency"
        broken["axis_a_value"] = "finance"
        broken["axis_b_value"] = "data_residency"
        import pytest

        with pytest.raises((KeyError, ValueError)):
            generate_layer2_variants(broken)


class TestGenerateLayer2Category:
    def test_layer2_count_is_5x_layer1(self):
        generate_and_save_category("C05")
        result = generate_layer2_category("C05")
        assert result["layer2_question_count"] == result["layer1_question_count"] * 5

    def test_missing_layer1_file_raises(self):
        import pytest

        with pytest.raises(FileNotFoundError):
            generate_layer2_category("C99")

    def test_layer2_ids_also_use_q_pool_namespace(self):
        generate_and_save_category("C05")
        result = generate_layer2_category("C05")
        ids = [q["id"] for q in result["questions"]]
        assert all(i.startswith("Q-POOL-") for i in ids)
        assert not any(i.startswith("Q-DEV-") for i in ids)
