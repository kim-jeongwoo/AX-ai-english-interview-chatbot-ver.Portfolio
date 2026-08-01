# 김채원 — Claude Code 작업 지시문

브랜치: feat/cefr-doc | dev로 PR

## 현황
작성하신 500줄 평가기준 md 문서가 백엔드 AI 프롬프트에 그대로 주입된다.
문서 자체가 완성된 상태이므로 추가 변환 작업은 없다.

## 작업: AI/ML 전문 어휘 목록 확장
docs/cefr/vocab_advanced.md 신규 생성. 현재 30개 -> 목표 150개 이상.
이 목록은 어휘다양성(10%) 채점에서 고급어휘 인정 기준으로 사용된다.

Claude Code에게 요청:
AI/ML 엔지니어 영어 면접에서 나오는 CEFR B2 이상 전문 용어를
카테고리별로 정리해줘:
- ML기초: gradient, epoch, loss, overfitting ...
- 모델구조: transformer, attention, encoder, embedding ...
- 학습기법: fine-tuning, regularization, dropout ...
- 평가지표: precision, recall, F1, AUC ...
- 데이터처리: preprocessing, augmentation, tokenizer ...
- 배포운영: inference, latency, throughput, pipeline ...

생성 후 면접 맥락에 맞는지 검토하고 어색한 항목 수정.
