# -*- coding: utf-8 -*-
"""Read-only helper: list live buildings of a class near a tech column from the dump of dump_live.py.

    python near.py <dump.tsv> <col> <span> <REG|NW|WW> [substring filter of type/name/effects]
"""
import io, sys
rows = [l.split('\t') for l in io.open(sys.argv[1], encoding='utf-8').read().splitlines()]
col, span, cls = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
flt = sys.argv[5].upper() if len(sys.argv) > 5 else ''
for r in rows:
    if len(r) < 7 or not r[3]:
        continue
    if abs(int(r[3]) - col) <= span and r[4] == cls and 'EARTH' in r[6]:
        if flt and flt not in (r[0] + r[1] + r[6]).upper():
            continue
        if any(x in r[0] for x in ('_SHRINE', 'CATHEDRAL', 'MONASTERY', 'TEMPLE', 'EFFECT_', 'TRADITION', 'HERO_', 'CULTURE_')):
            continue
        print('%s | %s | %s %s | %s\n    %s' % (r[0], r[1], r[2], r[3], r[5], r[6][:700]))
