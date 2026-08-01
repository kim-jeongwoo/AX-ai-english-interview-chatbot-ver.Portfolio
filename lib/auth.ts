// 인증 상태 헬퍼 — 토큰은 localStorage에 저장되어 새로고침에도 유지된다.
// 만료(JWT exp) 감지와 401 일괄 처리를 제공해 "새로고침하면 로그아웃"처럼
// 보이던 증상(만료된 토큰으로 API 호출 → 실패)을 명확한 재로그인 흐름으로 바꾼다.

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("authToken");
}

export function getRole(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("userRole");
}

export function clearAuth(): void {
  localStorage.removeItem("authToken");
  localStorage.removeItem("userRole");
  localStorage.removeItem("userId");
}

/** JWT exp 클레임 기준 만료 여부 (파싱 불가 시 만료로 취급하지 않음 — 서버 401이 최종 판단) */
export function isTokenExpired(token: string): boolean {
  try {
    const payload = JSON.parse(atob(token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/")));
    if (typeof payload.exp !== "number") return false;
    return payload.exp * 1000 < Date.now();
  } catch {
    return false;
  }
}

/** Authorization 헤더를 붙여 fetch하고, 401이면 인증을 정리한 뒤 로그인으로 보낸다 */
export async function authFetch(input: string, init: RequestInit = {}): Promise<Response> {
  const token = getToken();
  const headers = new Headers(init.headers);
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const res = await fetch(input, { ...init, headers });
  if (res.status === 401 && typeof window !== "undefined") {
    clearAuth();
    window.location.href = "/?expired=1";
  }
  return res;
}
