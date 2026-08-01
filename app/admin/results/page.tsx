"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { authFetch } from "@/lib/auth";
import { API_BASE, CEFR_KO_LABEL, PageTitle, formatKstDate } from "../shared";

interface SessionResult {
  session_id: number;
  interviewee_name: string;
  created_at: string;
  cefr_grade: string;
  total_score: number;
  pass_fail: string;
}

const PAGE_SIZES = [10, 20, 30, 40, 50];

export default function ResultsListPage() {
  const router = useRouter();
  const [sessions, setSessions] = useState<SessionResult[]>([]);
  const [pageSize, setPageSize] = useState(10);
  const [page, setPage] = useState(1);
  const [lastViewed, setLastViewed] = useState<number | null>(null);

  const fetchSessions = useCallback(async () => {
    const res = await authFetch(`${API_BASE}/api/interview/sessions`);
    if (res.ok) setSessions(await res.json());
  }, []);

  useEffect(() => {
    void fetchSessions();
    const saved = localStorage.getItem("lastViewedSessionId");
    if (saved) setLastViewed(Number(saved));
  }, [fetchSessions]);

  const totalPages = Math.max(1, Math.ceil(sessions.length / pageSize));
  const currentPage = Math.min(page, totalPages);
  const pageItems = useMemo(
    () => sessions.slice((currentPage - 1) * pageSize, currentPage * pageSize),
    [sessions, currentPage, pageSize]
  );

  const openDetail = (id: number) => {
    localStorage.setItem("lastViewedSessionId", String(id));
    router.push(`/admin/results/${id}`);
  };

  return (
    <div className="max-w-7xl mx-auto">
      <PageTitle title="면접 결과 목록" desc="면접자를 클릭하면 상세 결과 페이지로 이동합니다." />

      <section className="rounded-xl border border-gray-100 bg-white p-6 shadow-sm transition-shadow duration-200 hover:shadow-lg">
        <div className="mb-4 flex items-center justify-between">
          <p className="text-sm text-gray-500">총 {sessions.length}명</p>
          <label className="flex items-center gap-2 text-xs text-gray-500">
            페이지당
            <select
              value={pageSize}
              onChange={(e) => { setPageSize(+e.target.value); setPage(1); }}
              className="rounded-md border border-gray-300 bg-white px-2 py-1 text-xs text-gray-900"
            >
              {PAGE_SIZES.map((s) => <option key={s} value={s}>{s}명</option>)}
            </select>
          </label>
        </div>

        {sessions.length === 0 ? (
          <p className="text-sm text-gray-500">완료된 면접이 없습니다.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-gray-100 text-left text-xs text-gray-400">
                  <th className="py-2 pr-4">지원자명</th>
                  <th className="py-2 pr-4">면접 상태</th>
                  <th className="py-2 pr-4">점수</th>
                  <th className="py-2 pr-4">CEFR 등급</th>
                  <th className="py-2 text-right">결과 확인</th>
                </tr>
              </thead>
              <tbody>
                {pageItems.map((s) => (
                  <tr
                    key={s.session_id}
                    className={`border-b border-gray-100 last:border-0 transition-colors ${
                      lastViewed === s.session_id ? "bg-brand-tint/40" : "hover:bg-surface"
                    }`}
                  >
                    <td className="py-3 pr-4">
                      <p className="text-sm font-semibold text-foreground">{s.interviewee_name}</p>
                      <p className="text-xs text-gray-500 mt-0.5">{formatKstDate(s.created_at)}</p>
                      {lastViewed === s.session_id && (
                        <span className="mt-1 inline-block text-[10px] font-bold px-2 py-0.5 rounded-full bg-brand text-white">최근 확인</span>
                      )}
                    </td>
                    <td className="py-3 pr-4">
                      <span className={`text-xs px-2 py-0.5 rounded-full font-bold ${s.pass_fail === "합격" ? "bg-emerald-100 text-emerald-700" : "bg-red-100 text-red-700"}`}>
                        {s.pass_fail}
                      </span>
                    </td>
                    <td className="py-3 pr-4 text-sm font-bold text-gray-700">{s.total_score}점</td>
                    <td className="py-3 pr-4 text-xs text-gray-500">
                      {s.cefr_grade} ({CEFR_KO_LABEL[s.cefr_grade] ?? s.cefr_grade})
                    </td>
                    <td className="py-3 text-right">
                      <button
                        onClick={() => openDetail(s.session_id)}
                        className="rounded-md border border-gray-300 px-3 py-1.5 text-xs font-semibold text-gray-600 transition-colors hover:border-brand hover:text-brand"
                      >
                        결과 확인 &gt;
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* 페이지네이션 */}
        {sessions.length > 0 && (
          <div className="mt-5 flex items-center justify-center gap-1.5">
            <button
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={currentPage === 1}
              className="px-2.5 py-1.5 rounded-md border border-gray-300 text-xs text-gray-600 hover:bg-gray-100 disabled:opacity-40"
            >
              ← 이전
            </button>
            {Array.from({ length: totalPages }, (_, i) => i + 1).map((p) => (
              <button
                key={p}
                onClick={() => setPage(p)}
                className={`w-8 h-8 rounded-md text-xs font-bold transition-colors ${
                  p === currentPage ? "bg-brand text-white" : "text-gray-600 hover:bg-gray-100"
                }`}
              >
                {p}
              </button>
            ))}
            <button
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              disabled={currentPage === totalPages}
              className="px-2.5 py-1.5 rounded-md border border-gray-300 text-xs text-gray-600 hover:bg-gray-100 disabled:opacity-40"
            >
              다음 →
            </button>
          </div>
        )}
      </section>
    </div>
  );
}
