"""Outbound URL checks for the analysis API.

The service fetches URLs a caller supplies. These checks refuse destinations
that are not public http(s) addresses, including redirects that land on
loopback, private, link-local or metadata hosts.
"""

from __future__ import annotations

import ipaddress
import socket
from typing import Iterable
from urllib.parse import urljoin, urlparse

import requests

MAX_REDIRECTS = 4
MAX_BYTES = 1_000_000

_BLOCKED_HOSTS = {
    "localhost",
    "localhost.localdomain",
    "metadata.google.internal",
    "metadata.google",
}


class UrlRejected(ValueError):
    """The caller-supplied URL must not be fetched."""


def _blocked_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return bool(
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def _addresses(host: str) -> Iterable[ipaddress.IPv4Address | ipaddress.IPv6Address]:
    try:
        return [ipaddress.ip_address(host)]
    except ValueError:
        pass
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror as exc:
        raise UrlRejected("Adres çözülemedi.") from exc
    found = []
    for info in infos:
        try:
            found.append(ipaddress.ip_address(info[4][0]))
        except ValueError:
            continue
    if not found:
        raise UrlRejected("Adres çözülemedi.")
    return found


def assert_public_http_url(url: str) -> str:
    """Return the URL when every resolved address is a public http(s) host."""
    parsed = urlparse((url or "").strip())
    if parsed.scheme not in ("http", "https"):
        raise UrlRejected("Yalnızca http ve https adresleri kabul edilir.")
    if parsed.username or parsed.password:
        raise UrlRejected("Adresin içinde kullanıcı bilgisi olamaz.")
    host = (parsed.hostname or "").strip(".").lower()
    if not host or host in _BLOCKED_HOSTS:
        raise UrlRejected("Bu adres analiz edilmez.")
    if host.endswith(".local") or host.endswith(".internal") or host.endswith(".localhost"):
        raise UrlRejected("Bu adres analiz edilmez.")
    if host.isdigit():
        raise UrlRejected("Bu adres analiz edilmez.")
    for ip in _addresses(host):
        if _blocked_ip(ip):
            raise UrlRejected("Özel, yerel veya metadata adresleri analiz edilmez.")
    return url


class PublicResponse:
    def __init__(self, status_code: int, content: bytes, headers, url: str):
        self.status_code = status_code
        self.content = content
        self.headers = headers
        self.url = url
        self.text = content.decode("utf-8", errors="replace")

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code} for {self.url}")


def open_public_url(url: str, timeout: float = 5, max_bytes: int = MAX_BYTES) -> PublicResponse:
    """GET a public URL, re-checking the destination after every redirect."""
    current = url
    for _ in range(MAX_REDIRECTS + 1):
        assert_public_http_url(current)
        response = requests.get(
            current,
            timeout=timeout,
            stream=True,
            allow_redirects=False,
            headers={"User-Agent": "GuvenliInternetAsistani/0.2"},
        )
        try:
            if response.status_code in (301, 302, 303, 307, 308):
                location = response.headers.get("Location") or response.headers.get("location")
                if not location:
                    raise UrlRejected("Yönlendirme hedefi yok.")
                current = urljoin(current, location)
                continue
            chunks = []
            size = 0
            for chunk in response.iter_content(8192):
                if not chunk:
                    continue
                size += len(chunk)
                if size > max_bytes:
                    raise UrlRejected("Yanıt boyutu sınırını aşıyor.")
                chunks.append(chunk)
        finally:
            response.close()
        if response.status_code in (301, 302, 303, 307, 308):
            continue
        return PublicResponse(response.status_code, b"".join(chunks), response.headers, current)
    raise UrlRejected("Çok fazla yönlendirme.")
