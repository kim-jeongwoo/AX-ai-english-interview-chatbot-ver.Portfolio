---
status: 검증용 샘플 — 본 생산 전 품질 확인 목적
linked_to: technical_competency_sample_20.md
category: Technical Competency (C01)
generated: 2026-07-04
psm_stage_ref: backend/evaluation/question_service.py (PSM_FOLLOWUPS, KEYWORD_FOLLOWUPS)
---

# C01 Technical Competency — 꼬리질문 샘플

## PSM 4단계 정의 (question_service.py 기준)

| stage | 감지 조건 | 의미 |
|---|---|---|
| `none` | problem·solution·meaning 모두 미감지 | 답변이 너무 막연함 — 구체적 예시 유도 |
| `problem_only` | problem 감지, solution 미감지 | 문제는 언급했지만 해결 방법 없음 |
| `problem_solution` | problem + solution 감지, meaning 미감지 | 해결까지 서술했지만 교훈·성찰 없음 |
| `complete` | 세 패턴 모두 감지 | 구조 완성 — 기술 깊이·수치·대안 비교 유도 |

> `psm_stage` 필드는 "이 꼬리질문이 가장 효과적으로 사용되는 응답 단계"를 나타낸다.  
> KEYWORD_FOLLOWUPS는 PSM보다 우선 실행되므로, trigger_keyword가 감지되면 PSM 단계와 무관하게 이 꼬리질문 풀에서 선택한다.

---

## A2 질문 꼬리질문

---

### Q-DEV-C01-A2-001 (LLM Trends)

#### trigger: `model` / `LLM` / `ChatGPT`

| 필드 | FUQ-A2-001-T1-1 |
|---|---|
| **trigger_keyword** | `model` / `LLM` / `ChatGPT` |
| **psm_stage** | `none` |
| **followup_en** | What specific model or tool did you use, and what exactly were you building or automating with it? |
| **followup_ko** | 구체적으로 어떤 모델이나 도구를 사용하셨나요? 그것으로 무엇을 만들거나 자동화하려 하셨나요? |
| **followup_explanation_ko** | 도구 이름만 언급한 막연한 답변(none 단계)에서 실제 사용 맥락을 끌어내기 위한 질문이다. 구체적인 task 설명으로 B1 수준 판별 가능 여부를 확인한다. |

| 필드 | FUQ-A2-001-T1-2 |
|---|---|
| **trigger_keyword** | `model` / `LLM` / `ChatGPT` |
| **psm_stage** | `problem_solution` |
| **followup_en** | What was the most useful thing the model could do, and what was one thing it could not do that you needed? |
| **followup_ko** | 그 모델이 가장 유용하게 할 수 있었던 것은 무엇이었나요? 반대로 필요했지만 할 수 없었던 것은 무엇이었나요? |
| **followup_explanation_ko** | 해결(solution)까지 서술한 응답에서 한계 인식 여부를 확인한다. 한계를 기술 용어로 설명하면 B1 판별 신호가 된다. |

#### trigger: `classification` / `automation` / `task`

| 필드 | FUQ-A2-001-T2-1 |
|---|---|
| **trigger_keyword** | `classification` / `automation` / `task` |
| **psm_stage** | `complete` |
| **followup_en** | How did you measure whether the task was completed successfully? What numbers or feedback told you it was working? |
| **followup_ko** | 작업이 성공적으로 완료됐다는 것을 어떻게 측정하셨나요? 어떤 수치나 피드백이 잘 작동하고 있다는 것을 알려줬나요? |
| **followup_explanation_ko** | 완성된 STAR 구조의 응답에서 수치화된 결과를 추가로 이끌어내기 위한 질문이다. 구체적 지표를 언급하면 B1~B2 상향 판별 근거가 된다. |

| 필드 | FUQ-A2-001-T2-2 |
|---|---|
| **trigger_keyword** | `classification` / `automation` / `task` |
| **psm_stage** | `problem_solution` |
| **followup_en** | If you had to solve the same problem again with a different tool, what would you change and why? |
| **followup_ko** | 같은 문제를 다른 도구로 다시 해결해야 한다면 무엇을 바꾸시겠습니까? 이유는 무엇인가요? |
| **followup_explanation_ko** | 도구 선택에 대한 반성적 사고를 유도한다. "왜"를 포함한 답변은 B1 교훈·성찰 단계 진입 여부를 판별한다. |

---

### Q-DEV-C01-A2-002 (Hallucination Mitigation)

#### trigger: `hallucination` / `wrong` / `incorrect`

| 필드 | FUQ-A2-002-T1-1 |
|---|---|
| **trigger_keyword** | `hallucination` / `wrong` / `incorrect` |
| **psm_stage** | `none` |
| **followup_en** | Can you give me a specific example of an incorrect or made-up output you have seen from an AI model? |
| **followup_ko** | AI 모델에서 직접 경험한 잘못되거나 만들어진 출력의 구체적인 예시를 들어주시겠어요? |
| **followup_explanation_ko** | 막연한 "할루시네이션은 문제다" 수준 답변에서 실제 경험 사례를 끌어내기 위한 질문이다. 구체적 사례 제시 여부로 A2/B1 경계를 판별한다. |

| 필드 | FUQ-A2-002-T1-2 |
|---|---|
| **trigger_keyword** | `hallucination` / `wrong` / `incorrect` |
| **psm_stage** | `problem_only` |
| **followup_en** | Besides checking the output yourself, what tool or automatic method could catch that kind of mistake before a user sees it? |
| **followup_ko** | 직접 확인하는 것 외에, 사용자가 보기 전에 그런 실수를 자동으로 잡을 수 있는 도구나 방법이 있을까요? |
| **followup_explanation_ko** | 문제는 인식했지만 해결 방법이 없는 응답에서 기술적 대안을 유도한다. RAG, 팩트 체크, 검증 레이어 언급 여부로 B1 판별이 가능하다. |

#### trigger: `prompt`

| 필드 | FUQ-A2-002-T2-1 |
|---|---|
| **trigger_keyword** | `prompt` |
| **psm_stage** | `problem_solution` |
| **followup_en** | Can you describe how you changed a prompt to reduce incorrect outputs? What specifically did you add or remove? |
| **followup_ko** | 잘못된 출력을 줄이기 위해 프롬프트를 어떻게 변경하셨나요? 구체적으로 무엇을 추가하거나 제거하셨나요? |
| **followup_explanation_ko** | 프롬프트 개선을 해결책으로 언급한 응답에서 구체적 변경 내용을 끌어낸다. 전후 비교 설명 여부가 B1 판별 포인트이다. |

| 필드 | FUQ-A2-002-T2-2 |
|---|---|
| **trigger_keyword** | `prompt` |
| **psm_stage** | `complete` |
| **followup_en** | Is improving the prompt enough on its own, or does the application also need additional checks after the model responds? Why? |
| **followup_ko** | 프롬프트를 개선하는 것만으로 충분한가요, 아니면 모델이 응답한 후 추가적인 검증 단계도 필요한가요? 이유는 무엇인가요? |
| **followup_explanation_ko** | 프롬프트 개선으로 완결 지었다고 답한 응답에서 시스템 수준의 추가 검증 필요성을 인식하는지 확인한다. 다중 레이어 방어 개념이 등장하면 B1~B2 상향 신호이다. |

---

### Q-DEV-C01-A2-003 (Multimodal AI)

#### trigger: `image` / `vision`

| 필드 | FUQ-A2-003-T1-1 |
|---|---|
| **trigger_keyword** | `image` / `vision` |
| **psm_stage** | `none` |
| **followup_en** | What type of images were you working with, and what specific information were you trying to extract or generate from them? |
| **followup_ko** | 어떤 유형의 이미지를 다루셨나요? 이미지에서 어떤 구체적인 정보를 추출하거나 생성하려 하셨나요? |
| **followup_explanation_ko** | "이미지를 분석했다" 수준의 막연한 답변에서 실제 작업 내용을 끌어낸다. 이미지 유형과 목적을 명확히 설명하면 A2 인정이 가능하다. |

| 필드 | FUQ-A2-003-T1-2 |
|---|---|
| **trigger_keyword** | `image` / `vision` |
| **psm_stage** | `problem_only` |
| **followup_en** | What was the hardest part of getting the AI to understand the images correctly? Did you find a way to fix it? |
| **followup_ko** | AI가 이미지를 올바르게 이해하도록 하는 데 가장 어려운 부분은 무엇이었나요? 해결 방법을 찾으셨나요? |
| **followup_explanation_ko** | 어려움만 언급한 응답에서 해결 시도 여부를 확인한다. 구체적 해결 시도를 언급하면 B1 진입 신호이다. |

#### trigger: `model` / `GPT-4V` / `Gemini`

| 필드 | FUQ-A2-003-T2-1 |
|---|---|
| **trigger_keyword** | `model` / `GPT-4V` / `Gemini` |
| **psm_stage** | `problem_solution` |
| **followup_en** | Why did you choose that specific model for the task? Were there other models you considered before deciding? |
| **followup_ko** | 그 작업에 그 특정 모델을 선택한 이유는 무엇인가요? 결정하기 전에 고려한 다른 모델이 있었나요? |
| **followup_explanation_ko** | 모델 선택의 근거를 확인한다. 비교 검토 과정이 있었다면 B1 수준의 판단력 신호이다. |

| 필드 | FUQ-A2-003-T2-2 |
|---|---|
| **trigger_keyword** | `model` / `GPT-4V` / `Gemini` |
| **psm_stage** | `complete` |
| **followup_en** | How did you verify that the model was reading or describing the images accurately enough for your purpose? |
| **followup_ko** | 모델이 목적에 충분히 정확하게 이미지를 읽거나 설명하고 있다는 것을 어떻게 검증하셨나요? |
| **followup_explanation_ko** | 성공을 어떻게 정의했는지 확인한다. 정량적 검증 방법(예: 정확도 측정, 샘플 검토)을 언급하면 B1~B2 판별 신호이다. |

---

### Q-DEV-C01-A2-004 (Model Evaluation Metrics)

#### trigger: `accuracy`

| 필드 | FUQ-A2-004-T1-1 |
|---|---|
| **trigger_keyword** | `accuracy` |
| **psm_stage** | `none` |
| **followup_en** | Can you give me a specific example — what accuracy score did you aim for, and why was that number your target? |
| **followup_ko** | 구체적인 예시를 들어주세요 — 목표로 한 정확도 수치는 얼마였으며, 왜 그 수치가 목표였나요? |
| **followup_explanation_ko** | "정확도를 본다"고 막연하게 답한 응답에서 수치와 근거를 끌어낸다. 숫자와 이유를 함께 설명하면 A2 인정이 가능하다. |

| 필드 | FUQ-A2-004-T1-2 |
|---|---|
| **trigger_keyword** | `accuracy` |
| **psm_stage** | `problem_only` |
| **followup_en** | Have you ever had a model with high accuracy that still failed in real use? What do you think went wrong? |
| **followup_ko** | 정확도가 높은데도 실제 사용에서 실패한 모델을 경험한 적이 있나요? 무엇이 잘못됐다고 생각하시나요? |
| **followup_explanation_ko** | 정확도 지표의 한계를 인식하는지 확인한다. "클래스 불균형"이나 "분포 차이" 같은 개념이 등장하면 B1 판별 신호이다. |

#### trigger: `F1` / `validation` / `overfitting`

| 필드 | FUQ-A2-004-T2-1 |
|---|---|
| **trigger_keyword** | `F1` / `validation` |
| **psm_stage** | `problem_solution` |
| **followup_en** | When the validation score looked good but the model still had problems, how did you figure out what was missing? |
| **followup_ko** | 검증 점수는 좋아 보이는데 모델에 여전히 문제가 있을 때, 무엇이 빠졌는지 어떻게 파악하셨나요? |
| **followup_explanation_ko** | 지표와 실제 성능 간 괴리를 탐구하는 질문이다. 오류 분석(error analysis)이나 혼동 행렬 언급 여부로 B1 판별이 가능하다. |

| 필드 | FUQ-A2-004-T2-2 |
|---|---|
| **trigger_keyword** | `F1` / `validation` |
| **psm_stage** | `complete` |
| **followup_en** | Between precision and recall, which did you prioritize for that task, and who decided that the trade-off was acceptable? |
| **followup_ko** | 정밀도와 재현율 중 그 작업에서 어느 것을 우선시하셨나요? 그 트레이드오프가 수용 가능하다고 누가 결정했나요? |
| **followup_explanation_ko** | 지표 선택에 비즈니스 맥락이 개입됨을 이해하는지 확인한다. 이해관계자 언급 여부가 B1~B2 판별 신호이다. |

---

### Q-DEV-C01-A2-005 (Data Quality Diagnosis)

#### trigger: `missing` / `결측`

| 필드 | FUQ-A2-005-T1-1 |
|---|---|
| **trigger_keyword** | `missing` |
| **psm_stage** | `none` |
| **followup_en** | How would you decide whether to fill in the missing values or remove those rows entirely? What factors affect that decision? |
| **followup_ko** | 결측값을 채울지 아니면 해당 행을 완전히 제거할지 어떻게 결정하시겠습니까? 어떤 요소가 그 결정에 영향을 미치나요? |
| **followup_explanation_ko** | "결측값을 채우겠다"는 단순 언급에서 실질적 판단 기준을 끌어낸다. 결측 메커니즘(MCAR/MAR/MNAR)을 언급하면 B1 이상 신호이다. |

| 필드 | FUQ-A2-005-T1-2 |
|---|---|
| **trigger_keyword** | `missing` |
| **psm_stage** | `problem_solution` |
| **followup_en** | After handling the missing values, how would you check that your fix did not accidentally introduce a new problem into the data? |
| **followup_ko** | 결측값을 처리한 후, 그 처리가 데이터에 새로운 문제를 의도치 않게 만들지 않았다는 것을 어떻게 확인하시겠습니까? |
| **followup_explanation_ko** | 처리 후 검증 단계를 설계하는 능력을 확인한다. 분포 전후 비교나 모델 성능 변화 확인을 언급하면 B1 신호이다. |

#### trigger: `EDA` / `inspect` / `label`

| 필드 | FUQ-A2-005-T2-1 |
|---|---|
| **trigger_keyword** | `EDA` / `inspect` |
| **psm_stage** | `problem_solution` |
| **followup_en** | What code or tool would you run first to get an overview of the dataset? What are the first three things you look for? |
| **followup_ko** | 데이터셋 개요를 파악하기 위해 처음 어떤 코드나 도구를 실행하시겠습니까? 가장 먼저 살펴볼 세 가지는 무엇인가요? |
| **followup_explanation_ko** | EDA의 구체적 실행 방법을 확인한다. pandas `describe()`, `info()`, `value_counts()` 등 도구를 언급하면 B1 수준으로 인정한다. |

| 필드 | FUQ-A2-005-T2-2 |
|---|---|
| **trigger_keyword** | `label` |
| **psm_stage** | `complete` |
| **followup_en** | If you found that 40% of one column's data was missing or mislabeled, what would you report to your team and what action would you recommend? |
| **followup_ko** | 한 열의 데이터 중 40%가 결측되거나 잘못 레이블됐다는 것을 발견했다면 팀에 어떻게 보고하고 어떤 조치를 권고하시겠습니까? |
| **followup_explanation_ko** | 데이터 품질 문제를 커뮤니케이션하고 의사결정을 주도하는 능력을 확인한다. 재레이블링, 제외, 또는 부분 사용 중 논거 있는 선택을 하면 B1~B2 신호이다. |

---

## B1 질문 꼬리질문

---

### Q-DEV-C01-B1-001 (RAG vs Fine-tuning)

#### trigger: `RAG`

| 필드 | FUQ-B1-001-T1-1 |
|---|---|
| **trigger_keyword** | `RAG` |
| **psm_stage** | `problem_solution` |
| **followup_en** | Can you walk me through how RAG actually works in a production setting — specifically how the retrieval component and the language model interact? |
| **followup_ko** | 프로덕션 환경에서 RAG가 실제로 어떻게 작동하는지 설명해 주시겠어요? 특히 검색 컴포넌트와 언어 모델이 어떻게 상호작용하는지 중심으로요. |
| **followup_explanation_ko** | RAG를 선택했다고 언급한 응답에서 내부 동작 이해 수준을 확인한다. 청크·임베딩·컨텍스트 주입 과정을 설명하면 B2 수준 판별 신호이다. |

| 필드 | FUQ-B1-001-T1-2 |
|---|---|
| **trigger_keyword** | `RAG` |
| **psm_stage** | `complete` |
| **followup_en** | When you chose RAG over fine-tuning, what was your primary reason — and what risk did you accept with that decision? |
| **followup_ko** | 파인튜닝 대신 RAG를 선택한 주된 이유는 무엇이었나요? 그 결정으로 어떤 위험을 감수하셨나요? |
| **followup_explanation_ko** | 구조 완성된 응답에서 의사결정의 위험 인식 여부를 추가로 탐색한다. "검색 실패 시 환각 위험"이나 "레이턴시 증가"를 언급하면 B2 판별 신호이다. |

#### trigger: `fine-tuning`

| 필드 | FUQ-B1-001-T2-1 |
|---|---|
| **trigger_keyword** | `fine-tuning` |
| **psm_stage** | `problem_only` |
| **followup_en** | What kind of training data do you need to fine-tune a language model effectively, and how do you ensure its quality? |
| **followup_ko** | 언어 모델을 효과적으로 파인튜닝하려면 어떤 종류의 학습 데이터가 필요하며, 그 품질을 어떻게 보장하시나요? |
| **followup_explanation_ko** | 파인튜닝이 필요하다고 했지만 구체적 방법이 없는 응답에서 실행 가능성을 확인한다. 데이터 양·품질·레이블링 비용을 함께 언급하면 B1~B2 신호이다. |

| 필드 | FUQ-B1-001-T2-2 |
|---|---|
| **trigger_keyword** | `fine-tuning` |
| **psm_stage** | `problem_solution` |
| **followup_en** | After fine-tuning a model, how do you evaluate whether it actually improved on the target task — not just on the training data? |
| **followup_ko** | 모델을 파인튜닝한 후, 학습 데이터가 아닌 실제 대상 작업에서 성능이 향상됐는지 어떻게 평가하시나요? |
| **followup_explanation_ko** | 과적합과 일반화를 구분하는 능력을 확인한다. 홀드아웃 셋, 태스크별 벤치마크 언급이 있으면 B2 판별 신호이다. |

#### trigger: `latency` / `cost`

| 필드 | FUQ-B1-001-T3-1 |
|---|---|
| **trigger_keyword** | `latency` / `cost` |
| **psm_stage** | `problem_solution` |
| **followup_en** | When RAG adds latency to the response, how do you decide what response time threshold is acceptable for the use case? |
| **followup_ko** | RAG가 응답 시간에 지연을 추가할 때, 해당 사용 사례에서 허용 가능한 응답 시간 기준을 어떻게 결정하시나요? |
| **followup_explanation_ko** | 레이턴시 허용치를 비즈니스 요구사항과 연결해 설명하는 능력을 확인한다. SLA나 사용자 경험 기준을 언급하면 B2 판별 신호이다. |

| 필드 | FUQ-B1-001-T3-2 |
|---|---|
| **trigger_keyword** | `latency` / `cost` |
| **psm_stage** | `complete` |
| **followup_en** | If both RAG and fine-tuning seemed viable, which cost would you calculate first to make the final decision — and what would that calculation look like? |
| **followup_ko** | RAG와 파인튜닝 모두 가능해 보일 때, 최종 결정을 위해 어떤 비용을 먼저 계산하시겠습니까? 그 계산은 어떤 모습일까요? |
| **followup_explanation_ko** | 비용 분석 프레임워크를 가지고 있는지 확인한다. 인프라 비용·재학습 주기·운영 비용을 함께 고려하면 B2~C1 수준 신호이다. |

---

### Q-DEV-C01-B1-002 (Hallucination Mitigation)

#### trigger: `RAG`

| 필드 | FUQ-B1-002-T1-1 |
|---|---|
| **trigger_keyword** | `RAG` |
| **psm_stage** | `problem_solution` |
| **followup_en** | After adding RAG to reduce hallucination, how did you measure the improvement? What metric went up, and by how much? |
| **followup_ko** | 할루시네이션 감소를 위해 RAG를 추가한 후, 개선을 어떻게 측정하셨나요? 어떤 지표가 얼마나 향상됐나요? |
| **followup_explanation_ko** | RAG를 해결책으로 언급했지만 효과 측정이 없는 응답에서 수치화를 유도한다. 구체적 수치가 등장하면 B2 판별 신호이다. |

| 필드 | FUQ-B1-002-T1-2 |
|---|---|
| **trigger_keyword** | `RAG` |
| **psm_stage** | `complete` |
| **followup_en** | RAG adds retrieval latency and infrastructure cost — how did you decide the reliability improvement was worth those trade-offs? |
| **followup_ko** | RAG는 검색 지연과 인프라 비용을 추가합니다 — 신뢰성 향상이 그 트레이드오프를 감수할 만한 가치가 있다고 어떻게 판단하셨나요? |
| **followup_explanation_ko** | 구조 완성 응답에서 트레이드오프 인식 깊이를 추가로 탐색한다. 레이턴시 예산과 신뢰성 SLA를 함께 언급하면 B2~C1 신호이다. |

#### trigger: `prompt`

| 필드 | FUQ-B1-002-T2-1 |
|---|---|
| **trigger_keyword** | `prompt` |
| **psm_stage** | `problem_only` |
| **followup_en** | Can you give a specific example of a prompt change you made that reduced hallucination — what was different before and after? |
| **followup_ko** | 할루시네이션을 줄인 프롬프트 변경의 구체적인 예시를 들어주시겠어요? 전후에 무엇이 달랐나요? |
| **followup_explanation_ko** | 프롬프트 개선이 필요하다고 했지만 구체적인 내용이 없는 응답에서 실제 사례를 유도한다. 구체적 전후 비교가 있으면 B1 인정이 가능하다. |

| 필드 | FUQ-B1-002-T2-2 |
|---|---|
| **trigger_keyword** | `prompt` |
| **psm_stage** | `problem_solution` |
| **followup_en** | At what point did you decide that prompt engineering alone was not enough and a different technique — like RAG or output validation — was needed? |
| **followup_ko** | 프롬프트 엔지니어링만으로는 부족하다고 판단하고 RAG나 출력 검증 같은 다른 기법이 필요하다고 결정한 시점은 언제였나요? |
| **followup_explanation_ko** | 단일 기법의 한계를 인식하고 다중 레이어 접근으로 전환하는 판단력을 확인한다. 명확한 판단 기준을 언급하면 B2 수준 신호이다. |

#### trigger: `validation` / `source` / `output`

| 필드 | FUQ-B1-002-T3-1 |
|---|---|
| **trigger_keyword** | `validation` / `output` |
| **psm_stage** | `complete` |
| **followup_en** | How did you design the output validation step — was it rule-based, a secondary model, or human review? What did each approach catch? |
| **followup_ko** | 출력 검증 단계를 어떻게 설계하셨나요? 규칙 기반, 보조 모델, 사람 검토 중 무엇이었나요? 각 방법이 무엇을 잡아냈나요? |
| **followup_explanation_ko** | 출력 검증의 구체적 설계를 확인한다. 각 방법의 장단점과 실제 감지 사례를 함께 언급하면 B2~C1 수준 신호이다. |

| 필드 | FUQ-B1-002-T3-2 |
|---|---|
| **trigger_keyword** | `validation` / `source` |
| **psm_stage** | `problem_solution` |
| **followup_en** | If the validation step rejects an output, what happens next in your system — does it retry, fall back to a different response, or escalate to a human? |
| **followup_ko** | 검증 단계가 출력을 거부하면 시스템에서 다음에 무슨 일이 일어나나요? 재시도, 다른 응답으로 대체, 사람에게 에스컬레이션 중 무엇인가요? |
| **followup_explanation_ko** | 실패 처리 로직 설계 능력을 확인한다. 구체적인 폴백 체인 설명이 있으면 B2 판별 신호이다. |

---

### Q-DEV-C01-B1-003 (LLM Trends)

#### trigger: `agent` / `agentic`

| 필드 | FUQ-B1-003-T1-1 |
|---|---|
| **trigger_keyword** | `agent` / `agentic` |
| **psm_stage** | `none` |
| **followup_en** | What specifically do you mean by agentic AI — can you give a concrete example of a task it can now handle that previously required a human decision? |
| **followup_ko** | 에이전틱 AI가 구체적으로 무엇을 의미하나요? 이전에는 사람의 결정이 필요했지만 지금은 처리할 수 있는 작업의 구체적인 예를 들어주시겠어요? |
| **followup_explanation_ko** | "에이전틱 AI"라고만 언급한 막연한 답변에서 실질적인 의미를 끌어낸다. 구체적인 use case를 제시하면 B1~B2 판별 근거가 된다. |

| 필드 | FUQ-B1-003-T1-2 |
|---|---|
| **trigger_keyword** | `agent` / `agentic` |
| **psm_stage** | `problem_solution` |
| **followup_en** | What new failure modes does agentic AI introduce that do not exist in traditional software? How would you design against them? |
| **followup_ko** | 에이전틱 AI는 전통적인 소프트웨어에는 없는 어떤 새로운 장애 유형을 만들어내나요? 이를 방지하는 설계를 어떻게 하시겠습니까? |
| **followup_explanation_ko** | 에이전틱 AI의 위험성 인식(루프 탈출, 권한 남용, 예측 불가 행동 등)을 확인한다. 설계 수준의 대응을 언급하면 B2~C1 수준 신호이다. |

#### trigger: `code generation`

| 필드 | FUQ-B1-003-T2-1 |
|---|---|
| **trigger_keyword** | `code generation` |
| **psm_stage** | `problem_solution` |
| **followup_en** | How does AI code generation change what software engineers are responsible for — what skills become more important and which become less? |
| **followup_ko** | AI 코드 생성은 소프트웨어 엔지니어의 책임을 어떻게 바꾸나요? 어떤 역량이 더 중요해지고 어떤 것이 덜 중요해지나요? |
| **followup_explanation_ko** | 트렌드를 단순 관찰에서 직업적 함의로 심화하는 질문이다. 검토·평가·아키텍처 능력의 중요성 증가를 언급하면 B2 수준 신호이다. |

| 필드 | FUQ-B1-003-T2-2 |
|---|---|
| **trigger_keyword** | `code generation` |
| **psm_stage** | `complete` |
| **followup_en** | What are the current limits of AI code generation that still require senior engineering judgment — can you give a concrete example? |
| **followup_ko** | 아직 시니어 엔지니어링 판단력이 필요한 AI 코드 생성의 현재 한계는 무엇인가요? 구체적인 예를 들어주시겠어요? |
| **followup_explanation_ko** | 기술의 한계 인식을 확인한다. 시스템 아키텍처 결정, 보안 검토, 비즈니스 로직 판단 등을 언급하면 B2~C1 판별 신호이다. |

---

### Q-DEV-C01-B1-004 (Model Evaluation Metrics)

#### trigger: `F1`

| 필드 | FUQ-B1-004-T1-1 |
|---|---|
| **trigger_keyword** | `F1` |
| **psm_stage** | `problem_solution` |
| **followup_en** | Can you describe a case where optimizing for F1 led to a decision the business team questioned? How did you resolve the disagreement? |
| **followup_ko** | F1 최적화가 비즈니스 팀이 의문을 제기하는 결정으로 이어진 사례를 설명해 주시겠어요? 이견을 어떻게 해결하셨나요? |
| **followup_explanation_ko** | 기술 지표와 비즈니스 기대 간의 간극을 다룬 경험이 있는지 확인한다. 구체적 협상 또는 지표 재정의 경험을 언급하면 B2 수준 신호이다. |

| 필드 | FUQ-B1-004-T1-2 |
|---|---|
| **trigger_keyword** | `F1` |
| **psm_stage** | `complete` |
| **followup_en** | If F1 was the agreed metric but the product team cared more about user experience than the score, how would you bridge that gap? |
| **followup_ko** | F1이 합의된 지표였지만 제품 팀이 점수보다 사용자 경험을 더 중요시했다면 그 간극을 어떻게 메우시겠습니까? |
| **followup_explanation_ko** | 정량 지표와 정성적 품질 사이의 번역 능력을 확인한다. 사용자 연구, A/B 테스트, 보조 지표 설계를 언급하면 B2~C1 판별 신호이다. |

#### trigger: `precision` / `recall`

| 필드 | FUQ-B1-004-T2-1 |
|---|---|
| **trigger_keyword** | `precision` / `recall` |
| **psm_stage** | `problem_only` |
| **followup_en** | In your use case, which was more costly — a false positive or a false negative? How did that affect which metric you prioritized? |
| **followup_ko** | 해당 사용 사례에서 어느 쪽이 더 큰 피해를 야기했나요 — 거짓 양성(false positive)인가요, 거짓 음성(false negative)인가요? 그것이 지표 우선순위 선택에 어떤 영향을 미쳤나요? |
| **followup_explanation_ko** | 오류 비용의 비대칭성을 이해하는지 확인한다. 의료·금융·이커머스 맥락 중 하나와 연결해 설명하면 B1 인정이 가능하다. |

| 필드 | FUQ-B1-004-T2-2 |
|---|---|
| **trigger_keyword** | `precision` / `recall` |
| **psm_stage** | `problem_solution` |
| **followup_en** | When you had to trade off precision for recall, who made the final call — engineering or the business side — and how did you present the trade-off? |
| **followup_ko** | 정밀도를 희생해 재현율을 높여야 했을 때, 최종 결정은 엔지니어링 측에서 했나요 비즈니스 측에서 했나요? 트레이드오프를 어떻게 제시하셨나요? |
| **followup_explanation_ko** | 기술적 트레이드오프를 의사결정권자에게 설명하는 커뮤니케이션 능력을 확인한다. 시각화나 시나리오 비교 방식을 언급하면 B2 수준 신호이다. |

---

### Q-DEV-C01-B1-005 (Data Quality Diagnosis)

#### trigger: `EDA`

| 필드 | FUQ-B1-005-T1-1 |
|---|---|
| **trigger_keyword** | `EDA` |
| **psm_stage** | `none` |
| **followup_en** | Walk me through the actual steps of an EDA you have done — what code you ran first, what you looked for, and what surprised you. |
| **followup_ko** | 실제로 수행한 EDA의 단계를 설명해 주세요 — 처음 실행한 코드, 찾으려 한 것, 그리고 놀라웠던 발견을 포함해서요. |
| **followup_explanation_ko** | "EDA를 한다"는 막연한 언급에서 구체적 실행 과정을 끌어낸다. `describe()`, `value_counts()`, 히스토그램 등을 언급하면 B1 인정이 가능하다. |

| 필드 | FUQ-B1-005-T1-2 |
|---|---|
| **trigger_keyword** | `EDA` |
| **psm_stage** | `problem_solution` |
| **followup_en** | After completing your EDA, how did you communicate the findings to a team member who does not code? What did you show them? |
| **followup_ko** | EDA를 마친 후, 코딩을 하지 않는 팀원에게 결과를 어떻게 전달하셨나요? 무엇을 보여주셨나요? |
| **followup_explanation_ko** | 분석 결과의 커뮤니케이션 능력을 확인한다. 시각화 선택 및 비기술적 설명 방식을 언급하면 B1~B2 신호이다. |

#### trigger: `outlier`

| 필드 | FUQ-B1-005-T2-1 |
|---|---|
| **trigger_keyword** | `outlier` |
| **psm_stage** | `problem_only` |
| **followup_en** | When you detect an outlier in training data, how do you decide whether it is a real edge case or a data quality error? What is your process? |
| **followup_ko** | 학습 데이터에서 이상값을 감지했을 때, 그것이 실제 엣지 케이스인지 데이터 품질 오류인지 어떻게 결정하시나요? 과정을 설명해 주세요. |
| **followup_explanation_ko** | 이상값 처리의 판단 기준을 확인한다. 도메인 전문가 확인, 데이터 원천 추적, 통계적 기준 등을 언급하면 B1 인정이 가능하다. |

| 필드 | FUQ-B1-005-T2-2 |
|---|---|
| **trigger_keyword** | `outlier` |
| **psm_stage** | `problem_solution` |
| **followup_en** | Have you ever removed outliers that turned out to be important edge cases for the model? How did you discover that, and what did you do? |
| **followup_ko** | 제거했던 이상값이 모델에 중요한 엣지 케이스였다는 것을 나중에 알게 된 적이 있나요? 어떻게 발견하셨고 어떻게 대처하셨나요? |
| **followup_explanation_ko** | 이상값 제거의 위험성을 경험적으로 인식하는지 확인한다. 실패 경험과 교훈을 함께 서술하면 B1 완성 단계이자 B2 진입 신호이다. |

---

## B2 질문 꼬리질문

---

### Q-DEV-C01-B2-001 (RAG vs Fine-tuning)

#### trigger: `RAG`

| 필드 | FUQ-B2-001-T1-1 |
|---|---|
| **trigger_keyword** | `RAG` |
| **psm_stage** | `problem_solution` |
| **followup_en** | How did you design the retrieval component specifically — what was your chunking strategy, embedding model choice, and how did you evaluate retrieval quality separately from generation quality? |
| **followup_ko** | 검색 컴포넌트를 구체적으로 어떻게 설계하셨나요? 청킹 전략, 임베딩 모델 선택, 그리고 생성 품질과 별도로 검색 품질을 어떻게 평가하셨는지 설명해 주세요. |
| **followup_explanation_ko** | RAG를 선택하고 결과를 언급한 B2 응답에서 RAG 내부 설계 수준을 확인한다. 청크 크기, recall@k, MRR 등 검색 전용 지표를 언급하면 C1 수준 신호이다. |

| 필드 | FUQ-B2-001-T1-2 |
|---|---|
| **trigger_keyword** | `RAG` |
| **psm_stage** | `complete` |
| **followup_en** | Looking back, was there a moment after deployment when you reconsidered switching from RAG to fine-tuning — or vice versa? What triggered that reconsideration? |
| **followup_ko** | 돌아보면, 배포 후 RAG에서 파인튜닝으로 — 또는 그 반대로 — 전환을 재고한 순간이 있었나요? 무엇이 그 재고를 촉발했나요? |
| **followup_explanation_ko** | 운영 중 발생한 예상치 못한 문제에서 적응적 의사결정을 했는지 확인한다. 운영 현실이 초기 설계 가정을 어떻게 뒤집었는지 설명하면 C1 수준 신호이다. |

#### trigger: `latency` / `cost`

| 필드 | FUQ-B2-001-T2-1 |
|---|---|
| **trigger_keyword** | `latency` / `cost` |
| **psm_stage** | `complete` |
| **followup_en** | What was your actual latency SLA for that service, and how did your chosen approach perform against that target under real production load? |
| **followup_ko** | 해당 서비스의 실제 레이턴시 SLA는 얼마였나요? 실제 프로덕션 부하에서 선택한 방식이 그 목표에 어떻게 부합했나요? |
| **followup_explanation_ko** | 수치 결과를 SLA와 연결해 설명하는 C1 수준 사고를 유도한다. p50/p99 레이턴시 구분, 피크 부하 동작 언급이 있으면 C1 신호이다. |

| 필드 | FUQ-B2-001-T2-2 |
|---|---|
| **trigger_keyword** | `latency` / `cost` |
| **psm_stage** | `problem_solution` |
| **followup_en** | If both latency and cost exceeded expectations after deployment, which would you address first — and what would that fix look like technically? |
| **followup_ko** | 배포 후 레이턴시와 비용이 모두 예상을 초과했다면 어느 것을 먼저 해결하시겠습니까? 기술적으로 그 해결책은 어떤 모습일까요? |
| **followup_explanation_ko** | 우선순위 판단과 기술적 구체성을 동시에 확인한다. "레이턴시는 UX에 직결되므로 먼저"와 같이 논거 있는 선택을 하면 B2~C1 신호이다. |

---

### Q-DEV-C01-B2-002 (Hallucination Mitigation)

#### trigger: `RAG`

| 필드 | FUQ-B2-002-T1-1 |
|---|---|
| **trigger_keyword** | `RAG` |
| **psm_stage** | `complete` |
| **followup_en** | How do you measure RAG retrieval quality independently — what specific metric do you use at the retrieval stage alone, separate from the final answer quality? |
| **followup_ko** | RAG 검색 품질을 독립적으로 어떻게 측정하시나요? 최종 답변 품질과 분리해서, 검색 단계에만 적용하는 구체적인 지표가 있나요? |
| **followup_explanation_ko** | RAG 시스템의 진단 능력을 확인한다. recall@k, MRR, NDCG, faithfulness 등 검색 전용 지표를 언급하면 C1 판별 신호이다. |

| 필드 | FUQ-B2-002-T1-2 |
|---|---|
| **trigger_keyword** | `RAG` |
| **psm_stage** | `problem_solution` |
| **followup_en** | When retrieval returns irrelevant chunks, does your system still generate an answer — or does it have a fallback that prevents fabrication? |
| **followup_ko** | 검색이 관련 없는 청크를 반환할 때, 시스템이 여전히 답변을 생성하나요? 아니면 조작을 방지하는 폴백이 있나요? |
| **followup_explanation_ko** | 검색 실패 시 생성 단계의 동작을 설계한 경험이 있는지 확인한다. "검색 관련성 임계값 + 폴백 메시지" 조합을 언급하면 C1 수준 신호이다. |

#### trigger: `output validation`

| 필드 | FUQ-B2-002-T2-1 |
|---|---|
| **trigger_keyword** | `output validation` |
| **psm_stage** | `complete` |
| **followup_en** | What is the false-positive rate of your output validation — how often does it wrongly reject a correct output, and how do you handle that case? |
| **followup_ko** | 출력 검증의 거짓 양성 비율은 얼마였나요? 올바른 출력을 잘못 거부하는 경우가 얼마나 있었으며, 그 경우를 어떻게 처리하셨나요? |
| **followup_explanation_ko** | 검증 시스템 자체의 오류를 측정하고 관리하는 능력을 확인한다. 거짓 양성과 거짓 음성의 비용을 비교 언급하면 C1 판별 신호이다. |

| 필드 | FUQ-B2-002-T2-2 |
|---|---|
| **trigger_keyword** | `output validation` |
| **psm_stage** | `problem_solution` |
| **followup_en** | Is your output validation layer a static rule set, or does it update over time — and what triggers an update to its rules? |
| **followup_ko** | 출력 검증 레이어는 정적 규칙 집합인가요, 아니면 시간이 지남에 따라 업데이트되나요? 규칙 업데이트를 촉발하는 것은 무엇인가요? |
| **followup_explanation_ko** | 검증 시스템의 유지보수 전략을 확인한다. 신공격 패턴 감지, 사용자 피드백 루프, 정기 감사 등을 언급하면 C1 수준 신호이다. |

---

### Q-DEV-C01-B2-003 (LLM Trends)

#### trigger: `agent` / `agentic workflow`

| 필드 | FUQ-B2-003-T1-1 |
|---|---|
| **trigger_keyword** | `agent` / `agentic workflow` |
| **psm_stage** | `complete` |
| **followup_en** | What specific architectural decision in your system changed because of agentic LLMs — not just what you use them for, but what design pattern became possible or necessary? |
| **followup_ko** | 에이전틱 LLM으로 인해 시스템의 어떤 구체적인 아키텍처 결정이 바뀌었나요? 사용 용도가 아니라, 어떤 설계 패턴이 가능해지거나 필요해졌는지요. |
| **followup_explanation_ko** | 에이전틱 AI를 사용한다는 것과 그것이 아키텍처를 어떻게 변화시켰는지를 구분하는 C1 수준 사고를 유도한다. 오케스트레이션 패턴, 상태 관리, 도구 권한 설계 언급이 있으면 C1 신호이다. |

| 필드 | FUQ-B2-003-T1-2 |
|---|---|
| **trigger_keyword** | `agent` / `agentic workflow` |
| **psm_stage** | `problem_solution` |
| **followup_en** | What failure modes in agentic systems have you encountered or specifically designed against that do not exist in non-agentic LLM use? |
| **followup_ko** | 에이전틱 시스템에서 비에이전틱 LLM 사용에는 없는, 직접 경험하거나 특별히 설계로 방지한 장애 유형은 무엇인가요? |
| **followup_explanation_ko** | 에이전틱 AI의 고유한 위험(무한 루프, 도구 남용, 예측 불가 상태)을 실제로 설계 수준에서 다룬 경험을 확인한다. |

#### trigger: `context window`

| 필드 | FUQ-B2-003-T2-1 |
|---|---|
| **trigger_keyword** | `context window` |
| **psm_stage** | `problem_solution` |
| **followup_en** | How does a longer context window change your approach to document retrieval or prompt design? Can you give a concrete before-and-after example? |
| **followup_ko** | 더 긴 컨텍스트 윈도우는 문서 검색이나 프롬프트 설계 방식을 어떻게 바꾸나요? 구체적인 전후 비교 예시를 들어주시겠어요? |
| **followup_explanation_ko** | 컨텍스트 윈도우 확장을 실제 설계 결정과 연결하는 능력을 확인한다. "RAG 청크 수 증가" 또는 "멀티턴 대화 유지 전략 변경"을 언급하면 B2~C1 신호이다. |

| 필드 | FUQ-B2-003-T2-2 |
|---|---|
| **trigger_keyword** | `context window` |
| **psm_stage** | `complete` |
| **followup_en** | Despite larger context windows being available, are there cases where you still prefer RAG over putting everything in context? What drives that decision? |
| **followup_ko** | 더 큰 컨텍스트 윈도우를 사용할 수 있음에도 불구하고, 모든 것을 컨텍스트에 넣는 대신 여전히 RAG를 선호하는 경우가 있나요? 어떤 이유가 그 결정을 이끄나요? |
| **followup_explanation_ko** | "더 큰 컨텍스트 = 더 좋음"이라는 단순 사고를 넘어, 비용·레이턴시·검색 정밀도를 고려한 설계 판단력을 확인한다. |

---

### Q-DEV-C01-B2-004 (Multimodal AI)

#### trigger: `CLIP` / `vision`

| 필드 | FUQ-B2-004-T1-1 |
|---|---|
| **trigger_keyword** | `CLIP` / `vision` |
| **psm_stage** | `problem_solution` |
| **followup_en** | When you used a vision-language model, how did you evaluate whether the image understanding was accurate enough — automated metrics or human review? |
| **followup_ko** | 비전-언어 모델을 사용했을 때, 이미지 이해가 충분히 정확한지 어떻게 평가하셨나요? 자동화된 지표인가요, 사람의 검토인가요? |
| **followup_explanation_ko** | 멀티모달 모델 평가 방법의 구체성을 확인한다. 자동·인간 평가의 조합과 각각의 역할을 설명하면 B2~C1 판별 신호이다. |

| 필드 | FUQ-B2-004-T1-2 |
|---|---|
| **trigger_keyword** | `CLIP` / `vision` |
| **psm_stage** | `complete` |
| **followup_en** | If your vision-language model performed well on training images but degraded on real-world images, what would you check first to diagnose the problem? |
| **followup_ko** | 비전-언어 모델이 학습 이미지에서는 잘 작동했지만 실제 환경 이미지에서는 성능이 저하됐다면, 문제를 진단하기 위해 가장 먼저 무엇을 확인하시겠습니까? |
| **followup_explanation_ko** | 분포 이동(distribution shift) 진단 능력을 확인한다. 이미지 품질, 조명 조건, 도메인 갭을 체계적으로 분석하는 접근을 언급하면 C1 수준 신호이다. |

#### trigger: `alignment`

| 필드 | FUQ-B2-004-T2-1 |
|---|---|
| **trigger_keyword** | `alignment` |
| **psm_stage** | `problem_only` |
| **followup_en** | What exactly was misaligned — was it the image representation, the text representation, a domain mismatch, or something else? How did you diagnose that? |
| **followup_ko** | 정확히 무엇이 정렬되지 않았나요? 이미지 표현, 텍스트 표현, 도메인 불일치 중 어느 것이었나요? 어떻게 진단하셨나요? |
| **followup_explanation_ko** | "정렬이 안 됐다"는 막연한 언급에서 정확한 원인을 끌어낸다. 원인을 계층적으로 진단하는 능력이 있으면 B2 신호이다. |

| 필드 | FUQ-B2-004-T2-2 |
|---|---|
| **trigger_keyword** | `alignment` |
| **psm_stage** | `problem_solution` |
| **followup_en** | How did you measure the degree of alignment between modalities, and what threshold told you that alignment was good enough to move to production? |
| **followup_ko** | 모달리티 간 정렬 수준을 어떻게 측정하셨나요? 어떤 임계값이 정렬이 프로덕션으로 이동할 만큼 충분하다는 것을 알려줬나요? |
| **followup_explanation_ko** | 정렬 품질의 정량적 기준 설정 능력을 확인한다. 코사인 유사도 분포, 크로스모달 검색 정밀도 등을 언급하면 C1 수준 신호이다. |

---

### Q-DEV-C01-B2-005 (Model Evaluation Metrics)

#### trigger: `LLM judge`

| 필드 | FUQ-B2-005-T1-1 |
|---|---|
| **trigger_keyword** | `LLM judge` |
| **psm_stage** | `complete` |
| **followup_en** | How do you calibrate your LLM-as-judge to ensure it stays consistent — and what do you do when the judge model is upgraded and its ratings shift? |
| **followup_ko** | LLM-as-judge의 일관성을 보장하기 위해 어떻게 보정하시나요? 판정 모델이 업그레이드되어 점수가 달라질 때 어떻게 하시나요? |
| **followup_explanation_ko** | LLM 판정 시스템의 안정성 관리를 확인한다. 앵커 샘플 고정, 인간 기준 재보정, 버전 고정 전략을 언급하면 C1 수준 신호이다. |

| 필드 | FUQ-B2-005-T1-2 |
|---|---|
| **trigger_keyword** | `LLM judge` |
| **psm_stage** | `problem_solution` |
| **followup_en** | What dimensions does your LLM judge evaluate — and when human annotators disagree with the LLM judge, whose rating do you trust, and why? |
| **followup_ko** | LLM 판정자가 평가하는 차원은 무엇인가요? 인간 주석자와 LLM 판정자가 의견이 다를 때, 누구의 점수를 신뢰하며 그 이유는 무엇인가요? |
| **followup_explanation_ko** | LLM judge와 인간 평가의 역할 분리와 신뢰 체계를 설계한 경험을 확인한다. "사실성은 인간, 유창성은 LLM" 같은 차원별 분리 언급이 있으면 C1 신호이다. |

#### trigger: `human eval`

| 필드 | FUQ-B2-005-T2-1 |
|---|---|
| **trigger_keyword** | `human eval` |
| **psm_stage** | `problem_solution` |
| **followup_en** | How do you sample responses for human evaluation — randomly, adversarially, or based on automated signals? What did human review discover that automated metrics missed? |
| **followup_ko** | 인간 평가를 위한 응답을 어떻게 샘플링하시나요? 무작위, 적대적, 또는 자동화 신호 기반 중 어느 방식인가요? 인간 검토에서 자동 지표가 놓친 것은 무엇이었나요? |
| **followup_explanation_ko** | 인간 평가의 샘플링 전략과 자동 지표의 한계를 실제로 다룬 경험을 확인한다. 체계적 샘플링 방법을 언급하면 C1 수준 신호이다. |

| 필드 | FUQ-B2-005-T2-2 |
|---|---|
| **trigger_keyword** | `human eval` |
| **psm_stage** | `complete` |
| **followup_en** | When human evaluators disagree on a rating, how do you resolve that — majority vote, adjudication, or something else — and how does inter-annotator agreement factor into your confidence in the evaluation? |
| **followup_ko** | 인간 평가자들이 점수에 동의하지 않을 때 어떻게 해결하시나요? 다수결, 중재, 또는 다른 방법인가요? 평가자 간 일치도(inter-annotator agreement)가 평가에 대한 신뢰도에 어떻게 영향을 미치나요? |
| **followup_explanation_ko** | 주관적 평가의 신뢰성 관리 시스템을 설계한 경험을 확인한다. Cohen's kappa, Fleiss' kappa 등 구체적 지표를 언급하면 C1 판별 신호이다. |

---

## C1 질문 꼬리질문

---

### Q-DEV-C01-C1-001 (LLM Trends — Build vs Foundation Model)

#### trigger: `vendor lock-in`

| 필드 | FUQ-C1-001-T1-1 |
|---|---|
| **trigger_keyword** | `vendor lock-in` |
| **psm_stage** | `complete` |
| **followup_en** | Beyond switching costs, what operational risks does vendor lock-in create in a regulated enterprise — and how would you design an abstraction layer to preserve optionality? |
| **followup_ko** | 전환 비용 외에, 규제된 기업 환경에서 벤더 종속이 만들어내는 운영 위험은 무엇인가요? 선택지를 보존하기 위한 추상화 레이어를 어떻게 설계하시겠습니까? |
| **followup_explanation_ko** | C1 응답에서 규제 맥락과 추상화 설계를 추가로 탐색한다. "AI 게이트웨이 레이어", "모델 독립적 인터페이스", "멀티벤더 전략"을 언급하면 C1 상위 신호이다. |

| 필드 | FUQ-C1-001-T1-2 |
|---|---|
| **trigger_keyword** | `vendor lock-in` |
| **psm_stage** | `problem_solution` |
| **followup_en** | If the enterprise had already committed to one foundation model vendor, how would you structure the architecture to preserve the ability to switch without a full rebuild? |
| **followup_ko** | 기업이 이미 하나의 파운데이션 모델 벤더에 커밋했다면, 전면 재구축 없이 전환 가능성을 유지하는 아키텍처를 어떻게 구성하시겠습니까? |
| **followup_explanation_ko** | 제약 조건 하에서의 아키텍처 결정 능력을 확인한다. 추상화 인터페이스, 모델 라우터 패턴, 프롬프트 표준화를 언급하면 C1 신호이다. |

#### trigger: `data residency`

| 필드 | FUQ-C1-001-T2-1 |
|---|---|
| **trigger_keyword** | `data residency` |
| **psm_stage** | `complete` |
| **followup_en** | How does data residency regulation specifically change which components of an LLM system must be on-premise versus cloud-hosted? |
| **followup_ko** | 데이터 거주권 규제는 LLM 시스템의 어떤 컴포넌트를 온프레미스에 두어야 하고 어떤 것을 클라우드에 두어도 되는지를 어떻게 구체적으로 바꾸나요? |
| **followup_explanation_ko** | 규제 요건을 아키텍처 설계와 연결하는 C1 수준 사고를 확인한다. 데이터 처리 위치, 모델 호스팅 위치, 로그 정책을 레이어별로 설명하면 C1 상위 신호이다. |

| 필드 | FUQ-C1-001-T2-2 |
|---|---|
| **trigger_keyword** | `data residency` |
| **psm_stage** | `problem_solution` |
| **followup_en** | In a hybrid on-premise and cloud architecture, how do you technically ensure regulated data never reaches an external API — what is the enforcement mechanism? |
| **followup_ko** | 온프레미스와 클라우드가 혼합된 아키텍처에서, 규제 대상 데이터가 외부 API에 절대 도달하지 않도록 기술적으로 어떻게 보장하나요? 시행 메커니즘은 무엇인가요? |
| **followup_explanation_ko** | 데이터 보안 시행을 소프트웨어 아키텍처로 구현한 경험을 확인한다. 데이터 분류, 라우팅 정책, 감사 로그 언급이 있으면 C1 신호이다. |

---

### Q-DEV-C01-C1-002 (Hallucination — Multi-layer Reliability)

#### trigger: `guardrails`

| 필드 | FUQ-C1-002-T1-1 |
|---|---|
| **trigger_keyword** | `guardrails` |
| **psm_stage** | `complete` |
| **followup_en** | What does your input guardrail specifically check for — prompt injection, off-topic requests, PII — and how do you update it when new attack patterns emerge? |
| **followup_ko** | 입력 가드레일이 구체적으로 무엇을 확인하나요? 프롬프트 인젝션, 주제 이탈 요청, PII 중 무엇인가요? 새로운 공격 패턴이 등장할 때 어떻게 업데이트하시나요? |
| **followup_explanation_ko** | 가드레일의 구체적 설계와 진화적 유지보수 전략을 확인한다. 정적 규칙 + 동적 업데이트 조합을 설명하면 C1 상위 신호이다. |

| 필드 | FUQ-C1-002-T1-2 |
|---|---|
| **trigger_keyword** | `guardrails` |
| **psm_stage** | `problem_solution` |
| **followup_en** | When an input guardrail blocks a legitimate user request — a false positive — how do you detect that pattern and prevent it from degrading user experience? |
| **followup_ko** | 입력 가드레일이 정당한 사용자 요청을 차단하는 거짓 양성이 발생할 때, 그 패턴을 어떻게 감지하고 사용자 경험 저하를 어떻게 방지하시나요? |
| **followup_explanation_ko** | 보안과 사용성 사이의 트레이드오프를 운영적으로 관리하는 능력을 확인한다. 거짓 양성 모니터링, 규칙 조정 프로세스를 언급하면 C1 신호이다. |

#### trigger: `graceful degradation` / `fallback`

| 필드 | FUQ-C1-002-T2-1 |
|---|---|
| **trigger_keyword** | `graceful degradation` / `fallback` |
| **psm_stage** | `complete` |
| **followup_en** | Can you describe your fallback chain in detail — when the primary LLM path fails, what are the next steps in sequence, and what is the recovery time target? |
| **followup_ko** | 폴백 체인을 자세히 설명해 주시겠어요? 기본 LLM 경로가 실패할 때 다음 단계는 순서대로 무엇이며, 복구 시간 목표는 얼마인가요? |
| **followup_explanation_ko** | 폴백 체인의 구체적 설계와 RTO(Recovery Time Objective)를 연결하는 C1 수준 운영 사고를 확인한다. |

| 필드 | FUQ-C1-002-T2-2 |
|---|---|
| **trigger_keyword** | `graceful degradation` / `fallback` |
| **psm_stage** | `problem_solution` |
| **followup_en** | In a real-time user-facing system, how do you communicate a degraded-mode event to users without revealing system internals or eroding trust? |
| **followup_ko** | 실시간 사용자 대면 시스템에서 시스템 내부를 노출하거나 신뢰를 손상시키지 않으면서 저하 모드 이벤트를 사용자에게 어떻게 전달하시나요? |
| **followup_explanation_ko** | 시스템 장애를 UX 관점에서 설계하는 능력을 확인한다. 에러 메시지 설계, 투명성과 신뢰 사이의 균형을 언급하면 C1 신호이다. |

---

### Q-DEV-C01-C1-003 (RAG + Fine-tuning Hybrid)

#### trigger: `hybrid`

| 필드 | FUQ-C1-003-T1-1 |
|---|---|
| **trigger_keyword** | `hybrid` |
| **psm_stage** | `complete` |
| **followup_en** | In a hybrid RAG + fine-tuned architecture, what principle guides which knowledge lives in the model weights versus the retrieval index? |
| **followup_ko** | RAG와 파인튜닝을 결합한 하이브리드 아키텍처에서, 어떤 지식이 모델 가중치에 있어야 하고 어떤 것이 검색 인덱스에 있어야 하는지를 결정하는 원칙은 무엇인가요? |
| **followup_explanation_ko** | 하이브리드 시스템에서 지식 배치 원칙을 설계한 C1 수준 사고를 확인한다. "업데이트 빈도", "추론 스타일 vs 사실 정보" 구분을 언급하면 C1 상위 신호이다. |

| 필드 | FUQ-C1-003-T1-2 |
|---|---|
| **trigger_keyword** | `hybrid` |
| **psm_stage** | `problem_solution` |
| **followup_en** | When the fine-tuned model's internal knowledge conflicts with what retrieval returns, how does your system resolve that contradiction in the output? |
| **followup_ko** | 파인튜닝 모델의 내부 지식이 검색 결과와 충돌할 때, 시스템은 출력에서 그 모순을 어떻게 해결하나요? |
| **followup_explanation_ko** | 하이브리드 시스템의 가장 어려운 설계 문제를 다룬 경험이 있는지 확인한다. 출처 우선순위, 충돌 감지, 불확실성 표시 전략을 언급하면 C1 신호이다. |

#### trigger: `fine-tuning cadence` / `maintenance`

| 필드 | FUQ-C1-003-T2-1 |
|---|---|
| **trigger_keyword** | `fine-tuning cadence` / `maintenance` |
| **psm_stage** | `complete` |
| **followup_en** | How do you detect that a fine-tuned model needs retraining — is it triggered by performance metrics, distribution drift, or a fixed schedule? What is your monitoring setup? |
| **followup_ko** | 파인튜닝 모델이 재학습이 필요하다는 것을 어떻게 감지하시나요? 성능 지표, 분포 변화, 고정 스케줄 중 무엇이 트리거인가요? 모니터링 설정은 어떻게 되어 있나요? |
| **followup_explanation_ko** | 모델 수명 주기 관리 능력을 확인한다. 드리프트 감지, 성능 임계값, 데이터 파이프라인 연동을 함께 언급하면 C1 상위 신호이다. |

| 필드 | FUQ-C1-003-T2-2 |
|---|---|
| **trigger_keyword** | `fine-tuning cadence` / `maintenance` |
| **psm_stage** | `problem_solution` |
| **followup_en** | If the fine-tuned model's performance degraded between scheduled retraining cycles, what interim measures would you take to maintain service quality? |
| **followup_ko** | 예정된 재학습 주기 사이에 파인튜닝 모델 성능이 저하됐다면, 서비스 품질을 유지하기 위해 어떤 임시 조치를 취하시겠습니까? |
| **followup_explanation_ko** | 계획되지 않은 성능 저하에 대한 즉각적 대응 능력을 확인한다. 프롬프트 보완, RAG 검색 범위 확대, 모델 롤백 등의 임시 전략을 언급하면 C1 신호이다. |

---

### Q-DEV-C01-C1-004 (Multimodal AI — Production Scale)

#### trigger: `multimodal embedding` / `vector store`

| 필드 | FUQ-C1-004-T1-1 |
|---|---|
| **trigger_keyword** | `multimodal embedding` / `vector store` |
| **psm_stage** | `complete` |
| **followup_en** | How do you ensure that text and image embeddings occupy a compatible semantic space for meaningful cross-modal retrieval — what model or alignment technique do you use? |
| **followup_ko** | 텍스트와 이미지 임베딩이 의미 있는 크로스모달 검색을 위해 호환 가능한 의미 공간을 차지하도록 어떻게 보장하시나요? 어떤 모델이나 정렬 기법을 사용하시나요? |
| **followup_explanation_ko** | 크로스모달 임베딩 공간 설계의 기술적 세부사항을 확인한다. CLIP, ImageBind, 또는 별도 정렬 학습 언급이 있으면 C1 상위 신호이다. |

| 필드 | FUQ-C1-004-T1-2 |
|---|---|
| **trigger_keyword** | `multimodal embedding` / `vector store` |
| **psm_stage** | `problem_solution` |
| **followup_en** | When a text query retrieves the wrong image because of embedding space misalignment, how do you diagnose whether the problem is in the query embedding, image embedding, or similarity metric? |
| **followup_ko** | 임베딩 공간 불일치로 텍스트 쿼리가 잘못된 이미지를 검색할 때, 문제가 쿼리 임베딩, 이미지 임베딩, 유사도 메트릭 중 어디에 있는지 어떻게 진단하시나요? |
| **followup_explanation_ko** | 멀티모달 검색 실패의 원인 진단 능력을 확인한다. 계층적 실험 설계(각 컴포넌트 격리 테스트)를 설명하면 C1 신호이다. |

#### trigger: `latency budget` / `chunking`

| 필드 | FUQ-C1-004-T2-1 |
|---|---|
| **trigger_keyword** | `latency budget` / `chunking` |
| **psm_stage** | `complete` |
| **followup_en** | With multiple modalities contributing to overall latency, how do you allocate your latency budget across retrieval, embedding, and generation — and what is your optimization priority order? |
| **followup_ko** | 여러 모달리티가 전체 레이턴시에 기여할 때, 검색·임베딩·생성 단계에 레이턴시 예산을 어떻게 배분하시나요? 최적화 우선순위는 무엇인가요? |
| **followup_explanation_ko** | 레이턴시 예산을 시스템 전체 관점에서 관리하는 C1 수준 설계 사고를 확인한다. 프로파일링 기반 병목 식별 접근을 언급하면 C1 상위 신호이다. |

| 필드 | FUQ-C1-004-T2-2 |
|---|---|
| **trigger_keyword** | `latency budget` / `chunking` |
| **psm_stage** | `problem_solution` |
| **followup_en** | When the system exceeds its latency SLA under peak load, what is the first optimization you apply — and which optimization do you deliberately avoid because it degrades output quality too much? |
| **followup_ko** | 피크 부하에서 시스템이 레이턴시 SLA를 초과할 때, 처음 적용하는 최적화는 무엇인가요? 반대로, 품질을 너무 많이 저하시키기 때문에 의도적으로 피하는 최적화는 무엇인가요? |
| **followup_explanation_ko** | 레이턴시 최적화와 품질 사이의 트레이드오프를 운영 경험으로 학습한 판단력을 확인한다. "무엇을 하지 않는가"의 이유 설명이 있으면 C1 신호이다. |

---

### Q-DEV-C01-C1-005 (Model Evaluation — Ambiguous Ground Truth)

#### trigger: `inter-annotator agreement`

| 필드 | FUQ-C1-005-T1-1 |
|---|---|
| **trigger_keyword** | `inter-annotator agreement` |
| **psm_stage** | `complete` |
| **followup_en** | What inter-annotator agreement score do you consider acceptable for a subjective NLP evaluation task — and how did you arrive at that specific threshold? |
| **followup_ko** | 주관적인 NLP 평가 작업에서 수용 가능한 평가자 간 일치도 점수는 얼마라고 생각하시나요? 그 특정 임계값에 어떻게 도달하셨나요? |
| **followup_explanation_ko** | IAA 임계값 설정의 근거를 확인한다. Cohen's kappa 0.6 이상, Fleiss' kappa 등 구체적 기준과 그 출처를 언급하면 C1 상위 신호이다. |

| 필드 | FUQ-C1-005-T1-2 |
|---|---|
| **trigger_keyword** | `inter-annotator agreement` |
| **psm_stage** | `problem_solution` |
| **followup_en** | When annotators persistently disagree on a category of examples, how do you handle those cases — exclude them, adjudicate them, or create a separate evaluation tier for ambiguous cases? |
| **followup_ko** | 주석자들이 특정 유형의 예시에서 지속적으로 의견이 다를 때, 그 사례들을 어떻게 처리하시나요? 제외, 중재, 또는 모호한 사례를 위한 별도 평가 계층 생성 중 무엇인가요? |
| **followup_explanation_ko** | 평가 시스템의 견고성을 어떻게 설계하는지 확인한다. 구조적 처리 방법 + 그 선택의 이유를 함께 설명하면 C1 신호이다. |

#### trigger: `calibration` / `LLM judge`

| 필드 | FUQ-C1-005-T2-1 |
|---|---|
| **trigger_keyword** | `calibration` / `LLM judge` |
| **psm_stage** | `complete` |
| **followup_en** | How do you detect that your LLM judge has drifted — meaning it now rates responses differently from how it rated them six months ago — and what is your recalibration process? |
| **followup_ko** | LLM 판정자가 드리프트됐다는 것 — 즉 6개월 전과 다르게 응답을 평가하게 됐다는 것 — 을 어떻게 감지하시나요? 재보정 프로세스는 무엇인가요? |
| **followup_explanation_ko** | 평가 시스템 자체의 드리프트를 모니터링하는 메타평가 능력을 확인한다. 앵커 셋, 히스토리 비교, 인간 기준 재검증을 언급하면 C1 상위 신호이다. |

| 필드 | FUQ-C1-005-T2-2 |
|---|---|
| **trigger_keyword** | `calibration` / `LLM judge` |
| **psm_stage** | `problem_solution` |
| **followup_en** | If your LLM judge gives systematically different ratings after a model upgrade, how do you decide whether to recalibrate the judge or revert to the previous judge version? |
| **followup_ko** | LLM 판정자가 모델 업그레이드 후 체계적으로 다른 평가를 줄 때, 판정자를 재보정할지 이전 판정자 버전으로 되돌릴지 어떻게 결정하시나요? |
| **followup_explanation_ko** | 판정 시스템 버전 관리와 롤백 기준 설계 능력을 확인한다. 인간 기준과의 비교, 재현성 검증을 판단 기준으로 사용하면 C1 신호이다. |

#### trigger: `evaluation drift`

| 필드 | FUQ-C1-005-T3-1 |
|---|---|
| **trigger_keyword** | `evaluation drift` |
| **psm_stage** | `complete` |
| **followup_en** | How do you detect evaluation drift — where your benchmark no longer reflects real-world quality — before it causes you to ship a regression you did not catch? |
| **followup_ko** | 벤치마크가 더 이상 실제 품질을 반영하지 않아 잡지 못한 회귀가 배포되기 전에, 평가 드리프트를 어떻게 감지하시나요? |
| **followup_explanation_ko** | 평가 체계 자체의 유효성 감시를 설계한 C1 수준 메타평가 사고를 확인한다. 실사용자 피드백과 벤치마크의 상관관계 모니터링을 언급하면 C1 상위 신호이다. |

| 필드 | FUQ-C1-005-T3-2 |
|---|---|
| **trigger_keyword** | `evaluation drift` |
| **psm_stage** | `problem_solution` |
| **followup_en** | What is your process for retiring or updating a benchmark when it becomes too easy for your models — and how do you ensure continuity in performance tracking history? |
| **followup_ko** | 벤치마크가 모델에게 너무 쉬워졌을 때 이를 폐기하거나 업데이트하는 프로세스는 무엇인가요? 성능 추적 이력의 연속성은 어떻게 보장하시나요? |
| **followup_explanation_ko** | 평가 체계의 장기적 진화 관리 능력을 확인한다. 새 벤치마크로의 마이그레이션 전략과 히스토리 정규화 방법을 언급하면 C1 신호이다. |
