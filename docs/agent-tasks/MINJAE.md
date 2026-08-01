# 원민재 — Claude Code 작업 지시문

브랜치: feature/WMJKR-backend | dev로 PR

## 담당: 세션 관리 API
이게 현재 유일하게 남은 핵심 백엔드 작업.

추가할 엔드포인트:
POST /api/interview/session     면접 세션 생성
POST /api/interview/{id}/start  면접 시작 상태 변경
POST /api/interview/{id}/end    종료 + 평가 자동 트리거
GET  /api/interview/sessions    완료 세션 전체 목록
GET  /api/interview/{id}/result 특정 세션 결과 조회

sessions 목록 응답 형태:
session_id, interviewee_name, created_at, cefr_grade, total_score, pass_fail

STT 관련: 이혜원님 서비스 구조로 전면 교체되면 별도 작업 없음.
DB는 Claude Code가 기존 스키마 기반으로 알아서 처리.

세션 API 완료 후 남는 시간은 통합 테스트 또는 발표 자료 작업.
