# -*- coding: utf-8 -*-
"""usage: python peers.py BATCH [window=2] [maxn=14] [filter-substring]
For every staged building of BATCH: its effects/requirements, house cost, and the live buildings of the same class
(Earth, not special, not auto) whose PrereqTech cost column is within +-window, sorted by column distance."""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rtl

b = sys.argv[1]
win = int(sys.argv[2]) if len(sys.argv) > 2 else 2
maxn = int(sys.argv[3]) if len(sys.argv) > 3 else 14
filt = sys.argv[4].upper() if len(sys.argv) > 4 else ''
live = rtl.load_live()['buildings']
staged, texts = rtl.load_batch(b)
for r in staged:
    if filt and filt not in r['type']:
        continue
    c = rtl.eff_col(r)
    hc = rtl.L.house_cost(c, r['cls']) if c is not None else None
    print('=' * 110)
    print('%s | %s | %s | %s col %s (%s) | cost %s house %s | obs %s' % (r['type'], r['name'], r['cls'], r['tech'], c,
          rtl.TECH_ERA.get(r['tech']), r['cost'], hc, r['obsolete'] or '-'))
    print('   EFF: ' + r['eff'])
    print('   REQ: ' + r['req'])
    if c is None:
        continue
    cands = []
    for x in live:
        if x['cls'] != r['cls'] or x['special'] or x['auto']:
            continue
        if x['mapcats'] and 'EARTH' not in x['mapcats'] and r['mapcats'] and 'EARTH' in r['mapcats']:
            continue
        xc = rtl.eff_col(x)
        if xc is None or abs(xc - c) > win:
            continue
        if not x['eff'] or not x['cost'] or x['type'].startswith(('BUILDING_CRIME', 'BUILDING_EFFECT', 'BUILDING_BELIEF')):
            continue
        if 'bRequiresActiveCivics=1' in x['eff'] or x['obsolete'] and rtl.col(x['obsolete']) is not None and rtl.col(x['obsolete']) <= c:
            continue
        cands.append((abs(xc - c), xc, x))
    cands.sort(key=lambda t: (t[0], t[2]['type']))
    for d, xc, x in cands[:maxn]:
        print('   - %s | %s | c%s | %s | obs %s' % (x['type'], x['name'], xc, x['cost'], x['obsolete'] or '-'))
        e = x['eff']
        for k in ('ReplacementBuildings=', 'ObsoletesToBuilding='):
            e = '; '.join(p for p in e.split('; ') if not p.startswith(k))
        print('       ' + e[:260])
