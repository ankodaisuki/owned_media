"""記事を DB から取り出す関数と、API が返す形

API が返す形（下の 2 つの Pydantic のモデル）は、記事をコードの中に持っていたときから変えていない。
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Article


class ArticleSummary(BaseModel):
    """一覧（GET /articles）で返す 1 件分"""

    # DB から取り出した行（属性で値を持つもの）から、このモデルを作れるようにする
    model_config = ConfigDict(from_attributes=True)

    slug: str
    title: str
    published_at: datetime


class ArticleDetail(ArticleSummary):
    """詳細（GET /articles/{slug}）で返す 1 件分。一覧の項目に、説明文と本文を足したもの"""

    description: str
    body: str


def list_articles(session: Session) -> list[ArticleSummary]:
    """記事の一覧を、公開日時の新しい順に返す"""
    # 一覧で使う項目だけを取り出す（説明文と本文は取り出さない）
    # SQL にすると：SELECT slug, title, published_at FROM articles ORDER BY published_at DESC
    rows = session.execute(
        select(Article.slug, Article.title, Article.published_at).order_by(
            Article.published_at.desc()
        )
    )
    return [ArticleSummary.model_validate(row) for row in rows]


def get_article(session: Session, slug: str) -> ArticleDetail | None:
    """slug が一致する記事を返す。見つからなければ None を返す"""
    # SQL にすると：SELECT * FROM articles WHERE slug = %s
    # slug は、SQL の文字列に埋め込まずに別に渡す（SQL インジェクションを防ぐ）
    article = session.scalar(select(Article).where(Article.slug == slug))
    if article is None:
        return None
    return ArticleDetail.model_validate(article)
