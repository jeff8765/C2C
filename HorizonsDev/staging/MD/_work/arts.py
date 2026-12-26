# -*- coding: utf-8 -*-
"""READ-ONLY: list unit art defines whose Type or NIF matches a regex, with fScale and the live units that show them.
python arts.py <regex>"""
import re, sys
from live import load, ln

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


rx = re.compile(sys.argv[1], re.I)
for t, e in sorted(A.items()):
    nif = leaf(e, 'NIF')
    if rx.search(t) or rx.search(nif):
        u = sorted(used.get(t, []))
        print('%-48s %-60s s=%-5s %s' % (t, nif, leaf(e, 'fScale'), ','.join(u)[:90] or '-'))
