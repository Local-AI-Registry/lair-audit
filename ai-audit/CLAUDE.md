# ai-audit: the one-link AI visibility audit

Live at https://audit.localairegistry.com/ai-audit/ (search box loads any business in it).
This is the sales-call version: a light, 16:9 screen-share flow for walking a prospect through the audit on a call:
Find → Scan → Score (3 steps: score, leaderboard, What it's worth) → Ask AI (2 steps) → 11 checks (What we do, then Your results; the verified business record is called the Blueprint on this page) → Why us → Plan (4 steps: overview, Will it pay?, Compare, First 12 months) → Proposal (2 steps: the executive summary, then the proposal).
Value comes before cost, as in the first version: what you could make, where it goes now, then the price and how many new customers cover it.
The old Rivals and Worth it? chapters are folded in: "Heating up" is a tag on the Score leaderboard (`momStats()`), and Will it pay? is Plan step 2,
with "Pays for itself at N new customers a month" under the price on the overview (`beLine()`, with a "See the math" link).
← → keys step through everything; 1 to 9 jump to a chapter; `?b=<slug>#<chapter>` links straight in (chapter ids: score, ask, checks, why, plan, prop).
Old links still work (`HALIAS`): `#value` opens What it's worth, `#worth` opens Will it pay?, `#rival` opens the leaderboard.
The older dark version stays at https://audit.localairegistry.com/ai-audit/classic.html. `v2/index.html` only forwards to the main page.

`index.html`, `classic.html`, `map-bg.html`, `map-light.html`, `three.min.js`, `fix-ill.json` and `sets/` here are BUILT files. Never hand-edit them.
Edit the source in `_build/` and run `_build/build.sh`, which rewrites them.

## Source (`_build/`)
- `sales.tpl.html` + `sales.py`: the main page. `sales.py` reuses `make()` from `hudbuild3.py`, so every number matches.
- `hud.tpl.html`: the classic page template (all screens, styles, scripts).
- `hudbuild3.py`: merges the classic template with every business's data into `../classic.html`.
- `build.sh`: the one command to rebuild both. It lists every business included.
- `biz/<slug>.json`: one business's scan (score, AI answers, 11 checks, competitors, traffic, volumes).
  Optional sidecars: `dir_<slug>.json` (directory check), `dirc_<slug>.json` (competitors' directories),
  `packs_<slug>.json` (Google map pack), `vol2_`/`kwlocal_`/`kwfull_` (keyword volumes), `mom_<slug>.json` (rival momentum, `MOM_SPEC.md`).
  `vp_left_out` in a biz JSON lists off-intent searches (day-spa searches for a med spa) that the build drops from "searches a month".
- `biz/SPEC.md`, `DIR_SPEC.md`, `DIRC_SPEC.md`, `KW_SPEC.md`, `MOM_SPEC.md`: how a new business scan is done. Follow them exactly.
  Their output paths are relative to the repo root.
- `mapbg.html` + `darkmap.py` + `darkmap.css`: the classic page's 3D map, converted to dark by build.sh.
- `lightmap.py`: makes `../map-light.html`, the same map recolored to the white brand. The main page shows it behind
  the home screen and the scan (real streets and roaming people), and falls back to a drawn map if it can't load.
- `quiktox-audit.html`, `qx6.py`, `extract.json`, `art.json`, `vouch.json`, `hud_ev.json`, `hud_fix.json`, `logos.json`: shared content (Quiktox demo data, news, references, illustrations, logos).
- `tests/`: Playwright checks, run from `_build`. Main page: `tests/serve.sh node tests/v2.js <slug> [<slug> ...]`
  (every chapter, errors and overflow), `tests/v2r.js` (window sizes and phones) and `tests/fallback.js` (every business with no
  answers, all answers and a friends-and-family code: no NaN, $0 or empty headline on What it's worth, Will it pay?, Plan and Proposal, nothing
  spilling out of a card; lair-api is mocked). Classic page: `tests/serve.sh node tests/audt.js` and the others.

## Speed (first load)
- Each demo business's data is its own file, `sets/<slug>.json`, fetched when that demo opens (`loadSet()`); the page keeps only
  their names (`DEMOS`, for the search box). A `?b=` link starts fetching its file from the `<head>` while the page loads.
- The first screen ships as plain HTML (`_build/find-shell.html`, captured from `vFind()`), so the headline paints before the
  script runs; links to an audit or demo (`?b=`, `?audit=`, `?id=`, `?q=`) keep the small loader instead.
  `tests/serve.sh node tests/shell.js` fails if that HTML drifts from what the script draws: re-capture it as the test says.
- sales.py strips comments and indentation from the styles and the main script. Fonts are self-hosted (no Google Fonts, also
  in `map-light.html`, which reuses the page's cached font files). The map loads only after the page has finished loading.

## Main page notes
- Plan has 4 steps: the overview, Will it pay? (`vWorth()`), the full agency comparison (`extract.json` "cmp") and the month-by-month plan
  (`extract.json` "plan"). In the 11 checks, "What we found" shows each check's chart and findings table (`found` in biz JSON).
- Checkout (Get started, or the proposal's payment link): step 1 takes name, email, phone and a promo code (checked by
  `/billing/promo`), then `/billing/subscribe` creates the subscription and step 2 shows Stripe's Payment Element inside
  the popup (Stripe.js from js.stripe.com; card numbers never touch our servers). Prices and codes live in Stripe.
  Next never opens checkout. Reps (team key) also get "Send follow-ups" on the proposal, which calls `/leads`.
- Tests: `tests/v2map.js` checks the live map and the checkout. Set `MAPLIBRE_DIST` to a local maplibre-gl/dist/ folder
  to test the live map where map tiles are blocked.
- Look: matches the new website (/home/drafts/home-2/): self-hosted fonts from home/assets/fonts, regular-weight Hanken headlines in grey then ink, Bricolage eyebrows, blue pill buttons (a trailing arrow becomes a chevron chip via chipify()), hairline cards on white. It lives in the "2026 site look" block at the end of the stylesheet.
- Phones and tablets (in person): a bottom bar (`dock()`: Back, chapter and step, Next) replaces the top buttons; swipe left or
  right anywhere outside tables, sliders and side-scrolling rows moves a step; the screen stays awake (Wake Lock) once
  touched; Add to Home Screen opens it full screen. Why us shows the case studies as a swipeable row with a counter. On small
  phones the agency comparison has a Basic / Intermediate / Advanced picker, and each 12-month row puts its months on a
  full-width line. The test scripts click `#dock [data-nav="next"]` on phones.
- Status names and colors are the same on every screen: Passed (green), Needs work (amber), Failed (red), in that order.
  A check lair-api couldn't score has no status (`st` null or empty, e.g. Web management when the speed test times out twice): it reads
  "Not scored" (grey, `stName()` returns 'u'), is counted on its own ("N not scored" beside the totals, only when N > 0), and is never
  listed as something to fix. Test: `tests/serve.sh node tests/notscored.js` (lair-api mocked).
- Why us: only the plastic surgery (New York) chart has real monthly data. The other cards have real start and end visits;
  the months between are a seeded path with its own shape per card (`shape` in `CARDS`, `cseries()`; flat year with a
  seasonal ripple, a lag, a climb with small pullbacks), drawn as a smooth line (`spath()`), labeled
  "Illustrative path; real start and end" until their monthly visits are added to `CARDS` in `sales.tpl.html`.
- 11 checks: the flywheel in blue first (What we do: the Blueprint slide), then Your results, where each check turns red, amber or
  green (status, finding, one "you vs. competitors" measure). Switching tabs animates each node from one color to the other (`WMODE`, `.fw.flip`).
  Phones get the same wheel sized for the screen (`.fwm`: numbered nodes around the Blueprint, no outer labels) with the check names in a
  2-column list under it; both animate on the switch.
  When no competitor does better on the measure, its label adds "nobody nearby does better yet".
- Blueprint slide (11 checks, What we do): each check shows its "how we fix it" drawing from the classic page
  (`hud_fix.json`), written by sales.py to `../fix-ill.json` with "record" renamed Blueprint ("Your Blueprint™", same as the
  team's LAIR-11-checks-animations files), loaded only when the slide opens, and replayed every 7 seconds while on screen.
- Assurances follow the business type (`trustMed()`): medical practices
  show $750K insured / HIPAA BAA / US-based team; everyone else (dispensaries, shops, vets, unknown types, and the first screen before a business is picked) shows Guaranteed
  by day 90 / Month to month / US-based team, the Why us panel reads "Easy to say yes to", the plan and proposal cards drop
  the badge row (their list already says it), and Why us is titled "Our clients' results" (all case studies are medical).
- Proposal: the rep's send button reads "Email or text this proposal" (it calls `/leads`), so nothing says "rep only" on screen.
- Area exclusivity is described without a set distance ("one business like yours per area").

## Summary (`vSum()`, executive summary)
Step 1 of the Proposal (`#prop` opens it; Next goes to the proposal itself). Three beats, read left to right, from the audit's own data:
- 01 Where you are: the AI score on a half gauge with the area average and top rival marked (`sumGauge()`), up to 3 "Already ahead on"
  chips (measures where they beat every rival, then passed checks: `sumAhead()`), and a rival that is heating up.
- 02 What it would take: "Win back N of the M and it pays for itself." M = new customers a month AI sends elsewhere (searches a month
  × 2.3% × the share AI gives someone else), drawn as figures; N = new customers a month that cover the plan, in blue. Under it one line
  of math: N × first-year value of one customer (average spend × visits a year) = what covers the plan. A switch picks how often they
  come back (`vopt()`: once, 2 to 3, 4 to 6 times a year; dispensaries a few times a year, monthly, every week or two; the middle one
  until the owner answers); tapping saves it as their answer, as on Will it pay?.
  When N is more than M the headline says so plainly. No lifetime value (no sourced retention figure). No local search numbers: the
  headline is just "It pays for itself at N a month". No average spend: a link to What it's worth.
- 03 What we fix first (`sumFixes()`): the top 4 checks not passed, Failed before Needs work, then the biggest gap to the best rival
  (`ckGap()`), then `SPRIO` as a tie-break; each shows its "you vs. best nearby" measure. Tapping one opens it in the 11 checks' Your results.

## Intro story (`introOpen()`)
A short story that plays the first time a saved audit link (`?audit=<id>`) is opened in a browser (`lair-intro:<audit>` in
localStorage), before the audit itself. Never for reps signed in with a team key, never on demo links (`?b=`); `?intro=1` forces it on
any audit or demo, for checking. "Watch the intro" in the Summary's heading replays it.
- Scenes, each built only from the audit's own data (a scene without its data is left out): ready (the name, its highest-volume real
  search, the AI assistants this audit actually read, the date it was finished), score and rivals (gauge, AI answers per business, a
  rival heating up), what AI tells customers (searches × assistants grid, searches where nobody named them), the 11 checks (the wheel,
  passed / need work / failed), the plan (the Summary's win-back math, or the first fixes when it doesn't cover the plan), getting
  around (arrow keys on laptops, swipe and the bottom bar on phones), then See your results (Score) / See the summary first.
- Each scene waits for the viewer: Next (a gentle pulse after 3 seconds), Back, a tap on the right / left, a swipe or the arrow keys
  move between scenes; the bar at the top and "n of 7" show where they are. Skip intro or Esc closes.
  Laptops get a 16:10 card over the dimmed audit; phones (`MOB()`) get it full screen, text on top and the picture filling the rest.
- Test: `tests/serve.sh node tests/intro.js [<slug> ...]` (lair-api mocked): opens once, not for reps or demos, nothing spills, buttons land right.

## One count of "AI answers that name you"
`aiTally()`: AI assistants only (not the Google search column) on everyday searches (not searches for the business's own name).
Score, Ask AI, Will it pay? and the Proposal all use it, and the money math uses it as the share AI gives you. Ask AI's result column
counts AI answers only; its Google column (top 20 on Google search) is shown for reference, with a line saying so.

## Heating up (Score leaderboard)
A rival gets a "Heating up" tag on the leaderboard when `mom_<slug>.json` (see `biz/MOM_SPEC.md`) labels it hot: more new sites
linking to it in the last 6 months than is usual nearby. Without a momentum file there is no tag.

## What it's worth (Score step 3, `valueBody()`)
The original calculator, before any price: searches a month for what they offer × 2.3% become customers (Ruler Analytics) × average
spend = what you could make, then where it goes now (the share AI gives someone else) and yours now (the share AI gives them; "Nothing
yet" at 0%), with a slider for the average spend. Searches are counted across the trade area (lair-api `vol_loc`: the business's town
plus the nearby towns its competitors are in), and the towns are listed. No local numbers (none, or only nationwide): what one new
customer is worth instead, never a guess.

## Will it pay? (Plan step 2, `vWorth()`)
Gain first: what AI sends elsewhere (searches a month × 2.3% × average spend × the share AI gives someone else), with the math and any
left-out searches written out. Then "Will it pay?": new customers a month to cover the plan, one row each for coming back once,
2 to 3 and 4 to 6 times a year (dispensaries: a few times a year, about monthly, every week or two: `vopt()`, matching the
scan question; tapping a row saves it as their answer), what share of the customers going elsewhere that is, a
profit line when they give their margin (tap to add it), and the worst case (billing stops at day 90, so the most at risk is the first 3
months). A matched case study and the guarantee sit underneath. Every number has a fallback: no return visits = all rows plus "Tap the
one that fits you" and a range in the headline; no local search numbers = what one customer is worth; no average spend = the slider.
The Plan and Proposal show "What AI sends elsewhere" / "Pays for itself at", not "full potential" (mostly revenue they already have).

## Price anchor and promo codes
- Plan overview anchor (`planAnchor()`): what they spend on marketing now (their answer) → what a top Google spot near them would cost as
  ads (`ad_value` in the momentum file; not for high-risk categories) → the 9 vendors it replaces. A marketing lead gets the 9 vendors.
- Promo codes: "Have a code?" on Plan and Proposal, the checkout's own field, or `?promo=CODE` in the link (the proposal's copied link
  carries the applied code). lair-api checks it against Stripe (`/billing/promo` returns `duration`, `duration_in_months`, `program`).
  A code that lasts a few months shows "for your first 90 days, then $5,000/mo"; a friends-and-family code (`program` "ff") also shows
  the referral terms (refer 3 paying clients in the first 90 days and keep the price for life). Will it pay? uses the promo price.
  The code is remembered per audit in the browser (`lair-promo:<audit>`).

## Live scans (lair-api)
- API: https://lair-api-hps5or6egq-uw.a.run.app (`/places/autocomplete`, `/audit` streams NDJSON, `/audits/<id>` returns a saved scan).
  Its `d` result has the same shape as one `SETS` entry, so a live scan loads straight into this page.
- Scans and live search need a team key (`X-Team-Key` header). Open any page once with `?team=<key>`: it is stored in that
  browser's localStorage as `lair-team` and removed from the URL. Never commit the key.
- Flow, one screen: picking a live search result (or `?id=<place id>` / `?q=<name>`) runs the scan on the Scan chapter's map
  as it happens (about 3 to 4 minutes): the progress follows the API's real steps and the pop-ups are its `find` facts
  (`liveScan()`, `LSTEP` in `sales.tpl.html`). When it finishes the URL becomes `?audit=<id>#scan` and "Your audit is ready"
  shows. Saved `?audit=` links open the scan already finished (no replay) and need no key. `/a/` only forwards here.
  `?b=<slug>` demo businesses still play the timed scan. The API only allows https://audit.localairegistry.com (CORS).
- No self-service for the public: scans are run by our team. A visitor without a key who picks a business gets a lead card on
  the Scan screen (no API calls): "Book my audit call" → Bridgette's Calendly (`BOOK` in `sales.tpl.html`), or text us.
  The business name is prefilled with `?a1=`, so the event's first question must be the business name.
- Reps sign in once per browser and device: "Team sign-in" under the home search box (it checks the key with the API, then says
  "Team mode: picking a business runs the live scan", with Sign out), the "Team member? Run the live scan" link on the lead card,
  or a `?team=<key>` link. Without a key, picking a business always shows the lead card, never a scan.
- Later (see `_build/PARKING_LOT.md`): a shared team password, then maybe Google sign-in. Both are built and reverted.

## Scans are never paid for twice
- lair-api's `/audit` looks up the place first: a place with a finished audit opens that saved audit (no scan used; its saved answers come
  back too), and the Scan screen says "Saved audit from <date>, so this didn't use a scan" with "Run a fresh scan" (asks first, then
  `?id=<place>&fresh=1`). A place being scanned right now (another tab or rep) answers 409 and the page opens that scan at `?audit=<id>`.
- "Stop this scan" (reps, while a live scan runs) asks first, then closes the connection, which makes lair-api cancel the scan.
- Presenting a pre-run scan (`PRES` in `vScan()`): run the scan before the call, then on the call pick the business again (lair-api
  reuses the saved audit) or open `?audit=<id>&present=1#scan`. For a rep, the Scan screen replays the scan as if it were happening now:
  the steps and finds at the demo's pace while the owner answers the questions, holding on the last step until the last question is
  answered or skipped; then "Analyzing your results" for exactly 15 seconds (`PRES_MS`), then "Your audit is ready". Nothing on screen
  says it was saved (the "Saved audit from..." line and its fresh-scan button are hidden); for a new scan use `?id=<place>&fresh=1`.
  A plain `?audit=<id>` link still opens finished. It plays once per page load, so going back to Scan shows it finished.
- Test: `tests/serve.sh node tests/saved.js` (lair-api mocked).

## Share links with the practice's name in the preview
Link previews (iMessage, Slack, email, LinkedIn) don't run the page's script, so `?audit=<id>` always previews as the generic title.
Each audit gets https://audit.localairegistry.com/a/<id>/ : `a/<id>/index.html` (title, description and image naming the business)
and `a/<id>/card.png` (1200x630, drawn by `_build/share/card.js` with the site's fonts and the Local AI Registry logo). It forwards to
`/ai-audit/?audit=<id>` and keeps `?promo=`, `?intro=` and the `#chapter`. The intro still plays on first open.
- Automatic: `.github/workflows/share-links.yml` runs every 10 minutes, asks lair-api (`GET /audits?since=`, team key in the
  `LAIR_TEAM_KEY` repository secret) for audits finished in the last 14 days and runs `_build/share.py --new` for those without a page,
  then commits and publishes. Actions tab > "Share links for new audits" > Run workflow runs it right away.
- By hand (a different name, an older audit): `python3 ai-audit/_build/share.py <audit id> [--name "Exact Name"]` from the repo root.
- The proposal's "Copy link to this proposal" copies the `/a/<id>/` link once its card exists, otherwise the `?audit=` link.

## Questions during the scan (rep only)
- With a team key, the Scan screen asks the owner up to 11 optional questions (`QDEF` in `sales.tpl.html`): who's joining
  (owner, marketing lead, clinician, a mix), who they lose customers to, whether that rival works with an agency, services to grow
  (up to 3, or their own), spend (quick picks or a typed amount), how often they come back, what they keep of every $100 (margin),
  new customers a month, where most find them, marketing spend a month, and what matters most right now.
  Who's joining only changes emphasis, never data: a clinician gets "what it tells them" on Ask AI and no profit line unless they
  give a margin; a marketing lead gets the 9-vendor price anchor.
  The next question shows as soon as one is answered or skipped. Live scans wait (up to 20s) for the business type so the
  wording fits; "who they lose to" waits for the competitors and "services" waits for the services list.
  "← Back" reopens the previous one with its answer filled in; each has "Not sure" (or similar) and "Skip".
  On desktop the card sits on the map; on phones, or once the scan is done, it moves into the side panel.
- Services choices (`svcList()`): one list from the business's website and the searches the scan ran. Live audits get it from
  the API (`{services}` event after the website step, saved with the audit as `services`, each `{n, src:["site","scan"]}`;
  the API keeps only names written on the page). Demo audits use the services named in their own searches. The business
  type's list only tops it up when both give fewer than 4. The card says where the list came from.
- Wording and choices follow the business type (`CATS` → `qcat()`): patients for clinics, customers for dispensaries and
  shops, clients for vets and therapists; each type has its own services (`SVCO`) and spend quick picks (`QSPEND`).
  Dispensaries and shops get "a typical order" and "how often a regular comes back". Unknown types get generic choices.
- Answers are saved in the browser and, for live audits, with the audit (`PUT /audits/<id>/answers`; `GET /audits/<id>`
  returns `answers`). They change later pages and are always tagged "From you": spend replaces the cited price, visits pick
  the break-even row on Will it pay?, margin adds the profit line, services move those searches to the top of Ask AI, the rival
  is tagged on the leaderboard and on "Who shows up when it isn't you",
  marketing spend becomes the plan's price anchor; new customers, where they find you and marketing spend show as "What you
  told us" on the proposal, and the goal leads its "What we'll do" card (skipped: a focus picked from the scan, labeled so).
- Will it pay?, with no usable search numbers (none for the area, or only nationwide): instead of dashes, the card shows
  what one new customer is worth (spend, times visits a year when answered) and says why there's no monthly figure.

## Customers ask AI
- Step 1: three summary numbers, then one grid: a row per search, a column per AI assistant, the result on the right.
- Step 2: "Who takes your spot" (ranked) beside a table of the searches where they're missing: Google's map top 3 and what AI says.
- Tapping a search (either step) opens "How AI decided" (`flowOpen()`), a five-stage path for that one search, from this
  audit's own data only: the question and its volume; each assistant (named you / left you out / couldn't be read); what AI
  reads about you (Google profile, website, directories, news, with each check's status); how you compare with the business
  AI named instead (or the closest competitor), from the "you vs. competitors" measures, gaps first; who AI recommended and
  Google's map top 3. "See your 11 checks" goes to the results. Modeled on /ai-flow/ (an illustrative explainer).

## QA before a call (`tests/qa.py`)
Catches results that rest on a test that never ran (false negatives) or that contradict their own numbers. Run from `_build`:
`python3 tests/qa.py` (every demo), `python3 tests/qa.py --audit <id>` (a saved audit, fetched from lair-api, no key needed).
ERROR means the prospect would see a wrong result; fix it before the call. Exit code 1 on any ERROR.
- A check marked down when none of its measures has a value for the business (e.g. the page speed test timed out).
- A finding that says the test didn't run ("could not", "timed out"), and parts of a check that couldn't be checked.
- A status that contradicts the check's own thresholds (Failed while every measure passes): usually relative scoring; check the wording.
- AI: an assistant that returned nothing; no assistant answered at all; named for its own name but in 0 everyday answers. For a
  practice named for a doctor that last one is an ERROR: AI usually names the doctor ("Yash Avashia, MD", not "Dr. Yash Plastic
  Surgery"), which the scan's name match misses.
How to re-verify a flag (with the DataForSEO connector): re-run the page test with JavaScript on (`on_page_instant_pages`); re-ask the
zero searches (`ai_optimization_chat_gpt_scraper`, `force_web_search`) and look for the website's domain, the phone number and the
owner's own name. If the flag holds up, the fix belongs in lair-api (retry timed-out tests; match AI answers on domain, phone and
owner name), then run a fresh scan with `?id=<place>&fresh=1`.

## Add a business
1. Run the scan per `biz/SPEC.md` (plus DIR_SPEC and DIRC_SPEC), writing `biz/<slug>.json` and its sidecars.
2. Add `biz/<slug>.json` to both lists in `build.sh`, run it, run the tests, check it at `?b=<slug>` (and `classic.html?b=<slug>`).

## Rules from Steve (always)
- Audit findings follow ONE template, 11 times: status, issue sentence, a visual of only this business's own data,
  the findings table, then exactly ONE "You vs. your 3 closest competitors" measure. No "How we fix it", no sources, no extra notes.
- Never invent numbers. Every figure comes from a tool result; unknown = null (shows as "–").
- High-risk categories (dispensary, cannabis, CBD, vape, smoke shop, hemp, kratom) show 4x the measured search volume,
  labeled "Est. searches" (Google hides most of that volume). `?concept=N` multiplies volumes for internal concepting only.
- `?news=preview` shows the scheduled press stories; the normal link shows only live coverage.
- Plain language, no em dashes, no orphan words on their own line, no new unverified claims or stats in subtext.
- Template copy stays industry-neutral; only a business's own data is specific.
