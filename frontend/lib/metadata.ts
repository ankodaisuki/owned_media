import type { Metadata } from "next";
import type { ArticleDetail } from "./articles";
import { baseOpenGraph } from "./site";

// 記事の詳細ページの <title>・description・OGP を作る（app/articles/[slug]/page.tsx の generateMetadata から呼ぶ）
// title は layout.tsx の template で「記事タイトル | オウンドメディア」になる。og:title・og:description は、
// 書かなければ Next.js が title・description と同じ値を入れる。og:image は baseOpenGraph に入っている
export function articleMetadata(article: ArticleDetail): Metadata {
  return {
    title: article.title,
    description: article.description,
    openGraph: {
      ...baseOpenGraph,
      url: `/articles/${article.slug}`,
      type: "article",
      publishedTime: article.published_at,
    },
  };
}
