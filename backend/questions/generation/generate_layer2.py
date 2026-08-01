"""
Layer 2 — axis 표현 다양화 기반 topic 변형 (×5).

Layer 1(generate_base.py)이 만든 각 base 문항은 axis_a_value/axis_b_value/CEFR 레벨이
고정되어 있고 문장 골격도 하나뿐이다. Layer 2는 그 axis 조합을 유지한 채, "질문을 던지는
방식" 자체가 다른 5개 통사 구조(narrative/hypothetical/comparative/cause_effect/
prioritization, templates.py의 LAYER2_SENTENCE_FRAMES)로 다시 써서 5개 변형을 만든다.
단어만 바꾸는 entity substitution이 아니라 문장 구조 자체를 바꾸는 것이 핵심이다.

원본 Layer 1 문장은 그대로 남기지 않고 5개 프레임에 흡수된다 — base 문항 1개당
정확히 5개(6개가 아님)의 Layer 2 문항이 나온다.

각 프레임은 "레벨/오프닝 패턴 무관 골격 + {opening_marker}(시작) + {level_verb}(중간) +
{level_clause}(끝)" 구조다. concept/axis_a/axis_b만 채우면 같은 leaf topic 안의 10개
Layer 1 base 문항(CEFR 4단계 × 오프닝 패턴)이 프레임 통과 후 전부 동일한 문장이 되어버리는
문제가 있었다. {opening_marker}(generate_base.py의 OPENING_MARKER)와 {level_clause}
(LEVEL_COMPLEXITY_SUFFIX)만으로는 문장이 20단어를 넘어가면 공유 접두사 비중이 커서
근접중복 판정을 여전히 피하지 못했다 — {level_verb}(LEVEL_PATTERN_MID_PHRASE)를 문장
중간에 추가로 넣어, 시작·중간·끝 세 지점에서 레벨/패턴 차이가 드러나도록 했다.

입력: docs/questions/generated/{category}_base.json (Layer 1 출력)
출력: docs/questions/generated/{category}_layer2.json
"""
import json
from pathlib import Path
from typing import List

from questions.generation.generate_base import (
    LEVEL_COMPLEXITY_SUFFIX,
    LEVEL_PATTERN_MID_PHRASE,
    OPENING_MARKER,
    OUTPUT_DIR,
    _humanize,
)
from questions.generation.korean_particle import get_particle
from questions.generation.templates import (
    LAYER2_FRAME_ORDER,
    LAYER2_SENTENCE_FRAMES,
    SEED_CORE_PHRASE,
)


def _seed_key_from_topic(topic: str, category: str, axis_a_value: str, axis_b_value: str) -> str:
    """topic_id(예: "C04-Q16-finance-data_residency")에서 "C04-Q16"을 뽑아낸다.

    카테고리 접두사와 axis 값 접미사를 알고 있으므로, 중간에 남는 부분이 seed_id다.
    (axis 값 자체가 하이픈을 포함하지 않는다는 전제 — AXIS_DEFINITIONS 전체가 그렇다.)
    """
    prefix = f"{category}-"
    suffix = f"-{axis_a_value}-{axis_b_value}"
    if not (topic.startswith(prefix) and topic.endswith(suffix)):
        raise ValueError(f"topic 형식이 예상과 다릅니다: {topic!r}")
    seed_id = topic[len(prefix): len(topic) - len(suffix)]
    return f"{category}-{seed_id}"


def _fill_frame(
    frame_key: str, concept: str, axis_a_human: str, axis_b_human: str,
    cefr_level: str, opening_pattern: str,
) -> dict:
    """레벨/오프닝 패턴 무관 골격에 시작({opening_marker})·중간({level_verb})·끝({level_clause})
    세 지점을 채운다. 셋 다 같은 방식(generate_base.py의 dict를 그대로 재사용)으로 처리한다 —
    level_clause는 LEVEL_COMPLEXITY_SUFFIX, opening_marker는 OPENING_MARKER,
    level_verb는 LEVEL_PATTERN_MID_PHRASE.
    """
    frame = LAYER2_SENTENCE_FRAMES[frame_key]
    axis_a_particle = get_particle(axis_a_human, "topic")
    level_clause = LEVEL_COMPLEXITY_SUFFIX[cefr_level]
    opening_marker = OPENING_MARKER[opening_pattern]
    level_verb = LEVEL_PATTERN_MID_PHRASE[(cefr_level, opening_pattern)]
    question_en = frame["template_en"].format(
        concept=concept, axis_a=axis_a_human, axis_b=axis_b_human, level_verb=level_verb,
        level_clause=level_clause, opening_marker=opening_marker,
    )
    question_ko = frame["template_ko"].format(
        concept=concept, axis_a=axis_a_human, axis_a_particle=axis_a_particle, axis_b=axis_b_human,
    )
    return {"question_en": question_en, "question_ko": question_ko}


def generate_layer2_variants(base_question: dict) -> List[dict]:
    """base_question(Layer 1 문항) 1개로부터 5개의 문장구조 변형을 생성한다."""
    seed_key = _seed_key_from_topic(
        base_question["topic"], base_question["category"],
        base_question["axis_a_value"], base_question["axis_b_value"],
    )
    concept = SEED_CORE_PHRASE.get(seed_key)
    if concept is None:
        raise KeyError(f"SEED_CORE_PHRASE에 {seed_key!r} 정의가 없습니다.")

    axis_a_human = _humanize(base_question["axis_a_value"])
    axis_b_human = _humanize(base_question["axis_b_value"])

    variants = []
    for i, frame_key in enumerate(LAYER2_FRAME_ORDER, start=1):
        text = _fill_frame(
            frame_key, concept, axis_a_human, axis_b_human,
            base_question["cefr_level"], base_question["opening_pattern"],
        )
        variant = dict(base_question)
        variant["id"] = f"{base_question['id']}-V{i}"
        variant["question_en"] = text["question_en"]
        variant["question_ko"] = text["question_ko"]
        variant["sentence_frame"] = frame_key
        variant["layer"] = 2
        variant["base_question_id"] = base_question["id"]
        variants.append(variant)
    return variants


def generate_layer2_category(category: str) -> dict:
    """Layer 1 출력 파일을 읽어 카테고리 전체의 Layer 2 변형을 생성한다."""
    layer1_path = OUTPUT_DIR / f"{category}_base.json"
    if not layer1_path.exists():
        raise FileNotFoundError(
            f"Layer 1 출력이 없습니다: {layer1_path}. 먼저 generate_base.py로 {category}를 생성하세요."
        )

    layer1_data = json.loads(layer1_path.read_text(encoding="utf-8"))

    all_variants: List[dict] = []
    for base_question in layer1_data["questions"]:
        all_variants.extend(generate_layer2_variants(base_question))

    return {
        "category": category,
        "layer1_question_count": layer1_data["question_count"],
        "layer2_question_count": len(all_variants),
        "questions": all_variants,
    }


def save_layer2_category(category: str, result: dict) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / f"{category}_layer2.json"
    output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return output_path


def generate_and_save_layer2_category(category: str) -> Path:
    result = generate_layer2_category(category)
    return save_layer2_category(category, result)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("사용법: python -m questions.generation.generate_layer2 <카테고리(예: C04)>")
        sys.exit(1)

    target_category = sys.argv[1]
    path = generate_and_save_layer2_category(target_category)
    print(f"{target_category} Layer 2 생성 완료 -> {path}")
