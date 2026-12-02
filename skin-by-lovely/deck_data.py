#!/usr/bin/env python3
"""Numbers for the Skin by Lovely deck, from skin-by-lovely/portfolio/data.json and the raw scan. Prints `var B={...};`."""
import json
from collections import defaultdict
d = json.load(open("skin-by-lovely/portfolio/data.json")); L = d["locations"]; K = d["kpi"]
T = json.load(open("skin-by-lovely/data/portfolio/_trends.json")); dom = (T.get("domains") or [{}])[0]
ORDER = ["portland", "santa-monica", "lake-oswego", "camas", "bend"]
L.sort(key=lambda l: ORDER.index(l["slug"].replace("skin-by-lovely-", "")))
eng = defaultdict(lambda: [0, 0])
for l in L:
    if l["reviews"] < 50: continue  # Bend opened in October 2026
    for s in l["searches"]:
        for e, v in s["e"].items():
            if v is not None: eng[(s["kind"], e)][0] += v; eng[(s["kind"], e)][1] += 1
studios = []
for l in L:
    bk = l["by_kind"]; raw = json.load(open(f"skin-by-lovely/data/portfolio/{l['slug']}.json"))["listing"]
    studios.append({"slug": l["slug"], "city": l["city"], "state": l["state"], "title": l["title"], "category": l["category"], "phone": l["g_phone"],
                    "reviews": l["reviews"], "rating": l["rating"], "review_x": l.get("review_x"), "comp": l.get("comp_reviews"), "prices": len(l["prices"]),
                    "ai": [l["llm_named"], l["llm_total"]], "map": [l["map_hits"], l["google_total"]], "h2h": l["h2h"], "own": l["own_n"], "rival": l["rival"], "rival_n": l["rival_n"],
                    "inj": [bk["injectables"]["h2h"], bk["injectables"]["own_n"], bk["injectables"]["rival"], bk["injectables"]["rival_n"]],
                    "skin": [bk["skin"]["h2h"], bk["skin"]["own_n"], bk["skin"]["rival"], bk["skin"]["rival_n"]],
                    "worth": l.get("worth", 0), "vol": l.get("vol", 0),
                    "searches": [[s["q"].replace(" " + l["city"] + " " + l["state"], "").replace(" near me", " near me"), s["kind"], s["map"], [s["e"][e] for e in ["chat_gpt", "gemini", "claude", "perplexity"]]] for s in l["searches"]],
                    "rivals": [[r["name"], r["n"]] for r in l["rivals"][:3]]})
pc = json.load(open("skin-by-lovely/data/portfolio/_city_portland-or.json"))["searches"][0]
B = {"kpi": {"n": len(L), "ai": K["ai_rate"], "map": K["map_rate"], "lead": K["lead"], "trail": K["trail"], "worth": K["worth"], "vol": K["vol"], "any_price": K["any_price"],
             "reviews": K["reviews"], "rating": K["rating"]},
     "lines": K["lines"], "eng": {k: {e: eng[(k, e)] for e in ["chat_gpt", "gemini", "claude", "perplexity"]} for k in ["injectables", "skin"]},
     "studios": studios,
     "portland_botox": {"map": pc["google"]["map_pack"], "gpt": (pc["llm"]["chat_gpt"]["names"] or [])[:6], "claude": (pc["llm"]["claude"]["names"] or [])[:5],
                        "perplexity": (pc["llm"]["perplexity"]["names"] or [])[:5], "gemini": (pc["llm"]["gemini"]["names"] or [])[:5]},
     "site": {"hist": [[h["month"], round(h["etv"]), h["keywords"]] for h in dom.get("history", [])], "broken": (dom.get("backlinks") or {}).get("broken_backlinks"),
              "backlinks": (dom.get("backlinks") or {}).get("backlinks"), "ref": (dom.get("backlinks") or {}).get("referring_domains")},
     "wb": [[l["slug"], (l.get("worth_by") or {}).get("injectables", 0), (l.get("worth_by") or {}).get("skin", 0)] for l in L],
     "trends": [[t["term"], t.get("us_vol"), t.get("change_pct")] for t in T["treatments"] if t.get("group") in (1, 2, "a", "b") or True]}
print("var B=" + json.dumps(B, ensure_ascii=False) + ";")
