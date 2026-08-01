import type { NextConfig } from "next";

// 개발 서버 접속을 허용할 오리진 — 쉼표 구분 env로 추가 가능 (기본값은 기존 서버 IP)
const devOrigins = (process.env.ALLOWED_DEV_ORIGINS || "<SERVER_IP_1>,<SERVER_IP_2>")
  .split(",")
  .map((s) => s.trim())
  .filter(Boolean);

const nextConfig: NextConfig = {
  allowedDevOrigins: devOrigins,
  output: "standalone",
  // API_PROXY_TARGET이 설정되면 /api·/health를 백엔드로 프록시한다.
  // 브라우저는 프론트 오리진만 사용하므로 CORS·백엔드 포트 방화벽 이슈가 사라진다.
  // (테스트/개발용 — 미설정 시 rewrites 없음, 기존 동작 그대로)
  async rewrites() {
    const target = process.env.API_PROXY_TARGET;
    if (!target) return [];
    return [
      { source: "/api/:path*", destination: `${target}/api/:path*` },
      { source: "/health", destination: `${target}/health` },
    ];
  },
};

export default nextConfig;
