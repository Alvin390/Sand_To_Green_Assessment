"""Tests for creating short links."""


def test_shorten_returns_a_code(client):
    r = client.post("/shorten", json={"url": "https://example.com/some/long/path"})
    assert r.status_code == 201
    body = r.json()
    assert len(body["code"]) == 7
    assert body["original_url"].startswith("https://example.com")
    assert body["short_url"].endswith(body["code"])
    assert body["is_custom"] is False


def test_same_url_returns_same_code(client):
    payload = {"url": "https://example.com/repeat"}
    first = client.post("/shorten", json=payload)
    second = client.post("/shorten", json=payload)
    assert first.status_code == 201
    # The second call reuses the existing link, so it reports 200, not 201.
    assert second.status_code == 200
    assert first.json()["code"] == second.json()["code"]


def test_custom_code_is_used(client):
    r = client.post(
        "/shorten", json={"url": "https://example.com/x", "custom_code": "my-link"}
    )
    assert r.status_code == 201
    body = r.json()
    assert body["code"] == "my-link"
    assert body["is_custom"] is True


def test_taken_custom_code_conflicts(client):
    client.post("/shorten", json={"url": "https://example.com/a", "custom_code": "dup"})
    r = client.post(
        "/shorten", json={"url": "https://example.com/b", "custom_code": "dup"}
    )
    assert r.status_code == 409


def test_reserved_custom_code_rejected(client):
    r = client.post(
        "/shorten", json={"url": "https://example.com/a", "custom_code": "api"}
    )
    assert r.status_code == 422


def test_invalid_url_rejected(client):
    r = client.post("/shorten", json={"url": "not-a-real-url"})
    assert r.status_code == 422


def test_non_http_scheme_rejected(client):
    r = client.post("/shorten", json={"url": "ftp://example.com/file.txt"})
    assert r.status_code == 422


def test_malformed_custom_code_rejected(client):
    r = client.post(
        "/shorten",
        json={"url": "https://example.com", "custom_code": "has spaces!"},
    )
    assert r.status_code == 422
