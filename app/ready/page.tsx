"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { isScreenSharing, requestScreenShare } from "@/lib/recording";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "https://ax-api.vocal-fit.com";

// 서류 등록 페이지 경유 여부 (백엔드 서류 분석 미구현 상태라 기본 비활성 — 팀 협의 후 활성화)
const ENABLE_DOC_UPLOAD = process.env.NEXT_PUBLIC_ENABLE_DOC_UPLOAD === "true";

// 예상 소요 시간 가정치(초) — 질문 듣기 + 답변. env로 조정 가능
const EST_LISTEN_SECONDS = Number(process.env.NEXT_PUBLIC_EST_LISTEN_SECONDS || 15);
const EST_ANSWER_SECONDS_MIN = Number(process.env.NEXT_PUBLIC_EST_ANSWER_SECONDS_MIN || 60);
const EST_ANSWER_SECONDS_MAX = Number(process.env.NEXT_PUBLIC_EST_ANSWER_SECONDS_MAX || 90);

// 마이크 테스트 통과 기준: 입력 레벨(0~1)이 이 값을 한 번이라도 넘으면 통과
const MIC_PASS_LEVEL = 0.04;

// 개발용: true면 장치 테스트를 통과하지 않아도 넘어갈 수 있는 버튼 노출 (실서비스 false)
const DEVICE_GATE_BYPASS = process.env.NEXT_PUBLIC_DEVICE_GATE_BYPASS === "true";

// 화면 녹화 기능 (동의 기반). false로 두면 화면 공유 게이트가 사라진다
const ENABLE_SCREEN_RECORDING = process.env.NEXT_PUBLIC_ENABLE_SCREEN_RECORDING !== "false";

type DeviceStatus = "idle" | "testing" | "pass" | "fail";

function StatusChip({ status }: { status: DeviceStatus }) {
  if (status === "pass")
    return <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-700">통과 ✓</span>;
  if (status === "fail")
    return <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-red-100 text-red-700">실패</span>;
  if (status === "testing")
    return <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-amber-100 text-amber-700">확인 중…</span>;
  return <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-gray-100 text-gray-500">대기</span>;
}

export default function ReadyPage() {
  const router = useRouter();
  const videoRef = useRef<HTMLVideoElement>(null);
  const camStreamRef = useRef<MediaStream | null>(null);
  const micStreamRef = useRef<MediaStream | null>(null);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const rafRef = useRef<number | null>(null);

  const [camStatus, setCamStatus] = useState<DeviceStatus>("idle");
  const [micStatus, setMicStatus] = useState<DeviceStatus>("idle");
  const [camError, setCamError] = useState("");
  const [micError, setMicError] = useState("");
  const [micLevel, setMicLevel] = useState(0);
  const [estimate, setEstimate] = useState<{ min: number; max: number } | null>(null);
  // 화면 녹화 동의 + 전체 화면 공유 상태
  const [recordConsent, setRecordConsent] = useState(false);
  const [screenStatus, setScreenStatus] = useState<DeviceStatus>("idle");
  const [screenError, setScreenError] = useState("");

  // ── 예상 소요 시간 (면접 설정 기반 동적 계산) ─────────────
  useEffect(() => {
    fetch(`${API_BASE}/api/questions/config`)
      .then((r) => (r.ok ? r.json() : null))
      .then((cfg) => {
        if (!cfg) return;
        // 공통질문 min~max × (본 질문 1 + 꼬리질문 min~max) 기반 동적 계산
        const cMin: number = cfg.commonQuestionsMin ?? cfg.interviewCount ?? 6;
        const cMax: number = cfg.commonQuestionsMax ?? cfg.interviewCount ?? 6;
        const fMin: number = cfg.followupsPerQuestionMin ?? 1;
        const fMax: number = cfg.followupsPerQuestionMax ?? cfg.maxFollowupsPerInterview ?? 3;
        const minSec = cMin * (1 + fMin) * (EST_LISTEN_SECONDS + EST_ANSWER_SECONDS_MIN);
        const maxSec = cMax * (1 + fMax) * (EST_LISTEN_SECONDS + EST_ANSWER_SECONDS_MAX);
        setEstimate({
          min: Math.max(1, Math.round(minSec / 60)),
          max: Math.max(1, Math.ceil(maxSec / 60)),
        });
      })
      .catch(() => setEstimate(null));
  }, []);

  const deviceErrorMessage = (err: DOMException, device: string) => {
    if (err.name === "NotAllowedError" || err.name === "PermissionDeniedError")
      return `${device} 권한이 거부되었습니다. 주소창의 권한 설정에서 허용 후 [다시 테스트]를 눌러주세요.`;
    if (err.name === "NotFoundError" || err.name === "DevicesNotFoundError")
      return `${device} 장치를 찾을 수 없습니다. 연결 상태를 확인해주세요.`;
    if (err.name === "NotReadableError")
      return `${device}를 다른 프로그램이 사용 중입니다. 해당 프로그램 종료 후 다시 시도해주세요.`;
    return `${device} 테스트에 실패했습니다: ${err.message}`;
  };

  // ── 카메라 테스트 ─────────────────────────────────────
  const startCameraTest = useCallback(async () => {
    setCamStatus("testing");
    setCamError("");
    camStreamRef.current?.getTracks().forEach((t) => t.stop());
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" } });
      camStreamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        await videoRef.current.play().catch(() => {});
      }
      // 실제 프레임이 들어오는지 확인 (트랙만 살아있고 화면이 검은 경우 방지)
      const check = () => {
        const v = videoRef.current;
        if (v && v.videoWidth > 0 && stream.active) setCamStatus("pass");
        else setTimeout(check, 300);
      };
      setTimeout(check, 300);
    } catch (err) {
      setCamStatus("fail");
      setCamError(deviceErrorMessage(err as DOMException, "카메라"));
    }
  }, []);

  // ── 마이크 테스트 (레벨 미터) ──────────────────────────
  const startMicTest = useCallback(async () => {
    setMicStatus("testing");
    setMicError("");
    micStreamRef.current?.getTracks().forEach((t) => t.stop());
    if (rafRef.current) cancelAnimationFrame(rafRef.current);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      micStreamRef.current = stream;
      const ctx = audioCtxRef.current ?? new AudioContext();
      audioCtxRef.current = ctx;
      if (ctx.state === "suspended") await ctx.resume();
      const source = ctx.createMediaStreamSource(stream);
      const analyser = ctx.createAnalyser();
      analyser.fftSize = 512;
      source.connect(analyser);
      const data = new Uint8Array(analyser.fftSize);

      const tick = () => {
        analyser.getByteTimeDomainData(data);
        let sum = 0;
        for (let i = 0; i < data.length; i++) {
          const n = (data[i] - 128) / 128;
          sum += n * n;
        }
        const rms = Math.sqrt(sum / data.length);
        setMicLevel(rms);
        // 소리가 기준치를 넘으면 통과 처리 (이후에도 미터는 계속 갱신)
        if (rms > MIC_PASS_LEVEL) setMicStatus((s) => (s === "pass" ? s : "pass"));
        rafRef.current = requestAnimationFrame(tick);
      };
      tick();
    } catch (err) {
      setMicStatus("fail");
      setMicError(deviceErrorMessage(err as DOMException, "마이크"));
    }
  }, []);

  // 페이지 진입 시 자동으로 두 테스트 시작
  useEffect(() => {
    startCameraTest();
    startMicTest();
    return () => {
      camStreamRef.current?.getTracks().forEach((t) => t.stop());
      micStreamRef.current?.getTracks().forEach((t) => t.stop());
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
      audioCtxRef.current?.close().catch(() => {});
    };
  }, [startCameraTest, startMicTest]);

  // 화면 공유 시작 (동의 후) — 전체 화면(모니터)이 아니면 다시 요청
  const startScreenShare = async () => {
    setScreenStatus("testing");
    setScreenError("");
    const result = await requestScreenShare();
    if (result === "ok") {
      setScreenStatus("pass");
    } else if (result === "not_monitor") {
      setScreenStatus("fail");
      setScreenError("창이나 탭이 아닌 '전체 화면(모니터)'을 선택해주세요. 다시 시도해주세요.");
    } else {
      setScreenStatus("fail");
      setScreenError("화면 공유가 거부되었습니다. 공유를 허용해야 면접을 시작할 수 있습니다.");
    }
  };

  useEffect(() => {
    // 뒤로 갔다 돌아온 경우 공유가 살아 있으면 통과 상태 복원
    if (ENABLE_SCREEN_RECORDING && isScreenSharing()) {
      setScreenStatus("pass");
      setRecordConsent(true);
    }
  }, []);

  const screenPassed = !ENABLE_SCREEN_RECORDING || screenStatus === "pass";
  const allPassed = camStatus === "pass" && micStatus === "pass" && screenPassed;

  const goNext = () => router.push(ENABLE_DOC_UPLOAD ? "/upload" : "/interview");

  const handleStart = () => {
    if (!allPassed) return;
    goNext();
  };

  const levelPct = Math.min(100, Math.round((micLevel / 0.25) * 100));

  return (
    <div className="min-h-screen flex items-center justify-center bg-surface px-4 py-8">
      <div className="w-full max-w-2xl rounded-lg border border-border-subtle bg-white p-8 sm:p-10 text-center">
        <div className="text-5xl mb-4">🎤</div>
        <h1 className="text-4xl font-black text-foreground mb-2">환영합니다!</h1>
        <p className="text-lg text-brand font-semibold mb-3">
          AI 영어 면접에 참여해 주셔서 감사합니다.
        </p>

        {estimate && (
          <p className="inline-block rounded-full bg-brand-tint text-brand text-sm font-bold px-4 py-1.5 mb-5">
            ⏱️ 예상 소요 시간: 약 {estimate.min}~{estimate.max}분
          </p>
        )}

        <div className="rounded-lg bg-surface border border-border-subtle p-5 mb-6 text-left space-y-2.5 tracking-tight">
          <p className="text-sm text-gray-700">✅ 준비되셨나요? 긴장하지 말고 편안하게 경험을 영어로 이야기해 주세요.</p>
          <p className="text-sm text-gray-700">💬 질문에 답변하면 내용에 따라 추가 질문이 이어질 수 있습니다.</p>
          <p className="text-sm text-gray-700">⌨️ 음성 녹음 또는 텍스트 입력 모두 가능합니다.</p>
          <p className="text-sm text-gray-700">⏱️ 마지막 문항 제출 후 AI 채점까지 1~2분 소요됩니다.</p>
          <p className="text-sm text-gray-700">🌟 최선을 다해 응시해 주세요. 응원합니다!</p>
        </div>

        {/* ── 장치 사전 테스트 ───────────────────────────── */}
        <div className="grid sm:grid-cols-2 gap-4 mb-6 text-left">
          {/* 카메라 */}
          <div className="rounded-lg border border-border-subtle p-4 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-bold text-foreground">📷 카메라 테스트</h2>
              <StatusChip status={camStatus} />
            </div>
            <div className="rounded-md overflow-hidden bg-gray-900 aspect-video relative">
              <video ref={videoRef} autoPlay playsInline muted className="w-full h-full object-cover scale-x-[-1]" />
              {camStatus !== "pass" && (
                <div className="absolute inset-0 flex items-center justify-center px-3">
                  <p className="text-xs text-white/80 text-center">
                    {camStatus === "fail" ? camError : "카메라 확인 중…"}
                  </p>
                </div>
              )}
            </div>
            {camStatus === "fail" && (
              <button onClick={startCameraTest} className="w-full py-2 rounded-md border border-brand text-brand text-sm font-semibold hover:bg-brand-tint transition-colors">
                다시 테스트
              </button>
            )}
          </div>

          {/* 마이크 */}
          <div className="rounded-lg border border-border-subtle p-4 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-bold text-foreground">🎙️ 마이크 테스트</h2>
              <StatusChip status={micStatus} />
            </div>
            <p className="text-xs text-gray-500">
              {micStatus === "pass"
                ? "마이크 입력이 확인되었습니다."
                : micStatus === "fail"
                  ? micError
                  : "소리를 내어 게이지가 움직이는지 확인해주세요. (예: “안녕하세요”)"}
            </p>
            <div className="h-3 rounded-full bg-gray-200 overflow-hidden relative">
              <div
                className={`h-full rounded-full transition-[width] duration-75 ${micStatus === "pass" ? "bg-emerald-500" : "bg-brand"}`}
                style={{ width: `${levelPct}%` }}
              />
              {/* 통과 기준선 */}
              <div className="absolute top-0 bottom-0 w-0.5 bg-gray-400" style={{ left: `${(MIC_PASS_LEVEL / 0.25) * 100}%` }} />
            </div>
            {micStatus === "fail" && (
              <button onClick={startMicTest} className="w-full py-2 rounded-md border border-brand text-brand text-sm font-semibold hover:bg-brand-tint transition-colors">
                다시 테스트
              </button>
            )}
          </div>
        </div>

        {/* ── 화면 녹화 동의 + 전체 화면 공유 ───────────────── */}
        {ENABLE_SCREEN_RECORDING && (
          <div className="rounded-lg border border-border-subtle p-4 mb-6 text-left space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-bold text-foreground">🖥️ 화면 공유 (녹화 동의)</h2>
              <StatusChip status={screenStatus} />
            </div>
            <div className="rounded-md bg-surface border border-border-subtle p-3 text-xs text-gray-600 leading-relaxed">
              공정한 평가를 위해 <strong>면접이 진행되는 동안 지원자의 전체 화면이 녹화</strong>되며,
              녹화본은 채용 담당자의 부정행위 확인 목적에 한해 열람됩니다. 녹화본은 보존 기간 경과 후
              삭제됩니다. 동의하지 않으면 면접을 진행할 수 없습니다.
            </div>
            <label className="flex items-start gap-2 text-xs text-gray-700 cursor-pointer">
              <input
                type="checkbox"
                checked={recordConsent}
                onChange={(e) => setRecordConsent(e.target.checked)}
                className="mt-0.5 accent-[#a50034]"
              />
              위 내용을 확인했으며 면접 중 화면 녹화에 동의합니다.
            </label>
            {screenStatus !== "pass" && (
              <button
                onClick={() => void startScreenShare()}
                disabled={!recordConsent}
                className="w-full py-2.5 rounded-md bg-brand text-white text-sm font-bold hover:bg-brand-hover disabled:bg-gray-300 disabled:text-gray-500 transition-colors"
              >
                전체 화면 공유 시작
              </button>
            )}
            {screenError && <p className="text-xs text-red-600">{screenError}</p>}
            {screenStatus === "pass" && (
              <p className="text-xs text-emerald-700">전체 화면 공유가 확인되었습니다. 면접 종료까지 공유를 유지해주세요.</p>
            )}
          </div>
        )}

        <button
          onClick={handleStart}
          disabled={!allPassed}
          className="w-full py-4 rounded-md bg-brand hover:bg-brand-hover active:bg-brand-active disabled:bg-gray-300 disabled:text-gray-500 disabled:cursor-not-allowed text-lg font-bold text-white transition-colors"
        >
          {allPassed
            ? "면접 시작하기 →"
            : ENABLE_SCREEN_RECORDING
              ? "카메라·마이크 테스트와 화면 공유를 완료하면 시작할 수 있습니다"
              : "카메라·마이크 테스트를 통과하면 시작할 수 있습니다"}
        </button>
        {DEVICE_GATE_BYPASS && !allPassed && (
          <button
            onClick={goNext}
            className="w-full mt-3 py-2.5 rounded-md border border-dashed border-amber-400 bg-amber-50 text-amber-700 text-sm font-semibold hover:bg-amber-100 transition-colors"
          >
            ⚠️ 장치 테스트 건너뛰고 시작 (개발용 — 실서비스에서는 표시되지 않음)
          </button>
        )}
        <p className="text-xs text-gray-400 mt-3">
          {ENABLE_DOC_UPLOAD
            ? "다음 단계에서 지원 서류를 등록하면 면접이 시작됩니다."
            : "시작 버튼을 누르면 바로 면접이 진행됩니다."}
        </p>
      </div>
    </div>
  );
}
