# 003. 依存パッケージの版の固定と、更新の仕組み

- 日付：2026-12-11
- 状態：決定
- 対象：frontend・admin・backend の依存パッケージと、CI で使う GitHub Actions

## 背景

このプロジェクトでは、最初から「脆弱性が出ないように、出てもすぐ直せるように」しておきたい。次のことは、すでにできていた。

- Node.js・Python・PostgreSQL の版を固定する（`.nvmrc`・`.python-version`・Dockerfile・`compose.yaml`）
- frontend・admin のパッケージを、間接依存（パッケージが中で使うパッケージ）まで固定する（`package-lock.json`）
- CI で脆弱性を調べる（`npm audit`・pip-audit。通らないと main にマージできない）

残っていたのは、次の 3 つ。

- backend（Python）は、直接入れるパッケージだけを `==` で固定していた。間接依存は、入れるたびに、その時点の最新になる
- 新しい版や脆弱性の修正が出たことに、人が気づく仕組みがない
- 脆弱性が見つかったときに、誰がいつまでに直すかが決まっていない

## 決めたこと

| 項目 | 採用 | 比べた候補 |
|---|---|---|
| backend の間接依存 | 固定する。pip-tools で `.in`（人が書く）から `.txt`（間接依存まで `==`）を作る | 今のまま（直接入れるものだけ固定）、pip-tools、uv に乗り換える |
| 更新の仕組み | Dependabot（GitHub に組み込みのボット） | Dependabot、Renovate |
| Dependabot に作らせる PR | 脆弱性を直す PR と、毎月 1 回、版を上げる PR | 脆弱性を直す PR だけ、両方 |
| Dependabot に見せるもの | npm（frontend・admin）、pip（backend）、GitHub Actions | 左の 3 つ、Dockerfile・`compose.yaml` も含める |
| PR のまとめ方 | minor・patch はまとめて 1 つの PR（frontend と admin は合わせて 1 つ）。major は 1 つずつ | 全部まとめる、全部 1 つずつ、左のやり方 |
| 新しい版を待つ日数 | 7 日 | 待たない、3 日（GitHub の初期値）、7 日 |
| マージ | 人がする | 人がする、CI が緑なら自動でマージする |
| 脆弱性への対応 | 深刻度ごとに期限を決める（README の「セキュリティ情報が出たとき」） | 期限を決めない、深刻度ごとに期限を決める |

## 理由

### backend の間接依存：pip-tools で固定する

- 直接入れるものだけを固定していると、CI で確かめた間接依存の版と、Vercel が入れる版が同じだという保証がない。CI のあとに間接依存の新しい版が出ると、確かめていない組み合わせがステージングに入る。
- pip-tools は、人が書く `.in` から、間接依存まで `==` で書いた `.txt` を作る。frontend・admin の `package.json` と `package-lock.json` と同じ形になる。
- Vercel は `requirements.txt` を読むので、Vercel の設定は変えなくてよい。
- uv（Python の新しいパッケージ管理ツール）は、速く、固定の仕組みも持っている。ただし、Dockerfile・CI・Vercel の入れ方をすべて変えることになり、今回の目的に対して変更が大きい。
- 入れたのは [#24](https://github.com/ankodaisuki/owned_media/pull/24)。手順は README の「パッケージを足す・変えるとき」、CI での確かめ方は `docs/ci-cd.md` に書いた。

### 更新の仕組み：Dependabot

- GitHub に組み込まれているので、外部のアプリに、リポジトリへの書き込みの権限を渡さなくてよい。
- 設定は `.github/dependabot.yml` の 1 つで、書くことも少ない。
- Renovate（Mend 社が作っているオープンソースのボット。GitHub アプリとして入れる）も候補にした。Renovate は、`.nvmrc` と Dockerfile の Node.js の版を一緒に上げるなど、細かい設定ができる。ただし、外部のアプリに書き込みの権限を渡すことになり、設定も多い。また、脆弱性の通知は、Renovate を使っても GitHub の Dependabot アラートが元になる。

### Dependabot に作らせる PR：脆弱性を直す PR と、毎月の PR

- 脆弱性を直す PR だけにすると、ふだんの PR は来ないので手間は少ない。ただし、版を上げないまま時間がたつと、脆弱性が出たときに、一度に大きく版を上げることになる。major をいくつもまたぐと、直す量が増え、「すぐ直せる」状態ではなくなる。
- 毎月少しずつ上げておけば、脆弱性を直す PR は小さくて済む。
- 毎週では PR が多すぎる。今は開発する人が 1 人なので、月 1 回にした。

### Dependabot に見せるもの：Dockerfile・`compose.yaml` は外す

- Dockerfile も対象にすると、Dependabot は Dockerfile の `FROM node:22.23.5-alpine` を上げる PR を作る。ただし、同じ版を書いている `.nvmrc`・`.python-version`・README は書き換えない。そのままマージすると、Dockerfile だけが上がり、ほかの場所と版がずれる（たとえば、手元の Docker と CI で Node.js の版が変わる）。
- Node.js・Python・PostgreSQL の版は、上げる回数も少ないので、人が表（README の「バージョン固定とパッケージ」）のとおりにまとめて上げる。

### PR のまとめ方：minor・patch はまとめ、major は 1 つずつ

- minor・patch は、今までの使い方のまま使える更新（と、作者が約束しているもの）なので、まとめて CI で確かめれば足りる。
- major は使い方が変わることがあるので、1 つずつ PR にして、リリースノートを読んでからマージする。
- frontend と admin の minor・patch は、合わせて 1 つの PR になる（下の「追記」で、最初の PR で確かめた）。

### 新しい版を待つ日数：7 日

- npm で、乗っ取られたアカウントから悪意のある版が公開され、数日で消される事件が続いている。出てすぐの版を入れないようにする。
- 何も書かなくても、Dependabot は 3 日待つ。それを 7 日に延ばした。
- 待つのは毎月の PR だけで、脆弱性を直す PR は待たずにすぐ来る（GitHub のドキュメントで確認した）。

### マージ：人がする

- CI が緑なら自動でマージする方法もある。ただし、緑でも、major のように使い方が変わる更新を、リリースノートを読まずに入れることになる。
- 毎月の PR は数本なので、人が見ても手間は小さい。

### 脆弱性への対応：深刻度ごとに期限を決める

- 期限がないと、ほかの作業を優先して、後回しになりやすい。
- すべてをすぐ直すのは、手間が大きい。Critical・High は 3 日以内、Medium・Low は次の毎月の更新でまとめて、と分けた。
- 担当は、今はリポジトリの管理者（開発する人が 1 人のため）。

## この決定による影響

- backend のパッケージを足す・変えるときは、`.in` を直し、Docker の中で `pip-compile` を流して `.txt` を作り直す。作り直し忘れると、CI の `backend` が失敗する。
- README の版の表には、パッケージの版を書かない。Dependabot は README を書き換えないので、書いておくと毎月ずれる。
- Dependabot の PR にも、人の PR と同じ CI が走る。必須のチェックが通らないと、マージできない。
- Dependabot が中で使う pip-compile の版は、このリポジトリの pip-tools（`requirements-dev.in`）とは違うことがある。出力の書き方が少しでも違うと、Dependabot の pip の PR で、CI の「`.txt` が `.in` と合っているか」が失敗する。そのときは、PR のブランチで `.txt` を作り直してプッシュする。
- Dependabot のアラートと、脆弱性を直す PR は、GitHub のリポジトリの設定でオンにする（ファイルには書けない）。

## 追記：最初の Dependabot の PR で分かったこと（2026-12-12）

`dependabot.yml` を main に入れた直後（#25）、毎月 1 日を待たずに、Dependabot が PR を 8 つ作った。

| 分かったこと | 結果 |
|---|---|
| frontend と admin の minor・patch | 場所ごとではなく、合わせて 1 つの PR になった（#27） |
| major | パッケージと場所ごとに 1 つずつの PR になった（frontend・admin で 3 つずつ） |
| 7 日の待ち | 7 日たっていない版があるパッケージも、見送りにはならない。7 日たった版の中でいちばん新しい版の PR になった（fastapi は最新が 0.168.0 だが、PR は 0.165.1） |
| backend の pip の PR | `.in` と `.txt` の版の行だけが変わり、CI の「`.txt` が `.in` と合っているか」も通った（#26）。Dependabot の中の pip-compile の版の違いは、問題にならなかった |
| Vercel | Dependabot の PR でも、プレビューがビルドされた |

これを受けて、次の 2 つを決めた。

### @types/node は major を上げない

- `@types/node` は、Node.js の型（関数の引数や戻り値の形）だけを入れるパッケージで、Node.js 本体ではない。本体は人が上げる（今は 22）。
- Dependabot は本体の版を知らないので、最新の major（26）に上げる PR を作る。型だけを 26 にすると、22 にはない関数を使っても型チェックが通ってしまう。
- `dependabot.yml` の `ignore` で、`@types/node` の major を上げないようにした。minor・patch（22 の範囲）は今までどおり上げる。Node.js 本体の major を上げるときに、一緒に人が上げる。
- `ignore` は、脆弱性を直す PR にも効く。`@types/node` は型だけで、動くコードを含まないので、脆弱性が出ることはほぼない。

### Next.js に AGENTS.md を作らせない

- Next.js 16.5.0（#27 で、minor の更新で入った）から、`next dev` を起動すると、frontend と admin に `AGENTS.md`（AI のコーディングツール向けの説明）が作られるようになった。
- 中身は Next.js が書き換えるもので、このリポジトリで書いたものではない。また、「Next.js が出す版上げの案内に従う」という指示も含まれ、版の上げ方（Dependabot の PR を見て人が決める）とぶつかる。
- `next.config.ts` で `agentRules: false` と `experimental.agentUpgrade: false` にして、作らせないようにした。
- この変化は、CI がすべて緑でも見つからなかった。PR をマージしたあと、手元でイメージを作り直して `git status` を見て気づいた。minor の更新でも動きが変わることがあるので、マージしたあとは手元でも起動し直す。

## まだ決めていないこと

- 開発する人が増えたときの、脆弱性に対応する担当（今はリポジトリの管理者）
- Node.js・Python の版の上げ忘れが続いたときに、Renovate に乗り換えるか
- `requirements.txt` にハッシュ（ファイルの中身から作る値。入れたファイルが書き換えられていないかを確かめられる）を付けるか。Vercel で動くかを確かめる手間に見合わないので、今は付けない
