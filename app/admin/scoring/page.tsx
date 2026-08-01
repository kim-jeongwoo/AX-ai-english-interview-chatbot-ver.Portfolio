"use client";

import { useEffect, useState } from "react";
import { API_BASE, PageTitle } from "../shared";

// 채점 구조 설명 — 각 항목에 앵커(id) 부여, 면접 결과 화면의 점수 클릭 시 딥링크로 진입
const AREAS: {
  id: string;
  name: string;
  weight: string;
  method: "code" | "llm" | "fixed";
  how: string;
  detail: string;
}[] = [
  { id: "fluency", name: "유창성", weight: "20%", method: "code",
    how: "종속절 밀도 (spaCy 구문 분석, 선형 보간)",
    detail: "점수 = 발화시작시간점수(현재 고정 70점) × 0.5 + 종속절점수 × 0.5. 종속절점수는 종속절 수(advcl·ccomp·relcl·csubj·acl 의존관계) ÷ max(단어 수, 50) × 100을 [0→20, 1.5→40, 3.5→60, 5.5→80, 7→100] 구간 선형 보간으로 환산합니다. 분모에 최소 50단어를 둬 짧은 답변에서 비율이 부풀려지는 것을 막습니다." },
  { id: "content_organization", name: "내용구성", weight: "20%", method: "llm",
    how: "AI(LLM) 판정 — 평가 기준 문서 전문 + 20/40/60/80/100 밴드",
    detail: "질문 관련성, 구체적 예시 수, 담화 표지(연결어), STAR(상황-과제-행동-결과) 서사 깊이 4개 하위 기준을 AI가 평가 기준 문서 전문에 따라 밴드 판정합니다. 20: 일반론 재진술 / 40: 구체 행동 없는 주장 / 60: 행동은 있으나 성과 없음 / 80: 상황+행동+측정 가능한 성과 / 100: 완전한 STAR + 교훈·트레이드오프 언급." },
  { id: "grammar", name: "문법", weight: "15%", method: "llm",
    how: "AI(LLM) 판정 — 6개 오류 유형 한정 체크리스트",
    detail: "점수 = (오류 없는 절 ÷ 전체 절) × 100. 오류는 ①주어-동사 일치 ②관사 ③시제 ④전치사 ⑤동사 형태 ⑥조동사 6개 유형만 인정합니다. 구어체 문장 조각(\"Training on GPU now.\")과 기술 관용 표현은 오류로 치지 않습니다." },
  { id: "complexity", name: "문장복잡도", weight: "15%", method: "code",
    how: "절 밀도 50% + 평균 문장 길이 50% (선형 보간)",
    detail: "절밀도점수: 절 수(ROOT·advcl·ccomp·relcl·conj 동사) ÷ 문장 수를 [1.0→20, 1.2→40, 1.4→60, 1.6→80, 2.0→100]으로 보간. 문장길이점수: 평균 단어 수를 [5→20, 8→40, 12→60, 16→80, 25→100]으로 보간. 두 점수를 50:50 합산합니다." },
  { id: "vocabulary", name: "어휘다양성", weight: "10%", method: "code",
    how: "고급어휘 비율 50% + Guiraud 다양성 지수 50%",
    detail: "고급어휘점수: Brown 코퍼스 빈도 30 미만 단어 비율(%)을 [5→20, 10→40, 15→60, 20→80, 25→100]으로 보간. 다양성점수: Guiraud 지수(고유 어근 수 ÷ √전체 내용어 수)를 [2.0→20, 3.0→40, 4.0→60, 5.0→80, 6.5→100]으로 보간. 단순 반복 감점 대신 Guiraud 지수를 써서 길고 상세한 답변이 불리해지지 않게 합니다." },
  { id: "pronunciation", name: "발음", weight: "10%", method: "fixed",
    how: "음성 인식 신뢰도 (음성 입력 시) / 텍스트 입력 시 80점 고정",
    detail: "음성으로 답변한 경우 Whisper 음성 인식의 신뢰도(confidence)를 활용합니다. 텍스트로 입력한 답변은 측정할 수 없어 80점 고정입니다." },
  { id: "response_length", name: "응답길이", weight: "5%", method: "code",
    how: "영어 단어 수 (선형 보간)",
    detail: "점수 = 단어 수를 [30→20, 60→40, 100→60, 150→80, 200→100] 구간 선형 보간으로 환산. 원 설계(오디오 침묵 비율)의 프록시 지표로, STT 타임스탬프가 보존되면 원 방식으로 교체 예정입니다." },
  { id: "speech_rate", name: "말속도", weight: "3%", method: "fixed",
    how: "분당 단어 수 WPM (음성 입력 시) / 데이터 없으면 70점 고정",
    detail: "음성 답변의 분당 단어 수(WPM)를 측정합니다. 텍스트 입력 등 음성 데이터가 없으면 70점 고정입니다." },
  { id: "intonation", name: "억양", weight: "2%", method: "fixed",
    how: "피치(음높이) 분석 (음성 입력 시) / 데이터 없으면 60점 고정",
    detail: "음성의 피치 변화를 분석해 단조로운 억양인지 자연스러운 억양인지 판단합니다. 음성 데이터가 없으면 60점 고정입니다." },
];

const METHOD_BADGE: Record<string, { label: string; cls: string }> = {
  code: { label: "코드 계산", cls: "bg-blue-100 text-blue-700" },
  llm: { label: "AI 판정", cls: "bg-purple-100 text-purple-700" },
  fixed: { label: "음성 전용/고정", cls: "bg-gray-100 text-gray-600" },
};

const CEFR_TABLE = [
  { grade: "A1", range: "0~20", label: "입문", pass: false },
  { grade: "A2", range: "21~35", label: "초급", pass: false },
  { grade: "B1", range: "36~50", label: "중급", pass: true },
  { grade: "B2", range: "51~70", label: "중상급", pass: true },
  { grade: "C1", range: "71~85", label: "상급", pass: true },
  { grade: "C2", range: "86~100", label: "최상급", pass: true },
];

export default function ScoringPage() {
  // 합격 컷은 관리자 면접 설정(passingScore) — 동적 조회
  const [passingScore, setPassingScore] = useState<number>(51);
  useEffect(() => {
    fetch(`${API_BASE}/api/questions/config`)
      .then((r) => r.json())
      .then((d) => d.passingScore && setPassingScore(d.passingScore))
      .catch(() => {});
  }, []);

  // 딥링크(#anchor) 진입 시 해당 항목으로 스크롤 + 하이라이트
  useEffect(() => {
    const hash = window.location.hash.slice(1);
    if (!hash) return;
    const el = document.getElementById(hash);
    if (el) {
      el.scrollIntoView({ behavior: "smooth", block: "center" });
      el.classList.add("ring-2", "ring-brand");
      setTimeout(() => el.classList.remove("ring-2", "ring-brand"), 2500);
    }
  }, []);

  return (
    <div className="max-w-7xl mx-auto">
      <PageTitle title="점수 측정 방식" desc="하이브리드 채점: 수치로 잴 수 있는 영역은 코드가 직접 계산하고, 내용의 질은 AI가 평가 기준 문서에 따라 판정합니다." />

      {/* 요약 카드는 기존 폭 유지, 아래 카드들은 좌우로 넓게 */}
      <section className="mb-6 max-w-3xl rounded-lg border border-border-subtle bg-white p-6">
        <h2 className="text-lg font-semibold text-foreground mb-2">채점 구조 요약</h2>
        <p className="text-sm text-gray-600 leading-relaxed">
          총점(100점)은 아래 9개 영역의 가중 합계입니다. 문장복잡도·어휘·응답길이·유창성은
          구문 분석과 코퍼스 통계로 <strong>코드가 결정적으로 계산</strong>하고, 문법과 내용구성은
          <strong> AI(로컬 LLM)가 좁게 정의된 체크리스트로 판정</strong>합니다. 발음·말속도·억양은
          음성 데이터가 있을 때만 측정됩니다.
        </p>
      </section>

      {/* 9개 영역 카드 — 3×3 배치 (페이지 전체 폭 사용) */}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-3 mb-6">
        {AREAS.map((a) => (
          <section key={a.id} id={a.id} className="rounded-lg border border-border-subtle bg-white p-5 scroll-mt-6 transition-shadow flex flex-col">
            <div className="flex items-center gap-1.5 flex-wrap">
              <h3 className="text-base font-bold text-foreground">{a.name}</h3>
              <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-brand-tint text-brand">가중치 {a.weight}</span>
              <span className={`text-[11px] font-bold px-2 py-0.5 rounded-full ${METHOD_BADGE[a.method].cls}`}>{METHOD_BADGE[a.method].label}</span>
            </div>
            <p className="text-sm font-medium text-gray-700 mt-2">{a.how}</p>
            <p className="text-xs text-gray-500 mt-1.5 leading-relaxed">{a.detail}</p>
          </section>
        ))}
      </div>

      {/* CEFR 표 + 등급-점수 매핑 근거 */}
      <div className="grid lg:grid-cols-2 gap-4">
        <section id="cefr" className="rounded-lg border border-border-subtle bg-white p-6 scroll-mt-6">
          <h2 className="text-lg font-semibold text-foreground mb-1">CEFR 등급 기준</h2>
          <p className="text-xs text-brand font-semibold mb-3">현재 합격 컷: 총점 {passingScore}점 이상 (공통 질문 관리 › 면접 설정에서 조정)</p>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border-subtle text-left text-xs text-gray-400">
                <th className="py-2">등급</th><th className="py-2">점수</th><th className="py-2">수준</th><th className="py-2">판정</th>
              </tr>
            </thead>
            <tbody>
              {CEFR_TABLE.map((r) => {
                // 등급 구간의 상/하한과 합격 컷 비교로 판정 라벨을 동적 계산
                const [lo, hi] = r.range.split("~").map((s) => parseInt(s, 10));
                const passAll = lo >= passingScore;
                const passSome = hi >= passingScore && !passAll;
                return (
                  <tr key={r.grade} className="border-b border-border-subtle last:border-0">
                    <td className="py-2 font-bold text-foreground">{r.grade}</td>
                    <td className="py-2 text-gray-600">{r.range}점</td>
                    <td className="py-2 text-gray-600">{r.label}</td>
                    <td className="py-2">
                      <span className={`text-xs px-2 py-0.5 rounded-full font-bold ${passAll ? "bg-emerald-100 text-emerald-700" : passSome ? "bg-amber-100 text-amber-700" : "bg-red-100 text-red-700"}`}>
                        {passAll ? "합격" : passSome ? `${passingScore}점 이상 합격` : "탈락"}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </section>

        <section className="rounded-lg border border-border-subtle bg-white p-6">
          <h2 className="text-lg font-semibold text-foreground mb-3">등급-점수 매핑의 근거</h2>
          <div className="text-sm text-gray-600 leading-relaxed space-y-3">
            <p>
              CEFR(유럽언어공통기준)은 원래 점수가 아니라 <strong>"할 수 있는 것(Can-do)"의 기술</strong>로
              등급을 정의합니다. 본 시스템은 9개 영역 가중 총점(100점)을 그 기술문에 대응시켜 구간을
              설계했습니다.
            </p>
            <p>
              <strong>0~20점을 A1</strong>로 두는 이유: 총점 20 이하는 대부분의 영역이 최저 밴드(각 영역
              보간표의 하한이 20점)에 머문 상태로, "기초 단어와 암기된 구문만 사용 가능"이라는 A1 기술문과
              일치합니다. 각 영역 점수가 20점 아래로 내려가지 않는 보간 설계라 총점 0~20은 사실상
              측정 불능~최저 수준을 의미합니다.
            </p>
            <p>
              <strong>B1(36점)을 합격선</strong>으로 두는 이유: B1은 "친숙한 주제에 대해 기본적인
              의사소통이 가능"한 최저 실무 수준으로, 글로벌 협업에서 요구되는 최소선입니다. 36점은
              9개 영역이 평균적으로 두 번째 밴드(40점대)에 진입했음을 뜻합니다.
            </p>
            <p>
              상위 구간(B2 51~70, C1 71~85, C2 86~100)은 평가 기준 문서의 밴드(20/40/60/80/100)와
              정렬되어 있어, 영역 평균이 한 밴드 올라갈 때 등급도 한 단계 올라가는 구조입니다.
              구간 경계는 팀 평가 기준 문서(채원님 설계)와 CEFR 공식 기술문을 대조해 확정했습니다.
            </p>
          </div>
        </section>
      </div>

      {/* CEFR ↔ 공인 영어 시험 등급 비교 사다리 */}
      <section className="mt-6 rounded-lg border border-border-subtle bg-white p-6 overflow-x-auto">
        <h2 className="text-lg font-semibold text-foreground mb-1">CEFR ↔ 공인 영어 시험 환산 비교</h2>
        <p className="text-xs text-gray-400 mb-5">각 CEFR 등급이 주요 공인 시험의 어느 수준에 해당하는지 나타냅니다 (공개 환산표 기준 근사치).</p>
        <div className="min-w-[640px]">
          <div className="grid grid-cols-[90px_repeat(6,1fr)] gap-1.5 items-end">
            {/* 사다리 기둥 */}
            <div />
            {[
              { g: "A1", h: "h-16", badge: "bg-sky-500" },
              { g: "A2", h: "h-24", badge: "bg-blue-600" },
              { g: "B1", h: "h-32", badge: "bg-emerald-500" },
              { g: "B2", h: "h-40", badge: "bg-emerald-700" },
              { g: "C1", h: "h-48", badge: "bg-purple-500" },
              { g: "C2", h: "h-56", badge: "bg-purple-700" },
            ].map(({ g, h, badge }) => (
              <div key={g} className="flex flex-col items-center justify-end">
                <span className={`${badge} text-white text-sm font-black px-4 py-1.5 rounded-t-lg`}>{g}</span>
                <div className={`w-full ${h} bg-surface border border-border-subtle rounded-b-md`} />
              </div>
            ))}
          </div>
          {/* 환산 표 */}
          {[
            { label: "본 시스템 점수", vals: ["0~20", "21~35", "36~50", "51~70", "71~85", "86~100"] },
            { label: "토익스피킹", vals: ["50~80", "90~110", "120~150", "160~180", "190~200", "—"] },
            { label: "TOEFL iBT", vals: ["—", "—", "54+", "76+", "100+", "115+"] },
            { label: "TOEIC", vals: ["~400", "500", "600", "800", "900", "—"] },
            { label: "판정", vals: ["탈락", "탈락", "합격", "합격", "합격", "합격"] },
          ].map((row) => (
            <div key={row.label} className="grid grid-cols-[90px_repeat(6,1fr)] gap-1.5 border-b border-border-subtle last:border-0">
              <span className="text-[11px] text-gray-400 py-2 text-right pr-2">{row.label}</span>
              {row.vals.map((v, i) => (
                <span key={i} className={`text-xs py-2 text-center ${row.label === "판정" ? (v === "합격" ? "text-emerald-600 font-bold" : "text-red-500 font-bold") : "text-gray-600"}`}>
                  {v}
                </span>
              ))}
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
