# -*- coding: utf-8 -*-
"""usage: python bonus_check.py BATCH
Every bonus a staged building names (Bonus, PrereqBonuses, ExtraFreeBonuses, bonus-conditional tags): its trade
technology (TechCityTrade) and that technology's cost column against the building's column."""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rtl

b = sys.argv[1]
d = rtl.load_live()
bon = d['bonuses']
staged, texts = rtl.load_batch(b)
for r in staged:
    c = rtl.eff_col(r)
    names = []
    for k in ('bonus', 'prereqbonuses', 'freebonus', 'condbonus'):
        v = r.get(k) or []
        if isinstance(v, dict):
            v = list(v.keys())
        for x in v:
            if isinstance(x, (list, tuple)):
                x = x[0]
            names.append((k, x))
    for k, x in names:
        t = x if x.startswith('BONUS_') else 'BONUS_' + x
        rec = bon.get(t)
        if rec is None:
            print('%-40s %-14s %-28s NOT IN LIVE CACHE' % (r['type'], k, t))
            continue
        tr = rec.get('trade') or ''
        tc = rtl.col(tr) if tr else None
        flag = ''
        if tc is not None and c is not None and tc > c:
            flag = '  <-- trade tech LATER than building (c%s > c%s)' % (tc, c)
        print('%-40s %-14s %-28s trade %s c%s (bldg c%s)%s' % (r['type'], k, t, tr or '-', tc, c, flag))
