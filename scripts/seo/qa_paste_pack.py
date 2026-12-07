"""
QA a Scale-O blog paste pack against the blog-writing rule.

Usage:
  py -3 scripts/seo/qa_paste_pack.py <paste-pack.md> --check-links

Reads primary, secondaries, SEO title and meta from the pack itself.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from check_links import check


def field(raw: str, label: str) -> str:
    m = re.search(rf"\*\*{re.escape(label)}\*\*\s*\|\s*(.+?)\s*\|\s*$", raw, re.M)
    return m.group(1).replace("\\|", "|").strip() if m else ""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pack")
    ap.add_argument("--check-links", action="store_true")
    args = ap.parse_args()

    raw = Path(args.pack).read_text(encoding="utf-8")
    m = re.search(r"```html\n(.*?)```", raw, re.S)
    if not m:
        sys.exit("No ```html block found")
    html = m.group(1)
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()
    words = text.split()

    primary = re.search(r"\*\*Primary keyword:\*\*\s*(.+)", raw).group(1).strip()
    secondaries = [
        s.strip()
        for s in re.search(r"\*\*Secondary:\*\*\s*(.+)", raw).group(1).split(";")
        if s.strip()
    ]
    title = field(raw, "SEO page title")
    meta = field(raw, "SEO description")

    pk_hits = len(re.findall(re.escape(primary), html, re.I))
    h2s = re.findall(r"<h2>(.*?)</h2>", html, re.S)
    pk_h2 = sum(1 for h in h2s if primary.lower() in h.lower())
    first100 = " ".join(words[:100]).lower()

    def ok(cond: bool) -> str:
        return "PASS" if cond else "FAIL"

    print(f"Primary: {primary}")
    print(f"{ok(len(words) >= 3000)}  Body words: {len(words)}")
    print(f"{ok(raw.count(chr(0x2014)) == 0)}  Em dashes (whole file): {raw.count(chr(0x2014))}")
    print(f"{ok(6 <= pk_hits <= 8)}  Exact primary in body: {pk_hits}")
    print(f"{ok(primary.lower() in first100)}  Primary in first 100 words")
    print(f"{ok(pk_h2 >= 2)}  Primary in H2s: {pk_h2}")
    print(f"{ok(45 <= len(title) <= 60)}  SEO title {len(title)} chars: {title}")
    print(f"{ok(145 <= len(meta) <= 160)}  Meta {len(meta)} chars")
    print(f"{ok(meta.lower().startswith(primary.lower()))}  Meta starts with primary")
    for s in secondaries:
        n = len(re.findall(re.escape(s), html, re.I))
        print(f"{ok(n >= 1)}  Secondary '{s}': {n}")

    if args.check_links:
        links = sorted(set(re.findall(r'href="([^"]+)"', html)))
        print(f"\nChecking {len(links)} unique links...")
        for link in links:
            url = f"https://scale-o.com{link}" if link.startswith("/") else link
            print("  " + check(url), flush=True)


if __name__ == "__main__":
    main()
