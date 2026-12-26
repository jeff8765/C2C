# -*- coding: utf-8 -*-
"""bsheet.py - write building_sheet.txt: one compact line per live building in the P2K and FutureBuildings
module files (plus any Type given on the command line from core files), with gates and yields."""
import os, re, sys, glob
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HERE = os.path.dirname(os.path.abspath(__file__))
FILES = [os.path.join(MOD, 'Assets', 'Modules', 'Pepper2000', 'P2K_CIV4BuildingInfos.xml')]
FILES += sorted(glob.glob(os.path.join(MOD, 'Assets', 'Modules', 'FutureBuildings', 'FutureBuildings*_CIV4BuildingInfos.xml')))


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def t(el, name):
    for c in el:
        if ln(c) == name:
            return (c.text or '').strip()
    return None


def child(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def leaves(el, name, leaf):
    c = child(el, name)
    if c is None:
        return []
    return [(x.text or '').strip() for x in c.iter() if ln(x) == leaf]


def ints(el, name, leaf):
    return [int(v) for v in leaves(el, name, leaf) if re.match(r'^-?\d+$', v)]


out = open(os.path.join(HERE, 'building_sheet.txt'), 'w', encoding='utf-8')
n = 0
for f in FILES:
    root = etree.parse(f, etree.XMLParser(remove_comments=True)).getroot()
    for b in root.iter():
        if ln(b) != 'BuildingInfo':
            continue
        typ = t(b, 'Type')
        cats = [c.replace('MAPCATEGORY_', '') for c in leaves(b, 'MapCategoryTypes', 'MapCategoryType')]
        parts = [typ, 'tech=%s' % (t(b, 'PrereqTech') or '-'), 'cost=%s' % (t(b, 'iCost') or '-'), 'cats=%s' % ','.join(cats)]
        for flag in ('iMaxGlobalInstances', 'iMaxPlayerInstances', 'bAutoBuild', 'iPrereqPopulation', 'iHappiness', 'iHealth', 'bPower',
                     'iTradeRoutes', 'ObsoleteTech', 'FreeBonus', 'Bonus', 'VictoryPrereq'):
            v = t(b, flag)
            if v not in (None, '', '0', 'NONE'):
                parts.append('%s=%s' % (flag, v))
        terr = leaves(b, 'PrereqOrTerrain', 'TerrainType') + ['AND:' + x for x in leaves(b, 'PrereqAndTerrain', 'TerrainType')]
        if terr:
            parts.append('terrain=%s' % ','.join(x.replace('TERRAIN_', '') for x in terr))
        for blk, leaf, lab in (('PrereqInCityBuildings', 'BuildingType', 'needs'), ('PrereqOrBuildings', 'BuildingType', 'needsOR'),
                               ('PrereqAmountBuildings', 'BuildingType', 'needsN'), ('PrereqBonuses', 'BonusType', 'bonusOR'),
                               ('ExtraFreeBonuses', 'FreeBonus', 'gives'), ('ReplacementBuildings', 'BuildingType', 'replacedBy'),
                               ('PrereqNotInCityBuildings', 'BuildingType', 'not')):
            v = leaves(b, blk, leaf)
            if v:
                parts.append('%s=%s' % (lab, ','.join(x.replace('BUILDING_', '') for x in v)))
        y = ints(b, 'YieldChanges', 'iYield')
        if any(y):
            parts.append('F/P/C=%s' % '/'.join(map(str, y)))
        c = ints(b, 'CommerceChanges', 'iCommerce')
        if any(c):
            parts.append('G/R/Cu/E=%s' % '/'.join(map(str, c)))
        ym = ints(b, 'YieldModifiers', 'iYield')
        if any(ym):
            parts.append('ymod=%s' % '/'.join(map(str, ym)))
        cm = ints(b, 'CommerceModifiers', 'iCommerce')
        if any(cm):
            parts.append('cmod=%s' % '/'.join(map(str, cm)))
        parts.append('[%s]' % os.path.basename(f).replace('_CIV4BuildingInfos.xml', ''))
        out.write(' | '.join(parts) + '\n')
        n += 1
out.close()
print('buildings', n)
