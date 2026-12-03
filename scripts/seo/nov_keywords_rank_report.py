"""
November 12 primaries: India volume + competition + intent + Scale-O SERP rank.
Original DataForSEO data only.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from dataforseo_client import post, search_volume, serp_organic, location_code, language_code

REPO = Path(__file__).resolve().parents[2]
OUT_DIR = REPO / "docs" / "December" / "Report"

KEYWORDS = [
    "hard water stains before diwali",
    "what causes hard water stains",
    "does hard water damage pipes",
    "how to choose water softener for home",
    "water softener for new house",
    "hard water toilet stains",
    "is hard water bad for plants",
    "salt free water softener disadvantages",
    "hard water vs soft water for drinking",
    "indore hard water",
    "coimbatore hard water",
    "lucknow hard water",
]

EXPECTED_HANDLE = {
    "hard water stains before diwali": "hard-water-stains-before-diwali",
    "what causes hard water stains": "what-causes-hard-water-stains",
    "does hard water damage pipes": "does-hard-water-damage-pipes",
    "how to choose water softener for home": "how-to-choose-water-softener-for-home",
    "water softener for new house": "water-softener-for-new-house",
    "hard water toilet stains": "hard-water-toilet-stains",
    "is hard water bad for plants": "is-hard-water-bad-for-plants",
    "salt free water softener disadvantages": "salt-free-water-softener-disadvantages",
    "hard water vs soft water for drinking": "hard-water-vs-soft-water-for-drinking",
    "indore hard water": "indore-hard-water",
    "coimbatore hard water": "coimbatore-hard-water",
    "lucknow hard water": "lucknow-hard-water",
}


def volume_band(sv: int | None) -> str:
    if sv is None:
        return "unknown"
    if sv >= 1500:
        return "High"
    if sv >= 400:
        return "Medium"
    if sv >= 80:
        return "Low-Med"
    return "Low"


def priority_label(sv: int | None, competition: str | None, c_index: int | None) -> str:
    """Simple priority from volume + competition (not a guess of ranking)."""
    band = volume_band(sv)
    comp = (competition or "").lower()
    idx = c_index if isinstance(c_index, int) else 50
    if band in ("High", "Medium") and (comp in ("low", "medium") or idx <= 50):
        return "High"
    if band in ("Medium", "Low-Med"):
        return "Medium"
    if band == "High":
        return "High"
    return "Low"


def fetch_intent(keywords: list[str]) -> dict[str, dict]:
    """POST /dataforseo_labs/google/search_intent/live"""
    task = {
        "keywords": keywords,
        "language_code": language_code(),
    }
    raw = post("/dataforseo_labs/google/search_intent/live", [task])
    out: dict[str, dict] = {}
    for task_block in raw.get("tasks") or []:
        for block in task_block.get("result") or []:
            for item in block.get("items") or []:
                kw = (item.get("keyword") or "").lower()
                info = item.get("keyword_intent") or {}
                secondary = item.get("secondary_keyword_intents") or []
                out[kw] = {
                    "main_intent": info.get("label") or info.get("name") or info.get("intent"),
                    "main_intent_probability": info.get("probability"),
                    "secondary_intents": [
                        {
                            "label": s.get("label") or s.get("name") or s.get("intent"),
                            "probability": s.get("probability"),
                        }
                        for s in secondary
                    ],
                    "raw_item": item,
                }
    return out, raw


def find_scaleo_rank(serp_raw: dict) -> dict:
    """Find best scale-o.com organic position in SERP result."""
    best = {
        "rank_absolute": None,
        "rank_group": None,
        "url": None,
        "title": None,
        "in_top": None,
    }
    depth_checked = 0
    for task in serp_raw.get("tasks") or []:
        for block in task.get("result") or []:
            items = block.get("items") or []
            depth_checked = max(depth_checked, block.get("se_results_count") or 0)
            for item in items:
                if item.get("type") != "organic":
                    continue
                domain = (item.get("domain") or "").lower()
                url = (item.get("url") or "").lower()
                if "scale-o.com" in domain or "scale-o.com" in url:
                    rank = item.get("rank_absolute")
                    if best["rank_absolute"] is None or (rank is not None and rank < best["rank_absolute"]):
                        best = {
                            "rank_absolute": rank,
                            "rank_group": item.get("rank_group"),
                            "url": item.get("url"),
                            "title": item.get("title"),
                            "in_top": True,
                        }
    if best["rank_absolute"] is None:
        best["in_top"] = False
        # depth used
        for task in serp_raw.get("tasks") or []:
            for block in task.get("result") or []:
                best["serp_depth_requested"] = (serp_raw.get("tasks") or [{}])[0].get("data", {}).get("depth")
                best["organic_count_returned"] = sum(
                    1 for it in (block.get("items") or []) if it.get("type") == "organic"
                )
    return best


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fetched = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    loc = location_code()
    lang = language_code()

    print(f"Location {loc} / {lang} · {len(KEYWORDS)} keywords")
    print("1) Search volume…")
    vol_raw = search_volume(KEYWORDS)
    vol_by_kw: dict[str, dict] = {}
    for task in vol_raw.get("tasks") or []:
        for item in task.get("result") or []:
            kw = (item.get("keyword") or "").lower()
            vol_by_kw[kw] = item

    print("2) Search intent…")
    intent_by_kw, intent_raw = fetch_intent(KEYWORDS)

    print("3) SERP ranks for scale-o.com (depth 20 each)…")
    serp_bundle: dict[str, dict] = {}
    rows: list[dict] = []

    for i, kw in enumerate(KEYWORDS, 1):
        print(f"   [{i}/{len(KEYWORDS)}] {kw}")
        serp_raw = serp_organic(kw, depth=20)
        scaleo = find_scaleo_rank(serp_raw)
        serp_bundle[kw] = {"raw_cost": serp_raw.get("cost"), "scaleo": scaleo, "task_id": (serp_raw.get("tasks") or [{}])[0].get("id")}

        v = vol_by_kw.get(kw.lower()) or {}
        intent = intent_by_kw.get(kw.lower()) or {}
        sv = v.get("search_volume")
        competition = v.get("competition")
        c_index = v.get("competition_index")
        rank = scaleo.get("rank_absolute")

        rows.append(
            {
                "keyword": kw,
                "search_volume": sv,
                "volume_band": volume_band(sv),
                "priority": priority_label(sv, competition, c_index),
                "competition": competition,
                "competition_index": c_index,
                "cpc": v.get("cpc"),
                "main_intent": intent.get("main_intent"),
                "main_intent_probability": intent.get("main_intent_probability"),
                "secondary_intents": intent.get("secondary_intents"),
                "scaleo_rank_absolute": rank if rank is not None else "not in top 20",
                "scaleo_rank_group": scaleo.get("rank_group"),
                "scaleo_url": scaleo.get("url"),
                "scaleo_title": scaleo.get("title"),
                "expected_handle": EXPECTED_HANDLE.get(kw),
            }
        )

    # Sort by volume desc for list; keep table also by original order
    by_volume = sorted(rows, key=lambda r: (r["search_volume"] is None, -(r["search_volume"] or 0)))

    raw_out = {
        "fetched_at": fetched,
        "location_code": loc,
        "language_code": lang,
        "domain_checked": "scale-o.com",
        "serp_depth": 20,
        "volume_raw": vol_raw,
        "intent_raw": intent_raw,
        "serp_scaleo": {k: {"cost": v["raw_cost"], "task_id": v["task_id"], "scaleo": v["scaleo"]} for k, v in serp_bundle.items()},
        "rows": rows,
    }
    json_path = OUT_DIR / "scale-o-nov-keywords-dataforseo.json"
    json_path.write_text(json.dumps(raw_out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Markdown report
    lines = [
        "# Scale-O · November primary keywords (DataForSEO India)",
        "",
        f"**Fetched:** {fetched}  ",
        f"**Location:** India (`{loc}`) · Language: `{lang}`  ",
        f"**Domain checked for ranking:** `scale-o.com`  ",
        f"**SERP depth:** top **20** organic results per keyword  ",
        "**Rule:** Original API values only. Priority = volume band + competition heuristic on those numbers.",
        "",
        "---",
        "",
        "## Keyword list · volume / priority / competition / intent / Scale-O rank",
        "",
        "| # | Primary keyword | Search volume | Priority | Competition | Comp. index | CPC (USD) | Intent | Scale-O rank # |",
        "|---|---|---:|---|---|---:|---:|---|---:|",
    ]
    for i, r in enumerate(rows, 1):
        intent = r["main_intent"] or "—"
        rank = r["scaleo_rank_absolute"]
        lines.append(
            f"| {i} | {r['keyword']} | {r['search_volume'] if r['search_volume'] is not None else '—'} | "
            f"{r['priority']} | {r['competition'] or '—'} | "
            f"{r['competition_index'] if r['competition_index'] is not None else '—'} | "
            f"{r['cpc'] if r['cpc'] is not None else '—'} | {intent} | {rank} |"
        )

    lines += [
        "",
        "### Sorted by search volume (high → low)",
        "",
        "| Primary keyword | Vol | Priority | Competition | Intent | Scale-O rank # |",
        "|---|---:|---|---|---|---:|",
    ]
    for r in by_volume:
        lines.append(
            f"| {r['keyword']} | {r['search_volume'] if r['search_volume'] is not None else '—'} | "
            f"{r['priority']} | {r['competition'] or '—'} | {r['main_intent'] or '—'} | "
            f"{r['scaleo_rank_absolute']} |"
        )

    lines += [
        "",
        "---",
        "",
        "## Search rankings detail (Scale-O)",
        "",
        "| Keyword | Rank # | Rank group | Ranking URL | Title |",
        "|---|---:|---:|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['keyword']} | {r['scaleo_rank_absolute']} | "
            f"{r['scaleo_rank_group'] if r['scaleo_rank_group'] is not None else '—'} | "
            f"{r['scaleo_url'] or '—'} | {(r['scaleo_title'] or '—').replace('|', '/')} |"
        )

    lines += [
        "",
        "---",
        "",
        "## Intent detail",
        "",
        "| Keyword | Main intent | Probability | Secondary |",
        "|---|---|---:|---|",
    ]
    for r in rows:
        secs = r.get("secondary_intents") or []
        sec_txt = ", ".join(
            f"{s.get('label')} ({s.get('probability')})" for s in secs if s.get("label")
        ) or "—"
        lines.append(
            f"| {r['keyword']} | {r['main_intent'] or '—'} | "
            f"{r['main_intent_probability'] if r['main_intent_probability'] is not None else '—'} | {sec_txt} |"
        )

    lines += [
        "",
        "---",
        "",
        "## How to read",
        "",
        "| Column | Meaning |",
        "|---|---|",
        "| Search volume | Google Ads monthly searches (India), DataForSEO |",
        "| Priority | High / Medium / Low from volume band + competition (local plan heuristic) |",
        "| Competition | Google Ads competition level (`LOW` / `MEDIUM` / `HIGH`) |",
        "| Comp. index | 0–100 Ads competition index |",
        "| Intent | DataForSEO Labs search intent label |",
        "| Scale-O rank # | Organic position of `scale-o.com` in India Google SERP (desktop). `not in top 20` = not found in first 20 results |",
        "",
        f"**Volume API cost (USD):** {vol_raw.get('cost')}  ",
        f"**Intent API cost (USD):** {intent_raw.get('cost')}  ",
        f"**SERP costs:** see JSON `serp_scaleo`  ",
        "",
        f"Raw JSON: `{json_path.name}`",
        "",
    ]

    md_path = OUT_DIR / "scale-o-nov-keywords-dataforseo.md"
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nWrote {md_path}")
    print(f"Wrote {json_path}")
    print("\nQuick ranks:")
    for r in rows:
        print(f"  {r['scaleo_rank_absolute']!s:>14}  vol={r['search_volume']!s:>5}  {r['keyword']}")


if __name__ == "__main__":
    main()
