"""Build an audit page from a template and the business files.
  python3 sales.py ../index.html biz/<slug>.json ...                                      main page (ai-audit/), sales.tpl.html: the step-by-step sales-call flow
  python3 sales.py --tpl story.tpl.html ../../ai-audit-story/index.html biz/<slug>.json ...   the scrolling story (ai-audit-story/)
Reuses make() from hudbuild3.py so the numbers match the current tool exactly."""
import json, os, re, sys
D = os.path.dirname(os.path.abspath(__file__)) + '/'
TPL = 'sales.tpl.html'
if sys.argv[1] == '--tpl':
    TPL = sys.argv[2]; del sys.argv[1:3]
STORY = TPL == 'story.tpl.html'
out, SRCS = sys.argv[1], sys.argv[2:]
src = open(D + 'hudbuild3.py').read()
ns = {'__file__': D + 'hudbuild3.py'}
argv = sys.argv; sys.argv = ['hudbuild3.py', '/dev/null']
exec(src[:src.index('SETS = {}; AUDS = []')], ns)
sys.argv = argv
KEEP = ['biz', 'hit', 'score', 'rd', 'cr', 'vp', 'S', 'months', 'aud2', 'volx', 'packs', 'found']
SETS = {}
for s in SRCS:
    J = json.load(open(D + s if not os.path.isabs(s) else s))
    d, aud_js = ns['make'](D + s)
    p = {k: d[k] for k in KEEP if k in d}
    p['biz'] = dict(p['biz'], svc=J['biz'].get('svc', ''), short=J['biz'].get('short'))
    p['ct'] = [{'c': c['c'], 'st': c['st'], 'i': c['i']} for c in d['ct']]
    p['who'] = json.loads(aud_js)['who']
    p['scan'] = J.get('scan')
    # rival momentum (optional sidecar, see biz/MOM_SPEC.md): what changed for each rival in the last 6 months
    mf = D + 'biz/mom_' + J['slug'] + '.json'
    if os.path.exists(mf):
        p['mom'] = json.load(open(mf))
    if J.get('vp_left_out'):
        p['vp_left_out'] = J['vp_left_out']
    pr = J.get('price') or {}
    if pr.get('value'):
        cur = '' if pr.get('currency') in (None, 'USD') else pr['currency'] + ' '
        if STORY:
            p['priceLabel'] = '%s$%s, the %s (%s)' % (cur, f"{round(pr['value']):,}", pr.get('label', 'average spend'), pr.get('source', ''))
        else:
            p['priceLabel'] = 'Starts at the %s: %s$%s (%s)' % (pr.get('label', 'average spend'), cur, round(pr['value']), pr.get('source', ''))
    SETS[J['slug']] = p
VO = {v['n']: v for v in json.load(open(D + 'vouch.json'))}
# the same 12, in the same order and with the same short captions, as the AMP proposal's "Trusted by" grid
PICK = ['Dr. Sachin Shridharani', 'Dr. Deepak Dugar', 'Dr. Doris Day', 'Dr. Jeff Lisiecki', 'Dr. Walter Joseph', 'Dr. Benji Dhillon',
        'Dr. Marie Hayag', 'Dr. Mariano Busso', 'Dr. Roberta Del Campo', 'Dr. Tess Mauricio', 'Dr. Ashish Bhatia', 'Dr. Anton Georgiev, DO',
        'Linda Rank, PA-C']  # Linda Rank: added for the main page's Why us list (the story's grid keeps the first 12)
SHORTR = {'Dr. Deepak Dugar': 'Beverly Hills Rhinoplasty Center', 'Dr. Jeff Lisiecki': 'Plastic surgeon, New York',
          'Dr. Walter Joseph': 'Plastic surgeon, Beverly Hills', 'Dr. Marie Hayag': 'Fifth Avenue Aesthetics, New York',
          'Dr. Roberta Del Campo': 'Del Campo Dermatology, Miami', 'Dr. Tess Mauricio': 'M Beauty Clinic, Beverly Hills',
          'Dr. Anton Georgiev, DO': 'Zoyya Aesthetics, Garden City, NY',
          'Linda Rank, PA-C': 'soul&beautyMEDx, Mission Viejo'}
FACES = []
import base64, os
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(out)), 'faces'), exist_ok=True)
for k, n in enumerate(n for n in PICK if n in VO and VO[n].get('f')):
    f = VO[n]['f']
    m = re.match(r'data:image/(\w+);base64,(.*)', f, re.S)
    if m:  # written next to the page as faces/<k>.<ext>, so the page stays small
        ext = 'jpg' if m.group(1) == 'jpeg' else m.group(1)
        open(os.path.join(os.path.dirname(os.path.abspath(out)), 'faces', '%d.%s' % (k, ext)), 'wb').write(base64.b64decode(m.group(2)))
        f = 'faces/%d.%s' % (k, ext)
    FACES.append({'n': n, 'f': f, 'r': SHORTR.get(n, VO[n].get('r', ''))})
# "Where our team built its experience" logos (explogos.json, from the AMP proposal), written next to the page as xl/<k>.<ext>
EXPL = []
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(out)), 'xl'), exist_ok=True)
for k, l in enumerate(json.load(open(D + 'explogos.json'))):
    m = re.match(r'data:image/([\w+]+);base64,(.*)', l['src'], re.S)
    ext = {'svg+xml': 'svg', 'jpeg': 'jpg'}.get(m.group(1), m.group(1))
    open(os.path.join(os.path.dirname(os.path.abspath(out)), 'xl', '%d.%s' % (k, ext)), 'wb').write(base64.b64decode(m.group(2)))
    EXPL.append({'a': l['a'], 'f': 'xl/%d.%s' % (k, ext), 'c': l.get('c', '')})
PRESS = []
for a in json.load(open(D + 'art.json')):
    m = re.sub(r'<[^>]+>', '', a['m']).strip()
    m = {'IPSNEWS': 'IPS News', 'THE SILICON REVIEW': 'The Silicon Review'}.get(m, m)
    if m not in PRESS: PRESS.append(m)
# shared proposal content from the classic page: the agency comparison and the 12-month plan
EX = json.load(open(D + 'extract.json'))
CMP = EX['cmp']
L = EX['plan'].split('\n'); i = L.index('NOV') + 1; PLAN12 = []
for j in range(i, len(L) - 1, 2):
    if re.match(r'^(Year-in-review|Work streams)', L[j]): break
    PLAN12.append([L[j], L[j + 1]])
t = open(D + TPL).read()
if STORY:  # the story lives in ai-audit-story/ and shares ai-audit/'s fonts and live map
    t = t.replace('url(assets/', 'url(../ai-audit/assets/').replace("'map-light.html?v=1'", "'../ai-audit/map-light.html?v=1'")
    t = t.replace('content="https://audit.localairegistry.com/ai-audit/"', 'content="https://audit.localairegistry.com/ai-audit-story/"')
# the verified business record is called the Blueprint on this page
def blueprint(x):
    if isinstance(x, list):
        return [blueprint(y) for y in x]
    return re.sub(r'\b(?:Registry )?[Rr]ecord\b', 'Blueprint', x) if isinstance(x, str) else x
CMP, PLAN12 = blueprint(CMP), blueprint(PLAN12)
SETDIR = os.path.join(os.path.dirname(os.path.abspath(out)), 'sets')
os.makedirs(SETDIR, exist_ok=True)
for f in os.listdir(SETDIR):
    if f.endswith('.json') and f[:-5] not in SETS:
        os.remove(os.path.join(SETDIR, f))  # a demo dropped from build.sh
for k, v in SETS.items():
    json.dump(v, open(os.path.join(SETDIR, k + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
DEMOS = {k: v['hit'] for k, v in SETS.items()}
data = 'const SETS={};const DEMOS=' + json.dumps(DEMOS, ensure_ascii=False) + ';const FACES=' + json.dumps(FACES) + ';const EXPL=' + json.dumps(EXPL) + ';const PRESS=' + json.dumps(PRESS) + ';const CMP=' + json.dumps(CMP, ensure_ascii=False) + ';const PLAN12=' + json.dumps(PLAN12) + ';'
t = t.replace('/*__DATA__*/', data.replace('</', '<\\/'))
# the first screen as plain HTML (captured from vFind; tests/shell.js fails if it drifts from what the script draws)
t = t.replace('/*__SHELL__*/', open(D + 'find-shell.html').read().strip())
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
# the 11 "how we fix it" illustrations (from the classic page) go in their own file, loaded only when the Blueprint slide opens
def blueprint_ill(h):  # the classic drawings say "record"; this page calls it the Blueprint
    # matches the motion files the team shared (LAIR-11-checks-animations): BLUEPRINT tile, "Your Blueprint(TM)"
    h = h.replace('fill="#fff">RECORD<', 'fill="#fff">BLUEPRINT<')
    return h.replace('>Your record<', '>Your Blueprint\u2122<').replace('Your record', 'Your Blueprint').replace('your record', 'your Blueprint')
json.dump({x['c']: blueprint_ill(x['html']) for x in json.load(open(D + 'hud_fix.json'))},
          open(os.path.join(os.path.dirname(os.path.abspath(out)), 'fix-ill.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
# smaller page: comments and indentation out of the styles and the main script (conservative; no renaming)
def _min_css(c):
    c = re.sub(r'/\*.*?\*/', '', c, flags=re.S)
    c = re.sub(r'\s+', ' ', c)
    c = re.sub(r'\s*([{};,>])\s*', r'\1', c)  # never around ':' (selectors like "a :hover") or '+'/'-' (calc)
    return c.replace(';}', '}').strip()
def _min_js(j):
    out, lines, i = [], j.split('\n'), 0
    while i < len(lines):
        ln = lines[i]
        if ln.lstrip().startswith('/*'):  # a comment that starts the line: drop it only if nothing follows its end
            k, rest = i, ln.lstrip()[2:]
            while '*/' not in rest and k + 1 < len(lines):
                k += 1
                rest = lines[k]
            if '*/' in rest and not rest.split('*/', 1)[1].strip():
                i = k + 1
                continue
        out.append(ln.lstrip())
        i += 1
    return '\n'.join(x for x in out if x)
t = re.sub(r'<style>(.*?)</style>', lambda m: '<style>' + _min_css(m.group(1)) + '</style>', t, flags=re.S)
t = re.sub(r'<script>(.*?)</script>', lambda m: '<script>' + (_min_js(m.group(1)) if len(m.group(1)) > 20000 else m.group(1)) + '</script>', t, flags=re.S)
open(out, 'w').write(t); print('ok', out, len(t), list(SETS))
