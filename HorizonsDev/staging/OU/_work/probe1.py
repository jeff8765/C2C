# -*- coding: utf-8 -*-
# Read-only probe for batch OU: terrain facts, unit art defines, name collisions, tag-path counts, tech status.
import io, json, os, re, sys
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
A = os.path.join(MOD, 'Assets')
out = io.open(os.path.join(HZ, 'staging', 'OU', '_work', 'probe1.txt'), 'w', encoding='utf-8')


def P(*a):
    out.write(u' '.join(u'%s' % x for x in a) + u'\n')


def ln(e):
    t = e.tag
    return t.split('}')[-1] if isinstance(t, str) else ''


def load(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()


def entries(path, tag):
    for e in load(path).iter():
        if ln(e) == tag:
            yield e


def child(e, name):
    for c in e:
        if ln(c) == name:
            return c
    return None


def text(e, name, default=''):
    c = child(e, name)
    return (c.text or '').strip() if c is not None else default


def dump(e, indent=0):
    kids = [c for c in e if ln(c)]
    if not kids:
        P('  ' * indent + '<%s>%s' % (ln(e), (e.text or '').strip()))
    else:
        P('  ' * indent + '<%s>' % ln(e))
        for c in kids:
            dump(c, indent + 1)


# 1. terrains
P('== terrains')
want = set(['TERRAIN_CISLUNAR_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM',
            'TERRAIN_TRANSNEPTUNIAN_SPACE', 'TERRAIN_SUN', 'TERRAIN_ORBIT', 'TERRAIN_TITAN', 'TERRAIN_ASTEROID_SURFACE',
            'TERRAIN_MERCURY', 'TERRAIN_LUNAR_MARE'])
for root, dirs, files in os.walk(A):
    for f in files:
        if f.lower().endswith('terraininfos.xml'):
            p = os.path.join(root, f)
            for e in entries(p, 'TerrainInfo'):
                t = text(e, 'Type')
                if t in want:
                    cats = [c.text for c in e.iter() if ln(c) == 'MapCategoryType']
                    P(t, '| file', f, '| cats', cats, '| bFound', text(e, 'bFound', '-'), '| bFoundCoast', text(e, 'bFoundCoast', '-'),
                      '| bFoundFreshWater', text(e, 'bFoundFreshWater', '-'), '| bImpassable', text(e, 'bImpassable', '-'),
                      '| iMovement', text(e, 'iMovement', '-'), '| yields', [c.text for c in e.iter() if ln(c) == 'iYield'])

# 2. unit art defines
P('\n== unit art defines')
artwant = ['ART_DEF_UNIT_SPACECRAFT_SETTLER', 'ART_DEF_UNIT_SEEDSHIP', 'ART_DEF_UNIT_CISLUNAR_WORKER', 'ART_DEF_UNIT_ATTACKSHIP',
           'ART_DEF_UNIT_INTERSTELLAR_BATTLECRUISER', 'ART_DEF_UNIT_FUSION_TRANSPORT', 'ART_DEF_UNIT_SHUTTLE',
           'ART_DEF_UNIT_SPACE_SHUTTLE', 'ART_DEF_UNIT_ORBITAL_SHUTTLE', 'ART_DEF_UNIT_STARSHIP', 'ART_DEF_UNIT_MOTHERSHIP']
seen = {}
allart = {}
for root, dirs, files in os.walk(A):
    for f in files:
        if f.lower().endswith('civ4artdefines_unit.xml'):
            p = os.path.join(root, f)
            for e in entries(p, 'UnitArtInfo'):
                t = text(e, 'Type')
                allart[t] = (text(e, 'NIF'), f)
                if t in artwant:
                    P('--', t, '(', os.path.relpath(p, A), ')')
                    dump(e, 1)
# art defines whose model looks like a spacecraft
P('\n== art defines with space-like model paths')
for t, (nif, f) in sorted(allart.items()):
    low = nif.lower()
    if any(k in low for k in ('finalfrontier', 'seedship', 'space', 'shuttle', 'starship', 'colonyship', 'satellite', 'orbital', 'station', 'rocket', 'lander', 'ufo', 'saucer')):
        P(t, '|', nif, '|', f)

# 3. which units use which art define (space settlers and friends)
P('\n== live units using these art defines')
uses = {}
unit_files = []
for root, dirs, files in os.walk(A):
    for f in files:
        if f.lower().endswith('civ4unitinfos.xml') and 'Multimaps' not in root:
            unit_files.append(os.path.join(root, f))
for p in unit_files:
    for e in entries(p, 'UnitInfo'):
        t = text(e, 'Type')
        for c in e.iter():
            if ln(c) in ('EarlyArtDefineTag', 'LateArtDefineTag', 'MiddleArtDefineTag') and c.text:
                uses.setdefault(c.text.strip(), []).append(t)
for t, (nif, f) in sorted(allart.items()):
    low = nif.lower()
    if any(k in low for k in ('finalfrontier', 'seedship', 'space', 'shuttle', 'starship', 'colonyship', 'satellite', 'orbital', 'station', 'rocket', 'lander')):
        P(t, '->', uses.get(t, [])[:8])

# 4. names, tag paths, techs
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
P('\n== refs keys', sorted(R.keys()))
names = json.load(io.open(os.path.join(HZ, 'tools', 'hz_names.json'), encoding='utf-8'))
for nm in ('habitat seedship', 'colony ark', 'swarm seeder', 'emigrant liner', 'exodus fleet', 'seedship', 'colony ship', 'liner', 'ark'):
    P('name', repr(nm), '->', names.get(nm))
P('\n== tech status')
for t in ('TECH_ORBITAL_MEGASTRUCTURES', 'TECH_COLONY_ARCOLOGY', 'TECH_ASTROENGINEERING', 'TECH_PLANETARY_TRADE', 'TECH_FUSION_SPACECRAFT',
          'TECH_SOLAR_ORDNANCE', 'TECH_ABYSS_COLONIZATION', 'TECH_DEEP_SPACE_COLONIES', 'TECH_SPACE_STATIONS', 'TECH_ADVANCED_ROCKETRY',
          'TECH_COMMERCIAL_SPACEFLIGHT', 'TECH_LUNAR_TRADE', 'TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS'):
    P(t, R['techs'].get(t))
P('\n== types present')
for t in ('MISSION_PLANET_LAND', 'OUTCOME_UPGRADE_TO_PLANET_SETTLER', 'MISSION_JOIN_CITY_POPULATION', 'OUTCOME_JOIN_CITY_POPULATION',
          'UNITAI_SETTLE', 'UNITAI_MERCHANT', 'UNIT_CAPTIVE_CIVILIAN', 'UNITCOMBAT_SETTLER', 'UNITCOMBAT_TRADE',
          'UNITCOMBAT_NUCLEAR_SPACESHIP', 'UNITCOMBAT_SOLAR_SAIL_SPACESHIP', 'UNITCOMBAT_FUSION_SPACESHIP', 'ADAPT_DEFAULT',
          'BUILDING_HZ_BERNAL_SPHERE', 'BUILDING_SPACE_STATION', 'BUILDING_CISLUNAR_SPACEPORT', 'BUILDING_DEEP_SPACE_DOCKING_BAY'):
    P(t, t in R['types'], '| in UnitInfo values:', t in R['kinds']['UnitInfo']['values'])
P('\n== UnitInfo tag-path counts')
paths = R['kinds']['UnitInfo']['paths']
for pth in sorted(paths):
    if pth.startswith('Actions') or pth.startswith('Terrain') or pth in ('bFood', 'Help', 'Capture', 'iHurryCostModifier', 'iAdvancedStartCost',
            'bCanMoveAllTerrain', 'bCanMoveImpassable', 'bNoNonTypeProdMods', 'bNoCapture', 'bRivalTerritory', 'iInstanceCostModifier',
            'iBaseUpkeep', 'iAsset', 'bIgnoreTerrainCost', 'Flavors/Flavor/FlavorType', 'iMaxPlayerInstances') or pth.startswith('TrainCondition') or pth.startswith('PrereqOrBuildings') or pth.startswith('PrereqAndBuildings'):
        P('%5d  %s' % (paths[pth], pth))
P('\n== spaceship unit combats in UnitInfo values')
P(sorted(v for v in R['kinds']['UnitInfo']['values'] if 'SPACESHIP' in v or v.startswith('UNITCOMBAT_HEALS') or v.startswith('UNITCOMBAT_SIZE') or v.startswith('UNITCOMBAT_QUALITY') or v.startswith('UNITCOMBAT_GROUP')))
out.close()
print('done')
