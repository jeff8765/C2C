# -*- coding: utf-8 -*-
"""READ-ONLY: print every top-level tag in which an MA unit differs from its clone source (-> diff_out.txt)."""
import os, sys
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_ma as G


def flat(e):
    return etree.tostring(e, encoding='unicode').replace('\n', '').replace('\t', '').replace(' ', '')


out = []
for row in G.UNITS:
    new = G.build_unit(row)
    old = G.strip_ns(G.copy.deepcopy(G.UNITS_LIVE[row['clone']]))
    o = {G.ln(c): c for c in old if G.ln(c)}
    n = {G.ln(c): c for c in new if G.ln(c)}
    out.append('== %s (%s) vs %s' % (row['type'], row['name'], row['clone']))
    for tag in list(o) + [t for t in n if t not in o]:
        if tag not in n:
            out.append('  - %s (dropped)' % tag)
        elif tag not in o:
            out.append('  + %s = %s' % (tag, (n[tag].text or '').strip() or flat(n[tag])[:160]))
        elif flat(o[tag]) != flat(n[tag]):
            a = (o[tag].text or '').strip() or flat(o[tag])[:120]
            b = (n[tag].text or '').strip() or flat(n[tag])[:120]
            out.append('  ~ %s: %s -> %s' % (tag, a, b))
open(os.path.join(HERE, 'diff_out.txt'), 'w', encoding='ascii', newline='\n').write('\n'.join(out) + '\n')
print('\n'.join(out))
