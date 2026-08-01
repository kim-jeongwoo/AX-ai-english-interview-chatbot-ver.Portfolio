import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import secrets
import string

import bcrypt
from sqlalchemy.future import select

from database import AsyncSessionLocal, create_tables
from models.db_model import InterviewConfig, InterviewResult, InterviewSession, QuestionAnswer, User


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def _seed_admin_password() -> str:
    """초기 관리자 비밀번호를 반환한다.

    코드에 비밀번호를 하드코딩하지 않는다. `SEED_ADMIN_PASSWORD` 환경변수가
    있으면 그 값을, 없으면 무작위 값을 생성해 기동 로그에 1회만 출력한다.
    (시드는 users 테이블이 비어 있을 때만 실행되므로 운영 중 재노출 없음)
    """
    pw = os.getenv("SEED_ADMIN_PASSWORD")
    if pw:
        return pw
    pw = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(18))
    print("=" * 60)
    print("  초기 관리자 비밀번호가 자동 생성되었습니다. 지금 기록해 두세요:")
    print(f"  {pw}")
    print("  (이 값은 다시 표시되지 않습니다)")
    print("=" * 60)
    return pw


async def insert_dummy_data():
    """초기 시드: 관리자(채용담당자) 계정 1개 + 기본 면접 설정 1개.

    MVP ver2부터 더미 면접자/가짜 면접 결과는 시드하지 않는다 — 실제 지원자
    데이터만 DB에 쌓인다. (함수명은 app.py lifespan에서 import하므로 유지)
    """
    await create_tables()

    async with AsyncSessionLocal() as session:
        existing = (await session.execute(select(User))).scalars().all()
        if existing:
            print(f"이미 {len(existing)}명의 유저가 존재합니다. 중복 삽입을 건너뜁니다.\n")
            return await print_data(session)

        # 채용담당자 1명
        recruiter = User(
            role="recruiter",
            email="admin@example.com",
            hashed_password=hash_password(_seed_admin_password()),
            name="관리자",
            is_approved=True,
        )
        session.add(recruiter)

        # 기본 면접 설정 (백엔드 개발자 / medium)
        config = InterviewConfig(
            job_title="백엔드 개발자",
            difficulty="medium",
            common_questions=[
                "Tell me about your background and experience as a backend developer.",
                "Describe a challenging technical problem you solved.",
                "How do you approach designing a RESTful API?",
            ],
        )
        session.add(config)

        await session.commit()
        print("초기 시드 완료 (관리자 계정 + 기본 면접 설정)\n")
        await print_data(session)


async def print_data(session):
    print("=" * 60)
    print("[ 유저 목록 ]")
    users = (await session.execute(select(User).order_by(User.id))).scalars().all()
    for u in users:
        if u.role == "recruiter":
            print(f"  ID={u.id} | role={u.role} | email={u.email}")
        else:
            print(f"  ID={u.id} | role={u.role} | examinee={u.examinee_number} | name={u.name}")

    print()
    print("=" * 60)
    print("[ 면접 설정 ]")
    configs = (await session.execute(select(InterviewConfig).order_by(InterviewConfig.id))).scalars().all()
    for c in configs:
        print(f"  ID={c.id} | {c.job_title} | {c.difficulty} | 질문 {len(c.common_questions)}개")

    print()
    print("=" * 60)
    print("[ 면접 세션 ]")
    sessions_list = (await session.execute(select(InterviewSession).order_by(InterviewSession.id))).scalars().all()
    for s in sessions_list:
        print(f"  ID={s.id} | interviewee_id={s.interviewee_id} | status={s.status} | {s.started_at} ~ {s.ended_at}")

    print()
    print("=" * 60)
    print("[ 질문 & 답변 ]")
    qas = (await session.execute(select(QuestionAnswer).order_by(QuestionAnswer.id))).scalars().all()
    for qa in qas:
        print(f"  ID={qa.id} | session={qa.session_id} | Q{qa.question_index} | followup={qa.is_followup}")
        print(f"    Q: {qa.question_text[:60]}...")
        answer_preview = qa.stt_text or ""
        print(f"    A: {answer_preview[:60]}...")

    print()
    print("=" * 60)
    print("[ 평가 리포트 ]")
    results = (await session.execute(select(InterviewResult).order_by(InterviewResult.id))).scalars().all()
    for r in results:
        print(f"  ID={r.id} | session_id={r.session_id} | user_id={r.user_id} | score={r.total_score} | {r.cefr_grade} ({r.cefr_label})")

    print()


if __name__ == "__main__":
    asyncio.run(insert_dummy_data())
