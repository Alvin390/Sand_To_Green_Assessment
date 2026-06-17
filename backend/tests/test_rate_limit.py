"""Test that the create endpoint is rate limited."""
from app.rate_limit import limiter


def test_rate_limit_blocks_after_threshold(client):
    original = limiter.max_requests
    limiter.reset()
    limiter.max_requests = 3
    try:
        for i in range(3):
            r = client.post("/shorten", json={"url": f"https://example.com/r{i}"})
            assert r.status_code in (200, 201)

        blocked = client.post("/shorten", json={"url": "https://example.com/blocked"})
        assert blocked.status_code == 429
    finally:
        limiter.max_requests = original
        limiter.reset()
