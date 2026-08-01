"""Phase B(전사 정제) 테스트 — clean_transcript 규칙과 회귀(정상 답변 무훼손).

핵심: 명백한 이상 패턴(구절 3회 이상 연속 반복, 깨진 문자)만 제거하고,
정상적인 말더듬(2회)·강조 반복·일반 문장은 절대 건드리지 않는다.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from evaluation.transcript_clean import answer_for_scoring, clean_transcript


class TestRepeatCollapse:
    def test_hallucinated_phrase_repetition(self):
        # Whisper 환청 대표 패턴 — 같은 구절 무한 반복
        text = "Thank you. Thank you. Thank you. Thank you. Thank you."
        cleaned, tags = clean_transcript(text)
        assert cleaned == "Thank you."
        assert "repeat_collapse" in tags

    def test_single_token_repetition(self):
        cleaned, tags = clean_transcript("I worked on the the the the project.")
        assert cleaned == "I worked on the project."

    def test_filler_overrun(self):
        cleaned, tags = clean_transcript("So, um, um, um, um, I designed the schema.")
        assert cleaned == "So, um, I designed the schema."

    def test_two_repeats_kept(self):
        # 2회 반복은 정상적 말더듬/강조 — 유지
        text = "It was very very important for the team."
        assert clean_transcript(text) == (text, [])

    def test_repetition_after_normal_text(self):
        cleaned, _ = clean_transcript(
            "I built the model. I built the model. I built the model. Then I deployed it."
        )
        assert cleaned == "I built the model. Then I deployed it."


class TestBrokenChars:
    def test_replacement_and_control_chars_removed(self):
        cleaned, tags = clean_transcript("I used Python� for scripting.")
        assert cleaned == "I used Python for scripting."
        assert "broken_chars" in tags


class TestRegression:
    """정상 전사 샘플 회귀 — 정제 규칙이 멀쩡한 답변을 훼손하면 안 된다."""

    SAMPLES = [
        "I used machine learning to improve the recommendation model and accuracy went up by 20 percent.",
        "My team faced a data quality problem, so I built a validation pipeline with stricter checks.",
        "Well, I think the most challenging part was, you know, coordinating with three different teams.",
        "First I analyzed the logs, then I found the bottleneck, and finally I optimized the query.",
        "Yes. I agree. That project taught me a lot about communication and ownership.",
        "I I want to say that teamwork matters.",  # 2회 말더듬 — 유지
    ]

    def test_normal_answers_untouched(self):
        for s in self.SAMPLES:
            cleaned, tags = clean_transcript(s)
            assert cleaned == s, (s, cleaned, tags)
            assert tags == []

    def test_disabled_by_env(self, monkeypatch):
        monkeypatch.setenv("TRANSCRIPT_CLEANING", "false")
        text = "Thank you. Thank you. Thank you. Thank you."
        assert clean_transcript(text) == (text, [])

    def test_empty(self):
        assert clean_transcript("") == ("", [])


class TestScoringSource:
    def test_default_clean(self):
        text = "Nice. Nice. Nice. Nice. I like Python."
        assert answer_for_scoring(text) == "Nice. I like Python."

    def test_raw_source(self, monkeypatch):
        monkeypatch.setenv("EVAL_ANSWER_SOURCE", "raw")
        text = "Nice. Nice. Nice. Nice. I like Python."
        assert answer_for_scoring(text) == text
