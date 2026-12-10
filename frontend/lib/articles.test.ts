import { afterEach, describe, expect, it, vi } from "vitest";
import { formatDate, getArticle, getArticles } from "./articles";

// fetch を本物の通信の代わりに、テスト用の偽物（モック）に置き換える（health.test.ts と同じ）
function mockFetch(impl: () => Promise<Response>) {
  const fetchMock = vi.fn(impl);
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

const summary = {
  slug: "what-is-generative-ai",
  title: "生成 AI とは？ 3 分でわかる基本",
  published_at: "2026-12-01T09:00:00+09:00",
};

const detail = {
  ...summary,
  description: "生成 AI の基本を短く説明します。",
  body: "1 段落目。\n\n2 段落目。",
};

afterEach(() => {
  // テストごとに、置き換えた fetch と環境変数を元に戻す
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
});

describe("getArticles", () => {
  it("backend が 200 を返したら、記事の配列を返す", async () => {
    vi.stubEnv("API_BASE_URL", "http://api.test");
    const fetchMock = mockFetch(async () => Response.json([summary]));

    await expect(getArticles()).resolves.toEqual([summary]);
    // API_BASE_URL の /articles を呼んでいること
    expect(fetchMock).toHaveBeenCalledWith("http://api.test/articles", { cache: "no-store" });
  });

  it("記事が 0 件なら、空の配列を返す（null と区別する）", async () => {
    mockFetch(async () => Response.json([]));

    await expect(getArticles()).resolves.toEqual([]);
  });

  it("backend がエラー（500）を返したら、null を返す", async () => {
    mockFetch(async () => new Response("error", { status: 500 }));

    await expect(getArticles()).resolves.toBeNull();
  });

  it("backend に接続できない（fetch が例外を投げる）とき、null を返す", async () => {
    mockFetch(async () => {
      throw new TypeError("fetch failed");
    });

    await expect(getArticles()).resolves.toBeNull();
  });
});

describe("getArticle", () => {
  it("backend が 200 を返したら、found と記事を返す", async () => {
    vi.stubEnv("API_BASE_URL", "http://api.test");
    const fetchMock = mockFetch(async () => Response.json(detail));

    await expect(getArticle("what-is-generative-ai")).resolves.toEqual({
      status: "found",
      article: detail,
    });
    expect(fetchMock).toHaveBeenCalledWith("http://api.test/articles/what-is-generative-ai", {
      cache: "no-store",
    });
  });

  it("backend が 404 を返したら、not-found を返す", async () => {
    mockFetch(async () => Response.json({ detail: "記事が見つかりません" }, { status: 404 }));

    await expect(getArticle("no-such-article")).resolves.toEqual({ status: "not-found" });
  });

  it("backend がエラー（500）を返したら、error を返す（not-found にしない）", async () => {
    mockFetch(async () => new Response("error", { status: 500 }));

    await expect(getArticle("what-is-generative-ai")).resolves.toEqual({ status: "error" });
  });

  it("backend に接続できない（fetch が例外を投げる）とき、error を返す", async () => {
    mockFetch(async () => {
      throw new TypeError("fetch failed");
    });

    await expect(getArticle("what-is-generative-ai")).resolves.toEqual({ status: "error" });
  });

  it("slug の記号は URL 用に変換してから呼ぶ", async () => {
    vi.stubEnv("API_BASE_URL", "http://api.test");
    const fetchMock = mockFetch(async () => Response.json(detail));

    await getArticle("a/b?c");
    expect(fetchMock).toHaveBeenCalledWith("http://api.test/articles/a%2Fb%3Fc", {
      cache: "no-store",
    });
  });
});

describe("formatDate", () => {
  it("日本時間の日付にする", () => {
    expect(formatDate("2026-12-05T09:00:00+09:00")).toBe("2026/12/05");
  });

  it("UTC で前の日になる時刻でも、日本時間の日付にする", () => {
    // 日本時間 12/5 の 0:30 は、UTC では 12/4 の 15:30
    expect(formatDate("2026-12-05T00:30:00+09:00")).toBe("2026/12/05");
  });
});
