"use client";

import { useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { authFetch, clearAuth, getRole, getToken } from "@/lib/auth";
import { API_BASE } from "./shared";

const NAV_ITEMS = [
  { href: "/admin", label: "홈", icon: "🏠" },
  { href: "/admin/pending", label: "승인 대기", icon: "✅" },
  { href: "/admin/results", label: "면접 결과 목록", icon: "📋" },
  { href: "/admin/questions", label: "공통 질문 관리", icon: "💬" },
  { href: "/admin/followups", label: "꼬리 질문 관리", icon: "🔁" },
  { href: "/admin/stats", label: "채용 통계", icon: "📊" },
  { href: "/admin/scoring", label: "점수 측정 방식", icon: "🎯" },
  { href: "/admin/feedback", label: "피드백 기준", icon: "📝" },
];

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const [ready, setReady] = useState(false);
  // 사이드바 뱃지용 건수 — 페이지 이동 시마다 가볍게 갱신
  const [navCounts, setNavCounts] = useState<{ pending?: number; sessions?: number }>({});

  useEffect(() => {
    const token = getToken();
    // 만료는 클라이언트에서 선제로 쫓아내지 않는다 — 보고 있는 화면을 유지하고,
    // 실제 API가 401을 반환할 때만 authFetch가 재로그인으로 보낸다.
    // (새로고침/데이터 갱신 때마다 로그아웃되는 체감 문제 해소)
    if (!token || getRole() !== "recruiter") {
      clearAuth();
      router.replace("/");
      return;
    }
    setReady(true);
    authFetch(`${API_BASE}/api/auth/pending-users`)
      .then((r) => (r.ok ? r.json() : []))
      .then((d) => setNavCounts((p) => ({ ...p, pending: Array.isArray(d) ? d.length : undefined })))
      .catch(() => {});
    authFetch(`${API_BASE}/api/interview/sessions`)
      .then((r) => (r.ok ? r.json() : []))
      .then((d) => setNavCounts((p) => ({ ...p, sessions: Array.isArray(d) ? d.length : undefined })))
      .catch(() => {});
  }, [router, pathname]);

  const logout = () => {
    clearAuth();
    router.push("/");
  };

  if (!ready) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-surface">
        <p className="text-gray-500">확인 중...</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-surface flex">
      {/* 사이드바 — 모든 관리자 페이지 공통, 현재 카테고리 하이라이트 */}
      <aside className="w-56 shrink-0 border-r border-border-subtle bg-white flex flex-col sticky top-0 h-screen">
        <div className="px-5 py-5 border-b border-border-subtle">
          <p className="text-lg font-black text-brand">🎤 AI 영어 면접</p>
          <p className="text-sm text-gray-500 mt-0.5">채용담당자 관리 패널</p>
        </div>
        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {NAV_ITEMS.map((item) => {
            const active =
              item.href === "/admin" ? pathname === "/admin" : pathname.startsWith(item.href);
            return (
              <button
                key={item.href}
                onClick={() => router.push(item.href)}
                className={`w-full flex items-center gap-2.5 rounded-md px-3 py-2.5 text-sm font-medium text-left transition-colors ${
                  active
                    ? "bg-brand-tint text-brand font-bold"
                    : "text-gray-600 hover:bg-surface hover:text-foreground"
                }`}
              >
                <span>{item.icon}</span>
                <span className="flex-1 min-w-0 truncate">{item.label}</span>
                {(() => {
                  const count =
                    item.href === "/admin/pending" ? navCounts.pending
                    : item.href === "/admin/results" ? navCounts.sessions
                    : undefined;
                  if (count == null) return null;
                  return (
                    <span
                      className={`ml-auto shrink-0 text-[11px] font-bold px-1.5 py-0.5 rounded-full ${
                        count > 0 ? "bg-brand-tint text-brand" : "bg-gray-100 text-gray-500"
                      }`}
                    >
                      {count}건
                    </span>
                  );
                })()}
              </button>
            );
          })}
        </nav>
        <div className="p-3 border-t border-border-subtle space-y-2">
          <button
            onClick={() => window.location.reload()}
            className="w-full rounded-md border border-brand text-brand px-3 py-2 text-sm font-semibold hover:bg-brand-tint transition-colors"
          >
            ⟳ 최신 데이터 새로고침
          </button>
          <button
            onClick={logout}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm text-gray-600 hover:bg-gray-100 transition-colors"
          >
            로그아웃
          </button>
        </div>
      </aside>

      <main className="flex-1 min-w-0 p-6">{children}</main>
    </div>
  );
}
