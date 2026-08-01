import re
from functools import lru_cache

import nltk
import spacy

_FUNCTION_POS = {"DET", "ADP", "PRON", "AUX", "CCONJ", "SCONJ", "PART"}
_SUBORDINATE_DEPS = {"advcl", "ccomp", "relcl", "csubj", "acl"}
_CLAUSE_HEAD_DEPS = {"ROOT", "advcl", "ccomp", "relcl", "conj"}

# 텍스트에 오디오 정보가 없어 측정 불가능한 하위 항목(첫 발화 시작 시간)의 대체 고정값.
# 발음/말속도/억양과 동일한 관행: 실제 오디오 타임스탬프가 준비되면 대체 필요.
FLUENCY_START_TIME_DEFAULT = 70.0


@lru_cache(maxsize=1)
def _nlp():
    return spacy.load("en_core_web_sm")


@lru_cache(maxsize=1)
def _brown_freqs():
    try:
        from nltk.corpus import brown
        return nltk.FreqDist(w.lower() for w in brown.words())
    except LookupError:
        nltk.download("brown", quiet=True)
        from nltk.corpus import brown
        return nltk.FreqDist(w.lower() for w in brown.words())


def _interpolate(value: float, points: list[tuple[float, float]]) -> float:
    """points는 (x, score) 오름차순 목록. 구간 사이는 선형 보간, 범위 밖은 양 끝값 고정."""
    if value <= points[0][0]:
        return points[0][1]
    if value >= points[-1][0]:
        return points[-1][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= value <= x1:
            ratio = (value - x0) / (x1 - x0)
            return y0 + ratio * (y1 - y0)
    return points[-1][1]


def complexity_score(text: str) -> float:
    doc = _nlp()(text)
    sentences = list(doc.sents)
    if not sentences:
        return 20.0

    clause_heads = [
        tok for tok in doc
        if tok.dep_ in _CLAUSE_HEAD_DEPS and tok.pos_ in ("VERB", "AUX")
    ]
    clause_density = len(clause_heads) / len(sentences)
    density_score = _interpolate(
        clause_density, [(1.0, 20), (1.2, 40), (1.4, 60), (1.6, 80), (2.0, 100)]
    )

    words = [t for t in doc if t.is_alpha]
    avg_sentence_len = len(words) / len(sentences)
    length_score = _interpolate(
        avg_sentence_len, [(5, 20), (8, 40), (12, 60), (16, 80), (25, 100)]
    )

    return density_score * 0.5 + length_score * 0.5


def vocabulary_score(text: str) -> float:
    doc = _nlp()(text)
    freqs = _brown_freqs()

    content_words = [tok.text.lower() for tok in doc if tok.pos_ not in _FUNCTION_POS and tok.is_alpha]
    if not content_words:
        return 20.0

    advanced_count = sum(1 for w in content_words if freqs[w] < 30)
    advanced_ratio = advanced_count / len(content_words) * 100
    advanced_score = _interpolate(
        advanced_ratio, [(5, 20), (10, 40), (15, 60), (20, 80), (25, 100)]
    )

    # 단순 반복 횟수 대신 길이에 덜 민감한 어휘 다양성 지수(Guiraud's Index =
    # 고유 어근 수 / sqrt(전체 단어 수))를 사용한다. "model", "accuracy"처럼
    # 일반 코퍼스에서는 흔하지만 AI/ML 맥락에서는 꼭 필요한 용어를 반복했다고
    # 감점하면, 길고 상세한 답변일수록 불리해지는 역전 현상이 생기기 때문이다.
    content_lemmas = [tok.lemma_.lower() for tok in doc if tok.pos_ not in _FUNCTION_POS and tok.is_alpha]
    guiraud_index = len(set(content_lemmas)) / (len(content_lemmas) ** 0.5)
    diversity_score = _interpolate(
        guiraud_index, [(2.0, 20), (3.0, 40), (4.0, 60), (5.0, 80), (6.5, 100)]
    )

    return advanced_score * 0.5 + diversity_score * 0.5


def response_length_score(text: str) -> float:
    """오디오 침묵 비율 기반 원 기준 대신, STT 텍스트 분량으로 대체한 프록시 지표.
    타임스탬프가 보존되도록 STT 파이프라인이 개선되면 원래 방식으로 교체 필요."""
    word_count = len(re.findall(r"[A-Za-z']+", text))
    return _interpolate(word_count, [(30, 20), (60, 40), (100, 60), (150, 80), (200, 100)])


def fluency_subordinate_score(text: str) -> float:
    doc = _nlp()(text)
    words = [t for t in doc if t.is_alpha]
    if not words:
        return 20.0
    subordinate_count = sum(1 for tok in doc if tok.dep_ in _SUBORDINATE_DEPS)
    # 분모에 최소 기준(50단어)을 둬서, 답변이 짧을 때 종속절 한두 개만으로
    # 비율이 과도하게 부풀려지는 것을 막는다.
    per_100_words = subordinate_count / max(len(words), 50) * 100
    return _interpolate(per_100_words, [(0, 20), (1.5, 40), (3.5, 60), (5.5, 80), (7, 100)])


def fluency_score(text: str) -> float:
    return FLUENCY_START_TIME_DEFAULT * 0.5 + fluency_subordinate_score(text) * 0.5
