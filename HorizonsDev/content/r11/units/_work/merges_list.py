# -*- coding: utf-8 -*-
"""merges.txt: per batch, the live units that get a merge entry (new UnitUpgrades target), compact."""
import collections, io, os
from common import U, HERE
from plan_rows import ROWS, MERGE_ONLY
by = collections.defaultdict(list)
n = 0
for r in ROWS:
    for s in r[8].split():
        if s in U:
            by[r[0]].append('%s>%s' % (s.replace('UNIT_', ''), r[1]))
            n += 1
for b, s, t, w in MERGE_ONLY:
    by[b].append('%s>%s(live)' % (s.replace('UNIT_', ''), t.replace('UNIT_', '')))
    n += 1
with io.open(os.path.join(HERE, 'merges.txt'), 'w', encoding='utf-8') as f:
    for b in ('UB', 'UC', 'UD', 'UE', 'UR', 'UM'):
        f.write('%s (%d): %s\n' % (b, len(by[b]), ', '.join(by[b])))
print(n)
print(open(os.path.join(HERE, 'merges.txt')).read())
