import hashlib
import os

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from vision.service import run_verification_pipeline

router = APIRouter(prefix="/vision", tags=["본인인증"])
security = HTTPBearer()

_ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp"}


def _check_ext(filename: str) -> None:
    ext = os.path.splitext(filename or "")[-1].lower()
    if ext not in _ALLOWED_EXT:
        raise HTTPException(status_code=400, detail=f"지원하지 않는 파일 형식입니다: {filename}")


def _check_not_duplicate(resume_bytes: bytes, id_card_bytes: bytes, webcam_bytes: bytes) -> None:
    hashes = {
        "resume_vs_id": (resume_bytes, id_card_bytes),
        "id_vs_webcam": (id_card_bytes, webcam_bytes),
        "resume_vs_webcam": (resume_bytes, webcam_bytes),
    }
    for pair_name, (a, b) in hashes.items():
        if hashlib.sha256(a).digest() == hashlib.sha256(b).digest():
            raise HTTPException(
                status_code=422,
                detail=f"동일한 이미지 파일이 중복 제출되었습니다 ({pair_name}). 각기 다른 사진을 업로드해주세요.",
            )


async def _get_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> int:
    secret_key = os.getenv("SECRET_KEY")
    algorithm = os.getenv("ALGORITHM", "HS256")
    try:
        payload = jwt.decode(credentials.credentials, secret_key, algorithms=[algorithm])
        return int(payload.get("sub"))
    except (JWTError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="인증 정보가 올바르지 않습니다.")


@router.post("/verify", summary="면접자 본인 확인")
async def verify(
    img_resume: UploadFile = File(..., description="이력서 증명사진"),
    img_id_card: UploadFile = File(..., description="신분증 원본 사진"),
    img_webcam: UploadFile = File(..., description="웹캠 실시간 프레임"),
    user_id: int = Depends(_get_user_id),
):
    for f in [img_resume, img_id_card, img_webcam]:
        _check_ext(f.filename)

    resume_bytes = await img_resume.read()
    id_card_bytes = await img_id_card.read()
    webcam_bytes = await img_webcam.read()

    _check_not_duplicate(resume_bytes, id_card_bytes, webcam_bytes)

    try:
        result = run_verification_pipeline(
            resume_bytes=resume_bytes,
            id_card_bytes=id_card_bytes,
            webcam_bytes=webcam_bytes,
            applicant_id=str(user_id),
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    return result
