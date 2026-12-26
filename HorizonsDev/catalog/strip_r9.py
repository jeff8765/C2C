# -*- coding: utf-8 -*-
import sys as _s; _s.stdout.reconfigure(encoding="utf-8", errors="replace")
"""Round 9: the page data with round 9 taken out again, and the comparison with the data as published before round 9.

    python strip_r9.py [data.json] [published data]    default: data.json and data.json.before-r9.bak

Takes out of data.json everything round 9 added: its entries of the shared lists (buildings, trade goods, guide pages,
hints: r == 9), data['firmament'], the sheet cells of its pictures and the sheets that hold only round-9 pictures, and the
icons past the published count. Writes data_without_r9.json and prints, key by key, whether the rest equals the published
data. dryrun.js renders the published page and the new page script on data_without_r9.json and compares every view
(check_r9.py)."""
import io, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'data.json')
b = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'data.json.before-r9.bak')
D = json.load(io.open(a, encoding='utf-8')); P = json.load(io.open(b, encoding='utf-8'))
S = dict(D)
S.pop('firmament', None)
for k in ('buildings', 'bonuses', 'pages', 'hints', 'events', 'units', 'improvements', 'projects', 'leaders', 'civs', 'sets'):
    if k in S: S[k] = [x for x in S[k] if x.get('r') != 9]
r9_sheets = [k for k in S['sheets'] if k not in P['sheets']]
S['sheets'] = {k: v for k, v in S['sheets'].items() if k not in r9_sheets}
S['pics'] = {k: v for k, v in S['pics'].items() if v[0] not in r9_sheets}
S['icons'] = dict(S['icons'], n=P['icons']['n'])
# cross-references: earlier entries that now name a round-9 building (a trade good it makes or uses, a specialist it gives
# slots for, Preparedness it raises) - the round-9 names are taken out of those lists too, and counted
R9B = set(x['id'] for x in D['buildings'] if x.get('r') == 9)
xref = []
def drop(lst, where, key=None):
    keep = [v for v in lst if (v[key] if key else v) not in R9B]
    if len(keep) != len(lst): xref.append('%s (%d)' % (where, len(lst) - len(keep)))
    return keep
S['bonuses'] = [dict(g, makers=drop(g['makers'], g['id'] + ' made by'), users=drop(g['users'], g['id'] + ' used by')) for g in S['bonuses']]
if 'crescendo' in S:
    C = dict(S['crescendo'])
    C['specs'] = [dict(x, slots=drop(x['slots'], x['id'] + ' slots', 'id')) if 'slots' in x else x for x in C['specs']]
    # a batch whose only sources are round-9 buildings (BM) leaves the list altogether
    C['props'] = [dict(x, src={k: drop(v, '%s %s' % (x['id'], k)) for k, v in x['src'].items() if not (v and all(i in R9B for i in v)) or drop(v, '%s %s' % (x['id'], k))}) if isinstance(x.get('src'), dict) else x for x in C['props']]
    S['crescendo'] = C
print('cross-references to round-9 buildings taken out: %s' % (', '.join(xref) or 'none'))
# whole-page counts that include round 9 by nature (the pictures found, the game's help-text items, the text keys) and the day
# of the newest module file: set back to the published values, so that the views can be compared item by item
for k in ('art', 'dump', 'textKeys', 'installed'):
    if S.get(k) != P.get(k): print('whole-page value set back for the comparison: %s %s -> %s' % (k, json.dumps(S.get(k))[:80], json.dumps(P.get(k))[:80])); S[k] = P.get(k)
out = []; same = True
for k in sorted(set(S) | set(P)):
    eq = S.get(k) == P.get(k)
    same &= eq
    if not eq:
        if isinstance(P.get(k), list) and isinstance(S.get(k), list):
            n = sum(1 for x, y in zip(S[k], P[k]) if x != y)
            d = 'lists of %d / %d entries, %d differ; first: %s' % (len(S[k]), len(P[k]), n, next((json.dumps(x, ensure_ascii=False)[:300] + '  <>  ' + json.dumps(y, ensure_ascii=False)[:300] for x, y in zip(S[k], P[k]) if x != y), ''))
        elif isinstance(P.get(k), dict) and isinstance(S.get(k), dict):
            ks = [x for x in set(S[k]) | set(P[k]) if S[k].get(x) != P[k].get(x)]
            d = 'keys that differ: %s; e.g. %s' % (sorted(ks)[:12], [(x, json.dumps(S[k].get(x), ensure_ascii=False)[:200], json.dumps(P[k].get(x), ensure_ascii=False)[:200]) for x in sorted(ks)[:2]])
        else: d = '%r <> %r' % (json.dumps(S.get(k))[:200], json.dumps(P.get(k))[:200])
        out.append('DIFFERS %s: %s' % (k, d))
json.dump(S, io.open(os.path.join(HERE, 'data_without_r9.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('\n'.join(out) or 'the data without round 9 equals the published data in every key')
print('round-9 sheets taken out:', r9_sheets)
