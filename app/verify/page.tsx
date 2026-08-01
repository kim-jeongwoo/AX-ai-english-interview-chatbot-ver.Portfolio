"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "https://ax-api.vocal-fit.com";

// 관리자(채용담당자) 연락처 — .env의 NEXT_PUBLIC_ADMIN_CONTACT_* 로 설정
const ADMIN_EMAIL = process.env.NEXT_PUBLIC_ADMIN_CONTACT_EMAIL || "";
const ADMIN_PHONE = process.env.NEXT_PUBLIC_ADMIN_CONTACT_PHONE || "";

// 연속 인증 실패가 이 횟수에 도달하면 관리자 문의 안내를 노출한다
const FAIL_LIMIT = 5;
const FAIL_COUNT_KEY = "verifyFailCount";

// 개발 확인용 내부 수치(일치 판정 여유값) 표시 여부 — 실서비스 기본 false
const SHOW_VERIFY_DEBUG = process.env.NEXT_PUBLIC_SHOW_VERIFY_DEBUG === "true";

type Step = "capture" | "review" | "verifying" | "success" | "fail";

interface MatchScores {
  resume_vs_id: number;
  id_vs_webcam: number;
}

interface VerifyResult {
  verification_status: "PASS" | "FAIL";
  spoof_detected?: boolean;
  match_scores: MatchScores;
}

// 개발 확인용 수치 막대 — 서버의 match_score(= 1 − 거리/임계값)를 그대로 보여준다.
// 오차율이 아니라 '임계값 대비 여유'이므로, 0%를 넘으면 임계값 통과(높을수록 유사)다.
function ScoreBar({ label, value }: { label: string; value: number }) {
  const pct = Math.round(value * 100);
  const passed = value > 0;
  return (
    <div className="space-y-1">
      <div className="flex justify-between text-sm">
        <span className="text-gray-500">{label}</span>
        <span className={passed ? "text-brand" : "text-red-600"}>
          여유값 {pct}% · {passed ? "임계값 통과" : "임계값 미달"}
        </span>
      </div>
      <div className="h-2 rounded-full bg-gray-200 overflow-hidden">
        <div className={`h-full rounded-full transition-all duration-700 ${passed ? "bg-brand" : "bg-red-500"}`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}

// flag가 켜진 개발/테스트 환경에서만 보이는 수치 블록
function VerifyDebugScores({ scores }: { scores: MatchScores }) {
  if (!SHOW_VERIFY_DEBUG) return null;
  return (
    <div className="rounded-lg bg-surface border border-border-subtle p-5 space-y-3 text-left">
      <p className="text-xs font-bold text-gray-500">일치 판정 여유값 (개발용, 높을수록 유사)</p>
      <ScoreBar label="이력서 사진 ↔ 신분증" value={scores.resume_vs_id} />
      <ScoreBar label="신분증 ↔ 웹캠" value={scores.id_vs_webcam} />
      <p className="text-[11px] text-gray-400 leading-relaxed">
        얼굴 임베딩 거리 기반 내부 값입니다. 임계값 대비 여유가 0%를 넘으면 해당 쌍은 통과이며,
        실제 합/불 판정은 두 쌍의 임계값 비교 결과로 결정됩니다.
      </p>
    </div>
  );
}

export default function VerifyPage() {
  const router = useRouter();
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const streamRef = useRef<MediaStream | null>(null);

  const [step, setStep] = useState<Step>("capture");
  const [webcamBlob, setWebcamBlob] = useState<Blob | null>(null);
  const [webcamPreview, setWebcamPreview] = useState("");
  const [isUploadedPhoto, setIsUploadedPhoto] = useState(false);
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [idCardFile, setIdCardFile] = useState<File | null>(null);
  const [result, setResult] = useState<VerifyResult | null>(null);
  const [errMsg, setErrMsg] = useState("");
  const [camErr, setCamErr] = useState("");
  const [failCount, setFailCount] = useState(0);
  const [contactReason, setContactReason] = useState("");

  const startCamera = useCallback(() => {
    navigator.mediaDevices
      .getUserMedia({ video: { facingMode: "user" }, audio: false })
      .then((stream) => {
        streamRef.current = stream;
        if (videoRef.current) videoRef.current.srcObject = stream;
        setCamErr("");
      })
      .catch(() =>
        setCamErr("카메라 권한이 필요합니다. 브라우저 설정에서 카메라를 허용해주세요.")
      );
  }, []);

  useEffect(() => {
    const token = localStorage.getItem("authToken");
    if (!token) { router.push("/"); return; }
    // 새로고침해도 세션 내 연속 실패 횟수가 유지되도록 sessionStorage에서 복원
    setFailCount(parseInt(sessionStorage.getItem(FAIL_COUNT_KEY) || "0", 10) || 0);
    startCamera();
    return () => streamRef.current?.getTracks().forEach((t) => t.stop());
  }, [router, startCamera]);

  const captureSnapshot = useCallback(() => {
    const video = videoRef.current;
    const canvas = canvasRef.current;
    if (!video || !canvas) return;
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext("2d")?.drawImage(video, 0, 0);
    canvas.toBlob(
      (blob) => {
        if (!blob) return;
        setWebcamBlob(blob);
        setWebcamPreview(URL.createObjectURL(blob));
        streamRef.current?.getTracks().forEach((t) => t.stop());
        setStep("review");
      },
      "image/jpeg",
      0.9
    );
  }, []);

  const handlePhotoUpload = (file: File | undefined) => {
    if (!file) return;
    setWebcamBlob(file);
    setWebcamPreview(URL.createObjectURL(file));
    setIsUploadedPhoto(true);
    streamRef.current?.getTracks().forEach((t) => t.stop());
    setStep("review");
  };

  const retake = () => {
    setWebcamBlob(null);
    setWebcamPreview("");
    setIsUploadedPhoto(false);
    setStep("capture");
    startCamera();
  };

  const reset = () => {
    setResult(null);
    setErrMsg("");
    setResumeFile(null);
    setIdCardFile(null);
    retake();
  };

  const handleSubmit = async () => {
    if (!webcamBlob || !resumeFile || !idCardFile) {
      setErrMsg("웹캠 사진, 이력서 증명사진, 신분증을 모두 준비해주세요.");
      return;
    }
    const token = localStorage.getItem("authToken");
    if (!token) { router.push("/"); return; }

    setStep("verifying");
    setErrMsg("");

    const formData = new FormData();
    formData.append("img_webcam", webcamBlob, "webcam.jpg");
    formData.append("img_resume", resumeFile, resumeFile.name);
    formData.append("img_id_card", idCardFile, idCardFile.name);

    try {
      const res = await fetch(`${API_BASE}/api/vision/verify`, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
        body: formData,
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "인증 요청에 실패했습니다.");
      }
      const data: VerifyResult = await res.json();
      setResult(data);
      if (data.verification_status === "PASS") {
        sessionStorage.removeItem(FAIL_COUNT_KEY);
        setFailCount(0);
        setStep("success");
      } else {
        const next = failCount + 1;
        sessionStorage.setItem(FAIL_COUNT_KEY, String(next));
        setFailCount(next);
        setStep("fail");
      }
    } catch (e: unknown) {
      setErrMsg(e instanceof Error ? e.message : "서버에 연결할 수 없습니다.");
      setStep("review");
    }
  };

  // ── Capture ────────────────────────────────────────────────
  if (step === "capture") {
    return (
      <div className="min-h-screen flex items-center justify-center bg-surface px-4">
        <div className="w-full max-w-lg space-y-6">
          <div className="text-center">
            <h1 className="text-3xl font-black text-foreground mb-1">본인 인증</h1>
            <p className="text-gray-500 text-sm">면접 시작 전 신원 확인이 필요합니다.</p>
          </div>

          <div className="rounded-lg overflow-hidden border border-border-subtle bg-white aspect-video relative">
            {camErr ? (
              <div className="absolute inset-0 flex items-center justify-center text-center px-6">
                <p className="text-red-600 text-sm">{camErr}</p>
              </div>
            ) : (
              <video ref={videoRef} autoPlay playsInline muted className="w-full h-full object-cover scale-x-[-1]" />
            )}
          </div>
          <canvas ref={canvasRef} className="hidden" />

          <div className="rounded-lg bg-white border border-border-subtle p-4 text-sm text-gray-500 space-y-1">
            <p>📷 <strong className="text-gray-700">Step 1</strong> — 정면을 바라보고 사진을 찍어주세요.</p>
            <p>📄 <strong className="text-gray-700">Step 2</strong> — 이력서 증명사진과 신분증을 업로드합니다.</p>
            <p>✅ <strong className="text-gray-700">Step 3</strong> — AI가 동일인 여부를 확인합니다.</p>
          </div>

          <button
            onClick={captureSnapshot}
            disabled={!!camErr}
            className="w-full py-4 rounded-md bg-brand hover:bg-brand-hover disabled:bg-gray-300 disabled:text-gray-500 text-white font-bold text-lg transition-colors"
          >
            사진 찍기 📸
          </button>

          <label className="block w-full text-center py-3 rounded-md border border-dashed border-gray-300 hover:border-brand text-gray-500 hover:text-brand font-medium cursor-pointer transition-colors">
            카메라 대신 사진 업로드하기
            <input
              type="file"
              accept=".jpg,.jpeg,.png,.webp"
              className="hidden"
              onChange={(e) => handlePhotoUpload(e.target.files?.[0])}
            />
          </label>
        </div>
      </div>
    );
  }

  // ── Review / Upload ─────────────────────────────────────────
  if (step === "review") {
    return (
      <div className="min-h-screen flex items-center justify-center bg-surface px-4 py-8">
        <div className="w-full max-w-lg space-y-5">
          <div className="text-center">
            <h1 className="text-3xl font-black text-foreground mb-1">서류 업로드</h1>
            <p className="text-gray-500 text-sm">아래 서류를 업로드하면 본인 인증이 시작됩니다.</p>
          </div>

          {/* 웹캠 미리보기 */}
          <div className="space-y-1">
            <label className="text-xs text-gray-400 uppercase tracking-wide">촬영된 사진</label>
            <div className="rounded-lg overflow-hidden border border-border-subtle bg-white aspect-video">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={webcamPreview}
                alt="webcam"
                className={`w-full h-full object-cover ${isUploadedPhoto ? "" : "scale-x-[-1]"}`}
              />
            </div>
            <button onClick={retake} className="text-xs text-brand hover:text-brand-hover underline">
              다시 찍기
            </button>
          </div>

          {/* 이력서 증명사진 */}
          <div className="space-y-1">
            <label className="text-xs text-gray-400 uppercase tracking-wide">이력서 증명사진</label>
            <label className="flex items-center gap-3 cursor-pointer rounded-md border border-dashed border-gray-300 hover:border-brand bg-white p-4 transition-colors">
              <span className="text-2xl">🖼️</span>
              <div className="flex-1 min-w-0">
                {resumeFile ? (
                  <p className="text-sm text-brand truncate">{resumeFile.name}</p>
                ) : (
                  <p className="text-sm text-gray-500">파일을 선택하세요 (jpg, png, webp)</p>
                )}
              </div>
              <input
                type="file"
                accept=".jpg,.jpeg,.png,.webp"
                className="hidden"
                onChange={(e) => setResumeFile(e.target.files?.[0] ?? null)}
              />
            </label>
          </div>

          {/* 신분증 */}
          <div className="space-y-1">
            <label className="text-xs text-gray-400 uppercase tracking-wide">신분증 사진</label>
            <label className="flex items-center gap-3 cursor-pointer rounded-md border border-dashed border-gray-300 hover:border-brand bg-white p-4 transition-colors">
              <span className="text-2xl">🪪</span>
              <div className="flex-1 min-w-0">
                {idCardFile ? (
                  <p className="text-sm text-brand truncate">{idCardFile.name}</p>
                ) : (
                  <p className="text-sm text-gray-500">파일을 선택하세요 (jpg, png, webp)</p>
                )}
              </div>
              <input
                type="file"
                accept=".jpg,.jpeg,.png,.webp"
                className="hidden"
                onChange={(e) => setIdCardFile(e.target.files?.[0] ?? null)}
              />
            </label>
          </div>

          {errMsg && (
            <div className="rounded-md bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
              {errMsg}
            </div>
          )}

          <button
            onClick={handleSubmit}
            disabled={!webcamBlob || !resumeFile || !idCardFile}
            className="w-full py-4 rounded-md bg-brand hover:bg-brand-hover disabled:bg-gray-300 disabled:text-gray-500 text-white font-bold text-lg transition-colors"
          >
            인증 시작하기 →
          </button>
          <p className="text-center text-xs text-gray-400">
            AI 분석에 30~60초 소요됩니다. 완료 시 자동으로 다음 화면으로 이동합니다.
          </p>
        </div>
      </div>
    );
  }

  // ── Verifying ───────────────────────────────────────────────
  if (step === "verifying") {
    return (
      <div className="min-h-screen flex items-center justify-center bg-surface">
        <div className="text-center space-y-6 px-4">
          <div className="w-20 h-20 mx-auto rounded-full border-4 border-brand border-t-transparent animate-spin" />
          <div>
            <h2 className="text-2xl font-bold text-foreground mb-2">본인 인증 중</h2>
            <p className="text-gray-500 text-sm">AI가 사진을 분석하고 있습니다.</p>
            <p className="text-gray-400 text-xs mt-1">약 30~60초 소요됩니다. 페이지를 닫지 마세요.</p>
          </div>
        </div>
      </div>
    );
  }

  // ── Success ─────────────────────────────────────────────────
  if (step === "success" && result) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-surface px-4">
        <div className="w-full max-w-md rounded-lg border border-border-subtle bg-white p-10 text-center space-y-6">
          <div className="text-6xl">✅</div>
          <div>
            <h1 className="text-3xl font-black text-foreground mb-1">인증 완료</h1>
            <p className="text-brand text-sm">본인 확인이 성공적으로 완료되었습니다.</p>
          </div>

          <VerifyDebugScores scores={result.match_scores} />

          <button
            onClick={() => router.push("/ready")}
            className="w-full py-4 rounded-md bg-brand hover:bg-brand-hover text-white font-bold text-lg transition-colors"
          >
            면접 준비하기 →
          </button>
        </div>
      </div>
    );
  }

  // ── Fail ────────────────────────────────────────────────────
  if (step === "fail" && result) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-surface px-4">
        <div className="w-full max-w-md rounded-lg border border-red-200 bg-white p-10 text-center space-y-6">
          <div className="text-6xl">❌</div>
          <div>
            <h1 className="text-3xl font-black text-foreground mb-1">인증 실패</h1>
            <p className="text-gray-500 text-sm">
              {result.spoof_detected
                ? "실물 촬영이 아닌 것으로 판단되었습니다. 화면이나 인쇄물이 아닌, 실시간 웹캠으로 다시 촬영해주세요."
                : "사진이 일치하지 않습니다. 선명한 정면 사진으로 다시 시도해주세요."}
            </p>
          </div>

          <VerifyDebugScores scores={result.match_scores} />

          <div className="rounded-md bg-amber-50 border border-amber-200 p-3 text-xs text-amber-700 text-left space-y-1">
            <p>• 정면을 바라보는 선명한 사진을 사용해주세요.</p>
            <p>• 조명이 어둡거나 얼굴이 가려진 경우 실패할 수 있습니다.</p>
            <p>• 문제가 지속되면 담당자에게 문의하세요.</p>
          </div>

          {failCount >= FAIL_LIMIT && (
            <div className="rounded-lg bg-brand-tint border border-border-subtle p-5 text-left space-y-4">
              <div>
                <h2 className="text-base font-bold text-foreground mb-1">관리자에게 문의하기</h2>
                <p className="text-xs text-text-secondary leading-relaxed">
                  인증에 {failCount}회 연속 실패했습니다. 신분증 사진이 오래되어 현재 모습과 다른 경우 등
                  본인 확인이 어려운 사정이 있다면 채용담당자에게 문의해주세요.
                </p>
              </div>

              <div className="rounded-md bg-white border border-border-subtle p-3 text-sm space-y-1">
                {ADMIN_EMAIL && (
                  <p className="text-gray-700">
                    ✉️ 이메일 — <span className="text-brand font-medium">{ADMIN_EMAIL}</span>
                  </p>
                )}
                {ADMIN_PHONE && (
                  <p className="text-gray-700">
                    ☎️ 연락처 — <span className="text-brand font-medium">{ADMIN_PHONE}</span>
                  </p>
                )}
                {!ADMIN_EMAIL && !ADMIN_PHONE && (
                  <p className="text-gray-500">채용 공고에 안내된 담당자 연락처로 문의해주세요.</p>
                )}
              </div>

              <div className="space-y-1">
                <label className="text-xs text-gray-400 uppercase tracking-wide">문의 사유</label>
                <textarea
                  value={contactReason}
                  onChange={(e) => setContactReason(e.target.value)}
                  rows={3}
                  placeholder="예: 신분증 사진이 오래되어 현재 모습과 차이가 있습니다."
                  className="w-full rounded-md border border-border-subtle bg-white p-3 text-sm text-foreground placeholder:text-gray-400 focus:outline-none focus:border-brand resize-none"
                />
              </div>

              {ADMIN_EMAIL && (
                <a
                  href={`mailto:${ADMIN_EMAIL}?subject=${encodeURIComponent("[AX 영어 면접] 본인인증 실패 문의")}&body=${encodeURIComponent(`문의 사유:\n${contactReason}\n\n(본인인증 ${failCount}회 연속 실패 후 접수된 문의입니다.)`)}`}
                  className="block w-full py-3 rounded-md bg-brand hover:bg-brand-hover text-white font-bold text-center transition-colors"
                >
                  이메일로 문의 보내기 ✉️
                </a>
              )}
            </div>
          )}

          <button
            onClick={reset}
            className="w-full py-4 rounded-md bg-gray-700 hover:bg-gray-600 text-white font-bold text-lg transition-colors"
          >
            다시 시도하기{failCount > 0 && failCount < FAIL_LIMIT ? ` (${failCount}/${FAIL_LIMIT}회 실패)` : ""}
          </button>
        </div>
      </div>
    );
  }

  return null;
}
