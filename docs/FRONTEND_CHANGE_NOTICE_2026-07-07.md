# 프론트 변경사항 안내 (2026-07-07)

수신: 다경님 (프론트엔드)
작성: 원민재 (백엔드)

## 변경 파일

`app/interview/page.tsx`

## 변경 내용

144번째 줄, `GET /api/questions/select` 호출에 `session_id` 쿼리 파라미터를 추가했습니다.

- 변경 전: `${API_BASE}/api/questions/select`
- 변경 후: `${API_BASE}/api/questions/select?session_id=${data.session_id}`

`data.session_id`는 바로 위에서 `POST /api/interview/session` 응답으로 이미 받아둔 값이라 별도 조회 없이 그대로 사용했습니다.

## 변경 이유

백엔드가 메인 질문 소스를 `questions-config.json`(팀장님 더미 데이터, 6~54문항)에서 실제 질문 pool(106만 개, `Q-POOL-` 체계)로 교체했습니다. Pool에서 질문을 뽑을 때 세션별로 이미 나간 문항을 제외해야 해서(세션 내 반복 방지), 어느 세션이 요청하는지 알아야 합니다. 그래서 `session_id`가 이 엔드포인트의 **필수** 파라미터가 됐습니다.

**이 변경 없이 배포하면 `session_id` 누락으로 422 에러가 발생합니다.**

## 영향 범위

- 이 한 줄 외에 다경님 프론트 코드는 변경 없습니다.
- 응답 형식은 기존과 동일하게 유지됩니다 — `questions: [{ questionEN, ... }]` 구조 그대로이고, `questionEN` 필드도 그대로 있습니다. `qData.questions.map((q) => q.questionEN)` 등 나머지 로직은 수정 없이 그대로 작동합니다.
- 응답 안에 `questionKR`, `question_id`, `category`, `cefr_level`, `axis_a_value`, `axis_b_value` 필드가 추가로 실려 오지만, 지금 프론트 코드가 쓰지 않는 필드라 무시하고 넘어가도 문제 없습니다(필요하시면 활용 가능).

## 함께 반영된 백엔드 변경사항 (참고용)

- 메인 질문 pool을 106만 개로 완전 교체 (`select_pool_questions_for_session()`)
- `questions_answers` 테이블의 `question_id` 컬럼을 활용한 세션 내 반복 방지 (같은 세션에서 같은 문항이 두 번 나가지 않음)
- `interview_results.score_breakdown` 마이그레이션 누락 버그 수정 — 이 버그는 실서버 기동(`uvicorn app:app`) 자체를 막는 심각도였습니다. 오늘 작업과 무관하게 이전부터 있던 버그였고, 별도로 발견해서 고쳤습니다.

## 커밋 참고

- `8d5c2c4` — questions-config.json 더미 데이터 → 질문 pool(106만개)로 완전 교체, 메인 질문 선택 API를 pool 기반으로 전환
- `eb14d01` — interview_results 테이블에 score_breakdown 마이그레이션 누락 수정 (서버 기동 크래시)

궁금한 점 있으시면 말씀해 주세요.
