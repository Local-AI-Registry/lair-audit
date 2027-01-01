export const meta = {
  name: 'portfolio-scan-city',
  description: 'City-shared portfolio scan: AI + Google searches once per city, a Google listing check per location, volumes and trends',
  whenToUse: 'Large multi-location accounts where several locations share a city. args: {account:{name,short,source}, out_dir, run_date, searches:[{key,kind,q,prompt}], volume_terms:{town:[...],near:[...]}, trend_terms:{a:[...],b:[...]}, domains:[...], locations:[{slug,name,brand,address,city,state,zip,phone,website}], models?:{gemini,perplexity,claude}, skip?:["volumes","trends","listings"]}. In q/prompt/terms use {city} and {state}. ChatGPT is read through its scraper (real ChatGPT); out_dir belongs outside this public repo.',
  phases: [
    { title: 'Volumes', detail: 'town searches at state level, near-me at city level' },
    { title: 'Trends', detail: 'Google Trends, US volumes, state interest, website data' },
    { title: 'Cities', detail: 'each city: searches on Google + ChatGPT, Gemini, Claude, Perplexity' },
    { title: 'Listings', detail: 'Google Business Profile for each location' },
  ],
}

const ARGS = (typeof ARGS_DATA !== 'undefined') ? ARGS_DATA : args
const RAW = ARGS.out_dir, ACC = ARGS.account, DATE = ARGS.run_date
const L = ARGS.locations
// current AI models for the API engines (ChatGPT itself is read through its scraper); override with args.models
const MODELS = Object.assign({gemini: 'gemini-3.8-flash', perplexity: 'sonar-pro', claude: 'claude-sonnet-5-6'}, ARGS.models || {})
// args.skip: ["volumes","trends","listings"] reuses an earlier run's files for those parts
const SKIP = new Set(ARGS.skip || [])
const S = ARGS.searches
const STATES = {AL:'Alabama',AR:'Arkansas',AZ:'Arizona',CA:'California',CO:'Colorado',CT:'Connecticut',DC:'District of Columbia',FL:'Florida',GA:'Georgia',IN:'Indiana',KS:'Kansas',MA:'Massachusetts',MD:'Maryland',MI:'Michigan',MO:'Missouri',NC:'North Carolina',NJ:'New Jersey',NY:'New York',OK:'Oklahoma',OR:'Oregon',PA:'Pennsylvania',SC:'South Carolina',TN:'Tennessee',TX:'Texas',UT:'Utah',VA:'Virginia',WA:'Washington'}
const sn = s => STATES[s] || s
const fill = (t, c) => t.split('{city}').join(c.city).split('{state}').join(c.state)
const ckey = c => (c.city + '-' + c.state).toLowerCase().replace(/[^a-z0-9]+/g, '-')

// cities
const cmap = {}
L.forEach(l => { const k = ckey(l); (cmap[k] = cmap[k] || {key: k, city: l.city, state: l.state, locs: []}).locs.push(l) })
const cities = Object.values(cmap)
const cgroups = []; for (let i = 0; i < cities.length; i += 2) cgroups.push(cities.slice(i, i + 2))

const CITY_SCHEMA = {type: 'object', properties: {cities: {type: 'array', items: {type: 'object'}}}, required: ['cities']}
function cityPrompt(g) {
  return `Collect REAL search results for ${ACC.name} (${ACC.short}), a multi-location group. Every value must come from a tool result; never guess; null when a call fails.
Load tools with ToolSearch "select:mcp__DataForSEO__serp_organic_live_advanced,mcp__DataForSEO__ai_optimization_llm_response,mcp__DataForSEO__ai_optimization_chat_gpt_scraper".

For EACH city below, run these ${S.length} searches:
${g.map(c => `City ${c.key}: ${c.city}, ${sn(c.state)}. ${ACC.short} locations here: ${c.locs.map(l => `${l.name} (${l.address})`).join('; ')}
${S.map(s => `  ${s.key} [${s.kind}] Google query "${fill(s.q, {city: c.city, state: c.state})}" | AI prompt "${fill(s.prompt, {city: c.city, state: c.state})}"`).join('\n')}`).join('\n')}

A) Google: serp_organic_live_advanced with keyword = the Google query, location_name "<City>,<State full name>,United States" (if it errors, use "<State full name>,United States" and add a note), language_code "en", depth 10. Record:
  map_pack: names in the local_pack, in order (up to 3)
  organic: top 10 organic results as [{pos, title, domain}]
  aio: {status: "text" | "unreadable" (asynchronous, no text) | "none", names: businesses/practices named in the AI Overview text}
B) AI, same rules as the live audit (lair-api):
  ChatGPT = the real ChatGPT, not the API: ai_optimization_chat_gpt_scraper with keyword = the AI prompt, language_code "en", location_name "United States", force_web_search true (model "chatgpt-web"). If it errors or returns no text, retry once.
  Gemini, Perplexity, Claude = ai_optimization_llm_response with user_prompt = the AI prompt and web_search true: gemini "${MODELS.gemini}", perplexity "${MODELS.perplexity}", claude "${MODELS.claude}" (if a model is refused, call ai_optimization_llm_models for that llm_type, use its newest equivalent and note it).
  You may run calls in parallel. For each answer record names = EVERY practice, clinic, business or doctor the answer names ANYWHERE (lists, prose, "other options", footnotes), exactly as written, in order (up to 15). Also add a name when the answer's text gives a business only by its website or phone number (write it as that website or phone). null if the call failed or returned no text. Also record cited = the cited source domains (up to 10).

Write ONE file per city: ${RAW}/_city_<key>.json = {"key","city","state","run_date":"${DATE}","searches":[{"key","kind","q","prompt","google":{map_pack,organic,aio},"llm":{"chat_gpt":{"model","names","cited"},"gemini":{...},"perplexity":{...},"claude":{...}}}],"notes":[...]}. Create the directory if missing. Do not write other files; do not commit.
Return {cities:[ the same objects but with organic trimmed to the first 5 ]}.`
}

const LIST_SCHEMA = {type: 'object', properties: {locations: {type: 'array', items: {type: 'object'}}}, required: ['locations']}
const lgroups = []; for (let i = 0; i < L.length; i += 10) lgroups.push(L.slice(i, i + 10))
function listPrompt(g) {
  return `Collect REAL Google Business Profile data for ${g.length} locations of ${ACC.name}. Every value from a tool result; null when unknown; never guess.
Load with ToolSearch "select:mcp__DataForSEO__business_data_business_listings_search".
For each location: business_listings_search with title = the location name (if no match, try the brand name, then a shorter name), filters [["address_info.zip","=","<zip>"]] when a zip is given (otherwise [["address_info.city","=","<city>"]]), limit 5. Pick the listing whose address matches. If still none, record found=false.
Record: found, title, google_phone, phone_matches_source (digits vs the source phone), address, lat, lng, site_url, site_matches_source (same registrable domain as the source site), category, categories, rating, reviews, stars {"1":n..."5":n}, photos, claimed, has_description, attributes_count, last_updated, topics (place_topics top 8 as [{t,n}]), services_count, prices (up to 10 [{title,category,price_usd}] with price>0), also_search (up to 5 [{name,rating,reviews}]), weekly_open_hours, permanently_closed (from work_time/current_status if present). Do NOT save popular_times.
Locations (slug | name | brand | address | city | state | zip | source phone | source site):
${g.map(l => `${l.slug} | ${l.name} | ${l.brand} | ${l.address} | ${l.city} | ${l.state} | ${l.zip} | ${l.phone} | ${l.website}`).join('\n')}
Write ONE file per location: ${RAW}/<slug>.json = {"slug","run_date":"${DATE}","source":{name,brand,address,city,state,zip,phone,site},"listing":{...},"notes":[...]}. Do not commit.
Return {locations:[{slug, found, title, rating, reviews, category, lat, lng, phone_matches_source}]}.`
}

// volumes: by state, cities batched
const VOL_SCHEMA = {type: 'object', properties: {cities: {type: 'array', items: {type: 'object'}}}, required: ['cities']}
const byState = {}; cities.forEach(c => (byState[c.state] = byState[c.state] || []).push(c))
const vchunks = []; let cur = []
Object.keys(byState).forEach(st => byState[st].forEach(c => { cur.push(c); if (cur.length >= 32) { vchunks.push(cur); cur = [] } }))
if (cur.length) vchunks.push(cur)
const VT = ARGS.volume_terms
function volPrompt(g, vi) {
  return `Collect REAL Google Ads monthly search volumes with DataForSEO kw_data_google_ads_search_volume (load with ToolSearch "select:mcp__DataForSEO__kw_data_google_ads_search_volume,mcp__DataForSEO__kw_data_google_ads_locations"). Never estimate; record null when no volume is returned.
IMPORTANT limits: the tool response shows at most 10 keywords, so send at most 8 keywords per call. The API allows 12 calls a minute: if you get a rate-limit error, wait (python3 -c "import time;time.sleep(60)") and retry. If a call fails for any other reason, retry once, then record status "failed" for that city (never null-as-zero).
For each city:
  town terms at STATE level (location_name "<State full name>,United States"), batching two cities of the same state per call: ${VT.town.map(t => `"${t}"`).join(', ')}
  near-me terms at CITY level (location_name "<City>,<State full name>,United States"; if not a valid location, find the nearest valid one with kw_data_google_ads_locations and note it): ${VT.near.map(t => `"${t}"`).join(', ')}
Cities: ${g.map(c => `${c.key} | ${c.city}, ${sn(c.state)}`).join('\n')}
Write ${RAW}/_volumes_${vi}.json = {"source":"DataForSEO kw_data_google_ads_search_volume","pulled":"${DATE}","cities":[{key, city, state, town:{kw:vol}, town_location, near_me:{kw:vol}, near_me_location, status:"complete"|"partial"|"failed", notes}]}. Do not commit. Return the same object's cities array as {cities:[...]}.`
}

const TR_SCHEMA = {type: 'object', properties: {treatments: {type: 'array', items: {type: 'object'}}, by_state: {type: 'array', items: {type: 'object'}}, domains: {type: 'array', items: {type: 'object'}}, notes: {type: 'array', items: {type: 'string'}}}, required: ['treatments']}
const TT = ARGS.trend_terms
const trendPrompt = `Collect REAL search-trend and website data for ${ACC.name}. Every number from a tool result.
Load with ToolSearch "select:mcp__DataForSEO__kw_data_google_trends_explore,mcp__DataForSEO__kw_data_dfs_trends_subregion_interests,mcp__DataForSEO__kw_data_google_ads_search_volume,mcp__DataForSEO__dataforseo_labs_google_domain_rank_overview,mcp__DataForSEO__dataforseo_labs_google_historical_rank_overview,mcp__DataForSEO__backlinks_summary".
A) Google Trends (United States, past 12 months, and past 5 years if available for direction): group 1 ${JSON.stringify(TT.a)}; group 2 ${JSON.stringify(TT.b)}; a third call with ["${TT.a[0]}","${TT.b[0]}"] to link the two groups. For each term {term, group, avg_interest_12m, change_pct (last 3 months vs the same 3 months a year earlier), peak_month}.
B) US monthly Google search volume for every term (at most 8 keywords per call; the response shows at most 10): {term, us_vol, monthly_searches trend direction}.
C) Interest by state (subregion interests) for "${TT.a[0]}" and "${TT.b[0]}" in: ${Object.keys(byState).join(', ')}. [{term, state, interest}].
D) Website data for ${ARGS.domains.join(', ')}: domain_rank_overview (United States, en): keywords_total, top3, top10, etv, is_new, is_up, is_down; historical_rank_overview: last 12 months [{month, etv, keywords}]; backlinks_summary: referring_domains, backlinks, broken_backlinks, broken_pages, spam_score, rank.
Write ${RAW}/_trends.json = {"generated":"${DATE}","source":..., "treatments":[...], "by_state":[...], "domains":[...], "notes":[...]}. Do not commit. Return the object.`

const volP = SKIP.has('volumes') ? Promise.resolve([]) : parallel(vchunks.map((g, vi) => () => agent(volPrompt(g, vi), {label: `volumes:${vi}`, phase: 'Volumes', schema: VOL_SCHEMA})))
const trP = SKIP.has('trends') ? Promise.resolve(null) : agent(trendPrompt, {label: 'trends', phase: 'Trends', schema: TR_SCHEMA})
const cityP = pipeline(cgroups, g => agent(cityPrompt(g), {label: `city:${g.map(c => c.key).join('+')}`, phase: 'Cities', schema: CITY_SCHEMA}))
const listP = SKIP.has('listings') ? Promise.resolve([]) : pipeline(lgroups, (g, _, i) => agent(listPrompt(g), {label: `listings:${i}`, phase: 'Listings', schema: LIST_SCHEMA}))

const [vol, tr, cty, lst] = await Promise.all([volP, trP, cityP, listP])
const cityOk = cty.filter(Boolean).flatMap(r => r.cities || [])
const listOk = lst.filter(Boolean).flatMap(r => r.locations || [])
const cityMissing = cities.filter(c => !cityOk.find(x => x.key === c.key)).map(c => c.key)
const listMissing = L.filter(l => !listOk.find(x => x.slug === l.slug)).map(l => l.slug)
log(`Cities: ${cityOk.length}/${cities.length}. Listings: ${listOk.length}/${L.length}. Volume chunks: ${vol.filter(Boolean).length}/${vchunks.length}.`)
if (cityMissing.length) log(`Cities missing: ${cityMissing.join(', ')}`)
if (listMissing.length) log(`Listings missing: ${listMissing.join(', ')}`)
return {cities_done: cityOk.length, city_missing: cityMissing, listings_done: listOk.length, listing_missing: listMissing,
  listings: listOk, volumes: vol.filter(Boolean).flatMap(v => v.cities || []).map(c => ({key: c.key, status: c.status})), trends_ok: !!tr}
