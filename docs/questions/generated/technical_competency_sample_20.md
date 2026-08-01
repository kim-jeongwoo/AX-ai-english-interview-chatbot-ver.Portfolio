---
status: 검증용 샘플 — 본 생산 전 품질 확인 목적
category: Technical Competency (C01)
part: 역량검증
job_role: dev
cefr_levels: A2 / B1 / B2 / C1 (각 4개)
generated: 2026-07-04
rules_ref: QUESTION_RULES.md 4-1절, 8절, 9절
---

# C01 Technical Competency — 검증용 샘플 20개

> 오프닝 분포 목표 (레벨당 5개 기준): 방법론질문형 2 / 경험유도형 1 / 상황가정형 1 / 의견판단형 1  
> 연계 기업 원본 Q01~Q06 복제 금지 — topic·관점 변형 확인 필수

---

## A2 — Elementary (5개)

### Q-DEV-C01-A2-001

| 필드 | 값 |
|---|---|
| **topic** | LLM Trends |
| **opening_type** | 방법론질문형 |
| **follow_up_triggers** | `model`, `LLM`, `ChatGPT`, `PyTorch`, `classification` |

**question_en**

What is one AI or machine learning technology you have worked with recently, and what kind of task did you use it to solve?

**question_ko**

최근에 직접 사용해 본 AI 또는 머신러닝 기술을 하나 소개하고, 어떤 작업을 해결하는 데 활용했는지 말씀해 주세요.

**explanation_ko**

AI/ML 기술에 대한 기초 경험 여부를 확인한다. 특정 도구(예: ChatGPT, scikit-learn, PyTorch)와 실제 사용 목적을 함께 언급하면 A2 수준으로 인정한다. 도구 이름 없이 "AI is useful" 수준의 일반론만 서술하면 A1으로 판단한다.

**model_answer_keywords**

`ChatGPT` · `scikit-learn` · `PyTorch` · `classification` · `text generation` · `recommendation` · `automation`

---

### Q-DEV-C01-A2-002

| 필드 | 값 |
|---|---|
| **topic** | Hallucination Mitigation |
| **opening_type** | 의견판단형 |
| **follow_up_triggers** | `hallucination`, `wrong`, `prompt`, `accuracy`, `check` |

**question_en**

In your opinion, what is the biggest problem with AI language models today, and what simple measure would you suggest to address it in a real application?

**question_ko**

현재 AI 언어 모델의 가장 큰 문제는 무엇이라고 생각하시나요? 실제 서비스에서 이를 해결하기 위해 어떤 간단한 방법을 취하겠습니까?

**explanation_ko**

"할루시네이션", "부정확한 답변", "편향" 등 구체적인 문제를 언급하면 A2 수준으로 인정한다. 대응 방법으로 "검토한다", "테스트한다" 수준도 A2에서는 충분하다. B1 판별 기준은 "RAG", "프롬프트 엔지니어링", "팩트 체크" 등 구체적 기법 언급 여부이다.

**model_answer_keywords**

`hallucination` · `wrong answer` · `prompt` · `testing` · `fact-check` · `accuracy`

---

### Q-DEV-C01-A2-003

| 필드 | 값 |
|---|---|
| **topic** | Multimodal AI |
| **opening_type** | 경험유도형 |
| **follow_up_triggers** | `image`, `vision`, `GPT-4V`, `Gemini`, `model`, `analyze` |

**question_en**

Have you ever used an AI model that can process both images and text at the same time? If so, what were you trying to accomplish with it?

**question_ko**

이미지와 텍스트를 동시에 처리할 수 있는 AI 모델을 사용해 본 적이 있으신가요? 있다면 어떤 목적으로 활용하셨나요?

**explanation_ko**

멀티모달 AI의 기초 경험 여부를 확인한다. ChatGPT 이미지 업로드, CLIP, DALL-E, Gemini 등 구체적인 도구 언급이 있으면 A2 수준으로 인정한다. "사진을 분석했다"처럼 도구명 없이 서술하면 A1으로 판단한다.

**model_answer_keywords**

`image` · `text` · `vision` · `CLIP` · `GPT-4V` · `Gemini` · `document` · `describe`

---

### Q-DEV-C01-A2-004

| 필드 | 값 |
|---|---|
| **topic** | Model Evaluation Metrics |
| **opening_type** | 방법론질문형 |
| **follow_up_triggers** | `accuracy`, `loss`, `F1`, `validation`, `test`, `overfitting` |

**question_en**

When you test a machine learning model to check if it is working well, what numbers or results do you look at, and why do those matter to you?

**question_ko**

머신러닝 모델이 잘 작동하는지 확인할 때 어떤 수치나 결과를 확인하시나요? 그 수치가 왜 중요하다고 생각하시나요?

**explanation_ko**

"정확도", "F1 점수", "손실(loss)" 등 최소 하나의 지표 이름과 그 이유를 함께 언급하면 A2 수준으로 인정한다. 단순히 "결과가 좋으면 된다"처럼 수치 언급이 없으면 A1으로 판단한다.

**model_answer_keywords**

`accuracy` · `loss` · `F1` · `validation` · `test set` · `overfitting`

---

### Q-DEV-C01-A2-005

| 필드 | 값 |
|---|---|
| **topic** | Data Quality Diagnosis |
| **opening_type** | 상황가정형 |
| **follow_up_triggers** | `EDA`, `missing`, `label`, `distribution`, `inspect` |

**question_en**

Imagine you receive a dataset for model training, but it has many missing values and some incorrectly labeled entries. What would be your first step?

**question_ko**

모델 학습을 위한 데이터셋을 받았는데 결측값이 많고 일부 레이블이 잘못 표기되어 있다고 가정해 보세요. 첫 번째로 무엇을 하시겠습니까?

**explanation_ko**

"데이터를 먼저 살펴보겠다(EDA)", "결측값을 채우겠다", "레이블을 확인하겠다" 수준의 직관적인 답변이면 A2로 인정한다. "EDA", "pandas", "value_counts()" 등 도구나 기법 언급이 있으면 B1 판별 가능 신호이다.

**model_answer_keywords**

`missing values` · `EDA` · `inspect` · `distribution` · `pandas` · `label check`

---

## B1 — Intermediate (5개)

### Q-DEV-C01-B1-001

| 필드 | 값 |
|---|---|
| **topic** | RAG vs Fine-tuning |
| **opening_type** | 방법론질문형 |
| **follow_up_triggers** | `RAG`, `fine-tuning`, `retrieval`, `training data`, `latency` |

**question_en**

What steps do you follow when deciding whether to use RAG or fine-tuning to adapt a language model for a specific business task?

**question_ko**

특정 비즈니스 과제를 위해 언어 모델을 조정할 때, RAG와 파인튜닝 중 어떤 방식을 선택할지 결정하는 과정을 설명해 주세요.

**explanation_ko**

RAG와 파인튜닝의 기본 차이를 이해하고 있는지 확인한다. "데이터 최신성", "학습 비용", "지식 접근 방식"을 기준으로 선택 과정을 설명하면 B1 수준으로 인정한다. B2 판별 기준은 트레이드오프를 구체적인 수치나 사례와 함께 언급하는지 여부이다.

**model_answer_keywords**

`RAG` · `fine-tuning` · `retrieval` · `training data` · `latency` · `cost` · `domain knowledge`

---

### Q-DEV-C01-B1-002

| 필드 | 값 |
|---|---|
| **topic** | Hallucination Mitigation |
| **opening_type** | 경험유도형 |
| **follow_up_triggers** | `RAG`, `prompt`, `validation`, `fact`, `source`, `output` |

**question_en**

Tell me about a time when an AI model produced incorrect or fabricated output that you had to catch and address. What steps did you take to prevent it from happening again?

**question_ko**

AI 모델이 잘못된 정보나 사실이 아닌 내용을 생성해서 이를 발견하고 대응해야 했던 경험을 말씀해 주세요. 재발을 막기 위해 어떤 조치를 취하셨나요?

**explanation_ko**

할루시네이션 발생 경험이 있는지, 그리고 기술적 예방 조치를 알고 있는지 평가한다. RAG 도입, 프롬프트 개선, 사실 확인 단계 추가 중 하나라도 언급하면 B1 이상으로 인정한다. 단순히 "더 주의했다"에 그치면 A2 수준으로 판단한다.

**model_answer_keywords**

`hallucination` · `RAG` · `prompt` · `fact-check` · `retrieval` · `validation` · `source`

---

### Q-DEV-C01-B1-003

| 필드 | 값 |
|---|---|
| **topic** | LLM Trends |
| **opening_type** | 의견판단형 |
| **follow_up_triggers** | `agent`, `function calling`, `code generation`, `automation`, `workflow` |

**question_en**

Which recent development in large language models do you think will most significantly change how software engineers design and build systems, and why?

**question_ko**

최근 대형 언어 모델 분야에서 이루어진 발전 중, 소프트웨어 엔지니어가 시스템을 설계하고 구축하는 방식을 가장 크게 바꿀 것이라고 생각하는 것은 무엇인가요? 이유도 설명해 주세요.

**explanation_ko**

LLM 트렌드에 대한 자신의 관점을 논리적으로 표현할 수 있는지 평가한다. "function calling", "agentic AI", "code generation", "multimodal reasoning" 중 하나 이상을 언급하고 이유를 설명하면 B1 이상으로 인정한다. B2 판별 기준은 해당 트렌드가 실제 제품 설계에 미치는 구체적 영향을 언급하는지 여부이다.

**model_answer_keywords**

`agentic` · `function calling` · `code generation` · `workflow automation` · `API integration`

---

### Q-DEV-C01-B1-004

| 필드 | 값 |
|---|---|
| **topic** | Model Evaluation Metrics |
| **opening_type** | 방법론질문형 |
| **follow_up_triggers** | `F1`, `precision`, `recall`, `imbalance`, `confusion matrix`, `threshold` |

**question_en**

When building a classification model, how do you decide which evaluation metrics to prioritize, and what do you do when performance looks good on one metric but poor on another?

**question_ko**

분류 모델을 구축할 때 어떤 평가 지표를 우선시할지 어떻게 결정하시나요? 한 지표에서는 성능이 좋지만 다른 지표에서는 좋지 않은 경우 어떻게 대처하시나요?

**explanation_ko**

정확도 외에 다양한 지표(F1, 재현율, 정밀도 등)를 업무 맥락에 맞게 선택하는 판단력을 평가한다. "클래스 불균형", "비즈니스 비용", "거짓 음성의 실제 피해" 등 도메인 맥락을 함께 언급하면 B1 이상으로 인정한다.

**model_answer_keywords**

`F1` · `precision` · `recall` · `AUC` · `class imbalance` · `business cost` · `confusion matrix`

---

### Q-DEV-C01-B1-005

| 필드 | 값 |
|---|---|
| **topic** | Data Quality Diagnosis |
| **opening_type** | 상황가정형 |
| **follow_up_triggers** | `EDA`, `distribution`, `outlier`, `label`, `pandas`, `visualization` |

**question_en**

How do you approach detecting and diagnosing data quality issues in a training dataset before you begin building a model?

**question_ko**

모델 개발을 시작하기 전에 학습 데이터셋의 품질 문제를 어떻게 발견하고 진단하시나요? 접근 방법을 설명해 주세요.

**explanation_ko**

탐색적 데이터 분석(EDA)에 대한 체계적인 접근을 평가한다. "결측값 확인", "분포 시각화", "이상값 탐지", "레이블 검증" 순서로 설명하거나 pandas·matplotlib 등 도구를 언급하면 B1 이상으로 인정한다.

**model_answer_keywords**

`EDA` · `missing values` · `distribution` · `outlier` · `pandas` · `visualization` · `label noise`

---

## B2 — Upper Intermediate (5개)

### Q-DEV-C01-B2-001

| 필드 | 값 |
|---|---|
| **topic** | RAG vs Fine-tuning |
| **opening_type** | 경험유도형 |
| **follow_up_triggers** | `RAG`, `fine-tuning`, `latency`, `cost`, `retrieval`, `production` |

**question_en**

Describe a situation where you had to choose between RAG and fine-tuning for a production use case. What trade-offs did you weigh, and what was the measurable outcome of your decision?

**question_ko**

프로덕션 환경에서 RAG와 파인튜닝 중 하나를 선택해야 했던 상황을 설명해 주세요. 어떤 트레이드오프를 고려했으며, 결정의 결과로 측정 가능한 성과는 무엇이었나요?

**explanation_ko**

트레이드오프를 실제 비용·지연·정확도 관점에서 분석할 수 있는지 평가한다. "파인튜닝 비용 절감을 위해 RAG를 선택했고 응답 지연을 30% 줄였다"처럼 수치 결과를 언급하면 B2 이상으로 인정한다. C1 판별 기준은 배포 후 재고 시점 또는 운영 중 발생한 예상치 못한 문제를 언급하는지 여부이다.

**model_answer_keywords**

`RAG` · `fine-tuning` · `latency` · `cost` · `accuracy` · `production` · `trade-off` · `retrieval`

---

### Q-DEV-C01-B2-002

| 필드 | 값 |
|---|---|
| **topic** | Hallucination Mitigation |
| **opening_type** | 방법론질문형 |
| **follow_up_triggers** | `RAG`, `prompt engineering`, `output validation`, `latency`, `grounding`, `source` |

**question_en**

What is your framework for designing a hallucination mitigation strategy for a production LLM service? Walk me through each mitigation layer and the trade-offs it introduces.

**question_ko**

프로덕션 LLM 서비스에서 할루시네이션을 완화하기 위한 전략을 설계할 때 어떤 프레임워크를 사용하시나요? 각 완화 레이어와 그것이 수반하는 트레이드오프를 설명해 주세요.

**explanation_ko**

단순한 RAG 언급을 넘어 프롬프트 설계·검색·출력 검증까지 레이어별로 설명하는 시스템적 사고를 평가한다. 레이어별 트레이드오프(예: RAG 추가 시 응답 지연 증가)까지 명시하면 B2 이상으로 판정한다. C1 판별 기준은 각 레이어의 실패 시나리오 및 폴백 전략까지 고려하는지 여부이다.

**model_answer_keywords**

`prompt engineering` · `RAG` · `output validation` · `source attribution` · `latency` · `grounding` · `confidence`

---

### Q-DEV-C01-B2-003

| 필드 | 값 |
|---|---|
| **topic** | LLM Trends |
| **opening_type** | 의견판단형 |
| **follow_up_triggers** | `agent`, `context window`, `function calling`, `tool`, `architecture`, `design` |

**question_en**

In your view, which advancement in foundation models over the past year has most fundamentally changed how you approach designing AI systems — not just using them — and why?

**question_ko**

지난 한 해 동안의 파운데이션 모델 발전 중, AI 시스템을 단순히 사용하는 수준이 아닌 설계하는 방식 자체를 가장 근본적으로 바꾼 것은 무엇이라고 생각하시나요? 이유도 설명해 주세요.

**explanation_ko**

AI 트렌드를 소비자 관점이 아닌 설계자 관점에서 바라볼 수 있는지 평가한다. "agentic workflow", "long context window", "tool use / function calling" 중 하나와 이것이 실제 시스템 설계 결정에 미친 영향을 함께 언급하면 B2 이상으로 인정한다.

**model_answer_keywords**

`agentic workflow` · `long context` · `function calling` · `tool use` · `system design` · `architectural decision`

---

### Q-DEV-C01-B2-004

| 필드 | 값 |
|---|---|
| **topic** | Multimodal AI |
| **opening_type** | 경험유도형 |
| **follow_up_triggers** | `CLIP`, `vision`, `alignment`, `embedding`, `fine-tuning`, `inference` |

**question_en**

Tell me about a project where you built or integrated a multimodal AI system that combined at least two types of data. What were the main technical challenges, and how did you overcome them?

**question_ko**

두 가지 이상의 데이터 유형을 결합한 멀티모달 AI 시스템을 구축하거나 참여한 프로젝트에 대해 설명해 주세요. 주요 기술적 과제는 무엇이었으며, 어떻게 해결하셨나요?

**explanation_ko**

멀티모달 시스템에서 발생하는 실제 기술 과제(모달리티 정렬, 도메인 데이터 부족, 추론 지연 등)를 이해하고 있는지 평가한다. 구체적인 아키텍처 선택(예: CLIP 임베딩, 비전-언어 모델 파인튜닝)과 결과를 함께 언급하면 B2 이상으로 인정한다.

**model_answer_keywords**

`multimodal` · `vision-language` · `CLIP` · `alignment` · `fine-tuning` · `embedding` · `inference latency`

---

### Q-DEV-C01-B2-005

| 필드 | 값 |
|---|---|
| **topic** | Model Evaluation Metrics |
| **opening_type** | 방법론질문형 |
| **follow_up_triggers** | `LLM judge`, `human eval`, `BLEU`, `latency`, `safety`, `regression`, `production` |

**question_en**

How do you design an evaluation pipeline for an LLM-based product when a single accuracy metric is insufficient? What combination of signals do you rely on, and how do you decide when a model is ready for production?

**question_ko**

단일 정확도 지표로는 부족한 LLM 기반 제품의 평가 파이프라인을 어떻게 설계하시나요? 어떤 신호들을 조합해서 활용하며, 모델이 프로덕션 준비가 됐다고 어떻게 판단하시나요?

**explanation_ko**

LLM 평가의 다차원적 특성(자동 지표 + 인간 평가 + LLM-as-judge + 사용자 피드백)을 이해하는지 평가한다. "BLEU/ROUGE의 한계", "LLM-as-judge", "레이턴시 기준", "안전성 검사" 등을 함께 언급하면 B2 이상으로 인정한다.

**model_answer_keywords**

`evaluation pipeline` · `human evaluation` · `LLM judge` · `BLEU` · `ROUGE` · `latency` · `safety` · `regression`

---

## C1 — Advanced (5개)

### Q-DEV-C01-C1-001

| 필드 | 값 |
|---|---|
| **topic** | LLM Trends |
| **opening_type** | 상황가정형 |
| **follow_up_triggers** | `vendor lock-in`, `data residency`, `cost`, `proprietary`, `on-premise`, `foundation model` |

**question_en**

How would you advise an enterprise technology team deciding whether to build their core AI capabilities on top of a third-party foundation model or develop proprietary models in-house? Walk me through your recommendation framework and the trade-offs you would highlight.

**question_ko**

핵심 AI 역량을 서드파티 파운데이션 모델 위에 구축할지, 아니면 자체 모델을 인하우스로 개발할지 결정하는 기업 기술팀에게 어떤 조언을 하시겠습니까? 권고 프레임워크와 강조할 트레이드오프를 설명해 주세요.

**explanation_ko**

비용·통제력·데이터 보안·유지보수 등 여러 차원의 트레이드오프를 조직 맥락과 연결해 구조적으로 분석하는 C1 수준 사고를 평가한다. "vendor lock-in", "데이터 거주권(data residency)", "파인튜닝 비용", "레이턴시 SLA" 등을 근거로 구조적 권고를 제시하면 C1 이상으로 인정한다.

**model_answer_keywords**

`vendor lock-in` · `data residency` · `cost of training` · `latency SLA` · `control` · `on-premise` · `foundation model` · `proprietary`

---

### Q-DEV-C01-C1-002

| 필드 | 값 |
|---|---|
| **topic** | Hallucination Mitigation |
| **opening_type** | 방법론질문형 |
| **follow_up_triggers** | `guardrails`, `confidence scoring`, `fallback`, `graceful degradation`, `latency budget`, `retrieval precision` |

**question_en**

Walk me through how you would design a multi-layer reliability system for a production LLM service — covering input handling, retrieval, generation, and output validation — and explain the trade-offs each layer introduces at scale.

**question_ko**

입력 처리, 검색, 생성, 출력 검증을 포함하는 프로덕션 LLM 서비스의 다중 레이어 신뢰성 시스템을 어떻게 설계하시겠습니까? 각 레이어가 규모(scale)에서 수반하는 트레이드오프도 설명해 주세요.

**explanation_ko**

입력 가드레일·검색 정밀도·생성 제어·출력 검증·폴백 로직을 체계적으로 설계할 수 있는지 평가한다. 각 레이어의 레이턴시·비용·신뢰도 트레이드오프까지 명시하면 C1 이상으로 인정한다. "graceful degradation(우아한 저하)"을 언급하면 고득점 신호이다.

**model_answer_keywords**

`input guardrails` · `retrieval precision` · `output validation` · `confidence scoring` · `graceful degradation` · `fallback` · `latency budget`

---

### Q-DEV-C01-C1-003

| 필드 | 값 |
|---|---|
| **topic** | RAG vs Fine-tuning |
| **opening_type** | 방법론질문형 |
| **follow_up_triggers** | `hybrid`, `embedding index`, `retrieval`, `fine-tuning cadence`, `maintenance`, `domain adaptation` |

**question_en**

When would you choose to combine RAG with fine-tuning rather than relying on either in isolation? What system design and ongoing maintenance challenges does that hybrid approach introduce?

**question_ko**

RAG와 파인튜닝 중 하나만 사용하는 대신 두 방식을 결합하는 것을 선택하는 시점은 언제인가요? 그 하이브리드 접근법이 시스템 설계와 지속적인 유지보수 측면에서 어떤 과제를 야기하나요?

**explanation_ko**

RAG와 파인튜닝의 결합이 필요한 상황(예: 도메인 특화 추론 스타일 + 최신 지식)을 정확히 파악하고, 하이브리드 운영의 복잡성(임베딩 인덱스 재구축, 파인튜닝 재학습 주기 동기화 등)을 논의할 수 있는지 평가한다.

**model_answer_keywords**

`hybrid` · `embedding index` · `retrieval` · `fine-tuning cadence` · `knowledge currency` · `maintenance overhead` · `domain adaptation`

---

### Q-DEV-C01-C1-004

| 필드 | 값 |
|---|---|
| **topic** | Multimodal AI |
| **opening_type** | 상황가정형 |
| **follow_up_triggers** | `multimodal embedding`, `vector store`, `cross-modal`, `latency budget`, `chunking`, `modality routing` |

**question_en**

Imagine you are architecting a production AI system that must reason across unstructured text documents, structured tables, and product images at enterprise scale. How would you design the AI components, and what failure modes would you proactively address from day one?

**question_ko**

비정형 텍스트 문서, 정형 테이블, 제품 이미지를 기업 규모에서 동시에 처리하고 추론해야 하는 프로덕션 AI 시스템을 설계한다고 가정해 보세요. AI 컴포넌트를 어떻게 설계하시겠으며, 처음부터 선제적으로 대비할 장애 유형은 무엇인가요?

**explanation_ko**

멀티모달 시스템의 아키텍처적 복잡성과 프로덕션 장애 모드(모달리티 간 정렬 실패, 검색 정밀도 저하, 지연시간 예산 초과 등)를 함께 고려할 수 있는 C1 수준의 시스템 사고를 평가한다.

**model_answer_keywords**

`multimodal embedding` · `vector store` · `cross-modal alignment` · `latency budget` · `chunking strategy` · `fallback` · `modality routing`

---

### Q-DEV-C01-C1-005

| 필드 | 값 |
|---|---|
| **topic** | Model Evaluation Metrics |
| **opening_type** | 경험유도형 |
| **follow_up_triggers** | `inter-annotator agreement`, `calibration`, `evaluation drift`, `LLM judge`, `human-in-the-loop`, `rubric` |

**question_en**

Describe how you have approached — or would approach — building an evaluation framework for an AI system where ground truth is ambiguous, subjective, or changes over time. What design decisions proved most critical?

**question_ko**

정답(ground truth)이 모호하거나 주관적이거나 시간이 지남에 따라 변하는 AI 시스템의 평가 프레임워크를 구축하는 방법을 설명해 주세요. 가장 중요했던 설계 결정은 무엇이었나요?

**explanation_ko**

고정된 정답이 없을 때 어떻게 평가 유효성을 유지하는지(inter-annotator agreement, LLM-as-judge 보정, 평가 드리프트 모니터링)를 구조적으로 논의할 수 있는지 평가한다. "평가 지표 드리프트", "보정(calibration)", "인간-AI 이중 검토" 등을 언급하면 C1 이상으로 인정한다.

**model_answer_keywords**

`inter-annotator agreement` · `LLM judge calibration` · `evaluation drift` · `human-in-the-loop` · `subjective metrics` · `benchmark design` · `rubric`

---

## 오프닝 패턴 분포 확인

| 레벨 | 방법론질문형 | 경험유도형 | 상황가정형 | 의견판단형 |
|---|---|---|---|---|
| A2 | 2 (A2-001, A2-004) | 1 (A2-003) | 1 (A2-005) | 1 (A2-002) |
| B1 | 2 (B1-001, B1-004) | 1 (B1-002) | 1 (B1-005) | 1 (B1-003) |
| B2 | 2 (B2-002, B2-005) | 2 (B2-001, B2-004) | 0 | 1 (B2-003) |
| C1 | 2 (C1-002, C1-003) | 1 (C1-005) | 2 (C1-001, C1-004) | 0 |

> B2의 경험유도형 2개(40%), C1의 상황가정형 2개(40%)는 해당 레벨 특성상 불가피 — B2는 "경험+트레이드오프" 구조가 핵심이고, C1은 "시스템 설계 가정" 형식이 레벨 복잡도에 부합함.

---

## topic 분포 확인

| topic | A2 | B1 | B2 | C1 |
|---|---|---|---|---|
| LLM Trends | ✓ | ✓ | ✓ | ✓ |
| Hallucination Mitigation | ✓ | ✓ | ✓ | ✓ |
| RAG vs Fine-tuning | — | ✓ | ✓ | ✓ |
| Multimodal AI | ✓ | — | ✓ | ✓ |
| Model Evaluation Metrics | ✓ | ✓ | ✓ | ✓ |
| Data Quality Diagnosis | ✓ | ✓ | — | — |
