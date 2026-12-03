"""
Fetch DataForSEO Backlinks Summary for a domain and write original JSON + MD.
No estimates. Uses field `rank` as DataForSEO authority score.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from dataforseo_client import post

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "docs" / "December" / "Report"
TARGET = "scale-o.com"


def fetch(rank_scale: str) -> dict:
    payload = [
        {
            "target": TARGET,
            "include_subdomains": True,
            "exclude_internal_backlinks": True,
            "include_indirect_links": True,
            "backlinks_status_type": "live",
            "rank_scale": rank_scale,
        }
    ]
    return post("/backlinks/summary/live", payload)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    r1000 = fetch("one_thousand")
    r100 = fetch("one_hundred")

    path1000 = OUT_DIR / "scale-o-domain-authority-dataforseo-rank1000.json"
    path100 = OUT_DIR / "scale-o-domain-authority-dataforseo-rank100.json"
    path1000.write_text(json.dumps(r1000, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    path100.write_text(json.dumps(r100, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    res = r1000["tasks"][0]["result"][0]
    res100 = r100["tasks"][0]["result"][0]
    fetched = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    payload_shown = [
        {
            "target": TARGET,
            "include_subdomains": True,
            "exclude_internal_backlinks": True,
            "include_indirect_links": True,
            "backlinks_status_type": "live",
            "rank_scale": "one_thousand",
        }
    ]

    md = f"""# Scale-O domain authority (DataForSEO original)

**Target:** `{TARGET}`  
**Source:** DataForSEO Backlinks API · `POST /v3/backlinks/summary/live`  
**Fetched:** {fetched}  
**Rule:** Values below are copied from the live API response. No Moz DA / Ahrefs DR. No estimates.

**Docs:** https://docs.dataforseo.com/v3/backlinks/summary/live/

---

## Authority score (use this)

| Metric | Field | Value | Scale |
|---|---|---|---|
| **DataForSEO Rank** | `rank` | **{res["rank"]}** | 0–1000 (`rank_scale=one_thousand`) |
| **DataForSEO Rank** | `rank` | **{res100["rank"]}** | 0–100 (`rank_scale=one_hundred`) |

These are the same authority signal on two display scales from DataForSEO. They are **not** Moz Domain Authority.

---

## Supporting backlink fields (same response)

| Field | Value |
|---|---|
| `target` | `{res["target"]}` |
| `first_seen` | `{res["first_seen"]}` |
| `lost_date` | `{res.get("lost_date")}` |
| `backlinks` | {res["backlinks"]} |
| `backlinks_spam_score` | {res["backlinks_spam_score"]} |
| `crawled_pages` | {res["crawled_pages"]} |
| `referring_domains` | {res["referring_domains"]} |
| `referring_domains_nofollow` | {res["referring_domains_nofollow"]} |
| `referring_main_domains` | {res["referring_main_domains"]} |
| `referring_main_domains_nofollow` | {res["referring_main_domains_nofollow"]} |
| `referring_ips` | {res["referring_ips"]} |
| `referring_subnets` | {res["referring_subnets"]} |
| `referring_pages` | {res["referring_pages"]} |
| `referring_pages_nofollow` | {res["referring_pages_nofollow"]} |
| `broken_backlinks` | {res["broken_backlinks"]} |
| `broken_pages` | {res["broken_pages"]} |
| `internal_links_count` | {res["internal_links_count"]} |
| `external_links_count` | {res["external_links_count"]} |

### `info` block

| Field | Value |
|---|---|
| `server` | `{res["info"].get("server")}` |
| `cms` | `{res["info"].get("cms")}` |
| `platform_type` | {json.dumps(res["info"].get("platform_type"))} |
| `ip_address` | `{res["info"].get("ip_address")}` |
| `country` | `{res["info"].get("country")}` |
| `is_ip` | {res["info"].get("is_ip")} |
| `target_spam_score` | {res["info"].get("target_spam_score")} |

### Referring breakdowns (original objects)

**`referring_links_tld`**

```json
{json.dumps(res.get("referring_links_tld"), indent=2)}
```

**`referring_links_types`**

```json
{json.dumps(res.get("referring_links_types"), indent=2)}
```

**`referring_links_attributes`**

```json
{json.dumps(res.get("referring_links_attributes"), indent=2)}
```

**`referring_links_platform_types`**

```json
{json.dumps(res.get("referring_links_platform_types"), indent=2)}
```

**`referring_links_semantic_locations`**

```json
{json.dumps(res.get("referring_links_semantic_locations"), indent=2)}
```

**`referring_links_countries`**

```json
{json.dumps(res.get("referring_links_countries"), indent=2)}
```

---

## Request used

```json
{json.dumps(payload_shown, indent=2)}
```

Second call identical except `"rank_scale": "one_hundred"`.

---

## API cost / task ids (from responses)

| Call | `tasks[0].id` | `cost` (USD) | `status_code` |
|---|---|---|---|
| rank 0–1000 | `{r1000["tasks"][0]["id"]}` | {r1000.get("cost")} | {r1000.get("status_code")} |
| rank 0–100 | `{r100["tasks"][0]["id"]}` | {r100.get("cost")} | {r100.get("status_code")} |

---

## Full original JSON files

- `{path1000.name}` (primary, 0–1000)
- `{path100.name}` (0–100 scale)

Full body of the 0–1000 call:

```json
{json.dumps(r1000, indent=2, ensure_ascii=False)}
```
"""

    md_path = OUT_DIR / "scale-o-domain-authority-dataforseo.md"
    md_path.write_text(md, encoding="utf-8")
    print(f"Wrote {md_path}")
    print(f"Wrote {path1000}")
    print(f"Wrote {path100}")
    print(f"rank_1000={res['rank']} rank_100={res100['rank']}")


if __name__ == "__main__":
    main()
