import json
import os
import pathlib
import re

from fastapi import HTTPException
from openai import AsyncOpenAI
from pydantic import ValidationError

from evaluation import scoring_rules
from evaluation.schema import EvaluateRequest, EvaluateResponse, EvaluationItem, ScoreBreakdown


_nim_client: AsyncOpenAI | None = None

SCORE_WEIGHTS = {
    "fluency": 0.20,
    "content_organization": 0.20,
    "grammar": 0.15,
    "complexity": 0.15,
    "vocabulary": 0.10,
    "pronunciation": 0.10,
    "response_length": 0.05,
    "speech_rate": 0.03,
    "intonation": 0.02,
}

# ── Phase 1 채점 공정성 ─────────────────────────────────────
# 측정 불가 항목은 고정값으로 점수를 주지 않는다:
# - 억양: 피치 분석 미구현 → 기본 제외 (env로 조정, 오디오 분석 도입 시 복원)
# - 발음/말속도: 음성 답변의 Whisper 실측(avg_logprob, 오디오 길이 기반 WPM).
#   음성 답변이 하나도 없으면 그 결과에서는 미측정으로 제외.
# 제외된 항목의 가중치는 측정된 항목들에 비례 재분배된다.
SCORING_EXCLUDED_METRICS = {
    m.strip() for m in os.getenv("SCORING_EXCLUDED_METRICS", "intonation").split(",") if m.strip()
}

# 언어(영어 사용) 의존 항목 — 답변의 영어 비율을 곱해 감점한다 (한국어만 답하면 0점)
LANGUAGE_DEPENDENT_METRICS = {"fluency", "grammar", "complexity", "vocabulary", "pronunciation", "speech_rate"}
# 영어 비율이 이 값 미만이면 개선점에 '영어 미사용' 문구를 강제로 덧붙인다
ENGLISH_RATIO_WEAKNESS_THRESHOLD = float(os.getenv("ENGLISH_RATIO_WEAKNESS_THRESHOLD", "0.8"))

# 합격 컷 기본값 (관리자 면접 설정 passingScore로 재정의) — B1 하한(36)이 지나치게
# 낮다는 팀 피드백에 따라 B2 하한(51)으로 상향
DEFAULT_PASSING_SCORE = int(os.getenv("DEFAULT_PASSING_SCORE", "51"))

# 말속도: WPM → 점수 (적정 110~160 구간이 만점, 과속/과저속 감점)
SPEECH_RATE_POINTS = [(40, 20), (70, 40), (90, 60), (110, 90), (130, 100), (160, 100), (190, 70), (230, 40)]
# 발음: Whisper 평균 로그확률 → 점수 (신뢰도 근사 — 명료한 발화일수록 0에 가까움)
PRONUNCIATION_POINTS = [(-1.5, 20), (-1.0, 40), (-0.7, 60), (-0.45, 80), (-0.25, 95), (-0.1, 100)]


def _english_ratio_of(text: str) -> float:
    """답변 텍스트의 영어 사용 비율(0~1) — 영어 단어 수 / (영어 단어 + 한글 어절)."""
    en = len(re.findall(r"[A-Za-z']+", text))
    ko = len(re.findall(r"[가-힣]+", text))
    if en + ko == 0:
        return 1.0
    return en / (en + ko)

CEFR_GRADE_TABLE = [
    (20, "A1", "탈락"),
    (35, "A2", "탈락"),
    (50, "B1", "합격"),
    (70, "B2", "합격"),
    (85, "C1", "합격"),
    (100, "C2", "합격"),
]


def get_nim_client() -> AsyncOpenAI:
    global _nim_client

    if _nim_client is not None:
        return _nim_client

    _nim_client = AsyncOpenAI(
        base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"),
        api_key=os.getenv("LLM_API_KEY", "ollama"),
        timeout=100.0,
        # OpenAI SDK 자체 재시도를 끈다 — 아래 evaluate_answer()의 재시도 루프와
        # 중첩되면 timeout(100s) x sdk 내부 재시도 x 외부 재시도로 지연이 배가된다.
        max_retries=0,
    )
    return _nim_client


def _load_content_organization_section() -> str:
    """영역 9(내용구성) 채점 기준만 통째로 추출한다 — 4000자 제한 없이 전체 포함.

    LLM이 판단해야 할 유일한 영역(문법 제외)이라, 이 영역만큼은
    STAR 구조·연결어 등급 예시까지 잘리지 않고 전달돼야 한다.
    """
    base = pathlib.Path(__file__).parent.parent.parent
    candidates = [
        base / "docs" / "cefr" / "AI_영어_면접_평가_기준 (2).md",
        base / "docs" / "cefr" / "AI_영어_면접_평가_기준.md",
    ]
    for p in candidates:
        if not p.exists():
            continue
        content = p.read_text(encoding="utf-8")
        m = re.search(r"### 영역 9\. 내용구성.*?(?=\n---\n\s*## 4\.)", content, re.DOTALL)
        if m:
            return m.group(0).strip()
    return ""


_content_org_doc = _load_content_organization_section()

SYSTEM_PROMPT = f"""You are an AI English interview evaluator for 연계 기업 AI technical roles.

You must judge ONLY two things: grammar correctness and content organization quality.
All other scoring dimensions (fluency, complexity, vocabulary, response length, pronunciation,
speech rate, intonation) are computed separately by code — do not attempt them.

## 1. Grammar (find ONLY these 6 error types across all answers combined)
1. Subject-verb agreement errors
2. Missing or incorrect articles (a/an/the)
3. Tense errors
4. Preposition errors
5. Verb form errors
6. Modal verb errors

DO NOT flag as errors:
- Casual spoken-style sentence fragments without a main verb (e.g. "Training on GPU now.") - normal spoken English
- AI/ML technical terms and phrasing (e.g. "fine-tune the model", "run inference", "on GPU", "on CPU") - standard technical usage
- Filler words (um, uh, well)

Score using: grammar_score = (clauses without error / total clauses) * 100, rounded to nearest int.
Estimate this ratio based on the errors you find relative to the total number of clauses across all answers.

## 2. Content Organization (내용구성) — score 0-100
{_content_org_doc}

### Calibration for non-technical categories (leadership, collaboration, business strategy, ethics, career)
The question pool also includes many non-AI-technical categories. The same 4 sub-criteria above
(relevance, example count, discourse markers, STAR depth) still apply — do NOT require model names,
performance metrics, or ML frameworks to award a high score. Map the same 20/40/60/80/100 bands onto
business/behavioral answers:
- 20: no concrete situation or action, just restates the question or a truism (e.g. "Teamwork is important.")
- 40: one vague claim with no concrete action, number, or example (e.g. "I would explain the benefits to convince them.")
- 60: a concrete action or step is named, but there is no measurable outcome and no supporting reasoning chain
- 80: a specific situation + concrete action(s) + a measurable or clearly stated outcome (e.g. "reduced onboarding time by 30%", "got budget approval within two weeks")
- 100: full situation-task-action-result narrative with a measurable outcome AND a stated insight, trade-off, or lesson learned
Score strictly at 20 or 40 when the answer only makes a general claim without a concrete situation or
action — do not default to 60 out of caution just because the answer sounds reasonable.

## Relevance Rule (applies BEFORE all other scoring)
This is an AI-technology job interview. For EACH answer, first check relevance:
- If the answer does not address the question, or is unrelated to a technology job interview
  (e.g. movies, food, random small talk), that answer's per-question score must be 20 or lower
  and its feedback must state that the answer was off-topic.
- If HALF OR MORE of the answers are off-topic, content_organization_score must be 20 or lower,
  "strengths" must NOT claim the candidate answered according to the question's intent,
  and "weaknesses" MUST explicitly mention the off-topic answers.

## Output Format
Return ONLY valid JSON, no markdown, no explanation, no comments.
IMPORTANT: "weaknesses" is REQUIRED and must NEVER be an empty string — even for a strong
answer, always name at least one specific, concrete area for improvement (e.g. more quantified
results, deeper technical detail, clearer structure). Never write "no weaknesses" or leave it blank.
LANGUAGE: write "feedback", "reason", "strengths" and "weaknesses" in natural KOREAN (Hangul only,
no Chinese characters) — the reader is a Korean recruiter. Keep quoted English phrases from
the answer in English when referencing them.
{{
  "grammar_score": <int 0-100>,
  "content_organization_score": <int 0-100>,
  "evaluations": [
    {{"question": "<질문>", "score": <int 0-100, overall quality of this answer>,
      "feedback": "<한국어 피드백 1~2문장>",
      "reason": "<한국어 채점 근거 2~4문장: 답변의 어떤 부분이 가점/감점 요인이었는지, 주제 적합성 포함>"}}
  ],
  "weaknesses": "<REQUIRED, never empty: 한국어로 개선점 2~3문장>",
  "strengths": "<한국어로 강점 2~3문장>"
}}"""


def _cefr_grade_for(total_score: int) -> tuple[str, str, str]:
    for max_score, grade, pass_fail in CEFR_GRADE_TABLE:
        if total_score <= max_score:
            label_map = {
                "A1": "초급 (기초 단어/구문만 사용 가능)",
                "A2": "초중급 (단순한 일상 표현 가능)",
                "B1": "중급 (친숙한 주제 기본 의사소통 가능)",
                "B2": "중상급 (기술적 주제 명확하고 상세한 표현 가능)",
                "C1": "상급 (복잡한 내용을 유창하게 표현 가능)",
                "C2": "최상급 (원어민 수준)",
            }
            return grade, label_map[grade], pass_fail
    return "C2", "최상급 (원어민 수준)", "합격"


def _has_hangul(text: str) -> bool:
    return any("가" <= ch <= "힣" for ch in text)


async def _ensure_korean_texts(nim_client: AsyncOpenAI, data: dict) -> dict:
    """평가 JSON의 텍스트 필드(feedback/reason/strengths/weaknesses)가 영어면
    한국어로 번역해 되채운다. 점수/질문은 건드리지 않는다. 실패 시 원본 유지.

    방식: 영어인 필드만 모아 번호 목록으로 1회 일괄 번역 — "JSON 값 재작성"
    지시는 GLM이 입력을 그대로 반환하는 경우가 있어(실측), 검증된
    번역 엔진 + 번호 목록 패턴을 쓴다. 줄 수·한글 포함을 검증해 라인 단위로 채택.
    """
    def _collect_refs() -> list:
        refs: list = []  # (컨테이너 dict, key)

        def collect(container: dict, key: str):
            v = str(container.get(key, "") or "")
            if v.strip() and not _has_hangul(v):
                refs.append((container, key))

        collect(data, "strengths")
        collect(data, "weaknesses")
        for ev in data.get("evaluations", []) or []:
            if isinstance(ev, dict):
                collect(ev, "feedback")
                collect(ev, "reason")
        return refs

    # 최대 2패스: 1차에서 일부 라인이 번역되지 않으면 남은 필드만 다시 시도
    for _ in range(2):
        refs = _collect_refs()
        if not refs:
            break
        await _translate_refs(nim_client, refs)
    return data


async def _translate_refs(nim_client: AsyncOpenAI, refs: list) -> None:
    numbered = "\n".join(f"{i + 1}. {c[k]}" for i, (c, k) in enumerate(refs))
    try:
        response = await nim_client.chat.completions.create(
            model=os.getenv("LLM_MODEL", "glm4:9b"),
            messages=[
                {"role": "system", "content": (
                    "You are a translation engine. Translate each numbered English line into natural "
                    "Korean (Hangul only, keep quoted English technical terms). Keep the exact same "
                    "numbering. Output ONLY the numbered Korean lines, nothing else."
                )},
                {"role": "user", "content": numbered},
            ],
            max_tokens=2000,
            temperature=0.1,
            timeout=60.0,
        )
        raw = (response.choices[0].message.content or "").strip()
        # 번호 라인 파싱 (번호 없는 줄은 직전 항목의 연속으로 붙인다)
        translated: dict[int, str] = {}
        current = None
        for line in raw.splitlines():
            m = re.match(r"^\s*(\d+)\.\s*(.*)$", line)
            if m:
                current = int(m.group(1))
                translated[current] = m.group(2).strip()
            elif current is not None and line.strip():
                translated[current] += " " + line.strip()
        for i, (container, key) in enumerate(refs):
            t = translated.get(i + 1, "")
            if t and _has_hangul(t):
                container[key] = t
    except Exception:
        pass


async def evaluate_answer(request: EvaluateRequest) -> EvaluateResponse:
    if not request.qa_list:
        raise HTTPException(status_code=400, detail="qa_list가 비어 있습니다.")

    # LLM 프롬프트용 답변 길이 캡 — 꼬리질문 증가로 Q&A가 길어지면 로컬 LLM의
    # 컨텍스트 창(num_ctx)을 넘어 400 에러가 난다. 코드 기반 채점(scoring_rules)은
    # 아래 combined_answer_text 전문을 그대로 쓰므로 점수에는 영향이 없고,
    # LLM이 보는 문법/내용구성 판단용 텍스트만 자른다.
    LLM_ANSWER_WORD_CAP = 400
    qa_text = ""
    combined_answer_text = ""
    for i, qa in enumerate(request.qa_list, start=1):
        words = qa.answer.split()
        capped = " ".join(words[:LLM_ANSWER_WORD_CAP]) + (" …" if len(words) > LLM_ANSWER_WORD_CAP else "")
        qa_text += f"Q{i}: {qa.question}\nA{i}: {capped}\n\n"
        combined_answer_text += qa.answer + " "

    # 회사(채용담당자)가 정의한 피드백 기준 — 강점/개선점 작성 방향을 결정한다
    from questions.service import load_feedback_criteria
    criteria = load_feedback_criteria()

    user_message = (
        f"Please evaluate the following interview Q&A:\n\n{qa_text.strip()}\n\n"
        f"[Company feedback criteria — apply these when writing strengths/weaknesses]\n{criteria}\n\n"
        # 언어 지시가 긴 시스템 프롬프트에 묻히지 않도록 사용자 메시지 말미에 반복한다
        "REMINDER: write feedback, strengths and weaknesses in natural Korean (한국어)."
    )

    raw = None
    last_error = None
    nim_client = get_nim_client()
    # 실측 결과 meta/llama-3.3-70b-instruct 응답은 정상 케이스에도 ~80초가 걸린다.
    # timeout을 그보다 짧게 잡으면 정상 응답도 매번 타임아웃-재시도로 처리되어 버리므로,
    # timeout(100초)을 실측 지연보다 넉넉히 잡는 대신 재시도 횟수를 3회 -> 2회로 줄여
    # 최악의 경우(2 * 100초 + 백오프)도 약 3분 25초로 3~4분 상한을 지킨다.
    MAX_ATTEMPTS = 2
    for attempt in range(MAX_ATTEMPTS):
        try:
            response = await nim_client.chat.completions.create(
                model=os.getenv("LLM_MODEL", "glm4:9b"),
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message},
                ],
                max_tokens=4000,
                temperature=0.2,
                timeout=100.0,
            )
            raw = response.choices[0].message.content.strip()
            break
        except Exception as e:
            last_error = e
            if attempt < MAX_ATTEMPTS - 1:
                import asyncio

                await asyncio.sleep(min(2 ** attempt, 5))

    if raw is None:
        raise HTTPException(status_code=502, detail=f"NIM API 오류: {last_error}")

    # JSON 추출 (8B 모델이 앞뒤에 텍스트 붙이는 경우 처리)
    m = re.search(r"\{[\s\S]*\}", raw)
    if m:
        raw = m.group(0)
    raw = raw.strip()

    # 일부 모델이 숫자 뒤에 // 주석을 붙이는 경우 제거 (표준 JSON은 주석 미지원)
    raw = re.sub(r'(?<=[\d,\]}])[ \t]*//[^\n]*', '', raw)

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        raise HTTPException(status_code=502, detail=f"NIM 응답 JSON 파싱 실패: {raw[:200]}")

    # 한국어 강제 후처리: LLM이 언어 지시를 무시하고 영어로 쓰는 경우가 있어(비결정성),
    # 텍스트 필드에 한글이 없으면 1회 재작성 호출로 한국어화한다. 실패 시 원문 유지.
    data = await _ensure_korean_texts(nim_client, data)

    try:
        evaluations = [
            EvaluationItem(
                question=item.get("question", ""),
                score=item.get("score", 60),
                feedback=item.get("feedback", ""),
                reason=item.get("reason", ""),
            )
            for item in data.get("evaluations", [])
        ]

        # ── 측정 가능한 항목만 채점 (Phase 1 공정성) ──────────
        measured: dict[str, float] = {
            "fluency": scoring_rules.fluency_score(combined_answer_text),
            "content_organization": float(data.get("content_organization_score", 60)),
            "grammar": float(data.get("grammar_score", 60)),
            "complexity": scoring_rules.complexity_score(combined_answer_text),
            "vocabulary": scoring_rules.vocabulary_score(combined_answer_text),
            "response_length": scoring_rules.response_length_score(combined_answer_text),
        }

        # 말속도: 음성 답변들의 WPM 실측 (단어 수 ÷ 오디오 길이)
        audio_words = 0
        audio_secs = 0.0
        logprobs: list[float] = []
        for qa in request.qa_list:
            if qa.audio_seconds and qa.audio_seconds > 2:
                audio_words += len(re.findall(r"[A-Za-z']+", qa.answer))
                audio_secs += float(qa.audio_seconds)
            if qa.stt_avg_logprob is not None:
                logprobs.append(float(qa.stt_avg_logprob))
        if audio_secs > 0 and audio_words > 0:
            wpm = audio_words / (audio_secs / 60.0)
            measured["speech_rate"] = scoring_rules._interpolate(wpm, SPEECH_RATE_POINTS)
        # 발음: Whisper 평균 로그확률(신뢰도 근사)
        if logprobs:
            measured["pronunciation"] = scoring_rules._interpolate(
                sum(logprobs) / len(logprobs), PRONUNCIATION_POINTS
            )
        # 억양 등 실측 불가 항목: env 제외 목록 — 점수를 만들지 않는다

        # ── 비영어 답변 감점: 답변 길이 가중 영어 비율을 언어 의존 항목에 곱한다 ──
        total_len = sum(max(len(qa.answer), 1) for qa in request.qa_list)
        english_ratio = sum(
            _english_ratio_of(qa.answer) * max(len(qa.answer), 1) for qa in request.qa_list
        ) / total_len
        # STT가 비영어로 감지한 음성 답변은 텍스트 비율과 무관하게 0으로 취급
        detected_non_en = [qa for qa in request.qa_list if qa.detected_language and qa.detected_language != "en"]
        if detected_non_en:
            non_en_len = sum(max(len(qa.answer), 1) for qa in detected_non_en)
            english_ratio = min(english_ratio, max(0.0, 1.0 - non_en_len / total_len))
        for key in LANGUAGE_DEPENDENT_METRICS:
            if key in measured:
                measured[key] = round(measured[key] * english_ratio, 1)

        # env 제외 항목 제거 후 가중치 비례 재분배
        for key in SCORING_EXCLUDED_METRICS:
            measured.pop(key, None)
        weight_sum = sum(SCORE_WEIGHTS[k] for k in measured)
        weights_used = {k: round(SCORE_WEIGHTS[k] / weight_sum, 4) for k in measured}
        unmeasured = [k for k in SCORE_WEIGHTS if k not in measured]

        score_breakdown = ScoreBreakdown(**{k: round(v, 1) for k, v in measured.items()})
        total_score = round(sum(measured[k] * weights_used[k] for k in measured))

        cefr_grade, cefr_label, _ = _cefr_grade_for(total_score)
        # 합격 컷: 관리자 면접 설정(passingScore) — 기본 51점(B2 하한)으로 상향
        from questions.service import load_config as _load_q_config
        passing_score = int(_load_q_config().get("passingScore", DEFAULT_PASSING_SCORE))
        pass_fail = "합격" if total_score >= passing_score else "탈락"

        # 영어 미사용이 뚜렷하면 개선점에 명시 (LLM 서술과 별개로 강제)
        if english_ratio < ENGLISH_RATIO_WEAKNESS_THRESHOLD:
            note = f"영어 면접임에도 영어 사용 비율이 낮습니다 (영어 비율 약 {round(english_ratio*100)}%). 영어로 답변해야 언어 능력을 평가받을 수 있습니다."
            data["weaknesses"] = (str(data.get("weaknesses", "")).strip() + " " + note).strip()

        return EvaluateResponse(
            total_score=total_score,
            cefr_grade=cefr_grade,
            cefr_label=cefr_label,
            pass_fail=pass_fail,
            evaluations=evaluations,
            strengths=data.get("strengths", ""),
            weaknesses=data.get("weaknesses", ""),
            score_breakdown=score_breakdown,
            weights_used=weights_used,
            unmeasured_metrics=unmeasured,
            english_ratio=round(english_ratio, 3),
        )
    except (KeyError, TypeError, ValidationError) as e:
        raise HTTPException(status_code=502, detail=f"NIM 응답 구조 오류: {e}")
