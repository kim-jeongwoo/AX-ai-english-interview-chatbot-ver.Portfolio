"use client";

import { useCallback, useEffect, useState } from "react";
import { API_BASE, PageTitle } from "../shared";

// C01~C10은 민재님 질문 풀의 카테고리 체계 — 코드에 파트명(역량검증/경험확인/자기인식)을 병기해 표시
const CATEGORY_CODES = ["", "C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C09", "C10"];

interface PoolItem {
  question_id: string;
  category: string;
  cefr_level: string;
  question_text: string;
  question_ko?: string | null;
}

// 질문 풀 브라우저 — 뭉툭한 대형 모달 + 반투명 배경, 검색/카테고리/페이지네이션
function PoolBrowserModal({ kind, title, onClose, categoryMap }: { kind: "main" | "followup"; title: string; onClose: () => void; categoryMap: Record<string, string> }) {
  const categoryLabel = (c: string) => (c ? `${c} · ${categoryMap[c] ?? ""}`.trim() : "전체 카테고리");
  const [items, setItems] = useState<PoolItem[]>([]);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const size = 20;

  const load = useCallback(async (p: number, s: string, c: string) => {
    setLoading(true);
    try {
      const qs = new URLSearchParams({ kind, page: String(p), size: String(size), search: s, category: c });
      const res = await fetch(`${API_BASE}/api/questions/pool?${qs}`);
      if (res.ok) {
        const d = await res.json();
        setItems(d.items);
        setTotal(d.total);
      }
    } finally {
      setLoading(false);
    }
  }, [kind]);

  useEffect(() => {
    void load(page, search, category);
    // search는 버튼/엔터로만 반영 — 타이핑마다 요청하지 않는다
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page, category, kind]);

  const totalPages = Math.max(1, Math.ceil(total / size));

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/30 p-4" onClick={onClose}>
      <div
        className="w-full max-w-3xl max-h-[85vh] rounded-3xl bg-white shadow-xl flex flex-col overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="px-6 py-4 border-b border-border-subtle flex items-center justify-between">
          <h2 className="text-lg font-bold text-foreground">{title} <span className="text-sm text-gray-400 font-normal">({total.toLocaleString()}건)</span></h2>
          <button onClick={onClose} className="text-gray-400 hover:text-foreground text-xl leading-none">✕</button>
        </div>

        <div className="px-6 py-3 border-b border-border-subtle flex gap-2">
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => { if (e.key === "Enter") { setPage(1); void load(1, search, category); } }}
            placeholder="질문 내용 검색 (영어)"
            className="flex-1 rounded-md border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900"
          />
          <select
            value={category}
            onChange={(e) => { setCategory(e.target.value); setPage(1); }}
            className="rounded-md border border-gray-300 bg-white px-2 py-2 text-sm text-gray-900"
          >
            {CATEGORY_CODES.map((c) => <option key={c} value={c}>{categoryLabel(c)}</option>)}
          </select>
          <button
            onClick={() => { setPage(1); void load(1, search, category); }}
            className="rounded-md bg-brand px-4 py-2 text-sm font-bold text-white hover:bg-brand-hover"
          >
            검색
          </button>
        </div>

        <div className="flex-1 overflow-y-auto px-6 py-4 space-y-2">
          {loading ? (
            <p className="text-sm text-gray-500 text-center py-8">불러오는 중…</p>
          ) : items.length === 0 ? (
            <p className="text-sm text-gray-500 text-center py-8">조건에 맞는 질문이 없습니다.</p>
          ) : (
            items.map((q) => (
              <div key={q.question_id} className="rounded-lg border border-border-subtle bg-surface p-3">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-brand-tint text-brand">{categoryLabel(q.category)}</span>
                  <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-blue-100 text-blue-700">{q.cefr_level}</span>
                  <span className="text-[10px] text-gray-400 truncate">{q.question_id}</span>
                </div>
                <p className="text-sm text-gray-800">{q.question_text}</p>
                {q.question_ko && <p className="text-xs text-gray-500 mt-1">{q.question_ko}</p>}
              </div>
            ))
          )}
        </div>

        <div className="px-6 py-3 border-t border-border-subtle flex items-center justify-center gap-3 text-sm">
          <button onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={page <= 1}
            className="px-3 py-1 rounded-md border border-gray-300 text-xs text-gray-600 hover:bg-gray-100 disabled:opacity-40">← 이전</button>
          <span className="text-xs text-gray-500">{page} / {totalPages.toLocaleString()} 페이지</span>
          <button onClick={() => setPage((p) => Math.min(totalPages, p + 1))} disabled={page >= totalPages}
            className="px-3 py-1 rounded-md border border-gray-300 text-xs text-gray-600 hover:bg-gray-100 disabled:opacity-40">다음 →</button>
        </div>
      </div>
    </div>
  );
}

type InterviewConfig = {
  interviewCount: number;
  maxFollowupsPerInterview: number;
  questions: unknown[];
  commonQuestionsMin?: number;
  commonQuestionsMax?: number;
  followupsPerQuestionMin?: number;
  followupsPerQuestionMax?: number;
  poolQuestionCount?: number;
  fuqPoolCount?: number;
  categoryPartMap?: Record<string, string>;
};

export default function FollowupsAdminPage() {
  const [config, setConfig] = useState<InterviewConfig | null>(null);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState("");
  const [browser, setBrowser] = useState<"main" | "followup" | null>(null);

  useEffect(() => {
    fetch(`${API_BASE}/api/questions/config`)
      .then((r) => r.json())
      .then(setConfig)
      .catch(() => setMsg("설정을 불러오지 못했습니다."));
  }, []);

  const save = async () => {
    if (!config) return;
    setSaving(true);
    setMsg("");
    try {
      const res = await fetch(`${API_BASE}/api/questions/config`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(config),
      });
      if (res.ok) setMsg("저장 완료! 다음 면접부터 적용됩니다.");
      else setMsg((await res.json().catch(() => ({})))?.detail ?? "저장 실패.");
    } catch {
      setMsg("오류 발생");
    }
    setSaving(false);
  };

  if (!config) return <p className="text-gray-500">로딩 중...</p>;

  const numInput = "w-16 rounded-md border border-gray-300 bg-white px-2 py-1 text-sm text-gray-900";

  return (
    <div className="max-w-7xl mx-auto">
      <PageTitle title="꼬리 질문 관리" desc="공통질문 1개당 꼬리질문 생성 범위를 설정합니다. 실제 개수는 답변 내용에 따라 범위 안에서 유동적으로 결정됩니다." />

      <section className="mb-6 rounded-lg border border-border-subtle bg-white p-6 space-y-4">
        <h2 className="text-lg font-semibold text-foreground">생성 범위</h2>
        <div className="flex items-center gap-2">
          <label className="text-sm text-gray-600">공통질문 1개당 꼬리질문</label>
          <input type="number" min={0} max={10} value={config.followupsPerQuestionMin ?? 1}
            onChange={(e) => setConfig((p) => (p ? { ...p, followupsPerQuestionMin: +e.target.value } : p))} className={numInput} />
          <span className="text-sm text-gray-400">~</span>
          <input type="number" min={0} max={10} value={config.followupsPerQuestionMax ?? 3}
            onChange={(e) => setConfig((p) => (p ? { ...p, followupsPerQuestionMax: +e.target.value } : p))} className={numInput} />
          <span className="text-xs text-gray-400">개</span>
        </div>
        <div className="rounded-md bg-surface border border-border-subtle p-4 text-xs text-gray-500 space-y-1">
          <p>• 최소 개수까지는 무조건 이어 묻고, 최대 개수에 도달하면 다음 공통질문으로 넘어갑니다.</p>
          <p>• 그 사이 구간에서는 답변이 짧거나 상황-행동-결과가 불완전하면 추가로 묻습니다.</p>
          <p>• 질문 생성: ① AI가 직전 답변 내용을 짚어 생성 ② 질문 풀의 꼬리질문 체인 ③ 규칙 기반 순으로 시도합니다.</p>
        </div>
        {msg && <p className="text-sm text-brand">{msg}</p>}
        <button onClick={() => void save()} disabled={saving}
          className="w-full rounded-md bg-brand py-3 text-sm font-bold text-white hover:bg-brand-hover disabled:opacity-60">
          {saving ? "저장 중…" : "저장"}
        </button>
      </section>

      <section className="rounded-lg border border-border-subtle bg-white p-6">
        <h2 className="text-lg font-semibold text-foreground mb-1">질문 풀 현황</h2>
        <p className="text-xs text-gray-400 mb-3">버튼을 누르면 실제 질문을 검색·조회할 수 있습니다.</p>
        <div className="grid grid-cols-2 gap-4">
          <button
            onClick={() => setBrowser("main")}
            className="rounded-lg bg-surface border border-border-subtle p-4 text-center hover:border-brand hover:shadow-sm transition-all"
          >
            <p className="text-2xl font-black text-foreground">{(config.poolQuestionCount ?? 0).toLocaleString()}</p>
            <p className="text-xs text-gray-500 mt-1">공통질문 출제 가능 문항 🔍</p>
          </button>
          <button
            onClick={() => setBrowser("followup")}
            className="rounded-lg bg-surface border border-border-subtle p-4 text-center hover:border-brand hover:shadow-sm transition-all"
          >
            <p className="text-2xl font-black text-foreground">{(config.fuqPoolCount ?? 0).toLocaleString()}</p>
            <p className="text-xs text-gray-500 mt-1">꼬리질문 체인 문항 🔍</p>
          </button>
        </div>
      </section>

      {browser && (
        <PoolBrowserModal
          kind={browser}
          title={browser === "main" ? "공통질문 풀" : "꼬리질문 체인 풀"}
          onClose={() => setBrowser(null)}
          categoryMap={config.categoryPartMap ?? {}}
        />
      )}
    </div>
  );
}
