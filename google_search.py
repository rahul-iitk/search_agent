from __future__ import annotations

import sys
import time
from os import getenv
from shutil import which
from typing import Iterable
from urllib.parse import urlencode

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

GOOGLE_SEARCH_URL = "https://www.google.com/search"
PAGE_TIMEOUT_MS = 15_000
MAX_VISIBLE_LINES = 50
MAX_RETRIES = 2


def _chromium_executable_path() -> str | None:
    return (
        getenv("CHROMIUM_EXECUTABLE_PATH")
        or which("chromium")
        or which("chromium-browser")
        or which("google-chrome")
    )


def _clean_visible_lines(text: str, max_lines: int = MAX_VISIBLE_LINES) -> str:
    lines = (line.strip() for line in text.splitlines())
    non_empty_lines = [line for line in lines if line]
    return "\n".join(non_empty_lines[:max_lines])


def _search_once(query: str, timeout_ms: int) -> str:
    params = urlencode({"q": query, "hl": "en"})
    url = f"{GOOGLE_SEARCH_URL}?{params}"

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True,
            executable_path=_chromium_executable_path(),
        )
        try:
            context = browser.new_context(
                user_agent=USER_AGENT,
                locale="en-US",
                viewport={"width": 1366, "height": 768},
            )
            page = context.new_page()
            page.set_default_timeout(timeout_ms)
            page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)

            try:
                page.wait_for_load_state("networkidle", timeout=5_000)
            except PlaywrightTimeoutError:
                pass

            page.locator("body").wait_for(state="visible", timeout=timeout_ms)
            return _clean_visible_lines(page.locator("body").inner_text(timeout=timeout_ms))
        finally:
            browser.close()


def search_google(query: str) -> str:
    """Return the first visible text lines from a Google search results page."""
    cleaned_query = query.strip()
    if not cleaned_query:
        raise ValueError("Query must not be empty.")

    last_error: Exception | None = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            return _search_once(cleaned_query, PAGE_TIMEOUT_MS)
        except (PlaywrightError, PlaywrightTimeoutError) as exc:
            last_error = exc
            if attempt < MAX_RETRIES:
                time.sleep(0.75 * (attempt + 1))

    raise RuntimeError(f"Google search failed after {MAX_RETRIES + 1} attempts.") from last_error


def _read_query(args: Iterable[str]) -> str:
    query = " ".join(args).strip()
    if query:
        return query

    if not sys.stdin.isatty():
        return sys.stdin.read().strip()

    return input("Search query: ").strip()


def main() -> int:
    try:
        result = search_google(_read_query(sys.argv[1:]))
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
