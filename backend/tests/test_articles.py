from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_list_articles_returns_three_articles() -> None:
    res = client.get("/articles")

    assert res.status_code == 200
    assert len(res.json()) == 3


def test_list_articles_is_newest_first() -> None:
    articles = client.get("/articles").json()
    published = [a["published_at"] for a in articles]

    # 公開日時の新しい順に並んでいる
    assert published == sorted(published, reverse=True)


def test_list_articles_has_only_summary_fields() -> None:
    # 一覧には本文と説明文を含めない（返すデータを軽くするため）
    article = client.get("/articles").json()[0]

    assert set(article) == {"slug", "title", "published_at"}


def test_get_article_returns_detail() -> None:
    res = client.get("/articles/what-is-generative-ai")

    assert res.status_code == 200
    article = res.json()
    assert set(article) == {"slug", "title", "published_at", "description", "body"}
    assert article["slug"] == "what-is-generative-ai"


def test_get_article_returns_404_for_unknown_slug() -> None:
    res = client.get("/articles/no-such-article")

    assert res.status_code == 404
