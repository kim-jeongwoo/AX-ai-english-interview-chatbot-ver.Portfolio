"use client";

import { useEffect, useMemo, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { authFetch } from "@/lib/auth";
import {
  API_BASE, CEFR_KO_LABEL, CEFR_TABLE, CompareBars, CompareEntry, DistParams,
  NormalCurveView, PageTitle, RadarChart, RadarOverlay, SCORE_AREAS, SCORING_SUMMARIES,
  ScoreDonut, SEASONS, SEASON_DUMMY_AVERAGES, SEASON_DUMMY_DIST, SeasonKey,
  formatKstDate,
} from "../../shared";

// 채점 리포트 탭 — 전체 개요는 영역별 점수와 역할이 겹쳐 통합(사용자 피드백)
const REPORT_TABS = [
  ["areas", "영역별 점수"],
  ["questions", "질문별 피드백"],
] as const;
type ReportTab = (typeof REPORT_TABS)[number][0];

interface EvaluationItem {
  question: string;
  answer?: string;
  // STT 전문용어 교정 전 원본 전사 (교정이 있었던 답변만 — Phase A)
  answer_raw?: string | null;
  // 채점에 사용된 정제본 (원본과 다를 때만 — Phase B 전사 정제)
  answer_clean?: string | null;
  is_followup?: boolean;
  score: number;
  feedback: string;
  reason?: string;
  answer_seconds?: number | null;
  // 같은 질문을 받고 같은 수준(±10점)의 답변을 한 다른 면접자들의 평균 소요 시간 (서버 계산)
  avg_seconds?: number | null;
}

const CHEAT_LABELS: Record<string, string> = {
  pointer_left: "포인터 창 이탈",
  focus_lost: "탭/창 전환 (포커스 이탈)",
  copy: "복사",
  paste: "붙여넣기",
  screen_share_stopped: "화면 공유 중단",
};

interface InterviewDetail {
  session_id: number | null;
  total_score: number;
  cefr_grade: string;
  pass_fail?: string;
  score_breakdown?: Record<string, number> | null;
  evaluations: EvaluationItem[];
  strengths: string;
  weaknesses: string;
}

export default function ResultDetailPage() {
  const router = useRouter();
  const params = useParams<{ sessionId: string }>();
  const [detail, setDetail] = useState<InterviewDetail | null>(null);
  const [error, setError] = useState("");
  const [reportTab, setReportTab] = useState<ReportTab>("areas");
  const [selectedArea, setSelectedArea] = useState<string | null>(null);
  // 시즌 비교 — 다중 토글 선택(개수 제한 없음), hover 시 레이더에서 해당 시즌 강조
  const [activeSeasons, setActiveSeasons] = useState<SeasonKey[]>([]);
  const [hoveredSeason, setHoveredSeason] = useState<SeasonKey | null>(null);
  // Phase 3 정규분포 뷰 — 막대 비교와 탭 전환, '현시점' 분포는 서버 집계
  const [panelView, setPanelView] = useState<"bars" | "dist">("bars");
  const [distSeason, setDistSeason] = useState<SeasonKey>("current");
  const [distMetric, setDistMetric] = useState<string>("total");
  const [serverDist, setServerDist] = useState<{ metrics: Record<string, DistParams>; total: DistParams | null } | null>(null);
  const [currentAvg, setCurrentAvg] = useState<Record<string, number> | null>(null);
  const [openReasons, setOpenReasons] = useState<Set<number>>(new Set());
  const [cheat, setCheat] = useState<{ counts: Record<string, number>; events: { type: string; occurred_at: string }[] } | null>(null);
  const [cheatOpen, setCheatOpen] = useState(false);
  const [hasRecording, setHasRecording] = useState(false);

  useEffect(() => {
    const id = params.sessionId;
    if (!id) return;
    localStorage.setItem("lastViewedSessionId", String(id));
    authFetch(`${API_BASE}/api/interview/${id}/result`)
      .then(async (r) => {
        if (!r.ok) {
          setError("결과를 불러오지 못했습니다.");
          return;
        }
        const d: InterviewDetail = await r.json();
        setDetail(d);
        // 치팅 이벤트/녹화는 실제 세션 id 기준으로 조회
        const sid = d.session_id ?? Number(id);
        authFetch(`${API_BASE}/api/interview/${sid}/cheat-events`)
          .then((cr) => (cr.ok ? cr.json() : null))
          .then((c) => c && setCheat(c))
          .catch(() => {});
        fetch(`${API_BASE}/api/interview/${sid}/recording`, { method: "HEAD" })
          .then((rr) => setHasRecording(rr.ok))
          .catch(() => {});
      })
      .catch(() => setError("결과를 불러오지 못했습니다."));
  }, [params.sessionId]);

  // '현시점' 데이터: 서버 집계 실데이터 (선택 시점마다 재조회 — 실시간 반영)
  const ensureCurrentAvg = async () => {
    const res = await fetch(`${API_BASE}/api/interview/stats/current-average`);
    if (res.ok) {
      const d = await res.json();
      if (d.averages) setCurrentAvg(d.averages);
    }
  };

  const seasonData = (key: SeasonKey): Record<string, number> | null =>
    key === "current" ? currentAvg : SEASON_DUMMY_AVERAGES[key];

  // 시즌 토글 — 다중 선택, 개수 제한 없음
  const toggleSeason = async (key: SeasonKey) => {
    if (key === "current") await ensureCurrentAvg();
    setActiveSeasons((p) => (p.includes(key) ? p.filter((k) => k !== key) : [...p, key]));
  };

  // 선택 시즌들 — 레이더 오버레이(점선)와 밀착 스택 막대가 같은 목록을 공유
  const compares: CompareEntry[] = useMemo(
    () =>
      activeSeasons
        .map((key) => {
          const meta = SEASONS.find((s) => s.key === key)!;
          const data = seasonData(key);
          return data ? { data, color: meta.color, label: meta.label } : null;
        })
        .filter(Boolean) as CompareEntry[],
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [activeSeasons, currentAvg]
  );
  const overlays: RadarOverlay[] = compares;
  const hoveredLabel = hoveredSeason ? SEASONS.find((s) => s.key === hoveredSeason)?.label ?? null : null;

  // '현시점' 분포 파라미터 — 정규분포 탭에서 처음 필요할 때 서버 집계 조회
  useEffect(() => {
    if (panelView !== "dist" || distSeason !== "current" || serverDist) return;
    fetch(`${API_BASE}/api/interview/stats/distribution`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d && setServerDist({ metrics: d.metrics ?? {}, total: d.total ?? null }))
      .catch(() => {});
  }, [panelView, distSeason, serverDist]);

  // 시즌·항목 → 분포 파라미터 (현시점=서버 집계 실데이터 / 과거 시즌=시연용 더미)
  const distFor = (season: SeasonKey, metric: string): DistParams | null => {
    if (season === "current") {
      if (!serverDist) return null;
      return metric === "total" ? serverDist.total : serverDist.metrics[metric] ?? null;
    }
    const avgs = SEASON_DUMMY_AVERAGES[season];
    const meta = SEASON_DUMMY_DIST[season];
    if (metric === "total") {
      const vals = Object.values(avgs);
      return { mean: Math.round((vals.reduce((a, b) => a + b, 0) / vals.length) * 10) / 10, std: meta.totalStd, n: meta.n };
    }
    return avgs[metric] != null ? { mean: avgs[metric], std: meta.std[metric] ?? 12, n: meta.n } : null;
  };

  const normScore = (v: number) => Math.max(0, Math.min(v <= 1 ? v * 100 : v, 100));
  const markerValue = (() => {
    if (!detail) return null;
    if (distMetric === "total") return detail.total_score ?? null;
    const v = detail.score_breakdown?.[distMetric];
    return v != null ? normScore(v) : null;
  })();
  const distMetricOptions = [
    { key: "total", label: "종합 점수" },
    ...SCORE_AREAS.filter((a) => detail?.score_breakdown?.[a.key] != null),
  ];

  // 문항 번호: 공통질문 N / 꼬리질문 N-M (evaluations 배열 순서 기반)
  const numbering = useMemo(() => {
    if (!detail) return [];
    let main = 0, sub = 0;
    return detail.evaluations.map((ev) => {
      if (ev.is_followup) {
        sub += 1;
        return `질문 ${Math.max(main, 1)} - 꼬리질문 ${sub}`;
      }
      main += 1;
      sub = 0;
      return `질문 ${main}`;
    });
  }, [detail]);

  if (error) return <p className="text-sm text-red-600">{error}</p>;
  if (!detail) return <p className="text-gray-500">로딩 중...</p>;

  const summary = selectedArea ? SCORING_SUMMARIES[selectedArea] : null;

  return (
    <div className="max-w-5xl mx-auto">
      <button onClick={() => router.push("/admin/results")} className="mb-4 text-sm text-gray-500 hover:text-brand">
        ← 면접 결과 목록으로
      </button>
      <PageTitle title="면접 상세 결과" />

      {/* 채점 리포트 3탭 */}
      <div className="flex gap-1 mb-5">
        {REPORT_TABS.map(([key, label]) => (
          <button
            key={key}
            onClick={() => setReportTab(key)}
            className={`text-sm px-4 py-1.5 rounded-full border font-semibold transition-colors ${
              reportTab === key ? "bg-brand text-white border-brand" : "text-gray-600 bg-white border-border-subtle hover:bg-surface"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {/* ── [영역별 점수] 한눈 요약(게이지+등급/합불+강점/개선점) + 역량 분포/시즌 비교 ── */}
      {reportTab === "areas" && (
      <>
      <div className="rounded-lg border border-border-subtle bg-white p-6 mb-5">
        <div className="flex flex-col sm:flex-row gap-6 items-center">
          {/* 종합 점수 원형 게이지 */}
          <div className="shrink-0">
            <ScoreDonut score={detail.total_score} />
          </div>

          {/* 종합 등급 — hover 시 CEFR 기준표 (좌측 표시) */}
          <div className="relative text-center shrink-0 group cursor-help pl-2">
            <p className="text-xs uppercase tracking-wide text-gray-400 font-medium mb-1">종합 등급</p>
            <p className="text-5xl font-black text-brand">{detail.cefr_grade}</p>
            <p className="text-sm text-gray-600 mt-1">
              {CEFR_KO_LABEL[detail.cefr_grade] ?? ""} · {detail.total_score}점
            </p>
            <span className={`inline-block mt-2 text-xs px-3 py-1 rounded-full font-bold ${detail.pass_fail === "합격" ? "bg-emerald-100 text-emerald-700" : "bg-red-100 text-red-700"}`}>
              {detail.pass_fail ?? "판정 없음"}
            </span>

            {/* CEFR 기준표 hover 팝업 — 등급 좌측에 표시 */}
            <div className="pointer-events-none absolute right-full top-0 mr-3 z-20 hidden group-hover:block w-64 rounded-xl border border-border-subtle bg-white shadow-lg p-4 text-left">
              <p className="text-xs font-bold text-foreground mb-2">CEFR 등급 기준</p>
              <table className="w-full text-xs">
                <tbody>
                  {CEFR_TABLE.map((r) => (
                    <tr key={r.grade} className={r.grade === detail.cefr_grade ? "bg-brand-tint font-bold" : ""}>
                      <td className="py-1 px-1 text-foreground">{r.grade}</td>
                      <td className="py-1 px-1 text-gray-500">{r.range}점</td>
                      <td className="py-1 px-1 text-gray-500">{r.label}</td>
                      <td className={`py-1 px-1 font-semibold ${r.pass ? "text-emerald-600" : "text-red-500"}`}>{r.pass ? "합격" : "탈락"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="flex-1 grid sm:grid-cols-2 gap-3 w-full">
            <div className="rounded-lg bg-emerald-50 border border-emerald-100 p-4">
              <p className="text-xs font-bold text-emerald-700 mb-1">💪 핵심 강점</p>
              <p className="text-sm text-gray-700 leading-relaxed">{detail.strengths || "—"}</p>
            </div>
            <div className="rounded-lg bg-amber-50 border border-amber-100 p-4">
              <p className="text-xs font-bold text-amber-700 mb-1">📌 개선점</p>
              <p className="text-sm text-gray-700 leading-relaxed">{detail.weaknesses || "—"}</p>
            </div>
          </div>
        </div>
      </div>

      {/* ── 역량 분포: 영역별 점수 + 시즌 비교 오버레이 ── */}
      <div className="rounded-lg border border-border-subtle bg-white p-6 mb-5">
        <h2 className="text-base font-semibold text-foreground mb-3">역량 분포</h2>
        <div className="grid lg:grid-cols-5 gap-6">
          <div className="lg:col-span-2">
            {detail.score_breakdown ? (
              <RadarChart data={detail.score_breakdown} overlays={overlays} hoveredLabel={hoveredLabel} />
            ) : (
              <p className="text-sm text-gray-500">영역별 점수 데이터가 없습니다.</p>
            )}
            {/* 시즌 비교 — 다중 토글 선택(제한 없음), 버튼 hover 시 레이더에서 해당 시즌 강조. 3+2 배치 */}
            <div className="mt-3 space-y-1.5">
              {[SEASONS.slice(0, 3), SEASONS.slice(3)].map((row, i) => (
                <div key={i} className="flex justify-center gap-1.5">
                  {row.map((s) => {
                    const on = activeSeasons.includes(s.key);
                    return (
                      <button
                        key={s.key}
                        onClick={() => void toggleSeason(s.key)}
                        onMouseEnter={() => on && setHoveredSeason(s.key)}
                        onMouseLeave={() => setHoveredSeason((prev) => (prev === s.key ? null : prev))}
                        className={`text-xs px-2.5 py-1 rounded-full border font-semibold transition-colors ${
                          on ? "text-white" : "text-gray-600 bg-white hover:bg-surface"
                        }`}
                        style={on ? { backgroundColor: s.color, borderColor: s.color } : { borderColor: "#d1d5db" }}
                      >
                        {s.label}{s.dummy ? "" : " ⟳"}
                      </button>
                    );
                  })}
                </div>
              ))}
            </div>
            <p className="mt-1 text-center text-[10px] text-gray-400 whitespace-nowrap">
              과거 시즌은 시연용 데이터 · 현시점은 전체 결과 실시간 평균 · 선택된 버튼에 마우스를 올리면 강조
            </p>
          </div>

          <div className={panelView === "bars" ? "lg:col-span-2" : "lg:col-span-3"}>
            {/* 탭: 막대 비교(Phase 2) ↔ 정규분포(Phase 3) — 기존 뷰 유지 */}
            <div className="flex gap-1 mb-2">
              {([["bars", "막대 비교"], ["dist", "정규분포"]] as const).map(([v, label]) => (
                <button
                  key={v}
                  onClick={() => setPanelView(v)}
                  className={`text-xs px-3 py-1 rounded-full border font-semibold transition-colors ${
                    panelView === v ? "bg-brand text-white border-brand" : "text-gray-600 bg-white border-gray-300 hover:bg-surface"
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
            {panelView === "bars" ? (
              <>
                {/* 밀착 스택 비교 막대: brand(면접자) 아래 시즌별 얇은 막대 + ▲/▼ 차이(단일 선택 시) */}
                <CompareBars
                  primary={detail.score_breakdown ?? {}}
                  compares={compares}
                  onAreaClick={(key) => setSelectedArea(key === selectedArea ? null : key)}
                  selectedArea={selectedArea}
                />
                <p className="text-xs text-gray-400 pt-2">항목 클릭 → 우측 설명</p>
              </>
            ) : (
              <div className="space-y-2">
                <div className="flex flex-wrap gap-2">
                  <select
                    value={distSeason}
                    onChange={(e) => setDistSeason(e.target.value as SeasonKey)}
                    className="text-xs border border-gray-300 rounded-md px-2 py-1 bg-white text-gray-700"
                  >
                    {SEASONS.map((s) => (
                      <option key={s.key} value={s.key}>{s.label}{s.dummy ? " (시연)" : " (실데이터)"}</option>
                    ))}
                  </select>
                  <select
                    value={distMetric}
                    onChange={(e) => setDistMetric(e.target.value)}
                    className="text-xs border border-gray-300 rounded-md px-2 py-1 bg-white text-gray-700"
                  >
                    {distMetricOptions.map((o) => (
                      <option key={o.key} value={o.key}>{o.label}</option>
                    ))}
                  </select>
                </div>
                <NormalCurveView
                  dist={distFor(distSeason, distMetric)}
                  marker={markerValue != null ? { value: markerValue, label: "면접자" } : null}
                />
                <p className="text-[10px] text-gray-400">
                  선택 시즌의 평균·표준편차로 그린 정규분포 위에 면접자 위치를 표시합니다. 과거 시즌은 시연용 분포입니다.
                </p>
              </div>
            )}
          </div>

          {/* 말풍선 설명 박스 — 정규분포 탭에서는 항목 설명이 없으므로 숨기고 곡선을 넓게 */}
          {panelView === "bars" && (
          <div className="lg:col-span-1">
            {summary ? (
              <div className="relative rounded-xl border border-brand/30 bg-brand-tint p-4 text-left -ml-2">
                <div className="absolute -left-[7px] top-6 h-4 w-4 rotate-45 border-l border-b border-brand/30 bg-brand-tint" />
                <p className="text-sm font-bold text-brand">{summary.name}</p>
                <p className="text-[11px] text-gray-500 mt-0.5">기본 가중치 {summary.weight} · {summary.method} — 실제 적용 가중치는 위 영역별 점수 목록 참조</p>
                <p className="text-xs text-gray-700 leading-relaxed mt-2">{summary.summary}</p>
                <button
                  onClick={() => router.push(`/admin/scoring#${selectedArea}`)}
                  className="mt-3 text-xs font-semibold text-brand hover:underline"
                >
                  세부 공식 보기 →
                </button>
              </div>
            ) : (
              <div className="rounded-xl border border-dashed border-gray-300 p-4 text-center text-xs text-gray-400 h-full flex items-center justify-center">
                좌측 항목을 클릭하면<br />측정 방식 설명이 여기에 표시됩니다
              </div>
            )}
          </div>
          )}
        </div>
      </div>
      </>
      )}

      {/* ── [질문별 피드백] 문항별 평가: 번호 + 답변 + 채점 근거 접기/펼치기 ── */}
      {reportTab === "questions" && (
      <div className="rounded-lg border border-border-subtle bg-white p-6">
        <h2 className="text-lg font-semibold text-foreground mb-4">문항별 평가</h2>
        <div className="space-y-3">
          {detail.evaluations.map((ev, i) => (
            <div
              key={i}
              className={`rounded-lg border bg-surface p-4 ${
                ev.is_followup ? "ml-8 border-l-4 border-l-emerald-300 border-border-subtle" : "border-border-subtle"
              }`}
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className={`text-[11px] font-bold mb-1 ${ev.is_followup ? "text-emerald-600" : "text-brand"}`}>
                    {ev.is_followup && "↳ "}{numbering[i]}
                  </p>
                  <p className="text-sm font-semibold text-foreground">{ev.question}</p>
                </div>
                <div className="shrink-0 flex flex-col items-end gap-1">
                  <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-brand-tint text-brand">{ev.score}점</span>
                  {ev.answer_seconds != null && (
                    <span
                      className="text-[11px] text-gray-500"
                      title="같은 질문을 받고 같은 수준(±10점)의 답변을 한 다른 면접자들의 평균"
                    >
                      ⏱ {Math.round(ev.answer_seconds)}초{ev.avg_seconds != null ? ` (평균: ${ev.avg_seconds}초)` : ""}
                    </span>
                  )}
                </div>
              </div>
              {ev.answer ? (
                <div className="mt-2 rounded-md bg-white border border-border-subtle p-3">
                  <p className="text-[11px] font-bold text-gray-400 mb-1">
                    면접자 답변
                    {ev.answer_raw && (
                      <span className="ml-2 text-[10px] font-bold px-1.5 py-0.5 rounded-full bg-blue-100 text-blue-700" title="용어 사전 기반 전문용어 교정이 적용된 전사입니다">
                        전문용어 교정됨
                      </span>
                    )}
                  </p>
                  <p className="text-sm text-gray-700 leading-relaxed">{ev.answer}</p>
                  {ev.answer_raw && (
                    <details className="mt-2">
                      <summary className="text-[11px] font-semibold text-gray-400 cursor-pointer hover:text-brand">
                        교정 전 원본 전사 보기
                      </summary>
                      <p className="mt-1 text-xs text-gray-500 leading-relaxed">{ev.answer_raw}</p>
                    </details>
                  )}
                  {ev.answer_clean && (
                    <details className="mt-2">
                      <summary className="text-[11px] font-semibold text-gray-400 cursor-pointer hover:text-brand">
                        <span className="mr-1 text-[10px] font-bold px-1.5 py-0.5 rounded-full bg-purple-100 text-purple-700">정제본으로 채점됨</span>
                        채점에 사용된 정제본 보기 (반복·깨진 문자 제거)
                      </summary>
                      <p className="mt-1 text-xs text-gray-500 leading-relaxed">{ev.answer_clean}</p>
                    </details>
                  )}
                </div>
              ) : (
                <p className="mt-2 text-xs text-gray-400">답변 원문이 저장되지 않은 이전 형식의 결과입니다.</p>
              )}
              <p className="mt-2 text-sm text-gray-700 leading-relaxed">
                <span className="text-[11px] font-bold text-gray-400 mr-1">평가</span>
                {ev.feedback}
              </p>
              {ev.reason && (
                <div className="mt-2">
                  <button
                    onClick={() =>
                      setOpenReasons((prev) => {
                        const next = new Set(prev);
                        if (next.has(i)) next.delete(i);
                        else next.add(i);
                        return next;
                      })
                    }
                    className="text-xs font-semibold text-brand hover:underline"
                  >
                    {openReasons.has(i) ? "▲ 채점 근거 접기" : "▼ 왜 이 점수인가요? (채점 근거)"}
                  </button>
                  {openReasons.has(i) && (
                    <div className="mt-2 rounded-md bg-brand-tint/60 border border-brand/20 p-3 text-xs text-gray-700 leading-relaxed">
                      {ev.reason}
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
      )}

      {/* ── 이상 행동 기록 (치팅 감지) — 관리자 전용, 모든 탭에서 표시 ── */}
      <div className="mt-5 rounded-lg border border-border-subtle bg-white p-6 mb-5">
        <h2 className="text-lg font-semibold text-foreground mb-1">이상 행동 기록</h2>
        <p className="text-xs text-gray-400 mb-3">
          면접 중 브라우저에서 감지된 이벤트입니다. 다른 앱에서의 복사/클립보드 변화는 감지 범위 밖입니다.
        </p>
        {!cheat || Object.keys(cheat.counts).length === 0 ? (
          <p className="rounded-md bg-emerald-50 border border-emerald-100 px-4 py-3 text-sm text-emerald-700">
            감지된 이상 행동이 없습니다.
          </p>
        ) : (
          <>
            <div className="flex flex-wrap gap-2 mb-3">
              {Object.entries(cheat.counts).map(([type, count]) => (
                <span key={type} className="text-xs font-bold px-3 py-1.5 rounded-full bg-amber-100 text-amber-800">
                  {CHEAT_LABELS[type] ?? type} {count}회
                </span>
              ))}
            </div>
            <button onClick={() => setCheatOpen((v) => !v)} className="text-xs font-semibold text-brand hover:underline">
              {cheatOpen ? "▲ 발생 시각 접기" : `▼ 발생 시각 보기 (${cheat.events.length}건)`}
            </button>
            {cheatOpen && (
              <div className="mt-2 max-h-48 overflow-y-auto rounded-md border border-border-subtle bg-surface p-3 space-y-1">
                {cheat.events.map((e, i) => (
                  <p key={i} className="text-xs text-gray-600">
                    {formatKstDate(e.occurred_at)} — {CHEAT_LABELS[e.type] ?? e.type}
                  </p>
                ))}
              </div>
            )}
          </>
        )}
      </div>

      {/* ── 면접 화면 녹화 — 관리자 전용, 모든 탭에서 표시 ── */}
      {hasRecording && (
        <div className="rounded-lg border border-border-subtle bg-white p-6 mb-5">
          <h2 className="text-lg font-semibold text-foreground mb-3">면접 화면 녹화</h2>
          <video
            controls
            preload="metadata"
            className="w-full max-h-[420px] rounded-md bg-black"
            src={`${API_BASE}/api/interview/${detail.session_id ?? params.sessionId}/recording`}
          />
        </div>
      )}
    </div>
  );
}
