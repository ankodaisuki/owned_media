# CI/CD

## CI（GitHub Actions）

PR を作ったとき・PR に push したときと、main にマージされたときに、`.github/workflows/ci.yml` が動く。

### 検査の一覧

| 対象 | 検査 | ツール | 手元での実行 | 導入した PR |
|---|---|---|---|---|
| frontend | lint（警告も 1 つで失敗） | ESLint（`eslint-config-next`） | `docker compose run --rm --no-deps web npm run lint` | [#5](https://github.com/ankodaisuki/owned_media/pull/5) |
| frontend | 型チェック | TypeScript（`tsc --noEmit`） | `docker compose run --rm --no-deps web npm run typecheck` | [#6](https://github.com/ankodaisuki/owned_media/pull/6) |
| frontend | テスト | Vitest | `docker compose run --rm --no-deps web npm test` | [#7](https://github.com/ankodaisuki/owned_media/pull/7) |
| frontend | 依存パッケージの脆弱性（`high` 以上で失敗） | `npm audit` | `docker compose run --rm --no-deps web npm audit --audit-level=high` | [#8](https://github.com/ankodaisuki/owned_media/pull/8) |

手元での実行は、コンテナの中で動かす（Node.js のバージョンを CI・Vercel と揃えるため）。`package.json` を変えたあとは、先に `docker compose build web` でイメージを作り直す。

CI では、lint・型チェック・テストを `frontend` ジョブで、脆弱性チェックを `frontend (audit)` ジョブで、並列に動かしている。脆弱性チェックは外部の脆弱性データベースと照らし合わせるので、コードを変えていなくても、新しい脆弱性が公開された日から落ちることがある。ジョブを分けておくと、PR のチェック欄の名前だけで、コードの問題かパッケージの問題かがわかる。

### 導入するときの確かめ方

検査を 1 つ足すたびに、次の 3 つを確かめてから main にマージしている。結果は各 PR の本文に、GitHub Actions の実行結果へのリンク付きで残している。

1. 問題のないコードで CI が通る
2. わざと問題のあるコードを入れると、CI が失敗する
3. 2 を revert すると、CI がまた通る

2 を確かめるのは、検査が本当に動いているかを見るため。CI が通るだけでは、検査が空振りしているのか、問題がないのかを区別できない。

## CD（ステージングへのデプロイ）

Vercel と GitHub の連携でデプロイしている。GitHub Actions ではデプロイしない（理由は [ADR 001](decisions/001-deploy-target-and-db.md)）。

| いつ | 何が起きるか |
|---|---|
| PR を作ったとき・PR に push したとき | プレビュー環境にデプロイされ、PR のチェック欄に Vercel の結果が出る |
| main にマージしたとき | ステージングにデプロイされる |

Vercel の「Production」環境を、ステージングとして使っている。本番環境はまだない。

Vercel は CI の結果を待たずにデプロイする。Vercel のビルド（`next build`）は型チェックをするが、lint とテストはしない。そのため、lint やテストで CI が落ちた PR でも、プレビューにはデプロイされる。

| 問題の種類 | CI | Vercel のビルド |
|---|---|---|
| lint の違反 | 落ちる | 通る |
| 型エラー | 落ちる | 落ちる |
| テストの失敗 | 落ちる | 通る |

### Vercel のプロジェクト

1 つのリポジトリから、3 つの Vercel プロジェクトにデプロイしている。各プロジェクトは Root Directory で、自分のフォルダだけを見る。

| アプリ | Vercel のプロジェクト | Root Directory | ステージングの URL |
|---|---|---|---|
| 読者向けサイト | `owned-media-web` | `frontend/` | <https://owned-media-web.vercel.app> |
| 管理画面 | `owned-media-admin` | `admin/` | <https://owned-media-admin.vercel.app> |
| API | `owned-media-api` | `backend/` | <https://owned-media-api.vercel.app/health> |

### 環境変数

値は Vercel の画面で設定している。リポジトリには書かない。

| 変数名 | 設定しているプロジェクト | 用途 |
|---|---|---|
| `API_BASE_URL` | `owned-media-web`、`owned-media-admin` | API の URL。サーバー側から API を呼ぶときに使う |
| `FRONTEND_ORIGINS` | `owned-media-api` | API を呼んでよいサイトの URL（CORS） |

どちらも Production と Preview の両方に設定している。

### ランタイムのバージョン

Root Directory の外にあるファイルは、Vercel からは見えない。そのため、リポジトリのルートの `.nvmrc` と `.python-version` は、Vercel では使われない。

| ランタイム | どこで指定しているか | 備考 |
|---|---|---|
| Node.js | 各プロジェクトの設定（Node.js Version：`22.x`） | 画面ではメジャーバージョンまでしか選べない |
| Python | `backend/.python-version`（`3.12`） | ビルドログに `Using Python 3.12 from backend/.python-version` と出る |

### 変更のないアプリのビルドを飛ばす

何も設定しないと、どのフォルダを変えても 3 つのプロジェクトすべてがビルドされる。そこで 3 つのプロジェクトの Ignored Build Step に、次のコマンドを設定している。

```bash
if git diff --quiet "$VERCEL_GIT_PREVIOUS_SHA" HEAD -- .; then exit 0; else exit 1; fi
```

- `$VERCEL_GIT_PREVIOUS_SHA` は、そのブランチで最後にデプロイが成功したコミット
- そこから Root Directory（`.`）の中に差分がなければ、ビルドを飛ばす（終了コード 0）
- 差分があれば、ビルドする（終了コード 1）
- 比べる相手がないとき（ブランチの最初のデプロイや、force push で消えたコミットと比べるときなど）は `git diff` がエラー（終了コード 128）になる。Vercel は 0 と 1 以外をデプロイの失敗として扱うので、`if` で 1 に置き換えて、ビルドするようにしている

### 誰が見られるか

| 環境 | 見られる人 |
|---|---|
| ステージング（上の表の URL） | 誰でも |
| プレビュー（PR ごとの URL） | Vercel のチームのメンバーだけ（Vercel の Deployment Protection） |
