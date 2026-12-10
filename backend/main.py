import os
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from articles import ArticleDetail, ArticleSummary, get_article, list_articles
from db import get_session

app = FastAPI(title="Owned Media API")

# DB を使う API の引数に付ける型。FastAPI が、リクエストのたびに get_session() から Session を受け取って渡す
SessionDep = Annotated[Session, Depends(get_session)]

# 読者向けサイトと管理画面の両方からのアクセスを許可する
origins = os.getenv("FRONTEND_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in origins if o.strip()],
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    """動作確認用のヘルスチェック"""
    return {"status": "ok"}


@app.get("/articles")
def read_articles(session: SessionDep) -> list[ArticleSummary]:
    """記事の一覧（新しい順）。本文は含めない"""
    return list_articles(session)


@app.get("/articles/{slug}")
def read_article(slug: str, session: SessionDep) -> ArticleDetail:
    """記事の詳細。slug が見つからなければ 404 を返す"""
    article = get_article(session, slug)
    if article is None:
        raise HTTPException(status_code=404, detail="記事が見つかりません")
    return article
