from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import Engine

from models import Base


def test_migrations_match_models(engine: Engine) -> None:
    """マイグレーションで作ったテーブルが、models.py のテーブルの形と同じになっている

    models.py を直したのに、マイグレーションのファイルを作り忘れると、ここで失敗する
    （alembic revision --autogenerate が、まだ作っていない違いを見つけるのと同じ仕組み）。
    """
    with engine.connect() as connection:
        differences = compare_metadata(MigrationContext.configure(connection), Base.metadata)

    assert differences == []
