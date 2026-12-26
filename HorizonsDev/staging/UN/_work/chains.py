# -*- coding: utf-8 -*-
"""Read-only: resolve the full in-city prerequisite chain of each candidate gate building and flag dead links."""
import json, os, re, sys, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, resolve_entities=False, huge_tree=True)).getroot()


B = {}
for rel in R['kinds']['BuildingInfo']['files']:
    root = parse(os.path.join(MOD, rel))
    for e in root.iter():
        if ln(e) == 'BuildingInfo':
            t = None
            for c in e:
                if ln(c) == 'Type':
                    t = (c.text or '').strip()
            d = B.setdefault(t, {})
            for c in e:
                if ln(c) and ln(c) != 'Type':
                    d[ln(c)] = c


def lst(b, name, child=None):
    el = B.get(b, {}).get(name)
    if el is None:
        return []
    return [(x.text or '').strip() for x in el.iter() if ln(x) and len(x) == 0 and (child is None or ln(x) == child) and (x.text or '').strip()]


def tx(b, name):
    el = B.get(b, {}).get(name)
    return (el.text or '').strip() if el is not None else None


def info(b):
    k = R['buildings'].get(b)
    if not k:
        return 'UNKNOWN'
    tk = R['techs'].get(k['tech'] or '', {})
    return 'x%s %s %s' % (tk.get('x', '-'), 'live' if k['live'] else 'DEAD', ','.join(c.replace('MAPCATEGORY_', '')[:5] for c in k['cats']))


def chain(b, depth=0, seen=None):
    seen = seen if seen is not None else set()
    pad = '    ' * depth
    extra = []
    for n in ('Bonus',):
        if tx(b, n):
            extra.append('bonus=' + tx(b, n).replace('BONUS_', ''))
    pb = lst(b, 'PrereqBonuses')
    if pb:
        extra.append('orBonus=' + '|'.join(x.replace('BONUS_', '') for x in pb))
    cc = B.get(b, {}).get('ConstructCondition')
    if cc is not None:
        extra.append('cond=' + ','.join(x.replace('BONUS_', '') for x in lst(b, 'ConstructCondition', 'ID')))
    for n in ('iPrereqPopulation', 'ObsoleteTech', 'bAutoBuild', 'iMaxGlobalInstances', 'iMaxPlayerInstances'):
        if tx(b, n):
            extra.append('%s=%s' % (n, tx(b, n)))
    for n in ('ReplacementBuildings', 'PrereqNotInCityBuildings', 'PrereqOrTerrain', 'PrereqOrFeature', 'PrereqAmountBuildings', 'TechTypes', 'PrereqOrImprovement'):
        v = lst(b, n)
        if v:
            extra.append('%s=%s' % (n, '|'.join(x for x in v if not x.isdigit())))
    print('%s%s [%s] %s' % (pad, b.replace('BUILDING_', ''), info(b), ' '.join(extra)))
    if b in seen:
        return
    seen.add(b)
    for p in lst(b, 'PrereqInCityBuildings', 'BuildingType'):
        chain(p, depth + 1, seen)
    orb = lst(b, 'PrereqOrBuildings', 'BuildingType')
    if orb:
        print('%s  OR:' % pad)
        for p in orb:
            chain(p, depth + 2, seen)


for b in sys.argv[1:]:
    chain('BUILDING_' + b)
    print()
