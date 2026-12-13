# Portfolio AI-visibility kit

Scan every location of a multi-location group (MSO, franchise, roll-up) and build one owner-level
report: AI visibility per location, brand league table, who AI recommends instead, identity and
data consistency, services and prices, treatment demand, websites, revenue at stake, and
recommendations backed by real examples from the scan.

First used for AMP: `amp-partnership/portfolio/` (77 locations, 22 brands).

## Files
- `scan.workflow.js`: the data collection workflow (also saved as `.claude/workflows/portfolio-scan.js`,
  so it can be run by name). One agent per location plus brand, trends and volume agents.
- `build.py`: reads the raw scan files and writes the report page and its `data.json`.
- `report.tpl.html`: the report template (self-contained page, data inlined at build time).
- `locations_from_csv.py`: turns a CSV of locations into the location list.

## Run it for a new account
1. **Location list.** Make `<account>/data/<account>-locations.json`: a list of
   `{slug, name, brand, address, city, state, zip, phone, website, lat, lng}`.
   From a spreadsheet: `python3 _portfolio/locations_from_csv.py locations.csv <account>/data/<account>-locations.json`.
   From the group's own site: many "find a location" pages embed this list as JSON (AMP's did); keep
   the phones and links exactly as the group publishes them, because the scan checks them against Google.
2. **Scan.** Run the `portfolio-scan` workflow with
   `args = {account: {name, short, source}, out_dir: "<account>/data/portfolio", locations: [[slug, name, brand, address, city, state, zip, phone, website, lat, lng], ...]}`.
   Cost: about 16 DataForSEO calls per location (1 listing, 3 Google searches, 3 prompts x 4 AI tools),
   plus about 3 per brand website, about 30 for trends and about 1 per city for volumes.
   Each location's raw results are saved to `<out_dir>/<slug>.json`, so a later full audit only adds
   the missing checks; nothing is collected twice.
   Locations run 2 at a time on a 4-CPU session (about 2 to 3 minutes each).
3. **Config.** Copy `amp-partnership/portfolio.config.json` to `<account>/portfolio.config.json` and edit:
   account, prepared_for, date, locations_file, raw_dir, out, and `audits` (links to any full audits).
   `price` is optional (defaults to the American Med Spa Association $527 average visit).
4. **Build.** `python3 _portfolio/build.py <account>/portfolio.config.json`
   It also writes `worth.json` next to the report and inlines the "What being AI's answer is worth" section
   from `_template/worth.py` (house rule for every audit).
5. **Check** the page in a browser (desktop and phone), read the real-example cards, then publish.

## What is measured
- **AI score (0 to 100):** share of checks naming the location across 3 searches: Google map pack or
  organic top 10, Google AI Overview (left out when unreadable), and ChatGPT, Gemini, Claude, Perplexity.
- **Named instead:** businesses named in the same answers and map packs, counted per location.
- **Identity checks:** Google phone vs the group's published phone, shared phones across locations,
  the group's map pin vs Google's, Google's website link vs the published one, claimed status, description.
- **Services and prices:** from each Google Business Profile.
- **Demand:** Google Trends (national and by state) and Google Ads volumes; YouTube presence per brand.
- **Not measured:** foot traffic (only relative "popular times" exist in our tools; they are saved in
  the raw files but not presented), TikTok and Instagram.

## Brand catalog and shelf census
`brands.py` is the one list of aesthetic brands: neuromodulators (incl. Letybo, Daxxify, Jeuveau), fillers (incl. RHA,
Revanesse, Evolysse, Belotero), biostimulators, skin boosters, devices, prescription aesthetics and manufacturer rewards
programmes (Allē, Aspire, Evolus Rewards, Xperience+). Each brand carries its category, manufacturer and, where Marga
tracks it, its Marga entity id. `build.py` takes its product-brand regexes from it. Add a brand there once.

`shelf.py` records which of those brands each practice names, for an account's locations and, with `--rivals`, the
aesthetic practices around each one:

    python3 _portfolio/shelf.py <account>/portfolio.config.json --out <account>/data/shelf --rivals 10

- Reads each Google listing (services, prices, review topics) and each website: the homepage plus up to 5 linked pages
  that look like injectables, brands, fillers, pricing or rewards pages (DataForSEO On-Page content parsing, about
  $0.0015 a page). Nearby practices come from DataForSEO Business Listings (about $0.02 per location).
- Writes `shelf.json` (per practice: brands with source `menu`, `site` or `listing`, the page and the matched term;
  manufacturer suites; rewards programmes; per location: share of nearby practices listing each brand, gaps and edges)
  and `shelf.md` (readable summary).
- Cost: a 3-location pilot with 5 rivals each read 18 practices for $0.27. A full AMP run with 10 rivals each is
  roughly $4–6. `--max-cost` (default $5) stops spending; reruns use the git-ignored page cache in `.cache/`.
- A listed brand means the practice names it, not that it buys volume. The output keeps URLs and matched terms only,
  never page text.

## Real examples
`build.py` picks specific locations for the example cards automatically: the best-reviewed location
AI ignores, a location that wins on Google Maps but not in AI, the top performer, phone mismatches,
phones shared across locations, misplaced map pins, broken links on the group's site, price gaps for
the same treatment, and locations where the AI tools disagree. Every card quotes the location, the
numbers and the competitor named instead. Recommendations reuse the same examples.

## Sister overlap (AMP vs AMP)
`build.py` writes `sisters` into `data.json`: every pair of the account's locations within 30 km, and for each pair how often
AI answers, Google map packs and "people also search for" in one location's searches named the other (`ai_instead` = named the
sister and not the location itself). `deck_data.py` passes it to the deck as `PF.sispairs` / `PF.sis`, plus `PF.pts` for the
opportunity scatter (reviews vs local median × head-to-head margin; search demand × AI share).

## Large accounts: one scan per city, two service lines
For accounts where several locations share a city (e.g. U.S. Dermatology Partners: 146 locations in 122 cities), use
`scan-city.workflow.js` (saved as the `portfolio-scan-city` workflow). Each city's searches run once on Google and the four AI
tools, and every location still gets its own Google listing check. Args: `account`, `out_dir`, `run_date`, `searches`
(`[{key, kind, q, prompt}]` with `{city}`/`{state}`), `volume_terms`, `trend_terms`, `domains`, `locations`.

Then:
    python3 _portfolio/merge_city.py <account>/portfolio.config.json   # city results -> per-location raw files + volumes
    python3 _portfolio/build.py <account>/portfolio.config.json

Config keys for this flow:
- `"city_shared": true` counts portfolio rivals once per city.
- `"lines": [{kind, name, value, label, source, url, match: [regex on the search term]}]` scores and values each service
  line separately (e.g. reimbursed medical vs cash-pay cosmetic). Searches carry `kind`; `worth.py` renders one slider per line.
- `"brand_aliases"` / `"brand_aliases_by_brand"`: other ways AI writes the account's names.
- `"worth_left_out"`: the sentence under the worth table.
DataForSEO's search-volume response lists at most 10 keywords, so volume calls send 8 or fewer.
