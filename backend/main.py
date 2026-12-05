import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from articles import ArticleDetail, ArticleSummary, get_article, list_articles

app = FastAPI(title="Owned Media API")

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
def read_articles() -> list[ArticleSummary]:
    """記事の一覧（新しい順）。本文は含めない"""
    return list_articles()


@app.get("/articles/{slug}")
def read_article(slug: str) -> ArticleDetail:
    """記事の詳細。slug が見つからなければ 404 を返す"""
    article = get_article(slug)
    if article is None:
        raise HTTPException(status_code=404, detail="記事が見つかりません")
    return article
