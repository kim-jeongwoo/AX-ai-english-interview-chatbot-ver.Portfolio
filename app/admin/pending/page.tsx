"use client";

import { useCallback, useEffect, useState } from "react";
import { authFetch } from "@/lib/auth";
import { API_BASE, PageTitle, formatKstDate } from "../shared";

type PendingUser = {
  id: number;
  email: string;
  name: string;
  department?: string | null;
  position?: string | null;
  created_at?: string | null;
};

type AllUser = {
  id: number;
  name: string;
  email: string;
  role: string;
  is_approved: boolean;
  created_at: string;
};

type ApprovedInterviewee = {
  id: number;
  name: string;
  email: string;
  last_login_at: string | null;
  session_started_at: string | null;
  session_ended_at: string | null;
  result_status: "합격" | "불합격" | "진행중" | "미실시";
  total_score: number | null;
  interview_deadline: string | null;
};

const STATUS_BADGE: Record<string, string> = {
  합격: "bg-emerald-100 text-emerald-700",
  불합격: "bg-red-100 text-red-700",
  진행중: "bg-amber-100 text-amber-700",
  미실시: "bg-gray-100 text-gray-500",
};

const roleLabel = (role: string) =>
  role === "recruiter" ? "채용담당자" : role === "interviewee" ? "면접자" : role;

export default function PendingPage() {
  const [pendingUsers, setPendingUsers] = useState<PendingUser[]>([]);
  const [allUsers, setAllUsers] = useState<AllUser[]>([]);
  const [approved, setApproved] = useState<ApprovedInterviewee[]>([]);
  const [showAllUsers, setShowAllUsers] = useState(false);
  const [approvingId, setApprovingId] = useState<number | null>(null);
  const [msg, setMsg] = useState("");

  const fetchApproved = useCallback(async () => {
    const res = await authFetch(`${API_BASE}/api/auth/approved-interviewees`);
    if (res.ok) setApproved(await res.json());
  }, []);

  const fetchPendingUsers = useCallback(async () => {
    try {
      const res = await authFetch(`${API_BASE}/api/auth/pending-users`);
      if (res.ok) {
        setPendingUsers(await res.json());
        setMsg("");
      } else setMsg("승인 대기 목록을 불러오지 못했습니다.");
    } catch {
      setMsg("승인 대기 목록을 불러오지 못했습니다.");
    }
  }, []);

  const fetchAllUsers = useCallback(async () => {
    const res = await authFetch(`${API_BASE}/api/auth/users`);
    if (res.ok) setAllUsers(await res.json());
  }, []);

  useEffect(() => {
    void fetchPendingUsers();
    void fetchApproved();
  }, [fetchPendingUsers, fetchApproved]);

  const approveUser = async (userId: number) => {
    setApprovingId(userId);
    try {
      const res = await authFetch(`${API_BASE}/api/auth/approve/${userId}`, { method: "POST" });
      if (res.ok) {
        await fetchPendingUsers();
        await fetchApproved();
        if (showAllUsers) await fetchAllUsers();
      } else setMsg("승인 처리에 실패했습니다.");
    } catch {
      setMsg("승인 처리에 실패했습니다.");
    } finally {
      setApprovingId(null);
    }
  };

  return (
    <div className="max-w-7xl mx-auto">
      <PageTitle title="승인 대기" desc="가입 신청한 면접자를 승인하면 로그인할 수 있습니다." />

      <section className="mb-6 rounded-lg border border-border-subtle bg-white p-6">
        <div className="mb-4 flex items-center justify-end gap-2">
          <button
            type="button"
            onClick={() => {
              setShowAllUsers(!showAllUsers);
              if (!showAllUsers) void fetchAllUsers();
            }}
            className="text-xs px-3 py-1.5 rounded-md border border-gray-300 text-gray-600 hover:bg-gray-100"
          >
            {showAllUsers ? "전체 사용자 접기" : "전체 사용자 보기"}
          </button>
          <button
            type="button"
            onClick={() => void fetchPendingUsers()}
            className="rounded-md border border-gray-300 px-3 py-1.5 text-xs font-semibold text-gray-700 hover:bg-gray-100"
          >
            새로고침
          </button>
        </div>

        {msg && <p className="mb-3 text-sm text-red-600">{msg}</p>}

        {pendingUsers.length === 0 ? (
          <p className="rounded-lg bg-surface px-4 py-5 text-sm text-gray-500">승인 대기 중인 사용자가 없습니다.</p>
        ) : (
          <div className="space-y-2">
            {pendingUsers.map((u) => (
              <div key={u.id} className="flex items-center justify-between rounded-lg border border-border-subtle bg-surface p-4">
                <div>
                  <p className="text-sm font-semibold text-foreground">
                    {u.name} <span className="text-gray-400 font-normal">{u.email}</span>
                  </p>
                  <p className="text-xs text-gray-500 mt-0.5">
                    {[u.department, u.position].filter(Boolean).join(" · ") || "부서/직책 미입력"} · 신청일 {formatKstDate(u.created_at)}
                  </p>
                </div>
                <button
                  onClick={() => void approveUser(u.id)}
                  disabled={approvingId === u.id}
                  className="rounded-md bg-brand px-4 py-2 text-xs font-bold text-white hover:bg-brand-hover disabled:opacity-50"
                >
                  {approvingId === u.id ? "처리 중…" : "승인"}
                </button>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* 승인된 면접자 현황판 */}
      <section className="mb-6 rounded-lg border border-border-subtle bg-white p-6">
        <h2 className="mb-3 text-lg font-semibold text-foreground">승인된 면접자 현황</h2>
        {approved.length === 0 ? (
          <p className="text-sm text-gray-500">승인된 면접자가 없습니다.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border-subtle text-left text-xs text-gray-400">
                  <th className="py-2 pr-3">이름</th>
                  <th className="py-2 pr-3">마지막 접속</th>
                  <th className="py-2 pr-3">면접 시작</th>
                  <th className="py-2 pr-3">면접 종료</th>
                  <th className="py-2 pr-3">결과</th>
                  <th className="py-2">응시 마감일</th>
                </tr>
              </thead>
              <tbody>
                {approved.map((u) => {
                  const overdue =
                    u.result_status === "미실시" &&
                    u.interview_deadline &&
                    new Date(u.interview_deadline + "+00:00") < new Date();
                  return (
                    <tr key={u.id} className="border-b border-border-subtle last:border-0">
                      <td className="py-2.5 pr-3">
                        <p className="font-medium text-foreground">{u.name}</p>
                        <p className="text-xs text-gray-400">{u.email}</p>
                      </td>
                      <td className="py-2.5 pr-3 text-xs text-gray-500">
                        {u.last_login_at ? formatKstDate(u.last_login_at) : "접속 이력 없음"}
                      </td>
                      <td className="py-2.5 pr-3 text-xs text-gray-500">
                        {u.session_started_at ? formatKstDate(u.session_started_at) : "—"}
                      </td>
                      <td className="py-2.5 pr-3 text-xs text-gray-500">
                        {u.session_ended_at ? formatKstDate(u.session_ended_at) : "—"}
                      </td>
                      <td className="py-2.5 pr-3">
                        <span className={`text-xs px-2 py-0.5 rounded-full font-bold ${STATUS_BADGE[u.result_status]}`}>
                          {u.result_status}
                        </span>
                        {u.total_score != null && (
                          <span className="ml-1 text-xs text-gray-500">{u.total_score}점</span>
                        )}
                      </td>
                      <td className={`py-2.5 text-xs ${overdue ? "text-red-600 font-bold" : "text-gray-500"}`}>
                        {u.interview_deadline ? formatKstDate(u.interview_deadline) : "—"}
                        {overdue && " (기한 초과)"}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {showAllUsers && (
        <section className="rounded-lg border border-border-subtle bg-white p-6">
          <h2 className="mb-3 text-lg font-semibold text-foreground">전체 사용자</h2>
          {allUsers.length === 0 ? (
            <p className="text-sm text-gray-500">사용자 목록이 비어 있습니다.</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border-subtle text-left text-xs text-gray-400">
                    <th className="py-2 pr-4">이름</th>
                    <th className="py-2 pr-4">이메일</th>
                    <th className="py-2 pr-4">역할</th>
                    <th className="py-2 pr-4">승인</th>
                    <th className="py-2">가입일</th>
                  </tr>
                </thead>
                <tbody>
                  {allUsers.map((u) => (
                    <tr key={u.id} className="border-b border-border-subtle last:border-0">
                      <td className="py-2.5 pr-4 font-medium text-foreground">{u.name}</td>
                      <td className="py-2.5 pr-4 text-gray-600">{u.email}</td>
                      <td className="py-2.5 pr-4 text-gray-600">{roleLabel(u.role)}</td>
                      <td className="py-2.5 pr-4">
                        {u.is_approved ? (
                          <span className="text-xs px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-700">승인됨</span>
                        ) : (
                          <span className="text-xs px-2 py-0.5 rounded-full bg-amber-100 text-amber-700">대기</span>
                        )}
                      </td>
                      <td className="py-2.5 text-gray-500 text-xs">{formatKstDate(u.created_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
