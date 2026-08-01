# QUESTION_RULES.md — dev(AI/ML) 직무 질문 풀 설계 규칙

> 기준일: 2026-07-04  
> 적용 범위: job_role = `dev` (AI/ML 엔지니어)  
> 기반 자료: 연계 기업 Interview CEFR Part1·2, AI_영어_면접_평가_기준.md, questions-config.json

---

## 1. 필드 스키마

모든 질문 항목은 아래 필드를 반드시 포함한다.

```json
{
  "id": "Q-DEV-C01-B1-001",
  "category": "Technical Competency",
  "part": "역량검증",
  "job_role": "dev",
  "cefr_level": "B1",
  "topic": "LLM Enterprise Deployment",
  "question_en": "What do you see as the biggest challenge when deploying large language models in a real enterprise environment?",
  "question_ko": "실제 기업 환경에서 대형 언어 모델을 배포할 때 가장 큰 어려움은 무엇이라고 생각하시나요?",
  "explanation_ko": "LLM 실무 적용 경험 또는 기술적 이해를 평가한다. 할루시네이션·비용·지연시간 중 하나 이상을 구체적으로 언급하면 B1 이상으로 판정한다.",
  "model_answer_keywords": ["hallucination", "RAG", "latency", "data privacy", "cost"],
  "follow_up_triggers": ["RAG", "fine-tuning", "latency", "production"]
}
```

### 필드 정의

| 필드 | 타입 | 설명 |
|---|---|---|
| `id` | string | 고유 식별자. 아래 ID 명명 규칙 참고 |
| `category` | string | 연계 기업 10개 카테고리 영문명 (또는 `Intro`로 도입 구분) |
| `part` | string | `도입` / `경험확인` / `역량검증` / `자기인식` 중 하나 |
| `job_role` | string | 현재 단계에서 `dev` 고정 |
| `cefr_level` | string | `A2` / `B1` / `B2` / `C1` 중 하나 (A1·C2 포함 여부 → **결정 필요**, 아래 참고) |
| `topic` | string | 해당 질문이 다루는 세부 주제 (예: "RAG vs Fine-tuning", "Team Conflict") |
| `question_en` | string | 영어 질문 원문 |
| `question_ko` | string | 한국어 번역 |
| `explanation_ko` | string | 출제 의도 + 평가 포인트 + B1 합격 판별 힌트 |
| `model_answer_keywords` | string[] | 고득점 답변에 등장해야 할 핵심 키워드 목록 |
| `follow_up_triggers` | string[] | 답변에서 이 단어 감지 시 연결할 꼬리질문 키워드 |

---

## 2. ID 명명 규칙

```
Q-{JOB}-{CAT}-{CEFR}-{SEQ}

예시:
Q-DEV-C00-A2-001   →  dev 직무 / 도입 파트(Cat00) / A2 레벨 / 1번
Q-DEV-C01-B2-042   →  dev 직무 / Cat1 Technical Competency / B2 레벨 / 42번
Q-DEV-C06-C1-100   →  dev 직무 / Cat6 Technical Deep Dive / C1 레벨 / 100번
```

| 세그먼트 | 값 | 설명 |
|---|---|---|
| JOB | `DEV` | dev 직무 고정 |
| CAT | `C00`~`C10` | C00=도입(신규), C01~C10=연계 기업 Category 1~10 |
| CEFR | `A2` `B1` `B2` `C1` | A1·C2 포함 여부 → **결정 필요** |
| SEQ | `001`~`999` | 동일 조합 내 일련번호 |

---

## 3. 카테고리 → 파트 매핑 (확정)

| 연계 기업 카테고리 | 파트 | 평가 핵심 |
|---|---|---|
| C00. 도입 (신규) | 도입 | 유창성, 발화 개시 속도 |
| C01. Technical Competency | 역량검증 | 기술 어휘, 내용 깊이 |
| C02. Problem Solving & Projects | 경험확인 | STAR 구조, 과거 시제 |
| C03. Collaboration & Communication | 경험확인 | STAR 구조, 대인 어휘 |
| C04. Business & Domain Knowledge | 역량검증 | 산업 어휘, 논리성 |
| C05. AI Ethics & Security | 자기인식 | 가치관, 윤리 어휘 |
| C06. Technical Deep Dive | 역량검증 | 전문 기술 용어, 트레이드오프 |
| C07. System Design & Architecture | 역량검증 | 시스템 설계 어휘, 복잡도 |
| C08. Leadership & Growth | 경험확인 | STAR 구조, 성장 서술 |
| C09. Business & Strategy | 역량검증 | 전략 어휘, 비즈니스 논리 |
| C10. Ethics, Future & Career | 자기인식 | 미래 지향 표현, 커리어 어휘 |

---

## 4. 파트별 질문 설계 규칙

### 4-1. 역량검증 파트 (C01, C04, C06, C07, C09)

**원칙**: 기술 용어 사용 및 트레이드오프 논의를 자연스럽게 유도한다.

- 질문 형태: `How would you...` / `What is your approach to...` / `Walk me through how you decide...`
- 반드시 포함할 요소:
  - 기술적 판단(decision-making) 또는 시스템 설계(design) 맥락
  - 비교 대상이 있는 구조 (예: "RAG vs Fine-tuning", "batch vs real-time")
  - 답변에서 구체적 도구·프레임워크 언급을 유도하는 맥락
- 피해야 할 형태:
  - Yes/No로 답변 가능한 폐쇄형 ("Have you used RAG?")
  - 단순 지식 확인 ("What is RAG?") — 대신 "How have you applied RAG in practice?" 형태 권장
- B2 이상 목표 질문에는 반드시 트레이드오프 맥락 포함:
  - "What trade-offs did you consider?"
  - "What would you do differently in hindsight?"

**CEFR별 질문 복잡도 조절**:

| 레벨 | 질문 복잡도 | 예시 |
|---|---|---|
| A2 | 단일 개념, 경험 유무 확인 | "Have you worked with machine learning models before? What did you do?" |
| B1 | 경험 + 방법론 | "What steps do you take when a model underperforms in testing?" |
| B2 | 경험 + 결과 + 판단 | "How did you choose between approaches, and what trade-offs did that involve?" |
| C1 | 시스템 + 트레이드오프 + 미래 함의 | "How would you architect a system that handles this at scale, given the constraints?" |

---

### 4-2. 경험확인 파트 (C02, C03, C08)

**원칙**: STAR 구조(Situation·Task·Action·Result) 답변을 반드시 유도한다.

- 질문 형태: `Describe a time when...` / `Tell me about a situation where...` / `Walk me through a specific experience where...`
- 반드시 포함할 요소:
  - 과거 시제 유도 ("you faced", "you had to", "you worked on")
  - 역할과 결과 명시 요청 ("What was your specific role?" / "What was the outcome?")
- 고득점 유도를 위한 질문 구조:
  - 결과 수치화 유도: "What measurable impact did that have?"
  - 교훈 서술 유도: "What did you learn from that experience?"
  - 연결어 유도: 복합적 상황 설정으로 "however/as a result/building on that" 자연 사용 유도
- 피해야 할 형태:
  - 현재 시제 유도 질문 ("What do you usually do when...") → 경험확인 파트에서는 과거 경험 집중
  - 이론 중심 질문 → C01·C06 등 역량검증 파트로 이관

---

### 4-3. 자기인식 파트 (C05, C10)

**원칙**: 가치관·윤리·커리어 관점을 묻는 개방형 질문. 미래 지향적 표현을 유도한다.

- 질문 형태: `Where do you see...` / `How do you think about...` / `What is your view on...`
- 반드시 포함할 요소:
  - 가치판단 또는 윤리적 입장을 요구하는 맥락
  - 미래 지향 서술 유도: "I aim to / I plan to / I aspire to"
- AI 윤리 관련 질문 (C05)에는 아래 중 하나 이상 포함:
  - 편향(bias), 공정성(fairness), 개인정보(privacy), 투명성(transparency) 중 하나
- 커리어 관련 질문 (C10)에는 성장 목표와 현재 노력 사이의 연결을 요구하는 구조 포함

---

### 4-4. 도입 파트 (C00)

**원칙**: 면접 워밍업 용도. 유창성 측정 중심. 기술 깊이는 요구하지 않는다.

- 질문 범위 (5가지 유형만 허용):
  1. 자기소개 (background + strength + motivation)
  2. 지원동기 (why this role / why this company)
  3. 최근 관심사 (recent AI trend or project)
  4. 강점 한 가지 소개
  5. 첫인상 질문 (e.g., "Tell me something about yourself not on your resume")
- 질문 길이: 한 문장으로 간결하게
- CEFR 레벨 구분: A2·B1 위주 (역량 판별보다 발화 개시 유도 목적)
- 목표 문항 수: **카테고리당 50개** (도입은 다양성보다 양질의 워밍업 기능 우선)

---

## 5. A1 / C2 포함 여부 — 결정 필요

**현황**: 실무 영어 면접에서 A1(최초급)·C2(원어민 수준)는 실질적 의미가 낮을 수 있음.

| 옵션 | 설명 | 장점 | 단점 |
|---|---|---|---|
| A2~C1 (4단계) | 실무 면접 대상 레벨만 포함 | 문항 생성 효율 높음 | A1 탈락자 판별 근거 부족 |
| A1~C2 (6단계) | 전체 CEFR 포함 | 완전한 스펙트럼 커버 | A1·C2 문항 생성 비용 증가 |
| A2~C1 + A1 판별 체크리스트 | A1은 별도 체크리스트로 처리 | 실용적 균형 | 체크리스트 별도 설계 필요 |

**권장**: 우선 A2~C1(4단계)로 구현하고, A1 탈락 기준은 `ANSWER_SCORING_CALIBRATION.md`의 B1 합격선 체크리스트를 역용하는 방식으로 처리. C2는 1단계에서 제외.

---

## 6. 최소 보장 문항 수 목표

### 6-1. 조합별 목표 (dev 직무 기준)

우선순위(6-2절)를 수량에 반영: ★★★=800개/레벨, ★★=650개/레벨, ★=500개/레벨, ○=350개/레벨

| | A2 | B1 | B2 | C1 | 합계 |
|---|---|---|---|---|---|
| C00 도입 | 50 | 50 | — | — | 100 |
| C01 Technical Competency ★ | 500 | 500 | 500 | 500 | 2,000 |
| C02 Problem Solving ★★ | 650 | 650 | 650 | 650 | 2,600 |
| C03 Collaboration ★★ | 650 | 650 | 650 | 650 | 2,600 |
| C04 Business & Domain ★★★ | 800 | 800 | 800 | 800 | 3,200 |
| C05 AI Ethics ★★★ | 800 | 800 | 800 | 800 | 3,200 |
| C06 Technical Deep Dive ○ | 350 | 350 | 350 | 350 | 1,400 |
| C07 System Design ○ | 350 | 350 | 350 | 350 | 1,400 |
| C08 Leadership & Growth ○ | 350 | 350 | 350 | 350 | 1,400 |
| C09 Business & Strategy ○ | 350 | 350 | 350 | 350 | 1,400 |
| C10 Ethics, Future & Career ★ | 500 | 500 | 500 | 500 | 2,000 |
| **열 합계** | **5,350** | **5,350** | **5,300** | **5,300** | **21,300** |

> 위는 **고유 기본 문항(base unique questions)** 기준. 템플릿 변형·꼬리질문 확장으로 총 100만 건 달성 → 아래 7절 참고.

**열 합계 검산**:
- A2: 50 + 500 + 650 + 650 + 800 + 800 + 350 + 350 + 350 + 350 + 500 = **5,350**
- B1: 위와 동일 = **5,350**
- B2: C00 제외 (500+650+650+800+800+350+350+350+350+500) = **5,300**
- C1: B2와 동일 = **5,300**
- 전체 합계: 5,350 + 5,350 + 5,300 + 5,300 = **21,300**

### 6-2. 확장 우선순위 (연계 기업 원본 문항 수 역비례)

| 우선순위 | 카테고리 | 연계 기업 원본 | 이유 |
|---|---|---|---|
| ★★★ 최우선 | C05 AI Ethics & Security | 2개 | 가장 적음, 자기인식 파트 커버리지 부족 |
| ★★★ 최우선 | C04 Business & Domain | 3개 | 두 번째로 적음 |
| ★★ 우선 | C03 Collaboration | 4개 | 경험확인 파트 다양성 확보 필요 |
| ★★ 우선 | C02 Problem Solving | 5개 | 경험확인 파트 핵심 |
| ★ 일반 | C01 Technical Competency | 6개 | |
| ★ 일반 | C10 Ethics, Future & Career | 6개 | |
| ○ 낮음 | C07 System Design | 8개 | 원본 풍부 |
| ○ 낮음 | C08 Leadership | 8개 | 원본 풍부 |
| ○ 낮음 | C09 Business & Strategy | 8개 | 원본 풍부 |
| ○ 낮음 | C06 Technical Deep Dive | 10개 | 원본 가장 풍부 |

---

## 7. 100만 문항 달성 경로 (템플릿 기반 확장)

단계별 확장 전략:

```
Layer 1: 기본 고유 문항 (Base Unique Questions)
  6-1절 우선순위 반영 기준 = 21,300개

Layer 2: 세부 토픽 변형 (Topic Variation)
  Layer 1 × 5개 토픽 변형 = 21,300 × 5 = 106,500개
  (예: "LLM 트렌드" 질문 → GPT/Gemini/Claude/LLaMA/ExaOne 중심 변형 5가지)

Layer 3: 꼬리질문 체인 (Follow-up Chain)
  Layer 2 × 평균 5개 꼬리질문 = 106,500 × 5 = 532,500개
  [조정 근거: questions-config.json의 maxFollowupsPerInterview=5와 일치시켜 현실적 체인 수 확보]

Layer 4: 패러프레이즈 (Paraphrase)
  (Layer 1 + Layer 2) × 3배 = (21,300 + 106,500) × 3 = 127,800 × 3 = 383,400개
  [조정 근거: 동일 질문의 어조·형식·난이도 변형 3종(격식체/비격식체/고난도)을 각각 1벌씩 생성]

총합 (최소 시나리오): 106,500 + 532,500 + 383,400 = 1,022,400개 ✓
```

> Layer 3을 4개→5개, Layer 4를 2배→3배로 상향하여 최소 시나리오에서도 100만 개 이상 보장.  
> Layer 2~4는 LLM 생성으로 자동화 가능. Layer 1의 기본 문항 품질이 전체 품질의 기반.

---

## 8. 다양화 규칙 (중복 방지)

### 8-1. 오프닝 패턴 분산 규칙

동일 카테고리 × CEFR 조합 내에서 다음 오프닝 패턴이 중복되지 않아야 한다:

| 오프닝 유형 | 예시 | 허용 비율 |
|---|---|---|
| 경험 유도형 | "Describe a time when..." / "Tell me about..." | ≤ 30% |
| 방법론 질문형 | "What is your approach to..." / "How do you..." | ≤ 30% |
| 상황 가정형 | "Imagine you were tasked with..." / "How would you..." | ≤ 20% |
| 의견·판단형 | "What do you think about..." / "In your opinion..." | ≤ 20% |

### 8-2. 연계 기업 원본 문항 복제 금지

- 연계 기업 원본 60개 질문을 **그대로 복사하는 것을 금지**한다
- 동일 주제(topic)의 질문이라도 반드시 다른 맥락, 다른 오프닝 패턴으로 변형해야 한다
- 원본 참고 허용 범위: topic과 model_answer_keywords 추출만 허용

**예시 (허용 / 불허)**:

```
❌ 원본 복제 (불허):
"What AI/ML technology trend from the past 1–2 years has impressed you the most,
 and how do you think it will impact enterprise environments?"

✅ 변형 허용:
"Which recent development in foundation models has most changed how you think
 about building enterprise AI systems, and why?"
```

### 8-3. topic 태그 중복 관리 (v2: 조합형 axis 구조로 개정, 확정)

- 동일 카테고리 내에서 동일 `topic` 값(leaf topic)을 가진 문항은 **최대 10개**까지만 허용
  - **이 캡은 CEFR 레벨 A2~C1을 전부 합산한 카테고리 전체 기준이다** (레벨별 10개가 아님). 즉 하나의
    leaf topic에서는 A2+B1+B2+C1을 통틀어 최대 10문항만 뽑는다. **(2026-07-06 최종 확정 — 더 이상
    논의 대상 아님. `backend/questions/generation/generate_base.py`가 leaf 하나당 정확히 10문항을
    4개 레벨에 걸쳐 생성하는 구조로 이미 구현·검증됨.)**
- topic이 같더라도 질문의 관점(perspective)이 달라야 함:
  - 관점 예시: 기술적 판단 / 팀 영향 / 비즈니스 관점 / 규제 관점 / 실패 경험 관점
- **topic은 사람이 나열하는 flat list가 아니라 `topic_id = {category}-{seed_question}-{axis_A 값}-{axis_B 값}`
  형태의 조합형(combinatorial) leaf topic으로 생성한다.** 카테고리 목표 물량(6절)을 이 캡(10개)으로 나눈 값이
  해당 카테고리에 필요한 leaf topic 총수이며, 각 씨앗 질문에 axis_A × axis_B 조합을 설계해 이 수를 충족시킨다.
  전체 카테고리별 axis 설계와 leaf topic 산출 근거는 9절 참고.

---

## 9. 카테고리별 axis 설계 (dev 직무) — v2: 조합형(combinatorial) topic 구조

> 기존 9절은 카테고리당 3~10개의 flat topic 목록이었다. 6절의 목표 물량(카테고리당 최대 3,200개/열)을
> 8-3절의 leaf topic 캡(10개, CEFR 전체 합산 기준)으로 나누면 카테고리당 최대 320개의 leaf topic이
> 필요한데, flat list로는 이 수를 사람이 나열/관리할 수 없다. 그래서 각 씨앗 질문마다 axis_A × axis_B의
> 조합으로 leaf topic을 생성하는 구조로 개정한다. `topic_id = {category}-{seed_question}-{axis_A 값}-{axis_B 값}`.
> 이하 표는 씨앗 질문별 axis 정의와 그로부터 산출되는 leaf topic 수(axis_A 개수 × axis_B 개수)이다.

### C01. Technical Competency (목표 leaf 200개, Q01–Q06)

| 질문 | axis_A | axis_B | leaf |
|---|---|---|---|
| Q01 LLM Trends | technology_area (8): large_language_models, multimodal_models, agentic_workflows, code_generation, on_device_ai, reasoning_models, ai_safety_research, retrieval_augmented_generation | enterprise_impact (5): productivity_automation, decision_making, customer_experience, cost_structure, risk_management | 40 |
| Q02 Hallucination Mitigation | technical_approach (8): rag, fine_tuning, prompt_engineering, output_validation, confidence_scoring, human_in_the_loop, retrieval_grounding, ensemble_verification | deployment_context (5): customer_facing_chatbot, internal_knowledge_base, code_generation_tool, financial_reporting, healthcare_advisory | 40 |
| Q03 RAG vs Fine-tuning vs Prompt Eng. | decision_factor (7): data_freshness, cost_constraint, latency_requirement, domain_specificity, data_availability, interpretability_need, maintenance_burden | business_scenario (5): customer_support, internal_search, content_generation, code_assistant, compliance_qa | 35 |
| Q04 Multimodal AI | modality_combination (6): text_image, text_audio, text_video, image_audio, text_image_audio, sensor_fusion | application_domain (6): document_processing, quality_inspection, customer_service, accessibility, security_surveillance, content_moderation | 36 |
| Q05 Model Evaluation Metrics | metric_type (7): accuracy, latency, robustness, fairness, calibration, cost_efficiency, human_alignment | evaluation_context (5): pre_deployment, production_monitoring, ab_testing, regulatory_audit, benchmark_comparison | 35 |
| Q06 Data Quality Diagnosis | quality_issue_type (7): missing_values, label_inconsistency, bias, duplicate_records, outdated_data, class_imbalance, noisy_labels | pipeline_stage (5): collection, labeling, preprocessing, validation, monitoring | 35 |

**C01 합계:** 221 (목표 200 충족, 여유분 포함)

### C02. Problem Solving & Projects (목표 leaf 260개, Q07–Q11)

| 질문 | axis_A | axis_B | leaf |
|---|---|---|---|
| Q07 Most Difficult Technical Challenge | challenge_type (8): data_scarcity, model_underperformance, infra_scaling, integration_complexity, stakeholder_misalignment, unclear_requirements, deadline_pressure, resource_constraint | resolution_approach (8): iterative_experimentation, cross_team_collaboration, technical_pivot, scope_reduction, external_consultation, root_cause_analysis, phased_rollout, contingency_planning | 64 |
| Q08 Production Underperformance | failure_mode (8): data_drift, label_leakage, latency_spike, accuracy_degradation, edge_case_failure, integration_bug, scaling_bottleneck, feedback_loop_issue | diagnosis_step (7): monitoring_alert, log_analysis, ab_comparison, stakeholder_report, rollback_decision, postmortem, regression_test | 56 |
| Q09 Ambiguous/Changing Requirements | ambiguity_source (6): unclear_stakeholder_needs, evolving_business_priorities, incomplete_domain_knowledge, conflicting_requirements, regulatory_uncertainty, technology_immaturity | management_technique (7): agile_iteration, prototype_validation, frequent_stakeholder_checkins, mvp_scoping, documentation_discipline, risk_buffer_planning, requirement_prioritization | 42 |
| Q10 Deadline vs Completeness Trade-off | tradeoff_dimension (6): feature_scope, model_accuracy, testing_thoroughness, documentation_depth, technical_debt, code_review_rigor | decision_criteria (7): business_impact, risk_tolerance, reversibility, stakeholder_agreement, resource_availability, regulatory_requirement, customer_commitment | 42 |
| Q11 End-to-end AI Service Build | project_phase (8): requirement_gathering, data_pipeline_design, model_development, api_design, deployment_infra, monitoring_setup, user_feedback_loop, iteration_planning | service_type (7): recommendation_system, chatbot, classification_service, forecasting_tool, anomaly_detection, search_ranking, content_generation | 56 |

**C02 합계:** 260 (목표 정확히 충족)

### C03. Collaboration & Communication (목표 leaf 260개, Q12–Q15)

| 질문 | axis_A | axis_B | leaf |
|---|---|---|---|
| Q12 Explaining AI to Non-technical Audience | audience_type (8): executive_leadership, sales_team, legal_compliance_team, end_customer, junior_engineer, cross_functional_pm, government_regulator, general_public | explanation_technique (9): analogy_based, visual_diagram, live_demo, use_case_storytelling, risk_benefit_framing, incremental_layering, q_and_a_workshop, written_summary, interactive_sandbox_demo | 72 |
| Q13 Technical Direction Conflict | conflict_source (8): architecture_choice, tooling_selection, priority_disagreement, resource_allocation, quality_vs_speed, ownership_boundary, methodology_dispute, vendor_selection | resolution_method (8): data_driven_comparison, structured_debate, escalation_to_lead, prototype_bake_off, compromise_negotiation, external_expert_consultation, retrospective_review, consensus_workshop | 64 |
| Q14 External Client/Partner Collaboration | collaboration_challenge (8): expectation_misalignment, technical_literacy_gap, timeline_pressure, scope_creep, data_sharing_constraint, communication_cadence, trust_building, cultural_difference | best_practice (8): regular_status_update, joint_planning_session, clear_documentation, expectation_setting_upfront, transparent_risk_communication, shared_success_metrics, escalation_protocol, feedback_loop_design | 64 |
| Q15 Learning Unfamiliar Technology | technology_category (8): new_ml_framework, cloud_platform, domain_specific_regulation, new_programming_language, legacy_system, third_party_api, security_protocol, data_infrastructure_tool | learning_strategy (8): hands_on_prototyping, documentation_deep_dive, mentor_consultation, community_resource, structured_course, pair_programming, trial_and_error, cross_team_knowledge_transfer | 64 |

**C03 합계:** 264 (목표 260 충족 — 8×8 그리드 특성상 +4 단위 조정 불가로 +8 오버슈트)

### C04. Business & Domain Knowledge (목표 leaf 320개, Q16–Q18)

비중 배분: Q16 45% / Q17 35% / Q18 20% (Q16이 산업×규제 조합이라 자연스러운 다양성이 가장 큼)

- **Q16 산업 적용 경험 & 규제 영향** — axis_A: 산업군(16) finance, public_sector, manufacturing, healthcare, retail, telecom, insurance, energy, logistics, education, automotive, aviation, pharma, agriculture, media, construction / axis_B: 영향 요인 유형(9) data_residency, explainability_requirement, audit_trail, sector_specific_compliance, data_sensitivity, legacy_system_integration, real_time_requirement, domain_specific_data_characteristics, cross_border_data_transfer → leaf 144
- **Q17 비즈니스 가치 측정** — axis_A: 가치 측정 프레임(8) roi_calculation, cost_reduction, productivity_gain, revenue_impact, customer_satisfaction, time_to_market, error_rate_reduction, stakeholder_reporting / axis_B: 적용 부서·기능(14) customer_service, marketing, operations, finance_team, hr, sales, supply_chain, r_and_d, legal_compliance, it_infra, procurement, quality_assurance, product_management, executive_office → leaf 112
- **Q18 연계 기업 차별화 요소** — axis_A: 차별화 축(8) dap_platform, exaone_llm, industry_domain_expertise, data_asset_scale, korean_language_sovereignty, end_to_end_delivery, group_synergy, long_term_client_relationship / axis_B: 비교 대상(8) global_ai_vendor, domestic_it_service_co, pure_play_ai_startup, in_house_dev_team, cloud_provider_native_ai, consulting_firm, overseas_system_integrator, open_source_stack → leaf 64

**C04 합계:** 144 + 112 + 64 = 320 (목표 정확히 충족)

### C05. AI Ethics & Security (목표 leaf 320개, Q19–Q20)

비중 배분: Q19 60% / Q20 40%

- **Q19 보안/프라이버시 고려사항** — axis_A: 리스크 유형(16) data_anonymization, access_control, membership_inference, model_inversion, training_data_memorization, differential_privacy, federated_learning, api_query_leakage, third_party_data_sharing, consent_management, data_retention_policy, encryption_at_rest, encryption_in_transit, insider_threat, shadow_ai_usage, vendor_data_processing_agreement / axis_B: 적용 단계(12) data_collection, data_labeling, training, validation, inference, deployment, monitoring, incident_response, model_retirement, audit, third_party_review, user_consent_renewal → leaf 192
- **Q20 편향/의도치 않은 출력 위험** — axis_A: 편향 진단 방법(16) disaggregated_evaluation, fairness_metric_selection, resampling, adversarial_testing, human_review, continuous_monitoring, bias_genealogy, counterfactual_testing, red_teaming, stakeholder_feedback_loop, threshold_adjustment, reweighting, synthetic_data_augmentation, explainability_tooling, third_party_audit, bias_bounty_program / axis_B: 영향 대상·맥락(8) hiring_decision, credit_scoring, content_moderation, healthcare_recommendation, customer_targeting, public_sector_service, insurance_underwriting, law_enforcement_risk_assessment → leaf 128

**C05 합계:** 192 + 128 = 320 (목표 정확히 충족)

### C06. Technical Deep Dive (목표 leaf 140개, Q21–Q30, axis_A(4)×axis_B(4) 패턴)

| 질문 | axis_A | axis_B | leaf |
|---|---|---|---|
| Q21 Model Selection | criteria (4): performance, interpretability, latency, maintenance_cost | project_stage (4): prototyping, baseline, production_candidate, post_deployment_review | 16 |
| Q22 CI/CD Pipeline | pipeline_stage (4): data_validation, training, evaluation, deployment | failure_handling (4): automatic_rollback, canary_release, shadow_testing, manual_gate | 16 |
| Q23 Vector Database | use_case (4): semantic_search, rag_retrieval, recommendation, deduplication | evaluation_dimension (4): recall_accuracy, latency, scalability, cost | 16 |
| Q24 Imbalanced Dataset | technique (4): resampling, class_weighting, synthetic_augmentation, threshold_tuning | domain_context (4): fraud_detection, rare_disease_diagnosis, defect_detection, churn_prediction | 16 |
| Q25 Feature Engineering | technique (4): encoding_categorical, feature_scaling, interaction_terms, dimensionality_reduction | data_type (4): tabular_financial, tabular_hr, tabular_sensor, tabular_customer | 16 |
| Q26 Model Compression | technique (4): quantization, pruning, distillation, low_rank_adaptation | deployment_target (4): edge_device, mobile, on_premise_server, real_time_api | 16 |
| Q27 Reproducibility | practice (4): experiment_tracking, seed_control, environment_versioning, data_versioning | failure_scenario (4): non_reproducible_metric, dependency_drift, hardware_variance, team_handoff | 16 |
| Q28 Hyperparameter Tuning | method (4): grid_search, bayesian_optimization, random_search, population_based_training | constraint (4): compute_budget, time_budget, overfitting_risk, multi_objective_tradeoff | 16 |
| Q29 Transfer Learning | source_domain (4): pretrained_llm, vision_backbone, cross_lingual_model, industry_pretrained_model | target_task (4): domain_adaptation, low_resource_task, few_shot_classification, style_transfer | 16 |
| Q30 Time Series Forecasting | method (4): classical_statistical, deep_learning_sequence, hybrid_ensemble, foundation_model_based | business_context (4): demand_forecasting, capacity_planning, anomaly_detection, financial_forecasting | 16 |

**C06 합계:** 160 (목표 140 충족, 여유분 포함)

### C07. System Design & Architecture (목표 leaf 140개, Q31–Q38)

| 질문 | axis_A | axis_B | leaf |
|---|---|---|---|
| Q31 Real-time Recommendation | architecture_choice (4): collaborative_filtering, content_based, hybrid, deep_learning_ranker | scale_constraint (5): low_latency_strict, high_throughput, cold_start_heavy, personalization_depth, multi_region_serving | 20 |
| Q32 Batch vs Real-time Inference | decision_factor (4): latency_requirement, cost_efficiency, data_freshness, infra_complexity | use_case (5): fraud_scoring, report_generation, chat_response, pricing_engine, subscription_billing_check | 20 |
| Q33 High Availability & Fault Tolerance | technique (4): redundancy, graceful_degradation, circuit_breaker, auto_scaling | failure_type (5): model_server_crash, data_pipeline_outage, dependency_timeout, region_failure, third_party_api_outage | 20 |
| Q34 Production Monitoring | metric_category (4): data_drift, model_performance, infra_health, business_kpi | alerting_strategy (4): threshold_based, anomaly_detection, human_review_queue, automated_rollback | 16 |
| Q35 Multi-model Pipeline | orchestration_pattern (4): sequential, ensemble, cascade, router_based | failure_isolation (4): fallback_model, timeout_handling, partial_result, circuit_breaker | 16 |
| Q36 A/B Testing | design_choice (4): sample_size_calculation, metric_selection, guardrail_metric, randomization_unit | analysis_challenge (4): novelty_effect, network_effect, multiple_testing, delayed_outcome | 16 |
| Q37 Model Versioning & Rollback | practice (4): semantic_versioning, shadow_deployment, blue_green_deployment, feature_flag | trigger_condition (4): performance_regression, data_drift_detected, incident_report, scheduled_review | 16 |
| Q38 Multilingual AI System | approach (4): multilingual_pretrained_model, per_language_model, translation_pivot, code_switching_handling | challenge (4): low_resource_language, script_diversity, cultural_context, evaluation_consistency | 16 |

**C07 합계:** 140 (목표 정확히 충족 — Q31·Q32·Q33 axis_B 4→5로 확장)

### C08. Leadership & Growth (목표 leaf 140개, Q39–Q46)

| 질문 | axis_A | axis_B | leaf |
|---|---|---|---|
| Q39 Staying Current in AI | method (4): paper_reading, conference_attendance, open_source_contribution, community_engagement | focus_area (5): foundation_models, mlops, applied_research, regulation_policy, industry_benchmarking | 20 |
| Q40 Mentoring Junior Members | approach (4): pair_programming, code_review_guidance, structured_curriculum, project_shadowing | challenge (5): skill_gap_assessment, motivation_maintenance, remote_mentoring, technical_vs_soft_skill_balance, career_path_guidance | 20 |
| Q41 Research vs Implementation Balance | tradeoff_context (4): time_allocation, team_composition, risk_tolerance, deliverable_pressure | decision_approach (5): time_boxing, parallel_tracks, staged_gate, roi_prioritization, stakeholder_negotiation | 20 |
| Q42 Technical Documentation | doc_type (4): architecture_decision_record, api_reference, runbook, onboarding_guide | audience (4): new_team_member, cross_team_engineer, external_auditor, future_self | 16 |
| Q43 Building AI Team Culture | practice (4): code_review_standard, knowledge_sharing_session, blameless_postmortem, hiring_bar_setting | challenge (4): remote_team, cross_functional_friction, skill_diversity, rapid_growth | 16 |
| Q44 Failure/Mistake Learning | failure_type (4): deployment_incident, wrong_metric_choice, scope_misjudgment, data_leakage_bug | learning_outcome (4): process_change, technical_safeguard, communication_improvement, personal_growth | 16 |
| Q45 Technical Debt Management | debt_type (4): model_complexity, undocumented_pipeline, outdated_dependency, manual_process | strategy (4): incremental_refactor, dedicated_sprint, deprecation_plan, risk_based_prioritization | 16 |
| Q46 Executive Presentation | content_focus (4): business_impact, risk_summary, roadmap, resource_ask | presentation_technique (4): data_storytelling, one_page_summary, scenario_comparison, live_demo | 16 |

**C08 합계:** 140 (목표 정확히 충족 — Q39·Q40·Q41 axis_B 4→5로 확장)

### C09. Business & Strategy (목표 leaf 140개, Q47–Q54)

| 질문 | axis_A | axis_B | leaf |
|---|---|---|---|
| Q47 AI Problem Suitability | evaluation_criteria (4): data_availability, problem_repeatability, error_tolerance, roi_potential | industry_context (5): finance, manufacturing, retail, public_sector, healthcare | 20 |
| Q48 Business Case for AI | component (4): cost_estimation, benefit_projection, risk_assessment, timeline_planning | stakeholder (5): cfo, business_unit_lead, it_leadership, board, external_investor | 20 |
| Q49 Build vs Buy | decision_factor (4): core_competency_alignment, customization_need, cost_comparison, vendor_lock_in_risk | ai_tool_category (5): llm_platform, mlops_tool, data_pipeline, monitoring_solution, vector_database | 20 |
| Q50 AI Product Roadmapping | roadmap_element (4): mvp_scope, feature_prioritization, technical_debt_allocation, stakeholder_alignment | planning_horizon (4): quarterly, annual, multi_year, agile_iteration | 16 |
| Q51 Non-AI Team Adoption | adoption_barrier (4): skill_gap, trust_deficit, workflow_disruption, unclear_value | enablement_approach (4): training_program, champion_network, pilot_program, embedded_support | 16 |
| Q52 New Industry AI Strategy | strategic_consideration (4): market_research, regulatory_landscape, talent_acquisition, partnership_strategy | industry_target (4): healthcare, energy, logistics, education | 16 |
| Q53 AI Team Success Metrics | metric_category (4): delivery_velocity, model_quality, business_impact, team_health | measurement_challenge (4): attribution_difficulty, lagging_indicator, cross_team_dependency, qualitative_vs_quantitative | 16 |
| Q54 Innovation vs Risk Management | balance_dimension (4): experimentation_budget, governance_overhead, deployment_speed, compliance_requirement | context (4): regulated_industry, competitive_market, early_stage_startup, large_enterprise | 16 |

**C09 합계:** 140 (목표 정확히 충족 — Q47·Q48·Q49 axis_B 4→5로 확장)

### C10. Ethics, Future & Career (목표 leaf 200개, Q55–Q60)

| 질문 | axis_A | axis_B | leaf |
|---|---|---|---|
| Q55 Responsible AI Principles | principle (7): fairness, transparency, accountability, privacy, safety, human_oversight, sustainability | application_context (5): model_development, deployment_decision, data_governance, vendor_selection, incident_response | 35 |
| Q56 Regulatory Explainability | regulation_context (6): eu_ai_act, financial_services_regulation, healthcare_regulation, public_sector_procurement, employment_law, data_protection_law | explainability_technique (6): feature_importance, counterfactual_explanation, model_documentation, decision_audit_trail, plain_language_summary, third_party_certification | 36 |
| Q57 Discriminatory Output Handling | discovery_channel (5): user_complaint, internal_audit, automated_monitoring, media_report, regulator_inquiry | response_action (7): immediate_mitigation, root_cause_investigation, stakeholder_communication, model_retraining, policy_update, affected_user_remediation, public_disclosure | 35 |
| Q58 Enterprise AI Future (5yr) | trend_area (7): agentic_workflows, ai_governance_maturity, human_ai_collaboration, regulation_evolution, talent_market_shift, cost_democratization, industry_specific_adoption | implication (5): organizational_structure, skill_requirement, competitive_dynamics, risk_landscape, investment_priority | 35 |
| Q59 Why This Company | motivation_dimension (6): technical_challenge, industry_impact, team_culture, growth_opportunity, mission_alignment, compensation_stability | contribution_area (5): technical_expertise, domain_knowledge, process_improvement, mentorship, cross_functional_bridging | 30 |
| Q60 Career Trajectory | career_goal (5): technical_leadership, people_management, domain_specialization, entrepreneurship, research_track | role_fit_angle (6): skill_development, scale_of_impact, mentorship_availability, industry_exposure, technical_challenge_level, career_stage_match | 30 |

**C10 합계:** 201 (목표 200 정확히 충족)

> 전체 axis 설계 근거·leaf topic 합계 검증·후속 체크리스트는 `QUESTION_RULES_v2.md` 참고.

---

## 10. 변경 이력

| 날짜 | 내용 |
|---|---|
| 2026-07-04 | 최초 작성 — dev(AI/ML) 직무 기준, 연계 기업 10개 카테고리 기반 |
| 2026-07-04 (수정) | 수량 오류 정정, 우선순위 반영, Layer 4 계산 수정, 100만 개 하한 보장 |
| 2026-07-06 (v2) | 8-3절 topic 캡을 "CEFR 전체 레벨(A2~C1) 합산 기준"으로 명문화, 9절을 flat topic list에서 조합형(axis_A × axis_B) leaf topic 구조로 전면 개정 (`QUESTION_RULES_v2.md` 설계 반영) |
| 2026-07-06 (v2 확정) | 8-3절 topic 캡 해석(레벨 합산 기준) 최종 확정 — 더 이상 논의 대상 아님. Layer 2 설계 방향 확정(entity substitution 폐기 → 방향 A: axis 값 표현 다양화, 5종 문장 프레임, Layer1×5=108,300개). 근접중복 원인 2건(leaf 내 레벨·패턴 조합 중복 배정 / 레벨·패턴 차이가 문장 끝에만 반영되어 긴 문장에서 유사도 왜곡) 진단 및 구조적 수정 완료 — 완전 동일 문장 10개 카테고리 전부 0건, 근접중복 임계값 0.75/0.82/0.90 3단계로 확정. 10개 카테고리 전체 Layer1(21,660개)·Layer2(108,300개) 생성·검증 완료 (`QUESTION_RULES_v2.md` 14~17절 참고) |
