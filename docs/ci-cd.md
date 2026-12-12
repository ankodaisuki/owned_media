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
| admin | lint・型チェック・テスト・脆弱性（frontend と同じ） | frontend と同じ | `docker compose run --rm --no-deps admin sh -c "npm run lint && npm run typecheck && npm test && npm audit --audit-level=high"` | [#10](https://github.com/ankodaisuki/owned_media/pull/10) |
| backend | lint | ruff（ルールは `backend/ruff.toml`） | `docker compose run --rm --no-deps api ruff check .` | [#11](https://github.com/ankodaisuki/owned_media/pull/11) |
| backend | 型チェック（`strict`） | mypy（設定は `backend/mypy.ini`） | `docker compose run --rm --no-deps api mypy .` | [#12](https://github.com/ankodaisuki/owned_media/pull/12) |
| backend | テスト（警告も 1 つで失敗。テスト用の PostgreSQL で動く） | pytest（設定は `backend/pytest.ini`、テストは `backend/tests/`） | `docker compose run --rm api pytest` | [#13](https://github.com/ankodaisuki/owned_media/pull/13) |
| backend | 依存パッケージの脆弱性（1 件でもあれば失敗） | pip-audit（`requirements-dev.txt` を調べる） | `docker compose run --rm --no-deps api pip-audit -r requirements-dev.txt` | [#14](https://github.com/ankodaisuki/owned_media/pull/14) |
| backend | `requirements*.txt` が `.in` と合っているか（`.in` を直して `.txt` を作り直し忘れると失敗） | pip-tools（`pip-compile`） | README の「パッケージを足す・変えるとき」の 2 を流し、`git diff -- backend/requirements*.txt` に何も出なければ OK | [#24](https://github.com/ankodaisuki/owned_media/pull/24) |

手元での実行は、コンテナの中で動かす（Node.js と Python のバージョンを CI と揃えるため）。`package.json` や `requirements*.txt` を変えたあとは、先に `docker compose build <サービス名>`（`web`・`admin`・`api`）でイメージを作り直す。

backend のテストだけは、`--no-deps` を付けない。テストは DB を使うので、`db` のコンテナも一緒に起動する必要があるため。

backend のテストは、PostgreSQL 18（Neon と同じ種類・同じバージョンの DB）のテスト用の DB で動く。SQLite などのほかの DB で代わりにはしない。接続先は環境変数 `TEST_DATABASE_URL` から読む。

| 場所 | テスト用の DB | 設定している場所 |
|---|---|---|
| 手元 | `db` のコンテナの中の `owned_media_test`（開発用の `owned_media` とは別） | `compose.yaml` |
| CI | `backend` ジョブの `services` で起動する PostgreSQL。ジョブが終わると消える | `.github/workflows/ci.yml` |

テストの最初に、テスト用の DB のテーブルをすべて消し、マイグレーションを最後まで流して作り直す（`backend/tests/conftest.py`）。間違えてほかの DB を消さないように、DB の名前が `_test` で終わらないときは止まる。テストごとに、入れたデータを取り消す（ROLLBACK）ので、テスト同士は影響しない。

backend のパッケージは、人が `.in` に書き、pip-tools（`pip-compile`）で `.txt` を作る。`.txt` には、間接依存（パッケージが中で使うパッケージ）まで `==` で版が書かれる（Node の `package-lock.json` と同じ役割）。

| 人が書く | 作られる | 中身 | 入れる場所 |
|---|---|---|---|
| `requirements.in` | `requirements.txt` | アプリで使うもの | Vercel（`requirements.txt` だけを読む） |
| `requirements-dev.in` | `requirements-dev.txt` | アプリの分（`-r requirements.in`）と、開発と CI だけで使うもの（ruff など） | 手元のコンテナと CI |

- `requirements-dev.in` には `-c requirements.txt` も書いている。アプリの分の版を、`requirements.txt` とそろえるため（CI で確かめた版と、Vercel に入る版を同じにする）
- `.txt` は Linux（Docker の中）で作る。CI と Vercel は Linux で、Linux でだけ入るパッケージがあるため
- CI の `backend` ジョブで、`.txt` を作り直して差がないことを確かめている。`pip-compile` は、`--upgrade` を付けない限り `.txt` に書いてある版を使うので、新しい版が出ただけでは失敗しない

admin にはまだテストがないので、`vitest run --passWithNoTests` にして、テストが 0 個でも失敗しないようにしている。

### ジョブの構成

frontend と admin は検査の手順が同じで、違うのはフォルダだけなので、`matrix` で 1 つのジョブ定義から 2 つずつジョブを作っている。backend は Python で手順が違うので、別のジョブにしている。

| ジョブ（PR のチェック欄の名前） | 中身 |
|---|---|
| `frontend`・`admin` | lint・型チェック・テスト |
| `frontend (audit)`・`admin (audit)`・`backend (audit)` | 依存パッケージの脆弱性チェック |
| `backend` | lint・型チェック・テスト（Python のバージョンはルートの `.python-version` から読む。テストのために PostgreSQL も起動する） |

- すべてのジョブは、それぞれ別の仮想マシンで並列に動く
- `fail-fast: false` にしているので、どれかが落ちても、ほかのジョブは止まらずに最後まで動く。どのアプリが落ちたのかが、チェック欄だけでわかる
- 脆弱性チェックは外部の脆弱性データベースと照らし合わせるので、コードを変えていなくても、新しい脆弱性が公開された日から落ちることがある。ジョブを分けておくと、チェック欄の名前だけで、コードの問題かパッケージの問題かがわかる
- 脆弱性チェックの基準は、frontend・admin と backend で違う。`npm audit` は `--audit-level=high` で `high` 以上だけを失敗にしている。pip-audit には深刻度で絞り込む機能がないので、backend は脆弱性が 1 件でもあれば失敗する

### main へのマージの条件（Rulesets）

GitHub の Rulesets で、main ブランチに次のルールをかけている。管理者も例外にしていない。

| ルール | 内容 |
|---|---|
| 必須のチェック | 上のすべてのジョブ（GitHub Actions のもの）が通らないと、PR をマージできない |
| 削除の禁止 | main ブランチを消せない |
| force push の禁止 | main の履歴を書き換えられない |

必須のチェックは、ジョブの**名前**で指定している。ジョブの名前を変えると、Rulesets が待っている名前のチェックが来なくなり、すべての PR がマージできなくなる。そのため、`matrix` に書き換えたときも、`name:` で名前を `frontend`・`frontend (audit)` のまま残した。ジョブの名前を変えるときは、Rulesets の設定も一緒に変える。

### 導入するときの確かめ方

検査を 1 つ足すたびに、次の 3 つを確かめてから main にマージしている。結果は各 PR の本文に、GitHub Actions の実行結果へのリンク付きで残している。

1. 問題のないコードで CI が通る
2. わざと問題のあるコードを入れると、CI が失敗する
3. 2 を revert すると、CI がまた通る

2 を確かめるのは、検査が本当に動いているかを見るため。CI が通るだけでは、検査が空振りしているのか、問題がないのかを区別できない。

### Dependabot の PR

Dependabot（`.github/dependabot.yml`）が作る PR にも、人の PR と同じ CI が走る。必須のチェックも同じで、通らないとマージできない。自動ではマージしない。決めた理由は [ADR 003](decisions/003-dependency-lock-and-dependabot.md)、対応の期限は README の「セキュリティ情報が出たとき」。

| PR | いつ来るか | ブランチ名の形 |
|---|---|---|
| 版を上げる PR | 毎月 1 日の 9 時（出てから 7 日たった版の中で、いちばん新しい版にする） | `dependabot/<npm_and_yarn・pip・github_actions>/...` |
| 脆弱性を直す PR | 脆弱性が公開され、修正版があるとき（いつでも） | 同じ |

- PR のタイトルは `build(deps): …`（開発用のパッケージは `build(deps-dev): …`）、GitHub Actions は `ci(deps): …` になる
- backend の PR では、Dependabot が `.in` の版を上げ、`.txt` を `pip-compile` で作り直す。Dependabot の中の pip-compile は、このリポジトリの版と違うことがあり、書き方の差で `backend` の「`.txt` が `.in` と合っているか」が失敗することがある。そのときは、PR のブランチを手元に持ってきて、README の「パッケージを足す・変えるとき」の 2 を流し、プッシュする
- 今の CI は、パスワードや API キー（GitHub の Settings の Secrets）を使っていない。将来 CI で Secrets を使うときは、Dependabot 用の場所（Settings → Secrets and variables → Dependabot）にも同じ名前で登録する。Dependabot の PR で動く CI は、ふだんの Secrets を読めないため

## CD（ステージングへのデプロイ）

Vercel と GitHub の連携でデプロイしている。GitHub Actions ではデプロイしない（理由は [ADR 001](decisions/001-deploy-target-and-db.md)）。

| いつ | 何が起きるか |
|---|---|
| PR を作ったとき・PR に push したとき | プレビュー環境にデプロイされ、PR のチェック欄に Vercel の結果が出る |
| main にマージしたとき | ステージングにデプロイされる |

Vercel の「Production」環境を、ステージングとして使っている。本番環境はまだない。

Vercel は CI の結果を待たずにデプロイする（Rulesets が止めるのは main へのマージで、プレビューへのデプロイは止めない）。Vercel のビルド（`next build`）は型チェックをするが、lint とテストはしない。そのため、lint やテストで CI が落ちた PR でも、プレビューにはデプロイされる。

| 問題の種類 | CI | Vercel のビルド |
|---|---|---|
| lint の違反 | 落ちる | 通る |
| 型エラー | 落ちる | 落ちる |
| テストの失敗 | 落ちる | 通る |

この表は frontend と admin（Next.js）のもの。backend（Python）は、Vercel のビルドが lint も型も見ないので、型エラーがあってもデプロイされる。backend の lint・型チェック・テストは CI だけが守っている。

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
| `DATABASE_URL` | `owned-media-api` | DB（Neon）の接続先。API が記事を読むときに使う（`backend/db.py`）。Neon の連携が自動で入れる |

どれも Production と Preview の両方に設定している。

web と admin のプレビューの `API_BASE_URL` には、**ステージングの API** の URL を入れている。プレビューの API は Vercel のチームのメンバーしか開けず（下の「誰が見られるか」）、web や admin のサーバーからは呼べないため。そのため、API と画面を同じブランチで一緒に変えたときは、プレビューの画面には新しい API の結果が出ない。両方そろった状態は手元（docker compose）で確かめ、main にマージしたあとステージングで確かめる。

### DB（Neon）

| 項目 | 内容 |
|---|---|
| 作り方 | Vercel の画面の Storage から作った（Vercel の Marketplace の Neon の連携）。Neon のアカウントは別に作っていない |
| プラン | Free |
| リージョン | Washington, D.C.（iad1）。`owned-media-api` の Function Region と同じ |
| つないでいるプロジェクト・環境 | `owned-media-api` の Production と Preview。Development はつながない（手元は docker compose の DB を使う） |
| プレビューとステージング | 同じ DB を使う（理由は ADR 002） |

- 連携をつなぐと、`DATABASE_URL` のほかに、`DATABASE_URL_UNPOOLED`・`PGHOST` など、同じ接続先を別の書き方にした変数が入る。Neon のほかの機能用の変数も入る。API が読むのは `DATABASE_URL` だけ
- `DATABASE_URL` は、接続をまとめる仕組み（pooler）を通る URL。アクセスが増えて Vercel の関数が何台にも増えても、DB への接続が増えすぎない。`DATABASE_URL_UNPOOLED` は pooler を通らない URL で、テーブルを作るとき（マイグレーション）に使う（README の「Neon にテーブルと記事を入れるとき」）
- 環境変数を足したり変えたりしたときは、Redeploy する。デプロイは、作られたときの環境変数を持ち続けるため

読者向けサイトの `og:url`（SNS に URL を貼ったときのページの URL）などに使う「サイトの URL」は、Vercel が自動で入れる環境変数（システム環境変数）から作っている（`frontend/lib/site.ts` の `siteUrl()`）。Vercel の画面で設定する必要はない。

| 環境 | 使う変数 | サイトの URL |
|---|---|---|
| ステージング（`VERCEL_ENV` が `production`） | `VERCEL_PROJECT_PRODUCTION_URL` | <https://owned-media-web.vercel.app> |
| プレビュー（`VERCEL_ENV` が `preview`） | `VERCEL_BRANCH_URL`（なければ `VERCEL_URL`） | ブランチごとのプレビューの URL |
| 手元（docker compose） | なし | <http://localhost:3000> |

### ランタイムのバージョン

Root Directory の外にあるファイルは、Vercel からは見えない。そのため、リポジトリのルートの `.nvmrc` と `.python-version` は、Vercel では使われない。

| ランタイム | どこで指定しているか | 備考 |
|---|---|---|
| Node.js | 各プロジェクトの設定（Node.js Version：`22.x`） | 画面ではメジャーバージョンまでしか選べない |
| Python | `backend/.python-version`（`3.12`） | ビルドログに `Using Python 3.12 from backend/.python-version` と出る |

### 変更のないアプリのビルドを飛ばす

何も設定しないと、どのフォルダを変えても 3 つのプロジェクトすべてがビルドされる。そこで 3 つのプロジェクトの Ignored Build Step に、次のコマンドを設定している。

```bash
if [ "$VERCEL_GIT_PREVIOUS_SHA" = "$VERCEL_GIT_COMMIT_SHA" ]; then exit 1; elif git diff --quiet "$VERCEL_GIT_PREVIOUS_SHA" HEAD -- .; then exit 0; else exit 1; fi
```

- `$VERCEL_GIT_PREVIOUS_SHA` は、そのブランチで最後にデプロイが成功したコミット。`$VERCEL_GIT_COMMIT_SHA` は、今回デプロイするコミット
- 2 つが同じときは、同じコミットをもう一度デプロイしている（Redeploy）。環境変数を変えたあとなどに使うので、必ずビルドする（終了コード 1）。この条件がないと、差分なしと判断されて Redeploy が止まる
- 違うコミットで、Root Directory（`.`）の中に差分がなければ、ビルドを飛ばす（終了コード 0）
- 差分があれば、ビルドする（終了コード 1）
- 比べる相手がないとき（ブランチの最初のデプロイや、force push で消えたコミットと比べるときなど）は `git diff` がエラー（終了コード 128）になる。Vercel は 0 と 1 以外をデプロイの失敗として扱うので、`if` で 1 に置き換えて、ビルドするようにしている

### 誰が見られるか

| 環境 | 見られる人 |
|---|---|
| ステージング（上の表の URL） | 誰でも |
| プレビュー（PR ごとの URL） | Vercel のチームのメンバーだけ（Vercel の Deployment Protection） |

ステージングは誰でも見られるので、読者向けサイトは全ページに `noindex, nofollow`（検索エンジンに載せない指定）を付けている（`frontend/app/layout.tsx` の `robots`）。本番として公開するときに外す。
