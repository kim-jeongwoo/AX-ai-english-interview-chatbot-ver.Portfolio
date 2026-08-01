from typing import List, Optional

from pydantic import BaseModel


class QAPair(BaseModel):
    question: str
    answer: str
    question_id: Optional[str] = None
    parent_question_id: Optional[str] = None
    # 질문 표시(듣기 시작)부터 답변 제출까지 걸린 시간(초) — 결과 화면 표시용
    answer_seconds: Optional[float] = None
    # 채점 실측용 (음성 답변만 존재, 텍스트 답변은 None → 해당 지표 미측정)
    audio_seconds: Optional[float] = None
    stt_avg_logprob: Optional[float] = None
    detected_language: Optional[str] = None
    # 전문용어 교정 전 원본 전사 (교정이 있었던 답변만, 관리자 원본 확인용 — Phase A)
    answer_raw: Optional[str] = None


class STTResponse(BaseModel):
    text: str
    record_id: Optional[int] = None
    detected_language: str
    # 채점 실측용: 오디오 길이(초) / Whisper 평균 로그확률(발음 신뢰도 근사)
    duration_seconds: Optional[float] = None
    avg_logprob: Optional[float] = None
    # 전문용어 교정(Phase A): 교정 전 원본 전사와 교정 내역 — 교정 없으면 corrections=[]
    raw_text: Optional[str] = None
    corrections: List[dict] = []


class SttTermsUpdate(BaseModel):
    terms: List[str]


class QuestionRequest(BaseModel):
    answer: str
    question_index: int = 0
    previous_qa: List[QAPair] = []
    session_id: Optional[int] = None
    is_followup: bool = False
    question_id: Optional[str] = None
    parent_question_id: Optional[str] = None
    # 이 체인에서 이미 나간 꼬리질문 수 (공통질문 답변 직후 = 0)
    followup_depth: int = 0


class QuestionResponse(BaseModel):
    question: str
    record_id: Optional[int] = None
    # "followup": question에 꼬리질문이 담김 / "none": 더 물을 것 없음 — 다음 공통질문으로
    type: str = "followup"
    parent_index: Optional[int] = None
    question_id: Optional[str] = None
    # 한국어 해석 (pool 질문만 보유, 생성 질문은 None) — 개발용 힌트 표시에 사용
    question_ko: Optional[str] = None


class TranslateRequest(BaseModel):
    text: str


class TranslateResponse(BaseModel):
    korean: str


class EvaluationItem(BaseModel):
    question: str
    score: int
    feedback: str
    # 채점 근거 (한국어, 접기/펼치기 상세 설명용) — 구버전 결과에는 없음
    reason: str = ""


class EvaluateRequest(BaseModel):
    qa_list: List[QAPair]


class ScoreBreakdown(BaseModel):
    # Phase 1 채점 공정성: 측정 불가/제외 항목은 None — 고정값으로 점수를 깔지 않는다.
    # (예: 억양은 오디오 피치 분석 전까지 제외, 발음·말속도는 음성 답변이 없으면 미측정)
    fluency: Optional[float] = None
    content_organization: Optional[float] = None
    grammar: Optional[float] = None
    complexity: Optional[float] = None
    vocabulary: Optional[float] = None
    pronunciation: Optional[float] = None
    response_length: Optional[float] = None
    speech_rate: Optional[float] = None
    intonation: Optional[float] = None


class EvaluateResponse(BaseModel):
    total_score: int
    cefr_grade: str
    cefr_label: str
    pass_fail: str
    evaluations: List[EvaluationItem]
    strengths: str
    weaknesses: str
    score_breakdown: Optional[ScoreBreakdown] = None
    # 실측/제외 반영 후 실제 사용된 가중치 (합=1, 미측정 항목 제외) — UI 동적 표기용
    weights_used: Optional[dict] = None
    # 이번 평가에서 측정하지 못한/제외된 항목 목록
    unmeasured_metrics: Optional[List[str]] = None
    # 답변 텍스트 기준 영어 사용 비율(0~1) — 언어 관련 점수에 곱해진 값
    english_ratio: Optional[float] = None
