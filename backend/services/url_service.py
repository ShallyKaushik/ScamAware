"""Safe URL fetching and readable article text extraction service."""

import asyncio
import re
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup

from utils.validators import InputValidationError, validate_public_url

MAX_RESPONSE_BYTES = 2 * 1024 * 1024  # 2 MB
MAX_REDIRECTS = 5
REQUEST_TIMEOUT = httpx.Timeout(connect=8.0, read=12.0, write=8.0, pool=8.0)
ALLOWED_CONTENT_TYPES = ("text/html", "application/xhtml+xml", "text/plain")
STRIP_TAGS = (
    "script",
    "style",
    "noscript",
    "header",
    "footer",
    "nav",
    "aside",
    "form",
    "svg",
    "iframe",
)


def _normalize_extracted_lines(raw_text: str) -> str:
    """Collapse excessive spaces and blank lines while keeping paragraph breaks."""
    lines = [re.sub(r"\s+", " ", line).strip() for line in raw_text.splitlines()]
    non_empty = [line for line in lines if line]
    return "\n".join(non_empty)


def _extract_html_article(html: str) -> tuple[str, str]:
    """Extract page title and readable article text from static HTML."""
    soup = BeautifulSoup(html, "html.parser")

    title = ""
    if soup.title and soup.title.string:
        title = re.sub(r"\s+", " ", soup.title.string).strip()

    for tag_name in STRIP_TAGS:
        for tag in soup.find_all(tag_name):
            tag.decompose()

    container = soup.find("article") or soup.find("main")
    if container and len(container.get_text(strip=True)) >= 50:
        target = container
    else:
        target = soup.body or soup

    blocks = target.find_all(["h1", "h2", "h3", "h4", "p", "li", "blockquote"])
    blocks_text = (
        _normalize_extracted_lines(
            "\n".join(block.get_text(" ", strip=True) for block in blocks)
        )
        if blocks
        else ""
    )
    fallback_text = _normalize_extracted_lines(target.get_text("\n"))

    # Prefer structured block text when rich; fall back to full container text on card/div layouts
    extracted = blocks_text if len(blocks_text) >= 150 else (
        fallback_text if len(fallback_text) > len(blocks_text) else blocks_text
    )
    return extracted, title


def _classify_http_status(status_code: int) -> InputValidationError:
    """Map upstream HTTP error codes to user-friendly error messages."""
    if status_code in (401, 403, 406, 429):
        return InputValidationError(
            "Website does not allow automated access.",
            status_code=403,
        )
    if status_code in (404, 410):
        return InputValidationError(
            "The requested page was not found on that website.",
            status_code=404,
        )
    if status_code >= 500:
        return InputValidationError(
            f"The target website returned a server error (HTTP {status_code}).",
            status_code=502,
        )
    return InputValidationError(
        f"Could not load the webpage (HTTP {status_code}).",
        status_code=400,
    )


async def fetch_article_text(raw_url: str) -> tuple[str, dict[str, str]]:
    """Safely fetch a public article/advisory URL without executing scripts."""
    current_url = await asyncio.to_thread(validate_public_url, raw_url)
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }

    content_type = ""
    raw_body = ""

    try:
        async with httpx.AsyncClient(
            timeout=REQUEST_TIMEOUT,
            follow_redirects=False,
            verify=True,
        ) as client:
            response: httpx.Response | None = None
            for _ in range(MAX_REDIRECTS + 1):
                async with client.stream("GET", current_url, headers=headers) as resp:
                    if resp.is_redirect:
                        location = resp.headers.get("location")
                        if not location:
                            raise InputValidationError(
                                "Redirect response missing destination URL.",
                                status_code=400,
                            )
                        next_url = urljoin(current_url, location)
                        current_url = await asyncio.to_thread(
                            validate_public_url, next_url
                        )
                        continue

                    if resp.status_code >= 400:
                        raise _classify_http_status(resp.status_code)

                    content_type = (
                        resp.headers.get("content-type", "")
                        .split(";")[0]
                        .strip()
                        .lower()
                    )
                    if content_type and content_type not in ALLOWED_CONTENT_TYPES:
                        raise InputValidationError(
                            f"Unsupported URL content type '{content_type}'. Only HTML or plain text articles are supported.",
                            status_code=400,
                        )

                    chunks: list[bytes] = []
                    total_bytes = 0
                    async for chunk in resp.aiter_bytes():
                        total_bytes += len(chunk)
                        if total_bytes > MAX_RESPONSE_BYTES:
                            raise InputValidationError(
                                "Article content exceeds the 2 MB size limit.",
                                status_code=413,
                            )
                        chunks.append(chunk)

                    encoding = resp.encoding or "utf-8"
                    raw_body = b"".join(chunks).decode(encoding, errors="replace")
                    response = resp
                    break

            if response is None:
                raise InputValidationError(
                    "Too many redirects when loading the URL.",
                    status_code=400,
                )
    except InputValidationError:
        raise
    except httpx.TimeoutException as exc:
        raise InputValidationError(
            "Website took too long to respond.",
            status_code=504,
        ) from exc
    except httpx.ConnectError as exc:
        err_text = str(exc).lower()
        if "getaddrinfo" in err_text or "name or service not known" in err_text:
            raise InputValidationError(
                "Domain could not be found.",
                status_code=400,
            ) from exc
        if "ssl" in err_text or "certificate" in err_text:
            raise InputValidationError(
                "Website SSL certificate could not be verified.",
                status_code=400,
            ) from exc
        raise InputValidationError(
            "Could not connect to the website.",
            status_code=502,
        ) from exc
    except httpx.HTTPError as exc:
        raise InputValidationError(
            f"Could not fetch the URL: {exc}",
            status_code=400,
        ) from exc

    if content_type == "text/plain":
        extracted_text = _normalize_extracted_lines(raw_body)
        title = ""
    else:
        extracted_text, title = _extract_html_article(raw_body)

    if not extracted_text:
        raise InputValidationError(
            "No readable article text could be extracted from the URL. The page may require JavaScript to render.",
            status_code=422,
        )

    metadata: dict[str, str] = {"url": current_url}
    if title:
        metadata["title"] = title
    return extracted_text, metadata
