"""IT 기술 용어집 — 번역/해석에서 전문용어를 LLM 추론 없이 결정적으로 조회한다.

data/it_glossary_ko.json의 영어 용어 → 한국어 대역을 사용해:
- find_terms(): 텍스트에 등장하는 용어집 항목 추출 (긴 용어 우선 — 부분 문자열 중복 방지)
- weave_korean(): 한국어 문장에 영어로 남아 있는 용어를 "한국어(English)" 표기로 치환
- glossary_prompt_lines(): LLM 번역 프롬프트에 주입할 "용어 → 대역" 지시 라인 생성
"""
import json
import os
import re
from typing import Dict

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "it_glossary_ko.json")
_glossary: Dict[str, str] | None = None


def load_glossary() -> Dict[str, str]:
    global _glossary
    if _glossary is None:
        try:
            with open(_PATH, encoding="utf-8") as f:
                _glossary = json.load(f)
        except Exception:
            _glossary = {}
    return _glossary


def _term_pattern(term: str) -> re.Pattern:
    # 경계를 ASCII 영숫자 기준으로만 판단한다 — 파이썬 \w는 한글도 포함하므로
    # "generation은"처럼 조사가 붙은 경우 \b/\w 경계가 매칭에 실패한다.
    return re.compile(r"(?<![A-Za-z0-9_])" + re.escape(term) + r"(?![A-Za-z0-9_])", re.IGNORECASE)


def find_terms(text: str) -> Dict[str, str]:
    """텍스트에 등장하는 용어집 항목을 {영어: 한국어}로 반환한다 (긴 용어 우선).

    이미 매칭된 긴 용어에 포함되는 짧은 용어는 제외한다
    (예: 'data leakage'가 잡히면 'data'류 단독 항목은 제외).
    """
    found: Dict[str, str] = {}
    consumed = text.lower()
    for term, ko in sorted(load_glossary().items(), key=lambda kv: -len(kv[0])):
        if _term_pattern(term).search(consumed):
            found[term] = ko
            consumed = _term_pattern(term).sub(" ", consumed)
    return found


def weave_korean(korean_text: str, matched: Dict[str, str] | None = None) -> str:
    """한국어 문장에 영어로 남은 용어집 용어를 "한국어(English)" 표기로 치환한다.

    matched가 None이면 문장 자체에서 용어를 찾는다. 이미 한국어 대역이
    문장에 들어 있으면 건드리지 않는다 (이중 표기 방지).
    """
    if not korean_text:
        return korean_text
    terms = matched if matched is not None else find_terms(korean_text)
    out = korean_text
    for term, ko in sorted(terms.items(), key=lambda kv: -len(kv[0])):
        if ko.split("(")[0] in out:
            continue
        out = _term_pattern(term).sub(f"{ko}({term})", out)
    return out


def glossary_prompt_lines(matched: Dict[str, str]) -> str:
    """번역 프롬프트에 주입할 필수 대역 지시 — 추론 대신 조회를 강제한다."""
    if not matched:
        return ""
    lines = "\n".join(f"- {term} → {ko}({term})" for term, ko in matched.items())
    return f"Use EXACTLY these Korean translations for technical terms:\n{lines}\n"
