# 📖 개발 히스토리 — AX AI 영어 면접 챗봇

> 팀 "실리콘밸리는 우리꺼"의 MVP 개발 과정, 시행착오, 그리고 성장 기록

---

## 1단계: 프로젝트 설계

### 초기 기술 선택
- LLM: Gemini API (무료) → 문제 발생
- STT: faster-whisper
- DB: SQLite + SQLAlchemy

---

## 2단계: 시행착오

### 🔴 Gemini API Rate Limit
**현상**: 테스트마다 무료 크레딧 빠르게 소진.
**해결**: NVIDIA NIM API 도입 (build.nvidia.com, 무료, Llama 3.3 70B, OpenAI 호환)

### 🔴 평가 기준 미반영
**현상**: 김채원님 525줄 CEFR 기준 문서가 평가에 반영 안 됨. 코드가 임의 4개 기준 사용.
**해결**: `_load_cefr_doc()`으로 매 평가 시 문서 동적 로드 후 프롬프트 주입.
**교훈**: LLM에서 문서 자체가 프롬프트. 별도 코드 변환 불필요.

### 🔴 INITIAL_QUESTIONS 하드코딩 버그
**현상**: API에서 질문 3개를 가져와도 하드코딩된 5개 배열 사용. 꼬리질문이 공통질문을 덮어씀.
```javascript
// 문제: 다음 슬롯에 덮어씀
next[capturedIndex + 1] = qData.question;

// 해결: 마지막 질문 후 끝에 추가
if (capturedIndex === questionsRef.current.length - 1 && questions.length < 6) {
  next.push(qData.question);
}
```

### 🔴 평가 결과 세션 연결 실패
**현상**: 면접 완료 후 "세션을 찾을 수 없습니다" 반복.
**원인 순서**:
1. `interviewee_id NOT NULL` 제약 — DB 스키마와 모델 불일치
2. `InterviewResult.session_id` NULL 저장
3. `scalar_one_or_none()` — 여러 행 매칭으로 `MultipleResultsFound`
**해결**: DB 재생성 + JWT에서 user_id 추출 + id 우선 조회로 수정

### 🔴 CSS/JS 404로 배포 실패
**현상**: 배포 후 UI 완전히 깨짐. 스타일 없음.
**원인**: Next.js standalone 빌드의 static 파일 복사 누락.
**해결**: Nginx에서 `/_next/static/` 직접 서빙 + `/api/` 백엔드로 프록시

### 🔴 평가 타임아웃
**현상**: C1급 긴 답변 시 평가 중 연결 끊김.
**원인**: Cloudflare 100초 기본 타임아웃 < NIM API 응답 시간 (30~120초)
**해결 3단계**:
1. Cloudflare Bot Fight Mode OFF
2. Nginx `/api/` 타임아웃 300초
3. 프론트 AbortController 180초 + 게이지바 UX

### 🔴 score_breakdown 0~1 범위 버그
**현상**: 레이더 차트에 점 하나만 찍힘.
**원인**: LLM이 점수를 0~100이 아닌 0~1로 반환.
**해결**: 백엔드에서 저장 시, 프론트에서 표시 시 둘 다 100 곱하기 처리.

---

## 3단계: 팀원별 핵심 기여

### 이다경 — Frontend
- MVP UI 전체 (로그인/면접/결과/admin)
- 다크모드 전체 대응
- 텍스트 답변 + 샘플 버튼 (A2/B1/B2/C1)
- 공통질문(indigo)/꼬리질문(emerald) 레이블 구분
- 반응형 UI

### 이혜원 — AI/STT
- faster-whisper + ffmpeg STT 파이프라인
- DeepFace 본인인증 (이력서/신분증/웹캠 3-way)
- NIM API 평가 서비스 교체
- PSM 규칙 기반 꼬리질문 서비스

### 원민재 — Backend
- SQLite DB 스키마 5개 테이블 설계
- JWT 역할 기반 인증
- 세션 관리 API
- 결과 저장 및 조회 API

### 김채원 — 평가 기준
- CEFR 9개 영역 평가 기준 525줄 문서
- 영역별 채점 기준표, 가중치, 측정 방식
- LLM 프롬프트의 핵심 데이터

### 정수현 — 질문 데이터
- AI 기술 직군 공통질문 6개 (EN/KR)
- PSM 꼬리질문 로직 설계
- 키워드 감지 기반 꼬리질문 매핑

---

## 4단계: MVP 성과 비교

| 항목 | 초기 | MVP 완성 |
|---|---|---|
| LLM | Gemini (rate limit) | NVIDIA NIM (무료, 안정) |
| 평가 기준 | 임의 4개 | CEFR 9개 영역 |
| 질문 방식 | 5개 하드코딩 | API 동적 + 꼬리질문 |
| 배포 | 로컬만 | https://ax.vocal-fit.com |
| 결과 UI | 없음 | 레이더 차트 + 영역별 점수 |
| 보안 | 없음 | JWT + 채용담당자 승인 |
| 커밋 수 | 0 | 78개 |
