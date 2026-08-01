"""
질문 풀 베이스 생성 오케스트레이션.

parse_seed.py로 시드 질문(Q01~Q60)을 로드 → templates.py로 leaf topic(axis_A x axis_B
조합)을 생성 → leaf topic마다 10문항을 CEFR 레벨(A2/B1/B2/C1)에 3/3/2/2로, 오프닝
패턴(4종)에 3/3/2/2로 분산해 질문을 만든다. 이때 leaf 안에서 (레벨, 패턴) 조합 자체가
중복되지 않도록 배정한다(_assign_level_pattern_slots) — Layer 2가 이 조합을 구별
신호로 쓰기 때문에, 조합이 겹치면 Layer 2 결과가 완전히 동일해지는 문제가 있었다.
한국어 문장의 조사는 korean_particle.py로 선택한다.

이 스크립트는 LLM을 호출하지 않는 규칙 기반(rule-based) 베이스 생성기다. 실제 문장 품질은
향후 Claude API 연동으로 대체될 예정이며(AGENTS.md 참고), 여기서는 axis 조합 구조와
leaf topic 캡, CEFR 분산, 조사 처리가 올바르게 동작하는지 검증하기 위한 뼈대 데이터를 만든다.

출력: docs/questions/generated/{category}_base.json
"""
import json
import random
import zlib
from pathlib import Path
from typing import List

from questions.generation.config_loader import load_config
from questions.generation.korean_particle import attach_particle
from questions.generation.parse_seed import load_seed_questions_by_category
from questions.generation.templates import AXIS_DEFINITIONS, OPENING_PATTERNS, generate_leaf_topics

GENERATION_DIR = Path(__file__).resolve().parent
BACKEND_DIR = GENERATION_DIR.parent.parent
OUTPUT_DIR = BACKEND_DIR.parent / "docs" / "questions" / "generated"

CEFR_LEVELS = ["A2", "B1", "B2", "C1"]
CEFR_LEVEL_COUNTS = [3, 3, 2, 2]  # leaf당 10문항을 이 순서로 배분 (총합 10)

PATTERN_KEYS = ["experience_elicit", "methodology", "hypothetical", "opinion_judgment"]
PATTERN_COUNTS = [3, 3, 2, 2]  # OPENING_PATTERNS의 30/30/20/20% 캡과 동일 비율

# QUESTION_RULES.md 3절 카테고리 -> 파트 매핑 (config/category_mapping.json)
CATEGORY_PART_MAP = load_config("category_mapping.json")["category_part_map"]

_level_pattern_config = load_config("level_pattern_phrases.json")

# CEFR 레벨별 질문 복잡도 후행절 (QUESTION_RULES.md 4-1절 CEFR별 질문 복잡도 조절 참고)
LEVEL_COMPLEXITY_SUFFIX = _level_pattern_config["level_complexity_suffix"]

# 오프닝 패턴별 선행구 (PATTERN_KEYS와 1:1 대응). LEVEL_COMPLEXITY_SUFFIX와 동일한 방식으로
# Layer 2(generate_layer2.py)가 재사용한다 — 같은 leaf topic·같은 CEFR 레벨이라도 Layer 1
# 원본의 오프닝 패턴이 다르면 Layer 2 변형 문장도 달라지도록 하기 위함.
OPENING_MARKER = _level_pattern_config["opening_marker"]

# (cefr_level, opening_pattern) 조합별 중간부 동사구. level_clause(끝)만으로는 문장이 길어질수록
# 공유 접두사 비중이 커져 유사도가 잘 안 떨어지는 문제가 있어(예: Layer 2의 20단어 이상 문장),
# 문장 "중간"에도 레벨·패턴에 따라 달라지는 지점을 추가한다. 레벨이 올라갈수록 어휘가 복잡해지고
# (단순 동사 -> 부사 수반 동사 -> 등위 동사구), 같은 레벨 안에서는 패턴별로 다른 동사를 써서
# 어휘 자체도 겹치지 않게 한다. LEVEL_COMPLEXITY_SUFFIX/OPENING_MARKER와 같은 방식으로
# generate_layer2.py가 그대로 재사용한다.
# JSON은 tuple을 키로 쓸 수 없어 "LEVEL|PATTERN" 문자열로 저장되어 있다 — 여기서 다시 tuple 키로 복원한다.
LEVEL_PATTERN_MID_PHRASE = {
    tuple(key.split("|", 1)): phrase
    for key, phrase in _level_pattern_config["level_pattern_mid_phrase"].items()
}

# 약어·복합어·고유명사가 섞여 언더스코어->공백 치환만으로는 부자연스러운 axis 값의 표시용 라벨
# (예: "r_and_d" -> "R&D"). config/axis_display_labels.json에 없는 값은 _humanize()가
# 기존 방식(언더스코어->공백)으로 처리한다.
AXIS_DISPLAY_LABELS: dict = load_config("axis_display_labels.json")

JOB_ROLE = "dev"


def _stable_seed(*parts: str) -> int:
    """실행 프로세스와 무관하게 항상 같은 정수를 내는 시드 (내장 hash()는 문자열 해시 랜덤화로 재현 불가)."""
    return zlib.crc32("|".join(parts).encode("utf-8"))


def _assign_level_pattern_slots(topic_id: str) -> List[tuple]:
    """leaf 하나(10슬롯)에 (cefr_level, opening_pattern) 조합을 배정한다.

    4레벨 x 4패턴 = 16가지 조합 중 10개를 골라야 하는데, 예전처럼 레벨 시퀀스와 패턴
    시퀀스를 독립적으로 섞어서 zip하면 같은 (level, pattern) 조합이 leaf 안에서
    두 번 이상 나올 수 있었다(예: A2 슬롯 2개가 우연히 둘 다 methodology). 그러면
    Layer 2(axis 표현 다양화)에서 완전히 동일한 문장이 나오는 문제로 이어졌다.

    레벨 분산(3/3/2/2)과 패턴 분산(3/3/2/2) 마진은 그대로 지키면서 (level, pattern)
    조합 자체는 leaf 안에서 중복되지 않도록, Gale-Ryser 이분 그래프 구성 방식의 그리디를
    쓴다: 레벨을 하나씩 순서대로 처리하면서, 그 레벨에 필요한 개수만큼 "아직 여유가 가장
    많이 남은 패턴"부터 배정한다. 레벨 하나는 정확히 한 번만 처리되므로, 그 레벨 안에서
    고르는 패턴들은 항상 서로 다르다 — 즉 같은 (level, pattern) 조합은 절대 두 번 나오지
    않는다. 이 방식이 마진을 항상 정확히 지킬 수 있는지는 그래프 실현 이론(Gale-Ryser)으로
    보장되며, 혹시 마진 설정이 바뀌어 실현 불가능해지는 경우를 대비해 방어적으로 검증한다.
    """
    level_order = list(CEFR_LEVELS)
    random.Random(_stable_seed(topic_id, "level_order")).shuffle(level_order)

    level_needed = dict(zip(CEFR_LEVELS, CEFR_LEVEL_COUNTS))
    remaining_pattern = dict(zip(PATTERN_KEYS, PATTERN_COUNTS))

    assignment = []
    for level in level_order:
        candidates = list(PATTERN_KEYS)
        random.Random(_stable_seed(topic_id, "pattern_order", level)).shuffle(candidates)
        candidates.sort(key=lambda p: -remaining_pattern[p])  # 안정 정렬 -> 동률은 위에서 섞은 순서 유지

        needed = level_needed[level]
        chosen = candidates[:needed]
        for pattern in chosen:
            if remaining_pattern[pattern] <= 0:
                raise RuntimeError(
                    f"(level, pattern) 조합을 중복 없이 배정할 수 없습니다 — "
                    f"CEFR_LEVEL_COUNTS/PATTERN_COUNTS 마진이 실현 불가능한 조합일 수 있습니다."
                )
            remaining_pattern[pattern] -= 1
            assignment.append((level, pattern))

    if any(count != 0 for count in remaining_pattern.values()):
        raise RuntimeError(f"패턴 마진이 정확히 소진되지 않았습니다: {remaining_pattern}")

    random.Random(_stable_seed(topic_id, "final_shuffle")).shuffle(assignment)
    return assignment


def _humanize(axis_value: str) -> str:
    """axis 값을 문장에 넣을 사람이 읽기 좋은 형태로 바꾼다.

    대부분은 언더스코어를 공백으로만 바꿔도 자연스럽지만("data_residency" -> "data
    residency"), 약어·복합어·고유명사가 섞인 값은 그렇게 하면 부자연스럽게 풀린다
    ("r_and_d" -> "r and d", "in_house_dev_team" -> "in house dev team"). 그런
    값은 AXIS_DISPLAY_LABELS(config/axis_display_labels.json)에 사람이 다듬은
    표시용 라벨을 등록해두고 여기서 우선 사용한다. topic_id 등 ID 생성에는 항상
    원본 axis_value(raw)를 그대로 쓰므로, 이 함수는 오직 문장 표시용이다.
    """
    return AXIS_DISPLAY_LABELS.get(axis_value, axis_value.replace("_", " "))


def _build_question_en(axis_a_human: str, axis_b_human: str, pattern_key: str, level: str, template_index: int) -> str:
    templates = OPENING_PATTERNS[pattern_key]["templates"]
    template = templates[template_index % len(templates)]
    # 중간부(동사구)도 (레벨, 패턴)에 따라 달라지게 해서, 문장 끝의 level_clause 하나에만
    # 의존하지 않고 여러 지점에서 구별되도록 한다 (LEVEL_PATTERN_MID_PHRASE 재사용).
    mid_phrase = LEVEL_PATTERN_MID_PHRASE[(level, pattern_key)]
    context = f"{mid_phrase} {axis_a_human} in relation to {axis_b_human}"
    sentence = template.format(context=context)
    return sentence + LEVEL_COMPLEXITY_SUFFIX[level]


def _build_question_ko(axis_a_human: str, axis_b_human: str) -> str:
    # 조사는 axis_a_human 마지막 글자를 기준으로 판단해야 하므로, 여기서 바로 붙이고
    # 괄호 안의 axis_b_human은 조사 판단에 영향을 주지 않도록 뒤에 별도로 붙인다.
    return f"{attach_particle(axis_a_human, 'topic')} ({axis_b_human} 맥락에서) 어떻게 접근하시겠습니까?"


def _build_model_answer_keywords(axis_a_value: str, axis_b_value: str) -> List[str]:
    return [axis_a_value, axis_b_value]


def generate_questions_for_leaf(category_question_id: str, leaf: dict, id_counter: dict, category: str) -> List[dict]:
    """하나의 leaf topic에서 CEFR 4레벨에 걸쳐 10문항을 생성한다."""
    topic_id = leaf["topic_id"]
    axis_a_human = _humanize(leaf["axis_A"]["value"])
    axis_b_human = _humanize(leaf["axis_B"]["value"])

    level_pattern_slots = _assign_level_pattern_slots(topic_id)

    part = CATEGORY_PART_MAP[category]
    questions = []
    pattern_occurrence = {}  # pattern_key -> 이 leaf 내에서 몇 번째로 등장했는지 (템플릿 로테이션용)
    for level, pattern_key in level_pattern_slots:
        id_counter[level] = id_counter.get(level, 0) + 1
        seq = id_counter[level]
        # Q-POOL- 네임스페이스: 구형 수동 20문항(Q-DEV-, backend/evaluation/data/followups_c01.json)과
        # ID가 겹쳐 실제로 충돌했었다. SEQ도 3->4자리로 늘려 leaf당 다수 문항(카테고리당 최대 3,200개)의
        # 전역 유일성을 보장한다.
        question_id = f"Q-POOL-{category}-{level}-{seq:04d}"

        template_index = pattern_occurrence.get(pattern_key, 0)
        pattern_occurrence[pattern_key] = template_index + 1

        questions.append({
            "id": question_id,
            "category": category,
            "part": part,
            "job_role": JOB_ROLE,
            "cefr_level": level,
            "topic": topic_id,
            "axis_a_name": leaf["axis_A"]["name"],
            "axis_a_value": leaf["axis_A"]["value"],
            "axis_b_name": leaf["axis_B"]["name"],
            "axis_b_value": leaf["axis_B"]["value"],
            "question_en": _build_question_en(axis_a_human, axis_b_human, pattern_key, level, template_index),
            "question_ko": _build_question_ko(axis_a_human, axis_b_human),
            "explanation_ko": f"{axis_a_human} 및 {axis_b_human} 맥락에서의 이해와 실무 적용 능력을 평가한다.",
            "model_answer_keywords": _build_model_answer_keywords(leaf["axis_A"]["value"], leaf["axis_B"]["value"]),
            "follow_up_triggers": _build_model_answer_keywords(leaf["axis_A"]["value"], leaf["axis_B"]["value"]),
            "opening_pattern": pattern_key,
        })
    return questions


def generate_category(category: str) -> dict:
    """카테고리 하나(예: "C04")의 전체 베이스 질문을 생성한다."""
    seeds = load_seed_questions_by_category(category)
    if not seeds:
        raise ValueError(f"카테고리 {category!r}에 대한 시드 질문을 찾을 수 없습니다.")

    id_counter: dict = {}
    all_questions: List[dict] = []
    leaf_topic_total = 0

    for seed in seeds:
        category_question_id = f"{category}-{seed.id}"
        if category_question_id not in AXIS_DEFINITIONS:
            raise KeyError(f"AXIS_DEFINITIONS에 {category_question_id!r} 정의가 없습니다.")

        leaves = generate_leaf_topics(category_question_id)
        leaf_topic_total += len(leaves)
        for leaf in leaves:
            all_questions.extend(
                generate_questions_for_leaf(category_question_id, leaf, id_counter, category)
            )

    return {
        "category": category,
        "seed_question_count": len(seeds),
        "leaf_topic_count": leaf_topic_total,
        "question_count": len(all_questions),
        "questions": all_questions,
    }


def save_category(category: str, result: dict) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / f"{category}_base.json"
    output_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return output_path


def generate_and_save_category(category: str) -> Path:
    result = generate_category(category)
    return save_category(category, result)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("사용법: python -m questions.generation.generate_base <카테고리(예: C04)>")
        sys.exit(1)

    target_category = sys.argv[1]
    path = generate_and_save_category(target_category)
    print(f"{target_category} 생성 완료 -> {path}")
