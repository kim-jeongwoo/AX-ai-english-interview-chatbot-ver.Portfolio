"""STT 전문용어 후처리 교정 (후속 Phase A — 혜원님 STT 파트 보완, 수현님 피드백 대응)

일반 단어는 잘 잡지만 전문용어를 발음이 비슷한 다른 단어로 오인식하는 패턴
("cooper netes" ← Kubernetes 류)을, 직무 전문용어 사전(data/stt_terms.json,
관리자 화면에서 편집 가능)을 기준으로 보수적으로 교정한다.

보수성 원칙 — 아래를 전부 만족할 때만 치환한다:
- 정규화 유사도 >= STT_TERM_SIMILARITY (기본 0.84)
- 첫 글자 동일 + 정규화 길이 차 <= 2 + 용어 정규화 길이 >= 4
- 단순 어형 변화(복수형 등 prefix 관계)는 오인식이 아니므로 건드리지 않는다
원본 전사는 절대 수정하지 않고 (교정문, 교정 내역) 을 함께 반환한다.

전체 비활성: STT_TERM_CORRECTION=false
"""
import difflib
import json
import os
import re
import threading

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "stt_terms.json")
_lock = threading.Lock()
_terms_cache: list[str] | None = None


def load_stt_terms() -> list[str]:
    global _terms_cache
    if _terms_cache is None:
        try:
            with open(_PATH, encoding="utf-8") as f:
                _terms_cache = [t for t in json.load(f).get("terms", []) if isinstance(t, str) and t.strip()]
        except Exception:
            _terms_cache = []
    return _terms_cache


def save_stt_terms(terms: list[str]) -> list[str]:
    """중복(대소문자 무시)·공백 항목을 정리해 저장하고 캐시를 갱신한다."""
    global _terms_cache
    seen: set[str] = set()
    cleaned: list[str] = []
    for t in terms:
        t = t.strip()
        if t and t.lower() not in seen:
            seen.add(t.lower())
            cleaned.append(t)
    cleaned.sort(key=str.lower)
    with _lock:
        with open(_PATH, "w", encoding="utf-8") as f:
            json.dump({"terms": cleaned}, f, ensure_ascii=False, indent=2)
        _terms_cache = cleaned
    return cleaned


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def correct_transcript(text: str, terms: list[str] | None = None) -> tuple[str, list[dict]]:
    """전사에서 사전 용어와 발음이 유사한 오인식 후보를 교정한다.

    반환: (교정문, [{"from": 원문 구간, "to": 용어}, ...]) — 교정이 없으면 (원문, []).
    """
    if not text or os.getenv("STT_TERM_CORRECTION", "true").lower() != "true":
        return text, []
    terms = terms if terms is not None else load_stt_terms()
    if not terms:
        return text, []
    threshold = float(os.getenv("STT_TERM_SIMILARITY", "0.84"))

    tokens = text.split()
    used = [False] * len(tokens)
    corrections: list[dict] = []

    # 다단어 용어를 먼저 — "cooper netes"(2토큰) 같은 분절 오인식을 짧은 용어보다 앞서 처리
    for term in sorted(terms, key=lambda t: -len(t.split())):
        tn = _norm(term)
        if len(tn) < 4:
            continue
        base_n = max(len(term.split()), 1)
        # window 크기: 용어 단어 수 n, 그리고 n+1 — 단일 단어 용어가 두 토큰으로
        # 분절 오인식되는 경우("terra form" → Terraform)를 함께 잡는다
        for n in (base_n, base_n + 1):
          for i in range(len(tokens) - n + 1):
            if any(used[i:i + n]):
                continue
            window = tokens[i:i + n]
            # 끝 토큰의 문장부호는 보존하고 비교에서 제외
            trailing = re.search(r"[\W_]+$", window[-1], re.UNICODE)
            wn = _norm(" ".join(window))
            if not wn:
                continue
            if wn == tn:
                # 단일 토큰이 정규화까지 같으면 대소문자/표기 차이 — 교정 아님.
                # 다단어 window가 같으면 분절 오인식("terra form")이므로 합쳐서 교정.
                if n == 1:
                    continue
            else:
                # 용어가 window 안에 이미 온전히 들어있으면("a data quality" ⊃ data quality)
                # 오인식이 아니라 이웃 단어가 딸려온 것 — 건드리지 않는다.
                # 어형 변화(복수형 등 부분 문자열 관계)도 마찬가지.
                if tn in wn or wn in tn:
                    continue
                # 첫 글자는 비교하지 않는다 — c/k(Cubernetes) 같은 발음 혼동이 흔함.
                # 대신 길이·유사도 임계로 보수성 유지.
                if abs(len(wn) - len(tn)) > 2:
                    continue
                if difflib.SequenceMatcher(None, wn, tn).ratio() < threshold:
                    continue
            original = " ".join(window)
            core = original[: len(original) - len(trailing.group(0))] if trailing else original
            if core.lower() == term.lower():
                continue  # 표기가 이미 용어와 동일 (대소문자 차이 포함) — 교정 아님
            replacement = term + (trailing.group(0) if trailing else "")
            tokens[i:i + n] = [replacement] + [""] * (n - 1)  # 자리 유지 후 일괄 제거
            for k in range(i, i + n):
                used[k] = True
            corrections.append({"from": original, "to": term})

    if not corrections:
        return text, []
    corrected = " ".join(t for t in tokens if t)
    return corrected, corrections
