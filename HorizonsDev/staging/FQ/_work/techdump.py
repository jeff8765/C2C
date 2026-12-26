# -*- coding: ascii -*-
"""Print the Civilopedia text, prerequisites and unlocks of the batch's plan technologies (read only).
    python -B techdump.py FQ|FH  > techs_<B>.txt"""
import csv, os, pickle, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
HZ = os.path.dirname(os.path.dirname(R17))
g = pickle.load(open(os.path.join(HZ, 'content', 'audit', 'balance', '_work', 'cache', 'game.pickle'), 'rb'))
recs, text = g['recs'], g['text']


def nm(k):
    v = text.get(k, k)
    if isinstance(v, dict):
        v = v.get('English', k)
    return v if isinstance(v, str) else str(v)


B = sys.argv[1]
rows = [r for r in csv.DictReader(open(os.path.join(R17, 'research', 'thin_techs_r17.tsv'), encoding='utf-8'),
                                  delimiter='\t') if r['batch'] == B]
for r in sorted(rows, key=lambda r: int(r['col'])):
    t = r['tech']
    d = recs[('tech', t)]['tags']
    pre = [x[1] for x in (d.get('OrPreReqs') or [])] + [x[1] for x in (d.get('AndPreReqs') or [])]
    req = [k[1] for k, rr in recs.items() if k[0] == 'tech' and any(
        isinstance(x, tuple) and x[1] == t for x in (rr['tags'].get('OrPreReqs') or []) + (rr['tags'].get('AndPreReqs') or []))]
    ped = re.sub(r'\s+', ' ', nm(d.get('Civilopedia', '')))[:900]
    print('== %s %s col %s need %s | pre %s | leads to %s' % (t, r['name'], r['col'], r['need'], ','.join(p[5:] for p in pre),
                                                         ','.join(q[5:] for q in req)))
    print('   has: %s | weak: %s | units: %s' % (r['has'], r['weak'], r['units']))
    print('   ' + ped)
