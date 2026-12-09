"""記事のテーブル（articles）を作る

`alembic revision --autogenerate` で、models.py と空の DB を比べて作った。

Revision ID: 8f35e3ebe60a
Revises: 
Create Date: 2026-12-09 01:29:40.899122

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8f35e3ebe60a'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """テーブルを作る（alembic upgrade で流れる）"""
    # SQL にすると：CREATE TABLE articles (id SERIAL, slug VARCHAR NOT NULL, ..., PRIMARY KEY (id), UNIQUE (slug))
    # 実際に流れる SQL は、alembic upgrade head --sql で見られる
    op.create_table('articles',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('slug', sa.String(), nullable=False),
    sa.Column('title', sa.String(), nullable=False),
    sa.Column('description', sa.Text(), nullable=False),
    sa.Column('body', sa.Text(), nullable=False),
    sa.Column('published_at', sa.DateTime(timezone=True), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_articles')),
    sa.UniqueConstraint('slug', name=op.f('uq_articles_slug'))
    )


def downgrade() -> None:
    """upgrade() を取り消す（alembic downgrade で流れる）。テーブルを消すので、中の記事も消える"""
    op.drop_table('articles')
