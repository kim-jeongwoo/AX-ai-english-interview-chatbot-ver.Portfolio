"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "https://ax-api.vocal-fit.com";

type AuthMode = "login" | "register";

export default function LoginPage() {
  const router = useRouter();
  const [mode, setMode] = useState<AuthMode>("login");
  const [email, setEmail] = useState("");
  const [pw, setPw] = useState("");
  const [name, setName] = useState("");
  const [department, setDepartment] = useState("");
  const [position, setPosition] = useState("");
  const [errMsg, setErrMsg] = useState("");
  const [approved, setApproved] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const readError = async (res: Response) => {
    try {
      const d = await res.json();
      return d.detail || d.message || "요청 처리에 실패했습니다.";
    } catch { return "요청 처리에 실패했습니다."; }
  };

  const switchMode = (m: AuthMode) => { setMode(m); setErrMsg(""); setApproved(false); };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault(); setErrMsg(""); setSubmitting(true);
    try {
      const res = await fetch(`${API_BASE}/api/auth/login`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password: pw }),
      });
      if (!res.ok) { setErrMsg(await readError(res)); return; }
      const data = await res.json();
      localStorage.setItem("authToken", data.access_token);
      localStorage.setItem("userRole", data.role);
      localStorage.setItem("userId", String(data.user_id));
      // 탭 단위 신원 스냅샷 — 다른 탭에서 관리자가 로그인해도(localStorage 덮어씀)
      // 이 탭의 면접 결과는 이 탭에서 로그인한 사용자에게 귀속된다
      sessionStorage.setItem("userRole", data.role);
      sessionStorage.setItem("userId", String(data.user_id));
      router.push(data.role === "recruiter" ? "/admin" : "/verify");
    } catch { setErrMsg("서버에 연결할 수 없습니다."); }
    finally { setSubmitting(false); }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault(); setErrMsg(""); setSubmitting(true);
    const nameRegex = /^[가-힣a-zA-Z\s]{1,20}$/;
    if (!nameRegex.test(name.trim())) {
      setErrMsg("이름은 한글 또는 영문만 입력 가능합니다. (특수문자·숫자 불가)");
      setSubmitting(false);
      return;
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      setErrMsg("유효한 이메일 주소를 입력해주세요. (예: hong@company.com)");
      setSubmitting(false);
      return;
    }

    try {
      const res = await fetch(`${API_BASE}/api/auth/register`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password: pw, name, department: department || null, position: position || null }),
      });
      if (!res.ok) { setErrMsg(await readError(res)); return; }
      setApproved(true);
      setPw(""); setName(""); setDepartment(""); setPosition("");
    } catch { setErrMsg("서버에 연결할 수 없습니다."); }
    finally { setSubmitting(false); }
  };

  const inputCls = "w-full rounded-md border border-gray-300 bg-white px-4 py-3 text-sm font-medium text-gray-900 placeholder-gray-400 focus:border-brand focus:outline-none focus:ring-1 focus:ring-brand";

  if (approved) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-surface px-4">
        <div className="w-full max-w-md rounded-lg border border-border-subtle bg-white p-10 text-center">
          <div className="mx-auto mb-5 flex h-16 w-16 items-center justify-center rounded-full bg-emerald-100">
            <svg className="h-8 w-8 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <h2 className="mb-2 text-xl font-bold text-foreground">가입 신청 완료</h2>
          <p className="mb-1 text-sm text-gray-600">채용담당자의 승인 후 로그인하실 수 있습니다.</p>
          <p className="mb-6 text-xs text-gray-400">승인 완료 시 등록하신 이메일로 안내됩니다.</p>
          <button onClick={() => { setApproved(false); setMode("login"); setEmail(""); }}
            className="rounded-md bg-brand px-6 py-2.5 text-sm font-bold text-white hover:bg-brand-hover transition-colors">
            로그인으로 돌아가기
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-surface px-4">
      <div className="w-full max-w-md rounded-lg border border-border-subtle bg-white p-8">
        <h1 className="mb-6 text-center text-2xl font-bold text-foreground">AI 영어 면접</h1>

        <div className="mb-5 grid grid-cols-2 rounded-md border border-border-subtle bg-surface p-1">
          {(["login", "register"] as AuthMode[]).map((m) => (
            <button key={m} type="button" onClick={() => switchMode(m)}
              className={`rounded-md py-2 text-sm font-semibold transition-colors ${
                mode === m
                  ? "bg-white text-brand shadow-sm"
                  : "text-gray-600 hover:text-foreground"
              }`}>
              {m === "login" ? "로그인" : "회원가입"}
            </button>
          ))}
        </div>

        <form onSubmit={mode === "login" ? handleLogin : handleRegister} className="space-y-3">
          {mode === "register" && (
            <input type="text" value={name} onChange={(e) => setName(e.target.value)}
              placeholder="이름 (한글 또는 영문 실명)" required className={inputCls} />
          )}
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)}
            placeholder="이메일" required className={inputCls} />
          <input type="password" value={pw} onChange={(e) => setPw(e.target.value)}
            placeholder="비밀번호" required className={inputCls} />
          {mode === "register" && (
            <>
              <input type="text" value={department} onChange={(e) => setDepartment(e.target.value)}
                placeholder="부서 (선택)" className={inputCls} />
              <input type="text" value={position} onChange={(e) => setPosition(e.target.value)}
                placeholder="직책 (선택)" className={inputCls} />
            </>
          )}

          {errMsg && (
            <div className="relative flex items-start gap-2.5 rounded-md border border-red-200 bg-red-50 px-3.5 py-3">
              <div className="absolute -top-2 left-5 h-3 w-3 rotate-45 border-l border-t border-red-200 bg-red-50" />
              <div className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-red-500 mt-0.5">
                <span className="text-[11px] font-black text-white leading-none">!</span>
              </div>
              <p className="text-sm font-medium text-red-700">{errMsg}</p>
            </div>
          )}

          <button type="submit" disabled={submitting}
            className="w-full rounded-md bg-brand py-3 text-sm font-bold text-white transition-colors hover:bg-brand-hover disabled:cursor-not-allowed disabled:opacity-60">
            {submitting ? "처리 중..." : mode === "login" ? "로그인" : "가입 신청"}
          </button>
        </form>

        <div className="mt-4 rounded-md bg-surface p-3 text-xs text-gray-500">
          <p className="mt-0.5">면접자는 회원가입 후 승인 완료 시 로그인할 수 있습니다.</p>
        </div>
      </div>
    </div>
  );
}
