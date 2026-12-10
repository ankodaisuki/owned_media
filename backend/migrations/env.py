"""Alembic がマイグレーションを流すときに読むファイル

- 接続先：環境変数 DATABASE_URL から読む（alembic.ini には書かない）
- テーブルの形：models.py の Base から読む（--autogenerate で、DB との違いを見つけるときに使う）
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import Connection, create_engine, pool

from db import database_url
from models import Base

config = context.config

# alembic.ini の設定でログを出す。テストから流すときは、pytest のログの設定を変えないように出さない
if config.config_file_name is not None and config.attributes.get("configure_logger", True):
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """DB につながずに、流す SQL を画面に出す（alembic upgrade head --sql のとき）"""
    context.configure(
        url=database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_with_connection(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """DB につないで、マイグレーションを流す"""
    # テスト（tests/conftest.py）から流すときは、テスト用の DB の接続を受け取って使う
    connection = config.attributes.get("connection")
    if connection is not None:
        run_with_connection(connection)
        return

    # コマンド（alembic upgrade head など）から流すときは、DATABASE_URL につなぐ。
    # 1 回流したら終わりなので、接続を使い回す仕組み（プール）は使わない
    engine = create_engine(database_url(), poolclass=pool.NullPool)
    with engine.connect() as connection:
        run_with_connection(connection)


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
