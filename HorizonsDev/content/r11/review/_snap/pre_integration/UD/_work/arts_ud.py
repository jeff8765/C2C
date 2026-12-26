# -*- coding: utf-8 -*-
"""READ-ONLY: unit art defines whose Type or NIF matches a regex, with fScale, KFM and the live units that show them.
python arts_ud.py <regex> [...]"""
import re, sys
from live_ud import load, ln

U = load('UnitInfo')
A = load('UnitArtInfo')
used = {}
for t, e in U.items():
    for x in e.iter():
        if ln(x) in ('EarlyArtDefineTag', 'MiddleArtDefineTag', 'LateArtDefineTag') and x.text:
            used.setdefault(x.text.strip(), set()).add(t)


def leaf(e, tag):
    for c in e:
        if ln(c) == tag:
            return (c.text or '').strip()
    return ''


for pat in sys.argv[1:]:
    rx = re.compile(pat, re.I)
    print('## ' + pat)
    for t, e in sorted(A.items()):
        nif = leaf(e, 'NIF')
        if rx.search(t) or rx.search(nif):
            u = sorted(used.get(t, []))
            print('%-46s %-58s s=%-5s %s' % (t, nif[-58:], leaf(e, 'fScale'), ','.join(u)[:70] or '-'))
