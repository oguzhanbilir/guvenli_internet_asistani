"""The analysis API must refuse private targets and cap callers."""

import socket

import pytest
from fastapi.testclient import TestClient

from api import app
from rate_limit import reset_rate_limits
from url_guard import UrlRejected, assert_public_http_url, open_public_url

PUBLIC = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("1.1.1.1", 0))]
OK_RESULT = {
    "guven_puani": 80,
    "karar": "Güvenli",
    "analiz_dokumu": {"ozet": "test"},
    "katman_skorlari": {"teknik": 0.1},
    "detaylı_sinyaller": {},
    "uyari": None,
}


def test_rejects_loopback_metadata_and_private_literals():
    for url in (
        "http://127.0.0.1/admin",
        "http://localhost/",
        "http://169.254.169.254/latest/meta-data",
        "http://10.0.0.5/",
        "http://192.168.0.1/",
        "http://[::1]/",
        "http://0.0.0.0/",
        "ftp://1.1.1.1/",
        "http://user:secret@1.1.1.1/",
    ):
        with pytest.raises(UrlRejected):
            assert_public_http_url(url)


def test_rejects_name_that_resolves_to_a_private_address(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.1.2.3", 0))],
    )
    with pytest.raises(UrlRejected):
        assert_public_http_url("http://intranet.example/secret")


def test_allows_a_name_that_resolves_to_a_public_address(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", lambda *args, **kwargs: PUBLIC)
    assert assert_public_http_url("https://example.com/a") == "https://example.com/a"


def test_redirect_to_loopback_is_not_fetched(monkeypatch):
    def gai(host, *args, **kwargs):
        if host == "public.example":
            return PUBLIC
        raise AssertionError(host)

    def fake_get(url, **kwargs):
        assert kwargs.get("allow_redirects") is False
        if url.startswith("http://127."):
            raise AssertionError("private URL was fetched")

        class Response:
            status_code = 302
            headers = {"Location": "http://127.0.0.1/secret"}

            def iter_content(self, _size):
                yield b""

            def close(self):
                pass

        assert url.startswith("https://public.example")
        return Response()

    monkeypatch.setattr(socket, "getaddrinfo", gai)
    monkeypatch.setattr("url_guard.requests.get", fake_get)
    with pytest.raises(UrlRejected):
        open_public_url("https://public.example/start")


@pytest.fixture
def client(monkeypatch):
    reset_rate_limits()
    monkeypatch.setenv("ANALYZE_RATE_LIMIT", "2")
    monkeypatch.setattr("api.assert_public_http_url", lambda url: url)
    monkeypatch.setattr("api.analyze_url", lambda url, include_visual=False: dict(OK_RESULT))
    return TestClient(app)


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_analyze_rejects_localhost_before_fetch(monkeypatch):
    def explode(*args, **kwargs):
        raise AssertionError("analyze_url should not run")

    monkeypatch.setattr("api.analyze_url", explode)
    response = TestClient(app).post("/analyze", json={"url": "http://127.0.0.1/"})
    assert response.status_code == 400


def test_rate_limit(client):
    body = {"url": "https://example.com"}
    assert client.post("/analyze", json=body).status_code == 200
    assert client.post("/analyze", json=body).status_code == 200
    assert client.post("/analyze", json=body).status_code == 429


def test_visual_fetch_stays_off_unless_enabled(monkeypatch):
    seen = {}

    def fake(url, include_visual=False):
        seen["visual"] = include_visual
        return dict(OK_RESULT)

    monkeypatch.delenv("ENABLE_VISUAL", raising=False)
    monkeypatch.setattr("api.assert_public_http_url", lambda url: url)
    monkeypatch.setattr("api.analyze_url", fake)
    reset_rate_limits()
    response = TestClient(app).post(
        "/analyze",
        json={"url": "https://example.com", "include_visual": True},
    )
    assert response.status_code == 200
    assert seen["visual"] is False
