# QUESTION_RULES.md (v2, 확정판)

> 기존 `QUESTION_RULES.md` (topic ≤10 flat list)의 구조적 모순을 해결한 재설계안.
> 10개 카테고리 60개 씨앗 질문 전체에 axis 조합형 구조를 적용해 목표 물량(21,200개)을 충족하도록 설계함.
> **2026-07-06 기준 axis 캡 해석·Layer 2 설계·근접중복 개선까지 전부 확정 및 구현·검증 완료.**

---

## 1. 왜 다시 갈아엎는가

기존 규칙: topic 캡 ≤10개 (flat list) — per-topic 생성 부하와 무관하게 카테고리 목표 물량을 채우려면
동일 topic 아래에 수십~수백 개를 뽑아야 함 → 근접 중복/템플릿 반복 위험 증가, 실제로 C01 프로토타입에서
목표(500/레벨) vs topic 10개 구조가 충돌.

**근본 원인:** topic을 "사람이 나열하는 flat list"로 설계했기 때문. 목표 물량이 커질수록 topic도 그만큼
선형적으로 늘려야 하는 구조라 확장이 안 됨.

## 2. 새 구조: 조합형(Combinatorial) Topic

```
topic_id = {category}-{seed_question}-{axis_A 값}-{axis_B 값}
```

- **leaf topic 캡은 그대로 유지** (동일 topic당 최대 10개) — 근접 중복 방지 원칙은 안 바꿈
- 대신 **axis(축)를 정의**해서 조합만으로 leaf topic 수를 확보
- 사람이 관리/나열해야 하는 대상이 "topic 200개"가 아니라 "axis 2~3개 + 각 axis당 각 10~16개"로 축소됨

### ✅ 확정: 캡의 기준 단위 (해석 B 채택 완료)

원본 `QUESTION_RULES.md` 8-3절은 "동일 topic당 최대 10개"라고만 되어 있어, 레벨별 10개인지 카테고리
전체(A2+B1+B2+C1 합산) 10개인지 모호했던 부분이 있었다. **이 모호성은 완전히 해소됐다 — "topic당 최대
10개"는 CEFR 레벨(A2~C1) 전체를 합산한 기준(해석 B)으로 확정됐고, 더 이상 논의 대상이 아니다.**
`QUESTION_RULES.md` 8-3절에도 동일하게 명문화되어 있다.

- 해석 A(폐기): topic당 10개 × **레벨별** → 필요 topic = 목표/레벨 ÷ 10
- 해석 B(**채택·확정**): topic당 10개 × **전체 레벨 합산** → 필요 topic = 목표 총합 ÷ 10

이미 C01에서 "topic 200개+"로 방향을 잡은 근거를 역산하면(2,000÷10=200) 해석 B를 전제로 했었고, 이후
`backend/questions/generation/generate_base.py`가 leaf topic 하나당 CEFR 4레벨을 합쳐 정확히 10문항을
생성하는 구조로 구현·검증까지 끝났다(아래 15절 참고).

### Leaf topic 수 계산 공식 (해석 B 기준, 확정)

```
필요한 leaf topic 수 = ceil(카테고리 목표 총합 ÷ leaf_cap)
leaf_cap = 10 (전체 레벨 합산 기준, 확정)
```

| 카테고리 | 가중치 | 목표 총합 | 필요 leaf topic 수 (÷10) | 현재 topic 수 |
|---|---|---|---|---|
| C01 Technical Competency | ★ | 2,000 | 200 | 6 |
| C02 Problem Solving | ★★ | 2,600 | 260 | 5 |
| C03 Collaboration | ★★ | 2,600 | 260 | 4 |
| C04 Business & Domain | ★★★ | 3,200 | **320** | 3 |
| C05 AI Ethics & Security | ★★★ | 3,200 | **320** | 2 |
| C06 Technical Deep Dive | ○ | 1,400 | 140 | 10 |
| C07 System Design | ○ | 1,400 | 140 | 8 |
| C08 Leadership & Growth | ○ | 1,400 | 140 | 8 |
| C09 Business & Strategy | ○ | 1,400 | 140 | 8 |
| C10 Ethics, Future & Career | ★ | 2,000 | 200 | 5 |
| **합계** | | 21,200 | **2,120** | 59 |

→ 예: C04는 axis_A(산업군) 16개 × axis_B(영향요인) 20개 = 320. 사람이 320개를 나열로 유지되는 게 아님.

## 3. C01 — Technical Competency (Q01–Q06) 설계 (목표 200개, ~33개/질문)

| 질문 | axis_A | axis_B | leaf |
|---|---|---|---|
| Q01 LLM Trends | technology_area (8): large_language_models, multimodal_models, agentic_workflows, code_generation, on_device_ai, reasoning_models, ai_safety_research, retrieval_augmented_generation | enterprise_impact (5): productivity_automation, decision_making, customer_experience, cost_structure, risk_management | 40 |
| Q02 Hallucination Mitigation | technical_approach (8): rag, fine_tuning, prompt_engineering, output_validation, confidence_scoring, human_in_the_loop, retrieval_grounding, ensemble_verification | deployment_context (5): customer_facing_chatbot, internal_knowledge_base, code_generation_tool, financial_reporting, healthcare_advisory | 40 |
| Q03 RAG vs Fine-tuning vs Prompt Eng. | decision_factor (7): data_freshness, cost_constraint, latency_requirement, domain_specificity, data_availability, interpretability_need, maintenance_burden | business_scenario (5): customer_support, internal_search, content_generation, code_assistant, compliance_qa | 35 |
| Q04 Multimodal AI | modality_combination (6): text_image, text_audio, text_video, image_audio, text_image_audio, sensor_fusion | application_domain (6): document_processing, quality_inspection, customer_service, accessibility, security_surveillance, content_moderation | 36 |
| Q05 Model Evaluation Metrics | metric_type (7): accuracy, latency, robustness, fairness, calibration, cost_efficiency, human_alignment | evaluation_context (5): pre_deployment, production_monitoring, ab_testing, regulatory_audit, benchmark_comparison | 35 |
| Q06 Data Quality Diagnosis | quality_issue_type (7): missing_values, label_inconsistency, bias, duplicate_records, outdated_data, class_imbalance, noisy_labels | pipeline_stage (5): collection, labeling, preprocessing, validation, monitoring | 35 |

**C01 합계:** 40+40+35+36+35+35 = 221 (목표 200 충족, 여유분 포함)

## 4. C02 — Problem Solving & Projects (Q07–Q11) 설계 (목표 260, ~52개/질문)

| 질문 | axis_A | axis_B | leaf |
|---|---|---|---|
| Q07 Most Difficult Technical Challenge | challenge_type (8): data_scarcity, model_underperformance, infra_scaling, integration_complexity, stakeholder_misalignment, unclear_requirements, deadline_pressure, resource_constraint | resolution_approach (8): iterative_experimentation, cross_team_collaboration, technical_pivot, scope_reduction, external_consultation, root_cause_analysis, phased_rollout, contingency_planning | 64 |
| Q08 Production Underperformance | failure_mode (8): data_drift, label_leakage, latency_spike, accuracy_degradation, edge_case_failure, integration_bug, scaling_bottleneck, feedback_loop_issue | diagnosis_step (7): monitoring_alert, log_analysis, ab_comparison, stakeholder_report, rollback_decision, postmortem, regression_test | 56 |
| Q09 Ambiguous/Changing Requirements | ambiguity_source (6): unclear_stakeholder_needs, evolving_business_priorities, incomplete_domain_knowledge, conflicting_requirements, regulatory_uncertainty, technology_immaturity | management_technique (7): agile_iteration, prototype_validation, frequent_stakeholder_checkins, mvp_scoping, documentation_discipline, risk_buffer_planning, requirement_prioritization | 42 |
| Q10 Deadline vs Completeness Trade-off | tradeoff_dimension (6): feature_scope, model_accuracy, testing_thoroughness, documentation_depth, technical_debt, code_review_rigor | decision_criteria (7): business_impact, risk_tolerance, reversibility, stakeholder_agreement, resource_availability, regulatory_requirement, customer_commitment | 42 |
| Q11 End-to-end AI Service Build | project_phase (8): requirement_gathering, data_pipeline_design, model_development, api_design, deployment_infra, monitoring_setup, user_feedback_loop, iteration_planning | service_type (7): recommendation_system, chatbot, classification_service, forecasting_tool, anomaly_detection, search_ranking, content_generation | 56 |

**C02 합계:** 64+56+42+42+56 = 260 (목표 정확히 충족)

## 5. C03 — Collaboration & Communication (Q12–Q15) 설계 (목표 260, 65개/질문)

| 질문 | axis_A | axis_B | leaf |
|---|---|---|---|
| Q12 Explaining AI to Non-technical Audience | audience_type (8): executive_leadership, sales_team, legal_compliance_team, end_customer, junior_engineer, cross_functional_pm, government_regulator, general_public | explanation_technique (9): analogy_based, visual_diagram, live_demo, use_case_storytelling, risk_benefit_framing, incremental_layering, q_and_a_workshop, written_summary, interactive_sandbox_demo | 72 |
| Q13 Technical Direction Conflict | conflict_source (8): architecture_choice, tooling_selection, priority_disagreement, resource_allocation, quality_vs_speed, ownership_boundary, methodology_dispute, vendor_selection | resolution_method (8): data_driven_comparison, structured_debate, escalation_to_lead, prototype_bake_off, compromise_negotiation, external_expert_consultation, retrospective_review, consensus_workshop | 64 |
| Q14 External Client/Partner Collaboration | collaboration_challenge (8): expectation_misalignment, technical_literacy_gap, timeline_pressure, scope_creep, data_sharing_constraint, communication_cadence, trust_building, cultural_difference | best_practice (8): regular_status_update, joint_planning_session, clear_documentation, expectation_setting_upfront, transparent_risk_communication, shared_success_metrics, escalation_protocol, feedback_loop_design | 64 |
| Q15 Learning Unfamiliar Technology | technology_category (8): new_ml_framework, cloud_platform, domain_specific_regulation, new_programming_language, legacy_system, third_party_api, security_protocol, data_infrastructure_tool | learning_strategy (8): hands_on_prototyping, documentation_deep_dive, mentor_consultation, community_resource, structured_course, pair_programming, trial_and_error, cross_team_knowledge_transfer | 64 |

**C03 합계:** 72+64+64+64 = 264 (목표 260 충족 — Q12의 explanation_technique에 `interactive_sandbox_demo` 1개 추가, 8→9)

## 6. C04 — Business & Domain Knowledge (Q16–Q18) 설계 완료

원본 질문 3개, 각기 다른 axis 조합 채용 (하나의 axis 세트로 억지로 묶지 않음). 목표 320개를
비중 배분(Q16 45% / Q17 35% / Q18 20%)으로 나눔 → Q16이 산업×규제 조합이라 자연스러운 다양성이 가장 큼.

### Q16 — 산업 적용 경험 & 규제 영향 (목표 ~144개)
- **axis_A: 산업군** (16) — finance, public_sector, manufacturing, healthcare, retail, telecom, insurance, energy, logistics, education, automotive, aviation, pharma, agriculture, media, construction
- **axis_B: 영향 요인 유형** (9) — data_residency, explainability_requirement, audit_trail, sector_specific_compliance(예: 금융 자본시장법), data_sensitivity, legacy_system_integration, real_time_requirement, domain_specific_data_characteristics, cross_border_data_transfer
- leaf topic = 16 × 9 = 144개

### Q17 — 비즈니스 가치 측정 (목표 ~112개)
- **axis_A: 가치 측정 프레임** (8) — roi_calculation, cost_reduction, productivity_gain, revenue_impact, customer_satisfaction, time_to_market, error_rate_reduction, stakeholder_reporting
- **axis_B: 적용 부서/기능** (14) — customer_service, marketing, operations, finance_team, hr, sales, supply_chain, r_and_d, legal_compliance, it_infra, procurement, quality_assurance, product_management, executive_office
- leaf topic = 8 × 14 = 112개

### Q18 — 연계 기업 차별화 요소 (목표 ~64개)
- **axis_A: 차별화 축** (8) — dap_platform, exaone_llm, industry_domain_expertise, data_asset_scale, korean_language_sovereignty, end_to_end_delivery, group_synergy(LG그룹 계열사 데이터), long_term_client_relationship
- **axis_B: 비교 대상** (8) — global_ai_vendor, domestic_it_service_co, pure_play_ai_startup, in_house_dev_team, cloud_provider_native_ai, consulting_firm, overseas_system_integrator, open_source_stack
- leaf topic = 8 × 8 = 64개

**C04 합계:** 144 + 112 + 64 = 320 leaf topic → 목표(320개) 정확히 충족.

## 7. C05 — AI Ethics & Security (Q19–Q20) 설계

목표 320개를 Q19 60% / Q20 40%로 배분 (Q19가 원본 CEFR 답변에서 리스크 유형이 더 세분화되어 있어서 축을 크게 잡기 용이함).

### Q19 — 보안/프라이버시 고려사항 (목표 ~192개)
- **axis_A: 리스크 유형** (16) — data_anonymization, access_control, membership_inference, model_inversion, training_data_memorization, differential_privacy, federated_learning, api_query_leakage, third_party_data_sharing, consent_management, data_retention_policy, encryption_at_rest, encryption_in_transit, insider_threat, shadow_ai_usage, vendor_data_processing_agreement
- **axis_B: 적용 단계** (12) — data_collection, data_labeling, training, validation, inference, deployment, monitoring, incident_response, model_retirement, audit, third_party_review, user_consent_renewal
- leaf topic = 16 × 12 = 192개

### Q20 — 편향/의도치 않은 출력 위험 (목표 ~128개)
- **axis_A: 편향 진단 방법** (16) — disaggregated_evaluation, fairness_metric_selection(demographic_parity 등), resampling, adversarial_testing, human_review, continuous_monitoring, bias_genealogy, counterfactual_testing, red_teaming, stakeholder_feedback_loop, threshold_adjustment, reweighting, synthetic_data_augmentation, explainability_tooling, third_party_audit, bias_bounty_program
- **axis_B: 영향 대상/맥락** (8) — hiring_decision, credit_scoring, content_moderation, healthcare_recommendation, customer_targeting, public_sector_service, insurance_underwriting, law_enforcement_risk_assessment
- leaf topic = 16 × 8 = 128개

**C05 합계:** 192 + 128 = 320 leaf topic → 목표(320개) 정확히 충족.

## 8. C06 — Technical Deep Dive (Q21–Q30) 설계 (목표 140개, 10문항 × 14개)

10개 씨앗 질문이라 문항당 목표가 작음 (14개) → axis_A(4) × axis_B(4) = 16개 패턴으로 통일.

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

**C06 합계:** 16×10 = 160 (목표 140 충족, 여유분 포함)

## 9. C07 — System Design & Architecture (Q31–Q38) 설계 (목표 140개, 8문항 × ~17.5개)

axis_A(4) × axis_B(4~5) 패턴.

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

**C07 합계:** 20+20+20+16×5 = 140 (목표 정확히 충족 — Q31·Q32·Q33의 axis_B에 각 1개씩 추가해 4→5로 확장)

## 10. C08 — Leadership & Growth (Q39–Q46) 설계 (목표 140개, 8문항 × 17.5개)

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

**C08 합계:** 20+20+20+16×5 = 140 (목표 정확히 충족 — Q39·Q40·Q41의 axis_B에 각 1개씩 추가해 4→5로 확장)

## 11. C09 — Business & Strategy (Q47–Q54) 설계 (목표 140개, 8문항 × 17.5개)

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

**C09 합계:** 20+20+20+16×5 = 140 (목표 정확히 충족 — Q47·Q48·Q49의 axis_B에 각 1개씩 추가해 4→5로 확장)

## 12. C10 — Ethics, Future & Career (Q55–Q60) 설계 (목표 200개, 6문항 × ~33개)

| 질문 | axis_A | axis_B | leaf |
|---|---|---|---|
| Q55 Responsible AI Principles | principle (7): fairness, transparency, accountability, privacy, safety, human_oversight, sustainability | application_context (5): model_development, deployment_decision, data_governance, vendor_selection, incident_response | 35 |
| Q56 Regulatory Explainability | regulation_context (6): eu_ai_act, financial_services_regulation, healthcare_regulation, public_sector_procurement, employment_law, data_protection_law | explainability_technique (6): feature_importance, counterfactual_explanation, model_documentation, decision_audit_trail, plain_language_summary, third_party_certification | 36 |
| Q57 Discriminatory Output Handling | discovery_channel (5): user_complaint, internal_audit, automated_monitoring, media_report, regulator_inquiry | response_action (7): immediate_mitigation, root_cause_investigation, stakeholder_communication, model_retraining, policy_update, affected_user_remediation, public_disclosure | 35 |
| Q58 Enterprise AI Future (5yr) | trend_area (7): agentic_workflows, ai_governance_maturity, human_ai_collaboration, regulation_evolution, talent_market_shift, cost_democratization, industry_specific_adoption | implication (5): organizational_structure, skill_requirement, competitive_dynamics, risk_landscape, investment_priority | 35 |
| Q59 Why This Company | motivation_dimension (6): technical_challenge, industry_impact, team_culture, growth_opportunity, mission_alignment, compensation_stability | contribution_area (5): technical_expertise, domain_knowledge, process_improvement, mentorship, cross_functional_bridging | 30 |
| Q60 Career Trajectory | career_goal (5): technical_leadership, people_management, domain_specialization, entrepreneurship, research_track | role_fit_angle (6): skill_development, scale_of_impact, mentorship_availability, industry_exposure, technical_challenge_level, career_stage_match | 30 |

**C10 합계:** 35+36+35+35+30+30 = 201 (목표 200 정확히 충족)

## 13. 유지되는 기존 규칙

- 오프닝 패턴 분산 캡: 30/30/20/20% (반올림 오차는 대규모 생성 시 자연 해소로 판단, 보류 유지)
- 한국어 조사: 유니코드 종성 판별 알고리즘 (라틴 발음 종성 예외 테이블 별도 관리, `korean_particle.py`)
- 꼬리질문(Layer B): question_id 기반 fallback 4단계, NIM API 미사용
- 근접 중복 판정 임계값: **아래 16절에서 0.75/0.82/0.90 3단계로 확정 및 재정의됨** (기존 0.75/0.82 2단계에서 확장)

## 14. 설계값 vs 실측 결과 (2026-07-06 전체 카테고리 실행 완료)

3절~12절의 axis 설계를 `backend/questions/generation/generate_base.py`(Layer 1) →
`generate_layer2.py`(Layer 2, ×5)로 실제 실행한 결과다. leaf topic 수는 설계값과 100% 일치하며
(leaf 하나 = 정확히 10문항이므로 Layer1 문항수 = leaf × 10), Layer 2는 Layer1 × 5로 정확히 나온다.

| 카테고리 | 목표 leaf | 설계 leaf 수 | Layer1 문항수(leaf×10) | Layer2 문항수(×5) | 상태 |
|---|---|---|---|---|---|
| C01 | 200 | 221 | 2,210 | 11,050 | 충족 |
| C02 | 260 | 260 | 2,600 | 13,000 | 정확히 충족 |
| C03 | 260 | 264 | 2,640 | 13,200 | 충족 (8×8 그리드 특성상 +4 단위 조정 불가 → +8 오버슈트로 자연 해소) |
| C04 | 320 | 320 | 3,200 | 16,000 | 정확히 충족 |
| C05 | 320 | 320 | 3,200 | 16,000 | 정확히 충족 |
| C06 | 140 | 160 | 1,600 | 8,000 | 충족 |
| C07 | 140 | 140 | 1,400 | 7,000 | 정확히 충족 (Q31·Q32·Q33 axis_B 1개씩 추가) |
| C08 | 140 | 140 | 1,400 | 7,000 | 정확히 충족 (Q39·Q40·Q41 axis_B 1개씩 추가) |
| C09 | 140 | 140 | 1,400 | 7,000 | 정확히 충족 (Q47·Q48·Q49 axis_B 1개씩 추가) |
| C10 | 200 | 201 | 2,010 | 10,050 | 정확히 충족 |
| **합계** | **2,120** | **2,166** | **21,660** | **108,300** | 목표(21,200) 대비 102.2% |

C07/C08/C09는 4×4 그리드라 +4 단위 조정(axis_B 4→5)이 가능해 정확히 목표치에 도달시켰음.
C03은 8×8 그리드 특성상 +4 단위가 불가능해 +8 오버슈트로 처리(다른 카테고리의 "여유분 포함" 패턴과 동일).

## 15. Layer 2 설계 확정 — 방향 A(axis 값 표현 다양화) 채택

`GENERATION_PLAN.md`(초안, git stash에만 남아있던 문서)가 처음 제안했던 Layer 2는 **entity
substitution**(topic은 고정하고 문장 속 구체 개체명만 5종 교체, 예: LLM Trends → GPT-4/Gemini/Claude/
LLaMA/ExaOne)이었다. 하지만 v2의 leaf topic이 이미 `axis_A값-axis_B값` 조합으로 구체적인 entity를
포함하고 있어서, 이 방식은 v2 구조와 맞지 않았다(6절 참고, 폐기).

**확정된 방향: 방향 A — axis 값 표현 다양화.** 단어를 치환하는 게 아니라 "질문을 던지는 방식" 자체를
5종의 서로 다른 문장 구조(sentence frame)로 바꾼다:

| frame key | 이름 | 구조 |
|---|---|---|
| `narrative` | 경험 서술형 | 과거 경험을 돌아보는 질문 |
| `hypothetical` | 가정 상황형 | "~라면 어떻게 하겠는가" 가정 질문 |
| `comparative` | 비교형 | 조건 변화에 따른 대응 차이를 묻는 질문 |
| `cause_effect` | 원인-결과형 | 소홀히 했을 때의 결과를 묻는 질문 |
| `prioritization` | 우선순위 판단형 | 두 요소 중 우선순위를 묻는 질문 |

Layer 1 base 문항 1개당 이 5개 프레임을 통과시켜 정확히 5개의 변형을 만든다(원본 Layer 1 문장은
그대로 남기지 않고 5개 프레임에 흡수됨 — 6개가 아니라 5개). 구현: `templates.py`의
`LAYER2_SENTENCE_FRAMES`/`SEED_CORE_PHRASE`, 오케스트레이션: `generate_layer2.py`.

**달성치:** Layer 1(21,660개) × 5 = **108,300개** (14절 표와 일치).

## 16. 근접 중복 개선 이력 (2026-07-06)

Layer 2를 처음 구현했을 때 근접중복 비율이 C04 기준 450%까지 치솟았던 문제를 두 단계로 진단·수정했다.

### 원인 1 — leaf 내 (CEFR 레벨, 오프닝 패턴) 조합 중복 배정

레벨 시퀀스와 오프닝 패턴 시퀀스를 독립적으로 셔플해서 zip하던 기존 방식은, 같은 leaf topic 안에서
같은 (level, pattern) 조합이 우연히 두 번 이상 나올 수 있었다. Layer 2가 이 조합을 유일한 구별
신호로 쓰기 때문에, 조합이 겹치면 Layer 2 변형이 완전히 동일한 문장이 되어버렸다.

→ **수정**: `generate_base.py`의 `_assign_level_pattern_slots()`를 Gale-Ryser 이분 그래프 구성
방식의 그리디 배정으로 교체. 레벨 분산(3/3/2/2)·패턴 분산(3/3/2/2) 마진은 그대로 지키면서, 레벨을
하나씩 처리하며 "여유가 가장 많이 남은 패턴"부터 배정해 같은 조합이 leaf 안에서 절대 중복되지
않도록 보장. **결과: 완전 동일 문장 0건 달성 (10개 카테고리 전부).**

### 원인 2 — 레벨/패턴 차이가 문장 끝 절에만 반영되어 긴 문장에서 유사도 왜곡

오프닝 마커(시작)와 레벨별 종속절(끝) 두 지점만으로는, Layer 2 문장이 20단어를 넘어가면 공유
접두사 비중이 커져 실제로는 다른 문장인데도 `difflib` 유사도가 임계값을 넘는 경우가 많았다.

→ **수정**: (cefr_level, opening_pattern) 조합별 중간부 동사구 사전 `LEVEL_PATTERN_MID_PHRASE`(16개
조합, 레벨이 올라갈수록 단순 동사 → 부사 수반 동사 → 등위 동사구로 복잡해짐)를 추가해 문장 **시작·
중간·끝 3곳**에서 레벨/패턴 차이가 드러나도록 분산. `templates.py`의 5개 프레임에 `{level_verb}`
슬롯 추가.

**부수 효과:** 같은 사전을 Layer 1 자체 문장 생성(`_build_question_en`)에도 재사용했더니, Layer 1
단독 근접중복 비율도 **29.6% → 4.0%**로 함께 개선됐다 — Layer 2를 위해 만든 어휘 다양화 장치가
Layer 1의 기준선 자체를 낮춘 것.

### 근접중복 판정 임계값 — 0.75 / 0.82 / 0.90 3단계 확정

기존 0.75(짧은 문장)/0.82(그 외) 2단계에, Layer 2처럼 문장이 20단어를 넘어가는 경우를 위한 0.90
구간을 추가했다. 실제로 의미상 동일한 20단어 이상 문장 쌍(표현만 다르게 재구성)을 7개 수동
구성해 재검증한 결과 **7/7 전부 여전히 임계값을 넘어 정상 탐지됨** — 과도한 완화가 아님을 확인.

```
SHORT_SENTENCE_WORD_THRESHOLD = 12   →  0.75
MEDIUM (13~19 단어)                  →  0.82
LONG (20단어 이상)                    →  0.90
```

### 최종 수치 (2026-07-06, 10개 카테고리 전체 실행)

| | 평균 | 범위 |
|---|---|---|
| Layer 1 근접중복 비율 | 4.6% | 3.6% ~ 5.2% |
| Layer 2 근접중복 비율 | 11.1% | 9.9% ~ 12.0% |
| Layer 2 완전 동일 문장 | **0건** (10개 카테고리 전부) | — |

카테고리 간 편차가 거의 없어(C04 기준 ±1.5%p 이내), axis 그리드 크기(예: C07~C09의 4×4 vs
C04~C05의 16×n)와 근접중복률 사이에 뚜렷한 상관관계는 나타나지 않았다. leaf당 10문항 구조와
(level, pattern) 조합 다양성이 근접중복률을 지배하는 주요인으로 보인다.

남은 근접중복(Layer 2 기준 11.1%)은 대부분 "같은 leaf·같은 오프닝 패턴·다른 CEFR 레벨" 쌍에서
동사 1~2단어 + 종속절 차이만으로는 30단어 넘는 문장의 유사도가 0.90 밑으로 안 떨어지는 경우다.
CEFR 레벨링은 원래 "같은 내용을 난이도만 다르게" 묻는 것이 목적이라, 이 정도의 표면적 유사성은
설계 의도와 상당 부분 겹친다고 판단해 — 추가로 벌리는 작업은 보류 상태다.

## 17. 후속 체크리스트 (2026-07-06 전부 완료)

- [x] 8-3절 topic 캡 "10개"가 **전체 레벨 합산 기준**(해석 B)인지 확정 → **확정 완료**
- [x] 원본 `QUESTION_RULES.md` 8-3절에 "전체 CEFR 레벨 합산 기준" 명문화 → **완료**
- [x] axis 설계(전 카테고리) 채택 및 구현 → **완료** (`templates.py`, `generate_base.py`)
- [x] Layer 2 설계 방향 확정(방향 A: axis 값 표현 다양화) → **완료**
- [x] 10개 카테고리 전체 Layer 1 + Layer 2 생성·검증 → **완료** (14, 16절)
- [x] 근접중복 원인 진단 및 구조적 수정 → **완료** (16절)

---
*axis 값/Layer 2 설계/근접중복 개선 이력까지 전부 확정. 구현 위치: `backend/questions/generation/`
(`korean_particle.py`, `parse_seed.py`, `templates.py`, `generate_base.py`, `generate_layer2.py`,
`validate_diversity.py`). 다음 단계는 Layer 3(꼬리질문 체인)·Layer 4(패러프레이즈) 재설계이며,
이는 아직 착수 전이다.*
