# 서비스 실행 가이드

## Claude Code에 아래 내용을 그대로 붙여넣으세요.

---

```
아래 작업을 순서대로 실행해줘.

## 1. 레포 클론 및 dev 브랜치 이동
git clone git@github.com:kim-jeongwoo/AX-ai-english-interview-chatbot.git 2>/dev/null || true
cd AX-ai-english-interview-chatbot
git checkout dev && git pull origin dev

## 2. OS 확인 후 아래 단계에서 OS에 맞는 명령어 사용
uname 2>/dev/null && echo "MAC/LINUX" || echo "WINDOWS"

## 3. 백엔드 가상환경 및 패키지 설치
cd backend
# Mac/Linux:
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt
# Windows:
python -m venv venv && venv\Scripts\activate && pip install -r requirements.txt

## 4. .env 파일 생성
backend/.env 파일이 없으면 아래 내용으로 만들어줘.
GEMINI_API_KEY는 https://aistudio.google.com/app/apikey 에서 발급받아서 넣으라고 안내해줘.

GEMINI_API_KEY=여기에_Gemini_API_키_입력
SECRET_KEY=<openssl rand -hex 32 으로 생성한 값을 넣으세요>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

## 5. 백엔드 실행 (백그라운드)
# Mac/Linux:
nohup python3 -m uvicorn app:app --reload --port 8000 > /tmp/backend.log 2>&1 &
# Windows (PowerShell):
Start-Job { python -m uvicorn app:app --reload --port 8000 }

3초 기다린 후 http://localhost:8000/docs 에 200 응답 오는지 확인해줘.

## 6. 프론트엔드 실행
cd ..
npm install
npm run dev

## 7. 완료 안내
모든 실행이 완료되면 아래를 출력해줘:

실행 완료!
브라우저에서 http://localhost:3000 접속하세요.

계정 안내:
- 채용담당자 계정으로 로그인 -> 관리자 화면(질문 설정). 데모 계정은 요청 시 제공
- 면접자: 아무 이메일/비밀번호 -> 면접 화면

문제 발생 시:
- 백엔드 로그 확인: cat /tmp/backend.log
- GEMINI_API_KEY 확인: backend/.env 파일
- 8000 포트 충돌 시: lsof -ti:8000 | xargs kill -9
```

---

## 주의사항
- `.env` 파일은 절대 깃허브에 올리지 마세요. (`.gitignore`에 포함됨)
- 백엔드(8000포트)와 프론트(3000포트) 둘 다 실행 중이어야 서비스가 동작합니다.
- 터미널을 닫으면 백엔드가 종료됩니다. 재시작 시 5번 단계부터 다시 실행하세요.
