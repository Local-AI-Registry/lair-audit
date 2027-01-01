# ai-audit: the one-link AI visibility audit

There are two audit pages, built from the same business data by the same build (`_build/build.sh`):
- **Main audit, https://audit.localairegistry.com/ai-audit/** (`_build/sales.tpl.html`): the step-by-step sales-call flow every rep uses.
  Find (map and search) → Scan (with the intake questions) → How AI picks (the 6 rules) → Score → Ask AI → 11 checks (the Blueprint) → Why us → Plan → Proposal.
  This is the flow from before the scrolling story (commit 6406225a, #74), with later fixes carried over: full audits are team-only,
  link previews (og tags) and the live map from the start.
- **Story audit, https://audit.localairegistry.com/ai-audit-story/** (`_build/story.tpl.html`): the scrolling story told like the USDP and
  AMP proposals (`vStory()`), for bigger, more tailored pitches. It shares `ai-audit/`'s fonts (`assets/`) and live map (`map-light.html`).
  The preview pages (`/a/<id>/`) read their facts from this page (see "The preview").

Main page flow, in detail:
This is the sales-call version: a light, 16:9 screen-share flow for walking a prospect through the audit on a call:
Find → Scan → How AI picks (6 steps, one rule each) → Score (3 steps: score, leaderboard, What it's worth) → Ask AI (2 steps) → 11 checks (Your Blueprint, What we do, then Your results; the verified business record is called the Blueprint on this page) → Why us → Plan (4 steps: overview, Will it pay?, Compare, First 12 months) → Proposal (one page: the summary and the proposal together).
Value comes before cost, as in the first version: what you could make, where it goes now, then the price and how many new customers cover it.
The old Rivals and Worth it? chapters are folded in: "Heating up" is a tag on the Score leaderboard (`momStats()`), and Will it pay? is Plan step 2,
with "Pays for itself at N new customers a month" under the price on the overview (`beLine()`, with a "See the math" link).
← → keys step through everything; 1 to 9 jump to a chapter; `?b=<slug>#<chapter>` links straight in (chapter ids: how, score, ask, checks, why, plan, prop).
Old links still work (`HALIAS`): `#value` opens What it's worth, `#worth` opens Will it pay?, `#rival` opens the leaderboard.
The older dark version stays at https://audit.localairegistry.com/ai-audit/classic.html. `v2/index.html` only forwards to the main page.

`index.html`, `classic.html`, `map-bg.html`, `map-light.html`, `three.min.js`, `fix-ill.json` and `sets/` here, and everything in `../ai-audit-story/`, are BUILT files. Never hand-edit them.
Edit the source in `_build/` and run `_build/build.sh`, which rewrites them.

## Source (`_build/`)
- `sales.tpl.html` + `sales.py`: the main page (`../index.html`). `sales.py` reuses `make()` from `hudbuild3.py`, so every number matches.
- `story.tpl.html`: the story page, built by `sales.py --tpl story.tpl.html ../../ai-audit-story/index.html ...` (which points its fonts and map at `../ai-audit/`).
  A change meant for both pages has to be made in both templates.
- `hud.tpl.html`: the classic page template (all screens, styles, scripts).
- `hudbuild3.py`: merges the classic template with every business's data into `../classic.html`.
- `build.sh`: the one command to rebuild all three pages (main, story, classic). It lists every business included, once per page.
- `biz/<slug>.json`: one business's scan (score, AI answers, 11 checks, competitors, traffic, volumes).
  Optional sidecars: `dir_<slug>.json` (directory check), `dirc_<slug>.json` (competitors' directories),
  `packs_<slug>.json` (Google map pack), `vol2_`/`kwlocal_`/`kwfull_` (keyword volumes), `mom_<slug>.json` (rival momentum, `MOM_SPEC.md`).
  `vp_left_out` in a biz JSON lists off-intent searches (day-spa searches for a med spa) that the build drops from "searches a month".
- `biz/SPEC.md`, `DIR_SPEC.md`, `DIRC_SPEC.md`, `KW_SPEC.md`, `MOM_SPEC.md`: how a new business scan is done. Follow them exactly.
  Their output paths are relative to the repo root.
- `mapbg.html` + `darkmap.py` + `darkmap.css`: the classic page's 3D map, converted to dark by build.sh.
- `lightmap.py`: makes `../map-light.html`, the same map recolored to the white brand. The main page shows it behind
  the home screen and the scan (real streets and roaming people). It starts loading at once and the drawn map stays hidden
  (`mapwait`, a plain background) until it fades in, so the page never swaps maps; the drawn map shows only if the live one fails or takes over 8s.
  On Scan it stays hidden until it has jumped to the business: it shows flat and zoomed out, then tilts into 3D as it zooms in,
  and the competitors pop up after. `LAIR.focus` flies in last, after `ldBuild()`: any padding change stops a flight (that left the
  map flat). `tests/v2map.js` checks it (with `MAPLIBRE_DIST`).
- `quiktox-audit.html`, `qx6.py`, `extract.json`, `art.json`, `vouch.json`, `hud_ev.json`, `hud_fix.json`, `logos.json`: shared content (Quiktox demo data, news, references, illustrations, logos).
- `tests/`: Playwright checks, run from `_build`.
  Main page: `tests/serve.sh node tests/v2.js <slug> [<slug> ...]` (every chapter, errors and overflow), `tests/v2r.js` (window sizes and phones),
  `tests/fallback.js` (no answers, all answers and a friends-and-family code: no NaN, $0 or empty headline), `notscored.js` (also: full audits are
  team-only), `saved.js`, `intro.js`, `v2map.js` (map and checkout) and `shell.js`.
  Story page: `tests/story.js [<slug> ...]`, `story-notscored.js`, `story-saved.js` and `rebrand.js`. Classic page: `tests/audt.js` and the others.

## Speed (first load)
- Each demo business's data is its own file, `sets/<slug>.json`, fetched when that demo opens (`loadSet()`); the page keeps only
  their names (`DEMOS`, for the search box). A `?b=` link starts fetching its file from the `<head>` while the page loads.
- The first screen ships as plain HTML (`_build/find-shell.html`, captured from `vFind()`), so the headline paints before the
  script runs; links to an audit or demo (`?b=`, `?audit=`, `?id=`, `?q=`) keep the small loader instead.
  `tests/serve.sh node tests/shell.js` fails if that HTML drifts from what the script draws: re-capture it as the test says.
- sales.py strips comments and indentation from the styles and the main script. Fonts are self-hosted (no Google Fonts, also
  in `map-light.html`, which reuses the page's cached font files). The live map starts loading right away.

## Main page notes
- How AI picks (`vHow()`, `HOWR`): the six rules, taught before the score so the owner knows what the numbers mean. One rule per
  step: the rule's headline, then a big illustrated panel for the current rule (left) beside the six rules as a list (right: every rule
  by name, past ones with a green tick, the current one raised, later ones in grey; any rule opens with a click or Enter, so the rep
  can jump between them without Next step; the icon circle is `.hwico`, the words `.hwrt`), then
  "See your score". Scan's "See your results" and "Skip to results" land here; "Skip to the score" jumps past it. The words are the
  story page's (`RULEW`, `LRT`): change them in both templates. Numbered here (1 to 6) because the rep paces them one by one.
- The pictures (`hpArt(i)`, one panel per rule) are product screens in the LocalAIRegistry.com / lumiscognition.com look, not drawings:
  white cards with hairline borders and soft shadows on a light blue tint, small uppercase labels, status chips (green Strong /
  Matches / Named, amber Fair / Wrong details, red Missing / Not found / Not named), no outlines, offset shadows or stickers.
  Each panel is built from this business's own scan and says so ("From your scan" plus where it came from), and no two share a
  form, so each rule reads at a glance (`.hv*` classes):
  1 a question: their town search crossed out, then the same need asked to AI with each detail highlighted in its own color and
  numbered (best, their type, their town, a service), matched to a numbered fact card (Google rating and reviews, business type,
  address, whether the website mentions the service; no hours, the scan has none); 2 a funnel: Google's 10 results (map's top 3
  named) narrowing to AI's one answer (`rd[].ai`, never Google's names passed off as AI's), with "not in the answer" under it;
  3 head to head: you against the best nearby per signal (reviews, news, directories, videos, links from `aud2`), bars pointing
  apart, the winner's darker; 4 a hub: their Google name, phone and address in the middle, a line to each directory (solid green
  matches, amber dashed wrong details, red dotted not listed; `found['Directory listings']`, 8 at most); 5 a gate: services people
  search for pass through their homepage to "AI learns you do" or stop at it (`demand`; places stripped from each search with
  `vol_loc.search_towns`, the metro and state names, then grouped by service, on the page when any of its searches is; a mix of
  missing and found, counted over all); on phones the right column folds into a tick or cross; 6 a loop: the business AI names
  most at the center of the wheel (Named by AI, more people call, more reviews, named even more) beside who AI names most. A scan without that data gets the same panel with neutral
  sample rows, labeled "Example · sample data, not yours" (`hpArt0()`); never made-up numbers as theirs. `hwIco()` is a numbered
  circle (current), a green tick (done) or a thin line icon (coming up). Panels fade up once (`.hwgo .hwk1`..`hwk5`), never loop,
  and are still for reduced motion. Template words stay industry-neutral; names, searches and numbers come from the audit.
- Rep training follows this page: `.github/workflows/audit-training.yml` re-shoots every step with the demo business on each change
  (`_build/training-shots.js` → `ai-audit/training/NN.jpg` + `steps.json`). Sales Ops reads steps.json for the "Running the AI audit"
  practice with Marcus and the rules course. When a step is added, renamed or removed, update the talking points in Sales Ops too.
- Plan has 4 steps: the overview, Will it pay? (`vWorth()`), the full agency comparison (`extract.json` "cmp") and First 12 months
  (`vPlan12()`): six step cards, one per phase (`P12S`: month 1, 3 with the day 90 tag, 4, 6, 8, 10), each item an icon and a 2 to 3
  word name (`P12`, icons `P12I`) with how often only as a short tag ("4/mo"); `extract.json` "plan" rows stay the source, in order.
- Proposal (`vProp()`, one page; the old executive summary and its "What it would take" are gone, Will it pay? has that math):
  where you are (one location: gauge, AI answers that name you, checks passed, who AI names instead, already ahead on, what you
  told us; a brand: every location as a card with its score, AI share and top 2 fixes, tap one to switch, plus an all-locations
  total), what we fix first for that location (top 3: status, its measure against the best nearby, "Our fix:" from
  `SVC`, the month it starts, `PSTART`; tap to open the check), and the plan card (price, guarantees, Book a call, payment or, for a
  brand, the rate call). Copy link and Email or text sit by the title. In the 11 checks, "What we found" shows each check's chart and findings table (`found` in biz JSON).
- Checkout (Get started, or the proposal's payment link): step 1 takes name, email, phone and a promo code (checked by
  `/billing/promo`), then `/billing/subscribe` creates the subscription and step 2 shows Stripe's Payment Element inside
  the popup (Stripe.js from js.stripe.com; card numbers never touch our servers). Prices and codes live in Stripe.
  Next never opens checkout. Reps (team key) also get "Send follow-ups" on the proposal, which calls `/leads`.
- Tests: `tests/v2map.js` checks the live map and the checkout. Set `MAPLIBRE_DIST` to a local maplibre-gl/dist/ folder
  to test the live map where map tiles are blocked.
- Look: matches the new website (/home/drafts/home-2/): self-hosted fonts from home/assets/fonts, regular-weight Hanken headlines in grey then ink, Bricolage eyebrows, blue pill buttons (a trailing arrow becomes a chevron chip via chipify()), hairline cards on white. It lives in the "2026 site look" block at the end of the stylesheet.
- Back and Next (top right) keep one fixed size on every step, though Next's label changes (Next step, Next, Last chapter), so Back
  never slides under the pointer; the phone bar's Next is fixed too. Test: `tests/navfixed.js`.
- Phones and tablets (in person): a bottom bar (`dock()`: Back, chapter and step, Next) replaces the top buttons; swipe left or
  right anywhere outside tables, sliders and side-scrolling rows moves a step; the screen stays awake (Wake Lock) once
  touched; Add to Home Screen opens it full screen. Why us stacks its three cards. On small
  phones the agency comparison has a Basic / Intermediate / Advanced picker, and the 12-month step cards stack. The test scripts click `#dock [data-nav="next"]` on phones.
- Status names and colors are the same on every screen: Passed (green), Needs work (amber), Failed (red), in that order.
  A check lair-api couldn't score has no status (`st` null or empty, e.g. Web management when the speed test times out twice): it reads
  "Not scored" (grey, `stName()` returns 'u'), is counted on its own ("N not scored" beside the totals, only when N > 0), and is never
  listed as something to fix. Test: `tests/serve.sh node tests/notscored.js` (lair-api mocked).
- Why us (`vWhy()`, three columns): one real result (`CARDS`: a New York plastic surgery practice's monthly Google visits from Semrush, `LX`;
  never named, only its type and city, with the source on the card), "Who vouches for us" (`WHYV`, picked by name from `FACES`: Dugar, Mauricio, Lisiecki, Bhatia, Dhillon, Linda Rank), and
  the safe panel with the same faces. Never add a result without real monthly numbers: the old cards with made-up paths are gone.
- 11 checks, step 1 "Your Blueprint" (`vBlue()`): what the Blueprint is, said plainly before the wheel. Their registry page, like a Yelp
  page for the business, the single source of truth our team keeps with them: the sites AI reads today on the left (`BPSRC`), arrows both
  ways ("We pull in what's out there", "We send out the fixes"), a real screenshot of a live registry page in the middle (`assets/blueprint-example.jpg`:
  QUIKTOX, Costa Mesa, localairegistry.com/biz/ca/costa-mesa/quiktox... at 960px wide, in page order: the top, Services, the first part of "All the details", then Reviews,
  opening at the top, which they scroll themselves inside its browser frame (`.bpscr`, wheel, touch or the
  arrow keys; a "Scroll to see more" chip hides once they do); labeled "A real Blueprint: QUIKTOX™, Costa Mesa"), then "AI reads it first" to the
  assistants (`BPAI`), and four steps underneath (pull it all in, fix it in one place, send it everywhere, AI reads it first). Plays once.
  Links into the results (proposal fixes, the Google profile popup, brand rows) open step 3 (`go('checks',2)`).
- 11 checks, steps 2 and 3: the flywheel in blue first (What we do: the Blueprint slide), then Your results, where each check turns red, amber or
  green (status, finding, one "you vs. competitors" measure). Switching tabs animates each node from one color to the other (`WMODE`, `.fw.flip`).
  Phones get the same wheel sized for the screen (`.fwm`: numbered nodes around the Blueprint, no outer labels) with the check names in a
  2-column list under it; both animate on the switch.
  When no competitor does better on the measure, its label adds "nobody nearby does better yet".
- Blueprint slide (11 checks, What we do): each check shows its "how we fix it" drawing from the classic page
  (`hud_fix.json`), written by sales.py to `../fix-ill.json` with "record" renamed Blueprint ("Your Blueprint™", same as the
  team's LAIR-11-checks-animations files), loaded only when the slide opens; each plays once when its check opens (no replays).
  The main page restyles them in CSS only (`.fixill svg ...`, the classic page keeps the originals): strokes stay hairline at any size
  (`vector-effect:non-scaling-stroke`), card outlines turn light grey with a soft shadow, on the same light blue tint as How AI picks.
- Assurances follow the business type (`trustMed()`): medical practices
  show $750K insured / HIPAA BAA / US-based team; everyone else (dispensaries, shops, vets, unknown types, and the first screen before a business is picked) shows Guaranteed
  by day 90 / Month to month / US-based team, the Why us panel reads "Easy to say yes to", the plan and proposal cards drop
  the badge row (their list already says it), and Why us ends its title with "Easy to say yes to".
- Proposal: the rep's send button reads "Email or text this proposal" (it calls `/leads`), so nothing says "rep only" on screen.
- Area exclusivity is described without a set distance ("one business like yours per area").
- What it's worth uses the house math: searches a month × 2.3% (Ruler Analytics) × the average price, with a slider (the story page adds more factors, below).

## The story page (`ai-audit-story/`, `vStory()` in `story.tpl.html`)
Every section's headline is the finding itself, one sentence with a real number; one picture each; the source under it. Built only
from the audit's own data: a section without its data is left out, never shown with dashes. Serif headings use Newsreader
(`assets/newsreader*.woff2`, OFL). Motion follows the USDP proposal (the north star): the page is read like a story, so every
block arrives as it scrolls in, not whole sections at once. `stMotion()` turns each section's direct children (kicker, headline,
picture, text, source) into their own reveals; lists named in `STG` stagger their items; gap cards rise in turn and their pictures
assemble piece by piece; chapter cards drift (parallax, `stDrift()`). Numbers count up, bars grow and charts draw when their own
block comes in (`.rv` → `.in`, `stCount()`). CSS written as `.in .stX` is rewritten to `:is(.in .stX,.stX.in)` so it fires on the
block itself. Gap pictures assemble with `opacity` and the `scale` property, never `transform`: CSS `transform` overrides an SVG
element's own `transform=` position and stacks every icon at 0,0. All of it is off for reduced motion. Charts show each month's values on hover or tap. A thin bar under the nav shows progress.
- Names on a search where the business isn't named: `ai` on each row (lair-api) lists the rivals AI actually named, shown as "AI names".
  Without it, the names are Google's map pack and are labeled that way ("Google shows first", "Who Google's map shows instead"), never as AI's.
- Insight engine (`stInsights()`): reads every data source and returns ranked findings `{id, sec, tone, w, big, lab, h, p, fix}`.
  Findings: Google visits falling or rising against the fastest-growing rival (`S`), AI knows you by name but doesn't pick you, the
  paradox (Google top 10 vs AI picks), review volume, map packs, searched services the homepage never mentions (`demand`), market
  change or real seasonality (`vt`), cost per click, an open field, a rival heating up (`mom`: new links up 30%+, else new ranked
  searches), searches a month where AI names someone else, and clear strengths. Weights follow the owner's goal (`ANS.goal`) and the
  rival they named (`ANS.rival`). Never a claim the data doesn't back: a finding with missing data is skipped.
- The arc never changes; the data fills it. Each act opens with a chapter card (big outlined number, line-art drawing that draws itself).
  No fill-in-the-blank openers and no thick underlines under numbers.
- Cover (navy, animated glow, stars, rings): the headline always leads with the business ("AI named <business> in N of M answers"),
  never a rival's name; the phone shows the business's own name in the answer, or "Not in this answer yet". Motion (`stHero()`):
  headline words rise in one by one, chips pop, the phone cycles through the assistants (typed question, a dashed beam from the
  assistant answering, dots, the answer), shooting stars, pointer parallax. Off for reduced motion.
- One core message, said once (`st-sum`): a short, pointed headline ("AI names you in X of Y answers. About Z <noun>s a month go
  to someone else."), then the AI score card (`.staisc`: their score, the top rival nearby, the area average, and "The 11 things in your Blueprint raise it"
  linking to the wheel), then one quiet card of dots (`stSumDots()`, `.stsumd`: one dot per AI answer, a row for "You" and a row
  for the leader, plus one line with the searches a month), then "Why, and what we do about it" as a light list (`.stwhy3`: the
  top 3 findings, always one strength, each a colored dot, the number in bold and an arrow to its section, plus a Day 90 row
  linking to the plan). The summary ends with a quiet "What we looked at" line (answers read, searches, rivals, months of data) and the "Share the preview" button (`.stmeth`); the cover stays clean: kicker, prepared for, headline, one lead sentence and the phone. After a jump from one of these rows, a navy "Back to summary" pill (`.stback`) floats at the bottom;
  it takes them back to the summary and leaves once they return there. Keep it calm: no big number tiles here. When they're already named at least as often as every
  rival, leading can read as "it's working", so the headline turns to the gap ("No rival gets named more than you. Yet AI
  leaves you out of X of Y answers…"), their empty dots get a coral ring and the card ends with "The opening is the N
  answers that leave you out". No KPI tiles
  elsewhere repeat these numbers.
- Every section ends with "What it means" (`stSo()`, the implication in one sentence) and, where we act, "What we do about it"
  (`stHelp(text, example)` shows one line: the specific example built from their data, else the general line). The fix is told
  inside the story: chapter 3 ends with a navy link card into the Blueprint ("These N usually take a separate vendor each. We fix
  them as one plan: the Blueprint"), and the plan timeline lists each month's checks (`FIXM`). Gap cards carry no fix line.
- 1 How AI picks a business (`st-answer`): opens with `stHow()` (section `st-how`, "What AI looks for. And how you measure up today."),
  a static scorecard, no scrolling book and no rule numbers: one card per rule (`RULEW` name, `LRT[i][2]` explanation, this business's own
  result, green good / coral bad / blue context), each linking to the section that proves it. Fewer than 3 rows with data: left out.
  Then "How AI answers today" (`st-answer-1`; `#st-search`, `#st-answer-2`, `#st-score` are anchor spans) and "Every question we asked"
  (`st-asked`): one row per question with a check or cross per assistant ("No reply" when an assistant returned nothing) and who was
  named instead (AI's names, else "Google's map:" names), plus the brand question ("Asked about you by name"). It is there to talk
  through how AI sees them, question by question. Stacked rows on phones.
- 2 Your local market (`st-market`, `stLocalSecs(A,L,INS,part)`), in this order: who owns the town on Google's map (share of map pack
  spots, specialists holding #1, names containing the town; holds a `#st-pack` anchor, and the map pack matrix shows only when this
  section has no data), your Google visits, what people search for plus search demand and cost per click, then the local search
  calendar (each search's months against its own typical month, spikes capped at 3x) as the plan's timing. When a rival's visits are
  more than 20× yours, the chart shows yours alone plus a side-by-side box (yours last month vs theirs). The 12-month demand chart
  shows only when there's no calendar (it was the same seasonality twice). Each section closes with `stSo()` and `stHelp()`: one real
  thing we'd do for this business, built from its own data (its service and town, the map leader, the first searched service, the
  peak month and the month work starts). The Google Ads
  total is no longer its own section; it lives in the cost section's "it's not ads" line (the `adv` insight points at `st-cost`).
- 3 There is no "What's missing" chapter any more: the gap cards ("You pass X of 11") said the same as the Blueprint wheel, so the
  section is switched off (`if(0)holdS=...` in `vStory()`) and every link to `st-hold-1` points at `st-blue`. Act 3 is only the name
  change (`stRebrand()`), when there is one.
- 4 The 11 checks, the 11-spoke Blueprint (`st-hold`, `stBlue()`; headline "These 11 things raise your AI score of N. You pass X of 11 today"): starts all brand blue (`data-mode="pre"`), then when it scrolls into view
  each spoke animates to today's status color (`now`); reduced motion shows today's colors at once. A toggle ("The Blueprint" /
  "Your status today", `data-bm`) switches between the two any time; once tapped, the scroll animation leaves it alone. No all-green
  "after" view (everything green after the fix says nothing). Tap a spoke (or its chip) for today's finding and what we do. Then what's working.
- 5 Why now (`st-now`, `stNow()`): headline in dollars when there is a price ("Waiting isn't free: about $X a month. That's $Y over a year",
  lost customers × spend), the year tile in dollars too; the monthly flow (people who ask AI and book, split into "Go to you" in brand blue and "Go to
  someone else" in red, the two ends far apart), the most-named rival's lead, a rival heating up, falling visits, customers lost a month, one
  business per area.
- The cost (`st-cost`, `stCost()`, a section with no chapter card, "One team instead of nine"): the old way (big total, "9 contracts ·
  9 teams" pill, a segmented bar and the vendor list from `VEND`), a large "vs" badge, then the Blueprint card (ring of 11 dots with
  the Local AI Registry logo in the middle, the plan price, pills: All 11 spokes, One team, Month to month, and the monthly savings).
- Order: worth comes before cost. `vStory()` runs `chS+act1+act2+act3+act4+act5+act7+act6+planS`: Why now, What it's worth, Cost, Plan
  (nav: Summary, How AI picks, Your market, The 11 checks, Why now, Worth it, Cost, Plan). The plan (`st-plan`) is its own section after the cost.
- 6 What it's worth (`st-prize`): see below.
- What it's worth: "N new customers a month pays for it", lost customers × average spend, then:
- The prize, told in patients, not big dollar totals: "N new patients a month covers the plan; AI sends about M a month
  elsewhere" (dots), then where the M come from (`stChain()`; the math lives in one place, `RATE()`, `capN()` in `story.tpl.html`):
  searches a month × 2.3% act (Ruler Analytics) × 36% let AI help them choose (rater8 2026 Patient Choice Report: 36% of
  patients who looked for a doctor in the past year named AI tools as an influence) × for plastic surgery only (`SURG()`,
  category `plas`) 38% of consults go on to surgery (Boudreault et al., Annals of Plastic Surgery 2016, UC Davis: 262 of 687)
  × share AI gives someone else. Then capped at the owner's capacity answer (`cap`), with the uncapped number in the source.
  Every screen (summary, worth, proposal, Why now) uses the same `RATE()`; never a bare 2.3% again. When N is more than M it says so
  plainly (and, for a business already winning, that the plan protects the lead). No cited price: the M only, and "Set your average
  spend". "Change" next to the price lets a rep type the owner's real spend (saved as their answer). Then a matched case study
  (`CARDS`, own line chart), the plan (one timeline, `.stlt`: kickoff this week, then months 1 to 8, day 90's guarantee on the track, the failing checks fixed in each month as chips, and month 1's top 3 fixes only when they gave a goal; then the price card: $5,000 or the promo price, the 4 promises, Get started, Have a code?), the team ("Where our team built its experience" logos from
  `_build/explogos.json`, written to `xl/`; "Trusted by aesthetic and medical leaders": the AMP proposal's 12 doctors in its order, as
  grayscale circles),
  a closing band ("Be the name AI gives in <town>." + the guarantee + Get started), and "How we measured".
- Checkout (Get started, top bar or plan): step 1 takes name, email, phone and a promo code (`/billing/promo`), then
  `/billing/subscribe` and Stripe's Payment Element in the popup. Prices and codes live in Stripe.
- The guarantee is worded the same everywhere (`G` in `story.tpl.html`): "You appear in AI answers by day 90, or billing stops and we
  keep working until you do."
- Phones (`@media (max-width:600px)`, the last blocks in the story CSS): a one-row top bar where the chapter links fold into a
  "current chapter" pill (`.stcur`, number + name, updated on scroll) that opens them as a dropdown (`nav.open`); the cover phone
  becomes a static chat card (bubbles as chips, no beam or pins); chapter cards without the big outlined number or the art;
  headlines 26px; gap cards as a swipe row (`.sthg.stswp`, with a "Swipe to see all N" hint); Blueprint detail box sized
  border-box; gap pictures capped at 120px tall, Blueprint list without status words (the color says it), Why now's split as two
  readable tiles (`.nmob`) under the drawing, doctors in 3 columns. Headlines (`.sth`) only fade in, never slide, so they don't hang
  over the card below. Check every change at 390px wide (`devices['iPhone 13']`).
- Plain language first (the layman pass): the page is read by owners, not marketers. One headline, one picture, one takeaway per
  section. "What it means" and "What we'll do" sit side by side in one takeaway card (`.sttk`, wrapped in `vStory()` when a
  `stSo()` is followed by a `stHelp()`). Sources sit behind a small "Where this comes from" tap (`stSrc(t)`; `stSrc(t,1)` keeps a
  label visible). Chapter cards open with a question that carries the story on
  ("So who is winning <town> instead?") and their number matches the nav (`{{N:<id>}}`, filled in by `vStory()`). The local market
  shows the map and the top 5 searches; the Google visits chart and the search calendar sit in "See the numbers" (`.stmore`, a
  `<details>`; `stTo()` opens it when a link points inside). Checks use plain names (`SHORTC`: Reviews, News coverage, Search basics,
  Photo tags, Website care, AI tracking, Articles about you, Best-of lists), "Google's top 3 map spots" never "map pack", and the plan
  phases (`PHS`) avoid SEO terms. The worth section shows "Based on $X average spend per <noun>. Change" (`stSpendVis()`).
- Design pass 3 (calm, clean): nav labels are short (Summary, How AI picks, Your market, The 11 checks, Why now, Worth it, Cost,
  Plan) so the bar fits from 1024px (between 601 and 1180px the number dots and the wordmark hide). Chapter cards have no
  big outlined number (it disagreed with the nav's numbering). Navy is kept for chapter cards, the Blueprint price card, the price
  card and the closing band; callouts (`.stcall`), the worth total (`.stworth2`) and a lone "What it means" are white cards.
- CSS class names are global and short ones clash: `.ld` is the full-page loader cover (it blanked the cost section once), `.bk` is a
  button, `.stx` is the chart hover overlay (absolute, inset 0), and `.pin`, `.new`, `.rc` are taken. Prefix new classes (`st…`, `cs…`) and grep the template before using one.
- Status names and colors are the same everywhere: Passed (green), Needs work (amber), Failed (red), Not scored (grey, `stName()` 'u',
  never listed as a gap). Test: `tests/notscored.js`.
- Case study: only real data (`CARDS`, monthly Google visits, Semrush; the practice stays anonymous). No illustrative paths.
- Assurances follow the business type (`trustMed()`). Never promise one business per area or an open spot: the wording is soft
  ("Limited spots": "We take on a small number of businesses like yours in each area") so more than one practice in a town can be
  taken on later. The root `index.html` still mentions area exclusivity; it is off-limits for edits, so change it only on request.
- Rules carry through the story as a small pill over the section that proves one ("How AI picks" + the rule's name and its one-line
  explanation, `stRule()`, `RULE_FOR`, `RULEW`, `LRT`): How AI answers today and Every question we asked, the Blueprint, the name
  change, What people search for, The clock. No numbers on the rules (there were too many numbers: rules, checks, questions, score).
  The rules live only in this page and the main page's How AI picks chapter, never in client proposals or the `/a/<id>/` preview.
- Takeaway pairing: `vStory()` wraps a `stSo()` with the `stHelp()` right after it; the regex must not cross a `</p>` or `</div>`, or a
  section with no `stHelp()` swallows the sections after it.
- Questions can't freeze: `drawQ()` wraps `drawQ0()`; if drawing a question throws, that question is marked skipped and the next
  one shows. `addFinding()` in `qAnswer` is guarded the same way. (Both templates.)
- Explainer scenes (`stScene()`, `SCN`, `SCN_FOR`, words from `SCX`): a quiet, plain-language picture beside the headline of the
  sections where one explains the idea (`stSec()` puts them in `.sthx`: headline left, scene right; stacked under 900px): Google's top 3 map spots (map),
  searchers to AI to two lanes (worth), the road to day 90 (plan). Only these. How AI answers, what people search for, the name
  change and what holds you back have none on purpose: those headlines sat lost among diagrams, so keep them plain.
  They are not the main attraction: no card, max 600px wide, muted caption; steps `k1`..`k5` fade in once in about a second and
  nothing loops. Names come only from the audit,
  else neutral words. Text lives inside the SVG (640 wide), so keep labels short and check at 390px.
- Keep it short: gap cards show the first sentence of the finding only (`stFirst()`; the full text is in the closed table), the
  searched-services finding groups searches by service ("laser hair removal near me" and "... <town>" are one service, their
  searches added), and the searches table leaves "who wins it" blank when the scan has no name for it.
- The cover phone and "How AI answers today" use the most-searched question where AI named someone (`.c`, live scans' `.ai`, or
  the business itself), not simply the most-searched one, so a live audit always has its phone.
- Name change (`stRebrand()`, `RB`): when a business changed its name, our team researches it by hand and saves it on the audit with
  lair-api `PUT /audits/<id>/rebrand` (team key; `DELETE` removes it). `GET /audits/<id>` returns it as `rebrand`, and the story shows
  "Your name change" at the top of chapter 3, plus a "Google visits since ..." finding in the short version when visits fell 25% or more.
  Nothing is shown without it. Shape (every part optional except `old` and `new`; leave out a part you have no data for, never guess):
  `{old,new,old_site,new_site,asof, ai:{engine,linked,old:{name,site,address,phone},new:{...},stale_sources:[],src},
  visits:{months:['YYYY-MM'...],series:[{site,role:'old'|'new'|'other',v:[monthly Google visits]}],src},
  search:{kw,vol,loc,others:[look-alike names in the results],own_panel,src}, links:{domains,dead_pages,dead_links,home_forwards,
  dead_examples:[],ok_examples:[],src}}`. Data comes from DataForSEO (Labs historical rank overview per site for visits, Ads search
  volume and a live SERP from the client's city for the old name, Backlinks for links and 404 pages, the ChatGPT scraper asking about
  each name); cite it with the date in each `src`. Client data stays in lair-api, never in this public repo. Test: `tests/rebrand.js`.
- In the story page, the old step-by-step screens (`vScore`, `vAsk`, `vChecks`, `vWhy`, `vPlan`, `vProp`, `vSum`) are not reachable; they are the main page.

## Multi-location brands (main page, reps)
- `?audits=<id>,<id>,...&brand=<name>` (2 to 12 saved live audits, one per location; team key needed, else the first one's preview)
  opens them all as one brand (`BRAND`, `brandStats()`, `vBrand()`, `brandPost()` in `sales.tpl.html`). Each location is a normal
  live scan, run first (`?id=<place>&fresh=1`, or lair-api `/audit`). `brand` is optional: without it, the names' common start.
- The top bar is personalised: the brand's name and a location picker in place of the wordmark (`brandPick()`); switching keeps the
  chapter and step, and each location keeps its own answers. Chapters show as small numbered dots (done ones ticked), and only the
  current one opens into a pill with its name and step ("How AI picks · 1 of 6"); hover a dot for its name. No separate step dots.
  The step buttons never shrink (the chapter row gives way first); `tests/brand.js` checks it fits at 1280, 1767 and 1920 wide. Every other chapter is that location's own audit, unchanged.
- A Locations chapter sits before Score (3 steps): the scoreboard (AI score vs area average, AI answers that name them, local searches
  and what they're worth, with an all-locations total), who AI names instead in each city (and the visits AI sends elsewhere), and
  one brand's Google profiles side by side (name, phone, website, reviews; a phone unlike the rest shows red). A row opens that
  location at the matching chapter (score, Ask AI, 11 checks).
- Will it pay? adds a line with the all-locations total. The plan shows the standard $5,000 per location against the 9 vendors'
  $14,250 per location, times the number of locations; there is no brand price on the page and no checkout ("Book the rate call",
  Calendly): the combined rate is agreed on the call. Prices on the plan and proposal read "per location"; promo codes are hidden.
- Test: `bash tests/serve.sh node tests/brand.js` (two demo sets as two locations, lair-api mocked). No client data in tests.

## Intro (main page only)
The six-scene intro plays over a saved audit link only with `?intro=1` (full audits are team-only, so visitors never reach it). "Watch the intro"
shows by the Proposal's title with `?intro=1`. Test: `intro.js`. The story page has no intro.

## The AI score is the monthly report's score (live scans from Dec 22, 2026)
- lair-api works the audit's AI score out the same way as the practice reports, so a prospect's audit score is the number their
  monthly reports start from. How it is worked out is documented only in lair-api (`CLAUDE.md`, `app/audit/score.py`), which is
  private; this repo is public. Don't write the score's parts, weights or math here, in a template or in a test.
- Clients never see the formula: the score popup (`popHTML()`, both templates) only says what the score is, for new and older audits.
  Test: `tests/serve.sh node tests/score4.js`.
- An AI answer names a business when it names it anywhere (the reports' rule). The top-3 rule (Dec 18 to 22) is gone.
- Businesses outside our known types (med spa, dentist, dermatologist, plastic surgeon, dispensary) get the searches people really
  type: a small model suggests phrases and Google Ads volume picks the most searched ("auto bodywork mechanic", Google's label, had
  no volume and its Google searches failed; "auto body shop" is what people type).

## Adjust searches (reps, saved audits)
- On a saved live audit with a team key, What it's worth (main page, under "Searches a month") and Worth it (story page, under the
  math) show "Adjust searches" (`adjHtml()`, both templates). It opens a small popup for extra towns, services and a metro, then calls
  lair-api `POST /audits/<id>/refresh-searches` with them; lair-api recounts in place (same link) and the page reloads. lair-api's
  `vol_loc.check` (`low`: few searches for the type; `rivals`: rivals' websites get far more Google visits) shows a coral
  "check before sending" line beside it. Demos never show it. A scan link can carry the same: `?id=<place>&towns=&services=&metro=`.
- The search total says "across N places near you": lair-api counts "near me" searches by county, so they aren't all towns.
- Test: `tests/serve.sh node tests/adjust.js` (lair-api mocked).

## Searches for the owner's top services
- When the services question (`grow`) is saved on a live audit with a team key, `svcSearch()` (both templates) calls lair-api
  `POST /audits/<id>/service-searches`: real monthly searches for "<service> near me" (trade area) and "<service> <town>"
  (state), plus Google and the 4 AIs for "<service> near me" with the same rules as the scan. The rows come back in rd/cr
  marked `svc`, sort first in Ask AI ("You want more"), and their volumes join What it's worth. They never change the AI
  count (`aiTally()` skips `svc` rows) or the 11 checks. Test: `tests/serve.sh node tests/svc.js`.
- Service names come from the site's menu ("Skin Texture", "Injectables"), which people rarely type; Google then has no
  volume and the row shows "–" (never estimated).

## Ask AI: which searches, and how they were made
- Step 1 is "What <customers> ask, and where you rank" (layout A): three numbers (AI answers that name you; searches where no AI
  names you; searches where a rival is above you on Google's map, from `packs`), then one row per search with a circle per engine
  holding the place that answer gave them: Google's from `rd[].rp[0]` (older audits: `g`, "#2"), each AI's from `rd[].rp` (lair-api,
  their place among the businesses the answer names). Solid green 1, green 2 to 3, amber 4 or lower, grey "–" left out, empty
  couldn't be read. Named with no saved place (older audits, or the order couldn't be read) shows a tick, never a guessed number.
  "Above you on Google's map" lists the map's names ahead of them ("Nobody: you're first" at #1; AI's names, labeled so, when there
  is no map). A "Who takes your spot" strip (`spotTally()`, shared with step 2) closes it. Phones show each circle as "GPT 2".
- lair-api picks the 6 everyday searches as a mix, so the business's own town isn't in every one (a small town's name makes a
  search easy to win): two name the town (one is the best-of search), two are "near me", and two name the metro's main city when
  customers travel that far ("plastic surgeon denver" for Lone Tree); in the metro's own city, a third "near me" one instead.
  Two or three ask about the business's services, taken from its website's menu when it lists ones we know.
- Each row shows a small tag for its kind (`askKind()`: Your town, Near me, Big city; older audits without `rd[].k` are tagged by the
  town's name) and "From your site" when the service came from the website (`askSvc()`).
- "How we searched" (`askHow()`, a `<details>` under the table) says how: Google from the business's address, signed out with no
  history (like an incognito window); the assistants with web search on, each search a fresh chat, "near me" asked as "in <town>";
  the mix of searches; and where the services came from (`D.how`). Lines without data are left out.

## One count of "AI answers that name you"
`aiTally()` (same on both pages): AI assistants only (not the Google search column) on everyday searches (not searches for the business's own name).
It reads the AI monitoring check first ("named you in N of the M"), then the scan's AI rows. Never the scan's
`answers_naming_you` totals: those include searches for the business's own name and AI Overviews.
The story's cover, scoreboard and prize all use it, and the money math uses it as the share AI gives you. Ask AI's result column
counts AI answers only; its Google column (top 20 on Google search) is shown for reference, with a line saying so.

## Price anchor and promo codes
- Promo codes: "Have a code?" on the plan, the checkout's own field, or `?promo=CODE` in the link . lair-api checks it against Stripe (`/billing/promo` returns `duration`, `duration_in_months`, `program`).
  A code that lasts a few months shows "for your first 90 days, then $5,000/mo"; a friends-and-family code (`program` "ff") also shows
  the referral terms (refer 3 paying clients in the first 90 days and keep the price for life). The prize uses the promo price.
  The code is remembered per audit in the browser (`lair-promo:<audit>`).

## Live scans (lair-api)
- API: https://lair-api-hps5or6egq-uw.a.run.app (`/places/autocomplete`, `/audit` streams NDJSON, `/audits/<id>` returns a saved scan).
  Its `d` result has the same shape as one `SETS` entry, so a live scan loads straight into this page.
- Scans and live search need a team key (`X-Team-Key` header). Open any page once with `?team=<key>`: it is stored in that
  browser's localStorage as `lair-team` and removed from the URL. Never commit the key.
- Flow, one screen: picking a live search result (or `?id=<place id>` / `?q=<name>`) runs the scan on the Scan chapter's map
  as it happens (about 3 to 4 minutes): the progress follows the API's real steps and the pop-ups are its `find` facts
  (`liveScan()`, `LSTEP` in `sales.tpl.html`). When it finishes the URL becomes `?audit=<id>#scan` and "Your audit is ready"
  shows. Saved `?audit=` links open the scan already finished (no replay); they need a team key (see below).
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

## Full audits are team-only; prospects get the preview (`/a/<id>/`)
- lair-api's `GET /audits/<id>` needs a team key. The page sends the stored key (`lair-team`); without one, or when lair-api refuses it
  (the key is then forgotten), `?audit=<id>` goes straight to the audit's preview, `/a/<id>/`, and never asks lair-api.
  Reps: sign in once per browser (Team sign-in on the home screen, or a `?team=<key>` link) before opening `?audit=` links.
- `?b=` demo businesses are unchanged: their data ships with the site (`sets/`).
- The page's code (and this repo, which is public on GitHub) still holds the method; only each client's audit data is private.
- Test: `tests/notscored.js` (no key and a refused key both open `/a/<id>/` without asking lair-api).

## The preview (teaser) at `/a/<id>/`
Every audit's share link, https://audit.localairegistry.com/a/<id>/, is the teaser: a short static preview made to send before the
intake call. `a/<id>/index.html` plus `card.png` and `card.jpg` (the link preview, 1200x630, drawn by `_build/share/card.js`: navy,
the business name, their Google rating and reviews, and a phone-style AI answer to their own question with an "Is it you?" row;
og tags use the ~80KB jpg because WhatsApp skips previews over 300KB; the png stays because the share-links workflow checks for it).
- Built by `_build/share.py` (CLI) with `_build/teaser.py` (the page). Needs a team key in `LAIR_TEAM_KEY`, node and Playwright:
  `python3 ai-audit/_build/share.py <id> [--name "Exact Name"]`, `--new` (last 14 days, no page yet) or `--all` (rebuild every page,
  keeping each one's business name). Testing from a saved copy: `python3 ai-audit/_build/teaser.py --json <file> <id>`.
- Why a separate static page: the full audit page holds the method (check names, what fixes each, the plan, the vendor math). The
  teaser has only the facts it shows baked in: no API call, no method in its source.
- Its facts come from the story page (`/ai-audit-story/`) through the opt-in `window.__teaserData` hook in `story.tpl.html` (only with `?_teaser=1`),
  read by `_build/teaser/extract.js`, so its numbers always match the full audit. The look is `_build/teaser/tpl.html`.
- Shows: their AI result and a real answer (labeled Google's map when it is), who AI names (top 3 rivals with at least 1 mention), the
  patients and spend going elsewhere, the 11-check score as locked dots plus ONE sample finding, how we differ from a rankings report,
  and locked cards for what the full audit holds. CTA: book the walkthrough (Calendly, business name prefilled) or text us.
- Never shows: the names of the checks, what we'd do, the plan, the price, sources or vendors, the search list. noindex.
- Automatic: `.github/workflows/share-links.yml` runs every 10 minutes, asks lair-api (`GET /audits?since=`, team key in the
  `LAIR_TEAM_KEY` repository secret) for audits finished in the last 14 days and runs `share.py --new` for those without a page,
  then commits and publishes. Actions tab > "Share links for new audits" > Run workflow runs it right away.
- The story page's summary has "Share the preview" (`[data-stshare]`): the phone share sheet on touch screens, else it copies `/a/<id>/`.
  Until that page exists (`shareProbe()` checks `card.png`) it says the preview is ready in a few minutes.
- `t/<id>/` (the first two mockups) only forward to `/a/<id>/`.

## Questions during the scan
- With a team key, or on any saved audit link (`?audit=`), the Scan screen asks the owner up to 12 optional questions (`QDEF` in `sales.tpl.html`): who's joining
  (owner, marketing lead, clinician, a mix), who they lose customers to, whether that rival works with an agency, services to grow
  (up to 3, or their own), spend (quick picks or a typed amount), how often they come back, what they keep of every $100 (margin),
  new customers a month, how many more a month they could take (surgeries for plastic surgery; caps every count), where most find them, marketing spend a month, and what matters most right now.
  Who's joining only changes emphasis, never data: a clinician gets "what it tells them" on Ask AI and no profit line unless they
  give a margin; a marketing lead gets the 9-vendor price anchor.
  The next question shows as soon as one is answered or skipped. Live scans wait (up to 20s) for the business type so the
  wording fits; "who they lose to" waits for the competitors and "services" waits for the services list.
  "← Back" reopens the previous one with its answer filled in; each has "Not sure" (or similar) and "Skip".
  Answers apply at once, so the story ("See your score" opens it at the top) uses them: spend sets the price, goal leads the
  summary. Saved to the audit (lair-api) only with a team key; without one they stay in that browser.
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
  how many new customers cover the plan, margin adds the profit line, services move those searches to the top of Ask AI, the rival
  is tagged on the leaderboard and on "Who shows up when it isn't you",
  marketing spend becomes the plan's price anchor; new customers, where they find you and marketing spend show as "What you
  told us" on the proposal, and the goal leads its "What we'll do" card (skipped: a focus picked from the scan, labeled so).

## QA before a call (`tests/qa.py`)
Catches results that rest on a test that never ran (false negatives) or that contradict their own numbers. Run from `_build`:
`python3 tests/qa.py` (every demo), `python3 tests/qa.py --audit <id>` (a saved audit, fetched from lair-api with the team key in `LAIR_TEAM_KEY`).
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
