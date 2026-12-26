# -*- coding: utf-8 -*-
"""Print, for every UM unit, each top-level tag that differs from its clone (the staged XML against the live clone),
plus its gates.  Writes diff_out.txt beside this file.  python diff_um.py"""
import copy, os, sys
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C

PLAN = {r['type']: r for r in C.plan_rows('UM')}
staged = etree.parse(os.path.join(C.UM, 'Modules', 'Horizons', 'Horizons_UM_CIV4UnitInfos.xml'),
                     etree.XMLParser(remove_comments=True)).getroot()


def flat(el):
    if el is None:
        return None
    kids = [c for c in el if C.ln(c)]
    if not kids:
        return '%s=%s' % (C.ln(el), (el.text or '').strip())
    return '%s[%s]' % (C.ln(el), ' '.join(flat(c) for c in kids))


out = []
count = {}
for u in staged.iter():
    if C.ln(u) != 'UnitInfo':
        continue
    t = C.child(u, 'Type').text.strip()
    row = PLAN[t]
    src = C.strip_ns(copy.deepcopy(C.LIVE[row['clone']]))
    out.append('=== %s  (clone %s, art %s)' % (t, row['clone'], row['art_donor']))
    tags = []
    for c in list(src) + list(u):
        n = C.ln(c)
        if n and n not in tags:
            tags.append(n)
    for n in tags:
        a, b = flat(C.child(src, n)), flat(C.child(u, n))
        if a != b:
            count[n] = count.get(n, 0) + 1
            out.append('  %-22s %s\n  %-22s -> %s' % (n, (a or '-')[:300], '', (b or '-')[:300]))
    for n in ('BonusType', 'PrereqBonuses', 'PrereqAndBuildings', 'PrereqOrBuildings', 'TrainCondition'):
        if C.child(u, n) is not None:
            out.append('  gate %-17s %s' % (n, flat(C.child(u, n))[:240]))
out.append('')
out.append('tags changed (units): ' + ', '.join('%s %d' % kv for kv in sorted(count.items(), key=lambda kv: -kv[1])))
open(os.path.join(HERE, 'diff_out.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(out[-1])
