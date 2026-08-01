# 이다경 — Claude Code 작업 지시문

브랜치: `dagyeong-ui` | dev로 PR 올리기

## 작업 1: 결과화면 9개 영역 막대 그래프

`app/results/page.tsx`에 score_breakdown 시각화 추가.
타입: fluency/content_organization/grammar/complexity/vocabulary/pronunciation/response_length/speech_rate/intonation (모두 number)
외부 라이브러리 없이 Tailwind CSS 수평 막대로 구현.
색상: 85↑ emerald, 70↑ blue, 미만 orange.
영역명 한국어: 유창성(20%) 내용구성(20%) 문법(15%) 문장복잡도(15%) 어휘다양성(10%) 발음(10%) 응답길이(5%) 말속도(3%) 억양(2%)

## 작업 2: 반응형 UI (모바일 깨짐 수정)

현재 데스크탑 전용 → 모바일/태블릿 대응.
interview/page.tsx: 웹캠패널 모바일에서 상단배치, 녹음버튼 더 크게.
results/page.tsx: 총점+CEFR 모바일 세로배치, 강점/개선점 1열.
admin/page.tsx: 설정영역 모바일 세로배치.
기준: sm(640px미만)=모바일, lg(1024px↑)=데스크탑.

## 작업 3: 채용담당자 결과 조회 화면

admin/page.tsx 하단에 완료 세션 목록 추가.
GET /api/interview/sessions 호출 → 면접자명+응시일+CEFR배지+총점 표시.
클릭시 /api/interview/{id}/result 상세 표시.
합격(B1↑)=초록 배지, 탈락=빨강 배지.
