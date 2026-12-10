import { afterEach, describe, expect, it, vi } from "vitest";
import { siteUrl } from "./site";

// Vercel が用意する環境変数を、テストごとに決める（手元の値に左右されないよう、使わないものは空にする）
function stubVercelEnv(env: {
  VERCEL_ENV?: string;
  VERCEL_PROJECT_PRODUCTION_URL?: string;
  VERCEL_BRANCH_URL?: string;
  VERCEL_URL?: string;
}) {
  vi.stubEnv("VERCEL_ENV", env.VERCEL_ENV ?? "");
  vi.stubEnv("VERCEL_PROJECT_PRODUCTION_URL", env.VERCEL_PROJECT_PRODUCTION_URL ?? "");
  vi.stubEnv("VERCEL_BRANCH_URL", env.VERCEL_BRANCH_URL ?? "");
  vi.stubEnv("VERCEL_URL", env.VERCEL_URL ?? "");
}

describe("siteUrl", () => {
  afterEach(() => {
    vi.unstubAllEnvs();
  });

  it("Vercel の Production（ステージング）では、本番のドメイン", () => {
    stubVercelEnv({
      VERCEL_ENV: "production",
      VERCEL_PROJECT_PRODUCTION_URL: "owned-media-web.vercel.app",
      VERCEL_URL: "owned-media-web-abc123.vercel.app",
    });

    expect(siteUrl().href).toBe("https://owned-media-web.vercel.app/");
  });

  it("Vercel のプレビューでは、ブランチのプレビューの URL", () => {
    stubVercelEnv({
      VERCEL_ENV: "preview",
      VERCEL_PROJECT_PRODUCTION_URL: "owned-media-web.vercel.app",
      VERCEL_BRANCH_URL: "owned-media-web-git-feat-x.vercel.app",
      VERCEL_URL: "owned-media-web-abc123.vercel.app",
    });

    expect(siteUrl().href).toBe("https://owned-media-web-git-feat-x.vercel.app/");
  });

  it("Vercel の外（手元）では、localhost:3000", () => {
    stubVercelEnv({});

    expect(siteUrl().href).toBe("http://localhost:3000/");
  });
});
