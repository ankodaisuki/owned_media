from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from db import get_engine, to_sqlalchemy_url
from main import app


def test_to_sqlalchemy_url_converts_postgresql_scheme() -> None:
    """postgresql:// で始まる URL（Neon の形）を、psycopg を使う形に書き換える"""
    url = to_sqlalchemy_url("postgresql://user@example.com:5432/db?sslmode=require")

    assert url == "postgresql+psycopg://user@example.com:5432/db?sslmode=require"


def test_to_sqlalchemy_url_converts_postgres_scheme() -> None:
    """postgres:// で始まる URL（古い書き方）も、同じ形に書き換える"""
    url = to_sqlalchemy_url("postgres://user@example.com/db")

    assert url == "postgresql+psycopg://user@example.com/db"


def test_to_sqlalchemy_url_keeps_url_with_driver() -> None:
    """すでにドライバーまで書いてある URL は、そのまま返す"""
    url = "postgresql+psycopg://user@example.com/db"

    assert to_sqlalchemy_url(url) == url


@pytest.fixture
def no_database_url(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """環境変数 DATABASE_URL がない状態にする（テストが終わったら元に戻す）"""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    # 前に作った Engine が残っていると DATABASE_URL を読み直さないので、作り直させる
    get_engine.cache_clear()
    yield
    get_engine.cache_clear()


@pytest.mark.usefixtures("no_database_url")
def test_health_works_without_database_url() -> None:
    """DATABASE_URL がなくても、DB を使わない /health は動く。記事の API だけがエラー（500）になる"""
    # API の中のエラーを、テストの失敗ではなく 500 の応答として受け取る
    client = TestClient(app, raise_server_exceptions=False)

    assert client.get("/health").status_code == 200
    assert client.get("/articles").status_code == 500
