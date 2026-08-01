---
name: weekly-report
description: AX AI 영어 면접 챗봇 프로젝트의 주간 성과를 자동으로 종합 정리하는 스킬. "N주차 정리해줘", "이번 주 성과 정리", "weekly report 만들어줘" 같은 요청에 반드시 사용. GitHub에서 각 팀원 브랜치의 최신 변경사항을 직접 읽고 종합해서 docs/WEEKN_REPORT.md 파일을 생성하고 README 진행 상황 테이블도 업데이트한다.
---

# Weekly Report Skill

팀원들이 각자 브랜치에 올린 작업 내용을 GitHub에서 직접 읽고,
김정우가 별도로 정리하지 않아도 주간 성과 파일이 자동으로 만들어지도록 한다.

## 실행 순서

### 1단계 - 레포 최신 상태로 동기화

git fetch --all
git checkout dev && git pull origin dev

### 2단계 - 각 팀원 브랜치 최신 내용 수집

지난 7일간 각 브랜치 커밋 목록을 읽는다:
git log origin/feat/frontend --oneline --since="7 days ago"
git log origin/feat/stt --oneline --since="7 days ago"
git log origin/feat/ai-prompt --oneline --since="7 days ago"
git log origin/feat/cefr-doc --oneline --since="7 days ago"
git log origin/feat/question-pool --oneline --since="7 days ago"
git log origin/feat/infra --oneline --since="7 days ago"

각 브랜치의 STATUS.md 파일도 읽는다:
git show origin/feat/frontend:docs/FRONTEND_STATUS.md 2>/dev/null
git show origin/feat/stt:docs/STT_STATUS.md 2>/dev/null
git show origin/feat/ai-prompt:docs/AI_PROMPT_STATUS.md 2>/dev/null
git show origin/feat/cefr-doc:docs/cefr/CEFR_STATUS.md 2>/dev/null
git show origin/feat/question-pool:docs/questions/QUESTIONS_STATUS.md 2>/dev/null

### 3단계 - 리포트 파일 생성

docs/WEEK[N]_REPORT.md 파일을 아래 형식으로 만든다.
커밋 내용 기반으로만 작성하고, 없는 내용은 임의로 만들지 않는다.

# Week [N] 성과 정리 - [시작일] ~ [종료일]

## 이번 주 완성된 것
**이다경 - 프론트엔드** : [커밋 메시지 기반]
**이혜원 - STT** : [커밋 메시지 기반]
**원민재 - AI/프롬프트** : [커밋 메시지 기반]
**김채원 - CEFR 문서** : [커밋 메시지 기반]
**정수현 - 질문 풀** : [커밋 메시지 기반]
**김정우 - 인프라/통합** : [커밋 메시지 기반]

## 이번 주 발견된 문제
[fix/error/bug 키워드 포함 커밋 자동 추출]

## 다음 주 목표
[README의 ⬜ 예정 항목 중 우선순위 높은 것 추천]

## 이번 주 결정 사항
[수동으로 채울 칸]

### 4단계 - README 업데이트 후 커밋

완성된 항목은 ✅ 완료로, 새로 시작된 항목은 🟡 진행 중으로 바꾼다.

git add docs/WEEK[N]_REPORT.md README.md
git commit -m "[Docs] Week[N] 성과 정리 자동 생성, README 업데이트"
git push origin feat/infra
