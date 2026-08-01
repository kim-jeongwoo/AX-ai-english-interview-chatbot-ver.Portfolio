"use client";

// 관리자 페이지 공통 상수/컴포넌트 — 점수 영역 한글화, 레이더 차트, 날짜 포맷

export const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "https://ax-api.vocal-fit.com";

// 9개 채점 영역: 한글명 + 점수 측정 방식 페이지 앵커 id (딥링크용)
export const SCORE_AREAS: { key: string; label: string; anchor: string }[] = [
  { key: "fluency", label: "유창성", anchor: "fluency" },
  { key: "content_organization", label: "내용구성", anchor: "content_organization" },
  { key: "grammar", label: "문법", anchor: "grammar" },
  { key: "complexity", label: "문장복잡도", anchor: "complexity" },
  { key: "vocabulary", label: "어휘다양성", anchor: "vocabulary" },
  { key: "pronunciation", label: "발음", anchor: "pronunciation" },
  { key: "response_length", label: "응답길이", anchor: "response_length" },
  { key: "speech_rate", label: "말속도", anchor: "speech_rate" },
  { key: "intonation", label: "억양", anchor: "intonation" },
];

export const SCORE_LABEL_MAP: Record<string, string> = Object.fromEntries(
  SCORE_AREAS.map((a) => [a.key, a.label])
);

export const CEFR_KO_LABEL: Record<string, string> = {
  A1: "입문", A2: "초급", B1: "중급", B2: "중상급", C1: "상급", C2: "최상급",
};

export const CEFR_TABLE = [
  { grade: "A1", range: "0~20", label: "입문", pass: false },
  { grade: "A2", range: "21~35", label: "초급", pass: false },
  { grade: "B1", range: "36~50", label: "중급", pass: true },
  { grade: "B2", range: "51~70", label: "중상급", pass: true },
  { grade: "C1", range: "71~85", label: "상급", pass: true },
  { grade: "C2", range: "86~100", label: "최상급", pass: true },
];

// 면접 결과 화면의 항목 클릭 팝오버용 요약 설명 (세부 공식은 /admin/scoring 참조)
export const SCORING_SUMMARIES: Record<string, { name: string; weight: string; method: string; summary: string }> = {
  fluency: { name: "유창성", weight: "20%", method: "코드 계산",
    summary: "답변 속 종속절(because, which 등으로 이어지는 절) 사용 빈도를 구문 분석으로 측정합니다. 절을 자연스럽게 이어 말할수록 높아지며, 발화 시작 시간 항목은 현재 고정값입니다." },
  content_organization: { name: "내용구성", weight: "20%", method: "AI 판정",
    summary: "질문 관련성, 구체적 예시, 연결어, 상황-과제-행동-결과(STAR) 서사의 깊이를 AI가 평가 기준 문서에 따라 판정합니다. 측정 가능한 성과가 있을수록 높습니다." },
  grammar: { name: "문법", weight: "15%", method: "AI 판정",
    summary: "주어-동사 일치, 관사, 시제, 전치사, 동사 형태, 조동사 6개 유형의 오류만 찾아 '오류 없는 절 비율'로 점수화합니다. 구어체 문장 조각은 오류로 치지 않습니다." },
  complexity: { name: "문장복잡도", weight: "15%", method: "코드 계산",
    summary: "문장당 절 수(절 밀도)와 평균 문장 길이를 각각 점수화해 50:50으로 합산합니다. 단문 나열보다 적절한 복합문 구조가 유리합니다." },
  vocabulary: { name: "어휘다양성", weight: "10%", method: "코드 계산",
    summary: "코퍼스 기준 고급(저빈도) 어휘 비율과 어휘 다양성 지수(Guiraud)를 50:50으로 합산합니다. 다양한 어휘를 쓸수록 높습니다." },
  pronunciation: { name: "발음", weight: "10%", method: "음성 전용",
    summary: "음성 답변의 음성 인식 신뢰도를 활용합니다. 텍스트 입력 답변은 측정할 수 없어 80점 고정입니다." },
  response_length: { name: "응답길이", weight: "5%", method: "코드 계산",
    summary: "답변의 영어 단어 수 기준입니다. 30단어 이하 20점부터 200단어 이상 100점까지 구간별 선형 보간으로 점수화합니다." },
  speech_rate: { name: "말속도", weight: "3%", method: "음성 전용",
    summary: "음성 답변의 분당 단어 수(WPM)를 측정합니다. 음성 데이터가 없으면 70점 고정입니다." },
  intonation: { name: "억양", weight: "2%", method: "음성 전용",
    summary: "음성의 피치(음높이) 변화를 분석합니다. 음성 데이터가 없으면 60점 고정입니다." },
};

export const formatKstDate = (value?: string | null) => {
  if (!value) return "-";
  const date = new Date(value + (value.includes("+") ? "" : "+00:00"));
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString("ko-KR", { timeZone: "Asia/Seoul" });
};

export function PageTitle({ title, desc }: { title: string; desc?: string }) {
  return (
    <div className="mb-6">
      <h1 className="text-2xl font-bold text-foreground">{title}</h1>
      {desc && <p className="text-sm text-gray-500 mt-1">{desc}</p>}
    </div>
  );
}

// UI 표시 전용 — 스파크라인 미니 추이 그래프 (KPI 카드·통계 페이지 공용)
export function Sparkline({ data, color = "#a50034", w = 64, h = 22 }: { data: number[]; color?: string; w?: number; h?: number }) {
  const max = Math.max(...data);
  const min = Math.min(...data);
  const range = max - min || 1;
  const points = data
    .map((v, i) => `${(i / (data.length - 1)) * w},${h - ((v - min) / range) * h}`)
    .join(" ");
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} aria-hidden="true" className="shrink-0">
      <polyline points={points} fill="none" stroke={color} strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

// UI 표시 전용 — 실제 데이터 연동 전까지 사용하는 더미 최근 업데이트 목록.
// 관리자 홈(가로 카드 요약)과 /admin/updates(전체 목록)가 함께 사용한다.
// 실제 릴리즈 이력 (최신순) — 새 배포 시 맨 위에 추가
export const RECENT_UPDATES = [
  { date: "2026-07-16", text: "관리자 홈 대시보드 개편 — KPI 카드·바로가기·업데이트 타임라인, 면접 화면 고정 레이아웃" },
  { date: "2026-07-09", text: "MVP v2.3 — STT 전문용어 교정·전사 정제 파이프라인·골든셋 채점 검증 체계" },
  { date: "2026-07-09", text: "MVP v2.2 — 채점 공정성 개선(실측 전환·비영어 감점·합격 컷), 시즌 비교·정규분포 통계, 채점 리포트 3탭" },
  { date: "2026-07-08", text: "MVP v2.1 — 탭 신원 스냅샷, 토익스피킹 점수 환산" },
  { date: "2026-07-08", text: "로컬 LLM(GLM-4-9B) 전환 — 외부 API 의존 제거, 응답 안정화" },
  { date: "2026-07-07", text: "MVP v2.0 — 6개 파트 브랜치 통합, 본인인증 개선, 질문 풀 52만 문항 구축" },
  { date: "2026-07-02", text: "MVP v1.0 배포 — ax.vocal-fit.com 오픈" },
];

// created_at(서버 저장 시각, 타임존 표기 없으면 UTC)을 KST 기준 YYYY-MM-DD로 변환
// (관리자 홈 KPI·채용 통계 페이지가 공용으로 사용하는 일자 집계 키)
export function kstDateKey(value: string | null | undefined): string | null {
  if (!value) return null;
  const d = new Date(value + (value.includes("+") ? "" : "+00:00"));
  if (Number.isNaN(d.getTime())) return null;
  return d.toLocaleDateString("en-CA", { timeZone: "Asia/Seoul" });
}

// 최근 N일 KST 일자 키 배열(오늘 포함) — 일별 집계 함수들의 공통 x축
export function buildDayKeys(nowMs: number, days: number): string[] {
  return Array.from({ length: days }, (_, i) =>
    new Date(nowMs - (days - 1 - i) * 86_400_000).toLocaleDateString("en-CA", { timeZone: "Asia/Seoul" })
  );
}

// created_at 기준 일자별 건수 집계 (면접 세션 수·신규 가입 신청 수 등 공용)
export function buildDailyCounts(items: { created_at: string | null }[], dayKeys: string[]): number[] {
  const countByDay = new Map(dayKeys.map((d) => [d, 0]));
  for (const item of items) {
    const key = kstDateKey(item.created_at);
    if (key != null && countByDay.has(key)) countByDay.set(key, (countByDay.get(key) ?? 0) + 1);
  }
  return dayKeys.map((d) => countByDay.get(d) ?? 0);
}

// created_at 기준 일자별 평균 점수 집계. 점수가 찍힌 날이 2일 미만이면 undefined(가짜 추이 방지)
export function buildDailyAvgScore(
  items: { created_at: string | null; total_score: number | null }[],
  dayKeys: string[]
): number[] | undefined {
  const sumByDay = new Map<string, number>();
  const countByDay = new Map<string, number>();
  for (const item of items) {
    const key = kstDateKey(item.created_at);
    if (key == null || typeof item.total_score !== "number" || !dayKeys.includes(key)) continue;
    sumByDay.set(key, (sumByDay.get(key) ?? 0) + item.total_score);
    countByDay.set(key, (countByDay.get(key) ?? 0) + 1);
  }
  const scoredDays = dayKeys.filter((d) => (countByDay.get(d) ?? 0) > 0);
  if (scoredDays.length < 2) return undefined;
  return dayKeys.map((d) => {
    const c = countByDay.get(d) ?? 0;
    return c > 0 ? Math.round((sumByDay.get(d)! / c) * 10) / 10 : 0;
  });
}

// cefr_grade 실값 기준 등급별 건수 집계 (CEFR_TABLE 순서). 등급 기록이 하나도 없으면 undefined
export function buildCefrCounts(items: { cefr_grade: string | null }[]): number[] | undefined {
  if (!items.some((i) => i.cefr_grade)) return undefined;
  const counts = new Map(CEFR_TABLE.map((b) => [b.grade, 0]));
  for (const item of items) {
    if (item.cefr_grade && counts.has(item.cefr_grade)) counts.set(item.cefr_grade, (counts.get(item.cefr_grade) ?? 0) + 1);
  }
  return CEFR_TABLE.map((b) => counts.get(b.grade) ?? 0);
}

// UI 표시 전용 — 등급·구간별 소형 막대 스파크(예: CEFR 분포). Sparkline과 같은 카드 폭(64x22)
export function MiniBars({ data, color = "#a50034", w = 64, h = 22 }: { data: number[]; color?: string; w?: number; h?: number }) {
  const max = Math.max(1, ...data);
  const bw = w / data.length;
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} aria-hidden="true" className="shrink-0">
      {data.map((v, i) => {
        const barH = (v / max) * h;
        return (
          <rect
            key={i}
            x={i * bw + 1}
            y={h - barH}
            width={Math.max(1, bw - 2)}
            height={barH}
            fill={color}
            opacity={v > 0 ? 1 : 0.15}
          />
        );
      })}
    </svg>
  );
}

// UI 표시 전용 — 카드 안에 작게 들어가는 미니 꺾은선(라벨 없음). Sparkline과 같은 폭(64x22)
export function MiniTrendLine({ data, color = "#0057a8", w = 64, h = 22 }: { data: number[]; color?: string; w?: number; h?: number }) {
  const max = Math.max(1, ...data);
  const points = data
    .map((v, i) => `${(i / Math.max(1, data.length - 1)) * w},${h - (v / max) * h}`)
    .join(" ");
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} aria-hidden="true" className="shrink-0">
      <polyline points={points} fill="none" stroke={color} strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

// UI 표시 전용 — 일자별 실데이터 추이 꺾은선 그래프 (채용 통계·관리자 홈 공용)
export function TrendLineChart({
  data,
  color = "#0057a8",
  emptyMessage = "표시할 데이터가 없습니다.",
  height = 160,
}: {
  data: { day: string; value: number }[] | null;
  color?: string;
  emptyMessage?: string;
  height?: number;
}) {
  if (!data || !data.some((p) => p.value > 0)) {
    return <p className="text-sm text-gray-500 py-10 text-center">{emptyMessage}</p>;
  }
  const max = Math.max(1, ...data.map((p) => p.value));
  const x0 = 30, x1 = 540, y0 = height - 30, top = height - 60;
  const sx = (i: number) => x0 + (i / (data.length - 1)) * (x1 - x0);
  const sy = (v: number) => y0 - (v / max) * top;
  const pts = data.map((p, i) => `${sx(i)},${sy(p.value)}`).join(" ");
  return (
    <svg viewBox={`0 0 560 ${height}`} className="w-full">
      <line x1={x0} x2={x1} y1={y0} y2={y0} stroke="#d1d5db" strokeWidth="1" />
      <polyline points={pts} fill="none" stroke={color} strokeWidth="2" />
      {data.map((p, i) => (
        <g key={p.day}>
          <circle cx={sx(i)} cy={sy(p.value)} r="2.5" fill={color} />
          {i % 2 === 0 && (
            <text x={sx(i)} y={y0 + 14} fontSize="8" fill="#9ca3af" textAnchor="middle">
              {p.day.slice(5)}
            </text>
          )}
        </g>
      ))}
    </svg>
  );
}

// ── 시즌 비교 오버레이 ─────────────────────────────────────
// 과거 시즌 4개는 [명시적 더미 데이터]입니다 — 시즌별 결과 축적 스키마(Phase 5 후속)가
// 붙기 전까지의 시연용. '현시점'만 서버 집계(/api/interview/stats/current-average) 실데이터.
export type SeasonKey = "2026H1" | "2026H2" | "2025H1" | "2025H2" | "current";

export const SEASONS: { key: SeasonKey; label: string; color: string; dummy: boolean }[] = [
  { key: "2026H1", label: "2026 상반기", color: "#0057a8", dummy: true },
  { key: "2026H2", label: "2026 하반기", color: "#00a651", dummy: true },
  { key: "2025H1", label: "2025 상반기", color: "#ff6b00", dummy: true },
  { key: "2025H2", label: "2025 하반기", color: "#7c3aed", dummy: true },
  { key: "current", label: "현시점", color: "#0ea5e9", dummy: false },
];

// 시즌별로 뚜렷하게 다른 프로필을 갖도록 구성 (겹쳐 봤을 때 모양 차이가 보이게):
// 2026H1=문법·정확성 강세 / 2026H2=내용·구성 강세, 발화량 부족 / 2025H1=전반 저조,
// 발음만 양호 / 2025H2=유창하지만 어휘·구성 빈약
export const SEASON_DUMMY_AVERAGES: Record<Exclude<SeasonKey, "current">, Record<string, number>> = {
  "2026H1": { fluency: 48, content_organization: 55, grammar: 92, complexity: 81, vocabulary: 44, pronunciation: 83, response_length: 62, speech_rate: 58, intonation: 47 },
  "2026H2": { fluency: 66, content_organization: 88, grammar: 61, complexity: 58, vocabulary: 79, pronunciation: 70, response_length: 35, speech_rate: 74, intonation: 66 },
  "2025H1": { fluency: 36, content_organization: 42, grammar: 51, complexity: 39, vocabulary: 33, pronunciation: 86, response_length: 44, speech_rate: 49, intonation: 58 },
  "2025H2": { fluency: 84, content_organization: 47, grammar: 66, complexity: 52, vocabulary: 38, pronunciation: 64, response_length: 77, speech_rate: 88, intonation: 72 },
};

// 시즌별 시연용 분포 파라미터 (표준편차·표본 수) — SEASON_DUMMY_AVERAGES와 같은 성격의
// 명시적 더미. '현시점'은 서버 집계(/api/interview/stats/distribution) 실데이터만 사용.
export const SEASON_DUMMY_DIST: Record<Exclude<SeasonKey, "current">, { n: number; totalStd: number; std: Record<string, number> }> = {
  "2026H1": { n: 46, totalStd: 12.4, std: { fluency: 14.2, content_organization: 12.8, grammar: 8.1, complexity: 10.5, vocabulary: 13.9, pronunciation: 9.4, response_length: 15.1, speech_rate: 12.2, intonation: 13.6 } },
  "2026H2": { n: 38, totalStd: 10.8, std: { fluency: 11.7, content_organization: 9.2, grammar: 12.5, complexity: 13.1, vocabulary: 10.4, pronunciation: 11.9, response_length: 16.3, speech_rate: 10.1, intonation: 12.7 } },
  "2025H1": { n: 24, totalStd: 14.9, std: { fluency: 15.8, content_organization: 14.1, grammar: 13.2, complexity: 15.5, vocabulary: 14.7, pronunciation: 8.9, response_length: 13.8, speech_rate: 14.4, intonation: 12.1 } },
  "2025H2": { n: 31, totalStd: 11.6, std: { fluency: 9.8, content_organization: 13.4, grammar: 11.2, complexity: 12.9, vocabulary: 15.2, pronunciation: 12.6, response_length: 10.7, speech_rate: 9.3, intonation: 11.4 } },
};

// 정규분포 뷰 — 이 값 미만 표본이면 곡선 대신 '표본 부족' 안내 (가짜 분포 금지)
export const DIST_MIN_SAMPLES = 10;

export interface DistParams {
  mean: number;
  std: number;
  n: number;
}

// 표준정규 CDF (Abramowitz–Stegun erf 근사) — 상위 N% 계산용
const stdNormCdf = (z: number) => {
  const x = z / Math.SQRT2;
  const s = x < 0 ? -1 : 1;
  const ax = Math.abs(x);
  const t = 1 / (1 + 0.3275911 * ax);
  const erf =
    1 - ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-ax * ax);
  return 0.5 * (1 + s * erf);
};

/**
 * 정규분포 곡선 뷰 (Phase 3 — 혜원님 제안)
 * - 서버/시연 분포 파라미터(평균·표준편차·표본 수)로 곡선을 그리고,
 *   면접자 점수(marker)를 곡선 위에 표시. z점수와 상위 N%를 함께 표기.
 * - n < DIST_MIN_SAMPLES면 곡선 대신 '표본 부족' 안내 + 단순 평균 비교만.
 */
export function NormalCurveView({
  dist,
  marker,
  color = "#a50034",
}: {
  dist: DistParams | null;
  marker?: { value: number; label: string } | null;
  color?: string;
}) {
  if (!dist) return <p className="text-sm text-gray-500 py-8 text-center">분포 데이터가 없습니다.</p>;

  const { mean, std, n } = dist;
  if (n < DIST_MIN_SAMPLES || std <= 0) {
    return (
      <div className="rounded-lg bg-surface border border-border-subtle p-5 text-center space-y-1">
        <p className="text-sm font-bold text-gray-600">표본 부족 (n={n})</p>
        <p className="text-xs text-gray-500">
          {n < DIST_MIN_SAMPLES
            ? `분포 추정에는 ${DIST_MIN_SAMPLES}건 이상의 결과가 필요합니다. 단순 평균만 표시합니다.`
            : "점수 편차가 없어 분포를 그릴 수 없습니다. 단순 평균만 표시합니다."}
        </p>
        <p className="text-sm text-gray-700 pt-1">
          평균 <b>{mean}점</b>
          {marker && (
            <>
              {" · "}{marker.label} <b className="text-brand">{Math.round(marker.value)}점</b>{" "}
              <span className={marker.value - mean > 0 ? "text-[#00a651] font-bold" : marker.value - mean < 0 ? "text-red-600 font-bold" : "text-gray-400"}>
                ({marker.value - mean > 0 ? `▲ +${Math.round(marker.value - mean)}` : marker.value - mean < 0 ? `▼ ${Math.round(marker.value - mean)}` : "— 0"})
              </span>
            </>
          )}
        </p>
      </div>
    );
  }

  // 곡선: x = 0~100점, PDF 최고점을 그래프 높이에 맞춤
  const W = 560, H = 190, X0 = 30, X1 = 530, Y0 = 160, PEAK = 120;
  const sx = (score: number) => X0 + (score / 100) * (X1 - X0);
  const pdf = (score: number) => Math.exp(-0.5 * ((score - mean) / std) ** 2);
  const pts = Array.from({ length: 101 }, (_, s) => `${sx(s)},${Y0 - pdf(s) * PEAK}`);
  const z = marker ? (marker.value - mean) / std : null;
  const topPct = z != null ? Math.max(0.1, Math.min(99.9, (1 - stdNormCdf(z)) * 100)) : null;
  const markerX = marker ? sx(Math.max(0, Math.min(marker.value, 100))) : null;
  const markerY = marker ? Y0 - pdf(Math.max(0, Math.min(marker.value, 100))) * PEAK : null;

  return (
    <div>
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full" aria-label="점수 정규분포 곡선">
        {[0, 20, 40, 60, 80, 100].map((v) => (
          <g key={v}>
            <line x1={sx(v)} x2={sx(v)} y1={Y0} y2={Y0 + 4} stroke="#9ca3af" strokeWidth="1" />
            <text x={sx(v)} y={Y0 + 15} fontSize="9" fill="#9ca3af" textAnchor="middle">{v}</text>
          </g>
        ))}
        <line x1={X0} x2={X1} y1={Y0} y2={Y0} stroke="#d1d5db" strokeWidth="1" />
        <polygon points={`${sx(0)},${Y0} ${pts.join(" ")} ${sx(100)},${Y0}`} fill={`${color}1f`} stroke="none" />
        <polyline points={pts.join(" ")} fill="none" stroke={color} strokeWidth="1.5" />
        {/* 평균선 */}
        <line x1={sx(mean)} x2={sx(mean)} y1={Y0 - PEAK - 8} y2={Y0} stroke="#9ca3af" strokeWidth="1" strokeDasharray="3 3" />
        <text x={sx(mean)} y={Y0 - PEAK - 12} fontSize="9" fill="#6b7280" textAnchor="middle">평균 {mean}</text>
        {/* 면접자 마커 */}
        {marker && markerX != null && markerY != null && (
          <>
            <line x1={markerX} x2={markerX} y1={Math.min(markerY, Y0 - 20)} y2={Y0} stroke={color} strokeWidth="1.5" />
            <circle cx={markerX} cy={markerY} r="4" fill={color} />
            <text
              x={markerX} y={Math.min(markerY, Y0 - 20) - 8}
              fontSize="10" fontWeight="bold" fill={color}
              textAnchor={markerX > X1 - 60 ? "end" : markerX < X0 + 60 ? "start" : "middle"}
            >
              {marker.label} {Math.round(marker.value)}점
            </text>
          </>
        )}
      </svg>
      <p className="text-xs text-gray-600 text-center mt-1">
        {z != null && topPct != null && (
          <>
            z점수 <b className={z > 0 ? "text-[#00a651]" : z < 0 ? "text-red-600" : ""}>{z > 0 ? "+" : ""}{z.toFixed(2)}</b>
            {" · "}상위 <b className="text-brand">{topPct.toFixed(1)}%</b>{" · "}
          </>
        )}
        평균 {mean} · 표준편차 {std} · 표본 {n}건
      </p>
      {z != null && (
        <p className="text-[11px] text-gray-400 text-center mt-1 leading-relaxed">
          z점수 = (면접자 점수 − 평균) ÷ 표준편차. 평균에서 표준편차 몇 배만큼 떨어져 있는지를 뜻합니다.
          0이면 평균과 같고, +1이면 상위 약 16%, −1이면 하위 약 16% 수준입니다.
        </p>
      )}
    </div>
  );
}

// ── 채점 리포트 3탭 (Phase 5 — 수현님 시안 구조 + 다경님 밝은 테마) ──────────

// 점수 구간 시맨틱 색상: 우수(success 토큰) / 보통(주황) / 미흡(빨강)
export const scoreBand = (score: number) =>
  score >= 80
    ? { label: "우수", color: "#00a651", chip: "bg-emerald-100 text-emerald-700" }
    : score >= 60
      ? { label: "보통", color: "#f59e0b", chip: "bg-amber-100 text-amber-700" }
      : { label: "미흡", color: "#ef4444", chip: "bg-red-100 text-red-600" };

// 영역 식별 보조 아이콘 (다경님 카드 시안 — 식별을 돕는 수준으로만)
const AREA_ICONS: Record<string, string> = {
  fluency: "🗣️", content_organization: "🧩", grammar: "📘", complexity: "🔀",
  vocabulary: "📚", pronunciation: "🔊", response_length: "📏", speech_rate: "⏱️", intonation: "🎵",
};

/** 종합 점수 원형 게이지 */
export function ScoreDonut({ score, label = "100점 만점", size = 112 }: { score: number; label?: string; size?: number }) {
  const C = 2 * Math.PI * 15.9;
  const clamped = Math.max(0, Math.min(score, 100));
  return (
    <div className="flex flex-col items-center gap-1">
      <div className="relative flex items-center justify-center" style={{ width: size, height: size }}>
        <svg className="absolute inset-0 -rotate-90" viewBox="0 0 36 36">
          <circle cx="18" cy="18" r="15.9" fill="none" stroke="#e5e7eb" strokeWidth="3" />
          <circle
            cx="18" cy="18" r="15.9" fill="none" stroke="#a50034" strokeWidth="3"
            strokeDasharray={`${(clamped / 100) * C} ${C}`} strokeLinecap="round"
          />
        </svg>
        <span className="text-3xl font-black text-foreground">{score}</span>
      </div>
      <p className="text-xs text-gray-400">{label}</p>
    </div>
  );
}

/**
 * 영역별 점수 목록 (Phase 5 [영역별 점수] 탭)
 * - 점수 구간 색상(우수/보통/미흡) + 실제 적용 가중치 %(score_breakdown._weights — Phase 1 재분배 결과)
 * - 미측정/제외 항목은 회색 처리 + 하단 배치 + 가중치 0% + 각주
 */
export function AreaScoreList({ breakdown }: { breakdown: Record<string, unknown> | null | undefined }) {
  if (!breakdown) return <p className="text-sm text-gray-500">영역별 점수 데이터가 없습니다.</p>;
  const weights = (breakdown["_weights"] as Record<string, number> | undefined) ?? null;
  const norm = (v: number) => Math.max(0, Math.min(Math.round(v <= 1 ? v * 100 : v), 100));
  const measured = SCORE_AREAS.filter((a) => typeof breakdown[a.key] === "number");
  const missing = SCORE_AREAS.filter((a) => typeof breakdown[a.key] !== "number");
  return (
    <div className="space-y-2">
      {measured.map(({ key, label }) => {
        const val = norm(breakdown[key] as number);
        const band = scoreBand(val);
        const w = weights?.[key] != null ? `${Math.round(weights[key] * 1000) / 10}%` : "—";
        return (
          <div key={key} className="flex items-center gap-3">
            <span className="w-28 shrink-0 text-sm text-gray-600">
              <span className="mr-1">{AREA_ICONS[key]}</span>{label}
            </span>
            <span className="w-14 shrink-0 text-[11px] text-gray-400 text-right" title="실제 적용 가중치 (미측정 항목 제외 후 재분배된 값)">
              가중치 {w}
            </span>
            <div className="relative flex-1 h-3 rounded-full bg-gray-100 overflow-hidden">
              <div className="absolute inset-y-0 left-0 rounded-full" style={{ width: `${val}%`, backgroundColor: band.color }} />
            </div>
            <span className="w-14 shrink-0 text-sm font-bold text-gray-700 text-right">{val}<span className="text-[11px] font-normal text-gray-400">/100</span></span>
            <span className={`w-11 shrink-0 text-center text-[11px] font-bold px-1.5 py-0.5 rounded-full ${band.chip}`}>{band.label}</span>
          </div>
        );
      })}
      {missing.map(({ key, label }) => (
        <div key={key} className="flex items-center gap-3 opacity-60">
          <span className="w-28 shrink-0 text-sm text-gray-400">
            <span className="mr-1 grayscale">{AREA_ICONS[key]}</span>{label}
          </span>
          <span className="w-14 shrink-0 text-[11px] text-gray-400 text-right">가중치 0%</span>
          <div className="relative flex-1 h-3 rounded-full bg-gray-100" />
          <span className="w-14 shrink-0 text-sm text-gray-400 text-right">—</span>
          <span className="w-11 shrink-0 text-center text-[11px] font-bold px-1.5 py-0.5 rounded-full bg-gray-100 text-gray-400">미측정</span>
        </div>
      ))}
      {missing.length > 0 && (
        <p className="text-[11px] text-gray-400 pt-1">
          * 회색 항목은 음성 데이터 기반 미측정(또는 채점 제외) 항목입니다. 채점에서 제외되며, 해당 가중치는 측정된 항목에 비례 재분배됩니다.
        </p>
      )}
    </div>
  );
}

export interface RadarOverlay {
  data: Record<string, number>;
  color: string;
  label: string;
}

// 비교 보조색 — 시즌별 고유색이 없을 때 쓰는 보조색 토큰 값
export const COMPARE_COLOR = "#0057a8"; // --color-info

// 얇은 비교 막대는 원색 그대로면 어두워 잘 안 보임 — 흰색을 섞어 살짝 밝게
export const lightenColor = (hex: string, amount = 0.25) => {
  const n = parseInt(hex.slice(1), 16);
  const mix = (c: number) => Math.round(c + (255 - c) * amount);
  const [r, g, b] = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map(mix);
  return `#${((r << 16) | (g << 8) | b).toString(16).padStart(6, "0")}`;
};

// 비교 막대 테두리용 형광색 (얇은 링으로 막대 윤곽 강조)
export const NEON_EDGE = "#ccff00";

export interface CompareEntry {
  data: Record<string, number>;
  color: string;
  label: string;
}

/**
 * 밀착 스택 비교 막대 (Phase 2 피드백 반영)
 * - 주 막대: 면접자/기준 점수 (brand, 기존 두께 유지)
 * - 비교 막대: 시즌 평균 — 주 막대 바로 아래에 0.3 두께로 빈틈없이 밀착 (겹침 금지),
 *   각 시즌 고유색을 진하게(불투명) 사용. 선택 개수 제한 없음.
 * - 차이 수치(▲/▼ +N): 단일 시즌 선택 시 표시, 상승 초록·하락 빨강으로 착색
 */
export function CompareBars({
  primary,
  compares = [],
  onAreaClick,
  selectedArea,
}: {
  primary: Record<string, number>;
  compares?: CompareEntry[];
  onAreaClick?: (key: string) => void;
  selectedArea?: string | null;
}) {
  const norm = (v: number) => Math.max(0, Math.min(Math.round(v <= 1 ? v * 100 : v), 100));
  const areas = SCORE_AREAS.filter((a) => primary[a.key] != null);
  const single = compares.length === 1 ? compares[0] : null;
  return (
    <div className="space-y-1.5">
      {areas.map(({ key, label }) => {
        const val = norm(primary[key]);
        const singleAvg = single && single.data[key] != null ? norm(single.data[key]) : null;
        const diff = singleAvg != null ? val - singleAvg : null;
        const row = (
          <>
            <span className={`w-20 text-xs text-left ${selectedArea === key ? "text-brand font-bold" : "text-gray-500"}`}>{label}</span>
            <div className="flex-1 flex flex-col">
              {/* 면접자/기준 점수 — brand 막대 (두께 그대로) */}
              <div className="relative h-3.5 rounded-full bg-gray-200 overflow-hidden">
                <div className="absolute inset-y-0 left-0 rounded-full bg-brand" style={{ width: `${val}%` }} />
              </div>
              {/* 비교 시즌 평균 — 바로 아래 0.3 두께 밀착 스택, 진한(불투명) 고유색 */}
              {compares.map((c) =>
                c.data[key] != null ? (
                  <div key={c.label} className="relative h-1 bg-gray-100">
                    <div
                      className="absolute inset-y-0 left-0 rounded-full"
                      style={{
                        width: `${norm(c.data[key])}%`,
                        backgroundColor: lightenColor(c.color),
                        boxShadow: `0 0 0 1px ${NEON_EDGE}`,
                      }}
                      title={`${c.label} 평균: ${norm(c.data[key])}점`}
                    />
                  </div>
                ) : null
              )}
            </div>
            <span className="w-9 text-xs font-bold text-gray-700 text-right">{val}</span>
            {diff != null && (
              <span
                className={`w-14 text-[11px] font-bold text-right ${diff > 0 ? "text-[#00a651]" : diff < 0 ? "text-red-600" : "text-gray-400"}`}
                title={`${single!.label} 평균 ${singleAvg}점 대비`}
              >
                {diff > 0 ? `▲ +${diff}` : diff < 0 ? `▼ ${diff}` : "— 0"}
              </span>
            )}
          </>
        );
        return onAreaClick ? (
          <button key={key} onClick={() => onAreaClick(key)} className={`w-full flex items-center gap-2 rounded-md px-1 py-0.5 group ${selectedArea === key ? "bg-brand-tint" : ""}`}>
            {row}
          </button>
        ) : (
          <div key={key} className="flex items-center gap-2 px-1 py-0.5">{row}</div>
        );
      })}
      {compares.length > 0 && (
        <p className="text-[10px] text-gray-400 pt-1 space-x-2">
          {compares.map((c) => (
            <span key={c.label}>
              <span
                className="inline-block w-3 h-1.5 rounded-sm align-middle mr-1"
                style={{ backgroundColor: lightenColor(c.color), boxShadow: `0 0 0 1px ${NEON_EDGE}` }}
              />
              {c.label}
            </span>
          ))}
          {single && <span>· ▲/▼ = 평균 대비 차이</span>}
        </p>
      )}
    </div>
  );
}

export function RadarChart({
  data,
  overlays = [],
  hoveredLabel = null,
}: {
  data: Record<string, number>;
  overlays?: RadarOverlay[];
  /** 시즌 버튼 hover 시 해당 오버레이를 면접자처럼 반투명 fill로 강조 */
  hoveredLabel?: string | null;
}) {
  // 측정된 항목만 축으로 사용 — 채점 제외/미측정 항목(값 없음)과 메타 키('_' 접두)는 숨김
  const areas = SCORE_AREAS.filter((a) => data[a.key] != null);
  const N = Math.max(areas.length, 3);
  const cx = 150, cy = 150, R = 110;
  const angleStep = (2 * Math.PI) / N;
  const getXY = (i: number, r: number) => ({
    x: cx + r * Math.sin(i * angleStep),
    y: cy - r * Math.cos(i * angleStep),
  });
  const norm = (v: number) => Math.max(0, Math.min(v <= 1 ? v * 100 : v, 100));
  const pointsFor = (d: Record<string, number>) =>
    areas.map(({ key }, i) => {
      const p = getXY(i, (norm(d[key] ?? 0) / 100) * R);
      return `${p.x},${p.y}`;
    }).join(" ");

  const grids = [20, 40, 60, 80, 100].map((v) => {
    const r = (v / 100) * R;
    const pts = Array.from({ length: N }, (_, i) => {
      const p = getXY(i, r);
      return `${p.x},${p.y}`;
    }).join(" ");
    return <polygon key={v} points={pts} fill="none" stroke="rgba(148,163,184,0.35)" strokeWidth="0.5" />;
  });

  return (
    <div>
      <svg viewBox="0 0 300 300" className="mx-auto w-full max-w-xs" aria-label="영역별 점수 레이더 차트">
        {grids}
        {Array.from({ length: N }, (_, i) => {
          const p = getXY(i, R);
          return <line key={i} x1={cx} y1={cy} x2={p.x} y2={p.y} stroke="rgba(148,163,184,0.35)" strokeWidth="0.5" />;
        })}
        {/* 면접자 다각형을 맨 뒤로 — 오버레이가 항상 위에 보이게 */}
        <polygon points={pointsFor(data)} fill="rgba(165,0,52,0.15)" stroke="#a50034" strokeWidth="1.5" />
        {areas.map(({ key, label }, i) => {
          const p = getXY(i, (norm(data[key] ?? 0) / 100) * R);
          return (
            <circle key={key} cx={p.x} cy={p.y} r="3" fill="#a50034">
              <title>{label}: {Math.round(norm(data[key] ?? 0))}점</title>
            </circle>
          );
        })}
        {overlays
          .filter((ov) => ov.label !== hoveredLabel)
          .map((ov) => (
            <polygon key={ov.label} points={pointsFor(ov.data)} fill="none" stroke={ov.color} strokeWidth="1.5" strokeDasharray="4 3" />
          ))}
        {/* hover된 오버레이 — 면접자처럼 반투명 fill로 채워 강조 (맨 위) */}
        {overlays
          .filter((ov) => ov.label === hoveredLabel)
          .map((ov) => (
            <polygon key={ov.label} points={pointsFor(ov.data)} fill={`${ov.color}33`} stroke={ov.color} strokeWidth="2" />
          ))}
        {areas.map(({ label }, i) => {
          const p = getXY(i, R + 22);
          return (
            <text key={i} x={p.x} y={p.y} textAnchor="middle" dominantBaseline="middle" fontSize="10" fill="#94a3b8">
              {label}
            </text>
          );
        })}
      </svg>
      {overlays.length > 0 && (
        <p className="text-center text-xs mt-1 space-x-3">
          {overlays.map((ov) => (
            <span key={ov.label} style={{ color: ov.color }}>─ ─ {ov.label}</span>
          ))}
        </p>
      )}
    </div>
  );
}
