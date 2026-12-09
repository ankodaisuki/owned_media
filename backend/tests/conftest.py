"""テストで共通に使う準備（pytest が、テストを動かす前に自動で読む）

テストは、PostgreSQL（Neon と同じ種類の DB）のテスト用の DB で動かす。接続先は環境変数 TEST_DATABASE_URL から読む
（手元は compose.yaml、CI は ci.yml で設定）。開発用の DB（DATABASE_URL）は使わない。
"""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session

from db import get_session, to_sqlalchemy_url
from main import app

ALEMBIC_INI = Path(__file__).resolve().parent.parent / "alembic.ini"


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    """テスト用の DB への接続のもと。テスト全体の最初に 1 回だけ作り、テーブルを作り直す"""
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.fail("環境変数 TEST_DATABASE_URL が設定されていません（手元は compose.yaml、CI は ci.yml で設定する）")
    engine = create_engine(to_sqlalchemy_url(url))
    # 下でテーブルをすべて消すので、間違えて開発用や Neon の DB を指定したときは止める
    if not (engine.url.database or "").endswith("_test"):
        pytest.fail("TEST_DATABASE_URL の DB の名前は、_test で終わるものにしてください")

    with engine.begin() as connection:
        # 前回のテストの残りを消す（テーブルをすべて消す）
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
        # マイグレーションを最後まで流して、テーブルを作る（手元・Neon と同じ手順で作る）
        config = Config(ALEMBIC_INI)
        config.attributes["connection"] = connection
        config.attributes["configure_logger"] = False
        command.upgrade(config, "head")

    yield engine
    engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    """テスト 1 つ分の Session。テストが終わったら、そのテストで入れたデータをすべて取り消す

    テストの最初に DB のトランザクションを始め、最後に取り消す（ROLLBACK）。
    そのため、テストの中で入れた記事は、ほかのテストには残らない。
    """
    with engine.connect() as connection:
        transaction = connection.begin()
        # テストの中で commit しても、外側のトランザクションは確定しない（SAVEPOINT を使う）
        session = Session(bind=connection, join_transaction_mode="create_savepoint")
        yield session
        session.close()
        transaction.rollback()


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    """API を呼ぶクライアント。API が使う DB を、上のテスト用の Session に差し替える"""
    app.dependency_overrides[get_session] = lambda: session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
