from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

import random

from pydantic import BaseModel

from database import get_db
from questions.schema import QuestionsConfig, QuestionsConfigUpdate
from questions.service import (
    count_pool_main_questions,
    load_config,
    load_feedback_criteria,
    save_config,
    save_feedback_criteria,
    select_pool_questions_for_session,
)

router = APIRouter(prefix="/questions")

@router.get("/config")
async def get_config(db: AsyncSession = Depends(get_db)):
    cfg = load_config()
    # 공통질문 수 설정 상한 = DB 보유 출제 가능 문항 수 (UI 검증용)
    cfg["poolQuestionCount"] = await count_pool_main_questions(db)
    # 꼬리질문 체인(Layer 3) 보유량 — 관리자 꼬리 질문 관리 화면 표시용
    from sqlalchemy import func as _func
    from models.db_model import QuestionPool as _QP
    from sqlalchemy.future import select as _select
    fuq_result = await db.execute(_select(_func.count(_QP.id)).where(_QP.layer == 3))
    cfg["fuqPoolCount"] = int(fuq_result.scalar() or 0)
    # 카테고리 코드(C01~C10, 민재 질문풀 체계) → 파트명 매핑 — UI 라벨 표기용
    from questions.generation.config_loader import load_config as _load_gen
    cfg["categoryPartMap"] = _load_gen("category_mapping.json")["category_part_map"]
    return cfg

@router.get("/select")
async def get_selected(session_id: int, job_role: str = "", count: int = 0, db: AsyncSession = Depends(get_db)):
    cfg = load_config()
    # 공통질문 수: 설정된 min~max 범위 내에서 세션 시작 시 결정되어 그 세션 동안 고정
    c_min = int(cfg.get("commonQuestionsMin", cfg["interviewCount"]))
    c_max = int(cfg.get("commonQuestionsMax", cfg["interviewCount"]))
    n = count or (random.randint(c_min, c_max) if c_max > c_min else c_min)
    try:
        questions = await select_pool_questions_for_session(db, session_id, n, job_role)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    # 한국어 문항에 영어로 남은 전문용어를 "한국어(English)"로 치환 (용어집 조회)
    from evaluation.glossary import weave_korean
    for q in questions:
        if q.get("questionKR"):
            q["questionKR"] = weave_korean(q["questionKR"])
    return {
        "questions": questions,
        "maxFollowupsPerInterview": cfg["maxFollowupsPerInterview"],
        "followupsPerQuestionMin": cfg["followupsPerQuestionMin"],
        "followupsPerQuestionMax": cfg["followupsPerQuestionMax"],
    }

@router.post("/config")
async def update_config(body: QuestionsConfigUpdate, db: AsyncSession = Depends(get_db)):
    if not body.questions or len(body.questions) < 1:
        raise HTTPException(status_code=400, detail="질문은 1개 이상이어야 합니다.")
    slots = [q.pinnedSlot for q in body.questions if q.pinnedSlot is not None]
    if len(slots) != len(set(slots)):
        raise HTTPException(status_code=400, detail="같은 슬롯에 두 개 이상 고정할 수 없습니다.")
    cfg = load_config()
    count = body.interviewCount or cfg["interviewCount"]
    followups = body.maxFollowupsPerInterview if body.maxFollowupsPerInterview is not None else cfg["maxFollowupsPerInterview"]

    ranges = {
        "commonQuestionsMin": body.commonQuestionsMin,
        "commonQuestionsMax": body.commonQuestionsMax,
        "followupsPerQuestionMin": body.followupsPerQuestionMin,
        "followupsPerQuestionMax": body.followupsPerQuestionMax,
        "passingScore": body.passingScore,
    }
    merged = {k: (v if v is not None else cfg.get(k)) for k, v in ranges.items()}
    if merged["passingScore"] is not None and not (1 <= merged["passingScore"] <= 100):
        raise HTTPException(status_code=400, detail="합격 컷은 1~100점 사이여야 합니다.")
    if merged["commonQuestionsMin"] > merged["commonQuestionsMax"]:
        raise HTTPException(status_code=400, detail="공통질문 최소값이 최대값보다 클 수 없습니다.")
    if merged["followupsPerQuestionMin"] > merged["followupsPerQuestionMax"]:
        raise HTTPException(status_code=400, detail="꼬리질문 최소값이 최대값보다 클 수 없습니다.")
    if merged["commonQuestionsMin"] < 1 or merged["followupsPerQuestionMin"] < 0:
        raise HTTPException(status_code=400, detail="설정값은 음수가 될 수 없습니다 (공통질문 최소 1개).")
    pool_count = await count_pool_main_questions(db)
    if pool_count and merged["commonQuestionsMax"] > pool_count:
        raise HTTPException(status_code=400, detail=f"공통질문 최대값은 DB 보유 문항 수({pool_count}개)를 넘을 수 없습니다.")

    questions = [q.dict() for q in body.questions]
    save_config(questions, count, followups, ranges=merged)
    return {"success": True, "questions": questions, "interviewCount": count, "maxFollowupsPerInterview": followups, **merged}

class FeedbackCriteriaUpdate(BaseModel):
    criteria: str


@router.get("/feedback-criteria")
async def get_feedback_criteria():
    """핵심 강점/개선점 작성 기준 (회사 방향) — 평가 프롬프트에 주입된다."""
    return {"criteria": load_feedback_criteria()}


@router.post("/feedback-criteria")
async def update_feedback_criteria(body: FeedbackCriteriaUpdate):
    if not body.criteria.strip():
        raise HTTPException(status_code=400, detail="기준 내용이 비어 있습니다.")
    save_feedback_criteria(body.criteria.strip())
    return {"success": True}


@router.get("/pool")
async def browse_pool(
    kind: str = "main",
    search: str = "",
    category: str = "",
    page: int = 1,
    size: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """질문 풀 브라우저 — 관리자 화면에서 보유 문항을 검색/카테고리별로 조회한다.

    kind: main(공통질문 후보, Layer≠3) | followup(꼬리질문 체인, Layer=3)
    100만 건 규모라 서버 페이지네이션 필수.
    """
    from sqlalchemy import func as _func
    from sqlalchemy.future import select as _select
    from models.db_model import QuestionPool as _QP

    size = max(1, min(size, 100))
    page = max(1, page)
    cond = [_QP.layer == 3] if kind == "followup" else [_QP.layer != 3]
    if category:
        cond.append(_QP.category == category)
    if search.strip():
        like = f"%{search.strip()}%"
        cond.append(_QP.question_text.ilike(like))

    total = (await db.execute(_select(_func.count(_QP.id)).where(*cond))).scalar() or 0
    rows = (await db.execute(
        _select(_QP).where(*cond).order_by(_QP.id).offset((page - 1) * size).limit(size)
    )).scalars().all()
    return {
        "total": int(total),
        "page": page,
        "size": size,
        "items": [
            {
                "question_id": q.question_id,
                "category": q.category,
                "cefr_level": q.cefr_level,
                "question_text": q.question_text,
                "question_ko": q.question_ko,
            }
            for q in rows
        ],
    }


import re as _re

def _parse_samples():
    import os
    base = os.path.normpath(os.path.join(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))), "..", "docs", "questions"))
    result = {}
    for fname in ["interview-question-guide-part1.md", "interview-question-guide-part2.md"]:
        fpath = os.path.join(base, fname)
        if not os.path.exists(fpath): continue
        c = open(fpath, encoding="utf-8").read()
        blocks = _re.split(r"\n### (Q\d+)\. ", c)
        for i in range(1,len(blocks),2):
            qid=blocks[i];body=blocks[i+1]
            qt=body.split("\n")[0].strip()
            s={};cur=None;cl=[]
            for line in body.split("\n")[1:]:
                m=_re.match(r"\*\*(A[12]|B[12]|C[12])\s*",line)
                if m:
                    if cur and cl:s[cur]=" ".join(" ".join(cl).split())
                    cur=m.group(1);cl=[]
                elif cur and line.strip() and line[:3]!="---":
                    cl.append(line.strip())
            if cur and cl:s[cur]=" ".join(" ".join(cl).split())
            if s:result[qid]={"question":qt,"samples":s}
    return result

_SC=None

@router.get("/samples")
async def get_samples():
    global _SC
    if _SC is None:_SC=_parse_samples()
    return _SC
