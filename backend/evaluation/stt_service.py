import os, shutil, subprocess, tempfile
from fastapi import HTTPException, UploadFile

SUPPORTED_FORMATS = {"webm","wav","mp3","m4a","mp4","mpeg","mpga","oga","ogg","flac"}
MAX_FILE_SIZE = 25 * 1024 * 1024
_model = None

def _ffmpeg(): return shutil.which("ffmpeg") or "ffmpeg"


def _get_model():
    global _model
    if _model is None:
        try:
            from faster_whisper import WhisperModel
            import torch
            device = "cuda" if torch.cuda.is_available() else "cpu"
            # STT_MODEL: base(기본, 빠름) / small(억양 강한 영어에서 언어 오감지·오인식이
            # 눈에 띄게 줄어듦 — Phase A 검증 참조. CPU 기준 약 2~3배 느림)
            _model = WhisperModel(os.getenv("STT_MODEL", "base"), device=device, compute_type="int8")
        except ImportError:
            import whisper, torch
            _model = whisper.load_model("small")
            _model._is_openai = True
    return _model

def _extract_audio(src: str, dst: str):
    try:
        subprocess.run([_ffmpeg(),"-y","-i",src,"-ar","16000","-ac","1","-f","wav",dst],
            check=True,capture_output=True)
    except Exception:
        pass

def _build_initial_prompt(question: str | None) -> str | None:
    """디코딩 편향용 initial_prompt 구성 — 도메인 용어 + 현재 질문 컨텍스트.

    Whisper는 initial_prompt를 직전 문맥으로 취급해 등장 용어 쪽으로 디코딩을
    편향시킨다. 질문 텍스트를 함께 주면 답변에 나올 전문용어 인식률이 올라간다
    (후속 Phase A — 수현님 피드백). 프롬프트 창(~224토큰) 초과 방지를 위해
    질문은 300자로 자른다. STT_DOMAIN_PROMPT=""로 도메인 프롬프트만 비활성 가능.
    """
    domain = os.getenv(
        "STT_DOMAIN_PROMPT",
        "This is a technical job interview about machine learning, data engineering, "
        "embedding, data leakage, deployment, pipeline, recall, precision, overfitting, "
        "hyperparameter, fine-tuning, ground truth, database schema, API, latency.",
    ).strip()
    parts = [domain] if domain else []
    if question and question.strip():
        parts.append(f'The interviewer asked: "{question.strip()[:300]}"')
    return " ".join(parts) or None


async def transcribe_audio(
    audio: UploadFile, question: str | None = None
) -> tuple[str, str, float | None, float | None]:
    """음성 → (텍스트, 감지 언어, 오디오 길이(초), 평균 로그확률).

    오디오 길이·avg_logprob은 채점 실측용(말속도 WPM, 발음 신뢰도 근사) —
    Phase 1 채점 공정성: 고정값 대신 실측 가능한 지표를 사용한다.
    구할 수 없으면 None (텍스트 입력 답변 등은 해당 지표 미측정 처리).
    question: 현재 면접 질문 — initial_prompt에 주입해 전문용어 인식률을 높인다.
    """
    if not audio or not audio.filename:
        raise HTTPException(status_code=400, detail="음성 파일 없음")
    ext = audio.filename.rsplit(".",1)[-1].lower() if "." in audio.filename else "webm"
    if ext not in SUPPORTED_FORMATS:
        raise HTTPException(status_code=400, detail=f"미지원: {ext}")
    audio_bytes = await audio.read()
    if not audio_bytes: raise HTTPException(status_code=400, detail="빈 파일")
    model = _get_model()
    tmp_path = wav_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=f".{ext}",delete=False) as t:
            t.write(audio_bytes);tmp_path=t.name
        pp=tmp_path
        if ext!="wav":
            wav_path=tmp_path.replace(f".{ext}",".wav")
            _extract_audio(tmp_path,wav_path)
            if os.path.exists(wav_path):pp=wav_path
        initial_prompt = _build_initial_prompt(question)
        if hasattr(model,"_is_openai"):
            result = model.transcribe(pp,language=None,initial_prompt=initial_prompt)
            segs_o = result.get("segments") or []
            duration_o = max((s.get("end", 0.0) for s in segs_o), default=None)
            logprobs_o = [s["avg_logprob"] for s in segs_o if s.get("avg_logprob") is not None]
            avg_lp_o = sum(logprobs_o)/len(logprobs_o) if logprobs_o else None
            return result["text"].strip(), result.get("language") or "en", duration_o, avg_lp_o
        # vad_filter: 무음/비발화 구간을 제거해 침묵 녹음에서 Whisper가
        # 존재하지 않는 문장을 지어내는(hallucination) 문제를 차단한다.
        # 발화가 전혀 없으면 세그먼트가 비어 빈 문자열이 반환된다.
        segs,info=model.transcribe(pp,language=None,beam_size=5,vad_filter=True,initial_prompt=initial_prompt)
        seg_list=list(segs)  # generator — 텍스트/로그확률 이중 사용을 위해 실체화
        text=" ".join(s.text for s in seg_list).strip()
        logprobs=[s.avg_logprob for s in seg_list if s.avg_logprob is not None]
        avg_lp=sum(logprobs)/len(logprobs) if logprobs else None
        duration=float(info.duration) if getattr(info,"duration",None) else None
        return text, info.language, duration, avg_lp
    except HTTPException:raise
    except Exception as e:raise HTTPException(500,detail=f"STT:{e}")
    finally:
        for p in [tmp_path,wav_path]:
            if p and os.path.exists(p):
                try:os.remove(p)
                except:pass
