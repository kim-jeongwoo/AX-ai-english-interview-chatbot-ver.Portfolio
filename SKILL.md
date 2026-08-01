# AX AI English Interview Chatbot — Team Skill

이 파일은 모든 팀원의 코딩 에이전트가 자동으로 읽는 공통 규칙 파일이다. 작업 시작 전 반드시 이 파일과 README.md를 읽어라.

## 레포지토리

git@github.com:kim-jeongwoo/AX-ai-english-interview-chatbot.git

## 브랜치 규칙

작업 시작 전:
```
git checkout dev
git pull origin dev
git checkout -b feat/<내 브랜치>
```

작업 완료 후:
```
git add .
git commit -m "[파트] 작업내용"
git push origin feat/<내 브랜치>
```

## 브랜치 이름

- 이다경: feat/frontend
- 이혜원: feat/stt
- 원민재: feat/ai-prompt
- 김채원: feat/cefr-doc
- 정수현: feat/question-pool
- 조장: feat/infra

## 절대 금지

- API 키 커밋 (.env 파일은 .gitignore에 포함됨)
- 자기 담당 폴더 외 파일 수정 (필요 시 조장에게 확인)
- dev 브랜치에 직접 push

## 폴더 구조

README.md 참고
