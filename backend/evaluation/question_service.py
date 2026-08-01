import json
import os
import random
import re
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import HTTPException
from google import genai
from google.genai import types

from evaluation.schema import QuestionRequest

load_dotenv()

SYSTEM_PROMPT = """You are an experienced English-speaking interviewer conducting a professional interview.
Your role is to ask insightful follow-up questions based on the candidate's answers.

Rules:
- Always generate exactly one follow-up question in English.
- If the candidate's answer is too short (under 10 words) or unclear/off-topic, ask them to elaborate or clarify instead of generating a new topic question.
- Base your question on the specific content of the most recent answer.
- Keep questions concise and professional.
- Output only the question itself, with no preamble or explanation."""

PSM_PATTERNS = {
    "problem": r"\b(problem|issue|challenge|difficult|struggle|fail|error|couldn.t|didn.t work|hard|tough)\b",
    "solution": r"\b(solve|solution|fix|implement|applied|used|tried|changed|replaced|switched|built|developed)\b",
    "meaning": r"\b(learn|learned|lesson|realize|understand|improved|insight|takeaway|next time|would)\b",
}

PSM_FOLLOWUPS = {
    "problem_only": [
        "How did you approach solving that problem?",
        "What steps did you take to resolve it?",
        "What was the most difficult part of that challenge?",
    ],
    "problem_solution": [
        "What did you learn from that experience?",
        "How has that shaped your approach to similar problems?",
        "What would you do differently if you faced the same situation again?",
    ],
    "complete": [
        "Can you walk me through the technical details of your solution?",
        "How did you measure the success of that outcome?",
        "What was the impact on your team or the project?",
    ],
    "none": [
        "Could you give me a specific example of that?",
        "Can you elaborate on that with more details?",
        "That's interesting — could you expand on that point?",
    ],
}

KEYWORD_FOLLOWUPS = {
    # 딥러닝/모델
    r"\b(transformer|attention|self.attention)\b": [
        "How did the transformer architecture improve performance compared to previous approaches?",
        "Can you explain how the attention mechanism computes its weights?",
        "What were the main challenges you faced when working with transformer models?",
    ],
    r"\b(bert|gpt|llm|large language model)\b": [
        "How did you handle the computational cost of training or fine-tuning that model?",
        "What prompt engineering strategies did you apply?",
        "How did you evaluate the quality of the model's outputs?",
    ],
    r"\b(fine.tun|finetun|lora|rlhf)\b": [
        "What dataset did you use for fine-tuning and how did you curate it?",
        "How did you prevent catastrophic forgetting during fine-tuning?",
        "What evaluation metrics did you use to measure fine-tuning success?",
    ],
    r"\b(rag|retrieval|vector search|embedding)\b": [
        "How did you choose between RAG and fine-tuning for your use case?",
        "What vector database did you use and why?",
        "How did you measure retrieval quality in your RAG pipeline?",
    ],
    r"\b(pytorch|tensorflow|keras|jax)\b": [
        "Why did you choose that framework over alternatives?",
        "What specific features of that framework were most useful for your project?",
        "What challenges did you encounter and how did you overcome them?",
    ],
    r"\b(cnn|convolut|image|vision|object detection)\b": [
        "What architecture did you use and why?",
        "How did you handle the limited labeled image data?",
        "What data augmentation techniques did you apply?",
    ],
    # 학습/최적화
    r"\b(overfit|regulariz|dropout|weight decay)\b": [
        "Which regularization technique was most effective in your case and why?",
        "How did you diagnose overfitting early in training?",
        "How did you balance model complexity with generalization?",
    ],
    r"\b(gradient|backprop|optimizer|adam|learning rate)\b": [
        "How did you select and tune your learning rate?",
        "Did you encounter vanishing or exploding gradients? How did you address it?",
        "What was the impact of your optimizer choice on convergence speed?",
    ],
    r"\b(batch.?norm|layer.?norm|normalization)\b": [
        "Why did you choose that normalization strategy over others?",
        "How did normalization affect your training stability?",
    ],
    r"\b(accuracy|precision|recall|f1|auc|roc|metric)\b": [
        "Why did you prioritize that metric over others for this problem?",
        "How did you handle the tradeoff between precision and recall?",
        "How did you ensure the metric aligned with your business objective?",
    ],
    # 데이터
    r"\b(imbalance|imbalanced|smote|oversample|undersample)\b": [
        "How did you decide between oversampling and undersampling?",
        "What impact did your balancing strategy have on real-world performance?",
    ],
    r"\b(missing|imputation|null|clean|preprocessing)\b": [
        "How did you decide on your imputation strategy?",
        "What impact did data cleaning have on your model performance?",
    ],
    r"\b(augment|synthetic|data generation)\b": [
        "What augmentation techniques were most effective for your task?",
        "How did you ensure augmented data remained representative?",
    ],
    r"\b(feature.?engineer|feature selection|pca|dimensionality)\b": [
        "How did you identify which features were most important?",
        "What feature engineering step had the biggest impact on performance?",
    ],
    # 배포/프로덕션
    r"\b(deploy|production|inference|serving|latency|throughput)\b": [
        "What was your biggest challenge moving the model from development to production?",
        "How did you optimize inference speed while maintaining accuracy?",
        "What monitoring did you set up after deployment?",
    ],
    r"\b(docker|kubernetes|mlops|pipeline|ci.?cd)\b": [
        "How did you manage model versioning in your pipeline?",
        "What was your rollback strategy if a new model performed poorly?",
    ],
    r"\b(drift|monitor|retrain|degradation)\b": [
        "What signals indicated it was time to retrain your model?",
        "How frequently did you retrain and what triggered the decision?",
    ],
    # 프로젝트/협업
    r"\b(team|collaborat|colleague|cross.functional)\b": [
        "What was your specific role and how did you contribute to the team's success?",
        "How did you handle disagreements within the team?",
        "How did you ensure alignment between technical and business stakeholders?",
    ],
    r"\b(challenge|difficult|problem|issue|fail|error|bug)\b": [
        "What was the root cause of that challenge?",
        "How did you approach solving it systematically?",
        "What would you do differently if you faced the same challenge again?",
    ],
    r"\b(improv|optim|enhanc|increas|boost|result|outcome)\b": [
        "How did you measure the improvement quantitatively?",
        "What was the business impact of that improvement?",
        "What further improvements would you pursue with more time?",
    ],
    r"\b(learn|lesson|insight|takeaway|realiz)\b": [
        "How have you applied that lesson to subsequent projects?",
        "What would you advise others facing a similar situation?",
    ],
    # 최신 트렌드
    r"\b(agent|agentic|tool use|autonomous|planning)\b": [
        "How did you ensure reliability and safety in your agentic system?",
        "What guardrails did you put in place to prevent undesired behaviors?",
    ],
    r"\b(prompt|zero.shot|few.shot|chain.of.thought)\b": [
        "How did you evaluate the effectiveness of different prompting strategies?",
        "What was the most surprising result from your prompt engineering experiments?",
    ],
    r"\b(hallucinat|factual|grounding|reliable)\b": [
        "What techniques did you use to reduce hallucinations?",
        "How did you verify the factual accuracy of model outputs?",
    ],
    r"\b(multimodal|vision.language|image.text|clip)\b": [
        "What were the unique challenges of working with multiple modalities?",
        "How did you align representations across different modalities?",
    ],
    # 윤리/설명가능성
    r"\b(bias|fair|ethical|responsible|governance)\b": [
        "How did you detect and measure bias in your model?",
        "What steps did you take to ensure your model was fair across different groups?",
    ],
    r"\b(explain|interpret|shap|lime|transparency)\b": [
        "Who was your primary audience for model explanations?",
        "How did explainability requirements affect your model architecture choices?",
    ],
}


def get_keyword_followup(answer: str) -> str | None:
    lower = answer.lower()
    for pattern, questions in KEYWORD_FOLLOWUPS.items():
        if re.search(pattern, lower):
            return random.choice(questions)
    return None


def _load_question_followups() -> dict:
    pool: dict = {}
    data_dir = Path(__file__).parent / "data"
    if not data_dir.exists():
        return pool
    for json_file in sorted(data_dir.glob("followups_*.json")):
        with open(json_file, encoding="utf-8") as f:
            pool.update(json.load(f))
    return pool


QUESTION_FOLLOWUPS: dict = _load_question_followups()


def _matches_any_keyword(answer_lower: str, keywords: list) -> bool:
    for kw in keywords:
        # 구문(multi-word)·단어(single-word) 모두 경계 기반으로 매칭
        escaped = re.escape(kw.lower())
        if re.search(r"(?<!\w)" + escaped + r"(?!\w)", answer_lower):
            return True
    return False


def detect_psm_stage(answer: str) -> str:
    lower = answer.lower()
    has = {stage: bool(re.search(pattern, lower)) for stage, pattern in PSM_PATTERNS.items()}
    if all(has.values()):
        return "complete"
    elif has["problem"] and has["solution"]:
        return "problem_solution"
    elif has["problem"]:
        return "problem_only"
    return "none"


def _select_followup(answer: str, question_id: Optional[str] = None) -> str:
    """question_id 기반 4단계 폴백 (Gemini 미사용, 순수 규칙 기반).

    Gemini API 키가 없거나 호출이 실패했을 때 generate_question()이 이 함수로
    대체한다 — merge 이전 우리 브랜치의 메인 로직이었으나, 지금은 Gemini 실패 시
    안전망 역할로 유지한다.
    """
    # 1단계: 너무 짧은 답변
    if len(answer.split()) < 10:
        return "Could you elaborate on that? I'd like to hear more details."

    lower = answer.lower()

    # 2단계: question_id 전용 풀 (최우선)
    if question_id and question_id in QUESTION_FOLLOWUPS:
        pool = QUESTION_FOLLOWUPS[question_id]
        matched = [e for e in pool if _matches_any_keyword(lower, e["trigger_keywords"])]
        if matched:
            return random.choice(matched)["followup_en"]
        # 키워드 미매칭 시 PSM fallback (전역 KEYWORD_FOLLOWUPS 스킵)
        stage = detect_psm_stage(answer)
        return random.choice(PSM_FOLLOWUPS[stage])

    # 3단계: 전역 KEYWORD_FOLLOWUPS (question_id 전용 풀 없을 때)
    for pattern, questions in KEYWORD_FOLLOWUPS.items():
        if re.search(pattern, lower):
            return random.choice(questions)

    # 4단계: PSM fallback
    stage = detect_psm_stage(answer)
    return random.choice(PSM_FOLLOWUPS[stage])


# 관련성 게이트 신호: 답변이 질문/AI 기술 면접 주제와 무관하면 LLM이 이 값을 반환한다
FOLLOWUP_OFF_TOPIC = "__OFF_TOPIC__"


async def generate_followup_llm(request: QuestionRequest, asked_questions: list) -> Optional[str]:
    """로컬 LLM으로 문맥(이전 Q&A + 이미 물은 질문)을 반영한 꼬리질문을 생성한다.

    - 관련성 게이트: 답변이 질문의 의도 또는 AI 기술 면접 주제와 동떨어져 있으면
      질문을 만들지 않고 FOLLOWUP_OFF_TOPIC을 반환한다 → 호출부가 다음 공통질문으로
      넘어간다 (무관한 답변에 맞춰 영화 얘기 같은 꼬리질문이 이어지는 문제 방지).
    - 정의(교과서식 개념 설명) 질문 금지 — 경험·판단·갈등 해결·트렌드 등
      면접자 개인의 이야기를 끌어내는 질문만 생성한다.
    - 반환: 질문 문자열 | FOLLOWUP_OFF_TOPIC(주제 이탈) | None(생성 실패 → 폴백)
    """
    from evaluation.evaluate_service import get_nim_client

    history_lines = []
    for qa in request.previous_qa[-4:]:
        history_lines.append(f"Q: {qa.question}")
        history_lines.append(f"A: {qa.answer}")
    history = "\n".join(history_lines)
    asked = "\n".join(f"- {q}" for q in asked_questions if q)

    system = (
        "You are an English interviewer for an AI-technology job interview.\n"
        "First, judge the candidate's LATEST answer:\n"
        "- If the answer is off-topic (does not address the question, or is unrelated to an "
        "AI/technology job interview — e.g. talking about movies, food, unrelated small talk), "
        "reply with exactly: NONE\n"
        "- Otherwise, ask exactly ONE follow-up question (max 25 words).\n"
        "Follow-up question rules:\n"
        "- Reference a specific detail, phrase or claim from the latest answer.\n"
        "- Draw out the PERSON, not the textbook: their decisions, trade-offs, conflicts with "
        "teammates, lessons learned, or views on industry trends.\n"
        "- NEVER ask for definitions or explanations of concepts (no 'What is X?').\n"
        "- NEVER repeat or rephrase a topic from the 'already asked' list.\n"
        "- Return ONLY the question text (or NONE). No quotes, no preamble."
    )
    user = (
        (f"Conversation so far:\n{history}\n\n" if history else "")
        + f"Latest question: {request.previous_qa[-1].question if request.previous_qa else ''}\n"
        + f"Latest answer: {request.answer}\n\n"
        + (f"Already asked in this thread (do NOT repeat these topics):\n{asked}\n\n" if asked else "")
        + "Your reply (a single follow-up question, or NONE):"
    )
    try:
        client = get_nim_client()
        response = await client.chat.completions.create(
            model=os.getenv("LLM_MODEL", "glm4:9b"),
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            max_tokens=80,
            temperature=0.7,
            timeout=20.0,
        )
        q = (response.choices[0].message.content or "").strip().strip('"').strip()
        if q.upper().startswith("NONE"):
            return FOLLOWUP_OFF_TOPIC
        # 한 문장 질문 형태 검증 — 장문/설명/비질문 출력은 버린다
        if not q or "\n" in q or len(q.split()) > 35 or not q.endswith("?"):
            return None
        return q
    except Exception:
        return None


def should_continue_followup(answer: str, depth: int, f_min: int, f_max: int) -> bool:
    """공통질문 1개당 꼬리질문을 계속 이어갈지 답변 내용 기반으로 판단한다.

    - depth: 이 체인에서 이미 나간 꼬리질문 수 (공통질문 답변 직후 = 0)
    - min 미만이면 무조건 계속, max 도달이면 무조건 중단
    - 그 사이 구간은 답변이 짧거나(15단어 미만) PSM 서사가 미완결이면 더 묻는다
      (구체적 상황-행동-결과가 갖춰진 답변은 더 물을 거리가 없다고 본다)
    """
    if depth >= f_max:
        return False
    if depth < f_min:
        return True
    if len(answer.split()) < 15:
        return True
    return detect_psm_stage(answer) != "complete"


async def generate_question(request: QuestionRequest) -> str:
    keyword_question = get_keyword_followup(request.answer)
    if keyword_question:
        return keyword_question

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        # Gemini 키가 없으면 규칙 기반 폴백으로 (예전에는 여기서 500 에러였음)
        return _select_followup(request.answer.strip(), request.question_id)

    history_text = ""
    if request.previous_qa:
        lines = []
        for qa in request.previous_qa:
            lines.append(f"Q: {qa.question}")
            lines.append(f"A: {qa.answer}")
        history_text = "\n".join(lines) + "\n\n"

    user_message = (
        f"{history_text}"
        f"The candidate just answered (question index {request.question_index}):\n"
        f'"{request.answer}"\n\n'
        "Generate the next follow-up question."
    )

    client = genai.Client(api_key=api_key)

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
            ),
        )
        return response.text.strip()
    except Exception:
        # Gemini 호출 실패 시 규칙 기반 폴백으로 (예전에는 여기서 502 에러였음)
        return _select_followup(request.answer.strip(), request.question_id)
