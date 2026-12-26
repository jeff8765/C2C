# -*- coding: utf-8 -*-
"""binfo.py TYPE [TYPE...] - key facts of live core buildings: tech, obsolete, replacements, replaced-by, cost, yields, prereqs."""
import os, re, sys, json
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
R = json.load(open(os.path.join(HERE, '..', '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
T = R['techs']
FILES = ['Regular_CIV4BuildingInfos.xml', 'NationalWonders_CIV4BuildingInfos.xml', 'SpecialBuildings_CIV4BuildingInfos.xml']


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def flat(el):
    kids = [c for c in el if ln(c)]
    if not kids:
        return (el.text or '').strip()
    return '{' + ' '.join('%s=%s' % (ln(c), flat(c)) for c in kids) + '}'


cache = os.path.join(HERE, 'core_buildings.json')
if not os.path.exists(cache):
    D = {}
    for f in FILES:
        root = etree.parse(os.path.join(MOD, 'Assets', 'XML', 'Buildings', f), etree.XMLParser(remove_comments=True)).getroot()
        for el in root.iter():
            if ln(el) != 'BuildingInfo':
                continue
            d = {}
            for c in el:
                if ln(c):
                    d[ln(c)] = flat(c)
            if 'Type' in d:
                D[d['Type']] = d
    json.dump(D, open(cache, 'w'), indent=0)
D = json.load(open(cache))
# replaced-by index
repl = {}
for b, d in D.items():
    for r in re.findall(r'BuildingType=(BUILDING_\w+)', d.get('ReplacementBuildings', '')):
        pass
for b, d in D.items():
    rb = re.findall(r'(BUILDING_\w+)', d.get('ReplacementBuildings', ''))
    repl[b] = rb


def tx(t):
    return '%s(x%s)' % (t, T[t]['x'] if t in T else '?')


KEYS = ['PrereqTech', 'ObsoleteTech', 'iCost', 'YieldChanges', 'CommerceChanges', 'iHappiness', 'iHealth', 'PrereqBonuses', 'PrereqOrBuildings',
        'PrereqInCityBuildings', 'bPrereqPower', 'iMinPopulation', 'bRiver', 'bWater', 'iMinAreaSize', 'MapCategoryTypes', 'PrereqAndBuildings', 'TechAndPrereqs',
        'SpecialistCounts', 'FreeSpecialistCounts', 'iSpecialBuildingType', 'BuildingClassType', 'bAutoBuild', 'PrereqOrBonuses', 'PrereqOrTerrain', 'iMaxGlobalInstances']
for b in sys.argv[1:]:
    d = D.get(b)
    if not d:
        print(b, 'NOT IN CORE FILES')
        continue
    print('== %s  [%s]' % (b, R['buildings'].get(b, {}).get('name')))
    for k in KEYS:
        if k in d and d[k] not in ('', '0', 'NONE'):
            v = d[k]
            if k in ('PrereqTech', 'ObsoleteTech'):
                v = tx(v)
            print('   %s: %s' % (k, v[:300]))
    if repl.get(b):
        print('   ReplacementBuildings:', ', '.join(r + ('(x%s)' % T[D[r]['PrereqTech']]['x'] if r in D and D[r].get('PrereqTech') in T else '') for r in repl[b]))
