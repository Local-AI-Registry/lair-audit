"""QA for audit data: catches results that rest on a test that never ran (false negatives) or that contradict their own numbers.

usage (from ai-audit/_build):
  python3 tests/qa.py                      every demo business (../sets/*.json)
  python3 tests/qa.py <slug> ...           some demo businesses
  python3 tests/qa.py --audit <id> ...     saved audits, fetched from lair-api (needs a team key in LAIR_TEAM_KEY)
  python3 tests/qa.py --file <path> ...    a saved audit's JSON on disk

ERROR = the prospect would see a wrong result (a check scored on a test that didn't run, a status the numbers contradict).
WARN  = worth a look before a call (parts that couldn't be checked, a status stricter than its own thresholds).
Exit code 1 when any audit has an ERROR. Every ERROR says what to re-test; re-run that test (a timed-out page test
often works on a second try with JavaScript on), then run a fresh scan with ?id=<place>&fresh=1.
"""
import json, os, re, sys, urllib.request

API = 'https://lair-api-hps5or6egq-uw.a.run.app'
HERE = os.path.dirname(os.path.abspath(__file__))
SETS = os.path.join(HERE, '..', '..', 'sets')
DIDNT_RUN = re.compile(r"\b(could not|couldn'?t|unable to|failed to|timed out|no data|not available)\b", re.I)
ENG = {1: 'ChatGPT', 2: 'Gemini', 3: 'Perplexity', 4: 'Google AI Overview', 5: 'Claude'}


def grade(m, v):
    """'p' / 'w' / 'f' for one value against the measure's own thresholds, or None when it has none."""
    if v is None or m.get('t') != 'num' or m.get('good') is None or m.get('ok') is None:
        return None
    if m.get('low'):
        return 'p' if v <= m['good'] else 'w' if v <= m['ok'] else 'f'
    return 'p' if v >= m['good'] else 'w' if v >= m['ok'] else 'f'


def st(s):
    return 'p' if str(s).startswith('P') else 'f' if str(s).startswith('F') else 'w'


def qa(d):
    """returns a list of (level, check, message)"""
    out = []
    add = lambda lv, c, msg: out.append((lv, c, msg))
    aud, found = d.get('aud2') or {}, d.get('found') or {}
    for c in d.get('ct') or []:
        name, s, issue = c.get('c'), st(c.get('st')), c.get('i') or ''
        ms = aud.get(name) or []
        own = [m for m in ms if (m.get('v') or [None])[0] is not None]
        rows = (found.get(name) or {}).get('r') or []
        unk = [r[0] for r in rows if len(r) > 2 and r[2] == 'u']
        # 1. scored without a measurement: every own value is missing, yet the check is marked down
        if ms and not own and s != 'p':
            add('ERROR', name, 'marked %s, but none of its measures has a value for this business (%s). Re-test: %s.'
                % (c.get('st'), ', '.join(m.get('m', '') for m in ms), ', '.join(sorted({m.get('src') or 'its source' for m in ms}))))
        # 2. the finding itself says the test didn't run, and the check is marked down for it
        elif DIDNT_RUN.search(issue) and s != 'p' and not own:
            add('ERROR', name, 'marked %s on a test that did not run: "%s"' % (c.get('st'), issue))
        elif DIDNT_RUN.search(issue):
            add('WARN', name, 'part of this check did not run: "%s"' % issue)
        # 3. the status against the check's own thresholds
        g = [x for x in (grade(m, (m.get('v') or [None])[0]) for m in ms) if x]
        if g and len(g) == len(own):
            best = 'p' if all(x == 'p' for x in g) else 'f' if all(x == 'f' for x in g) else 'w'
            if s == 'f' and best == 'p':
                add('WARN', name, 'marked Failed, though every measure passes its own threshold (%s). The status comes from comparing with competitors; check the wording is fair.'
                    % '; '.join('%s %s' % (m.get('m'), m['v'][0]) for m in own))
            if s == 'p' and best == 'f':
                add('WARN', name, 'marked Passed, though every measure fails its own threshold.')
        if unk:
            add('WARN', name, 'could not check: %s' % ', '.join(map(str, unk[:6])))
    # 4. AI answers: an assistant that never answered, or searches where nobody was named at all
    rows = [r for r in (d.get('rd') or []) if r.get('t') != 'Brand']
    asked = 0
    for k, n in ENG.items():
        vals = [r['r'][k] for r in rows if r.get('r') and len(r['r']) > k]
        if vals and all(v is None for v in vals):
            if k != 4:
                add('WARN', 'AI monitoring', '%s returned nothing on every search, so it is left out of the AI count. Re-ask %s.' % (n, n))
        elif vals:
            asked += 1
    if rows and not asked:
        add('ERROR', 'AI monitoring', 'no AI assistant returned an answer on any search')
    # 4b. named for its own name everywhere, but never for an everyday search: often the AI names the business another way
    #     (a doctor's own name, the website) and the scan's name match misses it. Re-ask the zero searches and look for
    #     the website's domain, the phone number and the owner's name, not only the business name.
    brand = [r for r in (d.get('rd') or []) if r.get('t') == 'Brand' and r.get('r')]
    ai_hits = sum(1 for r in rows for k in (1, 2, 3, 5) if r.get('r') and len(r['r']) > k and r['r'][k])
    brand_hits = sum(1 for r in brand for k in (1, 2, 3, 5) if len(r['r']) > k and r['r'][k])
    b = d.get('biz') or {}
    person = bool(re.match(r'^\s*dr\.?\s', b.get('full') or b.get('name') or '', re.I)) or bool(re.search(r'\b(md|m\.d\.|dds|dmd|do)\b', b.get('full') or '', re.I))
    if rows and ai_hits == 0 and brand_hits:
        add('WARN' if not person else 'ERROR', 'AI monitoring',
            'AI names the business for its own name but in 0 everyday answers%s. Re-ask a few everyday searches and look for %s.'
            % (' and it is a practice named for a doctor, where AI usually names the doctor' if person else '',
               ', '.join(x for x in [b.get('site') and 'the website (' + b['site'] + ')', b.get('phone') and 'the phone number', 'the owner\'s own name'] if x)))
    failed = (d.get('scan') or {}).get('engines_failed') or []
    if failed:
        add('WARN', 'AI monitoring', 'assistants that failed during the scan: %s' % ', '.join(failed))
    # 5. the scan's own notes about what it couldn't do
    for n in d.get('notes') or []:
        if DIDNT_RUN.search(n):
            add('WARN', 'notes', n)
    # 6. a business with no score or no competitors can't be compared
    if not (d.get('score') or {}).get('you') and (d.get('score') or {}).get('you') != 0:
        add('ERROR', 'score', 'no AI score')
    if len(d.get('who') or []) < 2:
        add('WARN', 'competitors', 'no competitors found, so every "you vs. competitors" measure is empty')
    return out


def load(arg, kind):
    if kind == 'audit':
        req = urllib.request.Request(API + '/audits/' + arg, headers={'User-Agent': 'lair-audit-qa', **({'X-Team-Key': os.environ['LAIR_TEAM_KEY']} if os.environ.get('LAIR_TEAM_KEY') else {})})
        j = json.load(urllib.request.urlopen(req, timeout=30))
        if j.get('status') != 'done':
            raise SystemExit('audit %s is %s' % (arg, j.get('status')))
        return j.get('slug') or arg, j['d']
    if kind == 'file':
        j = json.load(open(arg))
        return os.path.basename(arg), j.get('d', j)
    return arg, json.load(open(os.path.join(SETS, arg + '.json')))


def main(argv):
    kind, todo = 'set', []
    for a in argv:
        if a in ('--audit', '--file'):
            kind = a[2:]
        else:
            todo.append((kind, a))
    if not todo:
        todo = [('set', f[:-5]) for f in sorted(os.listdir(SETS)) if f.endswith('.json')]
    bad = 0
    for kind, a in todo:
        name, d = load(a, kind)
        res = qa(d)
        e = [r for r in res if r[0] == 'ERROR']
        bad += bool(e)
        print('%s: %d errors, %d warnings' % (name, len(e), len(res) - len(e)))
        for lv, c, msg in res:
            print('  %-5s %-24s %s' % (lv, c, msg))
    print('QA: %s' % ('%d audit(s) with errors' % bad if bad else 'no errors'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
