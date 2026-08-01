import json
import os
import random
from typing import List, Optional

from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from models.db_model import InterviewConfig, InterviewSession, QuestionAnswer, QuestionPool
from questions.generation.config_loader import load_config as load_generation_config

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.normpath(os.path.join(BASE_DIR, "..", "docs", "questions", "questions-config.json"))

# category_mapping.json: C01~C10 -> 연계 기업 파트(경험확인/역량검증/자기인식). "도입"은
# pool 생성 대상이 아니라 QUESTION_DEFAULTS의 고정 자기소개 문항으로만 존재한다.
CATEGORY_PART_MAP = load_generation_config("category_mapping.json")["category_part_map"]
PART_ORDER = ["경험확인", "역량검증", "자기인식"]
CEFR_ORDER = ["A2", "B1", "B2", "C1"]
# interview_configs.difficulty -> pool 조회 시작 CEFR 레벨. 매핑되지 않은 값(또는
# config/difficulty 미설정)은 A2부터 시작한다.
DIFFICULTY_START_LEVEL = {"easy": "A2", "medium": "B1", "hard": "B2"}

# C00: 공통 도입(자기소개) 질문. questions_pool(Q-POOL, C01~C10)과는 별개 네임스페이스
# (INTRO-)이며, 매 세션 첫 슬롯에 항상 고정으로 나간다 — axis 조합 기반이 아니라 팀
# dummy_data의 원본 문항(git show 2672cc3:docs/questions/questions-config.json)을 그대로 씀.
INTRO_QUESTIONS: List[dict] = load_generation_config("intro_questions.json")["questions"]


def _fill_role_placeholder(text: str, job_role: str) -> str:
    if job_role:
        return text.replace("{role}", job_role)
    return text.replace("{role} ", "").replace("{role}", "")

QUESTION_DEFAULTS = [
    {"part": "도입", "questionEN": "Please briefly introduce yourself.", "questionKR": "자기소개를 해주세요.", "pinnedSlot": None},
    {"part": "경험확인", "questionEN": "Tell me about your most significant project.", "questionKR": "가장 의미 있었던 프로젝트를 말씀해 주세요.", "pinnedSlot": None},
    {"part": "경험확인", "questionEN": "Describe working across different teams.", "questionKR": "다른 팀과 협업 경험을 설명해 주세요.", "pinnedSlot": None},
    {"part": "역량검증", "questionEN": "What is the most complex problem you solved?", "questionKR": "해결한 가장 복잡한 문제는 무엇인가요?", "pinnedSlot": None},
    {"part": "역량검증", "questionEN": "Describe a time a project did not go as planned.", "questionKR": "계획대로 되지 않은 프로젝트 경험을 말씀해 주세요.", "pinnedSlot": None},
    {"part": "자기인식", "questionEN": "Where do you see your English skills in 3 years?", "questionKR": "3년 후 영어 실력 목표는 무엇인가요?", "pinnedSlot": None},
]


def _with_range_defaults(cfg: dict) -> dict:
    """구버전 config(고정값)를 min~max 범위 설정으로 마이그레이션한다.

    - 공통질문 수: commonQuestionsMin/Max — 없으면 기존 interviewCount로 둘 다 채움
    - 꼬리질문 수(공통질문 1개당): followupsPerQuestionMin/Max — 기본 1~3
    - interviewCount/maxFollowupsPerInterview 키는 하위호환용으로 유지
    """
    count = cfg.get("interviewCount", 6)
    cfg.setdefault("commonQuestionsMin", count)
    cfg.setdefault("commonQuestionsMax", count)
    # min 0: 답변이 주제와 무관하면 꼬리질문 없이 다음 공통질문으로 넘어갈 수 있어야 한다
    cfg.setdefault("followupsPerQuestionMin", 0)
    cfg.setdefault("followupsPerQuestionMax", 3)
    # 합격 컷 (Phase 1: B1 하한 36 → B2 하한 51로 상향, 관리자 설정으로 조정)
    cfg.setdefault("passingScore", int(os.getenv("DEFAULT_PASSING_SCORE", "51")))
    return cfg


RANGE_KEYS = ("commonQuestionsMin", "commonQuestionsMax", "followupsPerQuestionMin", "followupsPerQuestionMax", "passingScore")


def load_config() -> dict:
    try:
        if os.path.exists(CONFIG_PATH):
            raw = json.load(open(CONFIG_PATH, "r", encoding="utf-8"))
            if raw.get("questions"):
                return _with_range_defaults({
                    "questions": [{"pinnedSlot": None, **q} for q in raw["questions"]],
                    "interviewCount": raw.get("interviewCount", 6),
                    "maxFollowupsPerInterview": raw.get("maxFollowupsPerInterview", 3),
                    **{k: raw[k] for k in RANGE_KEYS if k in raw},
                })
    except Exception as e:
        print(f"[Config] 로드실패: {e}")
    return _with_range_defaults({"questions": QUESTION_DEFAULTS, "interviewCount": 6, "maxFollowupsPerInterview": 3})

def save_config(questions: list, interview_count: int, max_followups: int, ranges: Optional[dict] = None):
    try:
        os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
        payload = {"questions": questions, "interviewCount": interview_count, "maxFollowupsPerInterview": max_followups}
        if ranges:
            payload.update({k: v for k, v in ranges.items() if k in RANGE_KEYS and v is not None})
        json.dump(_with_range_defaults(payload), open(CONFIG_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[Config] 저장실패: {e}")


FEEDBACK_CRITERIA_PATH = os.path.normpath(os.path.join(BASE_DIR, "..", "docs", "questions", "feedback-criteria.json"))

# 기본 피드백 기준 — 관리자가 [피드백 기준] 페이지에서 회사 방향에 맞게 수정한다
DEFAULT_FEEDBACK_CRITERIA = (
    "핵심 강점과 개선점은 다음 기준으로 작성한다:\n"
    "1. 구체성 — 상황·행동·수치화된 성과가 드러난 부분을 강점으로, 두루뭉술한 주장을 개선점으로 짚는다.\n"
    "2. 직무 적합성 — AI 기술 직군에 필요한 기술적 깊이와 문제 해결 과정을 우선 평가한다.\n"
    "3. 의사소통 — 논리적 흐름과 연결어 사용, 질문 의도에 맞는 답변 구조를 본다.\n"
    "4. 실행력 — 결과와 교훈(무엇을 배웠고 다음에 어떻게 다르게 할지)이 있는지 본다."
)


def load_feedback_criteria() -> str:
    try:
        if os.path.exists(FEEDBACK_CRITERIA_PATH):
            raw = json.load(open(FEEDBACK_CRITERIA_PATH, "r", encoding="utf-8"))
            if raw.get("criteria"):
                return str(raw["criteria"])
    except Exception as e:
        print(f"[FeedbackCriteria] 로드실패: {e}")
    return DEFAULT_FEEDBACK_CRITERIA


def save_feedback_criteria(criteria: str) -> None:
    os.makedirs(os.path.dirname(FEEDBACK_CRITERIA_PATH), exist_ok=True)
    json.dump({"criteria": criteria}, open(FEEDBACK_CRITERIA_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


async def count_pool_main_questions(db: AsyncSession) -> int:
    """공통질문으로 출제 가능한 pool 문항 수 (Layer 3 꼬리질문 체인 제외).

    관리자 설정에서 공통질문 수 상한 검증에 쓴다.
    """
    result = await db.execute(
        select(func.count(QuestionPool.id)).where(QuestionPool.layer != 3)
    )
    return int(result.scalar() or 0)


async def select_followup_from_pool(
    db: AsyncSession, session_id: int, root_question_id: Optional[str]
) -> Optional[dict]:
    """민재 Layer 3 꼬리질문 체인(FUQ-POOL)에서 다음 꼬리질문을 뽑는다.

    - root_question_id: 체인의 뿌리인 메인 질문의 question_id (Q-POOL-*).
      FUQ는 전부 메인 질문에 flat하게 매달려 있으므로(depth 무관 5개)
      깊이가 늘어도 같은 root로 조회한다.
    - 이 세션에서 이미 나간 question_id는 제외한다 (재사용 방지).
    - 후보가 없으면 None → 호출부가 규칙/LLM 생성으로 폴백.
    """
    if not root_question_id:
        return None
    used_result = await db.execute(
        select(QuestionAnswer.question_id).where(QuestionAnswer.session_id == session_id)
    )
    used_ids = {row[0] for row in used_result.fetchall() if row[0]}

    result = await db.execute(
        select(QuestionPool).where(
            QuestionPool.parent_id == root_question_id,
            QuestionPool.layer == 3,
        )
    )
    candidates = [q for q in result.scalars().all() if q.question_id not in used_ids]
    if not candidates:
        return None
    chosen = random.choice(candidates)
    return {
        "question_id": chosen.question_id,
        "question_text": chosen.question_text,
        "question_ko": chosen.question_ko,
    }

def select_questions(questions: list, count: int, job_role: str = "") -> List[dict]:
    slots = [None] * count
    unassigned = []
    for q in questions:
        slot = q.get("pinnedSlot")
        if slot is not None and 1 <= slot <= count:
            slots[slot - 1] = q
        else:
            unassigned.append(q)
    random.shuffle(unassigned)
    ui = 0
    result = []
    for i in range(count):
        q = dict(slots[i]) if slots[i] else (dict(unassigned[ui]) if ui < len(unassigned) else dict(QUESTION_DEFAULTS[i % len(QUESTION_DEFAULTS)]))
        if slots[i] is None and ui < len(unassigned):
            ui += 1
        if job_role:
            q["questionEN"] = q["questionEN"].replace("{role}", job_role)
            q["questionKR"] = q["questionKR"].replace("{role}", job_role)
        else:
            q["questionEN"] = q["questionEN"].replace("{role} ", "").replace("{role}", "")
            q["questionKR"] = q["questionKR"].replace("{role} ", "").replace("{role}", "")
        result.append(q)
    return result


async def select_pool_question(
    db: AsyncSession, session_id: int, category: str, cefr_level: str,
) -> Optional[dict]:
    """questions_pool에서 (category, cefr_level)에 해당하고 이 session_id에서
    아직 안 나간 question_id를 무작위로 하나 고른다.

    반복 방지는 "세션 내에서만" — questions_answers에서 같은 session_id로 이미 저장된
    question_id 목록(보통 20개 이하)을 조회해 제외한다. 재응시 등 세션을 넘나드는 이력
    추적은 하지 않는다(요구사항 확정 사항).

    일치하는 문항이 없으면(해당 category/level 조합이 이 세션에서 이미 다 나갔거나,
    category/level 조합 자체가 pool에 없는 경우) None을 반환한다.
    """
    used_result = await db.execute(
        select(QuestionAnswer.question_id).where(
            QuestionAnswer.session_id == session_id,
            QuestionAnswer.question_id.isnot(None),
        )
    )
    used_ids = [row[0] for row in used_result.all()]

    query = select(QuestionPool).where(
        QuestionPool.category == category,
        QuestionPool.cefr_level == cefr_level,
    )
    if used_ids:
        query = query.where(QuestionPool.question_id.notin_(used_ids))
    query = query.order_by(func.random()).limit(1)

    result = await db.execute(query)
    row = result.scalar_one_or_none()
    if row is None:
        return None

    return {
        "question_id": row.question_id,
        "question_text": row.question_text,
        "category": row.category,
        "cefr_level": row.cefr_level,
        "layer": row.layer,
        "axis_a_value": row.axis_a_value,
        "axis_b_value": row.axis_b_value,
        "topic_id": row.topic_id,
    }


def _category_groups_by_part() -> dict:
    groups = {part: [] for part in PART_ORDER}
    for category, part in CATEGORY_PART_MAP.items():
        groups.setdefault(part, []).append(category)
    for categories in groups.values():
        categories.sort()
    return groups


_PART_CATEGORY_GROUPS = _category_groups_by_part()


def _balanced_category_order(count: int) -> List[str]:
    """경험확인/역량검증/자기인식 파트를 고르게 순환하며 count개의 카테고리를 고른다.

    각 파트 내부에서는 카테고리를 순서대로 순환한다(예: 역량검증은 C01->C04->C06->C07->C09->C01->...).
    파트별 카테고리 수가 다르므로(경험확인 3, 역량검증 5, 자기인식 2) count가 3의 배수가
    아니거나 파트 카테고리 수보다 커도 각 파트는 독립적으로 순환해 계속 채운다.
    """
    part_cursors = {part: 0 for part in PART_ORDER}
    order = []
    for i in range(count):
        part = PART_ORDER[i % len(PART_ORDER)]
        categories = _PART_CATEGORY_GROUPS[part]
        order.append(categories[part_cursors[part] % len(categories)])
        part_cursors[part] += 1
    return order


async def select_pool_questions_for_session(
    db: AsyncSession, session_id: int, count: int, job_role: str = "",
) -> List[dict]:
    """questions_pool에서 이 세션의 메인 질문 count개를 뽑아 즉시 questions_answers에
    기록한다. 지금까지는 메인 질문 선택 시점에 아무것도 기록하지 않고 꼬리질문
    (POST /api/question) 시점에만 QuestionAnswer가 생겼는데, 이러면 select_pool_question()의
    세션 내 반복방지가 메인 질문 자체는 볼 수 없다 — 그래서 여기서 직접 기록한다.

    - CEFR 시작 레벨: session.config_id -> interview_configs.difficulty로 결정
      (easy->A2, medium->B1, hard->B2; config가 없거나 difficulty가 매핑에 없으면 A2)
    - 카테고리: category_mapping.json의 파트(경험확인/역량검증/자기인식)를 고르게 순환
      (_balanced_category_order)
    - 이번 호출(배치) 안에서 이미 뽑은 question_id는 다음 슬롯에서 제외한다 — DB 조회
      기반 반복방지가 아니라 메모리(used_ids)로 충분하다(select_pool_question과 달리
      이 함수는 하나의 호출 안에서 여러 슬롯을 연속으로 뽑기 때문).
    - Layer 3(FUQ-POOL-, 꼬리질문 체인)은 제외한다 — 문맥 없이 첫 질문으로 던지면
      "As a result, ..." 처럼 이전 답변을 전제하는 문장이 되어버린다. 메인 질문은
      Layer 1/2/4(직접 질문 + 서술체 변형)만 사용한다.
    - job_role({role} 치환)은 pool 문항에 플레이스홀더가 없어 적용하지 않는다.
    - 첫 슬롯(question_index=0)은 항상 C00 공통 도입(자기소개) 질문으로 고정한다 —
      pool에서 무작위로 뽑지 않는다. count가 1이면 도입 질문 하나만 반환한다.

    session_id가 존재하지 않으면 ValueError를 던진다(호출부에서 404로 변환).
    """
    session_result = await db.execute(select(InterviewSession).where(InterviewSession.id == session_id))
    session = session_result.scalar_one_or_none()
    if session is None:
        raise ValueError(f"session_id={session_id} 세션을 찾을 수 없습니다.")

    results: List[dict] = []
    pool_count = count

    if count >= 1 and INTRO_QUESTIONS:
        intro = INTRO_QUESTIONS[0]
        intro_en = _fill_role_placeholder(intro["questionEN"], job_role)
        intro_ko = _fill_role_placeholder(intro["questionKR"], job_role)
        db.add(QuestionAnswer(
            session_id=session_id,
            question_index=0,
            question_text=intro_en,
            is_followup=False,
            question_id=intro["id"],
        ))
        results.append({
            "questionEN": intro_en,
            "questionKR": intro_ko,
            "question_id": intro["id"],
            "category": "C00",
            "cefr_level": None,
            "axis_a_value": None,
            "axis_b_value": None,
        })
        pool_count = count - 1

    start_level = "A2"
    if session.config_id is not None:
        config_result = await db.execute(select(InterviewConfig).where(InterviewConfig.id == session.config_id))
        config = config_result.scalar_one_or_none()
        if config is not None:
            start_level = DIFFICULTY_START_LEVEL.get(config.difficulty, "A2")

    start_idx = CEFR_ORDER.index(start_level)
    level_cycle = CEFR_ORDER[start_idx:] + CEFR_ORDER[:start_idx]
    categories = _balanced_category_order(pool_count)

    used_ids = set()
    rows = []
    for i in range(pool_count):
        category = categories[i]
        level = level_cycle[i % len(level_cycle)]
        query = select(QuestionPool).where(
            QuestionPool.category == category,
            QuestionPool.cefr_level == level,
            QuestionPool.layer != 3,
        )
        if used_ids:
            query = query.where(QuestionPool.question_id.notin_(used_ids))
        query = query.order_by(func.random()).limit(1)

        result = await db.execute(query)
        row = result.scalar_one_or_none()
        if row is None:
            continue
        used_ids.add(row.question_id)
        rows.append(row)

    index_offset = len(results)
    for idx, row in enumerate(rows):
        db.add(QuestionAnswer(
            session_id=session_id,
            question_index=index_offset + idx,
            question_text=row.question_text,
            is_followup=False,
            question_id=row.question_id,
            topic_id=row.topic_id,
        ))
    await db.commit()

    results.extend(
        {
            "questionEN": row.question_text,
            "questionKR": row.question_ko or "",
            "question_id": row.question_id,
            "category": row.category,
            "cefr_level": row.cefr_level,
            "axis_a_value": row.axis_a_value,
            "axis_b_value": row.axis_b_value,
        }
        for row in rows
    )
    return results
