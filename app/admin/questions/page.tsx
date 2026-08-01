"use client";

import { useEffect, useState } from "react";
import { API_BASE, PageTitle } from "../shared";

type QuestionConfig = {
  part?: string;
  questionEN?: string;
  questionKR?: string;
  pinnedSlot?: number | null;
};

type InterviewConfig = {
  interviewCount: number;
  maxFollowupsPerInterview: number;
  questions: QuestionConfig[];
  commonQuestionsMin?: number;
  commonQuestionsMax?: number;
  followupsPerQuestionMin?: number;
  followupsPerQuestionMax?: number;
  passingScore?: number;
  poolQuestionCount?: number;
};

const PAGE_SIZES = [10, 20, 30, 40, 50];

/**
 * STT 전문용어 사전 관리 (Phase A) — 발음이 비슷한 오인식을 교정할 기준 용어 목록.
 * 줄 단위로 편집하며 backend/evaluation/data/stt_terms.json에 저장된다.
 */
function SttTermsCard() {
  const [text, setText] = useState("");
  const [count, setCount] = useState<number | null>(null);
  const [open, setOpen] = useState(false);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState("");

  useEffect(() => {
    fetch(`${API_BASE}/api/stt/terms`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d?.terms) {
          setText(d.terms.join("\n"));
          setCount(d.terms.length);
        }
      })
      .catch(() => {});
  }, []);

  const save = async () => {
    setSaving(true);
    setMsg("");
    try {
      const terms = text.split("\n").map((t) => t.trim()).filter(Boolean);
      const res = await fetch(`${API_BASE}/api/stt/terms`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ terms }),
      });
      const d = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(d.detail ?? "저장 실패");
      setCount(d.count ?? terms.length);
      setMsg(`저장됨 (${d.count ?? terms.length}개)`);
    } catch (e) {
      setMsg(e instanceof Error ? e.message : "저장 실패");
    } finally {
      setSaving(false);
    }
  };

  return (
    <section className="mb-6 rounded-lg border border-border-subtle bg-white p-6 space-y-3">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-foreground">STT 전문용어 사전</h2>
          <p className="text-xs text-gray-400 mt-0.5">
            음성 인식이 발음이 비슷한 다른 단어로 잘못 받아적은 경우, 이 목록의 용어로 보수적으로 교정합니다
            (교정 전 원본은 결과 화면에서 확인 가능). 줄마다 용어 하나{count != null ? ` · 현재 ${count}개` : ""}.
          </p>
        </div>
        <button onClick={() => setOpen((v) => !v)} className="text-sm font-semibold text-brand hover:underline shrink-0">
          {open ? "▲ 접기" : "▼ 편집"}
        </button>
      </div>
      {open && (
        <>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            rows={12}
            spellCheck={false}
            className="w-full rounded-md border border-gray-300 p-3 text-sm font-mono text-gray-700 focus:border-brand"
            placeholder={"Kubernetes\nmachine learning\n..."}
          />
          <div className="flex items-center gap-3">
            <button
              onClick={() => void save()}
              disabled={saving}
              className="px-4 py-2 rounded-md bg-brand hover:bg-brand-hover text-white text-sm font-semibold disabled:opacity-50"
            >
              {saving ? "저장 중..." : "사전 저장"}
            </button>
            {msg && <span className="text-xs text-gray-500">{msg}</span>}
          </div>
        </>
      )}
    </section>
  );
}

export default function QuestionsAdminPage() {
  const [config, setConfig] = useState<InterviewConfig | null>(null);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState("");
  const [translatingIdx, setTranslatingIdx] = useState<number | null>(null);
  const [pageSize, setPageSize] = useState(10);
  const [page, setPage] = useState(1);

  useEffect(() => {
    fetch(`${API_BASE}/api/questions/config`)
      .then((r) => r.json())
      .then(setConfig)
      .catch(() => setMsg("설정을 불러오지 못했습니다."));
  }, []);

  const updateQ = (idx: number, field: "questionEN" | "questionKR", value: string) => {
    setConfig((prev) => {
      if (!prev) return prev;
      const qs = [...prev.questions];
      qs[idx] = { ...qs[idx], [field]: value };
      return { ...prev, questions: qs };
    });
  };

  // 새 질문은 맨 위에 추가(1페이지로 이동) — 긴 목록에서 스크롤 없이 바로 입력
  const addQ = () => {
    setPage(1);
    setConfig((prev) =>
      prev
        ? { ...prev, questions: [{ part: "추가", questionEN: "", questionKR: "", pinnedSlot: null }, ...prev.questions] }
        : prev
    );
  };

  const removeQ = (idx: number) =>
    setConfig((prev) =>
      prev ? { ...prev, questions: prev.questions.filter((_, i) => i !== idx) } : prev
    );

  // 한글 → 영어 자동 번역 (단방향: 영어를 수정해도 한글 원문은 절대 변경되지 않음)
  const autoTranslate = async (idx: number) => {
    const kr = config?.questions[idx]?.questionKR?.trim();
    if (!kr) {
      setMsg("한국어 질문을 먼저 입력해주세요.");
      return;
    }
    setTranslatingIdx(idx);
    setMsg("");
    try {
      const res = await fetch(`${API_BASE}/api/translate-en`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: kr }),
      });
      const data = res.ok ? await res.json() : { korean: "" };
      if (data.korean) {
        updateQ(idx, "questionEN", data.korean);
      } else {
        setMsg("자동 번역에 실패했습니다. 영어 질문을 직접 입력해주세요.");
      }
    } catch {
      setMsg("자동 번역에 실패했습니다. 영어 질문을 직접 입력해주세요.");
    } finally {
      setTranslatingIdx(null);
    }
  };

  const saveConfig = async () => {
    if (!config) return;
    setSaving(true);
    setMsg("");
    try {
      const res = await fetch(`${API_BASE}/api/questions/config`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(config),
      });
      if (res.ok) setMsg("저장 완료! 면접자 화면에 즉시 반영됩니다.");
      else setMsg((await res.json().catch(() => ({})))?.detail ?? "저장 실패.");
    } catch {
      setMsg("오류 발생");
    }
    setSaving(false);
  };

  if (!config) {
    return <p className="text-gray-500">로딩 중...</p>;
  }

  const numInput = "w-16 rounded-md border border-gray-300 bg-white px-2 py-1 text-sm text-gray-900";

  return (
    <div className="max-w-7xl mx-auto">
      <PageTitle title="공통 질문 관리" desc="출제 질문과 면접 설정을 편집합니다. 한글 질문 입력 후 [영어 자동 번역]을 누르면 영어 문항이 채워집니다." />

      {/* 면접 설정 (범위) */}
      <section className="mb-6 rounded-lg border border-border-subtle bg-white p-6 space-y-3">
        <h2 className="text-lg font-semibold text-foreground">면접 설정</h2>
        <div className="flex flex-wrap items-center gap-x-6 gap-y-3">
          <div className="flex items-center gap-2">
            <label className="text-sm text-gray-600">출제 공통질문 수</label>
            <input type="number" min={1} max={config.poolQuestionCount || undefined} value={config.commonQuestionsMin ?? config.interviewCount} onChange={(e) => setConfig((p) => (p ? { ...p, commonQuestionsMin: +e.target.value } : p))} className={numInput} />
            <span className="text-sm text-gray-400">~</span>
            <input type="number" min={1} max={config.poolQuestionCount || undefined} value={config.commonQuestionsMax ?? config.interviewCount} onChange={(e) => setConfig((p) => (p ? { ...p, commonQuestionsMax: +e.target.value } : p))} className={numInput} />
            <span className="text-xs text-gray-400">개 (세션마다 범위 내 고정)</span>
          </div>
          <div className="flex items-center gap-2">
            <label className="text-sm text-gray-600">합격 컷 (총점 기준)</label>
            <input
              type="number" min={1} max={100}
              value={config.passingScore ?? 51}
              onChange={(e) => setConfig((p) => (p ? { ...p, passingScore: +e.target.value } : p))}
              className={numInput}
            />
            <span className="text-xs text-gray-400">점 이상 합격</span>
          </div>
        </div>
        {config.poolQuestionCount != null && config.poolQuestionCount > 0 && (
          <p className="text-xs text-gray-400">설정 가능한 최대치: DB 보유 문항 {config.poolQuestionCount.toLocaleString()}개 · 꼬리질문 범위는 [꼬리 질문 관리]에서 설정합니다.</p>
        )}
      </section>

      {/* STT 전문용어 사전 — 발음 유사 오인식 교정의 기준 사전 (Phase A) */}
      <SttTermsCard />

      {/* 질문 목록 */}
      <section className="rounded-lg border border-border-subtle bg-white p-6">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-foreground">질문 목록 <span className="text-sm text-gray-400 font-normal">({config.questions.length}개)</span></h2>
          <div className="flex items-center gap-2">
            <label className="flex items-center gap-1.5 text-xs text-gray-500">
              페이지당
              <select
                value={pageSize}
                onChange={(e) => { setPageSize(+e.target.value); setPage(1); }}
                className="rounded-md border border-gray-300 bg-white px-2 py-1 text-xs text-gray-900"
              >
                {PAGE_SIZES.map((s) => <option key={s} value={s}>{s}개</option>)}
              </select>
            </label>
            <button onClick={addQ} className="rounded-md border border-brand text-brand px-3 py-1.5 text-xs font-bold hover:bg-brand-tint">
              + 질문 추가 (맨 위)
            </button>
            <button
              onClick={() => void saveConfig()}
              disabled={saving}
              className="rounded-md bg-brand px-4 py-1.5 text-xs font-bold text-white hover:bg-brand-hover disabled:opacity-60"
            >
              {saving ? "저장 중…" : "저장"}
            </button>
          </div>
        </div>
        {msg && <p className="mb-3 text-sm text-brand">{msg}</p>}
        <div className="space-y-3">
          {(() => {
            const totalPages = Math.max(1, Math.ceil(config.questions.length / pageSize));
            const cur = Math.min(page, totalPages);
            const start = (cur - 1) * pageSize;
            return config.questions.slice(start, start + pageSize).map((q, local) => {
              const i = start + local; // 전역 인덱스 — 수정/삭제/번역은 전체 배열 기준
              return (
                <div key={i} className="rounded-lg border border-border-subtle bg-surface p-4 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-gray-400">#{i + 1} · {q.part || "질문"}</span>
                    <button onClick={() => removeQ(i)} className="text-xs text-gray-400 hover:text-red-600">삭제</button>
                  </div>
                  <div className="flex gap-2">
                    <input
                      value={q.questionKR || ""}
                      onChange={(e) => updateQ(i, "questionKR", e.target.value)}
                      placeholder="한국어 질문 (원문 — 자동 번역해도 변경되지 않습니다)"
                      className="flex-1 rounded-md border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900"
                    />
                    <button
                      onClick={() => void autoTranslate(i)}
                      disabled={translatingIdx !== null}
                      className="shrink-0 rounded-md border border-brand text-brand px-3 py-2 text-xs font-semibold hover:bg-brand-tint disabled:opacity-50"
                    >
                      {translatingIdx === i ? "번역 중…" : "영어 자동 번역 →"}
                    </button>
                  </div>
                  <input
                    value={q.questionEN || ""}
                    onChange={(e) => updateQ(i, "questionEN", e.target.value)}
                    placeholder="영어 질문 (자동 번역 결과 — 자유롭게 수정 가능)"
                    className="w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900"
                  />
                </div>
              );
            });
          })()}
        </div>

        {/* 페이지네이션 */}
        {config.questions.length > pageSize && (
          <div className="mt-5 flex items-center justify-center gap-1.5">
            {(() => {
              const totalPages = Math.max(1, Math.ceil(config.questions.length / pageSize));
              const cur = Math.min(page, totalPages);
              return (
                <>
                  <button onClick={() => setPage((p) => Math.max(1, p - 1))} disabled={cur === 1}
                    className="px-2.5 py-1.5 rounded-md border border-gray-300 text-xs text-gray-600 hover:bg-gray-100 disabled:opacity-40">← 이전</button>
                  {Array.from({ length: totalPages }, (_, i) => i + 1).map((p) => (
                    <button key={p} onClick={() => setPage(p)}
                      className={`w-8 h-8 rounded-md text-xs font-bold ${p === cur ? "bg-brand text-white" : "text-gray-600 hover:bg-gray-100"}`}>{p}</button>
                  ))}
                  <button onClick={() => setPage((p) => Math.min(totalPages, p + 1))} disabled={cur === totalPages}
                    className="px-2.5 py-1.5 rounded-md border border-gray-300 text-xs text-gray-600 hover:bg-gray-100 disabled:opacity-40">다음 →</button>
                </>
              );
            })()}
          </div>
        )}
      </section>
    </div>
  );
}
