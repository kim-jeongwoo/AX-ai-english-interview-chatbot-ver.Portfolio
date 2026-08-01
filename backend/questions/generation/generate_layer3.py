"""
Layer 3 — 꼬리질문 체인 (Layer 2 × 5).

Layer 2(generate_layer2.py)가 만든 각 문항(108,300개)마다 5가지 probing 유형
(clarification/challenge/alternative_scenario/quantification/reflection)으로
꼬리질문을 만든다. Layer 2와 마찬가지로 단어 치환이 아니라 "질문을 던지는 방식"
자체가 다른 5개 통사 구조를 쓴다.

v1(최초 구현)은 부모의 CEFR 레벨·오프닝 패턴·문장 프레임 세 축을 각각 opening_marker+
level_verb+level_clause+frame_connector 네 슬롯으로 나눠 반영했는데, 그 결과 문장이
평균 39단어까지 길어져 근접중복 비율이 15%대로 Layer 1/2보다 높아졌다. 분해해보니
"부모 질문 반복"이 아니라 **구조적 접합부(opening_marker+frame_connector+level_clause)가
전체 단어의 44%**를 차지하는 게 원인이었다.

v2(이 버전)는 실제 면접관이 꼬리질문을 던질 때 방금 질문을 요약하지 않고 맥락을 전제로
짧게 이어간다는 점을 반영해 다음처럼 줄였다:
- {opening_marker} 완전 제거 — {level_verb}가 이미 (레벨, 패턴) 조합별로 16개 고유값을
  가지므로 패턴 정보를 따로 encoding할 필요가 없다(중복 슬롯이었다).
- {frame_connector}(문장, 6~8단어) → {frame_tag}(1~2단어 부사)로 축소.
- {concept}(seed 핵심 주제, 4~5단어) 제거.
- axis_a/axis_b 중 하나만 사용(probe별로 고정) — 둘 다 반복하지 않는다.
- {level_verb}는 5개 probe 전부에 반드시 포함시켜 패턴 정보가 소실되지 않도록 했다
  (v1에서도 지켰던 원칙을 v2에서도 유지 — 짧아졌다고 구별 신호를 빼면 Layer 2가 겪은
  버그가 재발한다).

이 조합만으로도 (레벨, 패턴, 프레임)의 모든 조합(4×4×5=80가지 중 실제 쓰이는 것)이
{level_verb}(16개 (레벨,패턴) 고유값) × {frame_tag}(5개 고유값) = 80가지로 전부
구별되므로, 슬롯을 줄여도 충돌 방지 효과는 그대로 유지된다.

원본 Layer 2 문장은 그대로 남기지 않고 5개 probe에 흡수된다 — 부모 문항 1개당 정확히
5개(6개 아님)의 Layer 3 문항이 나온다.

ID 체계: FUQ-POOL-{부모 Q-POOL ID}-{순번 1~5} — 원본 followups_c01.json의 FUQ- 네이밍과
겹치지 않도록 POOL을 끼워 넣었다.

입력: docs/questions/generated/{category}_layer2.json (Layer 2 출력)
출력: docs/questions/generated/{category}_layer3.json
"""
import json
from pathlib import Path
from typing import List

from questions.generation.config_loader import load_config
from questions.generation.generate_base import LEVEL_COMPLEXITY_SUFFIX, LEVEL_PATTERN_MID_PHRASE, OUTPUT_DIR
from questions.generation.generate_layer2 import _humanize
from questions.generation.korean_particle import get_particle

_probe_config = load_config("layer3_probes.json")
LAYER3_PROBES: dict = _probe_config["probes"]
LAYER3_PROBE_ORDER: List[str] = _probe_config["probe_order"]
FRAME_TAG: dict = _probe_config["frame_tag"]
FRAME_TAG_KO: dict = _probe_config["frame_tag_ko"]


def _fill_probe(
    probe_key: str, axis_a_human: str, axis_b_human: str,
    cefr_level: str, opening_pattern: str, sentence_frame: str,
) -> dict:
    """{level_verb}(레벨×패턴)와 {frame_tag}(프레임) 두 슬롯만으로 세 축을 전부 구별한다."""
    probe = LAYER3_PROBES[probe_key]
    axis_a_particle = get_particle(axis_a_human, "topic")
    axis_b_particle = get_particle(axis_b_human, "topic")

    level_clause = LEVEL_COMPLEXITY_SUFFIX[cefr_level]
    level_verb = LEVEL_PATTERN_MID_PHRASE[(cefr_level, opening_pattern)]
    frame_tag = FRAME_TAG[sentence_frame]
    frame_tag_ko = FRAME_TAG_KO[sentence_frame]

    question_en = probe["template_en"].format(
        axis_a=axis_a_human, axis_b=axis_b_human,
        level_verb=level_verb, level_clause=level_clause, frame_tag=frame_tag,
    )
    question_ko = probe["template_ko"].format(
        axis_a=axis_a_human, axis_a_particle=axis_a_particle,
        axis_b=axis_b_human, axis_b_particle=axis_b_particle,
        frame_tag_ko=frame_tag_ko,
    )
    return {"question_en": question_en, "question_ko": question_ko}


def generate_layer3_followups(layer2_question: dict) -> List[dict]:
    """layer2_question(Layer 2 문항) 1개로부터 5개의 꼬리질문을 생성한다."""
    axis_a_human = _humanize(layer2_question["axis_a_value"])
    axis_b_human = _humanize(layer2_question["axis_b_value"])

    followups = []
    for i, probe_key in enumerate(LAYER3_PROBE_ORDER, start=1):
        text = _fill_probe(
            probe_key, axis_a_human, axis_b_human,
            layer2_question["cefr_level"], layer2_question["opening_pattern"],
            layer2_question["sentence_frame"],
        )
        followup = dict(layer2_question)
        followup["id"] = f"FUQ-POOL-{layer2_question['id']}-{i}"
        followup["question_en"] = text["question_en"]
        followup["question_ko"] = text["question_ko"]
        followup["probe_type"] = probe_key
        followup["layer"] = 3
        followup["parent_id"] = layer2_question["id"]
        followups.append(followup)
    return followups


def generate_layer3_category(category: str) -> dict:
    """Layer 2 출력 파일을 읽어 카테고리 전체의 Layer 3 꼬리질문을 생성한다."""
    layer2_path = OUTPUT_DIR / f"{category}_layer2.json"
    if not layer2_path.exists():
        raise FileNotFoundError(
            f"Layer 2 출력이 없습니다: {layer2_path}. 먼저 generate_layer2.py로 {category}를 생성하세요."
        )

    layer2_data = json.loads(layer2_path.read_text(encoding="utf-8"))

    all_followups: List[dict] = []
    for layer2_question in layer2_data["questions"]:
        all_followups.extend(generate_layer3_followups(layer2_question))

    return {
        "category": category,
        "layer2_question_count": layer2_data["layer2_question_count"],
        "layer3_question_count": len(all_followups),
        "questions": all_followups,
    }


def save_layer3_category(category: str, result: dict) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / f"{category}_layer3.json"
    output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return output_path


def generate_and_save_layer3_category(category: str) -> Path:
    result = generate_layer3_category(category)
    return save_layer3_category(category, result)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("사용법: python -m questions.generation.generate_layer3 <카테고리(예: C04)>")
        sys.exit(1)

    target_category = sys.argv[1]
    path = generate_and_save_layer3_category(target_category)
    print(f"{target_category} Layer 3 생성 완료 -> {path}")
