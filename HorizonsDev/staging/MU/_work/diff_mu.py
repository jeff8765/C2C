# -*- coding: utf-8 -*-
"""Print, for every MU unit, each top-level tag that differs from its clone source, plus its gates.
Writes diff_out.txt beside this file.  python diff_mu.py"""
import os, sys
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_mu as G


def flat(el):
    if el is None:
        return None
    kids = [c for c in el if G.ln(c)]
    if not kids:
        return '%s=%s' % (G.ln(el), (el.text or '').strip())
    return '%s[%s]' % (G.ln(el), ' '.join(flat(c) for c in kids))


out = []
for row, u, art_t in G.SPECS:
    src = G.strip_ns(__import__('copy').deepcopy(G.UNITS_LIVE[row['src']]))
    out.append('=== UNIT_HZ_%s  (%s, clone of %s)' % (row['key'], row['civ'], row['src']))
    tags = []
    for c in list(src) + list(u):
        n = G.ln(c)
        if n and n not in tags:
            tags.append(n)
    for n in tags:
        a, b = flat(G.child(src, n)), flat(G.child(u, n))
        if a != b:
            if n in ('SubCombatTypes',):
                continue
            out.append('  %-22s %s\n  %-22s -> %s' % (n, (a or '-')[:400], '', (b or '-')[:400]))
    for n in ('PrereqAndBuildings', 'PrereqOrBuildings', 'PrereqBonuses'):
        if G.child(u, n) is not None:
            out.append('  gate %-17s %s' % (n, flat(G.child(u, n))[:300]))
open(os.path.join(HERE, 'diff_out.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
