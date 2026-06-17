"""Tests for the metadata endpoint and the health check."""


def test_info_returns_metadata(client):
    created = client.post(
        "/shorten", json={"url": "https://example.com/meta"}
    ).json()
    info = client.get(f"/api/info/{created['code']}").json()
    assert info["code"] == created["code"]
    assert info["original_url"] == created["original_url"]
    assert info["click_count"] == 0
    assert "created_at" in info


def test_info_unknown_code_404(client):
    assert client.get("/api/info/nope").status_code == 404


def test_health_check(client):
    assert client.get("/health").json() == {"status": "ok"}
