// ESLint の設定（ESLint 9 の flat config 形式）
import { defineConfig, globalIgnores } from "eslint/config";
import nextVitals from "eslint-config-next/core-web-vitals";
import nextTs from "eslint-config-next/typescript";

export default defineConfig([
  // ビルドの成果物と、Next.js が自動で作るファイルは検査しない
  globalIgnores([".next/**", "next-env.d.ts"]),
  // Next.js の推奨ルール（表示の速さに関わるルールも含む）
  ...nextVitals,
  // TypeScript 用のルール
  ...nextTs,
]);
