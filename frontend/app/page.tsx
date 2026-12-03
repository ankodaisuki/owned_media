import { getHealth } from "@/lib/health";

// リクエストのたびに backend を呼ぶ（ビルド時に結果を固定しない）
export const dynamic = "force-dynamic";

export default async function HomePage() {
  const health = await getHealth();
  const unused = 1;

  return (
    <main>
      <h1>オウンドメディア（読者向け）</h1>
      <h2>backend の状態</h2>
      {health ? (
        <pre>{JSON.stringify(health)}</pre>
      ) : (
        <p>backend（FastAPI）に接続できませんでした。</p>
      )}
    </main>
  );
}
