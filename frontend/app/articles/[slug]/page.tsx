import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { formatDate, getArticle } from "@/lib/articles";
import { articleMetadata } from "@/lib/metadata";

// リクエストのたびに backend を呼ぶ（ビルド時に結果を固定しない）
export const dynamic = "force-dynamic";

type Props = { params: Promise<{ slug: string }> };

// 記事ごとの <title>・description・OGP。値が記事で変わるので、metadata ではなく generateMetadata で作る
// getArticle() はページ本体でも呼ぶが、Next.js が同じ fetch を 1 回にまとめるので、API は 1 回しか呼ばれない
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params;
  const result = await getArticle(slug);

  // 記事がない・読み込めないときは、layout.tsx の値（サイト名・サイトの説明文）のままにする
  if (result.status !== "found") return {};

  return articleMetadata(result.article);
}

// 記事の詳細ページ（/articles/<slug>）
// Next.js 15 から、params は Promise で渡される（await してから使う）
export default async function ArticlePage({ params }: Props) {
  const { slug } = await params;
  const result = await getArticle(slug);

  // ない slug は、Next.js の 404 ページを出す（ステータスも 404 になる）
  if (result.status === "not-found") notFound();

  if (result.status === "error") {
    return (
      <main>
        <p>記事を読み込めませんでした。</p>
        <Link href="/articles">← 記事一覧へ</Link>
      </main>
    );
  }

  const { article } = result;
  // 本文は空行で段落を分けている。段落ごとに <p> にする
  const paragraphs = article.body.split("\n\n");

  return (
    <main>
      <Link href="/articles">← 記事一覧へ</Link>
      <article>
        <h1>{article.title}</h1>
        <time dateTime={article.published_at}>{formatDate(article.published_at)}</time>
        {paragraphs.map((paragraph, i) => (
          <p key={i}>{paragraph}</p>
        ))}
      </article>
    </main>
  );
}
