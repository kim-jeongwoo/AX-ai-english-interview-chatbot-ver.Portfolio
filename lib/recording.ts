// 화면 녹화 싱글턴 — 환영 페이지에서 동의+공유 시작 후, 클라이언트 라우팅으로
// 면접 페이지로 넘어가도 같은 JS 컨텍스트에서 스트림/레코더가 유지된다.
// (전체 새로고침 시에는 스트림이 끊기므로 면접 페이지에서 상태를 확인해야 한다)
//
// 개인정보 주의: 녹화는 명시적 동의 + 전체 화면(모니터) 공유 확인 후에만 시작된다.
// 실서비스 전 개인정보 처리 방침 검토 필요 — docs/PHASE6_CHEATING_RECORDING.md 참고.

let stream: MediaStream | null = null;
let recorder: MediaRecorder | null = null;
let chunks: Blob[] = [];
let onEndedCallback: (() => void) | null = null;

export function isScreenSharing(): boolean {
  return !!stream && stream.getVideoTracks().some((t) => t.readyState === "live");
}

/** 전체 화면(모니터) 공유를 요청한다. 창/탭만 공유하면 "not_monitor"를 반환한다. */
export async function requestScreenShare(): Promise<"ok" | "not_monitor" | "denied"> {
  try {
    const s = await navigator.mediaDevices.getDisplayMedia({
      video: { displaySurface: "monitor", frameRate: 5 },
      audio: false,
    });
    const track = s.getVideoTracks()[0];
    const surface = (track.getSettings() as MediaTrackSettings & { displaySurface?: string }).displaySurface;
    if (surface && surface !== "monitor") {
      s.getTracks().forEach((t) => t.stop());
      return "not_monitor";
    }
    stream = s;
    track.addEventListener("ended", () => {
      onEndedCallback?.();
    });
    return "ok";
  } catch {
    return "denied";
  }
}

/** 공유 중단(면접 중 치팅 이벤트 기록용) 콜백 등록 */
export function setOnShareEnded(cb: (() => void) | null) {
  onEndedCallback = cb;
}

/** 저용량 webm 녹화 시작 (해상도/비트레이트 축소) */
export function startRecording(): boolean {
  if (!stream || recorder) return !!recorder;
  try {
    chunks = [];
    recorder = new MediaRecorder(stream, {
      mimeType: MediaRecorder.isTypeSupported("video/webm;codecs=vp9") ? "video/webm;codecs=vp9" : "video/webm",
      videoBitsPerSecond: 400_000, // 용량 절약: ~0.4Mbps
    });
    recorder.ondataavailable = (e) => {
      if (e.data.size > 0) chunks.push(e.data);
    };
    recorder.start(2000);
    return true;
  } catch {
    recorder = null;
    return false;
  }
}

/** 녹화 종료 + 결과 blob 반환 + 스트림 정리 */
export async function stopRecording(): Promise<Blob | null> {
  const rec = recorder;
  if (!rec) {
    stream?.getTracks().forEach((t) => t.stop());
    stream = null;
    return null;
  }
  const blob = await new Promise<Blob | null>((resolve) => {
    rec.onstop = () => resolve(chunks.length ? new Blob(chunks, { type: "video/webm" }) : null);
    try {
      rec.stop();
    } catch {
      resolve(null);
    }
  });
  recorder = null;
  chunks = [];
  stream?.getTracks().forEach((t) => t.stop());
  stream = null;
  onEndedCallback = null;
  return blob;
}
