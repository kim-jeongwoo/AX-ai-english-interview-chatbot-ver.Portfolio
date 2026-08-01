import contextlib
import io
import os
import re
import uuid


@contextlib.contextmanager
def _suppress_output():
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        yield


MASKED_DIR = "masked"
FACE_MODEL = "ArcFace"
FACE_DETECTOR = "retinaface"
DISTANCE_METRIC = "cosine"

_ocr_reader = None


def _cv2():
    import cv2
    return cv2


def _np():
    import numpy as np
    return np


def _get_ocr_reader():
    global _ocr_reader
    if _ocr_reader is None:
        import easyocr
        with _suppress_output():
            _ocr_reader = easyocr.Reader(["ko", "en"], gpu=False)
    return _ocr_reader


MAX_WIDTH = 800


def _bytes_to_bgr(data: bytes):
    np = _np()
    cv2 = _cv2()
    arr = np.frombuffer(data, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("이미지를 디코딩할 수 없습니다.")
    return img


def _resize_for_model(img):
    cv2 = _cv2()
    h, w = img.shape[:2]
    if w <= MAX_WIDTH:
        return img
    scale = MAX_WIDTH / w
    return cv2.resize(img, (MAX_WIDTH, int(h * scale)), interpolation=cv2.INTER_AREA)


def _save_masked(img) -> str:
    cv2 = _cv2()
    os.makedirs(MASKED_DIR, exist_ok=True)
    filename = f"masked_{uuid.uuid4().hex[:10]}.jpg"
    path = os.path.join(MASKED_DIR, filename)
    cv2.imwrite(path, img)
    return path


def mask_id_card(img):
    np = _np()
    cv2 = _cv2()
    reader = _get_ocr_reader()
    pattern = re.compile(r"\d{6}-?\d{1,7}")

    with _suppress_output():
        results = reader.readtext(img)

    masked = img.copy()
    for (bbox, text, _conf) in results:
        cleaned = text.replace(" ", "")
        if not pattern.search(cleaned):
            continue
        pts = np.array(bbox, dtype=np.int32)
        x1, y1 = int(pts[:, 0].min()), int(pts[:, 1].min())
        x2, y2 = int(pts[:, 0].max()), int(pts[:, 1].max())
        mid_x = x1 + (x2 - x1) // 2
        cv2.rectangle(masked, (mid_x, y1 - 2), (x2, y2 + 2), (0, 0, 0), -1)

    return masked


def _extract_embedding(img, anti_spoofing: bool = False):
    """이미지에서 얼굴 임베딩을 1회만 추출한다. anti_spoofing=True면 실물 촬영 여부도 함께 검사한다."""
    from deepface import DeepFace
    from deepface.modules.exceptions import SpoofDetected

    try:
        with _suppress_output():
            reps = DeepFace.represent(
                img_path=img,
                model_name=FACE_MODEL,
                detector_backend=FACE_DETECTOR,
                enforce_detection=False,
                anti_spoofing=anti_spoofing,
            )
    except SpoofDetected:
        return None, True

    if not reps:
        return None, False
    return reps[0]["embedding"], False


def _compare_embeddings(embedding1, embedding2) -> tuple:
    """이미 추출된 임베딩끼리 비교 — 얼굴 재검출 없이 거리만 계산한다."""
    from deepface import DeepFace

    with _suppress_output():
        result = DeepFace.verify(
            img1_path=embedding1,
            img2_path=embedding2,
            model_name=FACE_MODEL,
            distance_metric=DISTANCE_METRIC,
            silent=True,
        )
    verified = bool(result.get("verified", False))
    distance = float(result.get("distance", 1.0))
    threshold = float(result.get("threshold", 0.68))
    score = round(max(0.0, min(1.0, 1.0 - distance / threshold)), 2) if threshold > 0 else 0.0
    return verified, score


def run_verification_pipeline(
    resume_bytes: bytes,
    id_card_bytes: bytes,
    webcam_bytes: bytes,
    applicant_id: str,
) -> dict:
    img_resume = _resize_for_model(_bytes_to_bgr(resume_bytes))
    img_id_card = _bytes_to_bgr(id_card_bytes)
    img_webcam = _resize_for_model(_bytes_to_bgr(webcam_bytes))

    img_id_masked = mask_id_card(img_id_card)
    masked_id_path = _save_masked(img_id_masked)
    img_id_s = _resize_for_model(img_id_masked)

    # 이미지당 얼굴 검출+임베딩 추출을 1회만 수행하고 재사용한다 (기존엔 이미지당 최대 2회 중복 검출).
    emb_resume, _ = _extract_embedding(img_resume)
    emb_id, _ = _extract_embedding(img_id_s)
    emb_webcam, is_spoof = _extract_embedding(img_webcam, anti_spoofing=True)

    if emb_resume is None or emb_id is None or emb_webcam is None:
        raise ValueError("얼굴을 인식할 수 없는 이미지가 포함되어 있습니다. 정면이 잘 보이는 사진으로 다시 시도해주세요.")

    verified_resume_id, score_resume_id = _compare_embeddings(emb_resume, emb_id)
    verified_id_webcam, score_id_webcam = _compare_embeddings(emb_id, emb_webcam)

    face_matched = verified_resume_id and verified_id_webcam
    status = "PASS" if face_matched and not is_spoof else "FAIL"

    result = {
        "applicant_id": applicant_id,
        "verification_status": status,
        "spoof_detected": is_spoof,
        "masked_id_url": masked_id_path,
        "match_scores": {
            "resume_vs_id": score_resume_id,
            "id_vs_webcam": score_id_webcam,
        },
    }

    del img_id_card, id_card_bytes, resume_bytes, webcam_bytes
    return result
