"""
한국어 조사 자동 선택 로직 테스트

실행: backend/ 디렉토리에서 `pytest tests/` 또는 `python -m pytest tests/`
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from questions.generation.korean_particle import (
    attach_particle,
    get_particle,
    has_final_consonant,
)


class TestHasFinalConsonant:
    def test_hangul_with_batchim(self):
        assert has_final_consonant("사람") is True  # 람 -> ㅁ받침

    def test_hangul_without_batchim(self):
        assert has_final_consonant("나무") is False  # 무 -> 받침 없음

    def test_hangul_single_syllable_batchim(self):
        assert has_final_consonant("책") is True

    def test_hangul_single_syllable_no_batchim(self):
        assert has_final_consonant("소") is False

    def test_known_loanword_with_batchim(self):
        assert has_final_consonant("LLM") is True

    def test_known_loanword_without_batchim(self):
        assert has_final_consonant("AI") is False

    def test_known_loanword_case_insensitive(self):
        assert has_final_consonant("rag") is True

    def test_unknown_latin_letter_ending_with_batchim(self):
        # 테이블에 없는 단어 "MODEL" -> 마지막 글자 L -> "엘"(ㄹ받침)
        assert has_final_consonant("MODEL") is True

    def test_unknown_latin_letter_ending_without_batchim(self):
        # 테이블에 없는 단어 "DEMO" -> 마지막 글자 O -> "오"(받침 없음)
        assert has_final_consonant("DEMO") is False

    def test_digit_ending_with_batchim(self):
        assert has_final_consonant("레벨1") is True  # 1 -> 일(ㄹ받침)

    def test_digit_ending_without_batchim(self):
        assert has_final_consonant("레벨2") is False  # 2 -> 이(받침 없음)

    def test_empty_string_defaults_to_false(self):
        assert has_final_consonant("") is False


class TestGetParticle:
    def test_object_particle_with_batchim(self):
        assert get_particle("모델", "object") == "을"

    def test_object_particle_without_batchim(self):
        assert get_particle("데이터", "object") == "를"

    def test_subject_particle_with_batchim(self):
        assert get_particle("RAG", "subject") == "이"

    def test_subject_particle_without_batchim(self):
        assert get_particle("AI", "subject") == "가"

    def test_topic_particle_with_batchim(self):
        assert get_particle("LLM", "topic") == "은"

    def test_topic_particle_without_batchim(self):
        assert get_particle("서비스", "topic") == "는"

    def test_conjunctive_particle_with_batchim(self):
        assert get_particle("모델", "conjunctive") == "과"

    def test_conjunctive_particle_without_batchim(self):
        assert get_particle("데이터", "conjunctive") == "와"

    def test_invalid_particle_type_raises(self):
        import pytest

        with pytest.raises(ValueError):
            get_particle("모델", "unknown_type")


class TestAttachParticle:
    def test_attach_object_particle(self):
        assert attach_particle("RAG", "object") == "RAG을"

    def test_attach_subject_particle(self):
        assert attach_particle("모델", "subject") == "모델이"

    def test_attach_topic_particle(self):
        assert attach_particle("LLM", "topic") == "LLM은"
