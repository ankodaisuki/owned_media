import { describe, expect, it } from "vitest";
import { articleMetadata } from "./metadata";

const article = {
  slug: "what-is-generative-ai",
  title: "生成 AI とは？ 3 分でわかる基本",
  published_at: "2026-12-01T09:00:00+09:00",
  description: "生成 AI の基本を短く説明します。",
  body: "1 段落目。\n\n2 段落目。",
};

describe("articleMetadata", () => {
  it("title は記事のタイトル（「| オウンドメディア」は layout.tsx の template が付ける）", () => {
    expect(articleMetadata(article).title).toBe("生成 AI とは？ 3 分でわかる基本");
  });

  it("description は記事の説明文", () => {
    expect(articleMetadata(article).description).toBe("生成 AI の基本を短く説明します。");
  });

  it("OGP は、記事の URL・記事の種類・公開日時と、サイト共通の項目を持つ", () => {
    expect(articleMetadata(article).openGraph).toMatchObject({
      url: "/articles/what-is-generative-ai",
      type: "article",
      publishedTime: "2026-12-01T09:00:00+09:00",
      // サイト共通の項目（baseOpenGraph）。ページで openGraph を書くと layout の値は消えるので、ここでも要る
      siteName: "オウンドメディア",
      locale: "ja_JP",
      images: { url: "/og-image.png" },
    });
  });
});
