# -*- coding: utf-8 -*-
"""Round 9: are the new buildings worth their cost? Staged round-9 buildings against the live late buildings an
orbital city can build, per era and class: cost, flat output, output per 1,000 hammers, and build times.

    python worth_r9.py
"""
import collections
import glob
import io
import os
import re
import statistics

from lxml import etree

import orbmodel_r9 as O

M = O.M
HZ = O.HZ
CK = ['gold', 'research', 'culture', 'espionage']
ERAS = ['Nanotech', 'Transhuman', 'Stellar']
ERA_OF = {'C2C_ERA_NANOTECH': 'Nanotech', 'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar'}


def ints(e, leaf):
    out = []
    if e is None:
        return out
    for c in e:
        if isinstance(c.tag, str) and M.ln(c) == leaf:
            try:
                out.append(int((c.text or '0').strip() or 0))
            except ValueError:
                out.append(0)
    return out


def facts(tags):
    """tags: local name -> element"""
    def num(t):
        e = tags.get(t)
        try:
            return int((e.text or '0').strip() or 0) if e is not None else 0
        except ValueError:
            return 0
    com = ints(tags.get('CommerceChanges'), 'iCommerce') + [0, 0, 0, 0]
    yld = ints(tags.get('YieldChanges'), 'iYield') + [0, 0, 0]
    cm = ints(tags.get('CommerceModifiers'), 'iCommerce')
    ym = ints(tags.get('YieldModifiers'), 'iYield')
    cpp = ints(tags.get('CommercePerPopChanges'), 'iCommerce')
    ypp = ints(tags.get('YieldPerPopChanges'), 'iYield')
    return dict(cost=num('iCost'), commerce=sum(com[:4]), research=com[1], gold=com[0], culture=com[2],
                production=yld[1], food=yld[0], ycom=yld[2], happy=num('iHappiness'), health=num('iHealth'),
                pct=sum(abs(x) for x in cm) + sum(abs(x) for x in ym), perpop=sum(cpp) + sum(ypp),
                slots=0)


def flat(f):
    """one number for 'flat output': commerce + production x 1.5 + food (hammers and food count more than commerce,
    as the worker AI weighs them 8 : 6)"""
    return f['commerce'] + f['ycom'] + 1.5 * f['production'] + 1.5 * f['food']


rows = []      # (group, era, cls, facts)
# live
for t in O.live:
    i = O.info[t]
    if i['era'] < 0 or O.eras[i['era']] not in ERA_OF:
        continue
    if not (t in O.can['cislunar'] or t in O.can['deep_open']):
        continue
    f = facts(i['r'].tags)
    src = i['src']
    grp = {'FutureBuildings': 'live FutureBuildings', 'other modules': 'live Pepper2000 etc.', 'core': 'live core'}.get(src, 'live Horizons r1-8')
    rows.append((grp, ERA_OF[O.eras[i['era']]], i['cls'], f, t))
# staged
tech_era = dict((t, ERA_OF.get(v['era'])) for t, v in O.techs.items())
for p in glob.glob(os.path.join(HZ, 'staging', 'B?', 'Modules', 'Horizons', 'Horizons_B?_CIV4BuildingInfos.xml')):
    root = etree.parse(p, etree.XMLParser(remove_comments=True)).getroot()
    for b in root.iter():
        if M.ln(b) != 'BuildingInfo':
            continue
        tags = collections.OrderedDict()
        for c in b:
            n = M.ln(c)
            if n and n not in tags:
                tags[n] = c
        era = tech_era.get((tags['PrereqTech'].text or '').strip())
        cls = 'WW' if (tags.get('iMaxGlobalInstances') is not None and tags['iMaxGlobalInstances'].text.strip() == '1') else (
            'NW' if (tags.get('iMaxPlayerInstances') is not None and tags['iMaxPlayerInstances'].text.strip() == '1') else 'REG')
        rows.append(('ROUND 9', era, cls, facts(tags), tags['Type'].text.strip()))

GROUPS = ['ROUND 9', 'live Horizons r1-8', 'live FutureBuildings', 'live Pepper2000 etc.']


def med(xs):
    return statistics.median(xs) if xs else 0


print('Per class and era: n | median cost | median flat output | median output per 1,000 hammers | share with a percent modifier | share with a per-citizen effect')
for cls in ('REG', 'NW', 'WW'):
    print('\n== %s' % {'REG': 'ordinary buildings', 'NW': 'National Wonders', 'WW': 'World Wonders'}[cls])
    for era in ERAS:
        for g in GROUPS:
            sel = [f for (gg, e, c, f, t) in rows if gg == g and e == era and c == cls and f['cost'] > 0]
            if not sel:
                continue
            print('%-11s %-22s n=%3d  cost %6d  flat %5.0f  per1000 %5.1f  pct %3.0f%%  perpop %3.0f%%  happy+health %3.1f' % (
                era, g, len(sel), med([f['cost'] for f in sel]), med([flat(f) for f in sel]),
                med([1000.0 * flat(f) / f['cost'] for f in sel]),
                100.0 * sum(1 for f in sel if f['pct']) / len(sel), 100.0 * sum(1 for f in sel if f['perpop']) / len(sel),
                statistics.mean([f['happy'] + f['health'] for f in sel])))

# spread inside round 9: weakest and strongest per 1,000 hammers
print('\n== round 9 ordinary buildings: spread of flat output per 1,000 hammers')
for era in ERAS:
    sel = sorted([(1000.0 * flat(f) / f['cost'], t, f) for (g, e, c, f, t) in rows if g == 'ROUND 9' and e == era and c == 'REG'])
    v = [x[0] for x in sel]
    q = statistics.quantiles(v, n=4)
    print('%-11s n=%d  min %.1f  q1 %.1f  median %.1f  q3 %.1f  max %.1f   zero-flat buildings: %d' % (
        era, len(v), v[0], q[0], q[1], q[2], v[-1], sum(1 for x in v if x == 0)))
    print('     lowest: ' + '; '.join('%s %.1f' % (t.replace('BUILDING_HZ_', ''), x) for x, t, f in sel[:4]))
    print('     highest: ' + '; '.join('%s %.1f' % (t.replace('BUILDING_HZ_', ''), x) for x, t, f in sel[-3:]))

# the bill
print('\n== the bill for one cislunar city (hammers, XML cost; a city holds every ordinary building, wonders are shared)')
for g in ('ROUND 9', 'live'):
    for era in ERAS:
        if g == 'ROUND 9':
            sel = [f for (gg, e, c, f, t) in rows if gg == g and e == era and c == 'REG']
        else:
            sel = [f for (gg, e, c, f, t) in rows if gg != 'ROUND 9' and e == era and c == 'REG' and t in O.can['cislunar']]
        print('%-8s %-11s ordinary n=%3d  total cost %9d' % (g, era, len(sel), sum(f['cost'] for f in sel)))

# game speeds
sp = os.path.join(O.M.XML, 'GameInfo', 'CIV4GameSpeedInfo.xml')
root = etree.parse(sp, etree.XMLParser(remove_comments=True)).getroot()
print('\n== game speeds (construct percent)')
for g in root.iter():
    if M.ln(g) == 'GameSpeedInfo':
        d = dict((M.ln(c), (c.text or '').strip()) for c in g if isinstance(c.tag, str))
        print('  ', d.get('Type'), 'construct', d.get('iConstructPercent'), 'hammer', d.get('iHammerCostPercent'), 'research', d.get('iResearchPercent'))
