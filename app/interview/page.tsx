"use client";

import { useState, useEffect, useMemo, useRef, useCallback } from "react";
// 주의: 이 페이지의 startRecording/stopRecording(마이크 녹음)과 이름이 겹쳐 별칭 사용
import {
  isScreenSharing,
  setOnShareEnded,
  startRecording as startScreenRecording,
  stopRecording as stopScreenRecording,
} from "@/lib/recording";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "https://ax-api.vocal-fit.com";

// 질문 텍스트 표시 여부 (기본 숨김 — 듣기 중심 면접. 개발/검증 시 true)
const SHOW_QUESTION_TEXT = process.env.NEXT_PUBLIC_SHOW_QUESTION_TEXT === "true";
// 개발용: 질문/답변 한국어 해석 표시 (실서비스 false — 검증 편의 기능)
const DEV_KOREAN_HINTS = process.env.NEXT_PUBLIC_DEV_KOREAN_HINTS === "true";
// 꼬리질문/공통질문 구분 표시 여부 (기본 숨김 — 면접자에게는 모두 "다음 질문")
const SHOW_FOLLOWUP_INDICATOR = process.env.NEXT_PUBLIC_SHOW_FOLLOWUP_INDICATOR === "true";

// TTS 보이스 성별 추정용 이름 힌트 (브라우저별 보이스 이름 기반 휴리스틱)
const FEMALE_VOICE_HINTS = ["female", "samantha", "victoria", "karen", "moira", "tessa", "zira", "susan", "hazel", "aria", "jenny", "michelle", "ava", "allison", "joanna", "salli", "kimberly", "ivy"];
const MALE_VOICE_HINTS = ["male", "alex", "daniel", "david", "mark", "tom", "guy", "christopher", "eric", "ryan", "matthew", "joey", "justin", "brian"];
// 기계음이 심한 보이스 제외 (macOS novelty 계열, eSpeak, Fred 등)
const EXCLUDED_VOICE_HINTS = ["fred", "albert", "ralph", "zarvox", "trinoids", "whisper", "bells", "boing", "bubbles", "cellos", "bad news", "good news", "organ", "jester", "junior", "wobble", "espeak", "robot"];
const SAMPLE_ANSWERS: Record<string, string> = {
  A1: "I work in marketing. I like my job.",
  A2: "I have two years experience in marketing.",
  B1: "I have three years in global marketing and worked with international clients.",
  B2: "I have three years in global marketing working with clients across Southeast Asia on product launches.",
  C1: "Over three years I led cross-functional marketing initiatives with international stakeholders.",
  C2: "My background spans three years of global marketing leadership orchestrating multi-market launches.",
};
const SAMPLE_GRADES = ["A2", "B1", "B2", "C1"] as const;
const SAMPLE_GRADE_BUTTON_CLASSES: Record<(typeof SAMPLE_GRADES)[number], string> = {
  A2: "bg-gray-200 text-gray-700",
  B1: "bg-info/10 text-info",
  B2: "bg-brand-tint text-brand",
  C1: "bg-purple-100 text-purple-700",
};

type CameraStatus = "pending" | "granted" | "denied" | "unavailable";
type MicStatus = "idle" | "recording" | "denied" | "unavailable";
type SttStatus = "idle" | "loading" | "done" | "error";
type SampleAnswers = Record<string, string>;
type QuestionType = "common" | "followup";

interface QAPair {
  question: string;
  answer: string;
}

interface QuestionOption {
  questionEN: string;
  questionKR?: string | null;
  question_id?: string | null;
}

interface FollowupQuestionResponse {
  question: string;
  record_id?: number;
  type?: "main" | "followup" | "none";
  parent_index?: number | null;
  question_id?: string | null;
  question_ko?: string | null;
}

interface QuestionSample {
  question?: string;
  samples?: SampleAnswers;
}

function formatTime(sec: number) {
  const m = Math.floor(sec / 60).toString().padStart(2, "0");
  const s = (sec % 60).toString().padStart(2, "0");
  return `${m}:${s}`;
}

export default function InterviewPage() {
  const [testGrade, setTestGrade] = useState<string>("B1");
  const [testCustomText, setTestCustomText] = useState<string>("");
  const [questionSamples, setQuestionSamples] = useState<Record<string, QuestionSample>>({});
  // 현재 질문에 실제로 답하는 LLM 생성 샘플 (질문 텍스트 키 캐시) — 고정 더미 대체
  const [llmSamples, setLlmSamples] = useState<Record<string, SampleAnswers>>({});
  const [sampleLoading, setSampleLoading] = useState(false);

  // ── 기존 상태 ──────────────────────────────────────────
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isRecording, setIsRecording] = useState(false);
  const [answered, setAnswered] = useState<boolean[]>([]);
  const [cameraStatus, setCameraStatus] = useState<CameraStatus>(() =>
    typeof navigator !== "undefined" && !navigator.mediaDevices?.getUserMedia
      ? "unavailable"
      : "pending"
  );
  const [micStatus, setMicStatus] = useState<MicStatus>("idle");
  const [recordings, setRecordings] = useState<(Blob | null)[]>([]);
  const [recordingSeconds, setRecordingSeconds] = useState(0);

  // ── API 연동 상태 ──────────────────────────────────────
  const [questions, setQuestions] = useState<string[]>([]);
  const [sttResults, setSttResults] = useState<(string | null)[]>([]);
  const [sttStatus, setSttStatus] = useState<SttStatus>("idle");
  const [sttError, setSttError] = useState<string | null>(null);
  const [questionGenLoading, setQuestionGenLoading] = useState(false);
  const [isEvaluating, setIsEvaluating] = useState(false);
  const [evalProgress, setEvalProgress] = useState(0);
  const [interviewDone, setInterviewDone] = useState(false);
  const [questionTypes, setQuestionTypes] = useState<QuestionType[]>([]);
  // 개발용 한국어 힌트: 슬롯별 질문 해석(풀 데이터) / 답변 해석(로컬 LLM 번역)
  const [questionKos, setQuestionKos] = useState<(string | null)[]>([]);
  const [answerKos, setAnswerKos] = useState<(string | null)[]>([]);
  const [followupBannerVisible, setFollowupBannerVisible] = useState(false);
  const followupBannerTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // ── Refs (비동기 콜백에서 최신 값 참조용) ──────────────
  const sessionIdRef = useRef<number | null>(null);
  const questionsRef = useRef<string[]>([]);
  const questionTypesRef = useRef<QuestionType[]>([]);
  const previousQARef = useRef<QAPair[]>([]);
  // 슬롯별 question_id (pool 질문/FUQ id, 규칙·LLM 생성 질문은 null) — 꼬리질문 체인 조회용
  const questionIdsRef = useRef<(string | null)[]>([]);

  const videoRef = useRef<HTMLVideoElement>(null);
  // 진행 현황 카드 내 자동 스크롤: 현재 질문 행이 항상 보이게
  const currentProgressRowRef = useRef<HTMLDivElement>(null);
  // 치팅 이벤트 버퍼 — 주기적으로 서버에 배치 전송 (면접자 화면에는 아무 표시 없음)
  const cheatBufferRef = useRef<string[]>([]);
  const lastCheatAtRef = useRef<Record<string, number>>({});
  // 답변 소요 시간: 질문 등장 시각 기준, 답변 제출 시 슬롯별 초 기록
  const questionShownAtRef = useRef<number>(0);
  const answerSecondsRef = useRef<(number | null)[]>([]);
  // 채점 실측용 STT 지표 (음성 답변만): 오디오 길이/발음 신뢰도/감지 언어
  const audioMetricsRef = useRef<({ seconds: number | null; logprob: number | null; lang: string | null } | null)[]>([]);
  // 전문용어 교정 전 원본 전사 (교정이 있었던 답변만) — 결과 저장 시 answer_raw로 동봉
  const sttRawRef = useRef<(string | null)[]>([]);
  // 면접 전체 누적 시간 (헤더 표시용, 1초 간격 갱신)
  const [totalSeconds, setTotalSeconds] = useState(0);
  const cameraStreamRef = useRef<MediaStream | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const audioStreamRef = useRef<MediaStream | null>(null);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    const blockInInput = (e: Event) => {
      const target = e.target as HTMLElement;
      if (target.tagName === "INPUT" || target.tagName === "TEXTAREA") {
        e.preventDefault();
      }
    };
    const blockContextMenuInInput = (e: Event) => {
      const target = e.target as HTMLElement;
      if (target.tagName === "INPUT" || target.tagName === "TEXTAREA") {
        e.preventDefault();
      }
    };

    document.addEventListener("contextmenu", blockContextMenuInInput);
    document.addEventListener("paste", blockInInput);
    document.addEventListener("copy", blockInInput);
    document.addEventListener("cut", blockInInput);
    return () => {
      document.removeEventListener("contextmenu", blockContextMenuInInput);
      document.removeEventListener("paste", blockInInput);
      document.removeEventListener("copy", blockInInput);
      document.removeEventListener("cut", blockInInput);
    };
  }, []);

  // questions 상태 → ref 동기화
  useEffect(() => {
    questionsRef.current = questions;
  }, [questions]);

  useEffect(() => {
    questionTypesRef.current = questionTypes;
  }, [questionTypes]);

  const answeredRef = useRef<boolean[]>([]);
  useEffect(() => {
    answeredRef.current = answered;
  }, [answered]);

  // 메인 질문 -> 꼬리질문으로 전환되는 순간 짧게 안내 배너를 띄운다 (자동 소멸)
  // SHOW_FOLLOWUP_INDICATOR=false면 면접자에게 꼬리질문임을 드러내지 않는다 (기능 보존, flag로 복원)
  const notifyFollowupReady = () => {
    if (!SHOW_FOLLOWUP_INDICATOR) return;
    setFollowupBannerVisible(true);
    if (followupBannerTimerRef.current) clearTimeout(followupBannerTimerRef.current);
    followupBannerTimerRef.current = setTimeout(() => setFollowupBannerVisible(false), 4000);
  };

  // ── 질문 TTS (Web Speech API) ──────────────────────────
  // 세션 시작 시 남/여 보이스 중 랜덤 선택해 세션 내내 유지. 미지원 브라우저는
  // 질문 텍스트를 폴백으로 표시한다.
  const [ttsSpeaking, setTtsSpeaking] = useState(false);
  const [ttsSupported, setTtsSupported] = useState(true);
  const ttsVoiceRef = useRef<SpeechSynthesisVoice | null>(null);
  const ttsGenderRef = useRef<"male" | "female">(Math.random() < 0.5 ? "male" : "female");
  const spokenKeysRef = useRef<Set<string>>(new Set());

  useEffect(() => {
    if (typeof window === "undefined" || !window.speechSynthesis) {
      setTtsSupported(false);
      return;
    }
    const pickVoice = () => {
      const voices = window.speechSynthesis.getVoices();
      const en = voices.filter(
        (v) =>
          v.lang?.toLowerCase().startsWith("en") &&
          !EXCLUDED_VOICE_HINTS.some((h) => v.name.toLowerCase().includes(h))
      );
      if (!en.length) return;
      const hints = ttsGenderRef.current === "female" ? FEMALE_VOICE_HINTS : MALE_VOICE_HINTS;
      const byGender = en.filter((v) => hints.some((h) => v.name.toLowerCase().includes(h)));
      // 자연스러운 보이스 우선(Google/Natural/Enhanced/Premium) → en-US → 아무 영어 보이스
      const natural = (list: SpeechSynthesisVoice[]) =>
        list.find((v) => /google|natural|enhanced|premium|neural/i.test(v.name));
      ttsVoiceRef.current =
        natural(byGender) ?? byGender.find((v) => v.lang === "en-US") ?? byGender[0] ??
        natural(en) ?? en.find((v) => v.lang === "en-US") ?? en[0];
    };
    pickVoice();
    window.speechSynthesis.addEventListener("voiceschanged", pickVoice);
    return () => {
      window.speechSynthesis.removeEventListener("voiceschanged", pickVoice);
      window.speechSynthesis.cancel();
    };
  }, []);

  const speakQuestion = useCallback((text: string) => {
    if (typeof window === "undefined" || !window.speechSynthesis || !text) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = "en-US";
    if (ttsVoiceRef.current) utter.voice = ttsVoiceRef.current;
    utter.rate = 0.95;
    utter.onstart = () => setTtsSpeaking(true);
    utter.onend = () => setTtsSpeaking(false);
    utter.onerror = () => setTtsSpeaking(false);
    window.speechSynthesis.speak(utter);
  }, []);

  // 진행 현황: 현재 질문 행으로 자동 스크롤 (카드 내부 스크롤만 이동)
  useEffect(() => {
    currentProgressRowRef.current?.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }, [currentIndex, questions.length]);

  // 답변 소요 시간: 질문이 화면에 등장한 시점부터 카운트 시작
  useEffect(() => {
    if (questions[currentIndex]) questionShownAtRef.current = Date.now();
  }, [currentIndex, questions]);

  // 면접 전체 누적 시간 — 질문 로드 후 1초 간격, 완료 시 정지
  useEffect(() => {
    if (questions.length === 0 || interviewDone) return;
    const startedAt = Date.now() - totalSeconds * 1000;
    const t = setInterval(() => setTotalSeconds(Math.floor((Date.now() - startedAt) / 1000)), 1000);
    return () => clearInterval(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [questions.length > 0, interviewDone]);

  const recordAnswerSeconds = (capturedIndex: number) => {
    const secs = Math.max(1, Math.round((Date.now() - questionShownAtRef.current) / 1000));
    answerSecondsRef.current[capturedIndex] = secs;
  };

  // ── Phase 6: 치팅 이벤트 감지 + 화면 녹화 ────────────────
  // 감지 한계(설계 문서 참고): 브라우저 이벤트만 감지 가능 — 다른 앱에서의
  // 복사/클립보드 변화는 감지할 수 없다. 면접자 화면에는 어떤 표시도 하지 않는다.
  const pushCheat = useCallback((type: string) => {
    // 같은 유형 1초 내 중복(blur+visibilitychange 동시 발화 등)은 1회로 센다
    const now = Date.now();
    if (now - (lastCheatAtRef.current[type] ?? 0) < 1000) return;
    lastCheatAtRef.current[type] = now;
    cheatBufferRef.current.push(type);
  }, []);

  const flushCheatEvents = useCallback(async (useBeacon = false) => {
    const sid = sessionIdRef.current;
    if (!sid || cheatBufferRef.current.length === 0) return;
    const events = cheatBufferRef.current.splice(0);
    const url = `${API_BASE}/api/interview/${sid}/cheat-events`;
    const payload = JSON.stringify({ events });
    try {
      if (useBeacon && navigator.sendBeacon) {
        navigator.sendBeacon(url, new Blob([payload], { type: "application/json" }));
      } else {
        await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: payload });
      }
    } catch {
      /* 전송 실패 시 이벤트 유실 허용 (면접 흐름 우선) */
    }
  }, []);

  useEffect(() => {
    if (interviewDone) return;

    const onMouseLeave = () => pushCheat("pointer_left");
    const onVisibility = () => {
      if (document.hidden) pushCheat("focus_lost");
    };
    const onBlur = () => pushCheat("focus_lost");
    const onCopy = () => {
      // 실제 선택된 내용이 있어 클립보드에 복사가 일어난 경우만 카운트
      const sel = window.getSelection()?.toString() ?? "";
      const target = document.activeElement?.tagName;
      const blockedInInput = target === "INPUT" || target === "TEXTAREA"; // 입력창 복사는 차단됨
      if (sel.trim() && !blockedInInput) pushCheat("copy");
    };
    const onPaste = (e: ClipboardEvent) => {
      // 클립보드에 실제 텍스트가 있는 붙여넣기 시도만 카운트 (빈 Ctrl+V 제외)
      if ((e.clipboardData?.getData("text") ?? "").trim()) pushCheat("paste");
    };
    const onPageHide = () => void flushCheatEvents(true);

    document.documentElement.addEventListener("mouseleave", onMouseLeave);
    document.addEventListener("visibilitychange", onVisibility);
    window.addEventListener("blur", onBlur);
    document.addEventListener("copy", onCopy);
    document.addEventListener("paste", onPaste);
    window.addEventListener("pagehide", onPageHide);
    const interval = setInterval(() => void flushCheatEvents(), 10000);

    // 화면 녹화: ready 페이지에서 시작한 공유가 살아 있으면 녹화 시작,
    // 면접 중 공유가 끊기면 치팅 이벤트로 기록
    if (isScreenSharing()) {
      startScreenRecording();
      setOnShareEnded(() => pushCheat("screen_share_stopped"));
    }

    return () => {
      document.documentElement.removeEventListener("mouseleave", onMouseLeave);
      document.removeEventListener("visibilitychange", onVisibility);
      window.removeEventListener("blur", onBlur);
      document.removeEventListener("copy", onCopy);
      document.removeEventListener("paste", onPaste);
      window.removeEventListener("pagehide", onPageHide);
      clearInterval(interval);
      void flushCheatEvents();
    };
  }, [interviewDone, pushCheat, flushCheatEvents]);

  // 질문이 화면에 등장하면 1회 자동 재생 ([다시 듣기]는 수동 재생)
  useEffect(() => {
    const q = questions[currentIndex];
    if (!q || !ttsSupported) return;
    const key = `${currentIndex}|${q}`;
    if (spokenKeysRef.current.has(key)) return;
    spokenKeysRef.current.add(key);
    speakQuestion(q);
  }, [currentIndex, questions, ttsSupported, speakQuestion]);

  useEffect(() => {
    return () => {
      if (followupBannerTimerRef.current) clearTimeout(followupBannerTimerRef.current);
    };
  }, []);

  // 진행현황 리스트용 표시 라벨("1", "1-1", "1-2", "2"...) — questionTypes의 로컬 배열
  // 위치를 그대로 이용한다. 꼬리질문은 항상 자기 부모 메인 질문 바로 다음 슬롯에
  // splice로 끼워지므로(handleTestInput/runSttAndQuestion), 연속된 배열 그룹만으로
  // 부모-자식 관계를 정확히 복원할 수 있다 — 서버의 parent_index(원본 배치 기준
  // 0-based 인덱스)는 splice로 계속 밀리는 이 배열의 인덱스 체계와 다르므로 그대로
  // 대입하면 어긋난다.
  const questionDisplayLabels = useMemo(() => {
    const labels: string[] = [];
    let mainSeq = 0;
    let subSeq = 0;
    questionTypes.forEach((type) => {
      if (type === "followup") {
        subSeq += 1;
        labels.push(`${mainSeq}-${subSeq}`);
      } else {
        mainSeq += 1;
        subSeq = 0;
        labels.push(`${mainSeq}`);
      }
    });
    return labels;
  }, [questionTypes]);

  // ── 세션 생성 + 질문 풀 로드 ─────────────────────────────
  useEffect(() => {
    async function initSession() {
      try {
        const token = localStorage.getItem("authToken");
        // 신원은 탭 스냅샷(sessionStorage) 우선 — 다른 탭의 관리자 로그인이
        // localStorage를 덮어써도 이 탭의 면접자 신원이 유지된다.
        // 채용담당자 본인 테스트는 익명(null) 귀속.
        const role = sessionStorage.getItem("userRole") ?? localStorage.getItem("userRole");
        const userId = role === "interviewee"
          ? (sessionStorage.getItem("userId") ?? localStorage.getItem("userId"))
          : null;
        const res = await fetch(`${API_BASE}/api/interview/session`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...(token ? { Authorization: `Bearer ${token}` } : {}),
          },
          body: JSON.stringify({ interviewee_id: userId ? parseInt(userId) : null }),
        });
        if (!res.ok) throw new Error(`세션 생성 실패: ${res.status}`);
        const data = (await res.json()) as { session_id: number };
        sessionIdRef.current = data.session_id;
        localStorage.setItem("interviewSessionId", String(data.session_id));
        const jobRole = localStorage.getItem("interviewJobRole") || "";
        const qRes = await fetch(
          `${API_BASE}/api/questions/select?session_id=${data.session_id}&job_role=${encodeURIComponent(jobRole)}`
        );
        if (qRes.ok) {
          const qData = (await qRes.json()) as { questions: QuestionOption[] };
          const qs = qData.questions.map((q) => q.questionEN);
          setQuestions(qs);
          questionsRef.current = qs;
          questionIdsRef.current = qData.questions.map((q) => q.question_id ?? null);
          setQuestionKos(qData.questions.map((q) => q.questionKR ?? null));
          setAnswerKos(Array(qs.length).fill(null));
          const initialTypes: QuestionType[] = Array(qs.length).fill("common");
          setQuestionTypes(initialTypes);
          questionTypesRef.current = initialTypes;
          setAnswered(Array(qs.length).fill(false));
          setRecordings(Array(qs.length).fill(null));
          setSttResults(Array(qs.length).fill(null));
          const sRes = await fetch(`${API_BASE}/api/questions/samples`);
          if (sRes.ok) {
            const sData = (await sRes.json()) as Record<string, QuestionSample>;
            setQuestionSamples(sData);
          }
        }
      } catch (e) {
        console.error("초기화 실패:", e);
      }
    }
    initSession();
  }, []);
  // ── 카메라 초기화 ──────────────────────────────────────
  useEffect(() => {
    if (!navigator.mediaDevices?.getUserMedia) {
      return;
    }
    let cancelled = false;
    // 이전 화면(장치 테스트)에서 쓰던 카메라가 완전히 해제되기 전에 재요청하면
    // 일부 웹캠에서 권한은 성공해도 검은 화면만 나오는 경우가 있어 짧게 지연 후 요청한다.
    const timer = setTimeout(() => {
      navigator.mediaDevices
        .getUserMedia({ video: true, audio: false })
        .then((stream) => {
          if (cancelled) {
            stream.getTracks().forEach((t) => t.stop());
            return;
          }
          cameraStreamRef.current = stream;
          if (videoRef.current) videoRef.current.srcObject = stream;
          setCameraStatus("granted");
        })
        .catch((err: DOMException) => {
          if (cancelled) return;
          setCameraStatus(
            err.name === "NotAllowedError" || err.name === "PermissionDeniedError"
              ? "denied"
              : "unavailable"
          );
        });
    }, 350);
    return () => {
      cancelled = true;
      clearTimeout(timer);
      cameraStreamRef.current?.getTracks().forEach((t) => t.stop());
    };
  }, []);

  // ── 언마운트 정리 ──────────────────────────────────────
  useEffect(() => {
    return () => {
      audioStreamRef.current?.getTracks().forEach((t) => t.stop());
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, []);

  // ── 개발용: 한국어 해석 (로컬 LLM 번역, 실패해도 흐름 무영향) ──
  async function fetchKoreanForDev(text: string): Promise<string | null> {
    if (!DEV_KOREAN_HINTS) return null;
    try {
      const res = await fetch(`${API_BASE}/api/translate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      if (!res.ok) return null;
      const data = (await res.json()) as { korean: string };
      return data.korean || null;
    } catch {
      return null; /* 힌트 기능 — 조용히 무시 */
    }
  }

  async function translateAnswerForDev(answer: string, capturedIndex: number) {
    const ko = await fetchKoreanForDev(answer);
    if (!ko) return;
    setAnswerKos((prev) => {
      const next = [...prev];
      next[capturedIndex] = ko;
      return next;
    });
  }

  // 규칙/Gemini 생성 꼬리질문은 한국어 원문이 없어 번역으로 해석을 채운다
  async function translateQuestionForDev(question: string, slotIndex: number) {
    const ko = await fetchKoreanForDev(question);
    if (!ko) return;
    setQuestionKos((prev) => {
      const next = [...prev];
      next[slotIndex] = ko;
      return next;
    });
  }

  // 슬롯 배열 조작 헬퍼 — questions/ids/types/answered/recordings/stt/한국어 힌트 동시 갱신
  function insertSlot(at: number, qData: FollowupQuestionResponse) {
    setQuestions((prev) => {
      const next = [...prev];
      next.splice(at, 0, qData.question);
      questionsRef.current = next;
      return next;
    });
    questionIdsRef.current = (() => {
      const next = [...questionIdsRef.current];
      next.splice(at, 0, qData.question_id ?? null);
      return next;
    })();
    setQuestionTypes((prev) => {
      const next = [...prev];
      next.splice(at, 0, "followup");
      questionTypesRef.current = next;
      return next;
    });
    setAnswered((prev) => { const next = [...prev]; next.splice(at, 0, false); return next; });
    setRecordings((prev) => { const next = [...prev]; next.splice(at, 0, null); return next; });
    setSttResults((prev) => { const next = [...prev]; next.splice(at, 0, null); return next; });
    setQuestionKos((prev) => { const next = [...prev]; next.splice(at, 0, qData.question_ko ?? null); return next; });
    setAnswerKos((prev) => { const next = [...prev]; next.splice(at, 0, null); return next; });
  }

  function removeSlot(at: number) {
    setQuestions((prev) => { const next = [...prev]; next.splice(at, 1); questionsRef.current = next; return next; });
    questionIdsRef.current = (() => { const next = [...questionIdsRef.current]; next.splice(at, 1); return next; })();
    setQuestionTypes((prev) => { const next = [...prev]; next.splice(at, 1); questionTypesRef.current = next; return next; });
    setAnswered((prev) => { const next = [...prev]; next.splice(at, 1); return next; });
    setRecordings((prev) => { const next = [...prev]; next.splice(at, 1); return next; });
    setSttResults((prev) => { const next = [...prev]; next.splice(at, 1); return next; });
    setQuestionKos((prev) => { const next = [...prev]; next.splice(at, 1); return next; });
    setAnswerKos((prev) => { const next = [...prev]; next.splice(at, 1); return next; });
  }

  // ── 개발용: 현재 질문에 맞는 수준별 샘플 답변 (LLM 생성 + 캐시) ──
  // 기존 고정 샘플은 질문과 무관한 재탕이라, 현재 질문에 실제로 답하는 문장을
  // 로컬 LLM으로 만들어 쓴다. 실패 시에만 기존 정적 샘플로 폴백.
  async function handleSampleClick(grade: string) {
    setTestGrade(grade);
    const q = questionsRef.current[currentIndex];
    const cached = llmSamples[q];
    if (cached?.[grade]) {
      setTestCustomText(cached[grade]);
      return;
    }
    setSampleLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/dev/sample-answers`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: q }),
      });
      if (res.ok) {
        const data = (await res.json()) as { samples?: SampleAnswers };
        if (data.samples && data.samples[grade]) {
          setLlmSamples((prev) => ({ ...prev, [q]: data.samples! }));
          setTestCustomText(data.samples[grade]);
          return;
        }
      }
    } catch {
      /* 폴백으로 진행 */
    } finally {
      setSampleLoading(false);
    }
    setTestCustomText(currentSampleAnswers[grade] || SAMPLE_ANSWERS[grade]);
  }

  // ── 꼬리질문 동적 생성 (공통/꼬리질문 답변 공용) ─────────
  // 답변 후 매번 서버에 다음 꼬리질문을 요청한다. 서버가 체인 깊이(min~max 범위)와
  // 답변 내용을 보고 계속/중단을 결정하며, type="none"이면 다음 공통질문으로 진행.
  async function maybeGenerateFollowup(input: string, capturedIndex: number) {
    // 재답변 케이스: 다음 슬롯에 꼬리질문이 이미 있으면 —
    //  - 그 꼬리질문에 이미 답했다면 히스토리를 바꿀 수 없으므로 그대로 둔다
    //  - 아직 답하지 않았다면 새 답변 기준으로 꼬리질문을 다시 뽑아 교체한다
    const nextIsFollowup = questionTypesRef.current[capturedIndex + 1] === "followup";
    const replaceMode = nextIsFollowup && !answeredRef.current[capturedIndex + 1];
    if (nextIsFollowup && !replaceMode) return;

    // 체인 깊이/root 계산: 현재 슬롯에서 뒤로 걸어가 가장 가까운 공통질문을 찾는다
    let rootIndex = capturedIndex;
    let depth = 0;
    while (rootIndex > 0 && questionTypesRef.current[rootIndex] === "followup") {
      rootIndex -= 1;
      depth += 1;
    }
    const rootQuestionId = questionIdsRef.current[rootIndex] ?? null;

    setQuestionGenLoading(true);
    try {
      const qRes = await fetch(`${API_BASE}/api/question`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          answer: input,
          question_index: capturedIndex,
          previous_qa: previousQARef.current.slice(0, -1),
          session_id: sessionIdRef.current,
          is_followup: depth > 0,
          question_id: questionIdsRef.current[capturedIndex] ?? null,
          parent_question_id: rootQuestionId,
          followup_depth: depth,
        }),
      });
      if (qRes.ok) {
        const qData = (await qRes.json()) as FollowupQuestionResponse;
        // type="none" 또는 빈 질문이면 더 물을 것이 없다는 뜻
        if (qData.type !== "followup" || !qData.question) {
          // 재답변에서 "더 물을 것 없음"으로 바뀌면 미답변 꼬리질문을 제거한다
          if (replaceMode) removeSlot(capturedIndex + 1);
          return;
        }
        if (replaceMode) {
          // 미답변 꼬리질문을 새 답변 기준 질문으로 교체
          setQuestions((prev) => {
            const next = [...prev];
            next[capturedIndex + 1] = qData.question;
            questionsRef.current = next;
            return next;
          });
          questionIdsRef.current = (() => {
            const next = [...questionIdsRef.current];
            next[capturedIndex + 1] = qData.question_id ?? null;
            return next;
          })();
          setQuestionKos((prev) => {
            const next = [...prev];
            next[capturedIndex + 1] = qData.question_ko ?? null;
            return next;
          });
        } else {
          insertSlot(capturedIndex + 1, qData);
        }
        // 한국어 원문이 없는 생성 질문은 번역으로 해석 폴백
        if (!qData.question_ko) void translateQuestionForDev(qData.question, capturedIndex + 1);
        notifyFollowupReady();
      }
    } catch (e) {
      console.warn("꼬리질문 생성 실패:", e);
    } finally {
      setQuestionGenLoading(false);
    }
  }

  // ── STT + 꼬리질문 생성 ────────────────────────────────
  async function handleTestInput(customText?: string) {
    // 빈 입력은 답변으로 처리하지 않는다 — 샘플 답변 자동 대체 금지
    const input = (customText ?? testCustomText).trim();
    if (!input) {
      setSttError("답변이 비어 있습니다. 텍스트를 입력하거나 샘플 답변을 선택해주세요.");
      setSttStatus("error");
      return;
    }
    const capturedIndex = currentIndex;
    recordAnswerSeconds(capturedIndex);
    audioMetricsRef.current[capturedIndex] = null; // 텍스트 재답변 시 이전 녹음 지표 무효화
    sttRawRef.current[capturedIndex] = null;
    setSttStatus("done"); setSttError(null);
    setSttResults((p) => { const n=[...p]; n[capturedIndex]=input; return n; });
    const newQA = { question: questionsRef.current[capturedIndex], answer: input };
    previousQARef.current = [...previousQARef.current, newQA];
    setAnswered((p) => { const n=[...p]; n[capturedIndex]=true; return n; });

    void translateAnswerForDev(input, capturedIndex);
    await maybeGenerateFollowup(input, capturedIndex);
  }

  async function runSttAndQuestion(blob: Blob, capturedIndex: number) {
    setSttStatus("loading");
    setSttError(null);

    try {
      // 1) STT — 현재 질문을 함께 보내 전문용어 인식률을 높인다 (initial_prompt 주입)
      const formData = new FormData();
      formData.append("audio", blob, "recording.webm");
      formData.append("question", questionsRef.current[capturedIndex] ?? "");
      const sttRes = await fetch(`${API_BASE}/api/stt`, {
        method: "POST",
        body: formData,
      });
      if (!sttRes.ok) {
        const errBody = await sttRes.json().catch(() => ({}));
        throw new Error(
          errBody.detail ?? `STT 요청 실패 (${sttRes.status})`
        );
      }
      const sttData = await sttRes.json();
      const sttText: string = (sttData.text ?? "").trim();

      // 무음/빈 녹음은 답변으로 처리하지 않는다 — 재녹음 유도
      if (!sttText) {
        setAnswered((prev) => {
          const next = [...prev];
          next[capturedIndex] = false;
          return next;
        });
        setSttError("음성이 인식되지 않았습니다. 마이크를 확인하고 다시 녹음해주세요.");
        setSttStatus("error");
        return;
      }

      recordAnswerSeconds(capturedIndex);
      // 채점 실측 지표 저장 (말속도 WPM·발음 신뢰도·언어 감점용)
      audioMetricsRef.current[capturedIndex] = {
        seconds: sttData.duration_seconds ?? null,
        logprob: sttData.avg_logprob ?? null,
        lang: sttData.detected_language ?? null,
      };
      // 전문용어 교정이 있었으면 원본 전사를 보존 (관리자 원본/교정 비교용)
      sttRawRef.current[capturedIndex] =
        sttData.raw_text && sttData.raw_text !== sttText ? sttData.raw_text : null;
      setSttResults((prev) => {
        const next = [...prev];
        next[capturedIndex] = sttText;
        return next;
      });
      setSttStatus("done");

      // Q&A 이력 갱신
      const newQA: QAPair = {
        question: questionsRef.current[capturedIndex],
        answer: sttText,
      };
      previousQARef.current = [...previousQARef.current, newQA];

      void translateAnswerForDev(sttText, capturedIndex);
      await maybeGenerateFollowup(sttText, capturedIndex);
    } catch (e) {
      const msg = e instanceof Error ? e.message : "알 수 없는 오류";
      setSttError(msg);
      setSttStatus("error");
    }
  }

  // ── 녹음 제어 ──────────────────────────────────────────
  const startRecording = async () => {
    if (!navigator.mediaDevices?.getUserMedia) {
      setMicStatus("unavailable");
      return;
    }
    setSttStatus("idle");
    setSttError(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      audioStreamRef.current = stream;
      audioChunksRef.current = [];

      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;

      mediaRecorder.ondataavailable = (e) => {
        if (e.data.size > 0) audioChunksRef.current.push(e.data);
      };

      const capturedIndex = currentIndex;
      mediaRecorder.onstop = () => {
        const blob = new Blob(audioChunksRef.current, { type: "audio/webm" });

        setRecordings((prev) => {
          const next = [...prev];
          next[capturedIndex] = blob;
          return next;
        });
        setAnswered((prev) => {
          const next = [...prev];
          next[capturedIndex] = true;
          return next;
        });

        audioStreamRef.current?.getTracks().forEach((t) => t.stop());
        audioStreamRef.current = null;

        runSttAndQuestion(blob, capturedIndex);
      };

      mediaRecorder.start(100);
      setIsRecording(true);
      setMicStatus("recording");
      setRecordingSeconds(0);
      timerRef.current = setInterval(
        () => setRecordingSeconds((s) => s + 1),
        1000
      );
    } catch (err) {
      const error = err as DOMException;
      setMicStatus(
        error.name === "NotAllowedError" || error.name === "PermissionDeniedError"
          ? "denied"
          : "unavailable"
      );
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current?.state !== "inactive") {
      mediaRecorderRef.current?.stop();
    }
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
    setIsRecording(false);
    setMicStatus("idle");
  };

  const handleRecord = () => {
    if (isRecording) {
      stopRecording();
      return;
    }
    void startRecording();
  };

  // ── 다음 질문 / 결과 제출 ──────────────────────────────
  const handleNext = async () => {
    if (isRecording) stopRecording();

    if (isLast) {
      setIsEvaluating(true);
      try {
        // 꼬리질문 여부/체인 정보를 함께 보내 결과 화면(들여쓰기·번호)에 저장되게 한다
        const qaList = questionsRef.current
          .map((q, i) => {
            let rootIndex = i;
            while (rootIndex > 0 && questionTypesRef.current[rootIndex] === "followup") rootIndex -= 1;
            const isFu = questionTypesRef.current[i] === "followup";
            const audio = audioMetricsRef.current[i];
            return {
              question: q,
              answer: sttResults[i] ?? "",
              question_id: questionIdsRef.current[i] ?? null,
              parent_question_id: isFu ? questionIdsRef.current[rootIndex] ?? "unknown" : null,
              answer_seconds: answerSecondsRef.current[i] ?? null,
              audio_seconds: audio?.seconds ?? null,
              stt_avg_logprob: audio?.logprob ?? null,
              detected_language: audio?.lang ?? null,
              answer_raw: sttRawRef.current[i] ?? null,
            };
          })
          .filter((qa) => qa.answer.trim() !== "");
        const role = sessionStorage.getItem("userRole") ?? localStorage.getItem("userRole");
        const userId = role === "interviewee"
          ? (sessionStorage.getItem("userId") ?? localStorage.getItem("userId"))
          : null;

        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 180000);
        setEvalProgress(0);
        const progressInterval = setInterval(() => {
          setEvalProgress((prev) => {
            if (prev >= 92) {
              clearInterval(progressInterval);
              return 92;
            }
            const increment = prev < 30 ? 3 : prev < 60 ? 1.5 : prev < 85 ? 0.5 : 0.2;
            return Math.min(prev + increment, 92);
          });
        }, 400);
        const evalRes = await fetch(`${API_BASE}/api/evaluate`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            qa_list: qaList,
            session_id: sessionIdRef.current,
            user_id: userId ? parseInt(userId) : null,
          }),
          signal: controller.signal,
        }).finally(() => {
          clearTimeout(timeoutId);
          clearInterval(progressInterval);
          setEvalProgress(100);
          setTimeout(() => setEvalProgress(0), 500);
        });
        if (evalRes.ok) {
          setInterviewDone(true);
          // 세션 종료 처리: 잔여 치팅 이벤트 전송 + 녹화 종료·업로드 (실패해도 흐름 유지)
          void flushCheatEvents();
          void (async () => {
            try {
              const blob = await stopScreenRecording();
              if (blob && sessionIdRef.current) {
                const form = new FormData();
                form.append("video", blob, `session_${sessionIdRef.current}.webm`);
                await fetch(`${API_BASE}/api/interview/${sessionIdRef.current}/recording`, {
                  method: "POST",
                  body: form,
                });
              }
            } catch {
              /* 녹화 업로드 실패는 면접 완료 흐름을 막지 않는다 */
            }
          })();
        } else {
          console.error("평가 요청 실패:", await evalRes.text());
          alert("평가 저장에 실패했습니다. 다시 시도해주세요.");
        }
      } catch (e) {
        if (e instanceof Error && e.name === "AbortError") {
          alert("평가 시간이 초과됐습니다. 다시 시도해주세요.");
        } else {
          console.error("평가 중 오류:", e);
          alert(
            "평가 요청 중 네트워크 오류가 발생했습니다. 인터넷 연결을 확인한 후 다시 시도해주세요."
          );
        }
      } finally {
        setIsEvaluating(false);
      }
    } else {
      setCurrentIndex((i) => i + 1);
      setTestCustomText("");
      setRecordingSeconds(0);
      setSttStatus("idle");
      setSttError(null);
    }
  };

  const isLast = currentIndex === questions.length - 1;
  const currentBlob = recordings[currentIndex];
  const currentSttResult = sttResults[currentIndex];
  const nextButtonDisabled = sttStatus === "loading" || questionGenLoading || isEvaluating;
  const currentSampleAnswers = (() => {
    const q = questions[currentIndex];
    const qKey = Object.keys(questionSamples).find((key) =>
      questionSamples[key]?.question
        ?.toLowerCase()
        .includes(q?.split(" ")[1]?.toLowerCase() || "")
    );
    return qKey ? questionSamples[qKey]?.samples ?? SAMPLE_ANSWERS : SAMPLE_ANSWERS;
  })();

  // ── 렌더 ───────────────────────────────────────────────
  if (questions.length === 0) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-surface">
        <div className="text-center">
          <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-brand mx-auto mb-4"></div>
          <p className="text-gray-500 text-sm">면접을 준비하는 중입니다...</p>
        </div>
      </div>
    );
  }

  if (isEvaluating) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-surface px-4">
        <div className="w-full max-w-md text-center">
          <div className="text-5xl mb-6">🤖</div>
          <h2 className="text-xl font-bold text-foreground mb-2">AI가 면접을 평가하고 있습니다</h2>
          <p className="text-gray-500 text-sm mb-8">잠시만 기다려주세요. 1~2분 정도 소요됩니다.</p>
          <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden mb-3">
            <div
              className="h-3 rounded-full bg-brand transition-all duration-500"
              style={{ width: `${evalProgress}%` }}
            />
          </div>
          <div className="flex justify-between text-xs text-gray-500 mb-6">
            <span>
              {evalProgress < 30
                ? "답변 분석 중..."
                : evalProgress < 60
                ? "CEFR 기준 채점 중..."
                : evalProgress < 85
                ? "영역별 점수 계산 중..."
                : "결과 정리 중..."}
            </span>
            <span>{Math.round(evalProgress)}%</span>
          </div>
          <p className="text-xs text-gray-400">화면을 닫거나 이동하지 마세요</p>
        </div>
      </div>
    );
  }

  if (interviewDone) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-surface px-4">
        <div className="w-full max-w-md rounded-lg border border-border-subtle bg-white p-10 text-center">
          <div className="mx-auto mb-5 flex h-16 w-16 items-center justify-center rounded-full bg-emerald-100">
            <svg className="h-8 w-8 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <h2 className="mb-2 text-2xl font-bold text-foreground">수고하셨습니다!</h2>
          <p className="mb-1 text-sm text-gray-600">면접이 완료되었습니다.</p>
          <p className="mb-6 text-xs text-gray-400">채용담당자가 결과를 검토한 후 연락드릴 예정입니다.</p>
          <button
            onClick={() => {
              localStorage.removeItem("authToken");
              localStorage.removeItem("userRole");
              localStorage.removeItem("userId");
              window.location.href = "/";
            }}
            className="rounded-md bg-brand px-6 py-2.5 text-sm font-bold text-white hover:bg-brand-hover transition-colors"
          >
            홈으로 돌아가기
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen bg-surface text-foreground flex flex-col overflow-hidden">
      {/* 메인 -> 꼬리질문 전환 안내 토스트 (flag로 노출 제어) */}
      {SHOW_FOLLOWUP_INDICATOR && followupBannerVisible && (
        <div className="fixed top-5 left-1/2 -translate-x-1/2 z-50 flex items-center gap-2 rounded-full bg-emerald-600 px-4 py-2.5 text-sm font-medium text-white shadow-lg">
          <span>🤖</span>
          <span>AI가 답변을 분석해 추가 질문을 준비했어요</span>
        </div>
      )}

      {/* Header */}
      <header className="flex items-center justify-between px-6 py-4 border-b border-border-subtle bg-white shrink-0">
        <span className="text-base font-bold text-brand">🎤 AI 영어 면접</span>
        <span className="flex items-center gap-4 text-sm text-gray-500">
          <span className="font-mono text-gray-600">⏱ {formatTime(totalSeconds)}</span>
          <span>질문 {currentIndex + 1} / {questions.length}</span>
        </span>
      </header>

      <div className="flex flex-1 min-h-0 flex-col lg:flex-row gap-4 p-4 max-w-6xl mx-auto w-full">
        {/* Left: Webcam — fills all available height, largest element on screen */}
        <div className="relative flex-1 min-h-0 rounded-xl border border-gray-100 shadow-sm overflow-hidden bg-black">
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            className={`absolute inset-0 w-full h-full object-cover ${
              cameraStatus === "granted" ? "block" : "hidden"
            }`}
          />
          {cameraStatus === "pending" && (
            <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 text-gray-400">
              <div className="w-8 h-8 border-2 border-gray-600 border-t-brand rounded-full animate-spin" />
              <p className="text-xs">카메라 연결 중...</p>
            </div>
          )}
          {cameraStatus === "denied" && (
            <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 px-5 text-center">
              <div className="text-4xl">🚫</div>
              <p className="text-sm font-semibold text-red-400">카메라 권한이 거부되었습니다</p>
              <p className="text-xs text-gray-400 leading-relaxed">
                브라우저 주소창 자물쇠(🔒) 아이콘 → 카메라{" "}
                <span className="text-gray-200 font-medium">허용</span> → 새로고침
              </p>
            </div>
          )}
          {cameraStatus === "unavailable" && (
            <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 px-5 text-center">
              <div className="text-4xl">📷</div>
              <p className="text-sm font-semibold text-gray-400">카메라를 찾을 수 없습니다</p>
            </div>
          )}

          {/* 카메라 ON/OFF 상태 — 좌상단 오버레이 배지 */}
          <div className="absolute top-4 left-4 flex items-center gap-2 rounded-full bg-black/50 px-3 py-1.5 backdrop-blur-sm">
            <div
              className={`w-2 h-2 rounded-full shrink-0 ${
                isRecording
                  ? "bg-red-500 animate-pulse"
                  : cameraStatus === "granted"
                  ? "bg-emerald-500"
                  : cameraStatus === "denied"
                  ? "bg-red-600"
                  : "bg-gray-400"
              }`}
            />
            <span className="text-xs text-white font-medium">
              {isRecording
                ? `REC ${formatTime(recordingSeconds)}`
                : cameraStatus === "granted"
                ? "카메라 연결됨"
                : cameraStatus === "denied"
                ? "권한 거부됨"
                : cameraStatus === "unavailable"
                ? "카메라 없음"
                : "연결 중..."}
            </span>
          </div>
        </div>

        {/* Right: 질문 / 녹음 버튼 / 진행상태 / 다음 버튼 — 항상 화면 안에 고정 */}
        <div className="w-full lg:w-96 shrink-0 flex flex-col gap-4 min-h-0">
          <div className="flex-1 min-h-0 overflow-y-auto flex flex-col gap-4 pr-0.5">
            {/* Question banner */}
            <div className="bg-white rounded-xl border border-gray-100 shadow-sm px-5 py-4">
              <div className="flex items-center justify-between mb-2">
                <p className="text-xs font-bold tracking-widest uppercase">
                  {!SHOW_FOLLOWUP_INDICATOR ? (
                    <span className="text-brand">질문 {currentIndex + 1}</span>
                  ) : questionTypes[currentIndex] !== "followup" ? (
                    <span className="text-brand">공통질문</span>
                  ) : (
                    <span className="text-emerald-600">꼬리질문</span>
                  )}
                </p>
                {ttsSupported && (
                  <button
                    type="button"
                    onClick={() => speakQuestion(questions[currentIndex])}
                    disabled={ttsSpeaking}
                    className="flex items-center gap-1.5 text-xs font-semibold text-brand hover:text-brand-hover disabled:text-gray-400 transition-colors"
                  >
                    {ttsSpeaking ? (
                      <>
                        <span className="animate-pulse">🔊</span> 재생 중…
                      </>
                    ) : (
                      <>🔊 다시 듣기</>
                    )}
                  </button>
                )}
              </div>
              {SHOW_FOLLOWUP_INDICATOR && questionTypes[currentIndex] === "followup" && questions[currentIndex - 1] && (
                <p className="text-xs text-gray-400 mt-1">
                  ↳ 이전 답변에 대한 추가 질문
                </p>
              )}
              {questionGenLoading && currentIndex > 0 ? (
                <div className="flex items-center gap-3 text-gray-500">
                  <div className="w-4 h-4 border-2 border-brand border-t-transparent rounded-full animate-spin shrink-0" />
                  <p className="text-sm">다음 질문을 준비하고 있습니다...</p>
                </div>
              ) : SHOW_QUESTION_TEXT || !ttsSupported ? (
                <div>
                  <p className="text-lg font-medium leading-relaxed text-foreground">
                    {questions[currentIndex]}
                  </p>
                  {DEV_KOREAN_HINTS && questionKos[currentIndex] && (
                    <p className="mt-2 text-sm text-info bg-blue-50 border border-blue-100 rounded-md px-3 py-2">
                      🇰🇷 {questionKos[currentIndex]}
                    </p>
                  )}
                </div>
              ) : (
                <div className="flex items-center gap-3 py-3 text-gray-600">
                  <span className={`text-2xl ${ttsSpeaking ? "animate-pulse" : ""}`}>🎧</span>
                  <p className="text-sm">
                    {ttsSpeaking
                      ? "질문을 읽어드리고 있습니다. 잘 들어주세요."
                      : "질문을 다시 들으려면 [다시 듣기]를 눌러주세요."}
                  </p>
                </div>
              )}
              <p className="mt-3 text-xs font-semibold text-gray-400">
                진행 상태 {currentIndex + 1} / {questions.length}
              </p>
            </div>

            {/* Recording controls */}
            <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5 flex flex-col items-center gap-4">
              {/* 녹음 버튼 */}
              <button
                onClick={handleRecord}
                disabled={micStatus === "denied" || micStatus === "unavailable" || ttsSpeaking}
                className={`w-20 h-20 rounded-full flex items-center justify-center text-3xl transition-all cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed ${
                  isRecording
                    ? "bg-red-600 hover:bg-red-700 ring-4 ring-red-500/20"
                    : answered[currentIndex]
                    ? "bg-emerald-600 hover:bg-emerald-700"
                    : "bg-brand hover:bg-brand-hover"
                }`}
              >
                {isRecording ? "⏹" : answered[currentIndex] ? "✓" : "🎙"}
              </button>

              {/* 녹음 중: 타이머 + 파형 */}
              {isRecording && (
                <div className="flex flex-col items-center gap-2">
                  <div className="flex items-end gap-0.5 h-6">
                    {[...Array(5)].map((_, i) => (
                      <div
                        key={i}
                        className="w-1 bg-red-500 rounded-full"
                        style={{
                          height: "100%",
                          animation: `wave 0.8s ease-in-out ${i * 0.12}s infinite alternate`,
                        }}
                      />
                    ))}
                  </div>
                  <span className="text-red-600 text-sm font-mono font-semibold">
                    ● REC {formatTime(recordingSeconds)}
                  </span>
                </div>
              )}

              {/* 상태 메시지 */}
              {!isRecording && (
                <p className="text-sm text-gray-500 text-center">
                  {micStatus === "denied"
                    ? "마이크 권한이 거부되었습니다 — 브라우저 설정에서 허용 후 새로고침하세요"
                    : micStatus === "unavailable"
                    ? "마이크를 찾을 수 없습니다"
                    : answered[currentIndex]
                    ? "다시 녹음하려면 클릭"
                    : "클릭하여 녹음 시작"}
                </p>
              )}

              {/* 녹음 저장 표시 */}
              {currentBlob && !isRecording && (
                <div className="flex items-center gap-2 px-3 py-1.5 bg-emerald-50 border border-emerald-200 rounded-md">
                  <span className="text-emerald-600 text-xs">✓</span>
                  <span className="text-xs text-emerald-700">
                    녹음 저장됨 · {(currentBlob.size / 1024).toFixed(1)} KB
                  </span>
                </div>
              )}

              <div className="w-full mt-3 p-3 bg-brand-tint border border-brand-tint rounded-md flex flex-col gap-2">
                <p className="text-brand text-xs font-bold">텍스트로 답변하기</p>
                <input
                  type="text"
                  value={testCustomText}
                  onChange={(e) => setTestCustomText(e.target.value)}
                  placeholder="답변을 직접 입력하거나 샘플 답변을 선택하세요"
                  className="w-full px-3 py-2 text-sm bg-white border border-gray-300 rounded-md text-foreground placeholder-gray-400 focus:border-brand"
                  list="sample-answers"
                />
                <div className="flex flex-wrap gap-1.5">
                  {SAMPLE_GRADES.map((grade) => (
                    <button
                      key={grade}
                      type="button"
                      disabled={sampleLoading}
                      onClick={() => void handleSampleClick(grade)}
                      className={`px-2.5 py-1 text-xs font-semibold rounded-full disabled:opacity-50 ${SAMPLE_GRADE_BUTTON_CLASSES[grade]}`}
                    >
                      {grade}
                    </button>
                  ))}
                  {sampleLoading && (
                    <span className="flex items-center gap-1 text-xs text-gray-400">
                      <span className="w-3 h-3 border-2 border-brand border-t-transparent rounded-full animate-spin" />
                      질문 맞춤 샘플 생성 중…
                    </span>
                  )}
                </div>
                <datalist id="sample-answers">
                  {Object.entries(currentSampleAnswers).map(([grade, text]) => (
                    <option
                      key={grade}
                      value={text}
                      label={`[${grade}] ${String(text).slice(0, 50)}`}
                    />
                  ))}
                </datalist>
                <button
                  type="button"
                  onClick={() => handleTestInput(testCustomText)}
                  disabled={ttsSpeaking}
                  className="px-3 py-1.5 bg-brand hover:bg-brand-hover disabled:bg-gray-300 text-white text-xs font-bold rounded-md"
                >
                  이 답변으로 테스트
                </button>
              </div>

              {/* STT 상태 */}
              {sttStatus === "loading" && (
                <div className="w-full flex items-center gap-2 px-4 py-3 bg-brand-tint border border-brand-tint rounded-md">
                  <div className="w-4 h-4 border-2 border-brand border-t-transparent rounded-full animate-spin shrink-0" />
                  <span className="text-xs text-brand">음성을 텍스트로 변환 중...</span>
                </div>
              )}

              {/* STT 결과 */}
              {sttStatus === "done" && currentSttResult && (
                <div className="w-full px-4 py-3 bg-surface border border-border-subtle rounded-md space-y-1">
                  <p className="text-xs text-gray-500 uppercase tracking-wide">STT 변환 결과</p>
                  <p className="text-sm text-gray-800 leading-relaxed">{currentSttResult}</p>
                  {DEV_KOREAN_HINTS && answerKos[currentIndex] && (
                    <p className="text-sm text-info bg-blue-50 border border-blue-100 rounded-md px-3 py-2 mt-1">
                      🇰🇷 답변 해석: {answerKos[currentIndex]}
                    </p>
                  )}
                </div>
              )}

              {/* STT 에러 */}
              {sttStatus === "error" && sttError && (
                <div className="w-full px-4 py-3 bg-red-50 border border-red-200 rounded-md space-y-1">
                  <p className="text-xs text-red-600 font-medium">STT 오류</p>
                  <p className="text-xs text-red-600">{sttError}</p>
                  <p className="text-xs text-gray-500 mt-1">다시 녹음하거나 다음으로 넘어갈 수 있습니다.</p>
                </div>
              )}
            </div>

            {/* Question progress */}
            <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-4 space-y-2">
              <p className="text-xs uppercase tracking-widest text-gray-400 mb-2 sticky top-0 bg-white">진행 현황</p>
              {questions.map((q, i) => {
                // flag가 꺼지면 꼬리질문 구분(들여쓰기/서브 인덱스/색상)을 숨기고 일련번호로 표시
                const isFollowupRow = SHOW_FOLLOWUP_INDICATOR && questionTypes[i] === "followup";
                return (
                  <div
                    key={i}
                    ref={i === currentIndex ? currentProgressRowRef : undefined}
                    className={`flex items-center gap-3 p-2.5 rounded-md transition-colors ${
                      isFollowupRow ? "ml-4 border-l-2 border-emerald-200 pl-2" : ""
                    } ${i === currentIndex ? "bg-brand-tint" : ""}`}
                  >
                    <div
                      className={`min-w-6 h-6 px-1 rounded-full flex items-center justify-center text-xs font-bold shrink-0 ${
                        answered[i]
                          ? "bg-emerald-600 text-white"
                          : i === currentIndex
                          ? "bg-brand text-white"
                          : isFollowupRow
                          ? "bg-emerald-100 text-emerald-700"
                          : "bg-gray-200 text-gray-500"
                      }`}
                    >
                      {answered[i] ? "✓" : SHOW_FOLLOWUP_INDICATOR ? questionDisplayLabels[i] : i + 1}
                    </div>
                    <p className="text-xs text-gray-500 line-clamp-1">
                      {SHOW_QUESTION_TEXT ? q : `질문 ${i + 1}`}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Next button — 오른쪽 패널 하단에 고정, 스크롤과 무관하게 항상 보임 */}
          <button
            onClick={handleNext}
            disabled={nextButtonDisabled}
            className="shrink-0 w-full py-3 bg-brand hover:bg-brand-hover active:bg-brand-active text-white font-semibold rounded-md transition-colors cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            {sttStatus === "loading" ? (
              "음성 변환 중..."
            ) : questionGenLoading ? (
              "질문 생성 중..."
            ) : isLast ? (
              "결과 확인하기 →"
            ) : (
              "다음 질문 →"
            )}
          </button>
        </div>
      </div>

      <style>{`
        @keyframes wave {
          from { transform: scaleY(0.2); }
          to   { transform: scaleY(1); }
        }
      `}</style>
    </div>
  );
}
