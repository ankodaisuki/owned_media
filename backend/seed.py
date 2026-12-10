"""サンプルの記事 3 件を、DB に入れるスクリプト

使い方（手元）：docker compose run --rm api python seed.py
先にテーブルを作っておく（alembic upgrade head）。

何回流しても、同じ 3 件になる。同じ slug の記事がすでにあれば、中身をこのファイルの内容で上書きする。
そのため、この 3 件を DB の上で書き換えても、もう一度流すと元に戻る。
"""

from datetime import datetime, timedelta, timezone
from typing import TypedDict

from sqlalchemy import func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from db import get_engine
from models import Article

JST = timezone(timedelta(hours=9))


class SampleArticle(TypedDict):
    """入れる記事 1 件分。項目の名前を打ち間違えると、型チェック（mypy）で見つかる"""

    slug: str
    title: str
    description: str
    body: str
    published_at: datetime


# 本文は「空行で段落を分ける」ただの文章
SAMPLE_ARTICLES: list[SampleArticle] = [
    {
        "slug": "what-is-generative-ai",
        "title": "生成 AI とは？ 3 分でわかる基本",
        "description": "文章や画像を作り出す「生成 AI」の仕組みと、できること・苦手なことを短く説明します。",
        "body": (
            "生成 AI は、大量のデータから学んだパターンをもとに、文章や画像などを新しく作り出す AI です。\n\n"
            "質問に答える、文章を要約する、アイデアを出すといった使い方ができます。\n\n"
            "一方で、もっともらしい間違いを書くことがあります。大事な情報は、元の資料で確かめましょう。"
        ),
        "published_at": datetime(2026, 12, 1, 9, 0, tzinfo=JST),
    },
    {
        "slug": "prompt-writing-basics",
        "title": "AI への指示（プロンプト）の書き方 5 つのコツ",
        "description": "AI から欲しい答えを引き出すために、指示に書いておくとよいことを 5 つ紹介します。",
        "body": (
            "AI への指示は、具体的に書くほど、欲しい答えに近づきます。\n\n"
            "目的、読む人、文章の長さ、形式（箇条書きや表など）、参考にしてほしい例を書いておきましょう。\n\n"
            "一度で決めようとせず、返ってきた答えを見て、指示を足していくのも効果的です。"
        ),
        "published_at": datetime(2026, 12, 3, 9, 0, tzinfo=JST),
    },
    {
        "slug": "ai-for-daily-work",
        "title": "毎日の仕事で AI を使う 3 つの場面",
        "description": "メールの下書き、会議メモの要約、調べものの整理。仕事で AI を使いやすい場面を紹介します。",
        "body": (
            "メールの下書きは、伝えたいことを箇条書きで渡すだけで、AI が文章に整えてくれます。\n\n"
            "会議のメモを渡せば、決まったことと次にやることを要約してくれます。\n\n"
            "調べものでは、集めた情報を表にまとめてもらうと、比べやすくなります。"
        ),
        "published_at": datetime(2026, 12, 5, 9, 0, tzinfo=JST),
    },
]


def seed(session: Session) -> None:
    """サンプルの記事を入れる。同じ slug があれば上書きする（確定（commit）は呼び出す側で行う）"""
    # SQL にすると：INSERT INTO articles (...) VALUES (...), (...), (...)
    #               ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, ...
    # EXCLUDED は「入れようとした値」。PostgreSQL の機能（MySQL の ON DUPLICATE KEY UPDATE に当たる）
    stmt = insert(Article).values(SAMPLE_ARTICLES)
    stmt = stmt.on_conflict_do_update(
        index_elements=[Article.slug],
        set_={
            "title": stmt.excluded.title,
            "description": stmt.excluded.description,
            "body": stmt.excluded.body,
            "published_at": stmt.excluded.published_at,
            "updated_at": func.now(),
        },
    )
    session.execute(stmt)


def main() -> None:
    with Session(get_engine()) as session:
        seed(session)
        session.commit()
    print(f"記事を {len(SAMPLE_ARTICLES)} 件入れました（同じ slug の記事は上書きしました）")


if __name__ == "__main__":
    main()
