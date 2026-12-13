#!/usr/bin/env python3
"""Render a shelf census (shelf.py output) as a section in the style of the AMP search-network report
(its scorecard's dcx components), and insert it into that report's plain HTML.

    python3 _portfolio/shelf_dcx.py <shelf.json> <locations.json> <plain.html in> <plain.html out> [--after "<!-- /AMPSC -->"]

The section goes right after the marker (default: the end of the brand scorecard). Running it again on a page
that already has the section replaces it. Work on the plain HTML outside the repository, then lock it with
lock_page.py: the report is password-protected and this repository is public.
"""
import argparse
import html
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brands as B  # noqa: E402

START, END = "<!-- SHELF -->", "<!-- /SHELF -->"
e = html.escape
FIG = ["Botox", "Dysport", "Xeomin", "Daxxify", "Jeuveau", "Letybo", "Juvederm", "Restylane", "RHA", "Revanesse",
       "Belotero", "Evolysse", "Radiesse", "Sculptra", "SkinVive", "PDRN / polynucleotides", "Exosomes"]
COLS = [("Toxins", ("toxin",)), ("Fillers", ("filler",)), ("Biostimulators &amp; boosters", ("biostimulator", "skin_booster", "fat")),
        ("Devices", ("body", "energy", "facial")), ("Rewards", ("rewards",))]
CSS = """<style>
.dcx .shf-fig>div{grid-template-columns:minmax(150px,220px) 1fr 92px}
.dcx .shf-pair{display:grid;gap:4px}.dcx .shf-pair i{height:10px}.dcx .shf-pair i.nb{background:var(--amber)}
.dcx .shf-cat{font:700 11px/1 var(--loud);letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin:18px 0 4px}
.dcx .shf-key{display:flex;gap:18px;font-size:13px;color:var(--muted);margin:0 0 6px}.dcx .shf-key i{display:inline-block;width:14px;height:8px;border-radius:4px;background:var(--blue);margin-right:6px}.dcx .shf-key i.nb{background:var(--amber)}
.dcx .shf-t td{font-size:13.5px}.dcx .shf-t td .v{display:block;min-width:0;max-width:72%}@media(min-width:641px){.dcx .shf-t td .v{max-width:none}}.dcx .shf-t td .p{color:var(--muted);font-size:12px}
@media (max-width:640px){.dcx .shf-fig>div{grid-template-columns:1fr 84px}}
</style>"""


def pct(a, b):
    return round(100 * a / b) if b else 0


def build(sh, locs):
    P = sh["practices"]
    acct = {p["id"]: p for p in P if p["kind"] == "account"}
    read_a = [p for p in acct.values() if p["read"]]
    read_r = [p for p in P if p["kind"] == "rival" and p["read"]]
    na, nr = len(read_a), len(read_r)
    ca = Counter(b for p in read_a for b in p["brands"]); cr = Counter(b for p in read_r for b in p["brands"])
    L = {l["slug"]: l for l in locs}

    # gaps per location, less what a same-brand sister in the same city lists
    sister = defaultdict(set)
    for pid, p in acct.items():
        if p["read"] and pid in L:
            sister[(L[pid]["brand"], L[pid]["city"])].update(p["brands"])
    gaps, edges, where = {}, Counter(), defaultdict(list)
    for pid, m in sh["markets"].items():
        if pid not in L or not acct[pid]["read"]:
            continue
        gaps[pid] = [b for b in m["gaps"] if b not in sister[(L[pid]["brand"], L[pid]["city"])]]
        for b in gaps[pid]:
            where[b].append(L[pid]["name"])
        edges.update(m["only_here"])
    gapc = Counter({b: len(v) for b, v in where.items()})

    ab = lambda ps: sum(1 for p in ps if len((p.get("suites") or {}).get("AbbVie", [])) >= 3)
    rw = lambda ps: sum(1 for p in ps if p.get("rewards"))
    top = gapc.most_common(3)
    makers = {B.BY_NAME[b]["maker"] for b, _ in top}
    g_txt = (f"AMP practices don&rsquo;t list {e(top[0][0])} where most of their neighbours do. "
             + ", ".join(f"{e(b)} {n}" for b, n in top[1:])
             + (f": all {e(next(iter(makers)))}." if len(makers) == 1 and top else ".")) if top else ""

    out = [START, CSS, '<section class="dcx" id="shelf" data-section="shelf"><div class="wrap">',
           f'<span class="label">New &middot; {e(sh["run_date"])} &middot; Shelf census</span>',
           '<h2 class="wide">What every practice stocks, <span class="nw">against the practices around&nbsp;it.</span></h2>',
           f'<p class="intro">We read every AMP practice&rsquo;s website and Google listing, and the same for up to {sh["params"]["rivals"]} aesthetic '
           f'practices within {round(sh["params"]["radius_km"])}&nbsp;km of each one, and recorded every toxin, filler, biostimulator, device and rewards '
           'programme each names. It shows which manufacturers AMP is tied to, and where a market expects a product its AMP practice doesn&rsquo;t&nbsp;offer.</p>',
           '<div class="dcx-stats">',
           f'<div><b>{na} of {len(acct)}</b><span>AMP practice websites read, against {nr:,} nearby practice websites. The rest have Google listing brands&nbsp;only.</span></div>',
           f'<div><b>{pct(ab(read_a), na)}% vs {pct(ab(read_r), nr)}%</b><span>list AbbVie in three or more categories (toxin, filler, body, facial): AMP practices vs the practices around&nbsp;them.</span></div>',
           (f'<div><b>{top[0][1]}</b><span>{g_txt}</span></div>' if top else ''),
           f'<div><b>{pct(rw(read_a), na)}% vs {pct(rw(read_r), nr)}%</b><span>name a patient rewards programme (All&#275;, Aspire, Evolus Rewards, Xperience+): AMP vs&nbsp;nearby.</span></div>',
           '</div>',
           '<div class="dcx-fig"><div class="shf-key"><span><i></i>AMP practices</span><span><i class="nb"></i>Practices nearby</span></div>'
           '<div class="dcx-bars shf-fig" role="img" aria-label="Share of AMP practices and of nearby practices that list each injectable brand">']
    cat = None
    for b in FIG:
        if not (ca[b] or cr[b]):
            continue
        c = B.BY_NAME[b]["cat"]
        if c != cat:
            cat = c
            out.append(f'<p class="shf-cat">{e(B.CATEGORIES[c])}</p>')
        a, r = pct(ca[b], na), pct(cr[b], nr)
        out.append(f'<div><span>{e(b)} <em>{e(B.BY_NAME[b]["maker"] or "")}</em></span><span class="shf-pair"><i style="--w:{max(a, 1)}%"></i><i class="nb" style="--w:{max(r, 1)}%"></i></span><b>{a}% &middot; {r}%</b></div>')
    out.append('</div><p class="dcx-note">Share of practices whose website names each brand: AMP practices, then the aesthetic practices within '
               f'{round(sh["params"]["radius_km"])}&nbsp;km of them. Naming a brand means a practice offers it, not how much it&nbsp;sells.</p></div>')

    def li(b, n, sub):
        return f'<li><b>{e(b)} &middot; {n}</b><span>{sub}</span></li>'
    out.append('<div class="dcx-two">')
    out.append(f'<div><h4>Gaps <em>most neighbours list it, the AMP practice doesn&rsquo;t</em></h4><ul class="dcx-ul">'
               + "".join(li(b, f"{n} practice{'s' if n > 1 else ''}", e(B.BY_NAME[b]["maker"] or "") + ": " + e(", ".join(where[b][:3])) + (" and others" if n > 3 else "")) for b, n in gapc.most_common(8))
               + '</ul></div>')
    out.append(f'<div><h4>Edges <em>the AMP practice lists it, no neighbour does</em></h4><ul class="dcx-ul">'
               + "".join(li(b, f"{n} practice{'s' if n > 1 else ''}", e(B.BY_NAME[b]["maker"] or "") + ": a reason for patients in that market to choose AMP") for b, n in edges.most_common(8))
               + '</ul></div></div>')

    # brand by brand
    by = defaultdict(list)
    for l in locs:
        by[l["brand"]].append(l)
    rows = []
    for brand, ls in sorted(by.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        ps = [acct[l["slug"]] for l in ls if l["slug"] in acct]
        rd = [p for p in ps if p["read"]]
        use = rd or ps
        cnt = Counter(b for p in use for b in p["brands"])
        cells = []
        for title, cats in COLS:
            names = [b for b in B.BY_NAME if B.BY_NAME[b]["cat"] in cats and cnt[b]]
            cells.append(f'<td data-l="{title}"><span class="v">' + (", ".join(e(b) + (f' <span class="p">{cnt[b]}/{len(use)}</span>' if len(use) > 1 and cnt[b] < len(use) else "") for b in names) or "&ndash;") + "</span></td>")
        g = Counter(b for l in ls for b in gaps.get(l["slug"], []))
        gap = ", ".join(e(b) + (f' <span class="p">{n}</span>' if n > 1 else "") for b, n in g.most_common(4)) or "&ndash;"
        sub = f'{len(ls)} office{"s" if len(ls) > 1 else ""}' + ("" if rd else " &middot; Google listing only, website unreadable")
        site = (ls[0].get("website") or "").replace("https://", "").replace("http://", "").replace("www.", "").rstrip("/")
        rows.append(f'<tr><th scope="row"><b>{e(brand)}</b><small>{e(site)} &middot; {sub}</small></th>{"".join(cells)}<td data-l="Gaps vs neighbours"><span class="v">{gap}</span></td></tr>')
    out.append('<h3 class="dcx-h3">Brand by brand</h3><p class="dcx-sub">What each AMP brand&rsquo;s practices list, and the products most of their neighbours list that they don&rsquo;t. '
               'A number after a product is how many of the brand&rsquo;s offices list&nbsp;it.</p>')
    out.append('<div class="dcx-tw"><table class="dcx-t shf-t"><thead><tr><th>Brand</th>' + "".join(f"<th>{t}</th>" for t, _ in COLS)
               + '<th>Gaps vs neighbours</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table><button class="dcx-more" type="button">Show all brands</button></div>')
    unread = [p["name"] for p in acct.values() if not p["read"]]
    out.append(f'<p class="dcx-note">Shelf census, {e(sh["run_date"])}. Websites (homepage plus up to 5 injectables, brands, pricing or rewards pages) read with '
               'DataForSEO On-Page content parsing; nearby practices found with DataForSEO Business Listings (medical spas, dermatologists, plastic surgeons, skin care clinics); '
               'Google listing services, prices and review topics from the November 20 scan. Shares count websites read. A gap needs at least 3 nearby practices read and is '
               'dropped when a same-brand AMP office in the same city lists the product. Avelure and other brands that share one website show the same menu for every office. '
               + (f'Not readable: {e(", ".join(unread[:4]))}{" and others" if len(unread) > 4 else ""} ({len(unread)} offices).' if unread else "") + '</p>')
    out.append('</div></section>')
    out.append("<script>(function(){var s=document.getElementById('shelf');if(!s)return;var m=s.querySelector('.dcx-more');"
               "if(m)m.addEventListener('click',function(){s.querySelector('.dcx-tw').classList.add('open')})})()</script>")
    out.append(END)
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("shelf"); ap.add_argument("locations"); ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--after", default="<!-- /AMPSC -->")
    a = ap.parse_args()
    page = open(a.src, encoding="utf-8").read()
    if START in page:
        page = page[:page.index(START)] + page[page.index(END) + len(END):]
    if page.count(a.after) != 1:
        sys.exit(f"Marker {a.after!r} must appear exactly once in {a.src}.")
    sec = build(json.load(open(a.shelf)), json.load(open(a.locations)))
    i = page.index(a.after) + len(a.after)
    open(a.dst, "w", encoding="utf-8").write(page[:i] + "\n" + sec + "\n" + page[i:])
    print(f"Inserted the shelf section ({len(sec):,} characters) after {a.after!r} -> {a.dst}")


if __name__ == "__main__":
    main()
