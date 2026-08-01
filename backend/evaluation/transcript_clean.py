"""전사 정제 파이프라인 (후속 Phase B — 수현님 피드백: STT 오류가 그대로
꼬리질문 생성·채점에 흡수되는 문제).

명백한 이상 패턴만 제거하는 **규칙 기반 경량 정제**다. LLM 정제는 쓰지 않는다
(원문 왜곡 위험). 원본 전사는 절대 수정하지 않으며, (정제본, 적용 규칙 태그)를
반환해 호출부가 별도 필드로 다루게 한다.

규칙:
- repeat_collapse : 같은 구절(1~4단어)이 3회 이상 연속 반복되면 1회로 축약
                    (Whisper 환청의 대표 패턴: "Thank you. Thank you. Thank you...")
- broken_chars    : 제어 문자·대체 문자(U+FFFD) 제거
- whitespace      : 연속 공백 정리 (다른 규칙 적용 시 부산물 정리용, 단독 태그 아님)

전체 비활성: TRANSCRIPT_CLEANING=false
"""
import os
import re
import unicodedata

# 반복으로 판단할 최소 연속 횟수 — 2회는 정상적 말더듬/강조("very very")일 수 있어 제외
_MIN_REPEAT = 3
_MAX_PHRASE_WORDS = 4


def _norm_token(t: str) -> str:
    return re.sub(r"[^\w']", "", t.lower())


def _collapse_repeats(tokens: list[str]) -> tuple[list[str], bool]:
    """같은 구절(1~_MAX_PHRASE_WORDS 단어)의 3회 이상 연속 반복을 1회로 축약한다."""
    out: list[str] = []
    i = 0
    collapsed = False
    n_tokens = len(tokens)
    while i < n_tokens:
        matched = False
        for n in range(_MAX_PHRASE_WORDS, 0, -1):
            if i + n > n_tokens:
                continue
            phrase = [_norm_token(t) for t in tokens[i:i + n]]
            if not any(phrase):
                continue
            repeats = 1
            j = i + n
            while j + n <= n_tokens and [_norm_token(t) for t in tokens[j:j + n]] == phrase:
                repeats += 1
                j += n
            if repeats >= _MIN_REPEAT:
                # 첫 구절만 유지하되, 반복 블록 마지막 토큰의 문장부호는 살린다
                kept = tokens[i:i + n]
                last_tail = re.search(r"[\W_]+$", tokens[j - 1], re.UNICODE)
                first_tail = re.search(r"[\W_]+$", kept[-1], re.UNICODE)
                if last_tail and not first_tail:
                    kept = kept[:-1] + [kept[-1] + last_tail.group(0)]
                out.extend(kept)
                i = j
                collapsed = True
                matched = True
                break
        if not matched:
            out.append(tokens[i])
            i += 1
    return out, collapsed


def clean_transcript(text: str) -> tuple[str, list[str]]:
    """전사에서 명백한 이상 패턴만 제거한 (정제본, 적용 규칙 태그)를 반환한다.

    정제할 것이 없으면 (원문 그대로, []) — 원본은 어떤 경우에도 훼손하지 않는다.
    """
    if not text or os.getenv("TRANSCRIPT_CLEANING", "true").lower() != "true":
        return text, []
    tags: list[str] = []

    # 깨진 문자: 제어 문자(Cc/Cf, 개행 제외)·대체 문자 제거
    stripped = "".join(
        ch for ch in text
        if ch != "�" and (ch in "\n\t" or unicodedata.category(ch) not in ("Cc", "Cf"))
    )
    if stripped != text:
        tags.append("broken_chars")

    tokens = stripped.split()
    tokens, collapsed = _collapse_repeats(tokens)
    if collapsed:
        tags.append("repeat_collapse")

    if not tags:
        return text, []
    return " ".join(tokens), tags


def answer_for_scoring(answer: str) -> str:
    """채점 입력 선택 — EVAL_ANSWER_SOURCE=clean(기본)|raw.

    raw로 두면 정제 없이 원본 그대로 채점한다 (정제 규칙 영향 분리 진단용).
    """
    if os.getenv("EVAL_ANSWER_SOURCE", "clean").lower() == "raw":
        return answer
    return clean_transcript(answer)[0]
