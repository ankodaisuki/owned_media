# オウンドメディア

読者向けサイト・管理画面・バックエンド API と DB を、Docker Compose で 1 コマンドで起動する開発環境です。

| サービス名 | 役割 | 技術 | URL |
|---|---|---|---|
| `web` | 読者向けサイト（ログインなし） | Next.js + TypeScript | <http://localhost:3000> |
| `admin` | 管理画面（今は空のページだけ） | Next.js + TypeScript | <http://localhost:3001> |
| `api` | バックエンド API | FastAPI（Python） | <http://localhost:8000> |
| `db` | DB | PostgreSQL 18 | なし（`api` からだけつなぐ） |

記事のデータは DB（PostgreSQL）に入っています。手元では `db` のコンテナを使います。

## 必要なもの

- Git
- Docker Desktop（`docker compose` コマンドが使える状態）

Node.js と Python は Docker の中で動くので、PC に直接インストールしなくても起動できます。

## 起動方法

### 1. リポジトリをクローン

```bash
git clone https://github.com/ankodaisuki/owned_media.git
cd owned_media
```

### 2. Docker Compose で起動

リポジトリのルート（`compose.yaml` がある場所）で実行します。

```bash
docker compose up --build
```

初回はイメージの取得とパッケージのインストールがあるため、数分かかります。ログが出続けるので、このターミナルは開いたままにしてください。

別のターミナルで、同じ場所から状態を確認します。

```bash
docker compose ps
```

`SERVICE` 列に `web`・`admin`・`api`・`db` の 4 行があり、`STATUS` がすべて `Up` なら起動しています（`db` は `Up (healthy)`）。

### 3. DB にテーブルと記事を入れる（初回だけ）

起動したまま、別のターミナルで実行します。

```bash
docker compose run --rm api alembic upgrade head
docker compose run --rm api python seed.py
```

- 1 行目：テーブルを作ります（`backend/migrations/` のマイグレーションを、最後まで流します）
- 2 行目：サンプルの記事を 3 件入れます（`backend/seed.py`）。何回流しても 3 件のままです

DB のデータは、コンテナを止めても残ります。そのため、この手順は初回だけです。テーブルを変えるマイグレーションが増えたとき（`git pull` で取り込んだときなど）は、1 行目をもう一度流します。

### 4. ブラウザで確認

| URL | 表示されれば OK |
|---|---|
| <http://localhost:3000> | 「オウンドメディア（読者向け）」、記事一覧へのリンク、`{"status":"ok"}` |
| <http://localhost:3000/articles> | 「記事一覧」と、記事 3 件のタイトル（新しい順） |
| <http://localhost:3000/articles/what-is-generative-ai> | 記事 1 件のタイトル・公開日・本文 |
| <http://localhost:3001> | 「管理画面（準備中）」 |
| <http://localhost:8000/health> | `{"status":"ok"}` |
| <http://localhost:8000/articles> | 記事 3 件の一覧（JSON） |
| <http://localhost:8000/docs> | FastAPI の API ドキュメント（Swagger UI） |

ブラウザのタブには、ページのタイトル（例：「記事一覧 | オウンドメディア」）が出ます。OGP などのタグは、ページのソースの `<head>` で確認できます。

<http://localhost:3000> に「backend（FastAPI）に接続できませんでした。」と出る場合は、`api` が起動しているかを `docker compose ps` とログで確認してください。

<http://localhost:3000/articles> に「記事を読み込めませんでした。」と出る場合は、手順 3 を流したかを確認してください。

## 停止方法

起動中のターミナルで `Ctrl+C` を押します。コンテナを削除するときは次を実行します。

```bash
docker compose down
```

DB のデータも消すときは、`-v` を付けます。もう一度起動したら、手順 3 からやり直します。

```bash
docker compose down -v
```

## 開発中の注意

- `frontend/`・`admin/`・`backend/` のコードは、保存すると自動で反映されます（再起動は不要です）。
- `package.json` や `backend/requirements*.txt` が変わったとき（`git pull` で取り込んだときも）は、イメージを作り直してください。`-V` を付けると、古い `node_modules` が残りません。

```bash
docker compose up --build -V
```

### パッケージを足す・変えるとき

backend（Python）のパッケージは、`.in` のファイルに書きます。`.txt` は `.in` から作るファイルなので、手で直しません。

1. `backend/requirements.in`（アプリで使うもの）か、`backend/requirements-dev.in`（開発と CI だけで使うもの）を直します。
2. `.txt` を作り直します。

   ```bash
   docker compose run --rm --no-deps api sh -c "pip-compile --strip-extras requirements.in && pip-compile --strip-extras requirements-dev.in"
   ```

3. イメージを作り直します（`docker compose up --build -V`）。

- 2 は、必ず Docker の中で流します。自分の PC で直接流すと、Linux（CI と Vercel）でだけ入るパッケージが抜けます
- 2 を忘れると、CI の `backend` が失敗します

### DB のテーブルを変えるとき

1. `backend/models.py` を直します。
2. マイグレーションのファイルを作ります。Alembic が `models.py` と DB を比べて、違いを書き出します。

   ```bash
   docker compose run --rm api alembic revision --autogenerate -m "変更の内容（英語）"
   ```

3. `backend/migrations/versions/` にできたファイルを読んで、意図どおりかを確かめます。
4. 手元の DB に流します。

   ```bash
   docker compose run --rm api alembic upgrade head
   ```

流れる SQL は、`alembic upgrade head --sql` で、DB を変えずに確かめられます。マイグレーションのファイルを作り忘れると、テスト（`backend/tests/test_migrations.py`）が失敗します。

Vercel の API が使う DB（Neon）にも流す必要があります。手順は次の「Neon にテーブルと記事を入れるとき」です。

### Neon にテーブルと記事を入れるとき

Vercel の API（ステージングとプレビュー）は、Neon の DB を使います。Neon のテーブル作成と記事の投入は、手元の Docker（`api` のコンテナ）から、接続先だけを Neon に変えて流します。Neon の設定は [docs/ci-cd.md](docs/ci-cd.md) の「DB（Neon）」にあります。

> プレビューとステージングは同じ DB です。Neon にマイグレーションを流すと、その時点でステージングの DB も変わります。

1. リポジトリのルートに `.env.neon` を作り、次の 1 行を書きます。`.env.neon` は `.gitignore` 済みです。

   ```bash
   DATABASE_URL='（Neon の接続先）'
   ```

   - 値は、Vercel の Storage → Neon の DB → `.env.local` のタブ → Show secret で表示される `DATABASE_URL_UNPOOLED` です（pooler を通らない URL。テーブルを作るときはこちらを使います）
   - 値は `'` で囲みます。URL に入っている `&` を、シェルが記号として読まないようにするためです
   - 値をチャットや Issue などに貼らないでください

2. Git に入らないことを確かめます。`.gitignore` の行が表示されれば大丈夫です。

   ```bash
   git check-ignore -v .env.neon
   ```

3. 流します。

   ```bash
   # 今の状態を見るだけ（DB を変えない）。まず、つながるかをこれで確かめる
   ( set -a && . ./.env.neon && set +a &&
     docker compose run --rm --no-deps -e DATABASE_URL api alembic current )

   # テーブルを最新にして、サンプルの記事を入れる
   ( set -a && . ./.env.neon && set +a &&
     docker compose run --rm --no-deps -e DATABASE_URL api alembic upgrade head &&
     docker compose run --rm --no-deps -e DATABASE_URL api python seed.py )
   ```

   `alembic current` の結果は、最後の行で見分けます。

   | 最後の行 | 状態 |
   |---|---|
   | 英数字 12 文字と `(head)`（例：`8f35e3ebe60a (head)`） | つながっていて、テーブルも最新 |
   | 英数字 12 文字だけ（`(head)` がない） | つながっているが、テーブルが古い。2 つ目のコマンドで最新にする |
   | `INFO  [alembic.runtime.migration] Will assume transactional DDL.` | つながっているが、テーブルがまだない（初めて流すとき）。2 つ目のコマンドで作る |
   | `sqlalchemy.exc.OperationalError` で始まるエラー | つながっていない。`.env.neon` の値と、`'` で囲んでいるかを確かめる |

   2 つ目のコマンドがうまくいくと、最後に「記事を 3 件入れました（同じ slug の記事は上書きしました）」と出ます。

   - `-e DATABASE_URL` で、`.env.neon` の接続先をコンテナに渡します
   - `( )` で囲むのは、接続先をターミナルに残さないためです。付け忘れたときは `unset DATABASE_URL` で消します

## ディレクトリ構成

```text
.
├── compose.yaml          # 4 つのコンテナをまとめて起動する設定
├── .env.example          # 環境変数の見本（.env 本体はコミットしない）
├── .github/
│   ├── dependabot.yml    # Dependabot（パッケージの版を上げる PR を毎月作る）の設定
│   └── workflows/
│       └── ci.yml        # CI（PR ごとの自動チェック）
├── .gitignore
├── .nvmrc                # Node.js のバージョン
├── .python-version       # Python のバージョン
├── db/
│   └── init/
│       └── create-test-db.sql # 手元の DB を初めて起動したときに、テスト用の DB を作る
├── docs/
│   ├── ci-cd.md          # CI/CD で何を検査しているか
│   └── decisions/        # 技術選定の記録（ADR）
├── frontend/             # 読者向けサイト（Next.js）
│   ├── Dockerfile
│   ├── package.json
│   ├── package-lock.json # 依存パッケージのバージョンを固定
│   ├── tsconfig.json
│   ├── next.config.ts
│   ├── eslint.config.mjs # ESLint（lint）の設定
│   ├── app/
│   │   ├── layout.tsx    # 全ページ共通の <head>（タイトルの形・説明文・検索エンジンに載せない指定）
│   │   ├── page.tsx      # backend の状態を表示
│   │   └── articles/
│   │       ├── page.tsx  # 記事一覧（/articles）
│   │       └── [slug]/
│   │           └── page.tsx # 記事の詳細（/articles/<slug>）
│   ├── public/
│   │   └── og-image.png  # SNS に URL を貼ったときに出る画像（仮）
│   └── lib/
│       ├── health.ts     # backend の /health を呼ぶ
│       ├── articles.ts   # backend の /articles・/articles/{slug} を呼ぶ
│       ├── site.ts       # サイト名・説明文・サイトの URL・OGP の共通部分
│       └── metadata.ts   # 記事の詳細ページの <title>・説明文・OGP を作る
├── admin/                # 管理画面（Next.js）。構成は frontend と同じ
│   └── app/page.tsx      # 「管理画面（準備中）」だけ
└── backend/              # バックエンド API（FastAPI）
    ├── .python-version   # Vercel が読む Python のバージョン
    ├── Dockerfile
    ├── requirements.in   # アプリで使うパッケージ（人が直す）
    ├── requirements.txt  # requirements.in から作る。間接依存まで版を固定（手で直さない）
    ├── requirements-dev.in  # 開発と CI だけで使うパッケージ（ruff・Alembic など。人が直す）
    ├── requirements-dev.txt # requirements-dev.in から作る（手で直さない）
    ├── ruff.toml         # ruff（lint）の設定
    ├── mypy.ini          # mypy（型チェック）の設定
    ├── pytest.ini        # pytest（テスト）の設定
    ├── alembic.ini       # Alembic（マイグレーション）の設定
    ├── migrations/       # マイグレーション（テーブルの作り方・変え方の履歴）
    │   ├── env.py        # Alembic が DB につなぐ方法
    │   └── versions/     # マイグレーションのファイル（1 つの変更につき 1 ファイル）
    ├── tests/            # API のテスト（テスト用の DB で動く。準備は conftest.py）
    ├── db.py             # DB への接続（接続先は環境変数 DATABASE_URL）
    ├── models.py         # DB のテーブルの形
    ├── articles.py       # 記事を DB から取り出す関数と、API が返す形
    ├── seed.py           # サンプルの記事 3 件を DB に入れるスクリプト
    └── main.py           # API の入り口（/health・/articles・/articles/{slug}）
```

## 接続の流れ

1. `compose.yaml` が `db`・`api`・`web`・`admin` の 4 つのコンテナを起動します。
2. `web` は、サーバー側で `API_BASE_URL=http://api:8000` の API（`/health`・`/articles`・`/articles/{slug}`）を呼び、結果を表示します。
3. `api` は、Docker Compose の中で FastAPI コンテナを指す名前です。自分の PC のブラウザからは `localhost` でアクセスします。
4. `api` は、`DATABASE_URL=postgresql://postgres@db:5432/owned_media` の DB から記事を読みます。`db` のポートは PC に開けていないので、`api` からだけつなげます。
5. Vercel では、`api` は Neon の DB から記事を読みます（[docs/ci-cd.md](docs/ci-cd.md) の「DB（Neon）」）。

## バージョン固定とパッケージ（セキュリティ方針）

この章の「リポジトリの管理者」は、リポジトリのオーナー（リポジトリの URL `github.com/<オーナー>/owned_media` の `<オーナー>` の部分のアカウント）です。Dependabot のアラートのメールも、この人に届きます。開発する人が増えたら、担当を決め直して、ここに書きます。

| 種類 | 固定しているバージョン | 書いている場所 | サポート期限 |
|---|---|---|---|
| Node.js | 22.23.5 | `.nvmrc`、`frontend/Dockerfile`、`admin/Dockerfile` | 2027-04-30 |
| Python | 3.12.14 | `.python-version`、`backend/Dockerfile`、`backend/.python-version`（Vercel 用。`3.12` までしか書いていない） | 2028-10-31 |
| PostgreSQL | 18 | `compose.yaml`、`.github/workflows/ci.yml` | 2030-11-14 |

### Node.js・Python・PostgreSQL を上げるとき

Dependabot と、CI の脆弱性チェック（`npm audit`・`pip-audit`）が調べるのは、パッケージだけです。Node.js・Python・PostgreSQL 本体は調べないので、リポジトリの管理者が、毎月 1 日の Dependabot の PR を処理するときに、次のページもあわせて見ます。

| 種類 | 見るページ |
|---|---|
| Node.js | <https://nodejs.org/en/blog/vulnerability> |
| Python | <https://www.python.org/downloads/>（3.12 の最新版） |
| PostgreSQL | <https://www.postgresql.org/support/security/> |

- 同じ major の新しい版が出ていたら、その月のうちに上げます。脆弱性を直す版で、深刻度が Critical・High なら、「セキュリティ情報が出たとき」の期限（3 日以内）で上げます。
- major は、表のサポート期限が切れる前に上げます。期限の 3 か月前には、別の作業として始めます。
- 上げるときは、表の「書いている場所」と、この表の版をすべて直します。コメントに版を書いている場所もあるので、直したあとに、古い版が残っていないかを次のコマンドで確かめます。`<古い版>` には、上げる前の版を入れます。`docs/decisions/` は、決めたときの記録なので直しません。

  ```bash
  git grep -n "<古い版>" -- ':!docs/decisions'
  ```

  Vercel の設定は [docs/ci-cd.md](docs/ci-cd.md) の「ランタイムのバージョン」を見てください。手元でイメージを作り直して動くことと、CI が緑なのを確かめてからマージします。
- PostgreSQL は major（18）までしか書いていないので、18 の中の新しい版は自動で入ります（CI は毎回、手元は `docker compose pull db` をしたとき）。major を上げるときは、Neon の DB の版も合わせます。

パッケージは、次のファイルで、間接依存（パッケージが中で使うパッケージ）まで版を固定しています。版は Dependabot が毎月上げるので、ここには書きません。ファイルを見てください。

| 種類 | 人が直すファイル | 間接依存まで固定しているファイル |
|---|---|---|
| frontend・admin のパッケージ | `package.json` | `package-lock.json` |
| backend のパッケージ | `backend/requirements.in`、`backend/requirements-dev.in` | `backend/requirements.txt`、`backend/requirements-dev.txt` |
| CI で使う GitHub Actions | `.github/workflows/ci.yml` の `uses:` | （同じ場所） |

入れているパッケージは最低限です。

- `next`・`react`・`react-dom`：Next.js アプリの本体
- `typescript`・`@types/*`：TypeScript の型チェック用
- `fastapi`：API の本体
- `uvicorn[standard]`：FastAPI を動かすサーバー（`--reload` による自動反映を含む）
- `sqlalchemy`：DB を Python のクラスで扱うライブラリ（ORM）
- `psycopg[binary]`：PostgreSQL につなぐドライバー
- `alembic`：テーブルを作る・変えるツール（マイグレーション）。手元と CI だけで使う

次のものは、コードの検査（PR ごとに CI で自動で走るチェック）だけに使います。ステージングには入りません。

- `eslint`・`eslint-config-next`：frontend・admin の lint（書き方の誤りや、Next.js で避けたい書き方を見つける）
- `vitest`：frontend・admin のテスト
- `ruff`：backend の lint
- `mypy`：backend の型チェック
- `pytest`：backend のテスト
- `httpx2`：pytest から API を呼ぶために使う（FastAPI のテスト用のクライアントが使うライブラリ）
- `pip-audit`：backend の依存パッケージの脆弱性チェック（frontend・admin は npm に入っている `npm audit` を使う）

### 毎月の更新（Dependabot）

毎月 1 日の 9 時に、Dependabot（GitHub のボット）が、パッケージの版を上げる PR を作ります。対象は frontend・admin・backend のパッケージと、CI で使う GitHub Actions です。設定は `.github/dependabot.yml` です。

- 出てから 7 日たっていない版は選びません。7 日たった版の中で、いちばん新しい版にします。
- minor・patch（今までの使い方のまま使える更新）は、まとめて 1 つの PR になります（frontend と admin で 1 つ、backend で 1 つ、GitHub Actions で 1 つ）。major（使い方が変わることがある更新）は、1 つずつ別の PR になります。
- 自動ではマージされません。CI がすべて緑なのを確かめてから、人がマージします。major は、そのパッケージのリリースノートを読んでからマージします。
- 赤になったら、PR のブランチを手元に持ってきて直し、プッシュしてからマージします。

### セキュリティ情報が出たとき

使っているパッケージに脆弱性が見つかると、次の 2 つで分かります。

- GitHub の Dependabot アラート（リポジトリの Security タブ。GitHub からメールも届きます）
- CI の `frontend (audit)`・`admin (audit)`・`backend (audit)` が、コードを変えていないのに赤になる

修正版が出ていれば、Dependabot が版を上げる PR を自動で作ります（毎月の更新を待ちません）。リポジトリの管理者が、深刻度に応じて、次の期限までに対応します。

| 深刻度 | 期限 |
|---|---|
| Critical・High | 気づいてから 3 日以内にマージする |
| Medium・Low | 次の毎月の更新で、まとめてマージする |
| 修正版がまだ出ていない | Issue に記録し、回避策があれば入れる。修正版が出たら、上の期限で対応する |

マージの仕方は、毎月の更新と同じです（CI が緑ならマージ、赤なら直してからマージ）。

## 秘密情報の扱い

- API キーやパスワードはリポジトリに入れません。
- DB の接続先は、環境変数 `DATABASE_URL` から読みます。手元の DB はパスワードなしで、PC からはつなげません。
- Neon の接続先は、Vercel の環境変数（Neon の連携が自動で入れます）と、Neon にテーブルを作るときの手元の `.env.neon`（`.gitignore` 済み）にだけあります。
- 必要になったら `.env.example` に変数名だけを書き、値は各自の `.env`（`.gitignore` 済み）に書きます。
