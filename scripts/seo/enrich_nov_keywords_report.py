"""Enrich November keyword report with Labs volume where Ads is null."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "docs" / "December" / "Report"


def band(sv):
    if sv is None:
        return "unknown"
    if sv >= 1500:
        return "High"
    if sv >= 400:
        return "Medium"
    if sv >= 80:
        return "Low-Med"
    return "Low"


def priority(sv, competition, c_index):
    b = band(sv)
    comp = (competition or "").lower() if isinstance(competition, str) else ""
    idx = c_index if isinstance(c_index, int) else None
    if b in ("High", "Medium") and (comp in ("low", "medium") or (idx is not None and idx <= 50)):
        return "High"
    if b in ("Medium", "Low-Med"):
        return "Medium"
    if b == "High":
        return "High"
    if b == "Low":
        return "Low"
    return "Low"


def main() -> None:
    main_data = json.loads((OUT / "scale-o-nov-keywords-dataforseo.json").read_text(encoding="utf-8"))
    overview = json.loads((OUT / "_tmp_overview.json").read_text(encoding="utf-8"))
    ranked = json.loads((OUT / "_tmp_ranked.json").read_text(encoding="utf-8"))

    labs = {}
    for t in overview.get("tasks") or []:
        for block in t.get("result") or []:
            for item in block.get("items") or []:
                kw = (item.get("keyword") or "").lower()
                ki = item.get("keyword_info") or {}
                si = item.get("search_intent_info") or {}
                labs[kw] = {
                    "search_volume": ki.get("search_volume"),
                    "competition": ki.get("competition"),
                    "competition_level": ki.get("competition_level"),
                    "cpc": ki.get("cpc"),
                    "main_intent": si.get("main_intent"),
                }

    rows = []
    for r in main_data["rows"]:
        kw = r["keyword"].lower()
        ads_sv = r["search_volume"]
        lab = labs.get(kw) or {}
        sv = ads_sv if ads_sv is not None else lab.get("search_volume")
        if ads_sv is not None:
            vol_source = "Google Ads"
        elif lab.get("search_volume") is not None:
            vol_source = "Labs"
        else:
            vol_source = "no data"
        competition = r["competition"] or lab.get("competition_level")
        c_index = r["competition_index"]
        if c_index is None and isinstance(lab.get("competition"), (int, float)):
            c_index = int(round(float(lab["competition"]) * 100))
        cpc = r["cpc"] if r["cpc"] is not None else lab.get("cpc")
        intent = r["main_intent"] or lab.get("main_intent")
        rows.append(
            {
                **r,
                "search_volume": sv,
                "volume_source": vol_source,
                "ads_search_volume": ads_sv,
                "labs_search_volume": lab.get("search_volume"),
                "volume_band": band(sv),
                "priority": priority(sv, competition, c_index),
                "competition": competition,
                "competition_index": c_index,
                "cpc": cpc,
                "main_intent": intent,
            }
        )

    main_data["labs_overview"] = {
        "cost": overview.get("cost"),
        "items": labs,
        "note": "Labs keyword_overview returned only keywords present in Labs DB (5 of 12).",
    }
    main_data["labs_ranked_keywords_filter"] = {
        "cost": ranked.get("cost"),
        "total_matched": 0,
        "note": "No exact matches for these 12 keywords in Labs ranked_keywords for scale-o.com (India/en).",
    }
    main_data["rows_enriched"] = rows
    main_data["fetched_at_enriched"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    (OUT / "scale-o-nov-keywords-dataforseo.json").write_text(
        json.dumps(main_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    fetched = main_data["fetched_at_enriched"]
    loc = main_data["location_code"]
    lang = main_data["language_code"]
    by_vol = sorted(rows, key=lambda x: (x["search_volume"] is None, -(x["search_volume"] or 0)))

    lines: list[str] = []
    a = lines.append
    a("# Scale-O · November primary keywords (DataForSEO India)")
    a("")
    a(f"**Fetched:** {main_data['fetched_at']} (enriched {fetched})  ")
    a(f"**Location:** India (`{loc}`) · Language: `{lang}`  ")
    a("**Domain checked:** `scale-o.com`  ")
    a("**SERP depth:** top **20** organic (desktop)  ")
    a("**Rule:** Original DataForSEO values only. `null` / no data means the API returned no volume for that keyword.")
    a("")
    a("---")
    a("")
    a("## Master table · volume / priority / competition / intent / Scale-O rank #")
    a("")
    a("| # | Primary keyword | Search volume | Vol source | Priority | Competition | Comp. index | CPC USD | Intent | Scale-O rank # |")
    a("|---|---|---:|---|---|---|---:|---:|---|---|")
    for i, r in enumerate(rows, 1):
        sv = r["search_volume"] if r["search_volume"] is not None else "null"
        ci = r["competition_index"] if r["competition_index"] is not None else "null"
        cpc = r["cpc"] if r["cpc"] is not None else "null"
        a(
            f"| {i} | {r['keyword']} | {sv} | {r['volume_source']} | {r['priority']} | "
            f"{r['competition'] or 'null'} | {ci} | {cpc} | {r['main_intent'] or 'null'} | "
            f"{r['scaleo_rank_absolute']} |"
        )

    a("")
    a("### Sorted by search volume")
    a("")
    a("| Primary keyword | Vol | Priority | Competition | Intent | Scale-O rank # |")
    a("|---|---:|---|---|---|---|")
    for r in by_vol:
        sv = r["search_volume"] if r["search_volume"] is not None else "null"
        a(
            f"| {r['keyword']} | {sv} | {r['priority']} | {r['competition'] or 'null'} | "
            f"{r['main_intent'] or 'null'} | {r['scaleo_rank_absolute']} |"
        )

    a("")
    a("---")
    a("")
    a("## Search rankings (number)")
    a("")
    a("Checked live India Google organic SERP for each keyword. Looking for any `scale-o.com` URL.")
    a("")
    a("| Keyword | Scale-O rank # | Ranking URL |")
    a("|---|---|---|")
    for r in rows:
        a(f"| {r['keyword']} | **{r['scaleo_rank_absolute']}** | {r['scaleo_url'] or '—'} |")
    a("")
    a(
        "**Also checked:** DataForSEO Labs `ranked_keywords` for `scale-o.com` filtered to these 12 exact keywords → **0 matches** (India/en)."
    )
    a("")
    a("---")
    a("")
    a("## Intent")
    a("")
    a("| Keyword | Intent | Probability |")
    a("|---|---|---:|")
    for r in main_data["rows"]:
        prob = r["main_intent_probability"]
        a(
            f"| {r['keyword']} | **{r['main_intent'] or 'null'}** | "
            f"{prob if prob is not None else 'null'} |"
        )
    a("")
    a("---")
    a("")
    a("## How to read")
    a("")
    a("| Field | Meaning |")
    a("|---|---|")
    a("| Search volume | Monthly searches India. Prefer Google Ads; if Ads = null, Labs volume used when available |")
    a("| Vol source | Which DataForSEO dataset supplied volume |")
    a("| Priority | High / Medium / Low from volume band + competition (plan heuristic on API numbers) |")
    a("| Competition | Ads/Labs competition level |")
    a("| Intent | DataForSEO Labs search intent |")
    a("| Scale-O rank # | Organic position number. **not in top 20** = not found in first 20 results |")
    a("")
    a(f"Volume (Ads) cost USD: {main_data['volume_raw'].get('cost')}  ")
    a(f"Intent cost USD: {main_data['intent_raw'].get('cost')}  ")
    a(f"Labs overview cost USD: {overview.get('cost')}  ")
    a(f"Labs ranked filter cost USD: {ranked.get('cost')}  ")
    a("SERP: 12 x live organic calls (see JSON).")
    a("")
    a("Raw JSON: `scale-o-nov-keywords-dataforseo.json`")
    a("")

    (OUT / "scale-o-nov-keywords-dataforseo.md").write_text("\n".join(lines), encoding="utf-8")
    print("updated", OUT / "scale-o-nov-keywords-dataforseo.md")
    for r in rows:
        print(r["keyword"][:42], "sv=", r["search_volume"], r["volume_source"], r["main_intent"], r["scaleo_rank_absolute"])


if __name__ == "__main__":
    main()
