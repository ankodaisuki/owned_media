"""DB のテーブルの形（SQLAlchemy のモデル）

テーブルを作る・変えるときは、ここを直してから、Alembic でマイグレーションのファイルを作る（README を参照）。
API が返す形（articles.py の Pydantic のモデル）とは分けている。DB の項目（id・updated_at）を、すべて API で返すわけではないため。
"""

from datetime import datetime

from sqlalchemy import DateTime, MetaData, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """すべてのテーブルのもと。Alembic は、ここに登録されたテーブルを見てマイグレーションを作る"""

    # 制約（UNIQUE など）の名前の付け方。決めておかないと、DB が自動で名前を付ける。
    # 名前が決まっていれば、あとで制約を消したり変えたりするマイグレーションを書きやすい
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(column_0_label)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
        }
    )


class Article(Base):
    """記事（articles テーブル）。Mapped[str] のように型を書いた項目は、NOT NULL になる"""

    __tablename__ = "articles"

    # 連番。API では返さない
    id: Mapped[int] = mapped_column(primary_key=True)
    # URL に使う（/articles/<slug>）。同じ slug を 2 つ作れないようにする
    slug: Mapped[str] = mapped_column(unique=True)
    title: Mapped[str]
    # 検索エンジンと SNS のカード用の説明文
    description: Mapped[str] = mapped_column(Text)
    # 本文。空行で段落を分けた、ただの文章
    body: Mapped[str] = mapped_column(Text)
    # 公開日時。タイムゾーン付きで保存する（PostgreSQL の timestamptz）
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # 最後に更新した日時。API では返さない。
    # 入れるときは DB が今の時刻を入れる。SQLAlchemy で更新したときは、SQLAlchemy が今の時刻に書き換える
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
