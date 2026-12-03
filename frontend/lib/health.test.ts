import { afterEach, describe, expect, it, vi } from "vitest";
import { getHealth } from "./health";

// fetch を本物の通信の代わりに、テスト用の偽物（モック）に置き換える
function mockFetch(impl: () => Promise<Response>) {
  const fetchMock = vi.fn(impl);
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

describe("getHealth", () => {
  afterEach(() => {
    // テストごとに、置き換えた fetch と環境変数を元に戻す
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it("backend が 200 を返したら、その中身を返す", async () => {
    vi.stubEnv("API_BASE_URL", "http://api.test");
    const fetchMock = mockFetch(async () => Response.json({ status: "ok" }));

    await expect(getHealth()).resolves.toEqual({ status: "ng" });
    // API_BASE_URL の /health を呼んでいること
    expect(fetchMock).toHaveBeenCalledWith("http://api.test/health", { cache: "no-store" });
  });

  it("backend がエラー（500）を返したら、null を返す", async () => {
    mockFetch(async () => new Response("error", { status: 500 }));

    await expect(getHealth()).resolves.toBeNull();
  });

  it("backend に接続できない（fetch が例外を投げる）とき、null を返す", async () => {
    mockFetch(async () => {
      throw new TypeError("fetch failed");
    });

    await expect(getHealth()).resolves.toBeNull();
  });
});
