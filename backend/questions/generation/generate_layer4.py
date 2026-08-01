"""
Layer 4 — 레지스터 패러프레이즈 (Layer 1 + Layer 2 × 3).

원본 계획(GENERATION_PLAN.md, git stash에만 남아있던 문서)의 4-1절은 "동의어 치환"
방식의 패러프레이즈가 문맥 의존성 때문에 실현 불가능하다고 이미 결론 내렸고, 대신
"미리 작성된 3종 템플릿 세트"를 권고했다. 이 파일은 그 권고안을 그대로 채택해
formal(격식체)/conversational(대화체)/technical_precise(기술 정밀체) 3종의 완전히
다른 문장 템플릿을 쓴다 — 단어를 바꾸는 게 아니라 레지스터 자체가 다른 문장 구조다.

Layer 3에서 검증된 원칙을 처음부터 적용한다(나중에 줄이지 않고 첫 설계부터 고정):
- {level_verb}((레벨,패턴) 조합별 16개 고유값)만으로 레벨×패턴 축을 전부 커버 —
  opening_marker 같은 중복 슬롯을 두지 않는다.
- {frame_tag}(1~2단어)는 Layer 2 입력에만 붙는다 — Layer 2는 sentence_frame이라는
  Layer 1에 없는 추가 축을 가지므로, 그 축을 반영하지 않으면 같은 (레벨,패턴)에서
  나온 5개 Layer 2 프레임 변형이 Layer 4에서 전부 동일해지는 축 누락 버그가
  재발한다. Layer 1 입력은 sentence_frame이 없으므로 frame_tag가 빈 문자열이며,
  그 자체로 Layer 2 입력분과 구별된다(선행 절 유무 차이).
  주의: 이 frame_tag는 Layer 3(꼬리질문)의 FRAME_TAG("By comparison, "/"As a result, "
  등 선행 답변을 전제하는 문구)를 재사용하지 않는다 — Layer 4는 메인 질문으로도 쓰이므로
  config/layer4_frame_tags.json에 별도로 정의한 오프너 안전 문구를 쓴다.
- {register_tag}(1~3단어)로 레지스터 축을 커버.
- concept 없음, axis_a/axis_b 중 axis_b 하나만 사용 — 부모 반복 없음.
- 목표 평균 문장 길이 20단어 이하를 첫 설계부터 목표로 잡았다(Layer 3처럼 나중에
  줄이는 게 아니라 애초에 짧게 구성).
- axis 값 표시는 generate_base.py의 _humanize()(config/axis_display_labels.json
  재사용)를 그대로 쓴다.

원본 Layer 1/Layer 2 문장은 그대로 남기지 않고 3개 레지스터에 흡수된다 — 부모
문항 1개당 정확히 3개(4개 아님)의 Layer 4 문항이 나온다.

ID 체계: {부모 ID}-{레지스터 접미사}(FORMAL/CONVERSATIONAL/TECHNICAL) — Q-POOL
원본 네임스페이스를 그대로 확장하므로 기존 ID와 충돌하지 않는다.

입력: docs/questions/generated/{category}_base.json (Layer 1) +
      docs/questions/generated/{category}_layer2.json (Layer 2)
출력: docs/questions/generated/{category}_layer4.json
"""
import json
from pathlib import Path
from typing import List

from questions.generation.config_loader import load_config
from questions.generation.generate_base import LEVEL_COMPLEXITY_SUFFIX, LEVEL_PATTERN_MID_PHRASE, OUTPUT_DIR, _humanize
from questions.generation.korean_particle import get_particle

_register_config = load_config("layer4_registers.json")
LAYER4_REGISTERS: dict = _register_config["registers"]
LAYER4_REGISTER_ORDER: List[str] = _register_config["register_order"]
REGISTER_ID_SUFFIX: dict = _register_config["register_id_suffix"]

# Layer 3의 FRAME_TAG("By comparison, "/"As a result, " 등)는 꼬리질문 맥락(선행 답변을
# 전제로 이어붙이는 문장)을 위해 설계된 것이라 메인 질문에는 부적절하다 — Layer 4는
# Layer 2를 감쌀 때도 항상 첫 질문으로 던져질 수 있으므로, Layer 4 전용의 오프너 안전
# 태그를 별도로 쓴다(comparative/cause_effect만 문구가 다르고 나머지 3개는 오프너로도
# 문제없어 동일 문구를 유지).
_layer4_tag_config = load_config("layer4_frame_tags.json")
LAYER4_FRAME_TAG: dict = _layer4_tag_config["frame_tag"]
LAYER4_FRAME_TAG_KO: dict = _layer4_tag_config["frame_tag_ko"]


def _fill_register(
    register_key: str, axis_a_human: str, axis_b_human: str, cefr_level: str, opening_pattern: str,
    sentence_frame: str = None,
) -> dict:
    """{level_verb}(레벨×패턴)와 {frame_tag}(Layer 2 입력에만, 프레임)로 두 축을,
    {register_tag}로 레지스터 축을, {axis_a}로 leaf topic 축을 커버한다.

    axis_a 없이 axis_b만 쓰면 같은 axis_b를 공유하는 leaf(다른 axis_a)가 전부 동일한
    문장으로 붕괴하는 버그가 있었다(카테고리 통합 기준 최대 84% 중복) — Layer 1/2가
    처음부터 axis_a+axis_b를 함께 쓰는 것과 동일한 원칙을 Layer 4에도 되살린다.
    """
    register = LAYER4_REGISTERS[register_key]
    axis_b_particle = get_particle(axis_b_human, "topic")

    level_clause = LEVEL_COMPLEXITY_SUFFIX[cefr_level]
    level_verb = LEVEL_PATTERN_MID_PHRASE[(cefr_level, opening_pattern)]
    frame_tag = LAYER4_FRAME_TAG[sentence_frame] if sentence_frame else ""
    frame_tag_ko = LAYER4_FRAME_TAG_KO[sentence_frame] if sentence_frame else ""

    question_en = register["template_en"].format(
        axis_a=axis_a_human, axis_b=axis_b_human, level_verb=level_verb, level_clause=level_clause,
        frame_tag=frame_tag, register_tag=register["register_tag"],
    )
    # register_tag는 frame_tag 뒤에 이어질 때를 대비해 소문자로 시작하게 정의해뒀다
    # (Layer 2 입력: frame_tag가 이미 대문자로 시작 + ", "로 끝남). Layer 1 입력은
    # frame_tag가 없어 문장이 소문자로 시작하게 되므로, 여기서 항상 첫 글자만 대문자화한다.
    question_en = question_en[:1].upper() + question_en[1:]
    question_ko = register["template_ko"].format(
        axis_a=axis_a_human, axis_b=axis_b_human, axis_b_particle=axis_b_particle,
        frame_tag_ko=frame_tag_ko, register_tag_ko=register["register_tag_ko"],
    )
    return {"question_en": question_en, "question_ko": question_ko}


def generate_layer4_variants(item: dict) -> List[dict]:
    """Layer 1 또는 Layer 2 문항 1개로부터 3개의 레지스터 변형을 생성한다."""
    axis_a_human = _humanize(item["axis_a_value"])
    axis_b_human = _humanize(item["axis_b_value"])
    sentence_frame = item.get("sentence_frame")  # Layer 1 입력에는 없음(None)

    variants = []
    for register_key in LAYER4_REGISTER_ORDER:
        text = _fill_register(
            register_key, axis_a_human, axis_b_human, item["cefr_level"], item["opening_pattern"], sentence_frame,
        )
        variant = dict(item)
        variant["id"] = f"{item['id']}-{REGISTER_ID_SUFFIX[register_key]}"
        variant["question_en"] = text["question_en"]
        variant["question_ko"] = text["question_ko"]
        variant["register"] = register_key
        variant["layer"] = 4
        variant["parent_id"] = item["id"]
        variant["source_layer"] = 2 if sentence_frame else 1
        variants.append(variant)
    return variants


def generate_layer4_category(category: str) -> dict:
    """Layer 1 + Layer 2 출력 파일을 읽어 카테고리 전체의 Layer 4 변형을 생성한다."""
    layer1_path = OUTPUT_DIR / f"{category}_base.json"
    layer2_path = OUTPUT_DIR / f"{category}_layer2.json"
    if not layer1_path.exists():
        raise FileNotFoundError(
            f"Layer 1 출력이 없습니다: {layer1_path}. 먼저 generate_base.py로 {category}를 생성하세요."
        )
    if not layer2_path.exists():
        raise FileNotFoundError(
            f"Layer 2 출력이 없습니다: {layer2_path}. 먼저 generate_layer2.py로 {category}를 생성하세요."
        )

    layer1_data = json.loads(layer1_path.read_text(encoding="utf-8"))
    layer2_data = json.loads(layer2_path.read_text(encoding="utf-8"))
    source_items = layer1_data["questions"] + layer2_data["questions"]

    all_variants: List[dict] = []
    for item in source_items:
        all_variants.extend(generate_layer4_variants(item))

    return {
        "category": category,
        "source_item_count": len(source_items),
        "layer4_question_count": len(all_variants),
        "questions": all_variants,
    }


def save_layer4_category(category: str, result: dict) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / f"{category}_layer4.json"
    output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return output_path


def generate_and_save_layer4_category(category: str) -> Path:
    result = generate_layer4_category(category)
    return save_layer4_category(category, result)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("사용법: python -m questions.generation.generate_layer4 <카테고리(예: C04)>")
        sys.exit(1)

    target_category = sys.argv[1]
    path = generate_and_save_layer4_category(target_category)
    print(f"{target_category} Layer 4 생성 완료 -> {path}")
