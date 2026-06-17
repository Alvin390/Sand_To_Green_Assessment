"""Tests for the redirect path and click counting."""


def _make_link(client, url):
    return client.post("/shorten", json={"url": url}).json()["code"]


def test_redirect_resolves_to_original(client):
    code = _make_link(client, "https://example.com/dest")
    r = client.get(f"/{code}", follow_redirects=False)
    assert r.status_code == 302
    assert r.headers["location"] == "https://example.com/dest"


def test_unknown_code_returns_404(client):
    r = client.get("/doesnotexist", follow_redirects=False)
    assert r.status_code == 404


def test_clicks_are_counted(client):
    code = _make_link(client, "https://example.com/click")
    client.get(f"/{code}", follow_redirects=False)
    client.get(f"/{code}", follow_redirects=False)
    info = client.get(f"/api/info/{code}").json()
    assert info["click_count"] == 2
