# -*- coding: utf-8 -*-
"""pool.py - rough upper bound of the event-trigger weight pool per tech column (calibration only).

Reads early_core_out.txt (output of staging/EE/_work/early_core.py: core triggers that can fire before the Renaissance)
and sums the iWeight of every trigger whose tech window contains column x.  Building, plot and population conditions are
ignored, so the real pool on a given turn is smaller.  Python-gated triggers are counted separately.
"""
import os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
for l in open(os.path.join(HERE, 'early_core_out.txt'), encoding='utf-8-sig'):
    m = re.match(r'\s*(\d+)-\s*(\d+) (\S+)\s+w=(-?\d+)\s+pga=(\S+) rec=(\S+)\s*(Py)?', l)
    if m:
        rows.append((int(m.group(1)), int(m.group(2)), m.group(3), int(m.group(4)), m.group(5), m.group(6), bool(m.group(7))))
print('triggers parsed: %d' % len(rows))
for x in (5, 10, 15, 20, 25, 30, 35, 40, 45, 49):
    tot = collections.Counter()
    for a, b, t, w, pga, rec, py in rows:
        if w <= 0 or pga in ('0', 'None'):
            continue
        if a <= x < b:
            tot['py' if py else ('rec' if rec == '1' else 'once')] += w
    print('x=%2d  once %5d  recurring %5d  python %5d  total %5d' % (x, tot['once'], tot['rec'], tot['py'], sum(tot.values())))
