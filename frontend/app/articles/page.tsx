import type { Metadata } from "next";
import Link from "next/link";
import { formatDate, getArticles } from "@/lib/articles";
import { baseOpenGraph } from "@/lib/site";

// リクエストのたびに backend を呼ぶ（ビルド時に結果を固定しない）
export const dynamic = "force-dynamic";

// <title> は「記事一覧 | オウンドメディア」になる。description は layout.tsx の default（サイトの説明文）を使う
export const metadata: Metadata = {
  title: "記事一覧",
  openGraph: { ...baseOpenGraph, url: "/articles" },
};

// 記事の一覧ページ（/articles）。タイトルと公開日だけを、新しい順に並べる
export default async function ArticlesPage() {
  const articles = await getArticles();

  return (
    <main>
      <h1>記事一覧</h1>
      {articles === null ? (
        <p>記事を読み込めませんでした。</p>
      ) : articles.length === 0 ? (
        <p>記事はまだありません。</p>
      ) : (
        <ul>
          {articles.map((article) => (
            <li key={article.slug}>
              <Link href={`/articles/${article.slug}`}>{article.title}</Link>{" "}
              <time dateTime={article.published_at}>{formatDate(article.published_at)}</time>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
