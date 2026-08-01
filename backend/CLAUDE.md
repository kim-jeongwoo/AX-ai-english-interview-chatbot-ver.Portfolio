## 작업 세션 요약 — 2026-06-22

### 담당: 원민재 (백엔드)

---

### ① 금일 개발 진행도 (변경사항)

#### 1. 원격 서버(labpc) 환경 세팅
- 저장소 clone (`feature/WMJKR-backend` 브랜치 기준)
- Python venv 가상환경 구축 및 `requirements.txt` 패키지 설치
- PyTorch cu128 설치 (RTX 5080 / CUDA 13.2 호환)
- openai-whisper 설치
- GPU 인식 확인 완료 (`cuda:0`)

#### 2. Whisper STT 연동 (`backend/evaluation/stt_service.py`)
- Gemini 2.5 Flash API 방식 → `openai-whisper` 로컬 실행 방식으로 교체
- CUDA 자동 감지 (`cuda` 사용 가능하면 cuda, 아니면 cpu)
- 서버 시작 시 모델(`base`) 1회 로드 → 요청마다 재로드 없음
- `UploadFile` → 임시 파일 저장 → Whisper 변환 → `finally`에서 임시 파일 삭제
- 제거된 것: `google.genai`, `GEMINI_API_KEY`, `MIME_MAP`, `base64`, `dotenv`
- API 테스트 성공: `POST /api/stt`

---

### ② 개선 및 발전이 필요한 부분 (기술적 한계)

| 항목 | 내용 |
|---|---|
| Whisper 모델 크기 | `base` 모델은 경량이나 정확도 한계 있음. 추후 `small` / `medium` 교체 검토 필요 |
| 언어 고정 | 현재 언어 자동 감지 방식 — 영어 면접 특성상 `language="en"` 명시 고려 |
| 임시 파일 경로 | `tempfile` 기본 경로 사용 중 — 서버 환경에 따라 경로 지정 필요할 수 있음 |
| 비동기 처리 | `_model.transcribe()`는 동기 함수 — 부하 시 이벤트 루프 블로킹 가능. `run_in_executor` 적용 검토 |

---

### ③ 깃허브 푸시 시 추가된 것

| 커밋 해시 | 메시지 | 변경 파일 |
|---|---|---|
| `7179f06` | `[feat] Whisper STT 연동` | `backend/evaluation/stt_service.py` |

**브랜치**: `feature/WMJKR-backend`
**push 범위**: `12a8536` → `7179f06`

---

## 작업 세션 요약 — 2026-06-23

### 담당: 원민재 (백엔드)

---

### ① 금일 개발 진행도 (변경사항)

#### 1. JWT 토큰 발급 구현 (`9f83c86`)
- `auth/router.py`: `create_access_token()` 추가, 로그인 엔드포인트 → `TokenResponse` 반환
- `auth/schema.py`: `TokenResponse` 스키마 추가
- `requirements.txt`: `python-jose[cryptography]` 추가
- `.env.example`: JWT 환경변수 3개 추가 (`SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`)
- `evaluation/stt_service.py`: torch/whisper lazy 로딩으로 변경 (로컬 기동 가능)

#### 2. questions_answers DB 저장 연동 (`a9ab548`)
- `POST /api/question`: `session_id`, `is_followup` 파라미터 추가 → `QuestionAnswer` 레코드 생성 → `record_id` 반환
- `POST /api/stt`: `record_id` Form 파라미터 추가 → STT 후 해당 레코드의 `stt_text` 업데이트 → `record_id` 반환
- 두 파라미터 모두 Optional — 기존 방식 그대로도 동작

#### 3. Whisper 설정 보완 (`c4cd901`)
- 모델 `base` → `small` 변경 (정확도/속도 균형)
- `model.transcribe()` 호출 시 `language="en"` 명시

---

### ② 개선 및 발전이 필요한 부분 (기술적 한계)

| 항목 | 내용 |
|---|---|
| session_id 미입력 시 미연동 | `session_id` 없이 `/api/question` 호출 시 `questions_answers`가 세션과 연결되지 않음 → `interview_sessions` API 구현 후 연동 필요 |
| Whisper 테스트 환경 | 실제 STT 동작 테스트는 원격 서버(labpc) GPU 환경에서만 가능 (로컬 torch 미설치) |
| refresh token 미구현 | JWT 만료 후 토큰 갱신(refresh token) 미구현 — 만료 시 재로그인 필요 |
| interview_sessions API | 세션 생성·관리 엔드포인트 미구현 |
| interview_configs CRUD | 직무·난이도·공통질문 설정 API 미구현 |

---

### ③ 깃허브 push 시 추가된 것

| 커밋 해시 | 메시지 | 주요 변경 파일 |
|---|---|---|
| `9f83c86` | `[feat] JWT 토큰 발급 구현` | `auth/router.py`, `auth/schema.py`, `requirements.txt`, `.env.example`, `evaluation/stt_service.py` |
| `a9ab548` | `[feat] questions_answers DB 저장 연동` | `evaluation/router.py`, `evaluation/schema.py` |
| `c4cd901` | `[feat] Whisper 설정 보완` | `evaluation/stt_service.py` |

**브랜치**: `feature/WMJKR-backend`
**push 범위**: `21dead1` → `9f83c86` → `a9ab548` → `c4cd901`

---

### 현재 미완성 · 다음 작업 예정

| 항목 | 우선순위 |
|---|---|
| interview_sessions 생성·관리 API | 높음 |
| interview_configs CRUD API | 중간 |
| JWT refresh token 구현 | 중간 |
| 질문생성·평가: Claude API 교체 | 데모 후 |
