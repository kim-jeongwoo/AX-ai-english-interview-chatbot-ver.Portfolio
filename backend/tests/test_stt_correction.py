"""Phase A(STT 전문용어 교정) 테스트 — correct_transcript 보수성 검증.

핵심: 진짜 오인식만 고치고(유사도·첫 글자·길이 조건), 정상 문장·어형 변화는
절대 건드리지 않아야 한다. 원본은 항상 그대로 반환 목록과 함께 보존된다.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from evaluation.stt_correction import correct_transcript, load_stt_terms

TERMS = [
    "Kubernetes", "Terraform", "pipeline", "overfitting", "machine learning",
    "PostgreSQL", "hyperparameter", "Docker", "embedding",
]


class TestCorrection:
    def test_single_word_misrecognition(self):
        text = "I deployed the app using Cubernetes on the cloud."
        corrected, cs = correct_transcript(text, TERMS)
        assert "Kubernetes" in corrected
        assert cs == [{"from": "Cubernetes", "to": "Kubernetes"}]

    def test_multiword_split_misrecognition(self):
        # 다단어 window: "terra form" (2토큰) → Terraform
        corrected, cs = correct_transcript("We provisioned it with terra form scripts.", TERMS)
        assert "Terraform" in corrected
        assert cs[0]["from"] == "terra form"

    def test_trailing_punctuation_preserved(self):
        corrected, cs = correct_transcript("I know Cubernetes.", TERMS)
        assert corrected == "I know Kubernetes."


class TestConservativeness:
    def test_normal_sentence_untouched(self):
        text = "I worked on a data project and improved the model accuracy by twenty percent."
        corrected, cs = correct_transcript(text, TERMS)
        assert corrected == text
        assert cs == []

    def test_correct_term_not_counted(self):
        # 이미 올바른 용어(대소문자 차이 포함)는 교정 아님
        corrected, cs = correct_transcript("I use kubernetes and Docker daily.", TERMS)
        assert cs == []

    def test_inflection_not_corrected(self):
        # 복수형 등 어형 변화(prefix 관계)는 오인식이 아니다
        corrected, cs = correct_transcript("We built several pipelines for embeddings.", TERMS)
        assert corrected == "We built several pipelines for embeddings."
        assert cs == []

    def test_phonetically_distant_word_untouched(self):
        # doctor vs Docker: 유사도 임계 미달 → 교정 금지
        corrected, cs = correct_transcript("I visited a doctor yesterday.", TERMS)
        assert corrected == "I visited a doctor yesterday."
        assert cs == []

    def test_disabled_by_env(self, monkeypatch):
        monkeypatch.setenv("STT_TERM_CORRECTION", "false")
        corrected, cs = correct_transcript("I know Cubernetes.", TERMS)
        assert corrected == "I know Cubernetes."
        assert cs == []

    def test_empty_input(self):
        assert correct_transcript("", TERMS) == ("", [])


class TestTermsData:
    def test_default_terms_file_loads(self):
        terms = load_stt_terms()
        assert len(terms) > 100  # 용어집 기반 시드 사전
        assert any(t.lower() == "kubernetes" for t in terms)
