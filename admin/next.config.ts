import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // AGENTS.md（AI のコーディングツール向けの説明）を作らせない。理由は docs/decisions/003-dependency-lock-and-dependabot.md の追記
  agentRules: false,
  experimental: {
    agentUpgrade: false,
  },
};

export default nextConfig;
