"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

// 서류 분석 백엔드 미구현 상태라 기본 비활성 (NEXT_PUBLIC_ENABLE_DOC_UPLOAD=true로 복원)
// 주의: 현재 이 페이지는 파일을 서버로 전송하지 않고 파일명만 저장한다 — 직무 텍스트만 질문에 반영됨
const ENABLE_DOC_UPLOAD = process.env.NEXT_PUBLIC_ENABLE_DOC_UPLOAD === "true";

type DocKey = "coverLetter" | "resume" | "portfolio";

interface DocSlot {
  key: DocKey;
  label: string;
  hint: string;
  icon: string;
  optional?: boolean;
}

const DOC_SLOTS: DocSlot[] = [
  { key: "coverLetter", label: "자기소개서", hint: "PDF · TXT · DOC", icon: "📝" },
  { key: "resume", label: "이력서 / CV", hint: "PDF · TXT · DOC", icon: "📄" },
  { key: "portfolio", label: "포트폴리오", hint: "선택 사항", icon: "📁", optional: true },
];

export default function UploadPage() {
  const router = useRouter();
  const [jobRole, setJobRole] = useState("");

  // flag 비활성 시 직접 URL 진입도 면접 화면으로 우회
  useEffect(() => {
    if (!ENABLE_DOC_UPLOAD) router.replace("/interview");
  }, [router]);
  const [files, setFiles] = useState<Record<DocKey, File | null>>({
    coverLetter: null,
    resume: null,
    portfolio: null,
  });

  const handleFileChange = (key: DocKey, file: File | undefined) => {
    setFiles((prev) => ({ ...prev, [key]: file ?? null }));
  };

  const handleStart = () => {
    localStorage.setItem("interviewJobRole", jobRole.trim());
    localStorage.setItem(
      "interviewDocs",
      JSON.stringify({
        coverLetter: files.coverLetter?.name ?? null,
        resume: files.resume?.name ?? null,
        portfolio: files.portfolio?.name ?? null,
      })
    );
    router.push("/interview");
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-surface px-4 py-10">
      <div className="w-full max-w-xl space-y-6">
        <div className="text-center">
          <div className="text-5xl mb-3">🎤</div>
          <h1 className="text-3xl font-black text-foreground mb-2">면접 서류 등록</h1>
          <p className="text-gray-500 text-sm">
            서류를 업로드하면 직무에 맞춘 질문과 AI 꼬리질문이 생성됩니다.
            <br />
            서류 없이도 시작할 수 있으며, 이 경우 공통 질문이 사용됩니다.
          </p>
        </div>

        <div className="rounded-lg border border-border-subtle bg-white p-8 space-y-6">
          <div className="space-y-1.5">
            <label className="text-xs font-bold uppercase tracking-wide text-gray-400">
              직무 / 지원 분야
            </label>
            <input
              type="text"
              value={jobRole}
              onChange={(e) => setJobRole(e.target.value)}
              placeholder="예: 백엔드 개발자"
              className="w-full rounded-md border border-gray-300 bg-white px-4 py-3 text-sm font-medium text-gray-900 placeholder-gray-400 focus:border-brand focus:outline-none focus:ring-1 focus:ring-brand"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            {DOC_SLOTS.map((slot) => {
              const file = files[slot.key];
              return (
                <label
                  key={slot.key}
                  className="flex flex-col items-center justify-center gap-1.5 rounded-md border border-dashed border-gray-300 hover:border-brand bg-surface p-4 text-center cursor-pointer transition-colors min-h-[110px]"
                >
                  <span className="text-2xl">{slot.icon}</span>
                  <span className="text-sm font-semibold text-foreground">{slot.label}</span>
                  <span className="text-xs text-gray-400 line-clamp-1 max-w-full px-1">
                    {file ? file.name : slot.hint}
                  </span>
                  <input
                    type="file"
                    accept=".pdf,.txt,.doc,.docx"
                    className="hidden"
                    onChange={(e) => handleFileChange(slot.key, e.target.files?.[0])}
                  />
                </label>
              );
            })}
          </div>

          <button
            onClick={handleStart}
            className="w-full py-4 rounded-md bg-brand hover:bg-brand-hover active:bg-brand-active text-lg font-bold text-white transition-colors"
          >
            면접 시작하기 →
          </button>
        </div>
      </div>
    </div>
  );
}
