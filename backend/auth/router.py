import os
from datetime import datetime, timedelta, timezone

import bcrypt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from database import get_db
from models.db_model import User
from auth.schema import (
    IntervieweeLoginRequest,
    IntervieweeRegisterRequest,
    RecruiterLoginRequest,
    RecruiterRegisterRequest,
    TokenResponse,
    UserResponse,
)

router = APIRouter(prefix="/auth")
security = HTTPBearer()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


def create_access_token(data: dict) -> str:
    secret_key = os.getenv("SECRET_KEY")
    algorithm = os.getenv("ALGORITHM", "HS256")
    expire_minutes = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expire_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, secret_key, algorithm=algorithm)


async def get_current_recruiter(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    secret_key = os.getenv("SECRET_KEY")
    algorithm = os.getenv("ALGORITHM", "HS256")

    try:
        payload = jwt.decode(credentials.credentials, secret_key, algorithms=[algorithm])
        user_id = int(payload.get("sub"))
        role = payload.get("role")
    except (JWTError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="인증 정보가 올바르지 않습니다.")

    if role != "recruiter":
        raise HTTPException(status_code=403, detail="채용담당자만 접근할 수 있습니다.")

    result = await db.execute(select(User).where(User.id == user_id, User.role == "recruiter"))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="인증 정보가 올바르지 않습니다.")
    return user


@router.get("/users")
async def get_all_users(
    current_user: User = Depends(get_current_recruiter),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).order_by(User.created_at.desc()))
    users = result.scalars().all()
    return [
        {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "is_approved": getattr(user, "is_approved", True),
            "created_at": str(user.created_at),
        }
        for user in users
    ]


@router.post("/register/recruiter", response_model=UserResponse, status_code=201)
async def register_recruiter(request: RecruiterRegisterRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == request.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="이미 등록된 이메일입니다.")

    user = User(
        role="recruiter",
        email=request.email,
        hashed_password=hash_password(request.password),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return UserResponse(user_id=user.id, role=user.role, email=user.email)


@router.post("/register/interviewee", response_model=UserResponse, status_code=201)
async def register_interviewee(request: IntervieweeRegisterRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.examinee_number == request.examinee_number))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="이미 등록된 응시번호입니다.")

    user = User(
        role="interviewee",
        examinee_number=request.examinee_number,
        name=request.name,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return UserResponse(user_id=user.id, role=user.role, examinee_number=user.examinee_number, name=user.name)


@router.post("/login/recruiter", response_model=TokenResponse)
async def login_recruiter(request: RecruiterLoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).where(User.email == request.email, User.role == "recruiter")
    )
    user = result.scalar_one_or_none()
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return TokenResponse(access_token=token, user_id=user.id, role=user.role)


@router.post("/login/interviewee", response_model=TokenResponse)
async def login_interviewee(request: IntervieweeLoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).where(User.examinee_number == request.examinee_number, User.role == "interviewee")
    )
    user = result.scalar_one_or_none()
    if not user or user.name != request.name:
        raise HTTPException(status_code=401, detail="응시번호 또는 이름이 올바르지 않습니다.")

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return TokenResponse(access_token=token, user_id=user.id, role=user.role)


# (중복 정의돼 있던 /register·/login 2쌍을 1쌍으로 정리 — 라우팅상 첫 정의만 유효했음)
@router.post("/register")
async def register(request: dict, db: AsyncSession = Depends(get_db)):
    email=request.get("email"); pw=request.get("password"); nm=request.get("name")
    if not email or not pw or not nm:
        raise HTTPException(status_code=400, detail="이메일, 비밀번호, 이름은 필수입니다.")
    r=await db.execute(select(User).where(User.email==email))
    if r.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="이미 등록된 이메일입니다.")
    u=User(role="interviewee",email=email,hashed_password=hash_password(pw),name=nm,department=request.get("department"),position=request.get("position"),is_approved=False)
    db.add(u); await db.commit()
    return {"message":"승인 대기 중입니다. 채용담당자의 승인 후 로그인 가능합니다."}


@router.post("/login")
async def login(request: dict, db: AsyncSession = Depends(get_db)):
    email=request.get("email"); pw=request.get("password")
    r=await db.execute(select(User).where(User.email==email))
    u=r.scalar_one_or_none()
    if not u or not u.hashed_password or not verify_password(pw, u.hashed_password):
        raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")
    if not u.is_approved:
        raise HTTPException(status_code=403, detail="아직 승인 대기 중입니다. 채용담당자의 승인 후 로그인 가능합니다.")
    u.last_login_at = datetime.utcnow()
    await db.commit()
    t=create_access_token({"sub":str(u.id),"role":u.role})
    return {"access_token":t,"token_type":"bearer","user_id":u.id,"role":u.role}


@router.get("/pending-users")
async def pending_users(cu:User=Depends(get_current_recruiter),db:AsyncSession=Depends(get_db)):
    r=await db.execute(select(User).where(User.is_approved==False,User.role=="interviewee").order_by(User.created_at.desc()))
    return [{"id":u.id,"email":u.email,"name":u.name,"department":u.department,"position":u.position,"created_at":str(u.created_at)} for u in r.scalars().all()]


@router.post("/approve/{user_id}")
async def approve(user_id:int,cu:User=Depends(get_current_recruiter),db:AsyncSession=Depends(get_db)):
    r=await db.execute(select(User).where(User.id==user_id))
    u=r.scalar_one_or_none()
    if not u: raise HTTPException(status_code=404,detail="사용자를 찾을 수 없습니다.")
    u.is_approved=True
    # 승인 시점 기준 면접 응시 마감일 부여 (INTERVIEW_DEADLINE_DAYS, 기본 7일)
    deadline_days = int(os.getenv("INTERVIEW_DEADLINE_DAYS", "7"))
    u.interview_deadline = datetime.utcnow() + timedelta(days=deadline_days)
    await db.commit()
    return {"message":"승인 완료"}


@router.get("/approved-interviewees")
async def approved_interviewees(cu: User = Depends(get_current_recruiter), db: AsyncSession = Depends(get_db)):
    """승인된 면접자 현황판 — 접속/시행/종료/결과/마감일을 한 번에 반환한다."""
    from models.db_model import InterviewResult, InterviewSession

    users_result = await db.execute(
        select(User).where(User.role == "interviewee", User.is_approved == True).order_by(User.created_at.desc())  # noqa: E712
    )
    users = users_result.scalars().all()

    sessions_result = await db.execute(select(InterviewSession))
    sessions_by_user: dict = {}
    for s in sessions_result.scalars().all():
        if s.interviewee_id is None:
            continue
        prev = sessions_by_user.get(s.interviewee_id)
        if prev is None or (s.started_at and prev.started_at and s.started_at > prev.started_at) or prev.started_at is None:
            sessions_by_user[s.interviewee_id] = s

    results_result = await db.execute(select(InterviewResult))
    results_by_user: dict = {}
    for rres in results_result.scalars().all():
        if rres.user_id is not None:
            results_by_user[rres.user_id] = rres

    out = []
    for u in users:
        session = sessions_by_user.get(u.id)
        res = results_by_user.get(u.id)
        if res is not None:
            status = "합격" if (res.total_score or 0) >= 36 else "불합격"
        elif session is not None:
            status = "진행중"
        else:
            status = "미실시"
        out.append({
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "last_login_at": str(u.last_login_at) if u.last_login_at else None,
            "session_started_at": str(session.started_at) if session and session.started_at else None,
            "session_ended_at": str(session.ended_at) if session and session.ended_at else None,
            "result_status": status,
            "total_score": res.total_score if res else None,
            "interview_deadline": str(u.interview_deadline) if u.interview_deadline else None,
        })
    return out
