"""
backend/questions/generation/config/ 아래 JSON 설정 파일 로더.

axis 정의, 문구 사전, 임계값처럼 내용이 자주 바뀌거나 콘텐츠 팀이 코드 없이 조정할 수 있어야
하는 데이터는 .py 안에 리터럴로 두지 않고 이 폴더의 JSON으로 분리한다. 이 모듈은 모든
generation 서브모듈이 공유하는 단일 로드 경로다 — 경로 계산과 에러 메시지를 한 곳에서 관리한다.
"""
import json
from pathlib import Path

CONFIG_DIR = Path(__file__).resolve().parent / "config"


def load_config(filename: str) -> dict:
    """config/{filename}을 읽어 dict로 반환한다.

    파일이 없으면 정확한 절대 경로를 포함한 FileNotFoundError를, JSON 형식이 깨져 있으면
    파일명과 원인을 포함한 ValueError를 던진다 — 어떤 설정 파일이 문제인지 바로 알 수 있게.
    """
    path = CONFIG_DIR / filename
    if not path.exists():
        raise FileNotFoundError(
            f"설정 파일을 찾을 수 없습니다: {path}. "
            f"backend/questions/generation/config/{filename}이 있는지 확인하세요."
        )

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ValueError(f"설정 파일 {path}의 JSON 형식이 올바르지 않습니다: {e}") from e
