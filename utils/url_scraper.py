import re
import requests
from bs4 import BeautifulSoup


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

# Tags that typically contain job descriptions
JD_SELECTORS = [
    "[class*='job-description']",
    "[class*='jobDescription']",
    "[class*='description']",
    "[id*='job-description']",
    "[id*='jobDescription']",
    "article",
    "main",
]


def scrape_job_description(url: str, timeout: int = 10) -> str:
    """
    Fetch a job posting URL and extract the job description text.
    Returns empty string on failure.
    """
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout)
        resp.raise_for_status()
    except Exception:
        return ""

    soup = BeautifulSoup(resp.text, "html.parser")

    # Remove noise
    for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
        tag.decompose()

    # Try targeted selectors first
    for selector in JD_SELECTORS:
        el = soup.select_one(selector)
        if el:
            text = el.get_text(separator="\n", strip=True)
            if len(text) > 200:
                return _clean(text)

    # Fallback to full body
    body = soup.find("body")
    if body:
        return _clean(body.get_text(separator="\n", strip=True))

    return ""


def _clean(text: str) -> str:
    """Remove excessive whitespace from scraped text."""
    lines = [line.strip() for line in text.splitlines()]
    lines = [l for l in lines if l]
    # Collapse repeated blank lines
    result = []
    prev_blank = False
    for line in lines:
        if line == "":
            if not prev_blank:
                result.append(line)
            prev_blank = True
        else:
            result.append(line)
            prev_blank = False
    return "\n".join(result)[:8000]   # cap at 8k chars
