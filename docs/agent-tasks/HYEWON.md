# 이혜원 — Claude Code 작업 지시문

브랜치: feature/ax-stt-pipeline | dev로 PR

## 원민재님과의 역할 차이
이혜원님: 영상->오디오 추출->텍스트+타임스탬프+duration 출력 (독립 서버)
원민재님: 오디오만 받아 텍스트만 반환하는 백엔드 내부 모듈 (완전 별개)
이혜원님 타임스탬프/duration이 말속도·침묵비율 계산의 원천 데이터.

## 작업1: full_text 추가 (빠르게)
TranscribeResponse에 full_text 추가.
full_text = chr(34)+)".join(seg.text.strip() for seg in segments)
이 텍스트가 NIM API 평가 프롬프트 답변으로 사용됨.

## 작업2: 평가 서비스 NIM API 교체 (핵심)
evaluate_service.py Gemini 제거. NVIDIA NIM API 교체.
가입: https://build.nvidia.com (무료). OpenAI 호환.
base_url=https://integrate.api.nvidia.com/v1
model=meta/llama-3.3-70b-instruct

시스템 프롬프트: docs/cefr/ md 파일 open()으로 읽어 그대로 주입.
36점미만 자동탈락. JSON only. score_breakdown 9개영역 포함.
schema.py: pass_fail, score_breakdown 추가.
requirements: google-genai 제거, openai>=1.0.0 추가.
.env: GEMINI_API_KEY 제거, NVIDIA_API_KEY 추가.

## 작업3: 꼬리질문 규칙 기반 완성
question_service.py에서 Gemini 제거.
LLM 사용 안 함. docs/questions/ 폴더의 질문 데이터에서만 선택.
PSM 단계 감지 후 해당 단계 꼬리질문 리스트에서 랜덤 선택.
10단어 미만 답변은 Could you elaborate more? 즉시 반환.
엉뚱한 답 불가능. 정수현님 질문풀 데이터가 쌓일수록 품질 향상.
