"""Check link status with browser-like headers. Usage: py -3 check_links.py url1 url2 ..."""

from __future__ import annotations

import sys

import requests

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-IN,en;q=0.9",
}


def check(url: str) -> str:
    try:
        r = requests.get(url, headers=HEADERS, timeout=25, allow_redirects=True)
        final = r.url if r.url != url else ""
        return f"{r.status_code}  {url}" + (f"  -> {final}" if final else "")
    except Exception as exc:
        return f"ERR  {url}  ({type(exc).__name__})"


if __name__ == "__main__":
    for u in sys.argv[1:]:
        print(check(u), flush=True)
