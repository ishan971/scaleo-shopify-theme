"""
Minimal DataForSEO HTTP client for Scale-O India keyword research.

Credentials: DATAFORSEO_LOGIN + DATAFORSEO_PASSWORD from repo-root .env
Dashboard: https://app.dataforseo.com/api-access
"""

from __future__ import annotations

import base64
import json
import os
import sys
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]
API_BASE = "https://api.dataforseo.com/v3"

# India (Google Ads / Labs location code)
DEFAULT_LOCATION_CODE = 2356
DEFAULT_LANGUAGE_CODE = "en"


def load_env() -> None:
    load_dotenv(REPO_ROOT / ".env")


def get_credentials() -> tuple[str, str]:
    load_env()
    login = (os.getenv("DATAFORSEO_LOGIN") or "").strip()
    password = (os.getenv("DATAFORSEO_PASSWORD") or "").strip()
    if not login or not password:
        print(
            "Missing DATAFORSEO_LOGIN or DATAFORSEO_PASSWORD in .env\n"
            f"Edit: {REPO_ROOT / '.env'}\n"
            "Get credentials: https://app.dataforseo.com/api-access",
            file=sys.stderr,
        )
        sys.exit(1)
    return login, password


def location_code() -> int:
    load_env()
    raw = (os.getenv("DATAFORSEO_LOCATION_CODE") or str(DEFAULT_LOCATION_CODE)).strip()
    return int(raw)


def language_code() -> str:
    load_env()
    return (os.getenv("DATAFORSEO_LANGUAGE_CODE") or DEFAULT_LANGUAGE_CODE).strip() or "en"


def _auth_header(login: str, password: str) -> dict[str, str]:
    token = base64.b64encode(f"{login}:{password}".encode("utf-8")).decode("ascii")
    return {
        "Authorization": f"Basic {token}",
        "Content-Type": "application/json",
    }


def post(path: str, payload: list[dict[str, Any]]) -> dict[str, Any]:
    login, password = get_credentials()
    url = f"{API_BASE}{path}"
    resp = requests.post(
        url,
        headers=_auth_header(login, password),
        data=json.dumps(payload),
        timeout=120,
    )
    try:
        data = resp.json()
    except Exception:
        print(f"HTTP {resp.status_code}: non-JSON response\n{resp.text[:500]}", file=sys.stderr)
        sys.exit(1)

    if resp.status_code >= 400:
        print(f"HTTP {resp.status_code}: {json.dumps(data, indent=2)[:1200]}", file=sys.stderr)
        sys.exit(1)

    status = data.get("status_code")
    if status not in (20000, None):
        # 20000 = Ok; still return body so caller can inspect task errors
        msg = data.get("status_message", "")
        if status and status >= 40000:
            print(f"DataForSEO error {status}: {msg}", file=sys.stderr)
            sys.exit(1)
    return data


def account_info() -> dict[str, Any]:
    """Cheap auth check — returns balance / account payload."""
    login, password = get_credentials()
    url = f"{API_BASE}/appendix/user_data"
    resp = requests.get(url, headers=_auth_header(login, password), timeout=60)
    data = resp.json()
    if resp.status_code >= 400 or data.get("status_code", 20000) >= 40000:
        print(json.dumps(data, indent=2)[:1500], file=sys.stderr)
        sys.exit(1)
    return data


def search_volume(keywords: list[str], loc: int | None = None, lang: str | None = None) -> dict[str, Any]:
    """
    Google Ads search volume live.
    POST /keywords_data/google_ads/search_volume/live
    Up to 1000 keywords per request; charged per request.
    """
    cleaned = [k.strip().lower() for k in keywords if k and k.strip()]
    if not cleaned:
        raise ValueError("No keywords provided")
    if len(cleaned) > 1000:
        raise ValueError("Max 1000 keywords per volume request")

    task: dict[str, Any] = {
        "keywords": cleaned,
        "location_code": loc if loc is not None else location_code(),
        "language_code": lang if lang is not None else language_code(),
        "sort_by": "search_volume",
    }
    return post("/keywords_data/google_ads/search_volume/live", [task])


def keyword_suggestions(
    seed: str,
    *,
    limit: int = 50,
    loc: int | None = None,
    lang: str | None = None,
    exact_match: bool = False,
) -> dict[str, Any]:
    """
    Labs keyword suggestions live.
    POST /dataforseo_labs/google/keyword_suggestions/live
    """
    seed = seed.strip().lower()
    if not seed:
        raise ValueError("Empty seed")

    task: dict[str, Any] = {
        "keyword": seed,
        "location_code": loc if loc is not None else location_code(),
        "language_code": lang if lang is not None else language_code(),
        "include_seed_keyword": True,
        "include_serp_info": False,
        "exact_match": exact_match,
        "limit": max(1, min(limit, 1000)),
        "order_by": ["keyword_info.search_volume,desc"],
    }
    return post("/dataforseo_labs/google/keyword_suggestions/live", [task])


def serp_organic(keyword: str, *, depth: int = 10, loc: int | None = None, lang: str | None = None) -> dict[str, Any]:
    """
    Google organic SERP live advanced (costs more — use sparingly).
    POST /serp/google/organic/live/advanced
    """
    keyword = keyword.strip()
    if not keyword:
        raise ValueError("Empty keyword")

    task: dict[str, Any] = {
        "keyword": keyword,
        "location_code": loc if loc is not None else location_code(),
        "language_code": lang if lang is not None else language_code(),
        "device": "desktop",
        "os": "windows",
        "depth": max(10, min(depth, 100)),
    }
    return post("/serp/google/organic/live/advanced", [task])
