"""
꼬리질문 선택 로직 테스트

실행: backend/ 디렉토리에서 `pytest tests/` 또는 `python -m pytest tests/`
"""
import sys
from pathlib import Path

# backend/ 패키지 경로를 sys.path에 추가
sys.path.insert(0, str(Path(__file__).parent.parent))

from evaluation.question_service import (
    KEYWORD_FOLLOWUPS,
    PSM_FOLLOWUPS,
    QUESTION_FOLLOWUPS,
    _matches_any_keyword,
    _select_followup,
    detect_psm_stage,
)


# ---------------------------------------------------------------------------
# 유틸리티
# ---------------------------------------------------------------------------

def _all_followup_en(question_id: str) -> set:
    return {e["followup_en"] for e in QUESTION_FOLLOWUPS[question_id]}


# ---------------------------------------------------------------------------
# 1. question_id 전용 풀 — 키워드 매칭 시 전용 풀에서 선택
# ---------------------------------------------------------------------------

class TestQuestionIdPool:
    def test_b1_001_rag_keyword_returns_from_pool(self):
        """B1-001에 RAG 키워드 포함 시 전용 풀 FUQ가 반환되어야 한다."""
        answer = "I used RAG to retrieve relevant context before generating the response, which significantly reduced hallucinations in our system."
        result = _select_followup(answer, "Q-DEV-C01-B1-001")
        assert result in _all_followup_en("Q-DEV-C01-B1-001"), (
            f"Expected result from Q-DEV-C01-B1-001 pool, got: {result!r}"
        )

    def test_c1_001_vendor_lockin_returns_from_pool(self):
        """C1-001에 vendor lock-in 키워드 포함 시 전용 풀에서 선택되어야 한다."""
        answer = (
            "The key concern is vendor lock-in because once you build on a proprietary foundation model "
            "you lose the ability to migrate without significant cost and rearchitecting effort."
        )
        result = _select_followup(answer, "Q-DEV-C01-C1-001")
        assert result in _all_followup_en("Q-DEV-C01-C1-001"), (
            f"Expected result from Q-DEV-C01-C1-001 pool, got: {result!r}"
        )

    def test_b2_003_context_window_returns_from_pool(self):
        """B2-003에 context window 키워드 포함 시 전용 풀에서 선택되어야 한다."""
        answer = (
            "The bigger context window fundamentally changed how I approach document retrieval "
            "because I can now fit more chunks directly into the prompt without a separate RAG step."
        )
        result = _select_followup(answer, "Q-DEV-C01-B2-003")
        assert result in _all_followup_en("Q-DEV-C01-B2-003"), (
            f"Expected result from Q-DEV-C01-B2-003 pool, got: {result!r}"
        )

    def test_pool_result_is_not_global_keyword_followup(self):
        """전용 풀에서 선택될 때 전역 KEYWORD_FOLLOWUPS 템플릿이 반환되면 안 된다."""
        global_templates = {
            q for questions in KEYWORD_FOLLOWUPS.values() for q in questions
        }
        answer = (
            "I applied RAG to solve the hallucination problem in our production LLM service "
            "and measured the improvement with precision and recall metrics."
        )
        # 여러 번 실행해 랜덤 결과도 확인
        for _ in range(20):
            result = _select_followup(answer, "Q-DEV-C01-B1-001")
            assert result not in global_templates, (
                f"Global keyword template leaked into pool result: {result!r}"
            )


# ---------------------------------------------------------------------------
# 2. question_id 전용 풀 — 키워드 미매칭 시 PSM fallback
# ---------------------------------------------------------------------------

class TestQuestionIdPoolNoKeywordMatch:
    def test_no_keyword_match_falls_to_psm(self):
        """전용 풀은 있지만 키워드가 없으면 PSM_FOLLOWUPS에서 선택되어야 한다."""
        # B1-001 풀의 트리거 키워드(RAG, fine-tuning, latency, cost)가 없는 답변
        answer = (
            "I struggled with getting the team to agree on a consistent approach. "
            "Eventually I solved it by setting up a weekly sync meeting."
        )
        psm_templates = {q for qs in PSM_FOLLOWUPS.values() for q in qs}
        result = _select_followup(answer, "Q-DEV-C01-B1-001")
        assert result in psm_templates, (
            f"Expected PSM fallback, got: {result!r}"
        )

    def test_no_keyword_match_does_not_use_global_keywords(self):
        """키워드 미매칭 시 전역 KEYWORD_FOLLOWUPS가 사용되면 안 된다 (PSM 직행)."""
        global_templates = {
            q for questions in KEYWORD_FOLLOWUPS.values() for q in questions
        }
        answer = (
            "It was a difficult challenge to get everyone aligned. "
            "We solved it by creating shared documentation and improved our process significantly."
        )
        for _ in range(20):
            result = _select_followup(answer, "Q-DEV-C01-B2-001")
            assert result not in global_templates, (
                f"Global keyword template should not appear for known question_id: {result!r}"
            )


# ---------------------------------------------------------------------------
# 3. question_id 없음 — 기존 전역 KEYWORD_FOLLOWUPS 동작 보장 (하위 호환)
# ---------------------------------------------------------------------------

class TestBackwardCompatibility:
    def test_no_question_id_bert_keyword_uses_global(self):
        """question_id 없이 BERT/LLM 언급 시 전역 KEYWORD_FOLLOWUPS에서 선택.

        origin/dev-v2 merge로 KEYWORD_FOLLOWUPS가 25+패턴으로 늘어나면서, 기존
        "bert|gpt|transformer|llm|attention" 통합 키가 "transformer|attention|
        self.attention"과 "bert|gpt|llm|large language model" 두 개로 분리됐다.
        answer에서 "transformer"를 빼서 어느 패턴이 매칭되는지 모호해지지 않게 했다.
        """
        answer = (
            "I fine-tuned a BERT-based LLM for our document classification task "
            "and achieved a significant improvement over the baseline."
        )
        global_bert_options = set(
            KEYWORD_FOLLOWUPS[r"\b(bert|gpt|llm|large language model)\b"]
        )
        result = _select_followup(answer, None)
        assert result in global_bert_options, (
            f"Expected global BERT/LLM keyword followup, got: {result!r}"
        )

    def test_no_question_id_deploy_keyword_uses_global(self):
        """question_id 없이 deploy/production 언급 시 전역 KEYWORD_FOLLOWUPS에서 선택.

        기존 "deploy|production|pipeline|mlops" 통합 키가 "deploy|production|
        inference|serving|latency|throughput"과 "docker|kubernetes|mlops|
        pipeline|ci.?cd" 두 개로 분리됐다. answer에서 mlops/pipeline을 빼서
        전자만 매칭되게 했다.
        """
        answer = (
            "We deployed the model into production, and it now serves real-time "
            "requests with much lower latency than our old system."
        )
        global_deploy_options = set(
            KEYWORD_FOLLOWUPS[r"\b(deploy|production|inference|serving|latency|throughput)\b"]
        )
        result = _select_followup(answer, None)
        assert result in global_deploy_options, (
            f"Expected global deploy keyword followup, got: {result!r}"
        )

    def test_no_question_id_no_keyword_falls_to_psm(self):
        """question_id 없이 키워드도 없으면 PSM_FOLLOWUPS에서 선택.

        origin/dev-v2의 25+패턴(challenge/problem/issue/team/learn 등 포함) 어디에도
        안 걸리는 문장으로 교체 — ML/평가 관련 어휘가 전혀 없는 일상적인 업무 얘기.
        """
        answer = (
            "During my internship, I mostly organized meeting notes and updated "
            "the shared calendar for the whole department every single week."
        )
        psm_templates = {q for qs in PSM_FOLLOWUPS.values() for q in qs}
        result = _select_followup(answer, None)
        assert result in psm_templates, (
            f"Expected PSM fallback for no question_id, got: {result!r}"
        )

    def test_unknown_question_id_falls_to_global(self):
        """등록되지 않은 question_id는 전역 KEYWORD_FOLLOWUPS → PSM 순서로 동작."""
        answer = (
            "We deployed a PyTorch model to production using a custom pipeline "
            "that monitors accuracy and triggers retraining automatically."
        )
        global_templates = {
            q for questions in KEYWORD_FOLLOWUPS.values() for q in questions
        }
        result = _select_followup(answer, "Q-DEV-UNKNOWN-X1-999")
        # 전역 풀 또는 PSM에서만 나와야 함
        psm_templates = {q for qs in PSM_FOLLOWUPS.values() for q in qs}
        assert result in global_templates | psm_templates, (
            f"Unknown question_id should fall to global/PSM, got: {result!r}"
        )


# ---------------------------------------------------------------------------
# 4. 단어 수 가드
# ---------------------------------------------------------------------------

class TestShortAnswerGuard:
    def test_short_answer_returns_fixed_prompt(self):
        """10단어 미만 답변은 항상 고정 응답을 반환해야 한다."""
        short = "I used RAG."
        result = _select_followup(short, "Q-DEV-C01-B1-001")
        assert result == "Could you elaborate on that? I'd like to hear more details."

    def test_exactly_ten_words_not_guarded(self):
        """정확히 10단어인 답변은 가드에 걸리지 않아야 한다."""
        ten_words = "I used RAG to solve the hallucination problem in production."
        result = _select_followup(ten_words, "Q-DEV-C01-B1-001")
        assert result != "Could you elaborate on that? I'd like to hear more details."


# ---------------------------------------------------------------------------
# 5. PSM 단계 감지 유닛 테스트
# ---------------------------------------------------------------------------

class TestDetectPsmStage:
    def test_complete_stage(self):
        # PSM_PATTERNS에 정확히 등재된 형태 사용: "problem", "built", "learned"
        answer = "It was a hard problem, but I built a solution and learned an important lesson."
        assert detect_psm_stage(answer) == "complete"

    def test_problem_solution_stage(self):
        answer = "It was a hard challenge but I built a solution and implemented it successfully."
        assert detect_psm_stage(answer) == "problem_solution"

    def test_problem_only_stage(self):
        answer = "The biggest issue was the data quality problem we struggled to diagnose."
        assert detect_psm_stage(answer) == "problem_only"

    def test_none_stage(self):
        answer = "I think the system architecture should be redesigned for scalability."
        assert detect_psm_stage(answer) == "none"


# ---------------------------------------------------------------------------
# 6. _matches_any_keyword 유닛 테스트
# ---------------------------------------------------------------------------

class TestMatchesAnyKeyword:
    def test_single_word_match(self):
        assert _matches_any_keyword("we used rag for retrieval", ["RAG"]) is True

    def test_phrase_match(self):
        assert _matches_any_keyword("there is vendor lock-in risk", ["vendor lock-in"]) is True

    def test_phrase_no_partial_match(self):
        # "LLM" 단독으로는 "LLM judge" 매칭 안 됨
        assert _matches_any_keyword("the llm was helpful", ["LLM judge"]) is False

    def test_case_insensitive(self):
        assert _matches_any_keyword("using eda to explore data", ["EDA"]) is True

    def test_no_match(self):
        assert _matches_any_keyword("the system performed well", ["RAG", "fine-tuning"]) is False


# ---------------------------------------------------------------------------
# 7. QUESTION_FOLLOWUPS 데이터 로드 검증
# ---------------------------------------------------------------------------

class TestDataLoad:
    def test_c01_questions_loaded(self):
        """followups_c01.json의 C01 질문 ID들이 모두 로드되어야 한다."""
        expected_ids = [
            "Q-DEV-C01-A2-001", "Q-DEV-C01-A2-002", "Q-DEV-C01-A2-003",
            "Q-DEV-C01-A2-004", "Q-DEV-C01-A2-005",
            "Q-DEV-C01-B1-001", "Q-DEV-C01-B1-002", "Q-DEV-C01-B1-003",
            "Q-DEV-C01-B1-004", "Q-DEV-C01-B1-005",
            "Q-DEV-C01-B2-001", "Q-DEV-C01-B2-002", "Q-DEV-C01-B2-003",
            "Q-DEV-C01-B2-004", "Q-DEV-C01-B2-005",
            "Q-DEV-C01-C1-001", "Q-DEV-C01-C1-002", "Q-DEV-C01-C1-003",
            "Q-DEV-C01-C1-004", "Q-DEV-C01-C1-005",
        ]
        for qid in expected_ids:
            assert qid in QUESTION_FOLLOWUPS, f"{qid} not found in QUESTION_FOLLOWUPS"

    def test_each_pool_has_required_fields(self):
        """각 FUQ 항목이 필수 필드를 모두 가지고 있어야 한다."""
        required_fields = {"id", "trigger_keywords", "psm_stage", "followup_en", "followup_ko"}
        for qid, pool in QUESTION_FOLLOWUPS.items():
            for entry in pool:
                missing = required_fields - entry.keys()
                assert not missing, f"{qid} entry {entry.get('id')} missing fields: {missing}"

    def test_total_fuq_count(self):
        """전체 FUQ 개수가 최소 80개 이상이어야 한다 (C01 기준 86개)."""
        total = sum(len(pool) for pool in QUESTION_FOLLOWUPS.values())
        assert total >= 80, f"Expected >= 80 FUQs, got {total}"
