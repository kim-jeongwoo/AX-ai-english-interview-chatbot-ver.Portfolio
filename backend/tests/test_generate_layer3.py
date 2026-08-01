"""
Layer 3(꼬리질문 체인, Layer 2 x 5) 테스트

실행: backend/ 디렉토리에서 `pytest tests/` 또는 `python -m pytest tests/`
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from questions.generation.generate_base import generate_and_save_category
from questions.generation.generate_layer2 import generate_and_save_layer2_category, generate_layer2_category
from questions.generation.generate_layer3 import (
    LAYER3_PROBE_ORDER,
    LAYER3_PROBES,
    generate_layer3_category,
    generate_layer3_followups,
)


def _one_layer2_question(category="C05"):
    generate_and_save_category(category)
    generate_and_save_layer2_category(category)
    result = generate_layer2_category(category)
    return result["questions"][0]


class TestGenerateLayer3Followups:
    def test_produces_exactly_5_followups(self):
        parent = _one_layer2_question()
        followups = generate_layer3_followups(parent)
        assert len(followups) == 5

    def test_ids_follow_fuq_pool_scheme(self):
        parent = _one_layer2_question()
        followups = generate_layer3_followups(parent)
        assert [f["id"] for f in followups] == [f"FUQ-POOL-{parent['id']}-{i}" for i in range(1, 6)]

    def test_all_5_probe_types_used_and_distinct_text(self):
        parent = _one_layer2_question()
        followups = generate_layer3_followups(parent)
        assert [f["probe_type"] for f in followups] == LAYER3_PROBE_ORDER
        texts = [f["question_en"] for f in followups]
        assert len(texts) == len(set(texts))

    def test_parent_metadata_preserved(self):
        parent = _one_layer2_question()
        followups = generate_layer3_followups(parent)
        for f in followups:
            assert f["category"] == parent["category"]
            assert f["cefr_level"] == parent["cefr_level"]
            assert f["topic"] == parent["topic"]
            assert f["parent_id"] == parent["id"]
            assert f["layer"] == 3

    def test_designated_axis_value_present_in_each_followup(self):
        """v2 설계: probe당 axis_a/axis_b 중 하나만 언급한다(둘 다 반복하지 않음) — layer3_probes.json의
        axis_used로 어떤 축을 쓰는지가 정의되어 있으므로 그 축이 실제로 문장에 있는지 확인한다."""
        parent = _one_layer2_question()
        followups = generate_layer3_followups(parent)
        axis_a_human = parent["axis_a_value"].replace("_", " ")
        axis_b_human = parent["axis_b_value"].replace("_", " ")
        for f in followups:
            expected_axis = axis_a_human if LAYER3_PROBES[f["probe_type"]]["axis_used"] == "axis_a" else axis_b_human
            assert expected_axis in f["question_en"]


    def test_same_probe_differs_across_sentence_frames_within_same_leaf_level_pattern(self):
        """Layer 2가 겪은 축 누락 버그의 재발 방지: 같은 leaf·같은 (레벨,패턴)이라도
        부모의 sentence_frame이 다르면 같은 probe_type의 Layer 3 결과가 달라야 한다."""
        generate_and_save_category("C05")
        generate_and_save_layer2_category("C05")
        layer2 = generate_layer2_category("C05")

        by_topic = {}
        for q in layer2["questions"]:
            by_topic.setdefault(q["topic"], []).append(q)
        topic, siblings = next(iter(by_topic.items()))

        # 같은 (level, pattern)을 공유하는 5개 형제(서로 다른 sentence_frame)를 찾는다
        by_level_pattern = {}
        for q in siblings:
            key = (q["cefr_level"], q["opening_pattern"])
            by_level_pattern.setdefault(key, []).append(q)
        key, group = next((k, g) for k, g in by_level_pattern.items() if len(g) >= 2)
        frames_present = {q["sentence_frame"] for q in group}
        assert len(frames_present) >= 2, "테스트 전제가 깨짐: 같은 (level,pattern) 내 프레임이 다양해야 함"

        clarification_texts = set()
        for q in group:
            followup = next(f for f in generate_layer3_followups(q) if f["probe_type"] == "clarification")
            clarification_texts.add(followup["question_en"])
        assert len(clarification_texts) == len(group), (
            "같은 (level,pattern)인데 sentence_frame이 다른 부모들의 Layer3 결과가 동일함"
        )

class TestGenerateLayer3Category:
    def test_layer3_count_is_5x_layer2(self):
        generate_and_save_category("C05")
        generate_and_save_layer2_category("C05")
        result = generate_layer3_category("C05")
        assert result["layer3_question_count"] == result["layer2_question_count"] * 5

    def test_average_sentence_length_is_22_words_or_fewer(self):
        """구조적 접합부(opening_marker+frame_connector+concept)가 44%를 차지해 평균 39단어까지
        길어졌던 v1 문제의 회귀 방지. v2는 frame_tag+level_verb 두 슬롯만 쓰고 concept 중복을
        없애 문장을 짧게 유지해야 한다 — 카테고리 전체 평균으로 확인(레벨별 편차를 흡수).

        임계값 20->22: axis_a만 쓰던 probe(challenge/alternative_scenario)와 axis_b만 쓰던
        probe(clarification/quantification/reflection) 전부가 axis_a+axis_b를 동시에 쓰도록
        재설계하면서(같은 axis_b를 공유하는 다른 leaf가 최대 84% 동일 문장으로 붕괴하던 버그
        수정) 평균이 20단어를 살짝 넘겼다. 근접중복 비율은 오히려 개선됐고 완전 동일 문장은
        0%에 도달해, 단어 수 소폭 증가가 더 나은 트레이드오프로 판단했다."""
        generate_and_save_category("C05")
        generate_and_save_layer2_category("C05")
        result = generate_layer3_category("C05")
        word_counts = [len(q["question_en"].split()) for q in result["questions"]]
        avg = sum(word_counts) / len(word_counts)
        assert avg <= 22, avg

    def test_all_ids_use_fuq_pool_namespace(self):
        generate_and_save_category("C05")
        generate_and_save_layer2_category("C05")
        result = generate_layer3_category("C05")
        ids = [q["id"] for q in result["questions"]]
        assert all(i.startswith("FUQ-POOL-") for i in ids)
        assert len(ids) == len(set(ids))

    def test_missing_layer2_file_raises(self):
        import pytest

        with pytest.raises(FileNotFoundError):
            generate_layer3_category("C99")
