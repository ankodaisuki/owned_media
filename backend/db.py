"""DB（PostgreSQL）への接続

接続先は、環境変数 DATABASE_URL から読む。手元では compose.yaml に書いている。
接続先をコードに書かないのは、環境（手元・Vercel）ごとに変えるためと、パスワードをリポジトリに入れないため。
"""

import os
from collections.abc import Iterator
from functools import cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session


def to_sqlalchemy_url(url: str) -> str:
    """接続先の URL を、SQLAlchemy が psycopg（バージョン 3）でつなぐ形に書き換える

    Neon などが渡す URL は postgresql:// や postgres:// で始まる。SQLAlchemy は、
    postgresql:// だと別のドライバー（psycopg2）を探し、postgres:// は受け付けない。
    そのため、頭を postgresql+psycopg:// に書き換える。
    """
    for prefix in ("postgresql://", "postgres://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url.removeprefix(prefix)
    return url


def database_url() -> str:
    """環境変数 DATABASE_URL から、接続先の URL を返す。設定されていなければエラーにする"""
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError("環境変数 DATABASE_URL が設定されていません")
    return to_sqlalchemy_url(url)


@cache
def get_engine() -> Engine:
    """DB への接続のもと（Engine）を返す。最初に呼ばれたときに 1 回だけ作り、あとは同じものを返す

    import したときには作らない。DATABASE_URL を設定していない環境でも、
    DB を使わない API（/health）は動くようにするため。
    """
    return create_engine(database_url())


def get_session() -> Iterator[Session]:
    """1 回のリクエストで使う Session（DB とのやり取りの窓口）を渡し、終わったら閉じる

    main.py の各 API で、FastAPI の Depends を通して使う。
    """
    with Session(get_engine()) as session:
        yield session
