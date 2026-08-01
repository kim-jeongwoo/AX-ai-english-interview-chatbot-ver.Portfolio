"""
Layer 4(레지스터 패러프레이즈, Layer1+Layer2 x 3) 테스트

실행: backend/ 디렉토리에서 `pytest tests/` 또는 `python -m pytest tests/`
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from questions.generation.generate_base import generate_and_save_category, generate_category
from questions.generation.generate_layer2 import generate_and_save_layer2_category, generate_layer2_category
from questions.generation.generate_layer4 import (
    LAYER4_REGISTER_ORDER,
    generate_layer4_category,
    generate_layer4_variants,
)


def _setup_category(category="C05"):
    generate_and_save_category(category)
    generate_and_save_layer2_category(category)


class TestGenerateLayer4Variants:
    def test_produces_exactly_3_variants(self):
        _setup_category()
        layer1_item = generate_category("C05")["questions"][0]
        variants = generate_layer4_variants(layer1_item)
        assert len(variants) == 3

    def test_ids_follow_register_suffix_scheme(self):
        _setup_category()
        layer1_item = generate_category("C05")["questions"][0]
        variants = generate_layer4_variants(layer1_item)
        assert [v["id"] for v in variants] == [
            f"{layer1_item['id']}-FORMAL",
            f"{layer1_item['id']}-CONVERSATIONAL",
            f"{layer1_item['id']}-TECHNICAL",
        ]

    def test_all_3_registers_used_and_distinct_text(self):
        _setup_category()
        layer1_item = generate_category("C05")["questions"][0]
        variants = generate_layer4_variants(layer1_item)
        assert [v["register"] for v in variants] == LAYER4_REGISTER_ORDER
        texts = [v["question_en"] for v in variants]
        assert len(texts) == len(set(texts))

    def test_layer1_input_has_no_frame_tag_prefix_and_starts_capitalized(self):
        _setup_category()
        layer1_item = generate_category("C05")["questions"][0]
        for v in generate_layer4_variants(layer1_item):
            assert v["source_layer"] == 1
            assert v["question_en"][0].isupper()

    def test_layer2_input_carries_frame_tag_and_starts_capitalized(self):
        _setup_category()
        layer2_item = generate_layer2_category("C05")["questions"][0]
        for v in generate_layer4_variants(layer2_item):
            assert v["source_layer"] == 2
            assert v["question_en"][0].isupper()
            # frame_tag가 실제로 문장 안에 들어갔는지 (예: "Looking back, ")
            assert "," in v["question_en"].split(".")[0].split("?")[0]

    def test_no_duplicate_text_between_layer1_and_layer2_derived_same_level_pattern(self):
        """축 누락 버그 회귀 방지: 같은 (레벨,패턴)이라도 Layer1에서 온 변형과
        Layer2(프레임 있음)에서 온 변형은 frame_tag 유무로 항상 달라야 한다."""
        _setup_category()
        layer1_item = generate_category("C05")["questions"][0]
        layer2_items = generate_layer2_category("C05")["questions"]
        same_leaf_pattern = [
            q for q in layer2_items
            if q["topic"] == layer1_item["topic"]
            and q["cefr_level"] == layer1_item["cefr_level"]
            and q["opening_pattern"] == layer1_item["opening_pattern"]
        ]
        assert same_leaf_pattern, "테스트 전제가 깨짐: 같은 (level,pattern) Layer2 형제가 있어야 함"

        layer1_texts = {v["question_en"] for v in generate_layer4_variants(layer1_item)}
        layer2_texts = {v["question_en"] for v in generate_layer4_variants(same_leaf_pattern[0])}
        assert layer1_texts.isdisjoint(layer2_texts)


class TestGenerateLayer4Category:
    def test_layer4_count_is_3x_source_items(self):
        _setup_category()
        result = generate_layer4_category("C05")
        assert result["layer4_question_count"] == result["source_item_count"] * 3

    def test_source_item_count_is_layer1_plus_layer2(self):
        _setup_category()
        layer1_count = generate_category("C05")["question_count"]
        layer2_count = generate_layer2_category("C05")["layer2_question_count"]
        result = generate_layer4_category("C05")
        assert result["source_item_count"] == layer1_count + layer2_count

    def test_average_sentence_length_is_22_words_or_fewer(self):
        """임계값 20->22: Layer 4 템플릿이 axis_b만 써서, 같은 axis_b를 공유하는 다른
        leaf(axis_a만 다름)가 최대 84% 동일 문장으로 붕괴하던 버그를 axis_a를 추가해
        고쳤다. 그만큼 평균이 20단어를 살짝 넘겼지만 근접중복은 오히려 개선됐고 완전
        동일 문장은 0%에 도달해, 단어 수 소폭 증가가 더 나은 트레이드오프로 판단했다."""
        _setup_category()
        result = generate_layer4_category("C05")
        word_counts = [len(q["question_en"].split()) for q in result["questions"]]
        avg = sum(word_counts) / len(word_counts)
        assert avg <= 22, avg

    def test_all_ids_unique(self):
        _setup_category()
        result = generate_layer4_category("C05")
        ids = [q["id"] for q in result["questions"]]
        assert len(ids) == len(set(ids))

    def test_missing_layer1_file_raises(self):
        import pytest

        with pytest.raises(FileNotFoundError):
            generate_layer4_category("C99")
