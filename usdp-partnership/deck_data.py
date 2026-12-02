#!/usr/bin/env python3
"""Numbers for the USDP deck, from usdp-partnership/portfolio/data.json and the raw scan files. Prints `var U={...};`."""
import json, statistics as st
from collections import Counter, defaultdict
d = json.load(open("usdp-partnership/portfolio/data.json")); L = d["locations"]; K = d["kpi"]
T = json.load(open("usdp-partnership/data/portfolio/_trends.json"))
bk = lambda l, k: (l.get("by_kind") or {}).get(k) or {}
wb = lambda l, k: (l.get("worth_by") or {}).get(k, 0)
# per search
sk = {}
for l in L:
    for s in l["searches"]:
        key = s["q"].replace(l["city"], "[city]").replace(" " + l["state"], "")
        key = {"dermatologist [city]": "dermatologist [city]", "skin cancer screening [city]": "skin cancer screening [city]", "botox [city]": "botox [city]"}.get(key, "best cosmetic dermatologist")
        x = sk.setdefault(key, [s["kind"], 0, 0, 0, 0])
        for v in s["e"].values():
            if v is not None: x[1] += v; x[2] += 1
        x[3] += 1 if s["map"] else 0; x[4] += 1
seen_city = set(); sk_rows = []
for k in ["dermatologist [city]", "skin cancer screening [city]", "best cosmetic dermatologist", "botox [city]"]:
    x = sk[k]; sk_rows.append([k, x[0], round(100 * x[1] / x[2]), round(100 * x[3] / x[4])])
# engines by kind
eng = defaultdict(lambda: [0, 0])
for l in L:
    for s in l["searches"]:
        for e, v in s["e"].items():
            if v is not None: eng[(s["kind"], e)][0] += v; eng[(s["kind"], e)][1] += 1
E_ = {k: {e: round(100 * eng[(k, e)][0] / eng[(k, e)][1]) for e in ["chat_gpt", "gemini", "claude", "perplexity"]} for k in ["medical", "cosmetic"]}
# markets
m = defaultdict(lambda: {"w": 0, "n": 0, "med": 0, "cos": 0, "lead": 0, "medlead": 0, "coslead": 0, "rival": Counter()})
for l in L:
    x = m[f"{l['city']}, {l['state']}"]; x["w"] += l.get("worth", 0); x["n"] += 1; x["med"] += wb(l, "medical"); x["cos"] += wb(l, "cosmetic")
    x["lead"] += l["h2h"] == "lead"; x["medlead"] += bk(l, "medical").get("h2h") == "lead"; x["coslead"] += bk(l, "cosmetic").get("h2h") == "lead"
    if l["rival"]: x["rival"][l["rival"]] += 1
mk = sorted(m.items(), key=lambda x: -x[1]["w"])
markets = [[k, v["w"], v["n"], v["lead"], v["medlead"], v["coslead"], (v["rival"].most_common(1) or [[""]])[0][0], v["med"], v["cos"]] for k, v in mk[:10]]
top10 = sum(v["w"] for _, v in mk[:10]); rest = [len(mk) - 10, sum(v["w"] for _, v in mk[10:])]
# small vs big
q = sorted(L, key=lambda l: -l.get("worth", 0)); n = len(q) // 4
quart = [[round(100 * sum(1 for l in q[i*n:(i+1)*n if i < 3 else len(q)] if l["h2h"] == "lead") / len(q[i*n:(i+1)*n if i < 3 else len(q)])),
          sum(l.get("worth", 0) for l in q[i*n:(i+1)*n if i < 3 else len(q)])] for i in range(4)]
# brands
us = [l for l in L if l["brand"] == "U.S. Dermatology Partners"]; leg = [l for l in L if l["brand"] != "U.S. Dermatology Partners"]
share = lambda G, k: round(100 * sum(bk(l, k).get("named", 0) for l in G) / max(1, sum(bk(l, k).get("total", 0) for l in G)))
brands = []
for b in sorted({l["brand"] for l in leg}):
    G = [l for l in leg if l["brand"] == b]
    brands.append([b, len(G), sum(l["reviews"] for l in G), round(st.mean(l["rating"] for l in G if l["rating"]) if any(l["rating"] for l in G) else 0, 1), share(G, "medical"), share(G, "cosmetic"), sum(1 for l in G if l["h2h"] == "lead"), sorted({l["city"] for l in G})])
brands.sort(key=lambda x: -x[2])
# rivals by kind (once per city)
def riv(k, lead_only=True):
    c = Counter(); w = defaultdict(set); seen = set()
    for l in L:
        b = bk(l, k)
        if b.get("rival") and (not lead_only or b["h2h"] != "lead") and (l["city"], b["rival"]) not in seen:
            seen.add((l["city"], b["rival"])); c[b["rival"]] += b["rival_n"]; w[b["rival"]].add(l["city"])
    return [[r, n, sorted(w[r])[:4]] for r, n in c.most_common(8)]
# scatter points: medical margin vs cosmetic margin
pts = [[l["name"], l["city"], l["state"], bk(l, "medical").get("margin", 0), bk(l, "cosmetic").get("margin", 0), l.get("worth", 0), wb(l, "medical"), wb(l, "cosmetic"),
         bk(l, "medical").get("rival"), bk(l, "cosmetic").get("rival"), bk(l, "medical").get("named", 0), bk(l, "cosmetic").get("named", 0), l["reviews"], l["brand"] != "U.S. Dermatology Partners"] for l in L if l["searches"]]
quad = Counter(("M+" if p[3] > 0 else "M-") + ("C+" if p[4] > 0 else "C-") for p in pts)
mlct = [p for p in pts if p[3] > 0 and p[4] <= 0]
# topics
tp = Counter()
for l in L:
    for t in l["topics"]: tp[t["t"]] += t["n"]
cos_words = ["botox", "filler", "cosmetic", "laser", "injector", "aesthetic", "facial", "peel"]
cos_topic = sum(n for t, n in tp.items() if any(w in t for w in cos_words)); all_topic = sum(tp.values())
dom = (T.get("domains") or [{}])[0]
U = {
    "kpi": {"n": len(L), "cities": len({(l["city"], l["state"]) for l in L}), "worth": K["worth"], "vol": K["vol"], "lead": K["lead"], "tie": K["tie"], "trail": K["trail"],
            "ai": K["ai_rate"], "reviews": K["reviews"], "rating": K["rating"], "review_adv": K["review_adv"], "review_cmp": K["review_cmp"], "any_price": K["any_price"],
            "phone_ok": sum(1 for l in L if l["phone_ok"]), "phone_checked": K["phone_checked"], "notfound": sum(1 for l in L if not l["found"]),
            "nonlead_worth": sum(l.get("worth", 0) for l in L if l["h2h"] != "lead")},
    "lines": K["lines"], "lines_nonlead": {k: sum(wb(l, k) for l in L if bk(l, k).get("h2h") != "lead") for k in ["medical", "cosmetic"]},
    "lines_close": {k: sum(1 for l in L if -3 <= bk(l, k).get("margin", 9) < 0) for k in ["medical", "cosmetic"]},
    "sk": sk_rows, "eng": E_, "markets": markets, "markets_top10": top10, "markets_rest": rest, "quart": quart,
    "brand_split": {"us_n": len(us), "leg_n": len(leg), "us_med": share(us, "medical"), "us_cos": share(us, "cosmetic"), "leg_med": share(leg, "medical"), "leg_cos": share(leg, "cosmetic"),
                    "us_rev": st.median(l["reviews"] for l in us), "leg_rev": st.median(l["reviews"] for l in leg)},
    "legacy": brands, "riv_med": riv("medical"), "riv_cos": riv("cosmetic"), "riv_all": [[r["name"], r["n"], r["where"][:4]] for r in d["rivals"][:8]],
    "pts": pts, "quad": dict(quad), "mlct_n": len(mlct), "mlct_cos": sum(p[7] for p in mlct),
    "topics": tp.most_common(10), "cos_topic": cos_topic, "all_topic": all_topic,
    "botox_mentions": next((p["mentions"] for p in d["products"] if p["b"] == "Botox"), 0),
    "site": {"kw_now": dom.get("history", [{}])[-1].get("keywords"), "kw_peak": max(h["keywords"] for h in dom.get("history", [])), "etv_now": dom.get("history", [{}])[-1].get("etv"),
             "etv_peak": max(h["etv"] for h in dom.get("history", [])), "hist": [[h["month"], round(h["etv"]), h["keywords"]] for h in dom.get("history", [])],
             "backlinks": (dom.get("backlinks") or {}).get("backlinks"), "broken": (dom.get("backlinks") or {}).get("broken_backlinks"), "ref": (dom.get("backlinks") or {}).get("referring_domains")},
    "trends": [[t["term"], t["group"], t.get("us_vol"), t.get("change_pct")] for t in T["treatments"] if t["group"] != "link"],
    "sis": {k: v for k, v in d["sisters"].items() if k != "pairs"},
    "states": [[s["st"], s["n"], sum(1 for l in L if l["state"] == s["st"] and l["h2h"] == "lead")] for s in d["states"]],
}
print("var U=" + json.dumps(U, ensure_ascii=False) + ";")
