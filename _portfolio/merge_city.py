#!/usr/bin/env python3
"""Turn a city-shared scan (scan-city.workflow.js) into the per-location raw files build.py reads.

Usage: python3 _portfolio/merge_city.py <account>/portfolio.config.json

Reads from raw_dir:
  <slug>.json            Google listing per location (written by the scan)
  _city_<key>.json       Google + AI results per city, with every business each answer named
  _volumes_<n>.json      volumes per city ({"cities": [...]})
Writes:
  <slug>.json            the same file plus "svc" and "searches" (named / map_pos / organic_pos per location)
  _volumes_by_location.json   {"locations": [{slug, town, near_me, near_me_location, ...}]}

A location counts as named when an answer names its brand or its own Google listing title. For a brand with several
locations in one city, the brand name counts for each of them (the same rule as the per-location scan).
It also counts when a name has the location's website or phone number, or, for a practice named after its doctor
("Dr. Yash Plastic Surgery"), the doctor: "Dr. Yash ..." or "Yash Avashia, MD" (also DO, DDS, DMD, FACS, PhD).
The doctor's first name alone never counts. Same rules as lair-api's live audits (app/audit/mentions.py).
"""
import json, os, re, sys, glob, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import norm, digits  # noqa: E402

TITLE = r"(?:dr\.?|doctor)"
CRED = r"(?:M\.?D|D\.?O|D\.?D\.?S|D\.?M\.?D|FACS|Ph\.?D)\.?(?![A-Za-z])"
PHONE_RE = re.compile(r"(?:\+?1[\s.\-]?)?\(?\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}(?!\d)")
GENERIC_WORDS = {"plastic", "surgery", "surgeon", "surgeons", "cosmetic", "dermatology", "dermatologist", "dental", "dentistry",
                 "med", "medical", "spa", "medspa", "aesthetics", "aesthetic", "wellness", "skin", "laser", "clinic", "center",
                 "centre", "institute", "family", "and", "the", "of", "group", "associates", "partners", "care", "health"}


def an(x):
    return norm(unicodedata.normalize("NFKD", x or "").encode("ascii", "ignore").decode())


def ckey(city, state):
    return re.sub(r"[^a-z0-9]+", "-", f"{city}-{state}".lower())


def domain(u):
    return re.sub(r"^https?://(www\.)?", "", u or "").split("/")[0].lower()


def doctor_word(name):
    """The doctor's name in a practice named "Dr. Yash ..." -> "Yash"; "" when the name doesn't start with a title."""
    m = re.match(r"\s*" + TITLE + r"\s+([A-Za-z][A-Za-z'\-]{2,})\b", name or "", re.I)
    return m.group(1) if m and m.group(1).lower() not in GENERIC_WORDS else ""


def doctor_hit(n, word):
    """An answer's name is that doctor: "Dr. Yash Avashia", "Dr Yash", "Yash Avashia, MD", "Yash J. Avashia MD"."""
    w = re.escape(word)
    return bool(re.search(r"(?i:\b" + TITLE + r"\s*" + w + r")\b", n) or
                re.search(r"\b(?i:" + w + r")(?:\s+[A-Z]\.)?\s+[A-Z][A-Za-z'\-]+,?\s+" + CRED, n))


def contact_hit(n, doms, phones):
    """An answer's name carries the location's website or phone number."""
    low = n.lower()
    if any(re.search(r"(?<![a-z0-9.\-])(?:www\.)?" + re.escape(d) + r"(?![a-z0-9\-])", low) for d in doms if "." in d):
        return True
    return bool(phones) and any(digits(m.group(0)) in phones for m in PHONE_RE.finditer(n))


def main(cfg_path):
    cfg = json.load(open(cfg_path))
    rp = lambda p: p if os.path.isabs(p) else os.path.join(ROOT, p)
    raw = rp(cfg["raw_dir"])
    locs = json.load(open(rp(cfg["locations_file"])))
    svc = cfg.get("svc", "dermatologist")
    cities = {}
    for f in glob.glob(os.path.join(raw, "_city_*.json")):
        c = json.load(open(f)); cities[c["key"]] = c
    vols = {}
    for f in glob.glob(os.path.join(raw, "_volumes_*.json")):
        if f.endswith("_by_location.json"):
            continue
        for c in json.load(open(f)).get("cities") or []:
            vols[c["key"]] = c
    extra = [an(x) for x in cfg.get("brand_aliases", [])]
    done = miss_city = 0; out_v = []
    for l in locs:
        p = os.path.join(raw, l["slug"] + ".json")
        r = json.load(open(p)) if os.path.exists(p) else {"slug": l["slug"], "listing": {"found": False}, "notes": ["no listing file"]}
        lst = r.get("listing") or {}
        keys = {an(lst.get("title")), an(l["name"])} | set(extra if l["brand"] == cfg["account"]["name"] else [])
        keys |= {an(x) for x in (cfg.get("brand_aliases_by_brand") or {}).get(l["brand"], [])}
        if len(an(l["brand"])) >= 10:  # short generic brand keys ("skincare") would match other businesses
            keys.add(an(l["brand"]))
        keys = {k for k in keys if len(k) >= 6}
        doms = {domain(l.get("website")), domain(lst.get("site_url"))} - {""}
        phones = {d for d in (digits(l.get("phone")), digits(lst.get("google_phone"))) if len(d) == 10}
        docs = {w for w in (doctor_word(l.get("name")), doctor_word(lst.get("title"))) if w}

        def hit(n):
            if not n:
                return False
            if an(n) and any(k in an(n) for k in keys):  # the answer's name contains our key, never the reverse
                return True
            return contact_hit(n, doms, phones) or any(doctor_hit(n, w) for w in docs)
        k = ckey(l["city"], l["state"])
        c = cities.get(k)
        if l.get("lat") is None and lst.get("lat") is not None:
            l["lat"], l["lng"] = lst.get("lat"), lst.get("lng")
        if not c:
            miss_city += 1; r.setdefault("notes", []).append("city search results missing")
        else:
            S = []
            for s in c.get("searches") or []:
                gg = s.get("google") or {}
                mp = next((i + 1 for i, n in enumerate(gg.get("map_pack") or []) if hit(n)), None)
                op = next((o.get("pos") for o in gg.get("organic") or [] if domain(o.get("domain") or o.get("url")) in doms or hit(o.get("title") or "")), None)
                ai = gg.get("aio") or {}
                st = (ai.get("status") or "none") if isinstance(ai, dict) else str(ai)
                aio = ("named" if any(hit(n) for n in ai.get("names") or []) else "not_named") if st == "text" else st
                llm = {}
                for e, a in (s.get("llm") or {}).items():
                    names = (a or {}).get("names")
                    llm[e] = {"named": None, "others": []} if names is None else {"named": 1 if any(hit(n) for n in names) else 0, "others": [n for n in names if not hit(n)]}
                S.append({"key": s.get("key"), "kind": s.get("kind"), "q": s.get("q"), "prompt": s.get("prompt"),
                          "google": {"map_pos": mp, "map_pack": gg.get("map_pack") or [], "organic_pos": op, "aio": aio}, "llm": llm})
            r["searches"] = S; r["svc"] = svc
            r.setdefault("notes", [])
            r["notes"] += [n for n in c.get("notes") or [] if n not in r["notes"]]
        json.dump(r, open(p, "w"), indent=1, ensure_ascii=False)
        v = vols.get(k)
        if v:
            out_v.append({"slug": l["slug"], "town": v.get("town") or {}, "near_me": v.get("near_me") or {},
                          "near_me_location": v.get("near_me_location"), "town_location": v.get("town_location"),
                          "status": v.get("status"), "notes": v.get("notes")})
        done += 1
    json.dump({"source": "DataForSEO kw_data_google_ads_search_volume (per city, expanded per location)", "locations": out_v},
              open(os.path.join(raw, "_volumes_by_location.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(locs, open(rp(cfg["locations_file"]), "w"), indent=1, ensure_ascii=False)  # adds lat/lng from Google listings
    print(f"merged {done} locations; {miss_city} without city results; volumes for {len(out_v)}")


if __name__ == "__main__":
    main(sys.argv[1])
