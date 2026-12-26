"""Settler-type units (bFound=1) in the live XML: file, tech / building prereqs, cost, upgrades, unit AI, MaxGlobal etc.
Also every unit whose <UnitUpgrades> lists a settler-type unit.   Read only.
"""
import glob
import os
import re
import xml.etree.ElementTree as ET

A = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
files = glob.glob(os.path.join(A, 'XML', '**', '*UnitInfos*.xml'), recursive=True) + \
    glob.glob(os.path.join(A, 'Modules', '**', '*UnitInfos*.xml'), recursive=True)


def strip_ns(x):
    return re.sub(r'\sxmlns(:\w+)?="[^"]*"', '', x, count=5)


def txt(e, tag):
    c = e.find(tag)
    return c.text.strip() if c is not None and c.text else ''


def lst(e, path):
    return [c.text.strip() for c in e.findall(path) if c.text]


units = {}
for f in files:
    if 'zWIP' in f or 'P2K_Multimaps_Test' in f:
        continue
    try:
        root = ET.fromstring(strip_ns(open(f, encoding='utf-8', errors='replace').read()))
    except Exception as ex:
        print('PARSE', f, ex)
        continue
    for u in root.iter('UnitInfo'):
        t = txt(u, 'Type')
        if not t:
            continue
        units.setdefault(t, []).append((os.path.relpath(f, A), u))

found = set()
for t, lstu in units.items():
    for f, u in lstu:
        if txt(u, 'bFound') == '1':
            found.add(t)
for t in sorted(found):
    for f, u in units[t]:
        print('==', t, f)
        for tag in ('PrereqTech', 'iCost', 'iAdvancedStartCost', 'DefaultUnitAI', 'iMaxGlobalInstances',
                    'iMaxPlayerInstances', 'bFound', 'iMoves', 'iCombat', 'ObsoleteTech', 'MaxStartEra', 'bNoBadGoodies',
                    'iBaseFoodChange', 'iPrereqPopulation', 'bFoodProduction', 'iPopCost', 'PrereqBuilding', 'iMinPopulation'):
            v = txt(u, tag)
            if v:
                print('   %s=%s' % (tag, v))
        for p in ('TechTypes/PrereqTech', 'PrereqAndTechs/TechType', 'PrereqOrBuildings/BuildingType',
                  'PrereqAndBuildings/BuildingType', 'UnitUpgrades/UnitType', 'UnitAIs/UnitAI/UnitAIType',
                  'PrereqOrCivics/CivicType', 'PrereqAndCivics/CivicType', 'PrereqBonuses/BonusType', 'PrereqOrBonuses/BonusType',
                  'PrereqBuildingClasses/PrereqBuildingClass/BuildingClassType', 'PrereqAndBonuses/BonusType'):
            v = lst(u, p)
            if v:
                print('   %s=%s' % (p, v))
        # any other prereq-looking children
        for c in u:
            if c.tag.startswith('Prereq') and c.tag not in ('PrereqTech', 'PrereqBuilding') and len(c):
                print('   [%s] %s' % (c.tag, ET.tostring(c, encoding='unicode')[:300].replace('\n', ' ')))
print('\n== upgrade edges INTO settler-type units')
for t, lstu in units.items():
    for f, u in lstu:
        up = lst(u, 'UnitUpgrades/UnitType')
        hit = [x for x in up if x in found]
        if hit:
            print(t, '->', up, f)
