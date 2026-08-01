from typing import Any, List, Optional

from pydantic import BaseModel


class InterviewConfigResponse(BaseModel):
    id: int
    job_title: str
    difficulty: str
    common_questions: List[str]


class InterviewSessionResponse(BaseModel):
    id: int
    interviewee_id: Optional[int]
    created_by: Optional[int]
    config_id: Optional[int]
    status: str
    started_at: Optional[str] = None
    ended_at: Optional[str] = None


class SessionCreateRequest(BaseModel):
    interviewee_id: Optional[int] = None
    created_by: Optional[int] = None
    config_id: Optional[int] = None


class SessionCreateResponse(BaseModel):
    session_id: int
    status: str


class InterviewResultResponse(BaseModel):
    session_id: Optional[int]
    total_score: int
    cefr_grade: str
    cefr_label: str
    evaluations: List[Any]
    strengths: str
    weaknesses: str
    score_breakdown: Optional[Any] = None
    created_at: Optional[str] = None
    # 합격 여부 — 관리자 설정 합격 컷(passingScore) 기준, 조회 시점 계산
    pass_fail: Optional[str] = None


class SessionStartRequest(BaseModel):
    session_id: int
    job_role: Optional[str] = ""


class SessionStartResponse(BaseModel):
    session_id: int
    questions: List[Any]
    max_followups: int
    status: str
