#!/usr/bin/env python3
"""Export an account's scan as raw CSVs: locations, AI answers, Google results, search volumes.

Usage: python3 _portfolio/export_csv.py <account>/portfolio.config.json <out_dir>
Needs a built report (data.json) and, for city-shared scans, the _city_*.json files in raw_dir.
"""
import csv, glob, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def an(x):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", x or "").encode("ascii", "ignore").decode().lower())


def main(cfg_path, out):
    cfg = json.load(open(cfg_path)); rp = lambda p: p if os.path.isabs(p) else os.path.join(ROOT, p)
    raw = rp(cfg["raw_dir"]); os.makedirs(out, exist_ok=True)
    d = json.load(open(os.path.join(os.path.dirname(rp(cfg["out"])), "data.json"))); L = d["locations"]
    src = {l["slug"]: l for l in json.load(open(rp(cfg["locations_file"])))}
    kinds = [ln["kind"] for ln in cfg.get("lines") or []]
    tag = re.sub(r"[^a-z0-9]+", "-", cfg["account"]["short"].lower()).strip("-")
    keys = {an(x) for x in cfg.get("brand_aliases", [])} | {an(cfg["account"]["name"])}
    for l in L:
        keys |= {an(l["title"]), an(l["name"])}
    for v in (cfg.get("brand_aliases_by_brand") or {}).values():
        keys |= {an(x) for x in v}
    keys = {k for k in keys if len(k) >= 6}
    ours = lambda n: any(k in an(n) for k in keys)
    files = {}

    # 1 locations
    cols = ["slug", "name", "brand", "address", "city", "state", "zip", "source_phone", "google_found", "google_title", "google_phone", "phone_matches",
            "category", "rating", "reviews", "photos", "claimed", "prices_listed", "lat", "lng", "ai_named", "ai_total", "ai_share_pct", "map_hits", "google_total",
            "overall_h2h", "own_mentions", "top_rival", "rival_mentions", "margin"]
    for k in kinds:
        cols += [f"{k}_named", f"{k}_total", f"{k}_map", f"{k}_h2h", f"{k}_rival", f"{k}_margin"]
    cols += ["reviews_vs_local_median", "local_median_reviews", "searches_month"] + [f"{k}_searches" for k in kinds] + [f"{k}_value_month" for k in kinds] + ["total_value_month", "shares_city_with"]
    p = os.path.join(out, f"{tag}-locations.csv"); files[p] = 0
    with open(p, "w", newline="") as f:
        w = csv.writer(f); w.writerow(cols)
        for l in L:
            s = src.get(l["slug"], {}); row = [l["slug"], l["name"], l["brand"], s.get("address"), l["city"], l["state"], s.get("zip"), l["src_phone"], l["found"],
                   l["title"], l["g_phone"], l["phone_ok"], l["category"], l["rating"], l["reviews"], l["photos"], l["claimed"], len(l["prices"]), l.get("lat"), l.get("lng"),
                   l["llm_named"], l["llm_total"], round(100 * l["llm_named"] / l["llm_total"]) if l["llm_total"] else "", l["map_hits"], l["google_total"],
                   l["h2h"], l["own_n"], l["rival"], l["rival_n"], l["margin"]]
            for k in kinds:
                b = (l.get("by_kind") or {}).get(k) or {}
                row += [b.get("named"), b.get("total"), b.get("map"), b.get("h2h"), b.get("rival"), b.get("margin")]
            row += [l.get("review_x"), l.get("comp_reviews"), l.get("vol")] + [(l.get("vol_by") or {}).get(k) for k in kinds] + [(l.get("worth_by") or {}).get(k) for k in kinds] + [l.get("worth"), l.get("shared_with")]
            w.writerow(row); files[p] += 1

    # 2 + 3 AI answers and Google results (city-shared scans)
    cities = sorted(glob.glob(os.path.join(raw, "_city_*.json")))
    if cities:
        pa, pg = os.path.join(out, f"{tag}-ai-answers.csv"), os.path.join(out, f"{tag}-google-results.csv"); files[pa] = files[pg] = 0
        with open(pa, "w", newline="") as fa, open(pg, "w", newline="") as fg:
            wa, wg = csv.writer(fa), csv.writer(fg)
            wa.writerow(["city", "state", "search_key", "kind", "prompt", "ai_tool", "model", "names_in_answer", f"{tag.replace('-', '_')}_named"])
            wg.writerow(["city", "state", "search_key", "kind", "query", "map_pack_1", "map_pack_2", "map_pack_3", "organic_top10", "ai_overview_status", "ai_overview_names", f"{tag.replace('-', '_')}_in_map_pack"])
            for fn in cities:
                c = json.load(open(fn))
                for s in c["searches"]:
                    for e, a in (s.get("llm") or {}).items():
                        names = (a or {}).get("names") or []
                        wa.writerow([c["city"], c["state"], s["key"], s.get("kind"), s.get("prompt"), e, (a or {}).get("model"), " | ".join(names), any(ours(n) for n in names)]); files[pa] += 1
                    g = s.get("google") or {}; mp = (g.get("map_pack") or []) + ["", "", ""]; ai = g.get("aio") or {}
                    wg.writerow([c["city"], c["state"], s["key"], s.get("kind"), s.get("q"), mp[0], mp[1], mp[2],
                                 " | ".join(f"{o.get('pos')}. {o.get('title')} ({o.get('domain')})" for o in g.get("organic") or []),
                                 ai.get("status") if isinstance(ai, dict) else ai, " | ".join(ai.get("names") or []) if isinstance(ai, dict) else "",
                                 any(ours(n) for n in g.get("map_pack") or [])]); files[pg] += 1

    # 4 volumes (city files, else per-location files)
    pv = os.path.join(out, f"{tag}-search-volumes.csv"); files[pv] = 0
    with open(pv, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["city", "state", "level", "location_used", "keyword", "monthly_searches"])
        for fn in sorted(glob.glob(os.path.join(raw, "_volumes_*.json"))):
            dv = json.load(open(fn))
            rows = dv.get("cities") or ([] if fn.endswith("_by_location.json") and glob.glob(os.path.join(raw, "_volumes_[0-9]*.json")) else dv.get("locations") or [])
            for c in rows:
                city, state = c.get("city") or (src.get(c.get("slug"), {}).get("city")), c.get("state") or (src.get(c.get("slug"), {}).get("state"))
                for k, v in (c.get("town") or {}).items():
                    w.writerow([city, state, "town (state level)", c.get("town_location"), k, v]); files[pv] += 1
                for k, v in (c.get("near_me") or {}).items():
                    w.writerow([city, state, "near me (city level)", c.get("near_me_location"), k, v]); files[pv] += 1
    for p, n in files.items():
        print(f"{p}: {n} rows")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
