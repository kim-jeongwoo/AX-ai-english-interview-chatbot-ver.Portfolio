"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { AreaScoreList, RadarChart, ScoreDonut } from "../admin/shared";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "https://ax-api.vocal-fit.com";

interface EvaluationItem {
  question: string;
  score: number;
  feedback: string;
}

interface InterviewResult {
  session_id: number | null;
  total_score: number;
  cefr_grade: string;
  cefr_label: string;
  pass_fail?: string;
  evaluations: EvaluationItem[];
  strengths: string;
  weaknesses: string;
  score_breakdown?: Record<string, number> | null;
  created_at: string | null;
}

// 채점 리포트 3탭 (Phase 5 — 수현님 시안 구조, 다경님 밝은 테마)
const REPORT_TABS = [
  ["overview", "전체 개요"],
  ["areas", "영역별 점수"],
  ["questions", "질문별 피드백"],
] as const;
type ReportTab = (typeof REPORT_TABS)[number][0];

const CEFR_LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"] as const;

const CEFR_STYLES: Record<string, { bg: string; text: string; bar: string }> = {
  A1: { bg: "bg-gray-100", text: "text-gray-600", bar: "bg-gray-400" },
  A2: { bg: "bg-gray-100", text: "text-gray-600", bar: "bg-gray-500" },
  B1: { bg: "bg-blue-100", text: "text-blue-700", bar: "bg-blue-500" },
  B2: { bg: "bg-brand-tint", text: "text-brand", bar: "bg-brand" },
  C1: { bg: "bg-purple-100", text: "text-purple-700", bar: "bg-purple-600" },
  C2: { bg: "bg-emerald-100", text: "text-emerald-700", bar: "bg-emerald-600" },
};

function scoreColor(score: number) {
  if (score >= 85) return "bg-emerald-100 text-emerald-700";
  if (score >= 75) return "bg-blue-100 text-blue-700";
  return "bg-orange-100 text-orange-700";
}

const RESULT_POLL_INTERVAL_MS = 5000;
const RESULT_POLL_MAX_ATTEMPTS = 12; // 5초 * 12회 = 최대 1분 대기

export default function ResultsPage() {
  const router = useRouter();
  const [result, setResult] = useState<InterviewResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [pollAttempt, setPollAttempt] = useState(0);
  const [tab, setTab] = useState<ReportTab>("overview");

  useEffect(() => {
    let cancelled = false;
    let timeoutId: ReturnType<typeof setTimeout> | null = null;

    async function fetchResult(attempt: number) {
      const sessionIdStr = localStorage.getItem("interviewSessionId");
      if (!sessionIdStr) {
        setError("면접 세션 정보를 찾을 수 없습니다. 면접을 다시 진행해주세요.");
        setLoading(false);
        return;
      }
      try {
        const res = await fetch(
          `${API_BASE}/api/interview/${sessionIdStr}/result`
        );
        if (res.status === 404) {
          if (cancelled) return;
          if (attempt < RESULT_POLL_MAX_ATTEMPTS) {
            setPollAttempt(attempt + 1);
            timeoutId = setTimeout(() => fetchResult(attempt + 1), RESULT_POLL_INTERVAL_MS);
            return;
          }
          setError("평가 결과가 아직 준비되지 않았습니다. 잠시 후 다시 시도해주세요.");
          setLoading(false);
          return;
        }
        if (!res.ok) {
          throw new Error(`결과 조회 실패 (${res.status})`);
        }
        const data: InterviewResult = await res.json();
        if (cancelled) return;
        setResult(data);
        setLoading(false);
      } catch (e) {
        if (cancelled) return;
        const msg = e instanceof Error ? e.message : "알 수 없는 오류";
        setError(`결과를 불러오는 중 오류가 발생했습니다: ${msg}`);
        setLoading(false);
      }
    }
    fetchResult(0);

    return () => {
      cancelled = true;
      if (timeoutId) clearTimeout(timeoutId);
    };
  }, []);

  // ── 로딩 ──────────────────────────────────────────────
  if (loading) {
    return (
      <div className="min-h-screen bg-surface flex items-center justify-center">
        <div className="text-center space-y-3">
          <div className="w-10 h-10 border-4 border-brand border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-gray-500 text-sm">
            {pollAttempt > 0
              ? `평가 결과를 기다리는 중... (${pollAttempt}/${RESULT_POLL_MAX_ATTEMPTS})`
              : "결과를 불러오는 중..."}
          </p>
        </div>
      </div>
    );
  }

  // ── 에러 ──────────────────────────────────────────────
  if (error || !result) {
    return (
      <div className="min-h-screen bg-surface flex items-center justify-center px-4">
        <div className="text-center space-y-4 max-w-sm">
          <div className="text-4xl">⚠️</div>
          <p className="text-gray-700 font-medium">
            {error ?? "결과를 불러올 수 없습니다."}
          </p>
          <div className="flex gap-3">
            <button
              onClick={() => router.push("/interview")}
              className="flex-1 py-2.5 bg-brand text-white text-sm font-semibold rounded-md hover:bg-brand-hover transition-colors cursor-pointer"
            >
              다시 면접 보기
            </button>
            <button
              onClick={() => router.push("/")}
              className="flex-1 py-2.5 bg-white border border-border-subtle text-gray-700 text-sm font-semibold rounded-md hover:bg-surface transition-colors cursor-pointer"
            >
              홈으로
            </button>
          </div>
        </div>
      </div>
    );
  }

  // ── 결과 화면 ──────────────────────────────────────────
  const grade = result.cefr_grade;
  const gradeStyle = CEFR_STYLES[grade] ?? CEFR_STYLES["B1"];

  return (
    <div className="min-h-screen bg-surface">
      <header className="bg-white border-b border-border-subtle px-6 py-4 flex items-center justify-between sticky top-0 z-10">
        <span className="text-base font-bold text-brand">🎤 AI 영어 면접</span>
        <button
          onClick={() => router.push("/")}
          className="text-sm text-gray-500 hover:text-gray-800 transition-colors cursor-pointer"
        >
          홈으로 →
        </button>
      </header>

      <main className="max-w-3xl mx-auto px-4 py-8 space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-foreground">면접 결과</h1>
          <p className="text-sm text-gray-500 mt-1">
            총 {result.evaluations.length}개 질문에 대한 종합 평가입니다.
          </p>
        </div>

        {/* 채점 리포트 3탭 */}
        <div className="flex gap-1">
          {REPORT_TABS.map(([key, label]) => (
            <button
              key={key}
              onClick={() => setTab(key)}
              className={`text-sm px-4 py-1.5 rounded-full border font-semibold transition-colors cursor-pointer ${
                tab === key ? "bg-brand text-white border-brand" : "text-gray-600 bg-white border-border-subtle hover:bg-surface"
              }`}
            >
              {label}
            </button>
          ))}
        </div>

        {/* ── [전체 개요] 원형 게이지 + CEFR + 합불 + 레이더 + 강점/개선점 ── */}
        {tab === "overview" && (
          <>
            <div className="bg-white rounded-lg border border-border-subtle p-6 flex flex-col sm:flex-row gap-6 items-center">
              {/* 종합 점수 원형 게이지 + 합불 뱃지 */}
              <div className="flex flex-col items-center gap-2 flex-1">
                <p className="text-xs uppercase tracking-wide text-gray-400 font-medium">총점</p>
                <ScoreDonut score={result.total_score} />
                {result.pass_fail && (
                  <span className={`text-xs px-3 py-1 rounded-full font-bold ${result.pass_fail === "합격" ? "bg-emerald-100 text-emerald-700" : "bg-red-100 text-red-700"}`}>
                    {result.pass_fail}
                  </span>
                )}
              </div>

              <div className="hidden sm:block w-px bg-border-subtle self-stretch" />

              {/* CEFR 등급 */}
              <div className="flex flex-col items-center gap-2 flex-1">
                <p className="text-xs uppercase tracking-wide text-gray-400 font-medium">
                  CEFR 등급
                </p>
                <div
                  className={`text-4xl font-black px-8 py-3 rounded-lg ${gradeStyle.bg} ${gradeStyle.text}`}
                >
                  {grade}
                </div>
                <p className="text-sm text-gray-500">{result.cefr_label}</p>
              </div>

              <div className="hidden sm:block w-px bg-border-subtle self-stretch" />

              {/* CEFR 스케일 */}
              <div className="flex flex-col gap-1.5 flex-1 w-full sm:w-auto">
                <p className="text-xs uppercase tracking-wide text-gray-400 font-medium mb-1">
                  등급 기준
                </p>
                {CEFR_LEVELS.map((level) => {
                  const isActive = level === grade;
                  const s = CEFR_STYLES[level];
                  return (
                    <div key={level} className="flex items-center gap-2">
                      <div className={`w-2 h-2 rounded-full ${s.bar}`} />
                      <span
                        className={`text-xs font-medium ${
                          isActive
                            ? `${gradeStyle.text} font-bold`
                            : "text-gray-400"
                        }`}
                      >
                        {level}
                        {isActive && " ← 현재"}
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* 역량 분포 레이더 (꼭짓점 hover 시 점수 툴팁) */}
            {result.score_breakdown && (
              <div className="bg-white rounded-lg border border-border-subtle p-6">
                <h2 className="text-sm font-semibold text-gray-800 mb-2">역량 분포</h2>
                <RadarChart data={result.score_breakdown} />
                <p className="text-center text-[11px] text-gray-400 mt-1">꼭짓점에 마우스를 올리면 점수가 표시됩니다.</p>
              </div>
            )}

            {/* 강점 / 개선점 */}
            <div className="grid sm:grid-cols-2 gap-3">
              <div className="bg-white rounded-lg border border-border-subtle p-5 space-y-2">
                <h3 className="text-sm font-semibold text-emerald-700 flex items-center gap-1.5">
                  ✓ 강점
                </h3>
                <p className="text-sm text-gray-600 leading-relaxed">
                  {result.strengths}
                </p>
              </div>
              <div className="bg-white rounded-lg border border-border-subtle p-5 space-y-2">
                <h3 className="text-sm font-semibold text-orange-600 flex items-center gap-1.5">
                  ↑ 개선점
                </h3>
                <p className="text-sm text-gray-600 leading-relaxed">
                  {result.weaknesses}
                </p>
              </div>
            </div>
          </>
        )}

        {/* ── [영역별 점수] 구간 색상 + 동적 가중치 + 미측정 하단 각주 ── */}
        {tab === "areas" && (
          <div className="bg-white rounded-lg border border-border-subtle p-6">
            <h2 className="text-sm font-semibold text-gray-800 mb-4">영역별 점수</h2>
            <AreaScoreList breakdown={result.score_breakdown} />
          </div>
        )}

        {/* ── [질문별 피드백] ── */}
        {tab === "questions" && (
          <div className="space-y-3">
            {result.evaluations.map((ev, i) => (
              <div
                key={i}
                className="bg-white rounded-lg border border-border-subtle p-5 space-y-3"
              >
                <div className="flex items-start justify-between gap-4">
                  <p className="text-sm font-medium text-gray-700 flex-1">
                    <span className="text-brand font-bold mr-1.5">
                      Q{i + 1}.
                    </span>
                    {ev.question}
                  </p>
                  <span
                    className={`shrink-0 text-sm font-bold px-3 py-1 rounded-full ${scoreColor(
                      ev.score
                    )}`}
                  >
                    {ev.score}점
                  </span>
                </div>
                <div className="w-full bg-gray-100 rounded-full h-1.5">
                  <div
                    className="bg-brand h-1.5 rounded-full"
                    style={{ width: `${ev.score}%` }}
                  />
                </div>
                <p className="text-sm text-gray-500 leading-relaxed">
                  {ev.feedback}
                </p>
              </div>
            ))}
          </div>
        )}

        {/* 액션 버튼 */}
        <div className="flex flex-col sm:flex-row gap-3 pb-8">
          <button
            onClick={() => router.push("/interview")}
            className="flex-1 py-3 bg-brand hover:bg-brand-hover active:bg-brand-active text-white font-semibold rounded-md transition-colors cursor-pointer"
          >
            다시 면접 보기
          </button>
          <button
            onClick={() => router.push("/")}
            className="flex-1 py-3 bg-white hover:bg-surface text-gray-700 font-semibold rounded-md border border-border-subtle transition-colors cursor-pointer"
          >
            홈으로
          </button>
        </div>
      </main>
    </div>
  );
}
