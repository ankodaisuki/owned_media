# 002. DB を扱うライブラリとテーブルの作り方

- 日付：2026-12-09
- 状態：決定
- 対象：バックエンド API（FastAPI）

## 背景

記事のデータを、コードの中の固定データから、PostgreSQL（ADR 001 で決めた Neon）から読むように切り替える。

そのために、次のことを決める必要があった。

- Python から DB を扱う方法
- テーブルの作り方と変え方
- サンプルの記事の入れ方
- テストで使う DB

このあと、カテゴリやタグなど、テーブルが増える予定がある。

## 決めたこと

| 項目 | 採用 | 比べた候補 |
|---|---|---|
| DB を扱うライブラリ | SQLAlchemy（ORM） | SQLAlchemy、psycopg だけで SQL を直接書く、SQLModel |
| テーブルの作り方・変え方 | Alembic（マイグレーション） | Alembic、SQL を手で流す |
| サンプルの記事の入れ方 | スクリプト（`backend/seed.py`）を環境ごとに流す | スクリプト、マイグレーションの中で INSERT する |
| テストで使う DB | PostgreSQL（Neon と同じ種類の DB） | PostgreSQL、SQLite（ファイル 1 つで動く小さな DB） |

## 理由

### DB を扱うライブラリ：SQLAlchemy

- Python で最もよく使われている DB のライブラリで、資料が多い。
- テーブルを、型の付いた Python のクラスで書ける。SQLAlchemy 2.0 からの書き方（`Mapped[...]`）は、mypy の `strict` でも型チェックが通る。
- psycopg だけで SQL を書く方法は、テーブルが少ないうちは単純でわかりやすい。ただし、テーブルの変更の履歴を自分で管理することになる。テーブルが増える予定があるので、ツールに任せたい。
- SQLModel は、DB のモデルと API のモデル（Pydantic）を 1 つのクラスにまとめられる。このプロジェクトでは、DB の項目のうち `id`・`updated_at` を API で返さないので、分けておく方がわかりやすい。また、SQLModel は中で SQLAlchemy を使っているので、詰まったときに両方を調べることになる。

### テーブルの作り方・変え方：Alembic

- SQLAlchemy と同じ作者のツール。`backend/models.py` と DB を比べて、マイグレーションのファイルを自動で作れる（`--autogenerate`）。
- テーブルの変更がファイルとして Git に残る。手元・CI・Neon で、同じコマンドを流せば同じテーブルになる。
- SQL を手で流す方法では、環境ごとに同じ操作を繰り返すことになり、流し忘れや順番の間違いが起きやすい。

### サンプルの記事の入れ方：スクリプト

- マイグレーションは「テーブルの形」の変更の履歴なので、記事の中身（データ）は混ぜない。
- マイグレーションの中で INSERT すると、将来、本番用の DB を作ったときにも、サンプルの 3 件が必ず入ってしまう。
- `seed.py` は、何回流しても同じ 3 件になるようにした。同じ slug の記事があれば、中身を上書きする（PostgreSQL の `INSERT ... ON CONFLICT DO UPDATE`）。

### テストで使う DB：PostgreSQL

- SQLite は準備がいらず、テストを手軽に動かせる。ただし、PostgreSQL とは使える型や SQL の細かい動きが違う。たとえば SQLite には、タイムゾーン付きの日時（`timestamptz`）の型がない。また、`seed.py` は PostgreSQL 用の書き方（`sqlalchemy.dialects.postgresql` の `insert`）を使っている。SQLite でテストが通っても、Neon で同じように動くとは限らない。
- Neon と同じ種類で、同じバージョン（PostgreSQL 18）の DB で確かめる。
- 手元では、開発用の DB（`owned_media`）とは別に、テスト用の DB（`owned_media_test`）を使う。CI では、テストのジョブのあいだだけ PostgreSQL を起動する。

## この決定による影響

- DB の接続先は、環境変数 `DATABASE_URL` から読む（`backend/db.py`）。手元の値は `compose.yaml` に書いている。Vercel の API には、別に設定する必要がある。
- テーブルを変えるときは、`backend/models.py` を直してから、Alembic でマイグレーションのファイルを作る。ファイルを作り忘れると、テスト（`backend/tests/test_migrations.py`）が失敗する。
- API が返す公開日時（`published_at`）の書き方が、日本時間（`+09:00`）から UTC（`Z`）に変わる。PostgreSQL は時刻だけを保存し、`+09:00` という書き方は保存しないため。時刻としては同じで、読者向けサイトは日本時間に直して表示している。
- 手元と CI の DB には、パスワードを付けない。手元の DB はポートを開けず、同じ Docker Compose の中の `api` からだけつなげる。CI の DB は、ジョブが終わると消える。

## まだ決めていないこと

- Neon と Vercel のつなぎ方と、Neon でマイグレーションを流す方法
- SQLAlchemy などが中で使うパッケージのバージョンを固定するか（Dependabot を入れるときに一緒に決める）
