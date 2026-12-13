#!/usr/bin/env python3
"""Shelf census: which aesthetic brands each practice lists, for an account's locations and their nearby rivals.

    python3 _portfolio/shelf.py <account>/portfolio.config.json --out <dir> [options]

For every location in the config's locations file, and optionally the aesthetic practices around it, it reads:
  - the Google listing: services, prices and review topics (the portfolio scan's raw file for the account's
    own locations; DataForSEO Business Listings for rivals),
  - the website: the homepage plus up to a few pages linked from it that look like injectables, brands, services,
    pricing or rewards pages, read with DataForSEO On-Page content parsing (the same call lair-api uses),
and matches every brand in brands.py. Output:
  <out>/shelf.json  practices with brands found (source: menu, site or listing; the page; the matched term),
                    manufacturer suites, rewards programmes, and per-location market shares vs nearby rivals
  <out>/shelf.md    a readable summary: shelf by brand (account vs rivals) and stocking gaps per location

A listed brand is evidence a practice offers it, not a measure of volume. Page text is cached under
_portfolio/.cache/shelf/ (git-ignored, never published) so a rerun pays nothing twice; the output keeps only
URLs and matched terms, never page text.

Options:
  --only a,b      only these location slugs           --limit N     first N locations
  --rivals K      up to K nearby rivals per location (default 0: account locations only)
  --radius-km R   rival search radius (default 8)      --pages P     pages read per website (default 6)
  --max-cost USD  stop spending past this (default 5)  --workers W   parallel requests (default 4)
Needs DATAFORSEO_LOGIN and DATAFORSEO_PASSWORD in the environment.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import json
import os
import re
import sys
import threading
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import brands as B  # noqa: E402

API = "https://api.dataforseo.com/v3/"
CACHE = os.path.join(HERE, ".cache", "shelf")
AESTHETIC_CATS = {"medical spa", "dermatologist", "plastic surgeon", "skin care clinic", "cosmetic surgeon",
                  "laser hair removal service", "facial plastic surgeon", "aesthetic clinic"}
LISTING_CATS = ["medical_spa", "dermatologist", "plastic_surgeon", "skin_care_clinic"]
# hosts that serve many doctors (hospital systems, directories): one page there says nothing about a practice
SHARED_HOSTS = re.compile(r"(health|hospital|medicine|doctors?)\.(org|edu)$|\.edu$|healthgrades|zocdoc|realself|yelp|facebook|instagram|google")
# links worth following from a homepage, best first
LINK_RANK = [
    (r"injectable|brand|neuromod|neurotox|\btox|botox|dysport|xeomin|jeuveau|daxx|letybo", 5),
    (r"filler|juvederm|restylane|\brha\b|revanesse|sculptra|radiesse|biostim", 4),
    (r"reward|loyal|\balle\b|allē|aspire|membership", 4),
    (r"pric|menu|special|promo|offer", 3),
    (r"service|treatment|procedure|aesthetic|cosmetic", 1),
]
SKIP_LINK = re.compile(r"blog|news|article|careers?|jobs|privacy|terms|accessib|login|cart|checkout|\.pdf$|tel:|mailto:")

_lock = threading.Lock()
spent = {"usd": 0.0, "calls": 0, "cached": 0}


class OverBudget(Exception):
    pass


def _auth():
    u, p = os.environ.get("DATAFORSEO_LOGIN"), os.environ.get("DATAFORSEO_PASSWORD")
    if not (u and p):
        sys.exit("Set DATAFORSEO_LOGIN and DATAFORSEO_PASSWORD.")
    return "Basic " + base64.b64encode(f"{u}:{p}".encode()).decode()


def dfs(path, task, max_cost):
    """One live DataForSEO task, cached on disk by request."""
    key = hashlib.sha1((path + json.dumps(task, sort_keys=True)).encode()).hexdigest()
    cp = os.path.join(CACHE, key[:2], key + ".json")
    if os.path.exists(cp):
        with _lock:
            spent["cached"] += 1
        return json.load(open(cp))
    with _lock:
        if spent["usd"] >= max_cost:
            raise OverBudget()
    req = urllib.request.Request(API + path, data=json.dumps([task]).encode(),
                                 headers={"Authorization": _auth(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            j = json.load(r)
    except Exception as e:  # network or HTTP failure: record nothing, the practice reads as unread
        return {"error": str(e)[:200]}
    t = (j.get("tasks") or [{}])[0]
    with _lock:
        spent["usd"] += float(t.get("cost") or 0); spent["calls"] += 1
    res = (t.get("result") or [None])[0] or {}
    if t.get("status_code") == 20000 and res.get("items"):  # an empty parse is not cached, so a rerun can retry it
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        json.dump(res, open(cp, "w"))
    return res


def host(u):
    h = urlparse(u if "://" in (u or "") else "https://" + (u or "")).netloc.lower()
    return h[4:] if h.startswith("www.") else h


def norm_url(u):
    if not u:
        return None
    u = u.strip()
    u = u if u.startswith("http") else "https://" + u.lstrip("/")
    return u if urlparse(u).path else u + "/"  # the parser returns nothing for a bare domain


def page_text_and_links(item):
    """All visible text of a parsed page, plus its links as (text, url)."""
    texts, links = [], []

    def walk(o):
        if isinstance(o, dict):
            for k in ("h_title", "main_title", "text"):
                if isinstance(o.get(k), str):
                    texts.append(o[k])
            if isinstance(o.get("url"), str) and isinstance(o.get("text"), str):
                links.append((o["text"], o["url"]))
            for v in o.values():
                if isinstance(v, (dict, list)):
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(item.get("page_content") or {})
    md = item.get("page_as_markdown") or ""
    return " ".join(texts) + " " + md, links


def read_page(url, max_cost):
    res = dfs("on_page/content_parsing/live", {"url": url, "enable_javascript": True}, max_cost)
    items = res.get("items") or []
    return page_text_and_links(items[0]) if items else (None, [])


def pick_links(links, site, n):
    h = host(site)
    ranked = {}
    for text, u in links:
        u = urljoin(site, u).split("#")[0]
        if host(u) != h or SKIP_LINK.search(u.lower()) or u.rstrip("/") == site.rstrip("/"):
            continue
        s = f"{text} {urlparse(u).path}".lower()
        score = max((w for rx, w in LINK_RANK if re.search(rx, s)), default=0)
        if score:
            ranked[u] = max(score, ranked.get(u, 0))
    return [u for u, _ in sorted(ranked.items(), key=lambda kv: (-kv[1], len(kv[0])))][:n]


def read_site(site, pages, max_cost):
    """Brands named on a practice website: {brand: {src, url, hit}}, plus the pages read."""
    found, read = {}, []
    site = norm_url(site)
    if not site or SHARED_HOSTS.search(host(site)):
        return found, read
    try:
        text, links = read_page(site, max_cost)
    except OverBudget:  # the www/non-www twin may already be cached
        text, links = None, []
    if text is None:  # some sites answer only with or without www
        alt = site.replace("://www.", "://", 1) if "://www." in site else site.replace("://", "://www.", 1)
        text, links = read_page(alt, max_cost)
        if text is None:
            return found, read
        site = alt
    read.append(site)

    def take(txt, url, src):
        for name in B.find(txt):
            m = re.search(B.BY_NAME[name]["rx"], txt.lower())
            found.setdefault(name, {"src": src, "url": url, "hit": m.group(0) if m else name.lower()})
    take(" | ".join(t for t, _ in links), site, "menu")  # named in the site's navigation
    take(text, site, "site")
    for u in pick_links(links, site, max(0, pages - 1)):
        try:
            t, _ = read_page(u, max_cost)
        except OverBudget:  # keep the pages already read; the homepage alone is still a reading of the site
            break
        if t is not None:
            read.append(u); take(t, u, "site")
    return found, read


def listing_text_account(raw):
    li = (raw or {}).get("listing") or {}
    parts = [li.get("category") or ""] + list(li.get("categories") or [])
    parts += [f"{p.get('title') or ''} {p.get('category') or ''}" for p in li.get("prices") or []]
    parts += [t.get("t") or "" for t in li.get("topics") or [] if isinstance(t, dict)]
    return " | ".join(parts)


def listing_text_rival(it):
    parts = [it.get("category") or ""] + list(it.get("additional_categories") or [])
    parts += list((it.get("place_topics") or {}).keys())
    for s in it.get("services") or []:
        if isinstance(s, dict):
            parts.append(" ".join(str(v) for v in s.values() if isinstance(v, str)))
        elif isinstance(s, str):
            parts.append(s)
    return " | ".join(parts)


def nearby(loc, k, radius, max_cost, own_hosts):
    if not (k and loc.get("lat") and loc.get("lng")):
        return []
    res = dfs("business_data/business_listings/search/live",
              {"location_coordinate": f"{loc['lat']},{loc['lng']},{radius}", "categories": LISTING_CATS,
               "limit": 100, "order_by": ["rating.votes_count,desc"]}, max_cost)
    out = []
    for it in res.get("items") or []:
        h = host(it.get("domain") or it.get("url") or "")
        if (it.get("category") or "").lower() not in AESTHETIC_CATS or not h or h in own_hosts or SHARED_HOSTS.search(h):
            continue
        if any(host(o["site"] or "") == h for o in out):
            continue
        out.append({"name": it.get("title"), "site": it.get("url") or it.get("domain"), "city": (it.get("address_info") or {}).get("city"),
                    "state": (it.get("address_info") or {}).get("region"), "category": it.get("category"),
                    "reviews": (it.get("rating") or {}).get("votes_count"), "listing_text": listing_text_rival(it)})
        if len(out) >= k:
            break
    return out


def census(p, pages, max_cost):
    found, read = read_site(p["site"], pages, max_cost)
    for name in B.find(p.pop("listing_text", "")):
        found.setdefault(name, {"src": "listing", "url": None, "hit": name.lower()})
    names = sorted(found, key=lambda n: list(B.BY_NAME).index(n))
    p.update({"pages": read, "read": bool(read), "brands": {n: found[n] for n in names},
              "suites": B.suites(names), "rewards": [n for n in names if B.BY_NAME[n]["cat"] == "rewards"]})
    return p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config"); ap.add_argument("--out", required=True)
    ap.add_argument("--only"); ap.add_argument("--limit", type=int)
    ap.add_argument("--rivals", type=int, default=0); ap.add_argument("--radius-km", type=float, default=8)
    ap.add_argument("--pages", type=int, default=6); ap.add_argument("--max-cost", type=float, default=5.0)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    root = os.path.dirname(HERE)
    rp = lambda p: p if os.path.isabs(p) else os.path.join(root, p)
    cfg = json.load(open(a.config))
    locs = json.load(open(rp(cfg["locations_file"])))
    if a.only:
        keep = set(a.only.split(",")); locs = [l for l in locs if l["slug"] in keep]
    if a.limit:
        locs = locs[:a.limit]
    raw_dir = rp(cfg["raw_dir"])

    practices = []
    for l in locs:
        rp_ = os.path.join(raw_dir, l["slug"] + ".json")
        raw = json.load(open(rp_)) if os.path.exists(rp_) else {}
        li = raw.get("listing") or {}
        practices.append({"id": l["slug"], "kind": "account", "name": l["name"], "brand": l.get("brand"), "city": l.get("city"),
                          "state": l.get("state"), "site": l.get("website") or li.get("site_url"), "lat": l.get("lat"), "lng": l.get("lng"),
                          "listing_text": listing_text_account(raw)})
    own_hosts = {host(p["site"]) for p in practices if p["site"]}

    # nearby rivals, shared across locations that sit close together
    rivals, near = {}, defaultdict(list)
    with ThreadPoolExecutor(a.workers) as ex:
        found = list(ex.map(lambda p: nearby(p, a.rivals, a.radius_km, a.max_cost, own_hosts), practices))
    for p, rs in zip(practices, found):
        for r in rs:
            h = host(r["site"])
            rivals.setdefault(h, dict(r, id=h, kind="rival"))
            near[p["id"]].append(h)
    everyone = practices + list(rivals.values())

    def safe(p):
        try:
            return census(p, a.pages, a.max_cost)
        except OverBudget:
            p.pop("listing_text", None)
            return dict(p, pages=[], read=False, brands={}, suites={}, rewards=[], skipped="budget")
    with ThreadPoolExecutor(a.workers) as ex:
        everyone = list(ex.map(safe, everyone))
    by_id = {p["id"]: p for p in everyone}

    # each location against the practices around it
    markets = {}
    for p in [x for x in everyone if x["kind"] == "account"]:
        rs = [by_id[h] for h in near.get(p["id"], []) if by_id[h]["read"]]  # websites read: listing-only shelves are too thin to compare
        share = Counter(n for r in rs for n in r["brands"])
        n = len(rs)
        mine = set(p["brands"])
        markets[p["id"]] = {
            "rivals_read": n,
            "rival_share": {b: round(share[b] / n, 2) for b in sorted(share, key=lambda b: -share[b])} if n else {},
            # brands at least half the nearby practices list that this location does not
            "gaps": [b for b in share if n >= 3 and share[b] / n >= 0.5 and b not in mine and B.BY_NAME[b]["cat"] != "rewards"],
            # brands this location lists that no nearby practice does
            "only_here": [b for b in mine if n >= 3 and not share[b]],
        }

    acct = [p for p in everyone if p["kind"] == "account"]; riv = [p for p in everyone if p["kind"] == "rival"]
    def tally(ps):  # practices whose website was read
        c = Counter(n for p in ps if p["read"] for n in p["brands"]); return {b: c[b] for b in B.BY_NAME if c[b]}
    out = {
        "run_date": dt.date.today().isoformat(),
        "account": cfg["account"],
        "source": "Practice websites read with DataForSEO On-Page content parsing; account listings from the portfolio scan; "
                  "nearby practices and their listings from DataForSEO Business Listings. A listed brand means the practice names it, not volume.",
        "catalog": hashlib.sha1(json.dumps(B.CATALOG).encode()).hexdigest()[:12],
        "params": {"rivals": a.rivals, "radius_km": a.radius_km, "pages": a.pages},
        "counts": {"account": len(acct), "account_read": sum(p["read"] for p in acct), "rivals": len(riv), "rivals_read": sum(p["read"] for p in riv)},
        "shelf": {"account": tally(acct), "rivals": tally(riv)},
        "marga": {n: b["marga"] for n, b in B.BY_NAME.items() if b["marga"]},
        "markets": markets,
        "practices": [{k: v for k, v in p.items() if k not in ("lat", "lng")} for p in everyone],
        "cost_usd": round(spent["usd"], 4),
    }
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "shelf.json"), "w"), indent=1)
    open(os.path.join(a.out, "shelf.md"), "w").write(summary(out))
    print(f"Shelf census: {out['counts']}  cost ${spent['usd']:.2f} ({spent['calls']} calls, {spent['cached']} cached)  -> {a.out}")


def summary(o):
    c = o["counts"]; acc = o["account"].get("short") or o["account"]["name"]
    na, nr = max(c["account_read"], 1), max(c["rivals_read"], 1)
    L = [f"# Shelf census: {acc}", "", f"{o['run_date']} · {c['account']} locations ({c['account_read']} websites read)"
         + (f" · {c['rivals']} nearby practices ({c['rivals_read']} read)" if c["rivals"] else ""), "", o["source"], "",
         f"| Brand | Category | Maker | {acc} locations (websites read) | Nearby practices (websites read) |", "| --- | --- | --- | --- | --- |"]
    sa, sr = o["shelf"]["account"], o["shelf"]["rivals"]
    for n in sorted(set(sa) | set(sr), key=lambda n: (list(B.CATEGORIES).index(B.BY_NAME[n]["cat"]), -sa.get(n, 0))):
        b = B.BY_NAME[n]
        L.append(f"| {n} | {B.CATEGORIES[b['cat']]} | {b['maker'] or ''} | {sa.get(n, 0)} ({round(100 * sa.get(n, 0) / na)}%) | "
                 + (f"{sr.get(n, 0)} ({round(100 * sr.get(n, 0) / nr)}%)" if c["rivals"] else "") + " |")
    rows = [(pid, m) for pid, m in o["markets"].items() if m["gaps"] or m["only_here"]]
    if rows:
        name = {p["id"]: p for p in o["practices"]}
        L += ["", "## Stocking gaps and edges by location", "",
              "Gap = at least half the nearby practices list it and this location does not. Edge = this location lists it and none nearby do.", "",
              "| Location | Nearby read | Gaps | Edges |", "| --- | --- | --- | --- |"]
        for pid, m in rows:
            p = name[pid]
            L.append(f"| {p['name']} ({p['city']}, {p['state']}) | {m['rivals_read']} | {', '.join(m['gaps']) or '-'} | {', '.join(m['only_here']) or '-'} |")
    unread = [p for p in o["practices"] if p["kind"] == "account" and not p["read"]]
    if unread:
        L += ["", "Websites not read: " + ", ".join(f"{p['name']} ({p.get('skipped') or p['site'] or 'no website'})" for p in unread)]
    sk = sum(1 for p in o["practices"] if p.get("skipped"))
    if sk:
        L += ["", f"{sk} nearby practices were not read because the spending cap was reached; rerun with a higher --max-cost to finish (pages already read are cached)."]
    L += ["", f"Cost: ${o['cost_usd']:.2f} in new DataForSEO calls this run."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
