from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from models import Article

JST = timezone(timedelta(hours=9))


@pytest.fixture
def articles(session: Session) -> None:
    """テスト用の記事を 3 件入れる。公開日時の順とは違う順に入れて、並べ替えを確かめられるようにする"""
    session.add_all(
        [
            Article(
                slug="middle",
                title="2 番目に新しい記事",
                description="説明文 2",
                body="本文 2",
                published_at=datetime(2026, 12, 3, 9, 0, tzinfo=JST),
            ),
            Article(
                slug="newest",
                title="いちばん新しい記事",
                description="説明文 3",
                body="本文 3",
                published_at=datetime(2026, 12, 5, 9, 0, tzinfo=JST),
            ),
            Article(
                slug="oldest",
                title="いちばん古い記事",
                description="説明文 1",
                body="本文 1",
                published_at=datetime(2026, 12, 1, 9, 0, tzinfo=JST),
            ),
        ]
    )
    session.flush()


@pytest.mark.usefixtures("articles")
def test_list_articles_returns_all_articles(client: TestClient) -> None:
    """一覧（GET /articles）が、DB にある記事をすべて返す"""
    res = client.get("/articles")

    assert res.status_code == 200
    assert len(res.json()) == 3


@pytest.mark.usefixtures("articles")
def test_list_articles_is_newest_first(client: TestClient) -> None:
    """一覧は、公開日時の新しい順に並ぶ（DB に入れた順ではない）"""
    slugs = [a["slug"] for a in client.get("/articles").json()]

    assert slugs == ["newest", "middle", "oldest"]


@pytest.mark.usefixtures("articles")
def test_list_articles_has_only_summary_fields(client: TestClient) -> None:
    """一覧には、本文と説明文を含めない（返すデータを軽くするため）"""
    article = client.get("/articles").json()[0]

    assert set(article) == {"slug", "title", "published_at"}


def test_list_articles_returns_empty_list_when_no_articles(client: TestClient) -> None:
    """記事が 0 件なら、空の配列を返す（エラーにしない）"""
    res = client.get("/articles")

    assert res.status_code == 200
    assert res.json() == []


@pytest.mark.usefixtures("articles")
def test_get_article_returns_detail(client: TestClient) -> None:
    """詳細（GET /articles/{slug}）が、その記事の項目をすべて返す"""
    res = client.get("/articles/newest")

    assert res.status_code == 200
    article = res.json()
    assert set(article) == {"slug", "title", "published_at", "description", "body"}
    assert article["slug"] == "newest"
    assert article["body"] == "本文 3"


@pytest.mark.usefixtures("articles")
def test_get_article_returns_same_time_as_saved(client: TestClient) -> None:
    """公開日時は、入れたときと同じ時刻で返る（書き方は UTC になるが、時刻としては同じ）"""
    published_at = client.get("/articles/newest").json()["published_at"]

    assert datetime.fromisoformat(published_at) == datetime(2026, 12, 5, 9, 0, tzinfo=JST)


@pytest.mark.usefixtures("articles")
def test_get_article_returns_404_for_unknown_slug(client: TestClient) -> None:
    """ない slug を指定すると、404 を返す"""
    res = client.get("/articles/no-such-article")

    assert res.status_code == 404
