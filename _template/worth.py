#!/usr/bin/env python3
"""Build the "What being AI's answer is worth" section for a proposal page.

Same math as Steve's ai-audit "What it's worth" screen:
    searches a month x 2.3% average conversion rate (Ruler Analytics) x average price per customer

Usage:
    python3 _template/worth.py <client>/worth.json > /tmp/worth.html
Then paste the output into <client>/index.html (and _template/worth.css into its <style>).

worth.json:
{
  "client": "Laser & Cosmetic Center",          # used in the intro sentence
  "rows": [["botox stroudsburg pa", 20, ""],     # [search, monthly volume, place label or ""]
           ["botox near me", 20, "Stroudsburg"]],
  "price": {"value": 527, "label": "average spend per US med spa visit",
            "source": "American Med Spa Association, 2024 Medical Spa State of the Industry report",
            "url": "https://..."},           # url "" for the client's own number
  "vol_source": "DataForSEO, Google Ads search volume, Pennsylvania and city level, November 13, 2026",
  "left_out": "optional sentence about searches deliberately left out"
}
Optional "slider": {"min": 1000, "max": 60000, "step": 500} for prices outside $50-$2,500 (e.g. B2B contracts).
Two service lines (e.g. reimbursed medical + cash-pay cosmetic): add "lines": [{"kind","name","value","label","source","url"}, ...]
and give each row a 4th element, its kind. Each line gets its own cited price and slider; "price" is then ignored.
Every volume must come from DataForSEO (never estimated). Searches with no volume are left out.
"""
import json, sys, html

RATE = 0.023
RULER = "https://www.ruleranalytics.com/wp-content/uploads/Lead-conversion-rates-by-industry.pdf"

def money(n):
    return "$" + f"{round(n):,}"

def pmoney(n):
    """Prices under $100 with cents (e.g. a $9.47 cafe check) keep their cents."""
    return f"${n:,.2f}" if n < 100 and n != int(n) else money(n)

def build(d):
    rows = sorted([r for r in d["rows"] if r[1]], key=lambda r: -r[1])
    price = d["price"]["value"]
    sl = d.get("slider", {})
    searches = sum(r[1] for r in rows)
    cust = searches * RATE
    total = cust * price
    e = html.escape
    trs = []
    for i, (q, v, loc) in enumerate(rows, 1):
        c = v * RATE
        label = e(q) + (f' <span class="small">· {e(loc)}</span>' if loc else "")
        trs.append(
            f'<tr data-v="{v}"><td class="ix">{i:02d}</td><td>{label}</td><td class="r">{v:,}</td>'
            f'<td class="r">{c:.1f}</td><td class="r w-p">{pmoney(price)}</td><td class="r w-r">{money(c * price)}</td></tr>')
    left = f'<p class="small">{e(d["left_out"])}</p>' if d.get("left_out") else ""
    return f'''<section class="worth" id="worth">
  <div class="wrap">
    <h2>What being AI&rsquo;s answer is worth</h2>
    <p class="sub">Searches &times; average conversion rate &times; average price. Move the slider to your own average price.</p>
    <div class="w-calc">
      <p class="lab">Added revenue</p>
      <p class="w-big"><span id="w-total">{money(total)}</span><small>/mo</small></p>
      <div class="w-row">
        <div><p class="lab">Searches a month</p><b>{searches:,}</b></div>
        <div><p class="lab">&times; Conversion</p><b>2.3<small>%</small></b></div>
        <div><p class="lab">= Customers</p><b>{round(cust):,}</b></div>
      </div>
      <p class="small">Average conversion rate. Source: <a href="{RULER}">Ruler Analytics</a></p>
      <p class="lab" style="margin-top:18px">Average price per customer</p>
      <p class="w-price" id="w-price">{pmoney(price)}</p>
      <input type="range" id="w-slider" min="{sl.get("min",50)}" max="{sl.get("max",2500)}" step="{sl.get("step",5)}" value="{price}" aria-label="Average price per customer">
      <p class="small">Starts at {pmoney(price)}, the {e(d["price"]["label"])}. Source: {f'<a href="{e(d["price"]["url"])}">{e(d["price"]["source"])}</a>' if d["price"].get("url") else e(d["price"]["source"])}</p>
    </div>
    <div class="tw"><table class="demand w-tbl">
      <caption>Your searches, {len(rows)} in all</caption>
      <thead><tr><th>#</th><th>Search</th><th class="r">Searches/mo</th><th class="r">Cust</th><th class="r">Price</th><th class="r">Rev/mo</th></tr></thead>
      <tbody>
        {chr(10).join("        " + t for t in trs).lstrip()}
      </tbody>
    </table></div>
    <p class="small">Search volumes: {e(d["vol_source"])}. Customers and revenue are estimates.</p>
    {left}
  </div>
  <script>
  (function(){{var s=document.getElementById('w-slider');if(!s)return;var R={RATE},f=function(n){{return '$'+Math.round(n).toLocaleString('en-US')}},fp=function(n){{return n<100&&n%1?'$'+n.toFixed(2):f(n)}};
   s.addEventListener('input',function(){{var p=+s.value,t=0;document.getElementById('w-price').textContent=fp(p);
    document.querySelectorAll('.w-tbl tr[data-v]').forEach(function(r){{var c=+r.dataset.v*R;t+=c*p;r.querySelector('.w-p').textContent=fp(p);r.querySelector('.w-r').textContent=f(c*p)}});
    document.getElementById('w-total').textContent=f(t)}})}})();
  </script>
</section>'''

def build_lines(d):
    """Two or more service lines (e.g. reimbursed medical + cash-pay cosmetic), each with its own cited price.
    worth.json adds "lines": [{"kind","name","value","label","source","url"}] and rows become [search, volume, place, kind]."""
    lines = d["lines"]; P = {l["kind"]: l for l in lines}
    rows = sorted([r for r in d["rows"] if r[1] and len(r) > 3 and r[3] in P], key=lambda r: -r[1])
    e = html.escape
    tot = {k: sum(r[1] for r in rows if r[3] == k) for k in P}
    rev = {k: tot[k] * RATE * P[k]["value"] for k in P}
    searches = sum(tot.values())
    trs = []
    for i, (q, v, loc, k) in enumerate(rows, 1):
        c = v * RATE
        label = e(q) + (f' <span class="small">· {e(loc)}</span>' if loc else "")
        trs.append(f'<tr data-v="{v}" data-k="{e(k)}"><td class="ix">{i:02d}</td><td>{label}</td><td class="small">{e(P[k]["name"])}</td><td class="r">{v:,}</td>'
                   f'<td class="r">{c:.1f}</td><td class="r w-p">{money(P[k]["value"])}</td><td class="r w-r">{money(c * P[k]["value"])}</td></tr>')
    cards = []
    for l in lines:
        k = l["kind"]; src = f'<a href="{e(l["url"])}">{e(l["source"])}</a>' if l.get("url") else e(l["source"])
        cards.append(f'''<div class="w-line">
        <p class="lab">{e(l["name"])}</p>
        <p class="w-mid"><span id="w-total-{e(k)}">{money(rev[k])}</span><small>/mo</small></p>
        <p class="small">{tot[k]:,} searches &times; 2.3% &times; <b id="w-price-{e(k)}">{money(l["value"])}</b></p>
        <input type="range" class="w-sl" data-k="{e(k)}" min="50" max="2500" step="5" value="{l["value"]}" aria-label="Average value per patient, {e(l["name"])}">
        <p class="small">Starts at {money(l["value"])}, the {e(l["label"])}. Source: {src}</p>
      </div>''')
    left = f'<p class="small">{e(d["left_out"])}</p>' if d.get("left_out") else ""
    return f'''<section class="worth" id="worth">
  <div class="wrap">
    <h2>What being AI&rsquo;s answer is worth</h2>
    <p class="sub">Searches &times; average conversion rate &times; average value per patient, for each service line. Move the sliders to your own numbers.</p>
    <div class="w-calc">
      <p class="lab">Added revenue, all lines</p>
      <p class="w-big"><span id="w-total">{money(sum(rev.values()))}</span><small>/mo</small></p>
      <div class="w-row">
        <div><p class="lab">Searches a month</p><b>{searches:,}</b></div>
        <div><p class="lab">&times; Conversion</p><b>2.3<small>%</small></b></div>
        <div><p class="lab">= Patients</p><b>{round(searches * RATE):,}</b></div>
      </div>
      <p class="small">Average conversion rate. Source: <a href="{RULER}">Ruler Analytics</a></p>
      <div class="w-lines">{"".join(cards)}</div>
    </div>
    <div class="tw"><table class="demand w-tbl">
      <caption>Your searches, {len(rows)} in all</caption>
      <thead><tr><th>#</th><th>Search</th><th>Line</th><th class="r">Searches/mo</th><th class="r">Patients</th><th class="r">Value</th><th class="r">Rev/mo</th></tr></thead>
      <tbody>
        {chr(10).join("        " + t for t in trs).lstrip()}
      </tbody>
    </table></div>
    <p class="small">Search volumes: {e(d["vol_source"])}. Patients and revenue are estimates.</p>
    {left}
  </div>
  <script>
  (function(){{var R={RATE},f=function(n){{return '$'+Math.round(n).toLocaleString('en-US')}},P={{}};
   var sl=document.querySelectorAll('#worth .w-sl');if(!sl.length)return;
   function upd(){{var all=0,by={{}};sl.forEach(function(s){{P[s.dataset.k]=+s.value;by[s.dataset.k]=0;document.getElementById('w-price-'+s.dataset.k).textContent=f(+s.value)}});
    document.querySelectorAll('#worth .w-tbl tr[data-v]').forEach(function(r){{var p=P[r.dataset.k],c=+r.dataset.v*R;by[r.dataset.k]+=c*p;r.querySelector('.w-p').textContent=f(p);r.querySelector('.w-r').textContent=f(c*p)}});
    Object.keys(by).forEach(function(k){{all+=by[k];document.getElementById('w-total-'+k).textContent=f(by[k])}});document.getElementById('w-total').textContent=f(all)}}
   sl.forEach(function(s){{s.addEventListener('input',upd)}})}})();
  </script>
</section>'''


if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    print(build_lines(d) if d.get("lines") else build(d))
