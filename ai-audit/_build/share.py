#!/usr/bin/env python3
"""Share links: /a/<id>/ is the teaser, the short preview a prospect sees (teaser.py builds it). Its title, description and
image name the business, so link previews (iMessage, Slack, email, LinkedIn) do too. The full audit is team-only.

  python3 ai-audit/_build/share.py <audit id> [<audit id> ...] [--name "Eyedea Optometry"]   (run from the repo root)
  python3 ai-audit/_build/share.py --new [--days 14]   every audit finished in the last 14 days that has no page yet
  python3 ai-audit/_build/share.py --all               rebuild every page in a/ (keeps each page's business name)

Needs a team key in LAIR_TEAM_KEY (reading an audit is team-only), node and Playwright. The share-links workflow runs --new.
Writes a/<id>/index.html and a/<id>/card.png and card.jpg (1200x630; previews use the smaller jpg).
"""
import html, json, os, re, sys, urllib.request
import teaser

API = "https://lair-api-hps5or6egq-uw.a.run.app"
SITE = "https://audit.localairegistry.com"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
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


def page_name(aid: str) -> str | None:
    """The business name an existing a/<id>/ page shows (it may have been set by hand with --name)."""
    try:
        t = re.search(r"<title>(.*?): (?:AI Visibility Audit|your AI visibility preview)</title>", open(os.path.join(ROOT, "a", aid, "index.html")).read())
    except OSError:
        return None
    return html.unescape(t.group(1)) if t else None


def main(argv):
    if "--new" in argv:
        days = int(argv[argv.index("--days") + 1]) if "--days" in argv else 14
        ids = new_ids(days)
        print("%d new audit%s" % (len(ids), "" if len(ids) == 1 else "s"))
    elif "--all" in argv:
        ids = sorted(x for x in os.listdir(os.path.join(ROOT, "a")) if os.path.isfile(os.path.join(ROOT, "a", x, "index.html")))
    else:
        name = None
        if "--name" in argv:
            i = argv.index("--name")
            name, argv = argv[i + 1], argv[:i] + argv[i + 2:]
        if not argv:
            sys.exit(__doc__)
        return teaser.build(argv, {a: name for a in argv} if name else None)
    def is_locked(a):  # new audits have no page yet
        f = os.path.join(ROOT, "a", a, "index.html")
        return os.path.isfile(f) and "lair-lock" in open(f, encoding="utf-8").read(2000)
    locked = [a for a in ids if is_locked(a)]
    for a in locked:  # an encrypted page (_template/lock.py) would come back readable: rebuild it by name, then lock it again
        print("skipped %s: locked page; rebuild with share.py %s, then re-run _template/lock.py" % (a, a))
    ids = [a for a in ids if a not in locked]
    names = {a: page_name(a) for a in ids}
    for aid in ids:  # one bad audit never stops the rest
        try:
            teaser.build([aid], {aid: names[aid]} if names[aid] else None)
        except (SystemExit, Exception) as e:
            print("skipped %s: %s" % (aid, e))


if __name__ == "__main__":
    main(sys.argv[1:])
