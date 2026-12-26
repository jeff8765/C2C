# -*- coding: utf-8 -*-
"""Round 10: the page data with round 10 taken out again, and the comparison with the data of the published page.

    python strip_r10.py [data.json] [published page]    default: data.json and horizons-catalogue.installed.html.before-r10.bak

The published page (https://claude.ai/artifact/VpwSQRfwRrvruXjEsBQML6, version 1) is the round-9 installed variant; its data
is read out of the page itself (data_published_r9.json). Takes out of data.json everything round 10 added: data['strata'],
its entries of the shared lists (guide pages, hints: r == 10) and the sheet cells of its two sheets (img/ig/3, img/bt/0).
Writes data_without_r10.json and prints, key by key, whether the rest equals the published data. check_r10.py renders the
published page script and the new one on these and compares every view."""
import io, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'data.json')
b = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'horizons-catalogue.installed.html.before-r10.bak')
page = io.open(b, encoding='utf-8').read()
m = re.search(r'<script type="application/json" id="hz-data">(.*?)</script>', page, re.S)
pub = m.group(1).replace('\\u003c', '<')
io.open(os.path.join(HERE, 'data_published_r9.json'), 'w', encoding='utf-8', newline='\n').write(pub)
P = json.loads(pub)
D = json.load(io.open(a, encoding='utf-8'))
S = dict(D)
S.pop('strata', None)
for k in ('buildings', 'bonuses', 'pages', 'hints', 'events', 'units', 'improvements', 'projects', 'leaders', 'civs', 'sets'):
    if k in S: S[k] = [x for x in S[k] if x.get('r') != 10]
r10_sheets = [k for k in S['sheets'] if k not in P['sheets']]
S['sheets'] = {k: v for k, v in S['sheets'].items() if k not in r10_sheets}
S['pics'] = {k: v for k, v in S['pics'].items() if v[0] not in r10_sheets}
for k in ('art', 'dump', 'textKeys', 'installed'):
    if S.get(k) != P.get(k): print('whole-page value set back for the comparison: %s %s -> %s' % (k, json.dumps(S.get(k))[:80], json.dumps(P.get(k))[:80])); S[k] = P.get(k)
out = []
for k in sorted(set(S) | set(P)):
    if S.get(k) == P.get(k): continue
    if isinstance(P.get(k), list) and isinstance(S.get(k), list):
        n = sum(1 for x, y in zip(S[k], P[k]) if x != y)
        d = 'lists of %d / %d entries, %d differ; first: %s' % (len(S[k]), len(P[k]), n, next((json.dumps(x, ensure_ascii=False)[:300] + '  <>  ' + json.dumps(y, ensure_ascii=False)[:300] for x, y in zip(S[k], P[k]) if x != y), ''))
    elif isinstance(P.get(k), dict) and isinstance(S.get(k), dict):
        ks = [x for x in set(S[k]) | set(P[k]) if S[k].get(x) != P[k].get(x)]
        d = 'keys that differ: %s; e.g. %s' % (sorted(ks)[:12], [(x, json.dumps(S[k].get(x), ensure_ascii=False)[:200], json.dumps(P[k].get(x), ensure_ascii=False)[:200]) for x in sorted(ks)[:2]])
    else: d = '%r <> %r' % (json.dumps(S.get(k))[:200], json.dumps(P.get(k))[:200])
    out.append('DIFFERS %s: %s' % (k, d))
json.dump(S, io.open(os.path.join(HERE, 'data_without_r10.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('\n'.join(out) or 'the data without round 10 equals the published data in every key')
print('round-10 sheets taken out:', r10_sheets)
