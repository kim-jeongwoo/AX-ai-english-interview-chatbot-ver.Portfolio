"use client";

import { useEffect, useMemo, useState } from "react";
import {
  API_BASE, buildCefrCounts, buildDailyAvgScore, buildDailyCounts, buildDayKeys,
  CEFR_TABLE, COMPARE_COLOR, CompareBars, CompareEntry, DistParams, NormalCurveView,
  PageTitle, RadarChart, RadarOverlay, SCORE_AREAS,
  SEASONS, SEASON_DUMMY_AVERAGES, SEASON_DUMMY_DIST, SeasonKey, TrendLineChart,
} from "../shared";

type SessionRow = { created_at: string | null; cefr_grade: string | null; total_score: number | null };

// 채용 통계 대시보드 (Phase 2 피드백: 다중 시즌 밀착 스택 막대 + 레이더 hover 강조)
// 과거 시즌 데이터는 [시연용 더미], '현시점'은 서버 집계 실데이터.

const RECRUIT_TYPES = ["전체", "공채", "수시"] as const;

export default function StatsPage() {
  // 기준 시즌(brand) 1개 + 비교 시즌 다중 선택(개수 제한 없음, 각 시즌 고유색)
  const [baseSeason, setBaseSeason] = useState<SeasonKey>("current");
  const [compareSeasons, setCompareSeasons] = useState<SeasonKey[]>(["2026H1"]);
  const [hoveredSeason, setHoveredSeason] = useState<SeasonKey | null>(null);
  const [recruitType, setRecruitType] = useState<(typeof RECRUIT_TYPES)[number]>("전체");
  const [currentAvg, setCurrentAvg] = useState<Record<string, number> | null>(null);
  const [currentMeta, setCurrentMeta] = useState<{ count: number; total: number | null }>({ count: 0, total: null });
  // Phase 3 정규분포 뷰 — 막대 비교와 탭 전환, '현시점' 분포는 서버 집계
  const [statView, setStatView] = useState<"bars" | "dist">("bars");
  const [distMetric, setDistMetric] = useState<string>("total");
  const [serverDist, setServerDist] = useState<{ metrics: Record<string, DistParams>; total: DistParams | null } | null>(null);
  const [sessions, setSessions] = useState<SessionRow[] | null>(null);

  useEffect(() => {
    fetch(`${API_BASE}/api/interview/sessions`)
      .then((r) => (r.ok ? r.json() : []))
      .then((d: SessionRow[]) => setSessions(Array.isArray(d) ? d : []))
      .catch(() => {});
  }, []);

  // 최근 14일 지원자(면접 세션) 수 추이 — /api/interview/sessions 실데이터 집계 (임의 생성 아님)
  const applicantTrend = useMemo(() => {
    if (!sessions) return null;
    const days = buildDayKeys(Date.now(), 14);
    const counts = buildDailyCounts(sessions, days);
    return days.map((day, i) => ({ day, count: counts[i] }));
  }, [sessions]);

  // 최근 14일 평균 점수 추이 — /api/interview/sessions 실데이터 집계, 점수 찍힌 날이 2일 미만이면 생략(가짜 추이 방지)
  const scoreTrend = useMemo(() => {
    if (!sessions) return null;
    const days = buildDayKeys(Date.now(), 14);
    const avgs = buildDailyAvgScore(sessions, days);
    return avgs ? days.map((day, i) => ({ day, value: avgs[i] })) : null;
  }, [sessions]);

  // CEFR 등급 분포 — 저장된 세션의 cefr_grade 실값을 등급표 순서대로 집계
  const cefrDistribution = useMemo(() => {
    if (!sessions) return null;
    const counts = buildCefrCounts(sessions);
    if (!counts) return CEFR_TABLE.map((b) => ({ grade: b.grade, label: b.label, count: 0 }));
    return CEFR_TABLE.map((b, i) => ({ grade: b.grade, label: b.label, count: counts[i] }));
  }, [sessions]);

  useEffect(() => {
    if (statView !== "dist" || baseSeason !== "current" || serverDist) return;
    fetch(`${API_BASE}/api/interview/stats/distribution`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => d && setServerDist({ metrics: d.metrics ?? {}, total: d.total ?? null }))
      .catch(() => {});
  }, [statView, baseSeason, serverDist]);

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

  useEffect(() => {
    fetch(`${API_BASE}/api/interview/stats/current-average`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d?.averages) {
          setCurrentAvg(d.averages);
          setCurrentMeta({ count: d.count, total: d.total_score_avg });
        }
      })
      .catch(() => {});
  }, []);

  const seasonData = (key: SeasonKey): Record<string, number> | null =>
    key === "current" ? currentAvg : SEASON_DUMMY_AVERAGES[key];
  const seasonLabel = (key: SeasonKey) => SEASONS.find((s) => s.key === key)!.label;

  const baseData = seasonData(baseSeason);

  // 선택 시즌들 — 레이더 오버레이(점선)와 밀착 스택 막대가 같은 목록을 공유
  const compares: CompareEntry[] = useMemo(
    () =>
      compareSeasons
        .filter((k) => k !== baseSeason)
        .map((key) => {
          const meta = SEASONS.find((s) => s.key === key)!;
          const data = seasonData(key);
          return data ? { data, color: meta.color, label: meta.label } : null;
        })
        .filter(Boolean) as CompareEntry[],
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [compareSeasons, baseSeason, currentAvg]
  );
  const overlays: RadarOverlay[] = compares;
  const hoveredLabel = hoveredSeason ? seasonLabel(hoveredSeason) : null;

  const chipCls = (on: boolean, color: string) =>
    `text-xs px-3 py-1.5 rounded-full border font-semibold transition-colors ${on ? "text-white" : "text-gray-600 bg-white hover:bg-surface"}`;

  return (
    <div className="max-w-7xl mx-auto">
      <PageTitle
        title="채용 통계"
        desc="기준 시즌과 비교 시즌을 골라 평균 지표를 2색으로 비교합니다. 과거 시즌은 시연용 데이터, '현시점'은 전체 결과의 실시간 평균입니다."
      />

      {/* 필터 */}
      <section className="rounded-lg border border-border-subtle bg-white p-5 mb-5 space-y-3">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs font-bold text-gray-500 w-24">기준 시즌</span>
          {SEASONS.map((s) => (
            <button
              key={s.key}
              onClick={() => setBaseSeason(s.key)}
              className={chipCls(baseSeason === s.key, "#a50034")}
              style={baseSeason === s.key ? { backgroundColor: "#a50034", borderColor: "#a50034" } : { borderColor: "#d1d5db" }}
            >
              {s.label}{s.dummy ? " (시연)" : ` (실시간 ${currentMeta.count}건)`}
            </button>
          ))}
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs font-bold text-gray-500 w-24">비교 시즌</span>
          {SEASONS.filter((s) => s.key !== baseSeason).map((s) => {
            const on = compareSeasons.includes(s.key);
            return (
              <button
                key={s.key}
                onClick={() =>
                  setCompareSeasons((p) => (on ? p.filter((k) => k !== s.key) : [...p, s.key]))
                }
                onMouseEnter={() => on && setHoveredSeason(s.key)}
                onMouseLeave={() => setHoveredSeason((prev) => (prev === s.key ? null : prev))}
                className={chipCls(on, s.color)}
                style={on ? { backgroundColor: s.color, borderColor: s.color } : { borderColor: "#d1d5db" }}
              >
                {s.label}
              </button>
            );
          })}
          <span className="text-[10px] text-gray-400">복수 선택 가능 · 선택된 버튼에 마우스를 올리면 레이더에서 강조</span>
        </div>
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex items-center gap-2">
            <span className="text-xs font-bold text-gray-500">채용 구분</span>
            {RECRUIT_TYPES.map((t) => (
              <button
                key={t}
                onClick={() => setRecruitType(t)}
                className={`text-xs px-3 py-1 rounded-full border font-semibold ${recruitType === t ? "bg-brand text-white border-brand" : "text-gray-600 border-gray-300 hover:bg-surface"}`}
              >
                {t}
              </button>
            ))}
            <span className="text-[10px] text-gray-400">구분 데이터는 스키마 확장 후 축적 (현재 전체 기준)</span>
          </div>
        </div>
      </section>

      <div className="grid lg:grid-cols-2 gap-5">
        {/* 레이더 */}
        <section className="rounded-lg border border-border-subtle bg-white p-6">
          <h2 className="text-base font-semibold text-foreground mb-3">시즌 평균 비교 (9각형)</h2>
          {baseData ? (
            <>
              <RadarChart data={baseData} overlays={overlays} hoveredLabel={hoveredLabel} />
              <p className="text-center text-xs mt-1 text-brand">■ {seasonLabel(baseSeason)} (기준)</p>
            </>
          ) : (
            <p className="text-sm text-gray-500 py-10 text-center">
              {baseSeason === "current" ? "저장된 면접 결과가 아직 없습니다." : "시즌 데이터가 없습니다."}
            </p>
          )}
        </section>

        {/* 밀착 스택 비교 막대 ↔ 정규분포 (탭 전환) */}
        <section className="rounded-lg border border-border-subtle bg-white p-6">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-base font-semibold text-foreground">
              {statView === "bars" ? "항목별 평균 비교" : "점수 정규분포"}
              {statView === "bars" && compares.length > 0 && (
                <span className="text-xs font-normal text-gray-400 ml-2">
                  {seasonLabel(baseSeason)} vs {compares.map((c) => c.label).join(", ")}
                </span>
              )}
            </h2>
            <div className="flex gap-1">
              {([["bars", "막대 비교"], ["dist", "정규분포"]] as const).map(([v, label]) => (
                <button
                  key={v}
                  onClick={() => setStatView(v)}
                  className={`text-xs px-3 py-1 rounded-full border font-semibold transition-colors ${
                    statView === v ? "bg-brand text-white border-brand" : "text-gray-600 bg-white border-gray-300 hover:bg-surface"
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>
          {statView === "bars" ? (
            baseData ? (
              <CompareBars primary={baseData} compares={compares} />
            ) : (
              <p className="text-sm text-gray-500 py-10 text-center">기준 시즌 데이터가 없습니다.</p>
            )
          ) : (
            <div className="space-y-2">
              <select
                value={distMetric}
                onChange={(e) => setDistMetric(e.target.value)}
                className="text-xs border border-gray-300 rounded-md px-2 py-1 bg-white text-gray-700"
              >
                <option value="total">종합 점수</option>
                {SCORE_AREAS.map((a) => (
                  <option key={a.key} value={a.key}>{a.label}</option>
                ))}
              </select>
              <NormalCurveView dist={distFor(baseSeason, distMetric)} />
              <p className="text-[10px] text-gray-400">
                기준 시즌({seasonLabel(baseSeason)})의 평균·표준편차로 그린 분포입니다. 과거 시즌은 시연용, 현시점은 서버 집계 실데이터입니다.
              </p>
            </div>
          )}
        </section>
      </div>

      {/* 시즌 추이 꺾은선 */}
      <section className="mt-5 rounded-lg border border-border-subtle bg-white p-6">
        <h2 className="text-base font-semibold text-foreground mb-3">시즌별 평균 총점 추이</h2>
        <svg viewBox="0 0 560 180" className="w-full">
          {[20, 40, 60, 80, 100].map((v) => (
            <g key={v}>
              <line x1={40} x2={540} y1={160 - v * 1.4} y2={160 - v * 1.4} stroke="#e5e7eb" strokeWidth="0.5" />
              <text x={32} y={163 - v * 1.4} fontSize="9" fill="#9ca3af" textAnchor="end">{v}</text>
            </g>
          ))}
          {(() => {
            const trend = SEASONS.map((s, i) => {
              const data = seasonData(s.key);
              let avg: number | null = null;
              if (s.key === "current" && currentMeta.total != null) avg = Math.round(currentMeta.total);
              else if (data) {
                const vals = Object.values(data);
                avg = Math.round(vals.reduce((a, b) => a + b, 0) / vals.length);
              }
              return { ...s, avg, x: 70 + i * 110, y: avg != null ? 160 - avg * 1.4 : null };
            });
            const line = trend.filter((p) => p.y != null);
            return (
              <>
                <polyline points={line.map((p) => `${p.x},${p.y}`).join(" ")} fill="none" stroke="#a50034" strokeWidth="2" />
                {trend.map((p) => (
                  <g key={p.key}>
                    {p.y != null && <circle cx={p.x} cy={p.y} r="4" fill={p.key === baseSeason ? "#a50034" : COMPARE_COLOR} />}
                    {p.y != null && <text x={p.x} y={p.y - 10} fontSize="10" fontWeight="bold" fill="#374151" textAnchor="middle">{p.avg}</text>}
                    <text x={p.x} y={175} fontSize="9" fill="#6b7280" textAnchor="middle">{p.label}{p.dummy ? "*" : ""}</text>
                  </g>
                ))}
              </>
            );
          })()}
        </svg>
        <p className="text-[10px] text-gray-400 mt-1">* 표시 시즌은 시연용 데이터입니다. 현시점은 저장된 결과 {currentMeta.count}건의 실시간 평균입니다.</p>
      </section>

      <div className="grid lg:grid-cols-2 gap-5 mt-5">
        {/* 지원자 수 추이 — 실데이터(/api/interview/sessions) 일별 집계 */}
        <section className="rounded-lg border border-border-subtle bg-white p-6">
          <h2 className="text-base font-semibold text-foreground mb-3">지원자 수 추이 (최근 14일)</h2>
          <TrendLineChart
            data={applicantTrend ? applicantTrend.map((p) => ({ day: p.day, value: p.count })) : null}
            color="#0057a8"
            emptyMessage="최근 14일간 저장된 면접 결과가 없습니다."
          />
        </section>

        {/* 평균 점수 추이 — 실데이터(/api/interview/sessions) 일별 집계 */}
        <section className="rounded-lg border border-border-subtle bg-white p-6">
          <h2 className="text-base font-semibold text-foreground mb-3">평균 점수 추이 (최근 14일)</h2>
          <TrendLineChart
            data={scoreTrend}
            color="#a50034"
            emptyMessage="점수가 기록된 날이 2일 미만이라 추이를 표시할 수 없습니다."
          />
        </section>

        {/* CEFR 등급 분포 — 실데이터(/api/interview/sessions) 등급별 집계 */}
        <section className="rounded-lg border border-border-subtle bg-white p-6 lg:col-span-2">
          <h2 className="text-base font-semibold text-foreground mb-3">CEFR 등급 분포</h2>
          {cefrDistribution && cefrDistribution.some((b) => b.count > 0) ? (
            <div className="space-y-2">
              {(() => {
                const max = Math.max(1, ...cefrDistribution.map((b) => b.count));
                return cefrDistribution.map((b) => (
                  <div key={b.grade} className="flex items-center gap-3">
                    <span className="w-16 shrink-0 text-xs text-gray-600">{b.grade} <span className="text-gray-400">{b.label}</span></span>
                    <div className="relative flex-1 h-4 rounded-full bg-gray-100 overflow-hidden">
                      <div
                        className="absolute inset-y-0 left-0 rounded-full bg-brand"
                        style={{ width: `${(b.count / max) * 100}%` }}
                      />
                    </div>
                    <span className="w-8 shrink-0 text-xs font-bold text-gray-700 text-right">{b.count}</span>
                  </div>
                ));
              })()}
            </div>
          ) : (
            <p className="text-sm text-gray-500 py-10 text-center">저장된 면접 결과가 없습니다.</p>
          )}
        </section>
      </div>
    </div>
  );
}
