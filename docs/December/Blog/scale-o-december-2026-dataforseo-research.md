# Scale-O December 2026 · DataForSEO India research

**Date:** 1 December 2026  
**Tool:** DataForSEO Keywords Data (Google Ads search volume live) + Labs keyword suggestions  
**Location:** India `location_code=2356` · Language `en`  
**Auth:** verified via `scripts/seo/keyword_research.py ping`

Raw CSV/JSON dumps: `scripts/seo/out/volume-20261201-*.csv`, `suggest-*-20261201-*.csv`

---

## Decision (final December split)

| Bucket | Count | Rule |
|---|---|---|
| **Keyword research (DataForSEO)** | **6** | India Ads volume + HTTP 404 + no overlap with live Aug–Nov locks |
| **AI / GEO SEO** | **6** | Separate shortlist (see `scale-o-december-2026-ai-geo-topics.md` + topic list). Not chosen by Ads volume. |
| **Parked** | prior KEEP draft + cooking/cost/cities | Replaced by the two buckets above |

---

## KEEP 6 (from current December plan)

| # | Primary | India Ads vol | Band | Why keep |
|---|---|---|---|---|
| K1 | hard water stains on glass | **210** | Low-Med | Stain cluster glass lane; S1 owns general remove |
| K2 | does water softener reduce TDS | **210** | Low-Med | Trust myth; Very High biz value |
| K3 | how to prevent hard water stains | **10** | Low | Completes remove → causes → prevent ladder |
| K4 | how often to replace water softener | **10** | Low | Exchange commerce for 6-month life |
| K5 | does salt free water softener work | **10** | Low | Handle **404** reclaim; N8 = disadvantages sibling |
| K6 | maintenance free water softener | **40** | Low | Commercial “maintenance-free” shopping language |

Related KEEP phrasings also measured: `how to clean hard water stains on glass` = 90 · `does water softener remove TDS` = 10 · `do salt free water softeners work` = 10 · `maintenance free water softener for home` = 10.

---

## NEW 6 (DataForSEO India · no live overlap)

All handles HTTP **404** on 1 Dec 2026 (safe to publish).

| # | Primary | India Ads vol | Band | Comp | CPC | Intent fit |
|---|---|---|---|---|---|---|
| N1 | hard water stains on faucet | **1300** | Medium | LOW | 0.05 | HowTo taps/fixtures (not glass, not toilet) |
| N2 | chelation water softener | **260** | Low-Med | HIGH | 0.15 | Product-tech education (Scale-O mechanism) |
| N3 | hard water soap scum | **260** | Low-Med | LOW | 0.03 | Bathroom film; distinct from chalk causes / skin |
| N4 | effects of hard water | **210** | Low-Med | LOW | — | Home / appliance effects education |
| N5 | signs of hard water | **140** | Low-Med | LOW | 0.22 | Diagnosis; sibling to how-to-test |
| N6 | water conditioner vs water softener | **90** | Low-Med | MEDIUM | 0.26 | Compare lane; Scale-O conditioner honesty |

### Strong secondaries measured (fold into N1 / related FAQs)

| Keyword | Vol | Notes |
|---|---|---|
| hard water stains on taps | 1300 | Same cluster as faucet; secondary on N1 |
| how to get rid of limescale on taps | 260 | Secondary / FAQ on N1 |
| limescale remover for taps | 260 | Secondary on N1 |
| remove limescale from taps | 260 | Secondary on N1 |
| soap scum hard water / soap scum in hard water | 260 | Secondaries on N3 |
| water softener vs water softener (purifier reverse) | 70 | Spare compare if N6 rejected |

### Explicitly NOT used as Dec primary (overlap or risk)

| Keyword | Vol | Why not |
|---|---|---|
| does hard water cause hair fall | **1600** | Live `hard-water-hair-breakage-vs-shedding` + `bangalore-borewell-water-hair-fall` |
| water softener for hard water | **33100** | Collection / “best” cannibalization risk |
| hard water filter for home | **590** | Filter framing; conflicts softener-vs-filter parking |
| hard water stains on tiles | 90 | Nov client parked tiles clean HowTo primary |
| Surat / Nagpur / Chandigarh hard water | null | Ads returned no India volume; moved to spare/Jan |
| cooking / maintenance cost India | null or 10 | Dropped for stronger NEW set |

---

## Keyword research 6 only (DataForSEO) → odd Dec slots

| Dec # | Primary | India vol | Note |
|---|---|---|---|
| D1 | hard water stains on glass | **210** | **Swap 2 Dec** (faucet rejected) |
| D3 | chelation water softener | **260** | Unchanged |
| D5 | hard water soap scum | **260** | + shower blockage coverage |
| D7 | effects of hard water | **210** | Unchanged |
| D9 | signs of hard water | **140** | Unchanged |
| D11 | TDS vs hardness | **320** | **Swap 2 Dec** (conditioner vs softener rejected) |

**Rejected keyword-research primaries (2 Dec):** hard water stains on faucet · water conditioner vs water softener.

**Also measured for swaps (not used):** ion exchange water softener 2400 · water softener without salt / no salt 140 · resin replacement 210 · hard water solution for home 210 · hard water stains on tiles 90 (Nov parked).

AI / GEO 6 (D2, D4, D6, D8, D10, D12) are documented in `scale-o-december-2026-ai-geo-topics.md` and the topic list.

---

## Cost note

Approx. research spend this session: volume batches ~$0.09 each + suggestion calls ~$0.01–0.015 each (see `scripts/seo/out/`).
