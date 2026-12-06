#!/usr/bin/env python3
"""Teaser: the short preview of an audit a prospect sees at https://audit.localairegistry.com/a/<id>/ (the share link).

Built by share.py (python3 ai-audit/_build/share.py <audit id>); this file also takes a local copy for testing:
    python3 ai-audit/_build/teaser.py --json <audit.json> <audit id>
Writes a/<id>/index.html plus card.png and card.jpg for its link preview. The full audit is team-only (lair-api needs a team key).

Why a separate static page and not the full audit with parts hidden: the full page fetches the whole audit and its code holds our
method (the 11 checks, what fixes each, the plan and the vendor math). The teaser bakes in only the facts it shows: no API call,
no method, nothing to find in the page source.
Its numbers are read from the real audit page (teaser/extract.js), so they always match the full audit.
What it shows: the AI answer and who AI names instead, the patients and spend that go elsewhere, the 11-check score as locked
status dots plus ONE finding, how we differ from a rankings agency, and what the full audit holds (locked). What it never shows:
the names of the checks, what we'd do, the plan, the price, sources or vendors.
"""
import html, json, os, re, subprocess, sys, tempfile, threading, urllib.error, urllib.parse, urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
API = "https://lair-api-hps5or6egq-uw.a.run.app"
SITE = "https://audit.localairegistry.com"
BOOK = "https://calendly.com/bridgette-localairegistry/30min"
SMS = "+12139315633"
e = lambda s: html.escape(str(s), quote=True)
fmt = lambda n: "{:,}".format(int(round(n)))
LOGO = ('<svg viewBox="0 0 100 100" aria-hidden="true"><path d="M50 10 L92 86 L64 86 L50 58 L36 86 L8 86 Z" fill="#1F4FE0"/>'
        '<path d="M50 10 L61 30 L39 30 Z" fill="#FF5A3C"/></svg>')
ICO = {
    "eye": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>',
    "team": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><circle cx="12" cy="3.5" r="1.5"/><circle cx="20" cy="9" r="1.5"/><circle cx="17" cy="19" r="1.5"/><circle cx="7" cy="19" r="1.5"/><circle cx="4" cy="9" r="1.5"/><path d="M12 5v4M18.6 9.6l-3.8 1.4M16 17.6l-2.2-3.1M8 17.6l2.2-3.1M5.4 9.6l3.8 1.4"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 4.5-3.4 8.2-8 9-4.6-.8-8-4.5-8-9V6z"/><path d="M8.5 12.2l2.4 2.4 4.6-4.8"/></svg>',
}


SMALL = {"and", "of", "the", "at", "in", "for", "on", "&"}


def nice(name: str) -> str:
    """Google sometimes stores a name all lowercase or all caps; title-case only those, keep anything else as written."""
    if name != name.lower() and name != name.upper():
        return name
    w = name.lower().split()
    return " ".join(x if (i and x in SMALL) else x[:1].upper() + x[1:] for i, x in enumerate(w))


def an(w):
    """'a dentist', 'an attorney'."""
    return ("an " if re.match(r"[aeiou]", w or "", re.I) and not re.match(r"(?i)uni|use|one", w) else "a ") + w


def serve():
    """Serve the repo root on a free local port, so the real audit page can be opened."""
    h = partial(SimpleHTTPRequestHandler, directory=ROOT)
    h.log_message = lambda *a: None
    srv = ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def facts(aid, jpath, base):
    out = subprocess.run(["node", os.path.join(HERE, "teaser", "extract.js"), base, jpath, aid], capture_output=True, text=True, timeout=180)
    if out.returncode:
        sys.exit("%s: could not read the audit page\n%s" % (aid, out.stderr[-800:]))
    d = json.loads(out.stdout.strip().splitlines()[-1])
    if d.get("errors"):
        sys.exit("%s: the audit page had script errors: %s" % (aid, d["errors"][:3]))
    return d


def body(aid, d):
    town, noun, short = d["town"], d["noun"], d["short"]
    nouns = noun + "s"
    asvc = an(d["svc"])
    book = BOOK + "?" + urllib.parse.urlencode({"a1": d["name"]})
    sms = "sms:%s?&body=%s" % (SMS, urllib.parse.quote("Hi, about the AI audit for %s" % d["name"]))
    named, asked = d.get("named"), d.get("asked")
    top = d.get("top")
    P = []

    # top bar
    P.append('<header class="bar"><div class="w"><a class="lg" href="https://localairegistry.com" aria-label="Local AI Registry">%s<span>Local AI Registry</span></a>'
             '<a class="cta" href="%s" target="_blank" rel="noopener">Book your walkthrough</a></div></header>' % (LOGO, e(book)))

    # cover: their number, and the real answer
    bars0 = d.get("bars") or []
    leader = any(b["me"] for b in bars0) and max(b["v"] for b in bars0 if b["me"]) >= max(b["v"] for b in bars0)
    if named is not None and asked:
        h = "AI named you in %d of %d answers. <em>%s</em>" % (named, asked, "Here's who's close behind." if leader
             else "Here's who they find instead." if named * 2 < asked else "Here's who it still names over you.")
    else:
        h = "What AI tells people looking for %s in %s. <em>A preview.</em>" % (e(asvc), e(town))
    chat = ""
    if top and top.get("names"):
        lab = "Who AI named" if top["src"] == "ai" else "Who Google's map showed"
        rows = "".join('<div class="ar"><b>%d</b>%s</div>' % (i + 1, e(n)) for i, n in enumerate(top["names"]))
        if not top["you"]:
            rows += '<div class="ar me"><b>?</b>%s<small>Not named</small></div>' % e(short)
        who = "ASKED ACROSS %d AI ASSISTANTS" % d["nEng"] if top["src"] == "ai" else "SEARCHED ON GOOGLE'S MAP"
        chat = ('<div class="chat rv"><div class="who"><i></i>%s</div><div class="q">%s</div><div class="al">%s</div>%s</div>'
                % (who, e(top["q"]), lab.upper(), rows))
    P.append('<section class="cov"><div class="w"><div><div class="k">AI visibility preview</div><div class="for">Prepared for <b>%s</b>%s</div>'
             '<h1>%s</h1><p class="lede">We asked %s the questions people ask when they look for %s in %s, and read every answer. '
             'This is a short preview. Your full audit goes through all of it with you.</p><span class="pill">%s</span></div>%s</div></section>'
             % (e(d["name"]), (" · " + e(d["city"])) if d["city"] else "", h, e(d["engines"]), e(asvc), e(town),
                "%d everyday searches · %d answers read" % (d["nSearch"], asked) if asked else "Everyday searches, real answers", chat))

    P.append('<main class="w">')
    # who AI names near you
    bars = d.get("bars") or []
    if len(bars) >= 2:
        mx = max(1, max(b["v"] for b in bars))
        riv = [b for b in bars if not b["me"] and b["v"] > 0][:3]
        me = [b for b in bars if b["me"]]
        for b in me:
            b["n"] = short
        show = sorted(riv + me, key=lambda b: -b["v"])
        lead = riv[0] if riv else None
        hh = ("When people ask AI for %s in %s, <em>%s comes up most.</em>" % (e(asvc), e(town), e(lead["n"])) if lead and (not me or lead["v"] > me[0]["v"])
              else ("When people ask AI for %s in %s, <em>you come up most.</em>" if me and me[0]["v"] >= max(b["v"] for b in bars) else "When people ask AI for %s in %s, <em>you're already in the mix.</em>") % (e(asvc), e(town)))
        P.append('<section class="sec"><div class="k">Who AI recommends near you</div><h2 class="rv">%s</h2><div class="card lb rv">%s</div>'
                 '<p class="note">Times each business was named across %s answers to everyday searches (never a search for your own name).</p></section>'
                 % (hh, "".join('<div class="lbr%s"><span>%s%s</span><div class="t"><i style="--w:%.0f%%"></i></div><b>%d</b></div>'
                                % (" me" if b["me"] else "", e(b["n"]), "<small>YOU</small>" if b["me"] else "", max(3, b["v"] / mx * 100), b["v"]) for b in show),
                    asked or "the"))

    # what it costs
    if d.get("lost"):
        cells = []
        if d.get("total"):
            cells.append('<div class="card"><b>%s</b><span>searches a month in %s for what you offer</span></div>' % (fmt(d["total"]), e(town)))
        cells.append('<div class="card x"><b>%s</b><span>%s a month who %s AI and %s to someone else</span></div>' % (fmt(d["lost"]), *((noun, "asks", "goes") if d["lost"] == 1 else (nouns, "ask", "go"))))
        if d.get("rev"):
            cells.append('<div class="card d"><b>$%s</b><span>a month in %s spend going elsewhere, at about $%s per %s</span></div>' % (fmt(d["rev"]), noun, fmt(d["val"]), noun))
        P.append('<section class="sec"><div class="k">What it costs you</div><h2 class="rv">About %s %s a month <em>%s to someone else.</em></h2>'
                 '<div class="cost rv">%s</div><p class="note">Estimated from real search volume and published conversion rates. Your full audit shows the math, with your own numbers.</p></section>'
                 % (fmt(d["lost"]), noun if d["lost"] == 1 else nouns, "goes" if d["lost"] == 1 else "go", "".join(cells)))

    # the score: locked dots, one finding shown
    ck = d.get("checks") or []
    if ck:
        cnt = {k: sum(1 for c in ck if c["s"] == k) for k in "pwfu"}
        gaps = cnt["w"] + cnt["f"]
        leg = "".join('<span><i style="background:var(--%s)"></i>%d %s</span>' % (c, cnt[k], t) for k, c, t in
                      (("p", "green", "passed"), ("w", "amber", "need work"), ("f", "red", "failed"), ("u", "grey", "not scored")) if cnt[k])
        smp = d.get("sample")
        smp_h = ('<div class="smp"><div class="t">One of them, as a sample</div><b>%s</b><h3>%s</h3><p>%s</p></div>' % (e(smp["big"]), e(smp["lab"]), e(smp["p"]))) if smp else ""
        P.append('<section class="sec"><div class="k">Why AI passes you over</div><h2 class="rv">AI checks %d things before it names anyone. <em>You pass %d.</em></h2>'
                 '<p class="lede rv">AI doesn\'t rank websites. It names the business it can confirm in the most places. We found %d places where AI can\'t confirm you.</p>'
                 '<div class="card ckw rv"><div><div class="dots">%s</div><div class="leg">%s</div></div>%s</div></section>'
                 % (d["nChecks"], d["pass"], gaps, "".join('<i class="s%s"></i>' % c["s"] for c in sorted(ck, key=lambda c: "pwfu".index(c["s"]))), leg, smp_h))

    # how we're different (what, never how)
    P.append('<section class="sec"><div class="k">Why we\'re different</div><h2 class="rv">Most reports show where you rank. <em>We show what AI says.</em></h2>'
             '<div class="diff rv">'
             '<div class="card"><div class="ic">%s</div><h3>We read the answers</h3><p>We ask the AI assistants your %s use the questions they ask, and track who gets named. Not a ranking, a real answer.</p></div>'
             '<div class="card"><div class="ic">%s</div><h3>One team for all of it</h3><p>Everything AI checks, handled by one team on one plan, instead of a separate vendor for each piece.</p></div>'
             '<div class="card"><div class="ic">%s</div><h3>Paid on results</h3><p>You appear in AI answers by day 90, or billing stops and we keep working until you do.</p></div>'
             '</div><div class="card vs rv"><div class="vsr h"><div>A typical report</div><div>Your audit</div></div>'
             '<div class="vsr"><div>Where your site ranks on Google</div><div>What %s actually say about you</div></div>'
             '<div class="vsr"><div>A list of keywords</div><div>The rivals AI names instead, by name</div></div>'
             '<div class="vsr"><div>Traffic estimates</div><div>%s and spend going elsewhere each month</div></div>'
             '<div class="vsr"><div>Long contracts</div><div>Month to month, with a day 90 guarantee</div></div></div></section>'
             % (ICO["eye"], nouns, ICO["team"], ICO["shield"], e(d["engines"]), nouns.capitalize()))

    # what the full audit holds, locked
    L = [("Your %d-point scorecard" % d["nChecks"], "Where you stand on every check, and what's holding you back, worst first.")]
    if d.get("rival") and d.get("measures"):
        L.append(("You vs. %s" % d["rival"], "Side by side on %d measures, and why AI picks them." % d["measures"]))
    L += [("Who owns %s on Google's map" % town, "Who holds the top spots, and how you take one."),
          ("What %s searches for" % town, "The searches that matter, who wins each one, and when demand peaks."),
          ("Your plan, month by month", "What we fix first, what comes next, and when AI starts naming you."),
          ("What it's worth to you", "The full math with your own numbers, and when it pays for itself.")]
    P.append('<section class="sec"><div class="k">In your full audit</div><h2 class="rv">This is the short version. <em>Here\'s what we\'ll walk you through.</em></h2>'
             '<div class="lk">%s</div></section>'
             % "".join('<div class="card rv"><i class="lki" aria-hidden="true"></i><div class="sk%s"></div><h3>%s</h3><p>%s</p></div>' % (" c" if i % 2 else "", e(t), e(p)) for i, (t, p) in enumerate(L)))

    # end
    P.append('<section class="end rv"><div><div class="k">Your walkthrough</div><h2>See the full audit, <em>with us, in 30 minutes.</em></h2>'
             '<p>We\'ll go through every finding, show you exactly why AI picks who it picks in %s, and what it would take to become the name it gives. Already booked? We\'ll see you on the call.</p></div>'
             '<div class="acts"><a class="cta" href="%s" target="_blank" rel="noopener">Book your walkthrough</a><a class="txt" href="%s">Questions? Text us</a></div></section>'
             % (e(town), e(book), e(sms)))
    P.append('<footer class="ft"><span>Local AI Registry · audit.localairegistry.com</span><span>Prepared for %s. Please don\'t forward.</span></footer></main>' % e(d["name"]))
    return "".join(P)


def head(aid, d):
    t = "%s: your AI visibility preview" % d["name"]
    ds = ("What AI tells people looking for %s in %s, and who it names instead." % (an(d["svc"]), d["town"]))
    url, img = "%s/a/%s/" % (SITE, aid), "%s/a/%s/card.jpg" % (SITE, aid)
    return ('<title>%s</title>\n<meta name="description" content="%s">\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="Local AI Registry">\n'
            '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n<meta property="og:url" content="%s">\n'
            '<meta property="og:image" content="%s">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            '<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="%s">\n<meta name="twitter:image" content="%s">'
            % (e(t), e(ds), e(t), e(ds), e(url), e(img), e(t), e(img)))


def fetch(aid):
    """The saved audit from lair-api. Reading a full audit needs a team key (LAIR_TEAM_KEY)."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{6,40}", aid):
        sys.exit("not an audit id: %r" % aid)
    key = os.environ.get("LAIR_TEAM_KEY")
    req = urllib.request.Request("%s/audits/%s" % (API, aid), headers={"X-Team-Key": key} if key else {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            j = json.load(r)
    except urllib.error.HTTPError as er:
        sys.exit("%s: lair-api said %s%s" % (aid, er.code, " (set LAIR_TEAM_KEY to a team key)" if er.code == 401 else ""))
    if j.get("status") != "done" or not j.get("d"):
        sys.exit("%s: no finished audit (status %s)" % (aid, j.get("status")))
    return j


def make(aid, jpath, base, name=None):
    """Writes a/<id>/index.html, card.png and card.jpg. name: the business name to show, if not the audit's own."""
    d = facts(aid, jpath, base)
    d["short"] = nice(d["short"])
    name = name or nice(d["name"])
    if name != d["name"]:
        if d["short"] == d["name"]:
            d["short"] = name
        d["name"] = name
    tpl = open(os.path.join(HERE, "teaser", "tpl.html")).read()
    out = os.path.join(ROOT, "a", aid)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w") as f:
        f.write(tpl.replace("{{HEAD}}", head(aid, d)).replace("{{BODY}}", body(aid, d)))
    biz = (json.load(open(jpath)).get("d") or {}).get("biz") or {}
    # card.png stays: the share-links workflow looks for it to tell which audits already have a page
    subprocess.run(["node", os.path.join(HERE, "share", "card.js"), os.path.join(out, "card.png"), d["name"], d["city"],
                    os.path.join(ROOT, "home", "assets", "fonts"), "x", biz.get("svc") or "",
                    "" if biz.get("rating") is None else str(biz["rating"]), "" if biz.get("reviews") is None else str(biz["reviews"])], check=True)
    print("%s/a/%s/  (%s)" % (SITE, aid, d["name"]))


def build(ids, names=None):
    """Teaser pages for these audit ids, fetched from lair-api. One local server for all of them."""
    srv = serve()
    base = "http://127.0.0.1:%d" % srv.server_address[1]
    try:
        for aid in ids:
            j = fetch(aid)
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                json.dump(j, f)
            try:
                make(aid, f.name, base, (names or {}).get(aid))
            finally:
                os.remove(f.name)
    finally:
        srv.shutdown()


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--json"] and len(a) == 3:  # a local copy of an audit, for testing
        srv = serve()
        make(a[2], a[1], "http://127.0.0.1:%d" % srv.server_address[1])
    else:
        sys.exit("Use share.py to build pages from lair-api; this takes: --json <audit.json> <audit id>")
