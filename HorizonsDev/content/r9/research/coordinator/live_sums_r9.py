# -*- coding: utf-8 -*-
"""Round 9: what do the LIVE late buildings of an orbital city / an Earth city add, summed (flat and percent)?
The yardstick for the round budget: the new buildings together should add no more than the live ones do.

    python live_sums_r9.py
"""
import collections

import orbmodel_r9 as O

M = O.M
LATE = [O.eras.index(e) for e in ('C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN', 'C2C_ERA_GALACTIC')]
CK = ['gold', 'research', 'culture', 'espionage']
YK = ['food', 'production', 'commerce']


def vals(r, tag, leaf):
    e = r.tags.get(tag)
    if e is None:
        return []
    out = []
    for c in e:
        if isinstance(c.tag, str) and M.ln(c) == leaf:
            try:
                out.append(int((c.text or '0').strip() or 0))
            except ValueError:
                out.append(0)
    return out


def sums(city, classes):
    s = collections.Counter()
    n = 0
    for t in O.live:
        i = O.info[t]
        if i['era'] not in LATE or t not in O.can[city] or i['cls'] not in classes:
            continue
        n += 1
        r = i['r']
        for k, v in zip(CK, vals(r, 'CommerceChanges', 'iCommerce')):
            s[k] += v
        for k, v in zip(YK, vals(r, 'YieldChanges', 'iYield')):
            s[k] += v
        for k, v in zip(CK, vals(r, 'CommerceModifiers', 'iCommerce')):
            s[k + ' percent'] += v
        for k, v in zip(YK, vals(r, 'YieldModifiers', 'iYield')):
            s[k + ' percent'] += v
        for k, v in zip(CK, vals(r, 'CommercePerPopChanges', 'iCommerce')):
            s[k + ' per citizen x100'] += v
        for k, v in zip(YK, vals(r, 'YieldPerPopChanges', 'iYield')):
            s[k + ' per citizen x100'] += v
        for tag, k in (('iHappiness', 'happiness'), ('iHealth', 'health'), ('iDefense', 'defense')):
            try:
                s[k] += int(O.T(r, tag, '0') or 0)
            except ValueError:
                pass
    return n, s


for city in ('cislunar', 'deep_open', 'earth'):
    for classes, label in ((('REG', 'NW', 'WW'), 'all classes'), (('REG',), 'ordinary only')):
        n, s = sums(city, classes)
        print('%s, Nanotech-Stellar, %s: %d buildings' % (city, label, n))
        print('   ' + ', '.join('%s %+d' % (k, s[k]) for k in sorted(s) if s[k]))
