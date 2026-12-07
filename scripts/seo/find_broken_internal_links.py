"""
Scan live Scale-O blog articles for internal links that return 404.

Article list comes from the blog Atom feed plus any handles passed on the command line.
Usage: py -3 scripts/seo/find_broken_internal_links.py [extra-handle ...]
"""

from __future__ import annotations

import re
import sys
import time
from collections import defaultdict

import requests

from check_links import HEADERS

BASE = "https://scale-o.com"


def get(url: str) -> requests.Response:
    for wait in (0, 10, 30, 60):
        time.sleep(wait or 1.5)
        r = requests.get(url, headers=HEADERS, timeout=30)
        if r.status_code != 429:
            return r
    return r


def live_articles(extra: list[str]) -> list[str]:
    feed = requests.get(f"{BASE}/blogs/articles.atom", headers=HEADERS, timeout=30).text
    handles = set(re.findall(r"/blogs/articles/([a-z0-9-]+)", feed))
    handles.update(extra)
    return sorted(handles)


def internal_links(html: str) -> set[str]:
    body = html.split('class="article', 1)[-1]
    paths = re.findall(r'href="(?:https://scale-o\.com)?(/(?:blogs|pages|products|collections)/[^"#?]+)"', body)
    return {p.rstrip("/") for p in paths}


def main() -> None:
    articles = live_articles(sys.argv[1:])
    print(f"Scanning {len(articles)} articles...")
    status: dict[str, int] = {}
    broken_in: dict[str, list[str]] = defaultdict(list)

    for handle in articles:
        page = get(f"{BASE}/blogs/articles/{handle}")
        if page.status_code != 200:
            print(f"  article {handle}: HTTP {page.status_code}")
            continue
        for path in internal_links(page.text):
            if path not in status:
                status[path] = get(BASE + path).status_code
            if status[path] == 404:
                broken_in[path].append(handle)

    if not broken_in:
        print("No broken internal links found.")
        return
    print("\nBroken internal links (404) and the live articles that contain them:")
    for path, pages in sorted(broken_in.items(), key=lambda kv: -len(kv[1])):
        print(f"\n{path}  ({len(pages)} articles)")
        for p in pages:
            print(f"  - {p}")


if __name__ == "__main__":
    main()
