# 정수현 — Claude Code 작업 지시문
브랜치: feature/sue-interview | dev로 PR

## 핵심 이해
코드는 Claude Code가 작성. 정수현님은 어떤 내용이 들어갈지 결정하는 역할.

## 작업1: 꼬리질문 키워드-질문 매핑 데이터
backend/evaluation/followup_data.py 신규 생성.
Claude Code에게 파일 구조 잡아달라고 하고, 아래 내용을 직접 채우면 됨:
- AI/ML 도구 언급시 꼬리질문 (PyTorch/BERT/transformer 등)
- 경험/역할 언급시 꼬리질문 (team/led/built 등)
- 결과/성과 언급시 꼬리질문 (accuracy/deployed/improved 등)
- PSM별 꼬리질문 각 3~5개 (문제만/해결까지/모두/너무짧을때)

## 작업2: AI기술 심화 질문풀 확장
docs/questions/ 폴더에 AI 기술직군 면접 질문 20개 이상 추가.
각 질문 EN+KR 쌍으로 작성.
카테고리: 모델선택이유/데이터전처리/성능개선/팀협업/실패경험
Claude Code에게 초안 생성 요청 후 내용 검토하면 됨.
