#!/usr/bin/env python3
"""
Scale-O · DataForSEO India keyword research CLI

Examples (from repo root or this folder):
  python scripts/seo/keyword_research.py ping
  python scripts/seo/keyword_research.py volume --keywords "hard water stains on glass,geyser descaling"
  python scripts/seo/keyword_research.py suggest --seed "hard water" --limit 40
  python scripts/seo/keyword_research.py research --seeds-file scripts/seo/seeds-india-example.txt
  python scripts/seo/keyword_research.py serp --keyword "water hardness levels"

Outputs CSV + JSON under scripts/seo/out/ (gitignored).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dataforseo_client import (
    account_info,
    keyword_suggestions,
    language_code,
    location_code,
    search_volume,
    serp_organic,
)

OUT_DIR = Path(__file__).resolve().parent / "out"


def _ts() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")


def _ensure_out() -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUT_DIR


def _write_json(name: str, payload: Any) -> Path:
    path = _ensure_out() / name
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def _write_csv(name: str, rows: list[dict[str, Any]], fieldnames: list[str]) -> Path:
    path = _ensure_out() / name
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    return path


def _volume_band(sv: int | None) -> str:
    if sv is None:
        return "unknown"
    if sv >= 1500:
        return "High"
    if sv >= 400:
        return "Medium"
    if sv >= 80:
        return "Low-Med"
    return "Low"


def cmd_ping(_: argparse.Namespace) -> None:
    data = account_info()
    result = (data.get("tasks") or [{}])[0].get("result") or [{}]
    info = result[0] if isinstance(result, list) and result else {}
    money = info.get("money") or {}
    print("DataForSEO auth OK")
    print(f"  login: {info.get('login') or '(see dashboard)'}")
    print(f"  balance (USD): {money.get('balance')}")
    print(f"  location default: {location_code()} · language: {language_code()}")
    path = _write_json(f"ping-{_ts()}.json", data)
    print(f"  saved: {path}")


def cmd_volume(args: argparse.Namespace) -> None:
    keywords = [k.strip() for k in args.keywords.split(",") if k.strip()]
    if args.file:
        keywords.extend(_read_lines(Path(args.file)))
    keywords = list(dict.fromkeys(keywords))
    if not keywords:
        print("No keywords. Use --keywords or --file.", file=sys.stderr)
        sys.exit(1)

    print(f"Fetching India search volume for {len(keywords)} keyword(s)…")
    raw = search_volume(keywords, loc=args.location, lang=args.language)
    rows: list[dict[str, Any]] = []
    for task in raw.get("tasks") or []:
        for item in task.get("result") or []:
            sv = item.get("search_volume")
            rows.append(
                {
                    "keyword": item.get("keyword"),
                    "search_volume": sv,
                    "volume_band": _volume_band(sv),
                    "competition": item.get("competition"),
                    "competition_index": item.get("competition_index"),
                    "cpc": item.get("cpc"),
                    "low_top_of_page_bid": item.get("low_top_of_page_bid"),
                    "high_top_of_page_bid": item.get("high_top_of_page_bid"),
                }
            )

    rows.sort(key=lambda r: (r["search_volume"] is None, -(r["search_volume"] or 0)))
    stamp = _ts()
    json_path = _write_json(f"volume-{stamp}.json", raw)
    csv_path = _write_csv(
        f"volume-{stamp}.csv",
        rows,
        [
            "keyword",
            "search_volume",
            "volume_band",
            "competition",
            "competition_index",
            "cpc",
            "low_top_of_page_bid",
            "high_top_of_page_bid",
        ],
    )

    print(f"Cost (USD): {raw.get('cost')}")
    print(f"{'keyword':<45} {'vol':>8} {'band':<8} {'comp':<8} {'cpc':>6}")
    print("-" * 80)
    for r in rows[: args.top]:
        print(
            f"{(r['keyword'] or '')[:45]:<45} "
            f"{str(r['search_volume'] if r['search_volume'] is not None else '—'):>8} "
            f"{r['volume_band']:<8} "
            f"{str(r['competition'] or '—'):<8} "
            f"{'' if r['cpc'] is None else f'{r['cpc']:.2f}':>6}"
        )
    print(f"\nCSV:  {csv_path}")
    print(f"JSON: {json_path}")


def cmd_suggest(args: argparse.Namespace) -> None:
    print(f"Suggestions for seed: {args.seed!r} (limit {args.limit})…")
    raw = keyword_suggestions(
        args.seed,
        limit=args.limit,
        loc=args.location,
        lang=args.language,
        exact_match=args.exact_match,
    )
    rows: list[dict[str, Any]] = []
    for task in raw.get("tasks") or []:
        for block in task.get("result") or []:
            seed_data = block.get("seed_keyword_data") or {}
            if seed_data:
                ki = seed_data.get("keyword_info") or {}
                kp = seed_data.get("keyword_properties") or {}
                rows.append(
                    {
                        "keyword": seed_data.get("keyword") or args.seed,
                        "is_seed": True,
                        "search_volume": ki.get("search_volume"),
                        "volume_band": _volume_band(ki.get("search_volume")),
                        "cpc": ki.get("cpc"),
                        "competition_level": ki.get("competition_level"),
                        "keyword_difficulty": kp.get("keyword_difficulty"),
                        "main_intent": (seed_data.get("search_intent_info") or {}).get("main_intent"),
                    }
                )
            for item in block.get("items") or []:
                ki = item.get("keyword_info") or {}
                kp = item.get("keyword_properties") or {}
                intent = item.get("search_intent_info") or {}
                rows.append(
                    {
                        "keyword": item.get("keyword"),
                        "is_seed": False,
                        "search_volume": ki.get("search_volume"),
                        "volume_band": _volume_band(ki.get("search_volume")),
                        "cpc": ki.get("cpc"),
                        "competition_level": ki.get("competition_level"),
                        "keyword_difficulty": kp.get("keyword_difficulty"),
                        "main_intent": intent.get("main_intent"),
                    }
                )

    stamp = _ts()
    slug = "".join(c if c.isalnum() else "-" for c in args.seed.lower())[:40].strip("-")
    json_path = _write_json(f"suggest-{slug}-{stamp}.json", raw)
    csv_path = _write_csv(
        f"suggest-{slug}-{stamp}.csv",
        rows,
        [
            "keyword",
            "is_seed",
            "search_volume",
            "volume_band",
            "cpc",
            "competition_level",
            "keyword_difficulty",
            "main_intent",
        ],
    )

    print(f"Cost (USD): {raw.get('cost')}")
    print(f"{'keyword':<50} {'vol':>8} {'band':<8} {'KD':>4} {'intent':<14}")
    print("-" * 90)
    for r in rows[: args.top]:
        print(
            f"{(r['keyword'] or '')[:50]:<50} "
            f"{str(r['search_volume'] if r['search_volume'] is not None else '—'):>8} "
            f"{r['volume_band']:<8} "
            f"{str(r['keyword_difficulty'] if r['keyword_difficulty'] is not None else '—'):>4} "
            f"{str(r['main_intent'] or '—'):<14}"
        )
    print(f"\nCSV:  {csv_path}")
    print(f"JSON: {json_path}")


def cmd_research(args: argparse.Namespace) -> None:
    seeds = _read_lines(Path(args.seeds_file))
    if not seeds:
        print("No seeds in file.", file=sys.stderr)
        sys.exit(1)

    print(f"Research: volume for {len(seeds)} seeds + suggestions (limit {args.limit} each)…")
    vol_raw = search_volume(seeds, loc=args.location, lang=args.language)
    vol_rows: list[dict[str, Any]] = []
    for task in vol_raw.get("tasks") or []:
        for item in task.get("result") or []:
            sv = item.get("search_volume")
            vol_rows.append(
                {
                    "keyword": item.get("keyword"),
                    "search_volume": sv,
                    "volume_band": _volume_band(sv),
                    "competition": item.get("competition"),
                    "cpc": item.get("cpc"),
                }
            )

    all_suggest_rows: list[dict[str, Any]] = []
    suggest_raw: list[dict[str, Any]] = []
    for seed in seeds:
        print(f"  suggest: {seed}")
        raw = keyword_suggestions(
            seed,
            limit=args.limit,
            loc=args.location,
            lang=args.language,
            exact_match=args.exact_match,
        )
        suggest_raw.append(raw)
        for task in raw.get("tasks") or []:
            for block in task.get("result") or []:
                for item in block.get("items") or []:
                    ki = item.get("keyword_info") or {}
                    kp = item.get("keyword_properties") or {}
                    all_suggest_rows.append(
                        {
                            "seed": seed,
                            "keyword": item.get("keyword"),
                            "search_volume": ki.get("search_volume"),
                            "volume_band": _volume_band(ki.get("search_volume")),
                            "cpc": ki.get("cpc"),
                            "competition_level": ki.get("competition_level"),
                            "keyword_difficulty": kp.get("keyword_difficulty"),
                            "main_intent": (item.get("search_intent_info") or {}).get("main_intent"),
                        }
                    )

    stamp = _ts()
    bundle = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "location_code": args.location or location_code(),
        "language_code": args.language or language_code(),
        "seeds": seeds,
        "volume": vol_raw,
        "suggestions": suggest_raw,
        "cost_volume": vol_raw.get("cost"),
        "cost_suggestions_sum": sum((r.get("cost") or 0) for r in suggest_raw),
    }
    json_path = _write_json(f"research-{stamp}.json", bundle)
    vol_csv = _write_csv(
        f"research-volume-{stamp}.csv",
        sorted(vol_rows, key=lambda r: (r["search_volume"] is None, -(r["search_volume"] or 0))),
        ["keyword", "search_volume", "volume_band", "competition", "cpc"],
    )
    sug_csv = _write_csv(
        f"research-suggestions-{stamp}.csv",
        sorted(all_suggest_rows, key=lambda r: (r["search_volume"] is None, -(r["search_volume"] or 0))),
        [
            "seed",
            "keyword",
            "search_volume",
            "volume_band",
            "cpc",
            "competition_level",
            "keyword_difficulty",
            "main_intent",
        ],
    )

    print("\nSeed volumes (India):")
    print(f"{'keyword':<45} {'vol':>8} {'band':<8}")
    print("-" * 65)
    for r in sorted(vol_rows, key=lambda x: (x["search_volume"] is None, -(x["search_volume"] or 0))):
        print(
            f"{(r['keyword'] or '')[:45]:<45} "
            f"{str(r['search_volume'] if r['search_volume'] is not None else '—'):>8} "
            f"{r['volume_band']:<8}"
        )
    print(f"\nVolume cost: {vol_raw.get('cost')} USD")
    print(f"Suggestions cost (sum): {bundle['cost_suggestions_sum']} USD")
    print(f"Volume CSV:      {vol_csv}")
    print(f"Suggestions CSV: {sug_csv}")
    print(f"Full JSON:       {json_path}")


def cmd_serp(args: argparse.Namespace) -> None:
    print(f"SERP (India) for: {args.keyword!r}…")
    raw = serp_organic(args.keyword, depth=args.depth, loc=args.location, lang=args.language)
    rows: list[dict[str, Any]] = []
    for task in raw.get("tasks") or []:
        for block in task.get("result") or []:
            for item in block.get("items") or []:
                if item.get("type") != "organic":
                    continue
                rows.append(
                    {
                        "rank_group": item.get("rank_group"),
                        "rank_absolute": item.get("rank_absolute"),
                        "title": item.get("title"),
                        "url": item.get("url"),
                        "domain": item.get("domain"),
                        "description": item.get("description"),
                    }
                )

    stamp = _ts()
    slug = "".join(c if c.isalnum() else "-" for c in args.keyword.lower())[:40].strip("-")
    json_path = _write_json(f"serp-{slug}-{stamp}.json", raw)
    csv_path = _write_csv(
        f"serp-{slug}-{stamp}.csv",
        rows,
        ["rank_group", "rank_absolute", "title", "url", "domain", "description"],
    )

    print(f"Cost (USD): {raw.get('cost')}")
    for r in rows[: args.top]:
        print(f"  #{r['rank_absolute']:>2}  {r['domain']}")
        print(f"       {r['title']}")
        print(f"       {r['url']}")
    print(f"\nCSV:  {csv_path}")
    print(f"JSON: {json_path}")


def _read_lines(path: Path) -> list[str]:
    if not path.exists():
        print(f"File not found: {path}", file=sys.stderr)
        sys.exit(1)
    lines: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        lines.append(line)
    return lines


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Scale-O DataForSEO India keyword research")
    sub = p.add_subparsers(dest="command", required=True)

    ping = sub.add_parser("ping", help="Test API credentials + show balance")
    ping.set_defaults(func=cmd_ping)

    vol = sub.add_parser("volume", help="Google Ads search volume for a keyword list")
    vol.add_argument("--keywords", default="", help="Comma-separated keywords")
    vol.add_argument("--file", help="Text file, one keyword per line")
    vol.add_argument("--top", type=int, default=50, help="Rows to print")
    vol.add_argument("--location", type=int, default=None, help="Override location_code (default India 2356)")
    vol.add_argument("--language", default=None, help="Override language_code (default en)")
    vol.set_defaults(func=cmd_volume)

    sug = sub.add_parser("suggest", help="Keyword suggestions from a seed")
    sug.add_argument("--seed", required=True)
    sug.add_argument("--limit", type=int, default=40)
    sug.add_argument("--top", type=int, default=40)
    sug.add_argument("--exact-match", action="store_true")
    sug.add_argument("--location", type=int, default=None)
    sug.add_argument("--language", default=None)
    sug.set_defaults(func=cmd_suggest)

    res = sub.add_parser("research", help="Volume + suggestions for every seed in a file")
    res.add_argument("--seeds-file", required=True)
    res.add_argument("--limit", type=int, default=25, help="Suggestions per seed")
    res.add_argument("--exact-match", action="store_true")
    res.add_argument("--location", type=int, default=None)
    res.add_argument("--language", default=None)
    res.set_defaults(func=cmd_research)

    serp = sub.add_parser("serp", help="Live Google organic SERP (costs more)")
    serp.add_argument("--keyword", required=True)
    serp.add_argument("--depth", type=int, default=10)
    serp.add_argument("--top", type=int, default=10)
    serp.add_argument("--location", type=int, default=None)
    serp.add_argument("--language", default=None)
    serp.set_defaults(func=cmd_serp)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
