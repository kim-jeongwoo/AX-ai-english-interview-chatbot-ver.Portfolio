# AI English Interview API 명세서

> 프론트엔드(Next.js) 연동용. 이 문서만 보고 fetch 코드를 작성할 수 있도록 작성되었습니다.

---

## 서버 기본 정보

| 항목 | 값 |
|---|---|
| Base URL | `http://localhost:8000` |
| Content-Type | `application/json` (STT는 `multipart/form-data`) |
| 공통 에러 형식 | `{ "detail": "에러 메시지" }` |

---

## 엔드포인트

### 1. POST `/api/stt` — 음성 → 텍스트 변환

> **연결 위치:** `stopRecording()` 이후 호출

#### 요청

- Content-Type: `multipart/form-data`
- 필드명: `audio`
- 지원 형식: `webm`, `wav`, `mp3`, `m4a`, `ogg`, `flac`
- 최대 크기: 25MB

#### 응답

```json
{
  "text": "I have three years of experience in global sales."
}
```

#### fetch 예시

```javascript
async function sendAudioToSTT(audioBlob) {
  const formData = new FormData();
  formData.append("audio", audioBlob, "recording.webm");

  const res = await fetch("http://localhost:8000/api/stt", {
    method: "POST",
    body: formData,
    // Content-Type 헤더 직접 지정 금지 — FormData가 자동으로 설정함
  });

  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail);
  }

  const data = await res.json();
  return data.text; // "변환된 텍스트"
}
```

---

### 2. POST `/api/question` — AI 꼬리질문 생성

> **연결 위치:** `handleNext()` 이전 호출

#### 요청

```json
{
  "answer": "I have 3 years of experience in global sales.",
  "question_index": 0,
  "previous_qa": [
    {
      "question": "Tell me about yourself.",
      "answer": "I have 3 years of experience in global sales."
    }
  ]
}
```

| 필드 | 타입 | 설명 |
|---|---|---|
| `answer` | string | STT로 변환된 현재 답변 텍스트 |
| `question_index` | number | 현재 질문 순서 (0부터 시작) |
| `previous_qa` | array | 이전 Q&A 이력. 첫 질문이면 빈 배열 `[]` |

#### 응답

```json
{
  "question": "Could you elaborate on the types of products you've sold globally?"
}
```

#### fetch 예시

```javascript
async function getNextQuestion(answer, questionIndex, previousQA) {
  const res = await fetch("http://localhost:8000/api/question", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      answer: answer,
      question_index: questionIndex,
      previous_qa: previousQA, // [{ question: "...", answer: "..." }, ...]
    }),
  });

  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail);
  }

  const data = await res.json();
  return data.question; // "생성된 영어 질문"
}
```

---

### 3. POST `/api/evaluate` — CEFR 기반 영어 말하기 평가

> **연결 위치:** 마지막 질문 답변 완료 후, `/results` 페이지 이동 전 호출

#### 요청

```json
{
  "qa_list": [
    {
      "question": "Tell me about yourself.",
      "answer": "I have 3 years of experience in global sales."
    },
    {
      "question": "Could you elaborate on the types of products you've sold?",
      "answer": "I mainly sold SaaS products to enterprise clients in Southeast Asia."
    }
  ]
}
```

| 필드 | 타입 | 설명 |
|---|---|---|
| `qa_list` | array | 전체 인터뷰 Q&A 목록 |
| `qa_list[].question` | string | 질문 텍스트 |
| `qa_list[].answer` | string | 답변 텍스트 |

#### 응답

```json
{
  "total_score": 82,
  "cefr_grade": "B2",
  "cefr_label": "Upper Intermediate",
  "evaluations": [
    {
      "question": "Tell me about yourself.",
      "score": 80,
      "feedback": "The answer is clear and grammatically correct, but could include more detail."
    },
    {
      "question": "Could you elaborate on the types of products you've sold?",
      "score": 84,
      "feedback": "Good use of business vocabulary. Well-structured response."
    }
  ],
  "strengths": "Clear communication with accurate grammar and appropriate business vocabulary.",
  "weaknesses": "Answers tend to be brief. More elaboration with specific examples would strengthen responses."
}
```

| 필드 | 타입 | 설명 |
|---|---|---|
| `total_score` | number | 전체 점수 (0–100) |
| `cefr_grade` | string | CEFR 등급 (`A1` / `A2` / `B1` / `B2` / `C1` / `C2`) |
| `cefr_label` | string | 등급 한글 풀이 (`Upper Intermediate` 등) |
| `evaluations` | array | 질문별 점수 및 피드백 |
| `strengths` | string | 전체 강점 요약 |
| `weaknesses` | string | 전체 약점 및 개선점 요약 |

#### fetch 예시

```javascript
async function evaluateInterview(qaList) {
  const res = await fetch("http://localhost:8000/api/evaluate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ qa_list: qaList }),
    // qaList 형태: [{ question: "...", answer: "..." }, ...]
  });

  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail);
  }

  return await res.json();
  // { total_score, cefr_grade, cefr_label, evaluations, strengths, weaknesses }
}
```

---

## 에러 응답 형식

모든 에러는 동일한 형식으로 반환됩니다.

```json
{
  "detail": "에러 메시지"
}
```

| 상태 코드 | 원인 | 예시 |
|---|---|---|
| `400` | 잘못된 요청 (파일 없음, 빈 파일, 지원하지 않는 형식, qa_list 비어 있음) | `"음성 파일이 없습니다."` |
| `500` | 서버 환경 설정 오류 (API 키 누락) | `"GEMINI_API_KEY가 설정되지 않았습니다."` |
| `502` | 외부 AI API 호출 실패 (Gemini 서버 오류) | `"Gemini API 호출 실패: ..."` |

#### 에러 처리 예시

```javascript
try {
  const question = await getNextQuestion(answer, index, history);
} catch (err) {
  console.error("질문 생성 실패:", err.message);
  // 사용자에게 재시도 안내 또는 fallback 처리
}
```

---

## 전체 인터뷰 플로우

```
1. 질문 표시
        ↓
2. 사용자 음성 녹음
        ↓
3. stopRecording() → POST /api/stt → answer 텍스트 획득
        ↓
4. POST /api/question → 다음 질문 획득 (마지막 질문이면 skip)
        ↓
5. handleNext() → 다음 질문으로 이동
        ↓
   (1~5 반복)
        ↓
6. 마지막 답변 완료 → POST /api/evaluate → 평가 결과 획득
        ↓
7. /results 페이지로 이동 (평가 결과 전달)
```
