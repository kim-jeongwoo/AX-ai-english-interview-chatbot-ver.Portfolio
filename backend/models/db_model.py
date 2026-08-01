from datetime import datetime

from sqlalchemy import JSON, Boolean, Column, DateTime, ForeignKey, Index, Integer, String, event
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    role = Column(String, nullable=False)  # "recruiter" | "interviewee"
    email = Column(String, unique=True, nullable=True)
    hashed_password = Column(String, nullable=True)
    examinee_number = Column(String, unique=True, nullable=True)
    name = Column(String, nullable=True)
    department = Column(String, nullable=True)
    position = Column(String, nullable=True)
    is_approved = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    # 관리자 현황판용: 마지막 로그인 시각 / 면접 응시 마감일(승인 시 부여)
    last_login_at = Column(DateTime, nullable=True)
    interview_deadline = Column(DateTime, nullable=True)

    results = relationship("InterviewResult", back_populates="user")
    sessions_as_interviewee = relationship(
        "InterviewSession", back_populates="interviewee", foreign_keys="InterviewSession.interviewee_id"
    )
    sessions_as_recruiter = relationship(
        "InterviewSession", back_populates="recruiter", foreign_keys="InterviewSession.created_by"
    )


@event.listens_for(User, "init")
def set_recruiter_approval_default(target, args, kwargs):
    if kwargs.get("role") == "recruiter" and "is_approved" not in kwargs:
        kwargs["is_approved"] = True


class InterviewConfig(Base):
    __tablename__ = "interview_configs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_title = Column(String, nullable=False)
    difficulty = Column(String, nullable=False)  # "easy" | "medium" | "hard"
    common_questions = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    sessions = relationship("InterviewSession", back_populates="config")


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    interviewee_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    config_id = Column(Integer, ForeignKey("interview_configs.id"), nullable=True)
    status = Column(String, nullable=False, default="pending")  # "pending" | "in_progress" | "completed"
    started_at = Column(DateTime, nullable=True)
    ended_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    interviewee = relationship("User", back_populates="sessions_as_interviewee", foreign_keys=[interviewee_id])
    recruiter = relationship("User", back_populates="sessions_as_recruiter", foreign_keys=[created_by])
    config = relationship("InterviewConfig", back_populates="sessions")
    questions_answers = relationship("QuestionAnswer", back_populates="session")
    result = relationship("InterviewResult", back_populates="session", uselist=False)


class QuestionAnswer(Base):
    __tablename__ = "questions_answers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False)
    question_index = Column(Integer, nullable=False)
    question_text = Column(String, nullable=False)
    stt_text = Column(String, nullable=True)
    # 전문용어 교정 전 원본 전사 (Phase A) — 교정이 일어난 답변만 값 존재, stt_text가 교정본
    stt_text_raw = Column(String, nullable=True)
    is_followup = Column(Boolean, nullable=False, default=False)
    # Phase 1: 질문 pool(questions_pool.question_id) 연동용. FK로 강제하지 않는다 —
    # question_id가 pool에 없는 레거시/수동 질문(questions-config.json 등)도 계속
    # 저장돼야 하므로 nullable + 참조 개념만 유지.
    question_id = Column(String, nullable=True, index=True)
    topic_id = Column(String, nullable=True)
    # 이 답변이 꼬리질문일 때, 어느 메인 질문(questions_answers.question_id 또는
    # questions_pool.question_id)에 달린 것인지 추적한다. FK로 강제하지 않는다 —
    # question_id와 동일한 이유(레거시/수동 질문도 계속 저장돼야 함).
    parent_question_id = Column(String, nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("InterviewSession", back_populates="questions_answers")


class QuestionPool(Base):
    """생성된 질문 풀(Layer 1~4, 10개 카테고리) 전체를 담는 테이블.

    docs/questions/generated/*.json을 읽어 backend/scripts/load_question_pool.py로
    적재한다. question_id는 Layer1/2 "Q-POOL-..." 또는 Layer3 "FUQ-POOL-..." ID를
    그대로 저장하며, 전역적으로 유일해야 한다(생성 단계에서 이미 검증됨).
    """
    __tablename__ = "questions_pool"
    __table_args__ = (
        Index("ix_questions_pool_category_level", "category", "cefr_level"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    question_id = Column(String, nullable=False, unique=True, index=True)
    category = Column(String, nullable=False, index=True)
    cefr_level = Column(String, nullable=False, index=True)
    layer = Column(Integer, nullable=False)  # 1~4
    question_text = Column(String, nullable=False)
    axis_a_name = Column(String, nullable=True)
    axis_a_value = Column(String, nullable=True)
    axis_b_name = Column(String, nullable=True)
    axis_b_value = Column(String, nullable=True)
    topic_id = Column(String, nullable=True, index=True)
    question_ko = Column(String, nullable=True)
    # 생성 파이프라인이 매긴 원본 부모 ID. Layer3/4는 "parent_id"(주로 Layer2 또는
    # Layer1/2 원본), Layer2는 "base_question_id"(Layer1 원본) 필드로 기록한다 —
    # load_question_pool.py가 둘 중 있는 것을 그대로 옮겨 담는다. Layer1은 부모가 없어 NULL.
    parent_id = Column(String, nullable=True, index=True)


class InterviewResult(Base):
    __tablename__ = "interview_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    total_score = Column(Integer, nullable=False)
    cefr_grade = Column(String, nullable=False)
    cefr_label = Column(String, nullable=False)
    evaluations = Column(JSON, nullable=False)
    strengths = Column(String, nullable=False)
    weaknesses = Column(String, nullable=False)
    score_breakdown = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="results")
    session = relationship("InterviewSession", back_populates="result")


class CheatEvent(Base):
    """면접 중 이상 행동 이벤트 (Phase 6 치팅 감지).

    감지 범위는 브라우저 이벤트로 한정된다 — 포인터 창 이탈, 탭/창 포커스 이탈,
    페이지 내 복사/붙여넣기, 화면 공유 중단. 다른 앱에서의 클립보드 조작은
    브라우저 보안 모델상 감지할 수 없다 (docs/PHASE6_CHEATING_RECORDING.md 참고).
    면접자 화면에는 어떤 표시도 하지 않고 서버에만 기록한다.
    """
    __tablename__ = "cheat_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False, index=True)
    event_type = Column(String, nullable=False)  # pointer_left | focus_lost | copy | paste | screen_share_stopped
    occurred_at = Column(DateTime, default=datetime.utcnow)
