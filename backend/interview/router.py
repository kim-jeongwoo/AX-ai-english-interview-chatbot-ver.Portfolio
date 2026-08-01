import os

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from database import get_db
from interview.schema import (
    InterviewResultResponse,
    SessionCreateRequest,
    SessionCreateResponse,
)
from models.db_model import CheatEvent, InterviewResult, InterviewSession

router = APIRouter(prefix="/interview")

# 화면 녹화 저장 경로/보존 기간 (env 설정, 기본 backend/recordings, 30일)
RECORDINGS_DIR = os.getenv(
    "RECORDINGS_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recordings")
)
RECORDING_RETENTION_DAYS = int(os.getenv("RECORDING_RETENTION_DAYS", "30"))


def _passing_score() -> int:
    """합격 컷 — 관리자 면접 설정(passingScore), 기본 51점 (Phase 1 상향)."""
    from questions.service import load_config
    return int(load_config().get("passingScore", 51))


class CheatEventsIn(BaseModel):
    # 유형만 받는다 — 시각은 서버 기준으로 기록 (클라이언트 시계 조작 방지)
    events: list[str]


CHEAT_EVENT_TYPES = {"pointer_left", "focus_lost", "copy", "paste", "screen_share_stopped"}


@router.post("/{session_id}/cheat-events")
async def record_cheat_events(session_id: int, body: CheatEventsIn, db: AsyncSession = Depends(get_db)):
    """면접 중 이상 행동 이벤트 배치 기록. 면접자 화면에는 아무 표시도 하지 않는다."""
    session = (await db.execute(select(InterviewSession).where(InterviewSession.id == session_id))).scalar_one_or_none()
    if session is None:
        raise HTTPException(status_code=404, detail="세션을 찾을 수 없습니다.")
    accepted = 0
    for ev in body.events[:100]:  # 배치 상한
        if ev in CHEAT_EVENT_TYPES:
            db.add(CheatEvent(session_id=session_id, event_type=ev))
            accepted += 1
    await db.commit()
    return {"accepted": accepted}


@router.get("/{session_id}/cheat-events")
async def get_cheat_events(session_id: int, db: AsyncSession = Depends(get_db)):
    """관리자 결과 화면용: 유형별 횟수 + 발생 시각 목록."""
    rows = (
        await db.execute(
            select(CheatEvent).where(CheatEvent.session_id == session_id).order_by(CheatEvent.occurred_at)
        )
    ).scalars().all()
    counts: dict = {}
    for r in rows:
        counts[r.event_type] = counts.get(r.event_type, 0) + 1
    return {
        "counts": counts,
        "events": [{"type": r.event_type, "occurred_at": str(r.occurred_at)} for r in rows],
    }


@router.post("/{session_id}/recording")
async def upload_recording(session_id: int, video: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    """면접 화면 녹화본 업로드 (세션 종료 시 webm). 저장 경로는 RECORDINGS_DIR env."""
    session = (await db.execute(select(InterviewSession).where(InterviewSession.id == session_id))).scalar_one_or_none()
    if session is None:
        raise HTTPException(status_code=404, detail="세션을 찾을 수 없습니다.")
    os.makedirs(RECORDINGS_DIR, exist_ok=True)
    path = os.path.join(RECORDINGS_DIR, f"session_{session_id}.webm")
    data = await video.read()
    if not data:
        raise HTTPException(status_code=400, detail="빈 파일입니다.")
    with open(path, "wb") as f:
        f.write(data)
    return {"saved": True, "bytes": len(data)}


@router.get("/{session_id}/recording")
async def get_recording(session_id: int):
    path = os.path.join(RECORDINGS_DIR, f"session_{session_id}.webm")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="녹화본이 없습니다.")
    return FileResponse(path, media_type="video/webm")


@router.post("/session", response_model=SessionCreateResponse)
async def create_session(request: SessionCreateRequest, db: AsyncSession = Depends(get_db)):
    session = InterviewSession(
        interviewee_id=request.interviewee_id,
        created_by=request.created_by,
        config_id=request.config_id,
        status="pending",
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return SessionCreateResponse(session_id=session.id, status=session.status)


@router.get("/{session_id}/result", response_model=InterviewResultResponse)
async def get_result(session_id: int, db: AsyncSession = Depends(get_db)):
    # 결과 id 우선, 없으면 세션 id로 조회. (기존 OR 단일조회는 두 조건이 서로 다른
    # 행에 동시에 걸리면 MultipleResultsFound로 500이 났다 — 목록은 결과 id를,
    # 면접자 결과 화면은 세션 id를 넘기기 때문에 둘 다 지원해야 한다)
    record = (
        await db.execute(select(InterviewResult).where(InterviewResult.id == session_id))
    ).scalar_one_or_none()
    if record is None:
        record = (
            await db.execute(
                select(InterviewResult)
                .where(InterviewResult.session_id == session_id)
                .order_by(InterviewResult.id.desc())
            )
        ).scalars().first()

    # 답변 소요 시간 평균 주입: 같은 질문(question_id, 없으면 질문 텍스트)을 받고
    # 같은 수준의 답변(문항 점수 ±10점)을 한 "다른" 면접자들의 answer_seconds 평균.
    if record is not None and isinstance(record.evaluations, list):
        others = (
            await db.execute(select(InterviewResult).where(InterviewResult.id != record.id))
        ).scalars().all()
        pool = []  # (질문 키, 점수, 소요 초)
        for o in others:
            for ev in (o.evaluations or []):
                if not isinstance(ev, dict) or ev.get("answer_seconds") is None:
                    continue
                key = ev.get("question_id") or ev.get("question")
                if key and isinstance(ev.get("score"), (int, float)):
                    pool.append((key, float(ev["score"]), float(ev["answer_seconds"])))
        enriched = []
        for ev in record.evaluations:
            if isinstance(ev, dict):
                ev = dict(ev)
                key = ev.get("question_id") or ev.get("question")
                score = ev.get("score")
                if key and isinstance(score, (int, float)):
                    matches = [sec for (k, s, sec) in pool if k == key and abs(s - float(score)) <= 10]
                    ev["avg_seconds"] = round(sum(matches) / len(matches)) if matches else None
            enriched.append(ev)
        record.evaluations = enriched
    if record is None:
        raise HTTPException(
            status_code=404,
            detail=f"session_id={session_id}에 대한 결과를 찾을 수 없습니다.",
        )
    return InterviewResultResponse(
        session_id=record.session_id,
        total_score=record.total_score,
        cefr_grade=record.cefr_grade,
        cefr_label=record.cefr_label,
        evaluations=record.evaluations,
        strengths=record.strengths,
        weaknesses=record.weaknesses,
        pass_fail="합격" if record.total_score >= _passing_score() else "탈락",
        score_breakdown=record.score_breakdown,
        created_at=str(record.created_at) if record.created_at else None,
    )


from interview.schema import SessionStartRequest, SessionStartResponse
from questions.service import load_config, select_questions


@router.post("/session/start", response_model=SessionStartResponse)
async def start_session(request: SessionStartRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(InterviewSession).where(InterviewSession.id == request.session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="세션을 찾을 수 없습니다.")
    cfg = load_config()
    questions = select_questions(cfg["questions"], cfg["interviewCount"], request.job_role or "")
    session.status = "in_progress"
    await db.commit()
    return SessionStartResponse(session_id=session.id, questions=questions, max_followups=cfg["maxFollowupsPerInterview"], status="in_progress")


@router.get("/stats/current-average")
async def current_average(db: AsyncSession = Depends(get_db)):
    """현시점 전체 면접 결과의 영역별 평균 — 상세 결과 오버레이('현시점' 토글)와
    채용 통계에서 사용한다. 서버에서 집계하며, 결과가 없으면 count=0."""
    result = await db.execute(select(InterviewResult))
    rows = [r for r in result.scalars().all() if r.score_breakdown]
    if not rows:
        return {"count": 0, "averages": None, "total_score_avg": None}
    keys = ["fluency", "content_organization", "grammar", "complexity", "vocabulary",
            "pronunciation", "response_length", "speech_rate", "intonation"]
    sums = {k: 0.0 for k in keys}
    for r in rows:
        for k in keys:
            v = (r.score_breakdown or {}).get(k)
            if isinstance(v, (int, float)):
                sums[k] += float(v)
    n = len(rows)
    return {
        "count": n,
        "averages": {k: round(sums[k] / n, 1) for k in keys},
        "total_score_avg": round(sum((r.total_score or 0) for r in rows) / n, 1),
    }


def _dist_params(values: list[float]) -> dict | None:
    """평균·표본표준편차·표본 수 (Phase 3 정규분포 뷰). n=1이면 std=0."""
    if not values:
        return None
    n = len(values)
    mean = sum(values) / n
    var = sum((x - mean) ** 2 for x in values) / (n - 1) if n > 1 else 0.0
    return {"mean": round(mean, 1), "std": round(var ** 0.5, 1), "n": n}


@router.get("/stats/distribution")
async def score_distribution(db: AsyncSession = Depends(get_db)):
    """현시점 전체 면접 결과의 항목별 평균·표준편차·표본 수 (Phase 3 정규분포 뷰).

    계산은 서버에서 수행하고 프론트는 시각화만 한다. 표본 부족(n<10) 판단·표시는
    프론트 몫 — 여기서는 있는 그대로 반환한다.
    """
    result = await db.execute(select(InterviewResult))
    rows = [r for r in result.scalars().all() if r.score_breakdown]
    keys = ["fluency", "content_organization", "grammar", "complexity", "vocabulary",
            "pronunciation", "response_length", "speech_rate", "intonation"]

    # score_breakdown에 구버전 0~1 비율 값이 섞여 있을 수 있음 — 프론트 norm()과 같은 규칙
    def _norm(v: float) -> float:
        return float(v) * 100 if v <= 1 else float(v)

    metrics = {}
    for k in keys:
        vals = [_norm(v) for r in rows
                if isinstance((v := (r.score_breakdown or {}).get(k)), (int, float))]
        params = _dist_params(vals)
        if params:
            metrics[k] = params
    total = _dist_params([float(r.total_score) for r in rows if r.total_score is not None])
    return {"count": len(rows), "metrics": metrics, "total": total}


@router.get("/sessions")
async def list_sessions(db: AsyncSession = Depends(get_db)):
    from models.db_model import User
    result = await db.execute(
        select(InterviewResult, User)
        .outerjoin(User, InterviewResult.user_id == User.id)
        .order_by(InterviewResult.created_at.desc())
    )
    rows = result.all()
    sessions = []
    for r, u in rows:
        sessions.append({
            "session_id": r.id,
            "interviewee_name": u.name if u else "익명",
            "interviewee_email": u.email if u else None,
            "total_score": r.total_score,
            "cefr_grade": r.cefr_grade,
            "cefr_label": r.cefr_label,
            "pass_fail": "합격" if r.total_score and r.total_score >= _passing_score() else "탈락",
            "created_at": str(r.created_at) if r.created_at else None,
        })
    return sessions
