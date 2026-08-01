import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from auth.router import router as auth_router
from database import create_tables
from dummy_data import insert_dummy_data
from evaluation.router import router as evaluation_router
from interview.router import router as interview_router
from questions.router import router as questions_router
from vision.router import router as vision_router

load_dotenv()

# JWT 서명 키는 반드시 환경변수로 주입한다. 기본값 폴백을 두지 않으며,
# 미설정 시 기동 단계에서 즉시 실패시킨다 (요청 시점에 조용히 실패하는 것을 방지).
_SECRET_KEY = os.getenv("SECRET_KEY")
if not _SECRET_KEY or len(_SECRET_KEY) < 32:
    raise RuntimeError(
        "SECRET_KEY 환경변수가 없거나 너무 짧습니다(32자 이상 필요). "
        "`openssl rand -hex 32` 로 생성해 backend/.env 에 설정한 뒤 재기동하세요."
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    await insert_dummy_data()
    yield


app = FastAPI(title="AI English Interview API", version="1.0.0", lifespan=lifespan)

# CORS_ORIGINS 환경변수(쉼표 구분)로 재정의 가능. 미설정 시 기존 기본값 유지.
_default_origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://<SERVER_IP_1>:3000",
    "https://ax.vocal-fit.com",
    "http://localhost:3015",
    "http://127.0.0.1:3015",
]
_cors_env = os.getenv("CORS_ORIGINS", "")
_allow_origins = [o.strip() for o in _cors_env.split(",") if o.strip()] or _default_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allow_origins,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api")
app.include_router(interview_router, prefix="/api")
app.include_router(evaluation_router, prefix="/api")
app.include_router(questions_router, prefix="/api")
app.include_router(vision_router, prefix="/api")


@app.get("/health")
def health_check():
    return {"status": "ok"}
