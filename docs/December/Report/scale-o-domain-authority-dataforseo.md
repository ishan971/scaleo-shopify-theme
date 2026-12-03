# Scale-O domain authority (DataForSEO original)

**Target:** `scale-o.com`  
**Source:** DataForSEO Backlinks API · `POST /v3/backlinks/summary/live`  
**Fetched:** 2026-12-03 09:18 UTC  
**Rule:** Values below are copied from the live API response. No Moz DA / Ahrefs DR. No estimates.

**Docs:** https://docs.dataforseo.com/v3/backlinks/summary/live/

---

## Authority score (use this)

| Metric | Field | Value | Scale |
|---|---|---|---|
| **DataForSEO Rank** | `rank` | **51** | 0–1000 (`rank_scale=one_thousand`) |
| **DataForSEO Rank** | `rank` | **8** | 0–100 (`rank_scale=one_hundred`) |

These are the same authority signal on two display scales from DataForSEO. They are **not** Moz Domain Authority.

---

## Supporting backlink fields (same response)

| Field | Value |
|---|---|
| `target` | `scale-o.com` |
| `first_seen` | `2023-10-14 21:02:52 +00:00` |
| `lost_date` | `None` |
| `backlinks` | 136 |
| `backlinks_spam_score` | 49 |
| `crawled_pages` | 302 |
| `referring_domains` | 107 |
| `referring_domains_nofollow` | 15 |
| `referring_main_domains` | 96 |
| `referring_main_domains_nofollow` | 15 |
| `referring_ips` | 83 |
| `referring_subnets` | 71 |
| `referring_pages` | 134 |
| `referring_pages_nofollow` | 17 |
| `broken_backlinks` | 0 |
| `broken_pages` | 12 |
| `internal_links_count` | 8725 |
| `external_links_count` | 1897 |

### `info` block

| Field | Value |
|---|---|
| `server` | `cloudflare` |
| `cms` | `None` |
| `platform_type` | ["organization"] |
| `ip_address` | `23.227.38.65` |
| `country` | `IN` |
| `is_ip` | False |
| `target_spam_score` | 0 |

### Referring breakdowns (original objects)

**`referring_links_tld`**

```json
{
  "com": 45,
  "in": 22,
  "shop": 17,
  "online": 14,
  "site": 4,
  "eu": 3,
  "info": 3,
  "xyz": 2,
  "org": 2,
  "pages.dev": 2
}
```

**`referring_links_types`**

```json
{
  "anchor": 110,
  "image": 22,
  "redirect": 2
}
```

**`referring_links_attributes`**

```json
{
  "noopener": 103,
  "nofollow": 17,
  "noreferrer": 3
}
```

**`referring_links_platform_types`**

```json
{
  "unknown": 91,
  "organization": 25,
  "blogs": 16,
  "cms": 16
}
```

**`referring_links_semantic_locations`**

```json
{
  "": 80,
  "main": 27,
  "figure": 22,
  "article": 3,
  "section": 2
}
```

**`referring_links_countries`**

```json
{
  "": 103,
  "IN": 25,
  "US": 3,
  "CO": 2,
  "DE": 1
}
```

---

## Request used

```json
[
  {
    "target": "scale-o.com",
    "include_subdomains": true,
    "exclude_internal_backlinks": true,
    "include_indirect_links": true,
    "backlinks_status_type": "live",
    "rank_scale": "one_thousand"
  }
]
```

Second call identical except `"rank_scale": "one_hundred"`.

---

## API cost / task ids (from responses)

| Call | `tasks[0].id` | `cost` (USD) | `status_code` |
|---|---|---|---|
| rank 0–1000 | `12030916-1113-0265-0000-bcbd74e9820f` | 0.024036 | 20000 |
| rank 0–100 | `12030916-1113-0265-0000-2af6f7ddad79` | 0.024036 | 20000 |

---

## Full original JSON files

- `scale-o-domain-authority-dataforseo-rank1000.json` (primary, 0–1000)
- `scale-o-domain-authority-dataforseo-rank100.json` (0–100 scale)

Full body of the 0–1000 call:

```json
{
  "version": "0.1.20261117",
  "status_code": 20000,
  "status_message": "Ok.",
  "time": "0.0437 sec.",
  "cost": 0.024036,
  "tasks_count": 1,
  "tasks_error": 0,
  "tasks": [
    {
      "id": "12030916-1113-0265-0000-bcbd74e9820f",
      "status_code": 20000,
      "status_message": "Ok.",
      "time": "0.0073 sec.",
      "cost": 0.024036,
      "result_count": 1,
      "path": [
        "v3",
        "backlinks",
        "summary",
        "live"
      ],
      "data": {
        "api": "backlinks",
        "function": "summary",
        "target": "scale-o.com",
        "include_subdomains": true,
        "exclude_internal_backlinks": true,
        "include_indirect_links": true,
        "backlinks_status_type": "live",
        "rank_scale": "one_thousand"
      },
      "result": [
        {
          "target": "scale-o.com",
          "first_seen": "2023-10-14 21:02:52 +00:00",
          "lost_date": null,
          "rank": 51,
          "backlinks": 136,
          "backlinks_spam_score": 49,
          "crawled_pages": 302,
          "info": {
            "server": "cloudflare",
            "cms": null,
            "platform_type": [
              "organization"
            ],
            "ip_address": "23.227.38.65",
            "country": "IN",
            "is_ip": false,
            "target_spam_score": 0
          },
          "internal_links_count": 8725,
          "external_links_count": 1897,
          "broken_backlinks": 0,
          "broken_pages": 12,
          "referring_domains": 107,
          "referring_domains_nofollow": 15,
          "referring_main_domains": 96,
          "referring_main_domains_nofollow": 15,
          "referring_ips": 83,
          "referring_subnets": 71,
          "referring_pages": 134,
          "referring_pages_nofollow": 17,
          "referring_links_tld": {
            "com": 45,
            "in": 22,
            "shop": 17,
            "online": 14,
            "site": 4,
            "eu": 3,
            "info": 3,
            "xyz": 2,
            "org": 2,
            "pages.dev": 2
          },
          "referring_links_types": {
            "anchor": 110,
            "image": 22,
            "redirect": 2
          },
          "referring_links_attributes": {
            "noopener": 103,
            "nofollow": 17,
            "noreferrer": 3
          },
          "referring_links_platform_types": {
            "unknown": 91,
            "organization": 25,
            "blogs": 16,
            "cms": 16
          },
          "referring_links_semantic_locations": {
            "": 80,
            "main": 27,
            "figure": 22,
            "article": 3,
            "section": 2
          },
          "referring_links_countries": {
            "": 103,
            "IN": 25,
            "US": 3,
            "CO": 2,
            "DE": 1
          }
        }
      ]
    }
  ]
}
```
