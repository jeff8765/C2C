# -*- coding: ascii -*-
"""Whole-system totals: the IG batch per system against FB5's 16 Jovian-system buildings (first 16 entries of FB5)."""
import sys, re, collections
from lxml import etree
S = r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad'
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"


def ln(e):
    return e.tag.rsplit('}', 1)[-1]


def load(path):
    root = etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()
    out = []
    for bi in root.iter():
        if not isinstance(bi.tag, str) or ln(bi) != 'BuildingInfo':
            continue
        d = {}
        for c in bi:
            if len(c):
                d[ln(c)] = [(ln(x), (x.text or '').strip()) for x in c.iter() if x is not c and not len(x)]
            else:
                d[ln(c)] = (c.text or '').strip()
        out.append(d)
    return out


def total(entries):
    t = collections.Counter()
    for d in entries:
        for i, (n, v) in enumerate(d.get('YieldChanges', [])):
            t[('food', 'prod', 'commerce')[i]] += int(v)
        for i, (n, v) in enumerate(d.get('YieldModifiers', [])):
            t[('food%', 'prod%', 'commerce%')[i]] += int(v)
        for i, (n, v) in enumerate(d.get('CommerceChanges', [])):
            t[('gold', 'research', 'culture', 'espionage')[i]] += int(v)
        for i, (n, v) in enumerate(d.get('CommerceModifiers', [])):
            t[('gold%', 'research%', 'culture%', 'espionage%')[i]] += int(v)
        for k in ('iHealth', 'iHappiness', 'iDefense', 'iTradeRoutes', 'iMaintenanceModifier', 'iTradeRouteModifier', 'iGlobalHealth', 'iGlobalHappiness', 'iGlobalTradeRoutes'):
            if k in d:
                t[k] += int(d[k])
        t['cost'] += int(d['iCost'])
        t['n'] += 1
    return t


fb5 = load(MOD + r'\Assets\Modules\FutureBuildings\FutureBuildings5_CIV4BuildingInfos.xml')[:16]
mine = load(S + r'\staging\IG\Modules\Horizons\Horizons_IG_CIV4BuildingInfos.xml')


def terr(d):
    return [v for n, v in d['PrereqOrTerrain'] if n == 'TerrainType'][0]


sets = [('FB5 Jovian system (16 regular)', fb5),
        ('IG Uranus system, 10 regular', [d for d in mine if terr(d) in ('TERRAIN_URANUS', 'TERRAIN_UMBRIEL') and 'iMaxGlobalInstances' not in d and 'iMaxPlayerInstances' not in d]),
        ('IG Uranus system, all 12', [d for d in mine if terr(d) in ('TERRAIN_URANUS', 'TERRAIN_UMBRIEL')]),
        ('IG Neptune system, 10 regular', [d for d in mine if terr(d) in ('TERRAIN_NEPTUNE', 'TERRAIN_TRITON') and 'iMaxGlobalInstances' not in d and 'iMaxPlayerInstances' not in d]),
        ('IG Neptune system, all 12', [d for d in mine if terr(d) in ('TERRAIN_NEPTUNE', 'TERRAIN_TRITON')])]
keys = ['n', 'cost', 'food', 'prod', 'prod%', 'gold', 'gold%', 'research', 'research%', 'culture', 'culture%', 'espionage', 'iHealth', 'iHappiness', 'iDefense', 'iTradeRoutes', 'iTradeRouteModifier', 'iMaintenanceModifier', 'iGlobalHealth', 'iGlobalHappiness', 'iGlobalTradeRoutes']
print('%-32s' % '' + ' '.join('%9s' % k.replace('iMaintenanceModifier', 'maint%').replace('iTradeRouteModifier', 'route%').replace('iTradeRoutes', 'routes').replace('iGlobal', 'g').replace('iH', 'h').replace('iDefense', 'defence')[:9] for k in keys))
for name, es in sets:
    t = total(es)
    print('%-32s' % name + ' '.join('%9d' % t[k] for k in keys))
