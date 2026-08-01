from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy import text

DATABASE_URL = "sqlite+aiosqlite:///./interview.db"

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)
Base = declarative_base()


async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await _ensure_user_approval_columns(conn)
        await _ensure_questions_answers_columns(conn)
        await _ensure_questions_pool_columns(conn)
        await _ensure_interview_results_columns(conn)


async def _ensure_user_approval_columns(conn):
    result = await conn.execute(text("PRAGMA table_info(users)"))
    columns = {row[1] for row in result.fetchall()}
    missing_columns = {
        "department": "ALTER TABLE users ADD COLUMN department VARCHAR",
        "position": "ALTER TABLE users ADD COLUMN position VARCHAR",
        "is_approved": "ALTER TABLE users ADD COLUMN is_approved BOOLEAN NOT NULL DEFAULT 0",
        # 관리자 현황판: 마지막 로그인 / 면접 응시 마감일
        "last_login_at": "ALTER TABLE users ADD COLUMN last_login_at DATETIME",
        "interview_deadline": "ALTER TABLE users ADD COLUMN interview_deadline DATETIME",
    }

    for column, statement in missing_columns.items():
        if column not in columns:
            await conn.execute(text(statement))

    await conn.execute(
        text("UPDATE users SET is_approved = 1 WHERE role = 'recruiter' OR email = 'admin@example.com' OR email IS NULL")
    )


async def _ensure_questions_answers_columns(conn):
    """Phase 1: 질문 pool 연동용 컬럼(question_id, topic_id)을 questions_answers에 추가한다.
    마이그레이션 도구가 없어 _ensure_user_approval_columns와 동일한 방식(PRAGMA 조회 후
    없는 컬럼만 ALTER)으로 처리한다."""
    result = await conn.execute(text("PRAGMA table_info(questions_answers)"))
    columns = {row[1] for row in result.fetchall()}
    missing_columns = {
        "question_id": "ALTER TABLE questions_answers ADD COLUMN question_id VARCHAR",
        "topic_id": "ALTER TABLE questions_answers ADD COLUMN topic_id VARCHAR",
        "parent_question_id": "ALTER TABLE questions_answers ADD COLUMN parent_question_id VARCHAR",
        # Phase A: 전문용어 교정 전 원본 전사 보존
        "stt_text_raw": "ALTER TABLE questions_answers ADD COLUMN stt_text_raw VARCHAR",
    }

    for column, statement in missing_columns.items():
        if column not in columns:
            await conn.execute(text(statement))


async def _ensure_questions_pool_columns(conn):
    """Phase 2: 메인 질문 응답에 한국어 문항(questionKR)을 실어주기 위한 question_ko,
    그리고 메인-꼬리질문 부모 추적을 위한 parent_id를 questions_pool에 추가한다.
    기존 행은 컬럼만 추가되고 값은 NULL로 남으므로, 값을 채우려면
    backend/scripts/load_question_pool.py를 재실행해야 한다."""
    result = await conn.execute(text("PRAGMA table_info(questions_pool)"))
    columns = {row[1] for row in result.fetchall()}
    missing_columns = {
        "question_ko": "ALTER TABLE questions_pool ADD COLUMN question_ko VARCHAR",
        "parent_id": "ALTER TABLE questions_pool ADD COLUMN parent_id VARCHAR",
    }

    for column, statement in missing_columns.items():
        if column not in columns:
            await conn.execute(text(statement))


async def _ensure_interview_results_columns(conn):
    """InterviewResult 모델에 score_breakdown(JSON, nullable)이 추가된 이후 이 컬럼을
    추가하는 마이그레이션이 빠져 있었다. create_all은 기존 테이블에 컬럼을 추가하지
    않으므로, score_breakdown을 참조하는 모든 select(InterviewResult) 쿼리가
    "no such column" 오류로 서버 기동 자체를 막는다(insert_dummy_data의 진단 조회 포함).
    다른 _ensure_*_columns와 동일한 방식으로 처리한다."""
    result = await conn.execute(text("PRAGMA table_info(interview_results)"))
    columns = {row[1] for row in result.fetchall()}
    if "score_breakdown" not in columns:
        await conn.execute(text("ALTER TABLE interview_results ADD COLUMN score_breakdown JSON"))


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
