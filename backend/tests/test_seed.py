from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models import Article
from seed import SAMPLE_ARTICLES, seed


def count_articles(session: Session) -> int:
    return session.scalar(select(func.count()).select_from(Article)) or 0


def test_seed_inserts_sample_articles(session: Session) -> None:
    """空の DB に流すと、サンプルの記事が 3 件入る"""
    seed(session)

    assert count_articles(session) == len(SAMPLE_ARTICLES) == 3


def test_seed_twice_keeps_same_articles(session: Session) -> None:
    """2 回流しても、記事は 3 件のまま（同じ記事が 2 つずつにならない）"""
    seed(session)
    seed(session)

    assert count_articles(session) == 3


def test_seed_restores_changed_article(session: Session) -> None:
    """DB の上で書き換えた記事は、もう一度流すと、seed.py の内容に戻る"""
    seed(session)
    slug = SAMPLE_ARTICLES[0]["slug"]
    article = session.scalars(select(Article).where(Article.slug == slug)).one()
    article.title = "書き換えたタイトル"
    session.flush()

    seed(session)
    # Session が覚えている古い値ではなく、DB の今の値を読み直す
    session.refresh(article)

    assert article.title == SAMPLE_ARTICLES[0]["title"]
