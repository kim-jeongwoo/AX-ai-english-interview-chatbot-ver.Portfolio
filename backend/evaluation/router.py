from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from database import get_db
from evaluation.evaluate_service import evaluate_answer
from evaluation.glossary import find_terms, glossary_prompt_lines, weave_korean
from evaluation.question_service import (
    FOLLOWUP_OFF_TOPIC,
    generate_followup_llm,
    generate_question,
    should_continue_followup,
)
from questions.service import load_config, select_followup_from_pool
from evaluation.schema import (
    EvaluateRequest,
    EvaluateResponse,
    QuestionRequest,
    QuestionResponse,
    STTResponse,
    SttTermsUpdate,
    TranslateRequest,
    TranslateResponse,
)
from evaluation.stt_correction import correct_transcript, load_stt_terms, save_stt_terms
from evaluation.stt_service import transcribe_audio
from evaluation.transcript_clean import answer_for_scoring, clean_transcript
from models.db_model import InterviewResult, InterviewSession, QuestionAnswer

router = APIRouter()


class EvaluateRequestWithUser(EvaluateRequest):
    user_id: Optional[int] = None
    session_id: Optional[int] = None


@router.post("/stt", response_model=STTResponse)
async def speech_to_text(
    audio: UploadFile = File(...),
    record_id: Optional[int] = Form(None),
    question: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
):
    # question: 현재 면접 질문 — initial_prompt에 주입해 전문용어 인식률 향상 (Phase A)
    raw_text, detected_language, duration_seconds, avg_logprob = await transcribe_audio(audio, question=question)
    # 용어 사전 기반 보수적 교정 — 원본은 raw_text/stt_text_raw로 그대로 보존
    text, corrections = correct_transcript(raw_text)

    if record_id is not None:
        result = await db.execute(select(QuestionAnswer).where(QuestionAnswer.id == record_id))
        qa = result.scalar_one_or_none()
        if qa is None:
            raise HTTPException(status_code=404, detail=f"record_id={record_id} 레코드를 찾을 수 없습니다.")
        qa.stt_text = text
        qa.stt_text_raw = raw_text if corrections else None
        await db.commit()

    return STTResponse(
        text=text,
        record_id=record_id,
        detected_language=detected_language,
        duration_seconds=duration_seconds,
        avg_logprob=avg_logprob,
        raw_text=raw_text,
        corrections=corrections,
    )


@router.get("/stt/terms")
async def get_stt_terms():
    """STT 전문용어 사전 — 관리자 화면에서 편집한다 (data/stt_terms.json)."""
    return {"terms": load_stt_terms()}


@router.post("/stt/terms")
async def update_stt_terms(body: SttTermsUpdate):
    cleaned = save_stt_terms(body.terms)
    if not cleaned:
        raise HTTPException(status_code=400, detail="용어 목록이 비어 있습니다.")
    return {"success": True, "count": len(cleaned)}


@router.post("/question", response_model=QuestionResponse)
async def get_question(request: QuestionRequest, db: AsyncSession = Depends(get_db)):
    """답변을 받아 다음 꼬리질문을 반환한다 (없으면 type="none").

    꼬리질문은 공통질문 1개당 min~max 범위(관리자 설정, 기본 1~3)에서 답변 내용에
    따라 유동 생성된다. 소스 우선순위:
    ① 로컬 LLM 문맥 생성 — 이전 Q&A와 "이미 물은 질문" 목록을 반영해 직전 답변의
       구체적 내용을 되묻는다 (주제 반복/모호한 질문 방지)
    ② questions_pool의 Layer 3 체인(FUQ-POOL, parent_id=체인 root) — 세션 내 미사용분
    ③ 기존 생성 로직 (Gemini → 키워드/PSM 규칙 폴백)
    parent_question_id: 명시값 > 방금 답변한 질문 id. 체인이 깊어져도 root 메인 질문
    id를 유지한다 (FUQ가 전부 메인 질문에 flat하게 매달린 구조라 root로 조회).
    """
    cfg = load_config()
    f_min = int(cfg.get("followupsPerQuestionMin", 1))
    f_max = int(cfg.get("followupsPerQuestionMax", 3))

    # 꼬리질문 생성에는 정제본 사용 (Phase B) — STT 이상 패턴(구절 무한 반복 등)이
    # 생성 프롬프트에 그대로 흡수되는 것을 차단. 원본은 요청 밖에서 보존된다.
    request.answer = clean_transcript(request.answer)[0]

    parent_question_id = request.parent_question_id or request.question_id

    # 답변 내용 + 체인 깊이 기반으로 추가 꼬리질문 여부 결정
    if not should_continue_followup(request.answer, request.followup_depth, f_min, f_max):
        return QuestionResponse(question="", record_id=None, type="none", parent_index=None)

    record_id = None
    parent_index = None
    question = None
    pool_question_id = None
    pool_question_ko = None

    # 반복 방지용: 이 세션에서 이미 나간 질문 텍스트 (체인 무관 전체 — 유사 주제 재출제 차단)
    asked_questions: list = [qa.question for qa in request.previous_qa]

    if request.session_id is not None:
        result = await db.execute(
            select(InterviewSession).where(InterviewSession.id == request.session_id)
        )
        if result.scalar_one_or_none() is None:
            raise HTTPException(status_code=404, detail=f"session_id={request.session_id} 세션을 찾을 수 없습니다.")
        asked_result = await db.execute(
            select(QuestionAnswer.question_text).where(QuestionAnswer.session_id == request.session_id)
        )
        asked_questions.extend(row[0] for row in asked_result.fetchall() if row[0])

    # ① 로컬 LLM 문맥 기반 생성 (직전 답변 참조 + 기출 주제 제외 + 관련성 게이트)
    question = await generate_followup_llm(request, asked_questions)

    # 관련성 게이트: 답변이 질문/AI 면접 주제와 무관 → 꼬리질문 없이 다음 공통질문으로
    # (풀/규칙 폴백도 타지 않는다 — 무관한 답변에 기계적으로 이어 묻는 것을 방지)
    if question == FOLLOWUP_OFF_TOPIC:
        return QuestionResponse(question="", record_id=None, type="none", parent_index=None)

    # ② 질문 DB(Layer 3 체인) 폴백
    if question is None and request.session_id is not None:
        pool_pick = await select_followup_from_pool(db, request.session_id, parent_question_id)
        if pool_pick is not None:
            question = pool_pick["question_text"]
            pool_question_id = pool_pick["question_id"]
            pool_question_ko = weave_korean(pool_pick.get("question_ko") or "") or None

    # ③ 기존 생성 로직 (Gemini → 규칙 기반)
    if question is None:
        question = await generate_question(request)

    if request.session_id is not None:
        if parent_question_id is not None:
            parent_result = await db.execute(
                select(QuestionAnswer.question_index).where(
                    QuestionAnswer.session_id == request.session_id,
                    QuestionAnswer.question_id == parent_question_id,
                )
            )
            parent_row = parent_result.first()
            if parent_row is not None:
                parent_index = parent_row[0]

        qa = QuestionAnswer(
            session_id=request.session_id,
            question_index=request.question_index,
            question_text=question,
            is_followup=True,
            question_id=pool_question_id,
            parent_question_id=parent_question_id,
        )
        db.add(qa)
        await db.commit()
        await db.refresh(qa)
        record_id = qa.id

    return QuestionResponse(
        question=question,
        record_id=record_id,
        type="followup",
        parent_index=parent_index,
        question_id=pool_question_id,
        question_ko=pool_question_ko,
    )


def _contains_hanja(text: str) -> bool:
    """CJK 한자(중국어 간체 포함) 포함 여부 — GLM(중국어 기반 모델)이 번역에
    한자를 섞는 문제 감지용. 한글/영문/숫자만 허용하고 U+4E00~U+9FFF를 잡는다."""
    return any("一" <= ch <= "鿿" for ch in text)


_TRANSLATE_SYSTEM = (
    "You are a translation engine. Output ONLY the Korean translation of the text "
    "between <text> tags. Never explain, never repeat instructions, never add anything else. "
    "Korean words must be written in Hangul only — never Chinese characters. "
    "If unsure of a Korean term, keep the English word."
)


def _looks_like_echo(source: str, result: str) -> bool:
    """모델이 번역 대신 지시문을 되풀이했는지 감지 (짧은 입력에서 발생)."""
    if not result:
        return True
    bad_markers = ("STRICT", "RULES", "translation engine", "<text>", "물론입니다", "다음은")
    if any(m in result for m in bad_markers):
        return True
    # 원문 대비 지나치게 긴 출력은 설명이 섞였을 가능성이 높다
    return len(result) > max(80, len(source) * 3)


def _strip_hanja_to_space(text: str) -> str:
    """최후 방어: 재번역 후에도 남은 한자를 제거한다 (앞뒤 공백 정리).

    GLM이 일부 전문용어를 끝내 한자로 쓰는 경우가 있어, 힌트 품질상
    한자 노출보다는 해당 글자 제거가 낫다.
    """
    out = "".join(" " if "一" <= ch <= "鿿" else ch for ch in text)
    return " ".join(out.split())


@router.post("/translate", response_model=TranslateResponse)
async def translate_to_korean(request: TranslateRequest):
    """영어 텍스트를 한국어로 번역한다 (로컬 LLM).

    개발/검증용 힌트 표시(NEXT_PUBLIC_DEV_KOREAN_HINTS)에서 질문/답변 해석에 쓴다.
    GLM이 한자를 섞으면 1회 재번역을 시도한다. 실패 시 빈 문자열 반환
    (힌트 기능이라 서비스 흐름을 막지 않음).
    """
    text = request.text.strip()
    if not text:
        return TranslateResponse(korean="")
    from evaluation.evaluate_service import get_nim_client
    import os as _os

    # 용어집 조회(추론 금지): 원문에 등장하는 전문용어의 확정 대역을 프롬프트에 주입
    matched_terms = find_terms(text)
    user_message = (
        glossary_prompt_lines(matched_terms)
        + f"<text>\n{text}\n</text>"
    )
    try:
        client = get_nim_client()
        result = ""
        for attempt in range(2):
            messages = [
                {"role": "system", "content": _TRANSLATE_SYSTEM},
                {"role": "user", "content": user_message},
            ]
            if attempt == 1 and result and _contains_hanja(result):
                # 한자가 섞인 초안을 주고 한글/영어로만 다시 쓰게 한다
                messages.append({"role": "assistant", "content": result})
                messages.append({"role": "user", "content": "Rewrite your translation. Replace every Chinese word with Hangul or the original English term. No Chinese characters."})
            response = await client.chat.completions.create(
                model=_os.getenv("LLM_MODEL", "glm4:9b"),
                messages=messages,
                max_tokens=1000,
                temperature=0.1,
                timeout=30.0,
            )
            result = (response.choices[0].message.content or "").strip()
            if _looks_like_echo(text, result):
                result = ""
                continue
            if not _contains_hanja(result):
                break
        if not result:
            return TranslateResponse(korean="")
        if _contains_hanja(result):
            result = _strip_hanja_to_space(result)
        # 용어집 후처리: 영어로 남은 전문용어를 "한국어(English)"로 결정적 치환
        result = weave_korean(result, matched_terms)
        return TranslateResponse(korean=result)
    except Exception:
        return TranslateResponse(korean="")


@router.post("/translate-en", response_model=TranslateResponse)
async def translate_to_english(request: TranslateRequest):
    """한국어 질문을 영어 면접 질문으로 번역한다 (공통질문 관리의 자동 번역).

    단방향(한글→영어): 결과는 편집 가능하며 한글 원문은 절대 건드리지 않는다.
    실패 시 빈 문자열 → 프론트가 수동 입력 폴백 안내.
    """
    text = request.text.strip()
    if not text:
        return TranslateResponse(korean="")
    from evaluation.evaluate_service import get_nim_client
    import os as _os
    try:
        client = get_nim_client()
        response = await client.chat.completions.create(
            model=_os.getenv("LLM_MODEL", "glm4:9b"),
            messages=[
                {"role": "system", "content": (
                    "You translate Korean job-interview questions into natural, professional English "
                    "interview questions. Reply with the English question only — no explanations, no quotes."
                )},
                {"role": "user", "content": text},
            ],
            max_tokens=200,
            temperature=0.2,
            timeout=30.0,
        )
        result = (response.choices[0].message.content or "").strip().strip('"')
        # 영어 질문 검증: 한글이 남아 있거나(미번역/설명 혼입) 지나치게 길면 실패 처리
        has_hangul = any("가" <= ch <= "힣" for ch in result)
        if not result or has_hangul or len(result) > 400:
            return TranslateResponse(korean="")
        return TranslateResponse(korean=result)
    except Exception:
        return TranslateResponse(korean="")


@router.post("/dev/sample-answers")
async def generate_sample_answers(request: TranslateRequest):
    """개발/검증용: 주어진 질문에 실제로 답하는 CEFR 수준별(A2/B1/B2/C1) 샘플 답변을
    로컬 LLM으로 생성한다. 고정 더미 답변(질문과 무관한 재탕) 대체용.

    실패 시 빈 dict 반환 — 프론트가 기존 폴백 샘플을 유지한다.
    """
    question = request.text.strip()
    if not question:
        return {"samples": {}}
    from evaluation.evaluate_service import get_nim_client
    import json as _json
    import os as _os
    import re as _re
    system = (
        "You write sample interview answers for testing an English interview system.\n"
        "Given an interview question, write 4 answers that DIRECTLY answer that question,\n"
        "one per CEFR level:\n"
        "- A2: 1-2 short simple sentences, basic vocabulary, may contain small grammar mistakes\n"
        "- B1: 2-3 sentences, everyday vocabulary, simple structure\n"
        "- B2: 3-4 sentences, clear structure with a concrete example\n"
        "- C1: 4-5 sentences, sophisticated vocabulary, a concrete situation, action and measurable result\n"
        'Return ONLY valid JSON: {"A2": "...", "B1": "...", "B2": "...", "C1": "..."}'
    )
    try:
        client = get_nim_client()
        response = await client.chat.completions.create(
            model=_os.getenv("LLM_MODEL", "glm4:9b"),
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": f"Interview question: {question}"},
            ],
            max_tokens=1500,
            temperature=0.4,
            timeout=60.0,
        )
        raw = (response.choices[0].message.content or "").strip()
        m = _re.search(r"\{[\s\S]*\}", raw)
        if not m:
            return {"samples": {}}
        data = _json.loads(m.group(0))
        samples = {}
        for k, v in data.items():
            if k not in ("A2", "B1", "B2", "C1"):
                continue
            # 모델이 {"A2": {"answer": "..."}} 처럼 중첩으로 줄 때가 있다
            if isinstance(v, dict):
                v = next((s for s in v.values() if isinstance(s, str) and s.strip()), "")
            if isinstance(v, str) and v.strip():
                samples[k] = v.strip()
        return {"samples": samples}
    except Exception:
        return {"samples": {}}


@router.post("/evaluate", response_model=EvaluateResponse)
async def evaluate(request: EvaluateRequestWithUser, db: AsyncSession = Depends(get_db)):
    # 채점 입력 정제 (Phase B): EVAL_ANSWER_SOURCE=clean(기본)이면 정제본으로 채점.
    # 원본(request.qa_list)은 그대로 두고 채점용 사본만 바꾼다 — 저장·표시는 원본 기준.
    cleaned_answers = [answer_for_scoring(qa.answer) for qa in request.qa_list]
    scoring_request = request.model_copy(deep=True)
    for qa, cleaned in zip(scoring_request.qa_list, cleaned_answers):
        qa.answer = cleaned
    result = await evaluate_answer(scoring_request)

    # 관리자 결과 화면용: 문항별 평가에 면접자 답변과 꼬리질문 여부를 함께 저장한다
    # (LLM 출력 순서는 qa_list 순서를 따르므로 인덱스로 매칭, 개수 불일치 시 안전 생략)
    enriched = []
    for i, e in enumerate(result.evaluations):
        item = e.model_dump()
        if i < len(request.qa_list):
            qa = request.qa_list[i]
            item["answer"] = qa.answer
            item["is_followup"] = qa.parent_question_id is not None
            item["question_id"] = qa.question_id
            item["answer_seconds"] = qa.answer_seconds
            # 전문용어 교정이 있었던 답변 — 관리자 화면에서 원본/교정 비교용 (Phase A)
            if qa.answer_raw and qa.answer_raw != qa.answer:
                item["answer_raw"] = qa.answer_raw
            # 정제본으로 채점된 답변 — 원본/정제본 비교용 (Phase B)
            if cleaned_answers[i] != qa.answer:
                item["answer_clean"] = cleaned_answers[i]
        enriched.append(item)

    record = InterviewResult(
        session_id=request.session_id,
        user_id=request.user_id,
        total_score=result.total_score,
        cefr_grade=result.cefr_grade,
        cefr_label=result.cefr_label,
        evaluations=enriched,
        strengths=result.strengths,
        weaknesses=result.weaknesses,
        # 미측정 항목은 저장하지 않고(None 제외), 사용 가중치/영어 비율을 메타로 동봉
        # (UI가 '_' 접두 키는 차트에서 제외하고 가중치 표기에 사용)
        score_breakdown=(
            {
                **result.score_breakdown.model_dump(exclude_none=True),
                "_weights": result.weights_used,
                "_english_ratio": result.english_ratio,
                "_unmeasured": result.unmeasured_metrics,
            }
            if result.score_breakdown
            else None
        ),
    )
    db.add(record)
    await db.commit()

    return result
