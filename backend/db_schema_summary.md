# DB 스키마 요약 — AI 영어 면접 챗봇

> 최종 업데이트: 2026-06-20  
> DB 엔진: SQLite (aiosqlite + SQLAlchemy async)  
> 파일 경로: `backend/interview.db`

---

## 0. 도메인 구조 (백엔드 모듈 기준)

```
backend/
│
├── auth/                        ← 인증 도메인
│   ├── router.py                   회원가입·로그인 엔드포인트
│   └── schema.py                   요청·응답 Pydantic 모델
│         └── DB 테이블: users
│
├── interview/                   ← 면접 관리 도메인
│   ├── router.py                   세션·설정 엔드포인트 (구현 예정)
│   └── schema.py                   요청·응답 Pydantic 모델
│         └── DB 테이블: interview_configs, interview_sessions
│
├── evaluation/                  ← 평가 도메인
│   ├── router.py                   STT·질문생성·CEFR 평가 엔드포인트
│   ├── schema.py                   요청·응답 Pydantic 모델
│   ├── stt_service.py              Gemini STT 로직 (→ Whisper 교체 예정)
│   ├── question_service.py         Gemini 꼬리질문 생성 (→ Claude 교체 예정)
│   └── evaluate_service.py         Gemini CEFR 평가 로직
│         └── DB 테이블: questions_answers, interview_results
│
└── models/
    └── db_model.py              ← 전 도메인 공유 ORM 모델 (5개 테이블)
```

---

## 1. 테이블 목록 및 컬럼 정의

### [Auth 도메인] `users` — 사용자

| 컬럼 | 타입 | 제약 | 설명 |
|---|---|---|---|
| id | INTEGER | PK, autoincrement | 고유 ID |
| role | VARCHAR | NOT NULL | `"recruiter"` / `"interviewee"` |
| email | VARCHAR | UNIQUE, nullable | 채용담당자만 사용 |
| hashed_password | VARCHAR | nullable | 채용담당자만 사용 (bcrypt) |
| examinee_number | VARCHAR | UNIQUE, nullable | 면접자만 사용 |
| name | VARCHAR | nullable | 면접자만 사용 |
| created_at | DATETIME | default=utcnow | 가입 일시 |

> 로그인 방식  
> - 채용담당자: `email` + `password`  
> - 면접자: `examinee_number` + `name`

---

### [Interview 도메인] `interview_configs` — 면접 설정

| 컬럼 | 타입 | 제약 | 설명 |
|---|---|---|---|
| id | INTEGER | PK, autoincrement | 고유 ID |
| job_title | VARCHAR | NOT NULL | 직무명 (예: "백엔드 개발자") |
| difficulty | VARCHAR | NOT NULL | `"easy"` / `"medium"` / `"hard"` |
| common_questions | JSON | NOT NULL | 해당 직무·난이도의 공통 질문 배열 |
| created_at | DATETIME | default=utcnow | 생성 일시 |

---

### [Interview 도메인] `interview_sessions` — 면접 세션

| 컬럼 | 타입 | 제약 | 설명 |
|---|---|---|---|
| id | INTEGER | PK, autoincrement | 고유 ID |
| interviewee_id | INTEGER | FK → users.id, NOT NULL | 면접 응시자 |
| created_by | INTEGER | FK → users.id, NOT NULL | 세션 생성 채용담당자 |
| config_id | INTEGER | FK → interview_configs.id, NOT NULL | 적용된 면접 설정 |
| status | VARCHAR | NOT NULL, default="pending" | `"pending"` / `"in_progress"` / `"completed"` |
| started_at | DATETIME | nullable | 면접 시작 시각 |
| ended_at | DATETIME | nullable | 면접 종료 시각 |
| created_at | DATETIME | default=utcnow | 세션 생성 일시 |

---

### [Evaluation 도메인] `questions_answers` — 질문 & 답변

| 컬럼 | 타입 | 제약 | 설명 |
|---|---|---|---|
| id | INTEGER | PK, autoincrement | 고유 ID |
| session_id | INTEGER | FK → interview_sessions.id, NOT NULL | 소속 세션 |
| question_index | INTEGER | NOT NULL | 질문 순서 (0부터 시작) |
| question_text | VARCHAR | NOT NULL | AI 생성 질문 텍스트 |
| stt_text | VARCHAR | nullable | STT 변환 답변 텍스트 |
| is_followup | BOOLEAN | NOT NULL, default=False | 꼬리질문 여부 |
| created_at | DATETIME | default=utcnow | 생성 일시 |

---

### [Evaluation 도메인] `interview_results` — 평가 리포트

| 컬럼 | 타입 | 제약 | 설명 |
|---|---|---|---|
| id | INTEGER | PK, autoincrement | 고유 ID |
| session_id | INTEGER | FK → interview_sessions.id, nullable | 연결 세션 |
| user_id | INTEGER | FK → users.id, nullable | 면접 응시자 |
| total_score | INTEGER | NOT NULL | 종합 점수 (0–100) |
| cefr_grade | VARCHAR | NOT NULL | CEFR 등급 (A1–C2) |
| cefr_label | VARCHAR | NOT NULL | 등급 풀이 (예: "Upper Intermediate") |
| evaluations | JSON | NOT NULL | 질문별 점수·피드백 배열 |
| strengths | VARCHAR | NOT NULL | 강점 요약 |
| weaknesses | VARCHAR | NOT NULL | 약점 및 개선점 요약 |
| created_at | DATETIME | default=utcnow | 평가 생성 일시 |

---

## 2. 테이블 관계 (ERD 텍스트 버전)

```
[Auth]
users
  ├─< interview_sessions (interviewee_id)   면접자로서 참여한 세션
  ├─< interview_sessions (created_by)       채용담당자로서 생성한 세션
  └─< interview_results  (user_id)          면접 평가 결과

[Interview]
interview_configs
  └─< interview_sessions (config_id)        세션에 적용된 설정

interview_sessions
  ├─< questions_answers  (session_id)       세션의 모든 Q&A
  └─1 interview_results  (session_id)       세션의 평가 결과 (1:1)

[관계 표기]
  <  일대다 (one-to-many)
  1  일대일 (one-to-one)
```

| 부모 테이블 | 자식 테이블 | FK 컬럼 | 관계 | 도메인 |
|---|---|---|---|---|
| users | interview_sessions | interviewee_id | 1:N | Auth → Interview |
| users | interview_sessions | created_by | 1:N | Auth → Interview |
| users | interview_results | user_id | 1:N | Auth → Evaluation |
| interview_configs | interview_sessions | config_id | 1:N | Interview 내부 |
| interview_sessions | questions_answers | session_id | 1:N | Interview → Evaluation |
| interview_sessions | interview_results | session_id | 1:1 | Interview → Evaluation |

---

## 3. 더미 데이터 샘플

### users (3건)

| id | role | email | examinee_number | name |
|---|---|---|---|---|
| 1 | recruiter | recruiter@axample.com | — | — |
| 2 | interviewee | — | 2024-001 | 김지원 |
| 3 | interviewee | — | 2024-002 | 이수민 |

### interview_configs (1건)

| id | job_title | difficulty | common_questions |
|---|---|---|---|
| 1 | 백엔드 개발자 | medium | ["Tell me about...", "Describe a...", "How do you..."] |

### interview_sessions (1건)

| id | interviewee_id | created_by | config_id | status | started_at | ended_at |
|---|---|---|---|---|---|---|
| 1 | 2 | 1 | 1 | completed | 2024-06-20 10:00 | 2024-06-20 10:25 |

### questions_answers (3건)

| id | session_id | question_index | is_followup | question_text (요약) |
|---|---|---|---|---|
| 1 | 1 | 0 | False | Tell me about your background... |
| 2 | 1 | 1 | **True** | Could you elaborate on the database... |
| 3 | 1 | 2 | False | How do you approach designing a RESTful API? |

### interview_results (1건)

| id | session_id | user_id | total_score | cefr_grade | cefr_label |
|---|---|---|---|---|---|
| 1 | 1 | 2 | 72 | B2 | Upper Intermediate |

---

## 4. API 엔드포인트 현황

### Auth 도메인 (`auth/router.py`)

| 메서드 | 경로 | 상태 | DB 저장 |
|---|---|---|---|
| POST | `/api/auth/register/recruiter` | 완료 | users |
| POST | `/api/auth/register/interviewee` | 완료 | users |
| POST | `/api/auth/login/recruiter` | 완료 | — |
| POST | `/api/auth/login/interviewee` | 완료 | — |

### Interview 도메인 (`interview/router.py`)

| 메서드 | 경로 | 상태 | DB 저장 |
|---|---|---|---|
| POST | `/api/interview/session` | 구현 예정 | interview_sessions |
| GET | `/api/interview/session/{id}` | 구현 예정 | — |
| PATCH | `/api/interview/session/{id}` | 구현 예정 | interview_sessions |
| GET | `/api/interview/config` | 구현 예정 | — |
| POST | `/api/interview/config` | 구현 예정 | interview_configs |

### Evaluation 도메인 (`evaluation/router.py`)

| 메서드 | 경로 | 상태 | DB 저장 |
|---|---|---|---|
| POST | `/api/stt` | 완료 (Gemini 임시) | — |
| POST | `/api/question` | 완료 (Gemini 임시) | — |
| POST | `/api/evaluate` | 완료 (Gemini 임시) | interview_results |

---

## 5. 미완성 항목

| 항목 | 우선순위 | 담당 도메인 |
|---|---|---|
| JWT 토큰 발급 | 높음 | Auth |
| 세션 생성·관리 API | 높음 | Interview |
| questions_answers DB 저장 연동 | 높음 | Evaluation |
| interview_configs CRUD API | 중간 | Interview |
| STT: Whisper로 교체 | 중간 | Evaluation |
| 질문생성: Claude로 교체 | 중간 | Evaluation |
| 채용담당자 대시보드 API | 낮음 | Interview |
