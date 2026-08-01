"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { authFetch } from "@/lib/auth";
import {
  API_BASE, buildCefrCounts, buildDailyAvgScore, buildDailyCounts, buildDayKeys,
  CEFR_TABLE, MiniBars, MiniTrendLine, PageTitle, RECENT_UPDATES, Sparkline,
} from "./shared";

const CARDS = [
  { href: "/admin/pending", icon: "✅", title: "승인 대기", desc: "면접자 가입 승인 처리", countKey: "pending" },
  { href: "/admin/results", icon: "📋", title: "면접 결과 목록", desc: "완료된 면접의 평가 결과 확인", countKey: "sessions" },
  { href: "/admin/questions", icon: "💬", title: "공통 질문 관리", desc: "출제 질문·면접 설정 편집" },
  { href: "/admin/followups", icon: "🔁", title: "꼬리 질문 관리", desc: "꼬리질문 생성 범위·풀 현황" },
  { href: "/admin/stats", icon: "📊", title: "채용 통계", desc: "시즌별 지표·추이 대시보드" },
  { href: "/admin/scoring", icon: "🎯", title: "점수 측정 방식", desc: "CEFR 9개 영역 채점 공식·기준" },
  { href: "/admin/feedback", icon: "📝", title: "피드백 기준", desc: "강점/개선점 작성 기준 (회사 방향)" },
];

type KpiCardData = {
  label: string;
  href: string;
  accent: string;      // 화살표·숫자·그래프 색
  accentBg: string;    // 아이콘 배지 배경
  value: string;
  diff: string;
  diffTone: "up" | "down" | "flat";
  icon: string;
  // 실제 데이터가 없는 값은 undefined — 가짜 그래프를 만들지 않는다
  spark?: number[];
  bars?: number[];
};

// UI 표시 전용 — KPI 요약 카드 (데이터 fetch 없음, 상위에서 계산된 값만 표시)
// 아이콘은 원형 배지로 강조, 값은 대형 볼드로 시각적 비중을 키움 (기존 카드 스타일 유지)
function KpiCard({ data, onClick }: { data: KpiCardData; onClick: () => void }) {
  return (
    <button
      onClick={onClick}
      className="rounded-xl border border-gray-100 bg-white p-4 text-left shadow-sm transition-all duration-200 hover:shadow-lg hover:border-brand cursor-pointer"
    >
      <div className="flex items-center gap-2.5">
        <span
          className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl text-xl"
          style={{ background: data.accentBg }}
          aria-hidden="true"
        >
          {data.icon}
        </span>
        <span className="text-sm font-medium text-gray-500">{data.label}</span>
      </div>
      <div className="mt-2 flex items-end justify-between">
        <div>
          <p className="text-2xl font-black tracking-tight text-foreground">{data.value}</p>
          <p className="mt-0.5 text-xs text-gray-400">
            전일 대비{" "}
            {data.diff ? (
              <span className="font-bold" style={{ color: data.accent }}>{data.diff}</span>
            ) : (
              <span className="font-semibold text-gray-400">-</span>
            )}
          </p>
        </div>
        {data.spark ? (
          <Sparkline data={data.spark} color={data.accent} w={100} h={36} />
        ) : data.bars ? (
          <MiniBars data={data.bars} color={data.accent} w={100} h={36} />
        ) : (
          <span className="text-xs text-gray-300">-</span>
        )}
      </div>
    </button>
  );
}

// 점수 → CEFR 등급 변환 (shared.tsx의 CEFR_TABLE 구간표 그대로 사용, 하드코딩 아님)
function scoreToCefrGrade(score: number): string {
  for (const band of CEFR_TABLE) {
    const [lo, hi] = band.range.split("~").map(Number);
    if (score >= lo && score <= hi) return band.grade;
  }
  return CEFR_TABLE[CEFR_TABLE.length - 1].grade;
}

type SessionRow = { created_at: string | null; total_score: number | null; cefr_grade: string | null };
type PendingUserRow = { created_at: string | null };

export default function AdminLandingPage() {
  const router = useRouter();
  const [counts, setCounts] = useState<{ pending?: number; sessions?: number }>({});
  const [sessions, setSessions] = useState<SessionRow[] | null>(null);
  const [pendingUsers, setPendingUsers] = useState<PendingUserRow[] | null>(null);
  const [avgScore, setAvgScore] = useState<number | null>(null);

  useEffect(() => {
    authFetch(`${API_BASE}/api/auth/pending-users`)
      .then((r) => (r.ok ? r.json() : []))
      .then((d: PendingUserRow[]) => {
        setCounts((p) => ({ ...p, pending: Array.isArray(d) ? d.length : 0 }));
        setPendingUsers(Array.isArray(d) ? d : []);
      })
      .catch(() => {});
    authFetch(`${API_BASE}/api/interview/sessions`)
      .then((r) => (r.ok ? r.json() : []))
      .then((d: SessionRow[]) => {
        setCounts((p) => ({ ...p, sessions: Array.isArray(d) ? d.length : 0 }));
        setSessions(Array.isArray(d) ? d : []);
      })
      .catch(() => {});
    authFetch(`${API_BASE}/api/interview/stats/current-average`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d && typeof d.total_score_avg === "number") setAvgScore(d.total_score_avg);
      })
      .catch(() => {});
  }, []);

  // KPI 카드용 최근 7일 추이 — 면접 수는 세션(오늘/전일 비교와 맞춰 7일), 승인 대기는 신규 가입 신청 기준
  const days7 = useMemo(() => buildDayKeys(Date.now(), 7), []);
  const sessionCounts7 = useMemo(() => (sessions ? buildDailyCounts(sessions, days7) : null), [sessions, days7]);
  const pendingSignups7 = useMemo(
    () => (pendingUsers ? buildDailyCounts(pendingUsers, days7) : null),
    [pendingUsers, days7]
  );
  const cefrBars = useMemo(() => (sessions ? buildCefrCounts(sessions) : undefined), [sessions]);

  const todayCount = sessionCounts7 ? sessionCounts7[sessionCounts7.length - 1] : null;
  const yesterdayCount = sessionCounts7 ? sessionCounts7[sessionCounts7.length - 2] : null;
  const todayDiff = todayCount != null && yesterdayCount != null ? todayCount - yesterdayCount : null;

  // 평균 점수·채용 통계 요약(14일) — 7일 창은 실제 채점 기록이 있는 날이 1일뿐이라 추이가 항상 생략됨.
  // /admin/stats와 동일한 14일 창을 써서 같은 실데이터를 더 안정적으로 보여준다.
  const days14 = useMemo(() => buildDayKeys(Date.now(), 14), []);
  const scoreSpark14 = useMemo(() => (sessions ? buildDailyAvgScore(sessions, days14) : undefined), [sessions, days14]);
  const applicantTrend14 = useMemo(
    () => (sessions ? buildDailyCounts(sessions, days14).map((count, i) => ({ day: days14[i], value: count })) : null),
    [sessions, days14]
  );

  // UI 표시 전용 — 승인 대기·평균 점수·CEFR 평균은 실데이터, 전일 대비가 없는 항목은 "-" 표시
  const kpiCards: KpiCardData[] = [
    {
      label: "오늘 면접",
      href: "/admin/results",
      accent: "#e11d48",
      accentBg: "#ffe4e9",
      value: todayCount != null ? `${todayCount}명` : "-",
      diff:
        todayDiff != null
          ? todayDiff > 0 ? `↑ ${todayDiff}명` : todayDiff < 0 ? `↓ ${-todayDiff}명` : ""
          : "",
      diffTone: todayDiff != null ? (todayDiff > 0 ? "up" : todayDiff < 0 ? "down" : "flat") : "flat",
      icon: "🗓️",
      spark: sessionCounts7 ?? undefined,
    },
    {
      label: "승인 대기",
      href: "/admin/pending",
      accent: "#16a34a",
      accentBg: "#dcfce7",
      value: counts.pending != null ? `${counts.pending}건` : "-",
      diff: "",
      diffTone: "flat",
      icon: "🕒",
      spark: pendingSignups7 ?? undefined,
    },
    {
      label: "평균 점수",
      href: "/admin/stats",
      accent: "#2563eb",
      accentBg: "#dbeafe",
      value: avgScore != null ? `${avgScore}점` : "-",
      diff: "",
      diffTone: "flat",
      icon: "📊",
      spark: scoreSpark14,
    },
    {
      label: "CEFR 평균",
      href: "/admin/scoring",
      accent: "#7c3aed",
      accentBg: "#ede9fe",
      value: avgScore != null ? scoreToCefrGrade(avgScore) : "-",
      diff: "",
      diffTone: "flat",
      icon: "🎯",
      bars: cefrBars,
    },
  ];

  return (
    <div className="max-w-7xl mx-auto">
      <PageTitle
        title="관리자 홈"
        desc="안녕하세요, 채용담당자님! 오늘의 주요 현황을 확인하고 관리할 항목을 선택하세요."
      />

      <div className="space-y-3">
        {/* 1. KPI */}
        <div className="grid sm:grid-cols-2 xl:grid-cols-4 gap-4">
          {kpiCards.map((kpi) => (
            <KpiCard key={kpi.label} data={kpi} onClick={() => router.push(kpi.href)} />
          ))}
        </div>

        {/* 2. 승인 대기 ~ 피드백 바로가기 — 기존 카드 디자인/구성 유지, 바로가기 버튼만 우측에 추가.
            "채용 통계" 카드에만 실데이터 기반 작은 꺾은선 그래프를 추가 (새 섹션 아님) */}
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {CARDS.map((card) =>
            card.href === "/admin/feedback" ? (
              /* 마지막 줄에 혼자 남는 카드 — 가로형 컴팩트로 높이 축소 (한 화면 유지용) */
              <button
                key={card.href}
                onClick={() => router.push(card.href)}
                className="rounded-lg border border-border-subtle bg-white p-3 text-left hover:border-brand hover:shadow-sm transition-all group flex items-center gap-3"
              >
                <span className="text-2xl shrink-0">{card.icon}</span>
                <div className="min-w-0 flex-1">
                  <h2 className="text-base font-bold text-foreground group-hover:text-brand transition-colors">
                    {card.title}
                  </h2>
                  <p className="text-xs text-gray-500 truncate">{card.desc}</p>
                </div>
                <span
                  className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-gray-200 text-lg leading-none text-gray-400 group-hover:border-brand group-hover:text-brand transition-colors"
                  aria-hidden="true"
                >
                  ›
                </span>
              </button>
            ) : (
            <button
              key={card.href}
              onClick={() => router.push(card.href)}
              className="rounded-lg border border-border-subtle bg-white p-4 text-left hover:border-brand hover:shadow-sm transition-all group"
            >
              <div className="flex items-start justify-between">
                <span className="text-3xl">{card.icon}</span>
                {card.countKey && counts[card.countKey as keyof typeof counts] != null && (
                  <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-brand-tint text-brand">
                    {counts[card.countKey as keyof typeof counts]}건
                  </span>
                )}
              </div>
              <div className="mt-2 flex items-center justify-between gap-3">
                <div className="min-w-0">
                  <h2 className="text-base font-bold text-foreground group-hover:text-brand transition-colors">
                    {card.title}
                  </h2>
                  <p className="mt-1 text-xs text-gray-500">{card.desc}</p>
                </div>
                {card.href === "/admin/stats" &&
                  (applicantTrend14 && applicantTrend14.some((p) => p.value > 0) ? (
                    <MiniTrendLine data={applicantTrend14.map((p) => p.value)} color="#0057a8" w={90} h={32} />
                  ) : (
                    <span className="shrink-0 text-xs text-gray-300">-</span>
                  ))}
                <span
                  className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-gray-200 text-lg leading-none text-gray-400 group-hover:border-brand group-hover:text-brand transition-colors"
                  aria-hidden="true"
                >
                  ›
                </span>
              </div>
            </button>
            )
          )}
        </div>

        {/* 3. 최근 업데이트 — 맨 아래로 이동 */}
        <section className="rounded-xl border border-gray-100 bg-white p-3 shadow-sm">
          <div className="mb-2 flex items-center justify-between">
            <h2 className="text-base font-semibold text-foreground">최근 업데이트</h2>
            <button
              onClick={() => router.push("/admin/updates")}
              className="text-xs font-semibold text-brand hover:underline shrink-0"
            >
              더보기 &gt;
            </button>
          </div>
          <div className="flex gap-3 overflow-x-auto -mx-1 px-1">
            {RECENT_UPDATES.slice(0, 4).map((update) => (
              <div
                key={update.text}
                className="min-w-0 flex-1 shrink-0 basis-52 rounded-lg border border-gray-100 bg-surface p-2.5"
              >
                <p className="text-xs text-gray-400">{update.date}</p>
                <p className="mt-0.5 text-xs text-gray-700 line-clamp-1" title={update.text}>{update.text}</p>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
