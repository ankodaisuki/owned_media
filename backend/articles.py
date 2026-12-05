"""記事のデータと、記事を取り出す関数

いまは固定データ 3 件をコードの中に持っている。あとで Neon（PostgreSQL）から
読むように差し替える。そのときも、API が返す形（下の 2 つのモデル）は変えない。
"""

from datetime import datetime, timedelta, timezone

from pydantic import BaseModel

JST = timezone(timedelta(hours=9))


class ArticleSummary(BaseModel):
    """一覧（GET /articles）で返す 1 件分"""

    slug: str
    title: str
    published_at: datetime


class ArticleDetail(ArticleSummary):
    """詳細（GET /articles/{slug}）で返す 1 件分。一覧の項目に、説明文と本文を足したもの"""

    description: str
    body: str


# 固定データ。本文は「空行で段落を分ける」ただの文章
_ARTICLES: list[ArticleDetail] = [
    ArticleDetail(
        slug="what-is-generative-ai",
        title="生成 AI とは？ 3 分でわかる基本",
        description="文章や画像を作り出す「生成 AI」の仕組みと、できること・苦手なことを短く説明します。",
        body=(
            "生成 AI は、大量のデータから学んだパターンをもとに、文章や画像などを新しく作り出す AI です。\n\n"
            "質問に答える、文章を要約する、アイデアを出すといった使い方ができます。\n\n"
            "一方で、もっともらしい間違いを書くことがあります。大事な情報は、元の資料で確かめましょう。"
        ),
        published_at=datetime(2026, 12, 1, 9, 0, tzinfo=JST),
    ),
    ArticleDetail(
        slug="prompt-writing-basics",
        title="AI への指示（プロンプト）の書き方 5 つのコツ",
        description="AI から欲しい答えを引き出すために、指示に書いておくとよいことを 5 つ紹介します。",
        body=(
            "AI への指示は、具体的に書くほど、欲しい答えに近づきます。\n\n"
            "目的、読む人、文章の長さ、形式（箇条書きや表など）、参考にしてほしい例を書いておきましょう。\n\n"
            "一度で決めようとせず、返ってきた答えを見て、指示を足していくのも効果的です。"
        ),
        published_at=datetime(2026, 12, 3, 9, 0, tzinfo=JST),
    ),
    ArticleDetail(
        slug="ai-for-daily-work",
        title="毎日の仕事で AI を使う 3 つの場面",
        description="メールの下書き、会議メモの要約、調べものの整理。仕事で AI を使いやすい場面を紹介します。",
        body=(
            "メールの下書きは、伝えたいことを箇条書きで渡すだけで、AI が文章に整えてくれます。\n\n"
            "会議のメモを渡せば、決まったことと次にやることを要約してくれます。\n\n"
            "調べものでは、集めた情報を表にまとめてもらうと、比べやすくなります。"
        ),
        published_at=datetime(2026, 12, 5, 9, 0, tzinfo=JST),
    ),
]


def list_articles() -> list[ArticleSummary]:
    """記事の一覧を返す"""
    # 公開日時の新しい順に並べる（_ARTICLES そのものは並べ替えない）
    newest_first = sorted(_ARTICLES, key=lambda a: a.published_at, reverse=True)
    # 一覧用の形にする（説明文と本文は含めない）
    return [
        ArticleSummary(slug=a.slug, title=a.title, published_at=a.published_at)
        for a in newest_first
    ]


def get_article(slug: str) -> ArticleDetail | None:
    """slug が一致する記事を返す。見つからなければ None を返す"""
    for article in _ARTICLES:
        if article.slug == slug:
            return article
    return None
