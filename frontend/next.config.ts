// frontend/next.config.ts
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  reactStrictMode: true,
  // Matikan React Compiler untuk React 18
  experimental: {
    reactCompiler: false,
  },
};

export default nextConfig;