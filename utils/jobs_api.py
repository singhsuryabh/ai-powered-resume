"""
Multi-source job aggregator.

Free sources (no API key required):
  - RemoteOK   → remote tech/non-tech jobs worldwide
  - The Muse   → curated jobs, supports level & category filters

Optional sources (free API key required):
  - Adzuna     → broad job market, sign up at developer.adzuna.com
  - JSearch    → RapidAPI-powered, sign up at rapidapi.com
"""

import os
import re
import time
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv(override=True)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}


def _strip_html(html: str) -> str:
    """Strip HTML tags and return clean text, capped at 1500 chars."""
    if not html:
        return ""
    text = BeautifulSoup(html, "html.parser").get_text(separator=" ", strip=True)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:1500]


def _normalize(title: str, company: str, description: str,
               location: str = "", url: str = "",
               salary: str = "", source: str = "") -> dict:
    return {
        "title":       title.strip(),
        "company":     company.strip(),
        "description": description.strip(),
        "location":    location.strip(),
        "url":         url.strip(),
        "salary":      salary.strip(),
        "source":      source,
    }


# ── Source 1: RemoteOK (no key) ───────────────────────────────────────────────

def fetch_remoteok(query: str = "", num_results: int = 15) -> list[dict]:
    """
    Fetch remote jobs from RemoteOK.
    Filters by query keyword if provided.
    """
    try:
        resp = requests.get("https://remoteok.com/api", headers=HEADERS, timeout=12)
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        return []

    jobs = []
    query_lower = query.lower()

    for item in data:
        if not isinstance(item, dict) or "position" not in item:
            continue

        title   = item.get("position", "")
        company = item.get("company", "")
        desc    = _strip_html(item.get("description", ""))
        tags    = " ".join(item.get("tags", []))
        url     = item.get("url", item.get("apply_url", ""))

        # Keyword filter
        if query_lower and query_lower not in (title + company + tags + desc).lower():
            continue

        sal_min = item.get("salary_min", 0)
        sal_max = item.get("salary_max", 0)
        salary  = ""
        if sal_min and sal_max and sal_max > 0:
            salary = f"${int(sal_min):,} – ${int(sal_max):,}"
        elif sal_min:
            salary = f"From ${int(sal_min):,}"

        jobs.append(_normalize(title, company, desc, "Remote", url, salary, "RemoteOK"))
        if len(jobs) >= num_results:
            break

    return jobs


# ── Source 2: The Muse (no key) ───────────────────────────────────────────────

MUSE_CATEGORIES = {
    "tech":       "Computer and IT",
    "data":       "Data Science",
    "design":     "Design and UX",
    "marketing":  "Marketing and PR",
    "finance":    "Finance",
    "business":   "Business and Strategy",
    "sales":      "Sales",
    "hr":         "Human Resources",
    "legal":      "Legal",
    "healthcare": "Healthcare",
}

MUSE_LEVELS = {
    "entry":  "Entry Level",
    "mid":    "Mid Level",
    "senior": "Senior Level",
    "intern": "Internship",
    "manager":"Manager",
}

def fetch_muse(query: str = "", category: str = "", level: str = "",
               num_results: int = 15) -> list[dict]:
    """
    Fetch jobs from The Muse API (no key needed).
    Supports filtering by category and experience level.
    """
    try:
        params: dict = {"page": 1, "descending": "true"}

        if category and category in MUSE_CATEGORIES:
            params["category"] = MUSE_CATEGORIES[category]
        if level and level in MUSE_LEVELS:
            params["level"] = MUSE_LEVELS[level]

        resp = requests.get(
            "https://www.themuse.com/api/public/jobs",
            params=params, headers=HEADERS, timeout=12
        )
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        return []

    jobs  = []
    query_lower = query.lower()

    for item in data.get("results", []):
        title   = item.get("name", "")
        company = item.get("company", {}).get("name", "")
        desc    = _strip_html(item.get("contents", ""))
        url     = item.get("refs", {}).get("landing_page", "")
        locs    = ", ".join(l["name"] for l in item.get("locations", []))
        levels  = ", ".join(l["name"] for l in item.get("levels", []))

        if query_lower and query_lower not in (title + company + desc).lower():
            continue

        jobs.append(_normalize(title, company, desc, locs, url, levels, "The Muse"))
        if len(jobs) >= num_results:
            break

    return jobs


# ── Source 3: Adzuna (optional — free key at developer.adzuna.com) ────────────

def fetch_adzuna(query: str = "", country: str = "us", num_results: int = 15) -> list[dict]:
    app_id  = os.getenv("ADZUNA_APP_ID", "")
    api_key = os.getenv("ADZUNA_API_KEY", "")
    if not app_id or not api_key:
        return []
    try:
        resp = requests.get(
            f"https://api.adzuna.com/v1/api/jobs/{country}/search/1",
            params={
                "app_id": app_id, "app_key": api_key,
                "results_per_page": num_results,
                "what": query, "sort_by": "relevance",
            },
            headers=HEADERS, timeout=12
        )
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        return []

    jobs = []
    for item in data.get("results", []):
        sal_min = item.get("salary_min")
        sal_max = item.get("salary_max")
        salary  = ""
        if sal_min and sal_max:
            salary = f"${int(sal_min):,} – ${int(sal_max):,}"
        jobs.append(_normalize(
            item.get("title", ""),
            item.get("company", {}).get("display_name", ""),
            _strip_html(item.get("description", "")),
            item.get("location", {}).get("display_name", ""),
            item.get("redirect_url", ""),
            salary,
            "Adzuna"
        ))
    return jobs


# ── Source 4: JSearch / RapidAPI (optional — free key at rapidapi.com) ────────

def fetch_jsearch(query: str = "", num_results: int = 10) -> list[dict]:
    key = os.getenv("RAPIDAPI_KEY", "")
    if not key:
        return []
    try:
        resp = requests.get(
            "https://jsearch.p.rapidapi.com/search",
            params={"query": query, "num_pages": "1", "page": "1"},
            headers={"X-RapidAPI-Key": key, "X-RapidAPI-Host": "jsearch.p.rapidapi.com"},
            timeout=12
        )
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        return []

    jobs = []
    for item in data.get("data", [])[:num_results]:
        sal_min = item.get("job_min_salary")
        sal_max = item.get("job_max_salary")
        salary  = ""
        if sal_min and sal_max:
            salary = f"${int(sal_min):,} – ${int(sal_max):,}/yr"
        jobs.append(_normalize(
            item.get("job_title", ""),
            item.get("employer_name", ""),
            item.get("job_description", "")[:1500],
            item.get("job_city", "") + (", " + item.get("job_state","") if item.get("job_state") else ""),
            item.get("job_apply_link", ""),
            salary,
            "JSearch"
        ))
    return jobs


# ── Main aggregator ───────────────────────────────────────────────────────────

def fetch_jobs(
    query:      str  = "",
    category:   str  = "",
    level:      str  = "",
    include_remote: bool = True,
    num_results: int = 20,
) -> list[dict]:
    """
    Aggregate jobs from all available sources.
    Always tries free sources first (RemoteOK + The Muse).
    Adds paid sources if keys are configured.
    Deduplicates by (title, company).
    """
    all_jobs: list[dict] = []
    per_source = max(10, num_results // 2)

    # Free sources — always available
    if include_remote:
        all_jobs += fetch_remoteok(query=query, num_results=per_source)

    all_jobs += fetch_muse(
        query=query, category=category, level=level, num_results=per_source
    )

    # Optional paid sources
    all_jobs += fetch_adzuna(query=query, num_results=per_source)
    all_jobs += fetch_jsearch(query=query, num_results=per_source)

    # Deduplicate by (title.lower, company.lower)
    seen  = set()
    deduped = []
    for j in all_jobs:
        key = (j["title"].lower()[:40], j["company"].lower()[:40])
        if key not in seen and j["title"] and j["company"]:
            seen.add(key)
            deduped.append(j)

    # Remove jobs with descriptions that are too short to be useful
    deduped = [j for j in deduped if len(j["description"]) > 80]

    return deduped[:num_results]


# Convenience alias used by sidebar search
def fetch_real_jobs(query: str = "software engineer", country: str = "us",
                    num_results: int = 20) -> list[dict]:
    return fetch_jobs(query=query, num_results=num_results)
