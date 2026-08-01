# 꼬리질문 선택 로직 구조 분석

> 최초 작성: 2026-07-04 (정적 분석)  
> 구조 전환 반영: 2026-07-04 (question_id 기반 전용 풀 도입)  
> 분석 대상: `backend/evaluation/question_service.py`, `backend/evaluation/router.py`, `backend/evaluation/schema.py`

---

## 1. 현재 구조 개요 (전환 후)

```
question_service.py
│
├── PSM_PATTERNS        : dict[str, regex]       — PSM 3개 패턴 감지용
├── PSM_FOLLOWUPS       : dict[str, list[str]]   — PSM 4단계별 꼬리질문 (12개)
├── KEYWORD_FOLLOWUPS   : dict[regex, list[str]] — 전역 키워드별 꼬리질문 (10개)
├── QUESTION_FOLLOWUPS  : dict[str, list[dict]]  — question_id별 전용 풀 (동적 로드)
│
├── _load_question_followups() → dict   — data/followups_*.json 일괄 로드
├── _matches_any_keyword(answer_lower, keywords) → bool
├── detect_psm_stage(answer) → str
├── _select_followup(answer, question_id) → str  ← 핵심 선택 함수 (동기)
└── generate_question(request: QuestionRequest) → str  ← async 래퍼
```

---

## 2. QUESTION_FOLLOWUPS — question_id 전용 풀

### 2-1. 데이터 파일 위치

```
backend/evaluation/data/
└── followups_c01.json   — C01 Technical Competency, 20개 질문 × 평균 4.3개 FUQ = 86개
```

`_load_question_followups()`가 서버 시작 시 `data/followups_*.json` 패턴을 일괄 읽어 모듈 전역 `QUESTION_FOLLOWUPS` dict에 합산한다. 새 카테고리(C02 등)는 파일만 추가하면 코드 수정 없이 자동 반영된다.

### 2-2. JSON 스키마 (항목 1개 단위)

```json
{
  "Q-DEV-C01-B1-001": [
    {
      "id": "FUQ-B1-001-T1-1",
      "trigger_keywords": ["RAG"],
      "psm_stage": "problem_solution",
      "followup_en": "Can you walk me through how RAG actually works...",
      "followup_ko": "프로덕션 환경에서 RAG가 실제로 어떻게 작동하는지..."
    }
  ]
}
```

| 필드 | 역할 |
|---|---|
| `id` | 항목 식별자 (로그·디버깅용) |
| `trigger_keywords` | 답변에서 검출 시 이 FUQ를 후보군에 포함 |
| `psm_stage` | 이 FUQ가 가장 효과적인 PSM 단계 (메타정보, 선택 로직에 미사용) |
| `followup_en` | 런타임에 반환되는 영어 꼬리질문 |
| `followup_ko` | 해설용 한국어 번역 (현재 미반환, 향후 UI 표시 가능) |

### 2-3. 현재 풀 크기

| 카테고리 | 질문 수 | FUQ 수 |
|---|---|---|
| C01 (followups_c01.json) | 20 | 86 |
| **합계** | **20** | **86** |

---

## 3. KEYWORD_FOLLOWUPS — 전역 매핑 (변경 없음)

```python
KEYWORD_FOLLOWUPS = {
    r"\b(pytorch|tensorflow|keras|sklearn|scikit)\b": [...],  # 2개
    r"\b(bert|gpt|transformer|llm|attention)\b":       [...],  # 2개
    r"\b(team|collaborate|colleague|together)\b":      [...],  # 2개
    r"\b(accuracy|performance|metric|f1|precision|recall)\b": [...],  # 2개
    r"\b(deploy|production|pipeline|mlops)\b":         [...],  # 2개
}
```

총 10개 템플릿. question_id 전용 풀이 없는 질문(예: 관리자 UI로 등록한 6개 기존 질문)에만 적용된다.

---

## 4. 선택 로직 흐름 (3단계 폴백)

```
_select_followup(answer, question_id) 호출
│
├── [가드] 단어 수 < 10?
│     Yes → return "Could you elaborate on that? I'd like to hear more details."
│
├── [1순위] question_id가 있고 QUESTION_FOLLOWUPS에 존재?
│     Yes → 전용 풀에서 trigger_keywords 매칭 시도
│           ├── 매칭 FUQ 있음 → random.choice(matched)["followup_en"] → return
│           └── 매칭 FUQ 없음 → PSM fallback (전역 KEYWORD_FOLLOWUPS 스킵)
│
├── [2순위] question_id 없거나 전용 풀 없음
│     → 전역 KEYWORD_FOLLOWUPS 순환 (dict 삽입 순서)
│           첫 번째 매칭 패턴 → random.choice(2개 템플릿) → return
│
└── [3순위] PSM fallback
      detect_psm_stage(answer) → 4단계 중 하나
      random.choice(PSM_FOLLOWUPS[stage]) → return
```

### 핵심 설계 결정

| 상황 | 동작 |
|---|---|
| question_id 있음 + 키워드 매칭 | 전용 풀에서만 선택 (전역 KEYWORD 스킵) |
| question_id 있음 + 키워드 미매칭 | PSM 직행 (전역 KEYWORD 스킵) |
| question_id 없거나 풀 없음 | 전역 KEYWORD → PSM 순서 (기존 동작 유지) |

---

## 5. _matches_any_keyword 매칭 규칙

```python
def _matches_any_keyword(answer_lower: str, keywords: list) -> bool:
    for kw in keywords:
        escaped = re.escape(kw.lower())
        if re.search(r"(?<!\w)" + escaped + r"(?!\w)", answer_lower):
            return True
    return False
```

- 단일 단어: `RAG` → `(?<!\w)rag(?!\w)` — "RAG"는 매칭, "RAGA"는 미매칭
- 다중 단어: `vendor lock-in` → `(?<!\w)vendor\ lock\-in(?!\w)` — 구문 전체 매칭
- 대소문자 무시: `answer_lower`에 `.lower()` 적용 후 비교

### PSM_PATTERNS와의 차이

PSM_PATTERNS는 `\b...\b` 방식이라 파생형(solved, implementing)이 원형(solve, implement)에 미매칭될 수 있다. 예: `\bsolve\b`는 "solved"에 미매칭. 이는 기존 코드의 특성이며 의도적으로 변경하지 않았다.

---

## 6. QuestionRequest 스키마 (전환 후)

```python
class QuestionRequest(BaseModel):
    answer: str
    question_index: int = 0
    previous_qa: List[QAPair] = []
    session_id: Optional[int] = None
    is_followup: bool = False
    question_id: Optional[str] = None   # ← 신규 추가 (2026-07-04)
```

`question_id`는 Optional이므로 프론트엔드가 미전송 시 기존 전역 KEYWORD → PSM 동작이 그대로 유지된다.

**프론트엔드 전달 시점**: 메인 질문을 사용자에게 표시할 때 UI가 해당 질문의 ID(예: `Q-DEV-C01-B1-001`)를 알고 있어야 하며, `POST /api/question` 호출 시 `question_id` 필드로 전달한다.

---

## 7. 전체 꼬리질문 풀 크기 (전환 후)

| 분류 | 템플릿/항목 수 |
|---|---|
| QUESTION_FOLLOWUPS (C01) | 86개 FUQ |
| KEYWORD_FOLLOWUPS | 10개 |
| PSM_FOLLOWUPS | 12개 |
| **총 선택 가능 응답** | **108개** |

---

## 8. 테스트

**파일**: `backend/tests/test_question_service.py`  
**실행**: `backend/` 디렉토리에서 `python -m pytest tests/`

| 테스트 클래스 | 검증 내용 |
|---|---|
| `TestQuestionIdPool` | 전용 풀 키워드 매칭 시 풀 내 FUQ 반환 확인 |
| `TestQuestionIdPoolNoKeywordMatch` | 키워드 미매칭 시 PSM 직행 확인 |
| `TestBackwardCompatibility` | question_id 없을 때 기존 동작 보장 |
| `TestShortAnswerGuard` | 단어 수 가드 동작 확인 |
| `TestDetectPsmStage` | PSM 단계 감지 유닛 테스트 |
| `TestMatchesAnyKeyword` | 키워드 매칭 유닛 테스트 |
| `TestDataLoad` | JSON 데이터 로드 및 스키마 검증 |

마지막 실행 결과: **24 passed, 0 failed** (2026-07-04)

---

## 9. 남은 제약사항 및 확장 계획

| # | 항목 | 현재 상태 |
|---|---|---|
| 1 | **C02 이후 카테고리 FUQ** | 미생성. `data/followups_c02.json` 추가 시 자동 반영 |
| 2 | **CEFR 레벨별 꼬리질문 선택** | 미구현. `QuestionRequest`에 `cefr_level` 추가 후 선택 로직 확장 필요 |
| 3 | **중복 방지** | 같은 세션 내 이미 사용한 꼬리질문 제외 로직 미구현 |
| 4 | **followup_ko 반환** | 현재 `followup_en`만 반환. UI 언어 설정 연동 후 조건부 반환 가능 |
| 5 | **previous_qa 활용** | `QuestionRequest`에 필드는 있으나 `_select_followup`에서 미사용 |

---

## 10. 변경 이력

| 날짜 | 내용 |
|---|---|
| 2026-07-04 | 최초 작성 — 정적 분석 기반 (전역 단일 매핑 구조) |
| 2026-07-04 | 구조 전환 반영 — question_id 기반 전용 풀 도입, 3단계 폴백 체계 문서화 |
