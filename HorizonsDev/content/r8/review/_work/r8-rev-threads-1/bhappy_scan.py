# -*- coding: utf-8 -*-
"""Live wonders (WW / NW) with BuildingHappinessChanges or iGlobalHappiness: which buildings, how much, at which column."""
import os, sys, re
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rtl
live = rtl.load_live()['buildings']
rows = []
for x in live:
    if x['cls'] not in ('WW', 'NW') or x['special'] or x['auto']:
        continue
    parts = [p for p in x['eff'].split('; ') if p.startswith('BuildingHappinessChanges=') or p.startswith('iGlobalHappiness=')]
    if parts:
        rows.append((rtl.eff_col(x) or 0, x['cls'], x['type'], x['name'], ' | '.join(parts)[:300], x['obsolete']))
rows.sort()
for c, cls, t, n, p, o in rows:
    print('c%-4s %s %-40s %-32s obs=%s  %s' % (c, cls, t, n[:32], o or '-', p))
