# 🎤 AX AI 영어 면접 챗봇

> **연계 기업 과제** | 팀명: 실리콘밸리는 우리꺼 | **MVP v2.3**

AI가 면접관이 되어 영어 면접을 진행하고, CEFR 기준으로 자동 평가하는 시스템입니다.

---

## 프로젝트 개요

본 프로젝트는 **아산시 AX 글로벌 인재육성 사업의 기업 연계 과제**로 개발되었습니다.

### 팀 구성 및 역할

6인 팀으로 진행했으며, 본인은 **팀장**을 맡아 다음을 담당했습니다.

- 전체 통합 (브랜치 전략·머지·배포 파이프라인)
- 평가 엔진 (CEFR 9개 영역 채점 로직·골든셋 검증)
- LLM 구조 설계 (질문 생성·꼬리질문·STT 후처리 파이프라인)

### 기여 요약

원본 팀 저장소(비공개) 기준 **전체 커밋 248건 중 193건(77.8%)**, **통합 머지 38건 중 34건**을 수행했습니다.
원본 이력은 요청 시 열람 가능합니다.

### 데모

🌐 **https://ax.vocal-fit.com** — 데모 계정은 요청 시 제공합니다.

> 이 저장소는 포트폴리오 공개용 **스냅샷**입니다. 커밋 이력은 포함하지 않으며,
> 기업 식별 정보·내부 문서·운영 자격증명은 제거되어 있습니다.

---

## 🔗 바로가기

| 문서 | 내용 |
|---|---|
| ✨ **[기능 목록 — FEATURES.md](FEATURES.md)** | 배포 도메인 기준 전체 기능 + 개발용(실서비스 제거 대상) 기능 목록 · 스크린샷 |
| 🧪 **[시행착오 기록 — docs/TRIAL-AND-ERROR.md](docs/TRIAL-AND-ERROR.md)** | 개발 중 만난 문제들의 증상 → 원인 → 해결 정리 |
| 🔀 **[팀 브랜치 통합 노트 — docs/INTEGRATION-NOTES.md](docs/INTEGRATION-NOTES.md)** | 팀원별 브랜치 구현이 MVP 통합 과정에서 어떻게·왜 수정되었는지 |
| 🖼 **[스크린샷 폴더 — docs/images](docs/images)** | 문서에 쓰인 실제 화면 캡처 원본 |
| 🎯 **[채점 골든셋 가이드 — docs/GOLDEN-SET.md](docs/GOLDEN-SET.md)** | 채점 검증 체계(STT 우회 디버그 채점) 사용법 · [1차 리포트](docs/golden-report-2026-07-09.md) |

---

## 📌 프로젝트 개요

연계 기업 AI 기술 직군 채용 담당자가 면접자의 영어 실력을 객관적으로 평가하기 위한 AI 면접 시스템입니다.

면접자는 웹에서 본인 인증 후 영어 면접을 보고(질문 TTS 듣기 → 음성 답변 → AI 꼬리질문), 채용담당자는 CEFR 등급·9개 영역 점수·시즌 비교·정규분포 위치까지 확인합니다. **질문 생성·채점·STT·얼굴 인증이 전부 서버 로컬 AI로 동작**하며 외부 유료 API 없이 운영됩니다.

| 면접자 결과 리포트 | 채용담당자 상세 결과 (시즌 비교) |
|---|---|
| ![면접자 결과 — 전체 개요 탭](docs/images/04-result-overview.png) | ![관리자 상세 결과 — 시즌 비교](docs/images/13-admin-detail-compare.png) |

---

## 🏗️ 시스템 아키텍처

```
브라우저 (면접자 · 채용담당자)
        │
        ▼
 Next.js 프론트  ◄──────►  FastAPI 백엔드
                              │
     ┌────────────┬───────────┼───────────────┬──────────────┐
     ▼            ▼           ▼               ▼              ▼
  SQLite      질문 풀 DB   Ollama GLM-4   faster-whisper   DeepFace
 (세션·결과)  (52만 문항)  (평가·번역·      (STT)         (얼굴 인증·
                           꼬리질문)                      스푸핑 감지)
```

**핵심 설계 3가지** — 이 시스템을 규정하는 결정들:

1. **외부 API 0** — 질문 생성·채점·STT·얼굴 인증까지 모든 AI가 서버 GPU 1장(RTX 5080)에서 로컬로 동작. API 비용·rate limit·외부 장애로부터 자유롭다.
2. **작은 모델을 데이터로 보완** — 서버급 장비가 필요한 대형 모델 대신 9B 모델을 쓰되, **질문 풀 52만 문항 + 선별 로직**이 무거운 판단을 대신한다. 모델은 "답변을 이해하고 정리"만 하면 된다 (추론하지 말고 데이터에서 가져오는 구조).
3. **하이브리드 채점** — 숫자를 세야 하는 항목(문법 오류 수·문장 복잡도·어휘 반복률·WPM)은 코드가 직접 계산하고, LLM은 의미 판단(질문 관련성·논리성)만 담당. 같은 답변에 점수가 흔들리는 문제를 구조로 줄였다.

| 분류 | 기술 |
|---|---|
| Frontend | Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4 디자인 토큰 |
| Backend | FastAPI, SQLAlchemy(async), SQLite, JWT 인증 — 도메인 모듈 구조(auth/interview/evaluation/questions/vision) |
| AI (전부 로컬) | Ollama GLM-4 `glm4-8k` — 평가·번역·꼬리질문 / faster-whisper — STT / DeepFace — 얼굴 인증·스푸핑 감지 |
| 실행 환경 | Ubuntu 단일 GPU 서버 (RTX 5080) — 도메인 배포 상세는 아래 [인프라 현황](#%EF%B8%8F-인프라-세팅-현황) |

---

## ✨ 주요 기능 (요약)

> 전체 기능·스크린샷은 **[FEATURES.md](FEATURES.md)** 참조.

### 면접자
- 수험번호+이름 로그인(승인제) → **본인 인증**(웹캠·이력서 사진·신분증 얼굴 대조 + 스푸핑 감지) → 장치 테스트 게이트
- 질문 TTS 듣기 + 음성 답변(STT), **꼬리질문 0~3개 동적 생성** (주제 이탈 답변엔 생성 안 함)
- 치팅 감지(탭 전환·복사 등) + 동의 기반 화면 녹화
- 결과 리포트 3탭: 전체 개요(원형 게이지·CEFR·합불·레이더) / 영역별 점수(구간 색상·가중치) / 질문별 피드백

### 채용담당자
- 가입 승인 현황판 · 면접 설정(질문 수/꼬리질문 범위/합격 컷) · 공통 질문 관리(자동 번역·질문 풀 브라우저)
- 상세 결과: 시즌 비교(다중 선택·hover 강조) · 막대 비교/**정규분포(z점수·상위 N%)** · 문항별 평가(답변 원문·채점 근거·소요시간) · 이상 행동 기록 · 녹화 재생
- 채용 통계: 시즌 평균 비교 · 정규분포 · 총점 추이

---

## 📐 CEFR 평가 시스템

김채원 팀원이 설계한 9개 영역 가중치 기준을 바탕으로, 코드 계산(spaCy·코퍼스) + 로컬 LLM 판정을 가중 합산합니다.
**v2.2부터 음성 데이터가 없어 측정 불가한 항목은 채점에서 제외되고, 그 가중치는 측정된 항목에 비례 재분배됩니다** (고정 기본 점수 없음).

| 영역 | 기본 가중치 | 측정 방법 |
|---|---|---|
| 유창성 | 20% | 종속절 사용 빈도 (구문 분석) |
| 내용구성 | 20% | 로컬 LLM — STAR 구조, 연결어, 질문 관련성 |
| 문법 | 15% | 로컬 LLM — 오류 없는 절 비율 |
| 문장복잡도 | 15% | 절 밀도 + 평균 문장 길이 |
| 어휘다양성 | 10% | 고급 어휘 비율 + Guiraud 지수 |
| 발음 | 10% | STT 인식 신뢰도 실측 (음성 전용) |
| 응답길이 | 5% | 영어 단어 수 구간 보간 |
| 말속도 | 3% | 실측 WPM (음성 전용) |
| 억양 | 2% | 기본 채점 제외 — 피치 분석 도입 시 활성화 |

- **비영어 답변은 영어 비율만큼 감점** — 한국어로만 답하면 불합격 수준
- 합격 컷 기본 51점(B2 이상), 관리자 설정 가능 · CEFR A1~C2 + 토익스피킹 환산 제공
- **CEFR 등급**: A1(0~20) / A2(21~35) / B1(36~50) / **B2(51~70, 합격)** / **C1(71~85, 합격)** / **C2(86~100, 합격)**

![정규분포 뷰 — 면접자 위치와 z점수·상위 N%](docs/images/14-admin-detail-dist.png)

---

## 🖥️ 인프라 세팅 현황

> 배포·운영 세부사항 — 아키텍처가 아니라 "지금 서버가 어떻게 돌고 있나"의 기록입니다.

| 항목 | 내용 |
|---|---|
| GPU | NVIDIA RTX 5080 (CUDA 13.2) — Ollama LLM 추론 |
| 로컬 LLM | NVIDIA NIM API → **Ollama GLM-4 로컬 전환**. 평가 컨텍스트 확보를 위해 `glm4-8k`(num_ctx 8192) 파생 모델 사용 |
| vision 스택 | DeepFace/EasyOCR — RTX 5080 TF JIT 이슈로 `CUDA_VISIBLE_DEVICES=`(CPU 강제) 실행 |
| 배포 | Cloudflare Tunnel로 도메인 연결(프론트/백엔드/팀원 SSH), systemd 자동 재시작 — 표준 구성이라 상세 생략 |

### 팀원 개발 워크스페이스

각 팀원이 독립된 브랜치·포트·환경변수로 서버에서 동시 개발:

| 팀원 | 워크스페이스 | 브랜치 (v2 통합 기준) | 프론트 | 백엔드 |
|---|---|---|---|---|
| 김정우 | `~/workspaces/jeongwoo` | `dev-v2-llm-jeongwoo` | 3020 | 8020 |
| 이다경 | `~/workspaces/dagyeong` | `dev-v2-frontend-dagyeong` | 3014 | 8014 |
| 정수현 | `~/workspaces/suhyeon` | `dev-v2-backend-suhyeon` | 3012 | 8012 |
| 원민재 | `~/workspaces/minjae` | `dev-v2-questionpool-minjae` | 3011 | 8011 |
| 이혜원 | `~/workspaces/hyewon` | `dev-v2-stt-up-hyewon` | 3015 | 8015 |
| 김채원 | `~/workspaces/chaewon` | `dev-v2-docs-chaewon` | 3013 | 8013 |

- 통합 검증용 테스트 서버: 프론트 3020 / 백엔드 8020 (프로덕션과 분리)
- 프론트 `NEXT_PUBLIC_API_URL` 분리 + CORS `allow_origin_regex`로 임의 로컬 포트 허용

---

## 🚀 로컬 실행 방법

### 백엔드
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
cp .env.example .env   # SECRET_KEY 등 설정 (전 항목 문서화됨)
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

### 프론트엔드
```bash
npm install
cp .env.example .env.local   # NEXT_PUBLIC_API_URL 등 설정
npm run dev
```

- 로컬 LLM: `ollama pull glm4:9b` 후 `ollama create glm4-8k`(num_ctx 8192) → `.env`에 `LLM_MODEL=glm4-8k`
- 테스트: `cd backend && pytest tests/` (221건)
- 하드코딩 금지 원칙 — 주요 환경변수는 [.env.example](.env.example) / [backend/.env.example](backend/.env.example) 참조

### 채용담당자 데모 계정
- 데모 계정은 요청 시 제공합니다 (문서에 비밀번호를 기록하지 않습니다)

---

## 📋 브랜치 전략

```
main                     ← 릴리즈 브랜치 (dev-v2와 동기화)
└── dev                  ← v1 통합 브랜치 (기록 보존)
    └── dev-v2           ← 개발 통합 브랜치 (MVP v2.x)
        ├── dev-v2-docs-chaewon          (채원 — CEFR 기준·문서)
        ├── dev-v2-backend-suhyeon       (수현 — 백엔드·채점)
        ├── dev-v2-llm-jeongwoo          (정우 — 로컬 LLM 연동)
        ├── dev-v2-questionpool-minjae   (민재 — 질문 풀)
        ├── dev-v2-stt-up-hyewon         (혜원 — STT·본인인증)
        ├── dev-v2-frontend-dagyeong     (다경 — UI 개편)
        └── dev-v2-team-feedback         (v2.2 팀 피드백 반영)
```

## 🗂 버전 히스토리

| 버전 | 내용 |
|---|---|
| MVP v1 | 팀원별 기능 최초 통합 (질문 생성·STT·채점·관리자 기본) |
| MVP v2.0 | 6개 팀 브랜치 통합 + 환영/장치 게이트 · 꼬리질문 0~3 동적화 · 관리자 패널 개편 · 채용 통계 · 치팅 감지 · 화면 녹화 · 도메인 배포 |
| MVP v2.1 | 제출 명의(탭 신원 스냅샷) 수정 · IELTS → 토익스피킹 환산 |
| MVP v2.2 | 채점 공정성(실측 전환·가중치 재분배·비영어 감점·합격 컷 51) · 시즌 비교 UI 개편 · 정규분포 뷰(z점수/상위 N%) · 인증 수치 debug flag · 채점 리포트 탭 개편 |
| **MVP v2.3** | **STT 품질**(질문 컨텍스트 주입·전문용어 사전 교정·STT_MODEL 파라미터화) · **전사 정제 파이프라인**(원본 보존) · **채점 검증 체계**(골든셋 20케이스·디버그 채점·편차 리포트) |

---

## 👥 팀원 역할

| 팀원 | 역할 | 주요 기여 |
|---|---|---|
| **김정우** (조장) | 인프라 / PM | Cloudflare 배포, 서버 관리, 로컬 LLM 전환, 전체 통합·릴리즈 |
| **이다경** | Frontend | 전체 UI/UX 디자인 시스템, 면접/결과/관리자 페이지 |
| **이혜원** | AI / STT | STT 파이프라인(faster-whisper), 본인인증(DeepFace) |
| **원민재** | Backend | DB 설계, JWT 인증, 세션 API, 질문 풀(3-layer) |
| **김채원** | 평가 기준 | CEFR 9개 영역 평가 기준 설계 (525줄 문서) |
| **정수현** | 채점 / 질문 데이터 | 하이브리드 CEFR 채점 구현, 공통질문 풀·꼬리질문 PSM 로직 |

> 각 팀원의 브랜치 구현이 통합 과정에서 어떻게·왜 조정되었는지는 **[INTEGRATION-NOTES.md](docs/INTEGRATION-NOTES.md)** 참조.

## 🔮 향후 개발 계획

- [ ] 억양: librosa 피치 분석 도입 → `SCORING_EXCLUDED_METRICS`에서 제거해 채점 활성화
- [ ] 유창성의 발화 시작 시간 실측 (현재 절반 고정값)
- [ ] 시즌별 결과 축적 스키마 → 통계의 시연용 더미 시즌을 실데이터로 교체
- [ ] 웹캠 영상 기반 비언어적 평가(표정·시선), 직군별 맞춤 질문 풀, 이메일 알림, Docker + CI/CD
