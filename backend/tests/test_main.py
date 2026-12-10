from fastapi.testclient import TestClient

from main import app

# サーバーを起動せずに、API を直接呼べるクライアント
client = TestClient(app)


def test_health_returns_ok() -> None:
    """ヘルスチェック（GET /health）が、200 と {"status": "ok"} を返す"""
    res = client.get("/health")

    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_cors_allows_frontend_origin() -> None:
    """読者向けサイト（localhost:3000）からの呼び出しは、許可のヘッダーを付けて返す（CORS）"""
    res = client.get("/health", headers={"Origin": "http://localhost:3000"})

    assert res.headers.get("access-control-allow-origin") == "http://localhost:3000"


def test_cors_rejects_unknown_origin() -> None:
    """許可していないサイトからの呼び出しには、許可のヘッダーを付けない（CORS）"""
    res = client.get("/health", headers={"Origin": "https://evil.example"})

    assert "access-control-allow-origin" not in res.headers
