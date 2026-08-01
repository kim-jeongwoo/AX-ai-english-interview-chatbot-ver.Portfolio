"use client";

import { useEffect, useState } from "react";
import { API_BASE, PageTitle } from "../shared";

// 피드백 기준 — 핵심 강점/개선점을 어떤 기준(회사 방향)으로 쓸지 정의.
// 저장 즉시 평가 프롬프트에 주입되어 다음 평가부터 반영된다.
export default function FeedbackCriteriaPage() {
  const [criteria, setCriteria] = useState("");
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState("");

  useEffect(() => {
    fetch(`${API_BASE}/api/questions/feedback-criteria`)
      .then((r) => r.json())
      .then((d) => setCriteria(d.criteria ?? ""))
      .catch(() => setMsg("기준을 불러오지 못했습니다."));
  }, []);

  const save = async () => {
    setSaving(true);
    setMsg("");
    try {
      const res = await fetch(`${API_BASE}/api/questions/feedback-criteria`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ criteria }),
      });
      if (res.ok) setMsg("저장 완료! 다음 평가부터 이 기준이 적용됩니다.");
      else setMsg((await res.json().catch(() => ({})))?.detail ?? "저장 실패.");
    } catch {
      setMsg("오류 발생");
    }
    setSaving(false);
  };

  return (
    <div className="max-w-7xl mx-auto">
      <PageTitle
        title="피드백 기준"
        desc="면접 결과의 '핵심 강점'과 '개선점'을 작성할 때 AI가 따르는 기준입니다. 회사가 중시하는 방향(예: 협업, 수치 기반 성과, 고객 지향)에 맞게 수정하세요."
      />

      <section className="rounded-lg border border-border-subtle bg-white p-6 space-y-4">
        <div className="rounded-md bg-brand-tint border border-brand/20 p-4 text-xs text-gray-600 leading-relaxed">
          💡 이 기준은 평가 시 AI에게 그대로 전달됩니다. 항목별로 번호를 붙여 명확하게 쓸수록
          강점/개선점이 회사 기준에 맞게 나옵니다. 저장 즉시 다음 평가부터 반영되며,
          이미 저장된 과거 결과는 바뀌지 않습니다.
        </div>
        <textarea
          value={criteria}
          onChange={(e) => setCriteria(e.target.value)}
          rows={14}
          className="w-full rounded-md border border-gray-300 bg-white p-4 text-sm text-gray-900 leading-relaxed focus:border-brand focus:outline-none"
          placeholder="예)&#10;1. 구체성 — 수치화된 성과가 드러난 부분을 강점으로 짚는다.&#10;2. 직무 적합성 — ..."
        />
        {msg && <p className="text-sm text-brand">{msg}</p>}
        <button
          onClick={() => void save()}
          disabled={saving || !criteria.trim()}
          className="w-full rounded-md bg-brand py-3 text-sm font-bold text-white hover:bg-brand-hover disabled:opacity-60"
        >
          {saving ? "저장 중…" : "저장"}
        </button>
      </section>
    </div>
  );
}
