# -*- coding: utf-8 -*-
# Read-only probe 2 for batch OU: candidate art defines, Earth-only unit gates, launch-site origin, immigrant / settler text.
import io, json, os, re, sys
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
A = os.path.join(MOD, 'Assets')
out = io.open(os.path.join(HZ, 'staging', 'OU', '_work', 'probe2.txt'), 'w', encoding='utf-8')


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


def text(e, name, default=''):
    for c in e:
        if ln(c) == name:
            return (c.text or '').strip()
    return default


def dump(e, indent=0, skip=()):
    kids = [c for c in e if ln(c)]
    if ln(e) in skip:
        return
    if not kids:
        P('  ' * indent + '<%s>%s' % (ln(e), (e.text or '').strip()))
    else:
        P('  ' * indent + '<%s>' % ln(e))
        for c in kids:
            dump(c, indent + 1, skip)


P('== art defines')
artwant = ['ART_DEF_UNIT_SUBMERGED_TOWN_PLATFORM', 'ART_DEF_UNIT_FUSION_CARRIER', 'ART_DEF_UNIT_FUSION_CRUISER',
           'ART_DEF_UNIT_FUSION_BATTLESHIP', 'ART_DEF_UNIT_FUSION_DESTROYER']
for root, dirs, files in os.walk(A):
    for f in files:
        if f.lower().endswith('civ4artdefines_unit.xml'):
            p = os.path.join(root, f)
            for e in entries(p, 'UnitArtInfo'):
                if text(e, 'Type') in artwant:
                    P('--', text(e, 'Type'), '(', os.path.relpath(p, A), ')')
                    dump(e, 1)

P('\n== units (compact)')
unit_files = []
for root, dirs, files in os.walk(A):
    for f in files:
        if f.lower().endswith('civ4unitinfos.xml') and 'Multimaps' not in root:
            unit_files.append(os.path.join(root, f))
earth_buildings = {}
bfiles = []
for root, dirs, files in os.walk(A):
    for f in files:
        if f.lower().endswith('civ4buildinginfos.xml'):
            bfiles.append(os.path.join(root, f))
binfo = {}
for p in sorted(bfiles, key=lambda x: ('Modules' in x, x)):
    for e in entries(p, 'BuildingInfo'):
        t = text(e, 'Type')
        cats = [c.text for c in e.iter() if ln(c) == 'MapCategoryType']
        rec = binfo.get(t)
        force = text(e, 'bForceOverwrite') == '1'
        if rec is None or force:
            binfo[t] = {'cats': cats, 'tech': text(e, 'PrereqTech'), 'obs': text(e, 'ObsoleteTech'), 'cost': text(e, 'iCost'),
                        'file': os.path.basename(p), 'repl': [c.text for c in e.iter() if ln(c) == 'BuildingType' and ln(c.getparent()) == 'ReplacementBuildings'],
                        'auto': text(e, 'bAutoBuild'), 'el': e}
        else:
            if cats:
                rec['cats'] = cats
for t in ('BUILDING_SPACE_STATION', 'BUILDING_COMMERCIAL_SPACEPORT', 'BUILDING_EFFECT_LAUNCH_SITE', 'BUILDING_CISLUNAR_SPACEPORT',
          'BUILDING_DEEP_SPACE_DOCKING_BAY', 'BUILDING_CISLUNAR_FACTORY', 'BUILDING_SPACE_ELEVATOR', 'BUILDING_COMMERCIAL_AIRPORT'):
    r = binfo.get(t)
    P(t, dict((k, v) for k, v in r.items() if k != 'el') if r else None)
P('\n-- who mentions BUILDING_EFFECT_LAUNCH_SITE outside prerequisites')
for t, r in binfo.items():
    for c in r['el'].iter():
        if (c.text or '').strip() == 'BUILDING_EFFECT_LAUNCH_SITE':
            par = ln(c.getparent())
            gp = ln(c.getparent().getparent()) if c.getparent().getparent() is not None else ''
            if par not in ('PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqNotInCityBuildings') and ln(c) != 'Type':
                P('  ', t, ':', gp, '/', par, '/', ln(c), '| cats', r['cats'], '| tech', r['tech'], '| cost', r['cost'])
for root, dirs, files in os.walk(os.path.join(A, 'Python')):
    for f in files:
        if f.endswith('.py'):
            s = io.open(os.path.join(root, f), encoding='latin-1').read()
            if 'EFFECT_LAUNCH_SITE' in s:
                P('   python mention:', f)

P('\n-- units whose gate buildings are all Earth-only or that have MAPCATEGORY_EARTH plus a space category')
seen = set()
for p in unit_files:
    for e in entries(p, 'UnitInfo'):
        t = text(e, 'Type')
        if t in seen:
            continue
        cats = [c.text.replace('MAPCATEGORY_', '') for c in e.iter() if ln(c) == 'MapCategoryType']
        if 'EARTH' in cats and len(cats) > 1 and any(c in cats for c in ('CISLUNAR', 'SOLAR_SYSTEM', 'LUNAR')):
            seen.add(t)
            a = [c.text for c in e.iter() if ln(c) == 'BuildingType' and ln(c.getparent()) == 'PrereqAndBuildings']
            o = [c.text for c in e.iter() if ln(c) == 'BuildingType' and ln(c.getparent()) == 'PrereqOrBuildings']
            P('  ', t, '| cats', ','.join(cats), '| AND', [(b, ','.join(x.replace('MAPCATEGORY_', '') for x in binfo.get(b, {}).get('cats', ['?']))) for b in a],
              '| OR', [(b, ','.join(x.replace('MAPCATEGORY_', '') for x in binfo.get(b, {}).get('cats', ['?']))) for b in o],
              '| tech', text(e, 'PrereqTech'), '| cost', text(e, 'iCost'), '| moves', text(e, 'iMoves'), '| AI', text(e, 'DefaultUnitAI'),
              '| bonus', text(e, 'BonusType'), '| ignTerr', text(e, 'bIgnoreTerrainCost'))

P('\n== selected units in full (without SubCombatTypes)')
for p in unit_files:
    for e in entries(p, 'UnitInfo'):
        if text(e, 'Type') in ('UNIT_SUBMERGED_TOWN_PLATFORM', 'UNIT_SPACE_SHUTTLE', 'UNIT_FUSION_CARRIER', 'UNIT_NANOWORKER'):
            P('--', text(e, 'Type'), '(', os.path.basename(p), ')')
            dump(e, 1, skip=('SubCombatTypes', 'Builds', 'Python'))

P('\n== text')
want = ('TXT_KEY_UNIT_IMMIGRANT_HELP', 'TXT_KEY_UNIT_IMMIGRANT_PEDIA', 'TXT_KEY_UNIT_SETTLER_PEDIA', 'TXT_KEY_UNIT_ONEILLSETTLER_HELP',
        'TXT_KEY_MISSION_PLANET_LAND', 'TXT_KEY_MISSION_PLANET_LAND_HELP', 'TXT_KEY_OUTCOME_UPGRADE_TO_PLANET_SETTLER_MESSAGE',
        'TXT_KEY_OUTCOME_JOIN_CITY_POPULATION_MESSAGE', 'TXT_KEY_OUTCOME_TEMP_POPULATION_BOOST', 'TXT_KEY_TERRAIN_CISLUNAR_SPACE',
        'TXT_KEY_TERRAIN_INNER_SOLAR_SYSTEM', 'TXT_KEY_TERRAIN_OUTER_SOLAR_SYSTEM', 'TXT_KEY_TERRAIN_TRANSNEPTUNIAN_SPACE',
        'TXT_KEY_BUILDING_SPACE_STATION', 'TXT_KEY_BUILDING_COMMERCIAL_SPACEPORT', 'TXT_KEY_BUILDING_CISLUNAR_SPACEPORT',
        'TXT_KEY_BUILDING_DEEP_SPACE_DOCKING_BAY', 'TXT_KEY_TECH_SOLAR_ORDNANCE')
for root, dirs, files in os.walk(os.path.join(A, 'XML', 'GameText')):
    for f in files:
        if f.lower().endswith('.xml'):
            try:
                r = load(os.path.join(root, f))
            except Exception as ex:
                continue
            for t in r.iter():
                if ln(t) == 'TEXT' and text(t, 'Tag') in want:
                    P(text(t, 'Tag'), '=', text(t, 'English')[:600])

P('\n== art catalog probe')
cat = json.load(io.open(os.path.join(HZ, 'tools', 'art_catalog.json'), encoding='utf-8'))
P(type(cat), len(cat))
names = set()
def walk(o):
    if isinstance(o, str):
        names.add(o.lower().replace('\\', '/'))
    elif isinstance(o, dict):
        for k, v in o.items():
            walk(k); walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
walk(cat)
for probe in ('art/units/finalfrontier_starbase/starbase.nif', 'art/units/finalfrontier_starbase/starbase.kfm', 'art/units/finalfrontier_starbase/starbase_fx.nif',
              'art/units/finalfrontier_colonyship/colonyship.nif', 'art/units/finalfrontier_colonyship/colonyship.kfm', 'art/units/finalfrontier_colonyship/colonyship_fx.nif',
              'art/units/seedship/colonyship.nif', 'art/units/seedship/colonyship.kfm', 'art/units/spacecraft_settler/shuttle.nif', 'art/units/gunship/gunship.kfm',
              'art/units/finalfrontier_carrier/carrier.nif', 'art/units/finalfrontier_cruiser/cruiser.nif', 'art/units/finalfrontier_cruiser/cruiser.kfm',
              'art/units/finalfrontier_cruiser/cruiser_fx.nif', 'art/units/finalfrontier_battleship/battleship.nif', 'art/units/finalfrontier_battleship/battleship.kfm',
              'art/units/finalfrontier_battleship/battleship_fx.nif', 'art/interface/buttons/missions/joincity.dds',
              'art/units/01_unitshadows/transportshadow.nif', 'art/units/01_unitshadows/stealthbombershadow.nif', 'art/units/01_unitshadows/battleshipshadow.nif',
              'art/units/01_unitshadows/carriershadow.nif'):
    hit = [n for n in names if n.endswith(probe)]
    P(probe, '->', hit[:2])
out.close()
print('done')
