#!/usr/bin/env python3
"""Share links whose preview (iMessage, Slack, email, LinkedIn) names the practice.

Link previews read a page's HTML without running its script, so /ai-audit/?audit=<id> always previews as the generic
title. This writes a small page per saved audit, /a/<id>/, whose title, description and image name the business,
and which forwards straight to the audit (keeping ?promo= and the #chapter).

  python3 ai-audit/_build/share.py <audit id> [<audit id> ...] [--name "Eyedea Optometry"]   (run from the repo root)
  python3 ai-audit/_build/share.py --new [--days 14]   every audit finished in the last 14 days that has no page yet
                                                       (needs a team key in LAIR_TEAM_KEY; the share-links workflow runs this)

Writes a/<id>/index.html and a/<id>/card.png and card.jpg (1200x630; previews use the smaller jpg, drawn by share/card.js with the site's own fonts and the Local AI Registry logo).
Reads the saved audit from lair-api (no team key needed). Share: https://audit.localairegistry.com/a/<id>/
"""
import html, json, os, re, subprocess, sys, urllib.request

API = "https://lair-api-hps5or6egq-uw.a.run.app"
SITE = "https://audit.localairegistry.com"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SMALL = {"and", "of", "the", "at", "in", "for", "on", "&"}


def nice(name: str) -> str:
    """Google sometimes stores a name all lowercase or all caps; title-case only those, keep anything else as written."""
    if name != name.lower() and name != name.upper():
        return name
    w = name.lower().split()
    return " ".join(x if (i and x in SMALL) else x[:1].upper() + x[1:] for i, x in enumerate(w))


def page(aid: str, name: str, city: str) -> str:
    t = "%s: AI Visibility Audit" % name
    d = "What ChatGPT, Gemini and other AI assistants tell people searching %s, how %s compares with nearby rivals, and what to fix first." % (
        ("in %s" % city) if city else "nearby", name)
    e = lambda s: html.escape(s, quote=True)
    url, img = "%s/a/%s/" % (SITE, aid), "%s/a/%s/card.jpg" % (SITE, aid)
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="color-scheme" content="light">
<title>{t}</title>
<meta name="description" content="{d}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Local AI Registry">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{t}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{img}">
<style>:root{{--bg:#F4F1EA;--muted:#6E7887;--blue:#1F4FE0}}html,body{{background:var(--bg)}}body{{margin:0;font:16px/1.5 system-ui,sans-serif;color:var(--muted);display:grid;place-items:center;min-height:100vh;padding:0 16px}}a{{color:var(--blue)}}@media (prefers-color-scheme:dark){{:root{{--bg:#F4F1EA}}}}</style>
<script>
/* Forwards people to the audit; ?promo= and the #chapter come along. */
(function(){{var p=new URLSearchParams(location.search),o=new URLSearchParams();o.set('audit',{aid});
 ['promo'].forEach(function(k){{if(p.get(k))o.set(k,p.get(k))}});
 /* Link previews (iMessage, Slack, WhatsApp) open this page to read its card: they stay here. iMessage loads it offscreen, so a
    hidden page waits until it is shown. People are forwarded at once. */
 if(/bot|facebookexternalhit|facebot|crawler|spider|slack|whatsapp|telegram|discord|linkedin|skype|embedly|pinterest|vkshare|quora|preview/i.test(navigator.userAgent))return;
 var go=function(){{location.replace('/ai-audit/?'+o+location.hash)}};
 if(document.visibilityState==='hidden')document.addEventListener('visibilitychange',function v(){{if(document.visibilityState!=='hidden'){{document.removeEventListener('visibilitychange',v);go()}}}});else go()}})();
</script>
</head>
<body><p>Opening the AI Visibility Audit for {n}… <a href="/ai-audit/?audit={aq}">Continue</a></p></body>
</html>
""".format(t=e(t), d=e(d), url=e(url), img=e(img), aid=json.dumps(aid), n=e(name), aq=e(aid))


def new_ids(days: int) -> list[str]:
    """Finished audits from lair-api's team-only list that don't have a share page yet."""
    import datetime as dt
    key = os.environ.get("LAIR_TEAM_KEY")
    if not key:
        sys.exit("--new needs a team key in LAIR_TEAM_KEY")
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).strftime("%Y-%m-%d")
    req = urllib.request.Request("%s/audits?since=%s" % (API, since), headers={"X-Team-Key": key})
    with urllib.request.urlopen(req, timeout=60) as r:
        rows = json.load(r).get("audits") or []
    return [x["id"] for x in rows if re.fullmatch(r"[A-Za-z0-9_-]{6,40}", x.get("id") or "")
            and not os.path.exists(os.path.join(ROOT, "a", x["id"], "card.png"))]


def main(argv):
    if "--new" in argv:
        days = int(argv[argv.index("--days") + 1]) if "--days" in argv else 14
        ids = new_ids(days)
        print("%d new audit%s" % (len(ids), "" if len(ids) == 1 else "s"))
        for aid in ids:
            try:
                main([aid])
            except (SystemExit, Exception) as e:  # one bad audit never stops the rest
                print("skipped %s: %s" % (aid, e))
        return
    name_override = None
    if "--name" in argv:
        i = argv.index("--name")
        name_override = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if not argv:
        sys.exit(__doc__)
    for aid in argv:
        if not re.fullmatch(r"[A-Za-z0-9_-]{6,40}", aid):
            sys.exit("not an audit id: %r" % aid)
        with urllib.request.urlopen("%s/audits/%s" % (API, aid), timeout=60) as r:
            j = json.load(r)
        if j.get("status") != "done" or not j.get("d"):
            sys.exit("%s: no finished audit (status %s)" % (aid, j.get("status")))
        biz = j["d"].get("biz") or {}
        name = name_override or nice(biz.get("full") or biz.get("short") or biz.get("name") or "")
        if not name:
            sys.exit("%s: the audit has no business name" % aid)
        city = biz.get("city") or ""
        out = os.path.join(ROOT, "a", aid)
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "index.html"), "w") as f:
            f.write(page(aid, name, city))
        svc, rating, reviews = biz.get("svc") or "", biz.get("rating"), biz.get("reviews")
        subprocess.run(["node", os.path.join(HERE, "share", "card.js"), os.path.join(out, "card.png"), name, city,
                        os.path.join(ROOT, "home", "assets", "fonts"),
                        os.path.join(ROOT, "home", "research", "local-answer-gap", "images", "local-ai-registry-logo.svg"),
                        svc, "" if rating is None else str(rating), "" if reviews is None else str(reviews)], check=True)
        print("%s/a/%s/  (%s, %s)" % (SITE, aid, name, city))


if __name__ == "__main__":
    main(sys.argv[1:])
