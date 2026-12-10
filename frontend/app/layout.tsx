import type { Metadata } from "next";
import type { ReactNode } from "react";
import { SITE_DESCRIPTION, SITE_NAME, siteUrl } from "@/lib/site";

// 全ページ共通の <head> の中身。ページで同じ項目を書くと、ページの値が優先される
export const metadata: Metadata = {
  // サイトの URL。ページで openGraph: { url: "/articles" } のように "/" から書くと、
  // Next.js がこの URL を頭に付けて「https://（サイトの URL）/articles」にする（og:url・og:image で使う）
  metadataBase: siteUrl(),
  // 各ページの title が「記事タイトル | オウンドメディア」になる。ページで title を書かなければ default を使う
  title: {
    template: `%s | ${SITE_NAME}`,
    default: SITE_NAME,
  },
  description: SITE_DESCRIPTION,
  // 検索エンジンに載せない（ステージングは誰でも開けるため）。本番として公開するときに外す
  robots: {
    index: false,
    follow: false,
  },
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="ja">
      <body>{children}</body>
    </html>
  );
}
