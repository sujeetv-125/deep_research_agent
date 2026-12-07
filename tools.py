"""Restricted web-search and page-fetch tools for the research agent."""

import ipaddress
import os
import socket
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain.tools import tool
from tavily import TavilyClient

load_dotenv()

tavily = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

MAX_RESPONSE_BYTES = 2 * 1024 * 1024
MAX_TEXT_CHARS = 3000
ALLOWED_PORTS = {80, 443}


def _validate_public_http_url(raw_url: str) -> str:
    """Reject non-web, credential-bearing, local, and private-network URLs."""
    if not isinstance(raw_url, str) or len(raw_url) > 2048:
        raise ValueError("Invalid URL.")

    parsed = urlsplit(raw_url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")
    if not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("URL must contain a public hostname and no credentials.")
    if parsed.port is not None and parsed.port not in ALLOWED_PORTS:
        raise ValueError("Only standard HTTP and HTTPS ports are allowed.")

    hostname = parsed.hostname.rstrip(".").lower()
    if hostname in {"localhost", "localhost.localdomain"} or hostname.endswith(".localhost"):
        raise ValueError("Local URLs are not allowed.")

    try:
        addresses = {ipaddress.ip_address(hostname)}
    except ValueError:
        try:
            addresses = {
                ipaddress.ip_address(item[4][0])
                for item in socket.getaddrinfo(hostname, parsed.port or (443 if parsed.scheme == "https" else 80),
                                               type=socket.SOCK_STREAM)
            }
        except socket.gaierror as exc:
            raise ValueError("The URL hostname could not be resolved.") from exc

    if not addresses or any(not address.is_global for address in addresses):
        raise ValueError("URLs resolving to private or reserved network addresses are not allowed.")

    return parsed.geturl()


@tool
def web_search(query: str) -> str:
    """Search the public web for recent information. Returns titles, URLs, and snippets."""
    if not isinstance(query, str) or not query.strip() or len(query) > 500:
        return "Search query must be between 1 and 500 characters."

    results = tavily.search(query=query.strip(), max_results=5)
    output = []
    for result in results.get("results", []):
        output.append(
            f"Title: {result.get('title', '')}\n"
            f"URL: {result.get('url', '')}\n"
            f"Snippet: {str(result.get('content', ''))[:300]}\n"
        )
    return "\n-----\n".join(output)


@tool
def scrape_url(url: str) -> str:
    """Fetch a public HTTP(S) page. Local/private network URLs and redirects are blocked."""
    try:
        safe_url = _validate_public_http_url(url)
        with requests.get(
            safe_url,
            timeout=(3, 8),
            headers={"User-Agent": "DeepResearchAgent/1.0 (+public web research)"},
            allow_redirects=False,
            stream=True,
        ) as response:
            if response.is_redirect:
                return "Redirects are not followed. Use the destination URL from a fresh search result."
            response.raise_for_status()

            content_type = response.headers.get("Content-Type", "").lower()
            if not any(kind in content_type for kind in ("text/html", "text/plain", "application/xhtml+xml")):
                return "The URL did not return an HTML or plain-text page."

            chunks = []
            total = 0
            for chunk in response.iter_content(chunk_size=16 * 1024):
                if not chunk:
                    continue
                total += len(chunk)
                if total > MAX_RESPONSE_BYTES:
                    return "The page is too large to process (2 MB limit)."
                chunks.append(chunk)

        html = b"".join(chunks).decode(response.encoding or "utf-8", errors="replace")
        soup = BeautifulSoup(html, "html.parser")
        for element in soup(["script", "style", "nav", "meta", "link", "footer", "noscript"]):
            element.decompose()
        return soup.get_text(separator="\n", strip=True)[:MAX_TEXT_CHARS]
    except (ValueError, requests.RequestException) as exc:
        return f"Unable to fetch page: {exc}"
    except Exception:
        return "Unable to fetch or parse the page."


tools = [web_search, scrape_url]
