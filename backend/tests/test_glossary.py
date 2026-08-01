"""IT 용어집(glossary) 조회/치환 테스트 — 추론 없는 결정적 동작 검증."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from evaluation.glossary import find_terms, glossary_prompt_lines, load_glossary, weave_korean


class TestFindTerms:
    def test_finds_terms_case_insensitive(self):
        found = find_terms("I fixed Data Leakage in the pipeline.")
        assert found.get("data leakage") == "데이터 누수"
        assert found.get("pipeline") == "파이프라인"

    def test_longer_term_wins_over_substring(self):
        # 'data pipeline'이 잡히면 그 안의 'pipeline' 단독 매칭은 제외된다
        found = find_terms("We built a data pipeline.")
        assert "data pipeline" in found
        assert "pipeline" not in found

    def test_no_match_returns_empty(self):
        assert find_terms("I like coffee and books.") == {}


class TestWeaveKorean:
    def test_replaces_english_terms_in_korean_text(self):
        ko = "정밀하게 말씀드리자면, data freshness 맥락에서 content generation은 어떻게 처리했나요?"
        out = weave_korean(ko)
        assert "데이터 최신성(data freshness)" in out
        assert "콘텐츠 생성(content generation)" in out

    def test_does_not_double_annotate(self):
        # 한국어 대역이 이미 들어 있으면 건드리지 않는다
        ko = "데이터 누수(data leakage)를 어떻게 막았나요?"
        assert weave_korean(ko) == ko

    def test_empty_and_plain_text_passthrough(self):
        assert weave_korean("") == ""
        assert weave_korean("안녕하세요.") == "안녕하세요."


class TestGlossaryPromptLines:
    def test_prompt_contains_exact_pairs(self):
        lines = glossary_prompt_lines({"data leakage": "데이터 누수"})
        assert "data leakage → 데이터 누수(data leakage)" in lines

    def test_empty_matched_returns_empty(self):
        assert glossary_prompt_lines({}) == ""


def test_glossary_loads_and_is_nonempty():
    g = load_glossary()
    assert len(g) > 80
    assert all(isinstance(k, str) and isinstance(v, str) for k, v in g.items())
