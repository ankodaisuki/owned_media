import type { Metadata } from "next";
import Link from "next/link";
import { getHealth } from "@/lib/health";
import { baseOpenGraph } from "@/lib/site";

// リクエストのたびに backend を呼ぶ（ビルド時に結果を固定しない）
export const dynamic = "force-dynamic";

// title と description は layout.tsx の default（サイト名・サイトの説明文）を使う
export const metadata: Metadata = {
  openGraph: { ...baseOpenGraph, url: "/" },
};

export default async function HomePage() {
  const health = await getHealth();

  return (
    <main>
      <h1>オウンドメディア（読者向け）</h1>
      <Link href="/articles">記事一覧へ</Link>
      <h2>backend の状態</h2>
      {health ? (
        <pre>{JSON.stringify(health)}</pre>
      ) : (
        <p>backend（FastAPI）に接続できませんでした。</p>
      )}
    </main>
  );
}
