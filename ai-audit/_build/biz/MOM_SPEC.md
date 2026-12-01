# Rival momentum: `biz/mom_<slug>.json`

Feeds the "Your rivals, right now" chapter (`vRival()` in `sales.tpl.html`) and the plan's price anchor (`planAnchor()`).
Optional: without it the chapter still works from the scan alone (AI answers, Google's map top 3, the 11 checks' measures),
with no Heating up / Steady / Quiet labels. Answers "is my competitor doing this right now?" with what changed, never with a guess
about who they hired.

## How to pull it (DataForSEO, 8 calls per business)
For the business's own domain (`biz.domain`) and each of its 3 rivals (`comps[].d`):
1. `dataforseo_labs_google_domain_rank_overview`, target = domain, location "United States" (or "Canada"), language "en".
   From `items[0].metrics.organic`: `count`, `is_new`, `etv`, `estimated_paid_traffic_cost`.
2. `backlinks_timeseries_new_lost_summary`, target = domain, group_range "month", date_from = first day of the month 12 months
   ago, date_to = last day of last month. Keep `new_referring_domains` per month (0 when the key is missing from a month's item,
   null when the month itself is missing).

Never estimate. A failed call = null for those fields plus a line in `notes`.

## Shape
```json
{
  "slug": "<slug>",
  "pulled": "YYYY-MM-DD",
  "source": "DataForSEO (Labs domain rank overview, United States; Backlinks new referring domains by month)",
  "months": ["2025-12", "...", "2026-11"],
  "rows": [
    {"n": "<biz.short, then comps[].n>", "d": "<domain>", "me": true, "chain": false,
     "kw": 213, "kw_new": 90, "etv": 358, "ad_value": 2046, "links_new": [6, 14, 2, 4, 1, 4, 3, 5, 14, 11, 24, 17]}
  ],
  "notes": []
}
```
The business's own row comes first (`"me": true`), then the rivals in `comps` order.

## `chain`
`true` when the domain is one website for many locations (Spiritleaf, Key Cannabis, Rise, Canna Cabana...): its numbers describe
the whole brand, so the page shows no label or momentum facts for that rival, only "One website for many locations". Say why in
`notes` for anything that isn't obvious.

## How the page reads it
- Pace = new linking sites in the last 6 months ÷ the 6 months before (each +1). Each single-location business is compared with
  the median of the others in the same file (needs 3 or more), because data providers catch up in bursts and everyone can rise at once.
- Heating up: 1.4× the median pace and 20+ new linking sites in the last 6 months, or 100+ newly ranking searches that are half or more
  of everything it ranks for. Quiet: fewer than 10 new linking sites and fewer than 20 newly ranking searches. Otherwise Steady.
- `ad_value` (what the same Google visits would cost as ads) is shown for single-location rivals and used as the plan's price anchor,
  except in high-risk categories (`volx`), where Google doesn't sell ads.
