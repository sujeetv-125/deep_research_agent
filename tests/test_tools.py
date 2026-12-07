import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

os.environ.setdefault("TAVILY_API_KEY", "ci-placeholder-key")

import tools


def test_rejects_non_http_scheme():
    with pytest.raises(ValueError, match="Only HTTP and HTTPS"):
        tools._validate_public_http_url("ftp://example.com/file")


@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1",
        "http://10.0.0.5",
        "http://localhost",
        "http://169.254.169.254/latest/meta-data/",
        "https://user:password@example.com",
        "https://example.com:8443",
    ],
)
def test_rejects_local_private_or_unsafe_urls(url):
    with pytest.raises(ValueError):
        tools._validate_public_http_url(url)


def test_rejects_hostname_that_resolves_to_private_ip(monkeypatch):
    monkeypatch.setattr(
        tools.socket,
        "getaddrinfo",
        lambda *args, **kwargs: [(None, None, None, None, ("192.168.1.10", 443))],
    )

    with pytest.raises(ValueError, match="private or reserved"):
        tools._validate_public_http_url("https://internal.example")


def test_accepts_hostname_that_resolves_to_public_ip(monkeypatch):
    monkeypatch.setattr(
        tools.socket,
        "getaddrinfo",
        lambda *args, **kwargs: [(None, None, None, None, ("93.184.216.34", 443))],
    )

    safe_url, addresses = tools._validate_public_http_url("https://example.com/research")

    assert safe_url == "https://example.com/research"
    assert {str(address) for address in addresses} == {"93.184.216.34"}
