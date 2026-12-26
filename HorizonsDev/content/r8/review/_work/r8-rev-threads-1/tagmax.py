# -*- coding: utf-8 -*-
"""usage: python tagmax.py CLASS LOCOL HICOL KEY [KEY...]
Live buildings of CLASS (REG/NW/WW) on Earth, not special/auto/civic-gated, whose effective cost column is in
[LOCOL, HICOL] and that are not obsolete before HICOL: the top values of each flattened key (e.g. iTradeRouteModifier,
CommerceModifiers.cult, CommerceModifiers.gold, iHappiness, GBExtraCommerce.gold)."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rtl
cls, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
keys = sys.argv[4:]
live = rtl.load_live()['buildings']
for k in keys:
    rows = []
    for x in live:
        if x['cls'] != cls or x['special'] or x['auto'] or 'bRequiresActiveCivics=1' in x['eff']:
            continue
        if x['mapcats'] and 'EARTH' not in x['mapcats']:
            continue
        c = rtl.eff_col(x)
        if c is None or c < lo or c > hi:
            continue
        oc = rtl.col(x['obsolete']) if x['obsolete'] else None
        if oc is not None and oc <= hi:
            continue
        v = x['f'].get(k)
        if v:
            rows.append((v, c, x['type'], x['name']))
    rows.sort(reverse=True)
    print('== %s  (%s c%d-%d, %d with it)' % (k, cls, lo, hi, len(rows)))
    for v, c, t, n in rows[:8]:
        print('   %6s c%-3s %s (%s)' % (v, c, t, n))
