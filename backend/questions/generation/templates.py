"""
axis 조합형 leaf topic 생성 (QUESTION_RULES_v2.md 3~11절 기반).

topic을 사람이 나열하는 flat list로 관리하지 않고, 시드 질문(Q01~Q60)마다
axis_A × axis_B 두 축을 정의해 조합만으로 leaf topic을 생성한다.
`topic_id = "{category}-{seed_id}-{axis_A 값}-{axis_B 값}"`.

axis 정의·오프닝 패턴·Layer 2 문장 프레임은 콘텐츠성 데이터라 이 파일에 리터럴로 두지 않고
`config/*.json`으로 분리했다(merge 전 하드코딩 제거 방침). 이 모듈은 그 JSON을 로드해
기존과 동일한 런타임 자료구조(AXIS_DEFINITIONS 등)를 만들기만 한다 — 로직은 그대로다.

AXIS_DEFINITIONS의 키는 "C01-Q01" 형태(category-seed_question_id)이며,
QUESTION_RULES_v2.md에 문서화된 60개 질문 전체를 담고 있다.
"""
import itertools
from typing import Dict, List

from questions.generation.config_loader import load_config

_axis_config = load_config("axis_definitions.json")

# 기존 코드가 기대하는 형태(axis_A/axis_B, 대문자 키)로 재구성한다 — JSON은 axis_a/axis_b로
# 저장되어 있지만(가독성), 파이썬 쪽 자료구조 이름은 바꾸지 않아 호출부 영향이 없다.
AXIS_DEFINITIONS: Dict[str, dict] = {
    key: {
        "axis_A": {"name": entry["axis_a"]["name"], "values": entry["axis_a"]["values"]},
        "axis_B": {"name": entry["axis_b"]["name"], "values": entry["axis_b"]["values"]},
    }
    for key, entry in _axis_config.items()
}

SEED_CORE_PHRASE: Dict[str, str] = {key: entry["core_phrase"] for key, entry in _axis_config.items()}

# 오프닝 패턴 4종 (QUESTION_RULES.md 8-1절 캡: 30/30/20/20%, CEFR 전체 합산 기준과 별개로
# 카테고리×CEFR 조합 내에서 이 비율을 넘지 않도록 생성 시 강제한다)
OPENING_PATTERNS: Dict[str, dict] = load_config("opening_patterns.json")

# Layer 2 문장 프레임 5종. 단어 치환이 아니라 "질문을 던지는 방식" 자체를 바꾸는 것이 목적이라,
# 5개 모두 서로 다른 통사 구조를 쓴다. {concept}은 SEED_CORE_PHRASE, {axis_a}/{axis_b}는
# axis 값을 사람이 읽을 수 있게 바꾼 문자열(공백 치환)을 그대로 받는다.
# {axis_a_particle}은 한국어 조사(korean_particle.get_particle)로 채워진다.
#
# {level_clause}: "레벨 무관 골격 + 레벨별 종속절" 2단 구조의 후자에 해당하는 슬롯.
# generate_base.py의 LEVEL_COMPLEXITY_SUFFIX를 그대로 재사용해 채운다(generate_layer2.py에서 주입).
# A2는 빈 문자열이라 골격만 남고, B1/B2/C1은 레벨별 종속절이 그대로 덧붙는다.
#
# {opening_marker}: 같은 원리를 오프닝 패턴에도 적용한 선행구 슬롯. generate_base.py의
# OPENING_MARKER를 재사용해 채운다. 문장 맨 앞에 붙는 구조라 프레임 본문은 소문자로 시작하게
# 고쳤다(마커가 항상 값을 채우고 대문자로 시작 + ", "로 끝나므로 한 문장처럼 자연스럽게 이어짐).
#
# {level_verb}: 문장 "중간부"에도 (레벨, 패턴) 조합에 따라 달라지는 지점을 추가한 슬롯.
# generate_base.py의 LEVEL_PATTERN_MID_PHRASE를 재사용해 채운다. level_clause(끝)만으로는
# 문장이 20단어 넘게 길어질 때 공유 접두사 비중이 커서 유사도가 잘 안 떨어지는 문제가 있었는데,
# opening_marker(시작) + level_verb(중간) + level_clause(끝) 세 지점으로 늘려서 해결한다.
# level_clause + opening_marker + level_verb 세 슬롯이 모두 있어야, 같은 leaf topic·같은
# 프레임 안에서 레벨/오프닝 패턴이 다른 Layer 1 base 문항 10개가 전부 다른 문장으로 나온다.
_layer2_config = load_config("layer2_frames.json")
LAYER2_SENTENCE_FRAMES: Dict[str, dict] = _layer2_config["frames"]
LAYER2_FRAME_ORDER: List[str] = _layer2_config["frame_order"]


def generate_leaf_topics(category_question_id: str) -> List[dict]:
    """category_question_id(예: "C01-Q01")의 axis_A × axis_B 조합으로 leaf topic 목록을 생성한다."""
    if category_question_id not in AXIS_DEFINITIONS:
        raise KeyError(f"AXIS_DEFINITIONS에 없는 질문 ID: {category_question_id!r}")

    axes = AXIS_DEFINITIONS[category_question_id]
    axis_a, axis_b = axes["axis_A"], axes["axis_B"]

    leaves = []
    for a_val, b_val in itertools.product(axis_a["values"], axis_b["values"]):
        leaves.append({
            "topic_id": f"{category_question_id}-{a_val}-{b_val}",
            "category_question_id": category_question_id,
            "axis_A": {"name": axis_a["name"], "value": a_val},
            "axis_B": {"name": axis_b["name"], "value": b_val},
        })
    return leaves


def leaf_topic_count(category_question_id: str) -> int:
    """axis_A × axis_B 조합 수(leaf topic 총수)를 반환한다."""
    axes = AXIS_DEFINITIONS[category_question_id]
    return len(axes["axis_A"]["values"]) * len(axes["axis_B"]["values"])


def category_leaf_topic_count(category: str) -> int:
    """카테고리(예: "C04")에 속한 모든 시드 질문의 leaf topic 총수를 합산한다."""
    return sum(
        leaf_topic_count(key)
        for key in AXIS_DEFINITIONS
        if key.startswith(f"{category}-")
    )
