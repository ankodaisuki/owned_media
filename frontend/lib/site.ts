// サイト全体で使う値。サイト名と説明文は仮（決まったらここだけ直す）

export const SITE_NAME = "オウンドメディア";

export const SITE_DESCRIPTION =
  "AI の基本から仕事での使い方まで、わかりやすく紹介するオウンドメディアです。";

// サイトの URL（og:url などを https:// から始まる URL にするときの土台。layout.tsx の metadataBase）
// Vercel が自動で用意する環境変数から作る（Vercel の画面で設定する必要はない）。
// Next.js が og:image に使う決め方と同じにしている
export function siteUrl(): URL {
  // ステージング（Vercel の Production）：本番のドメイン（独自ドメインを付けたら、それになる）
  if (process.env.VERCEL_ENV === "production" && process.env.VERCEL_PROJECT_PRODUCTION_URL) {
    return new URL(`https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}`);
  }
  // プレビュー：そのブランチのプレビューの URL
  const previewHost = process.env.VERCEL_BRANCH_URL ?? process.env.VERCEL_URL;
  if (process.env.VERCEL_ENV === "preview" && previewHost) {
    return new URL(`https://${previewHost}`);
  }
  // 手元（docker compose）
  return new URL("http://localhost:3000");
}

// 各ページの OGP（openGraph）の共通部分
// ページで openGraph を書くと、layout.tsx の openGraph は丸ごと置き換わる（項目ごとに足し合わせない）。
// そのため、各ページでこれを広げて（...baseOpenGraph）、ページごとの項目を足す
export const baseOpenGraph = {
  siteName: SITE_NAME,
  locale: "ja_JP",
  type: "website",
  // SNS に URL を貼ったときに出る画像（public/og-image.png）。仮の画像なので、公開する前に自前の画像に差し替える。
  // X（Twitter）用の画像も、Next.js がここからコピーする
  images: { url: "/og-image.png", width: 1200, height: 630 },
} as const;
