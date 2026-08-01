@AGENTS.md

---

## 작업 세션 요약 — 2026-06-20

### 담당: 원민재 (백엔드)

---

### 완료된 작업

#### 1. DB 스키마 대규모 확장 (`backend/models/db_model.py`)
기존 2개 테이블(users, interview_results)에서 5개 테이블로 확장.

| 테이블 | 변경 내용 |
|---|---|
| `users` | role / examinee_number / name 컬럼 추가 (채용담당자·면접자 구분) |
| `interview_configs` | 신규 — 직무·난이도·공통질문 저장 |
| `interview_sessions` | 신규 — 면접 세션 생성·상태·시간 관리 |
| `questions_answers` | 신규 — AI 질문·STT 답변·꼬리질문 여부 저장 |
| `interview_results` | session_id FK 추가 |

#### 2. 역할 기반 인증 재설계 (`backend/auth/router.py`)
- 채용담당자: email + password 로그인
- 면접자: examinee_number + name 로그인 (대리 응시 방지)
- 엔드포인트: `/api/auth/register/recruiter`, `/api/auth/register/interviewee`, `/api/auth/login/recruiter`, `/api/auth/login/interviewee`
- passlib 제거 → bcrypt 직접 사용 (Python 3.13 호환성 대응)

#### 3. 백엔드 도메인 모듈 구조 리팩토링
기존 flat한 `routers/` · `services/` 구조를 도메인별로 재편.

```
backend/
  auth/           router.py · schema.py          ← 회원가입·로그인
  interview/      router.py · schema.py          ← 세션·설정 (구현 예정)
  evaluation/     router.py · schema.py          ← STT·질문·평가
                  stt_service.py · question_service.py · evaluate_service.py
  models/         db_model.py                    ← 공유 ORM 전용
```

#### 4. 더미 데이터 스크립트 재작성 (`backend/dummy_data.py`)
신규 스키마 기준으로 전면 재작성.
- 채용담당자 1명 · 면접자 2명 · 면접 설정 1개 · 완료된 세션 1개
- 질문·답변 3건(꼬리질문 1포함) · CEFR B2 평가 리포트 1건

#### 5. DB 구조 문서 생성 · 검증
- `backend/db_schema_summary.md` 생성 (도메인 기준 구조 포함)
- 데스크탑 `더미 데이터 DB 구조.md` 동기화
- `AI면접챗봇_DB구조설계서_수정본.docx` 파일 경로 수정 (리팩토링 반영)
- 흐름도 이미지 vs 실제 DB 검증 → **완전 일치 확인**

---

### 현재 커밋 이력 (feature/WMJKR-backend)

```
27419b1  [feat] 백엔드 도메인 모듈 구조로 리팩토링
4a3990e  [docs] DB 스키마 요약 문서 생성 (db_schema_summary.md)
e133016  [feat] DB 스키마 확장 및 역할 기반 인증 구현
```

---

### 미완성 · 다음 작업 예정

| 항목 | 우선순위 |
|---|---|
| JWT 토큰 발급 (로그인 인증 유지) | 높음 |
| interview_sessions 생성·관리 API | 높음 |
| questions_answers DB 저장 연동 (STT·질문 결과) | 높음 |
| interview_configs CRUD API | 중간 |
| STT: Whisper API 교체 | 데모 후 |
| 질문생성·평가: Claude API 교체 | 데모 후 |

---

### 주요 기술 결정 사항

- **DB**: SQLite + SQLAlchemy async (aiosqlite) — 데모용, 추후 PostgreSQL 검토 가능
- **인증**: bcrypt 직접 사용 (passlib 미사용 — Python 3.13 호환 이슈)
- **AI**: 현재 Gemini 2.5 Flash 임시 사용 → Whisper(STT) + Claude(질문·평가) 교체 예정
- **면접자 로그인**: examinee_number + name 조합 (비밀번호 없음, 대리 응시 방지 목적)
