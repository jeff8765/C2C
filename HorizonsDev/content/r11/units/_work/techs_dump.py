# -*- coding: utf-8 -*-
"""techs_by_col.txt: live techs per column (col era Type name origin), columns 25+"""
import collections, io, os
from common import T, HERE
by = collections.defaultdict(list)
for t, r in T.items():
    if r['live'] and r['col'] >= 25:
        by[r['col']].append((t, r))
with io.open(os.path.join(HERE, 'techs_by_col.txt'), 'w', encoding='utf-8') as f:
    for c in sorted(by):
        f.write('%d %s: %s\n' % (c, by[c][0][1]['era'].replace('C2C_ERA_', '')[:4],
                                 '; '.join('%s=%s' % (t.replace('TECH_', ''), r['name']) for t, r in sorted(by[c]))))
