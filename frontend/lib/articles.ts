// backend の記事 API（/articles・/articles/{slug}）を呼ぶ関数
// 型は backend の ArticleSummary・ArticleDetail（backend/articles.py）と同じ形にする

// 一覧の 1 件分。本文と説明文は含まない
export type ArticleSummary = {
  slug: string;
  title: string;
  published_at: string; // 例："2026-12-05T09:00:00+09:00"（日本時間付きの ISO 形式）
};

// 詳細。一覧の項目に、説明文と本文を足したもの
export type ArticleDetail = ArticleSummary & {
  description: string;
  body: string; // 空行（\n\n）で段落を分けた、ただの文章
};

// 詳細を取った結果。「記事がない」と「backend につながらない」を区別するため、3 通りに分ける
export type ArticleResult =
  | { status: "found"; article: ArticleDetail }
  | { status: "not-found" }
  | { status: "error" };

function apiBaseUrl(): string {
  return process.env.API_BASE_URL ?? "http://localhost:8000";
}

// 記事の一覧（新しい順）を返す。取得できなかったときは null を返す
export async function getArticles(): Promise<ArticleSummary[] | null> {
  try {
    const res = await fetch(`${apiBaseUrl()}/articles`, { cache: "no-store" });
    if (!res.ok) return null;
    return (await res.json()) as ArticleSummary[];
  } catch {
    return null; // backend が起動していないときなど
  }
}

// 記事を 1 件取る
export async function getArticle(slug: string): Promise<ArticleResult> {
  try {
    // slug に記号が入っていても URL が壊れないように、encodeURIComponent で変換する
    const res = await fetch(`${apiBaseUrl()}/articles/${encodeURIComponent(slug)}`, {
      cache: "no-store",
    });

    // 記事が見つからないときは 404 が返るので、not-found を返す
    if (res.status === 404) return { status: "not-found" };

    // 記事の取得ができた時は、backend の JSON をそのまま返す
    if (res.status === 200) {
      const article = await res.json();
      return { status: "found", article: article as ArticleDetail };
    }

    // それ以外のステータスコードは、backend 側のエラーとみなす
    return { status: "error" };
  } catch {
    return { status: "error" }; // backend が起動していないときなど
  }
}

// "2026-12-05T09:00:00+09:00" → "2026/12/05"
// Vercel のサーバーは UTC で動くので、日本時間（Asia/Tokyo）を指定して日付にする
export function formatDate(isoDateTime: string): string {
  return new Intl.DateTimeFormat("ja-JP", {
    timeZone: "Asia/Tokyo",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).format(new Date(isoDateTime));
}
