# -*- coding: utf-8 -*-
"""Read-only dump #2 for batch UN: art catalog, art-define schema, live art defines, gate buildings, late techs."""
import json, os, re, sys, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
ART = json.load(open(os.path.join(S, 'tools', 'art_catalog.json'), encoding='utf-8'))
out = open(os.path.join(HERE, 'dump2.txt'), 'w', encoding='utf-8')


def P(*a):
    out.write(' '.join(str(x) for x in a) + '\n')


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, resolve_entities=False, huge_tree=True)).getroot()


def kt(el, name, d=None):
    for c in el:
        if ln(c) == name:
            return (c.text or '').strip()
    return d


def dump_el(el):
    return etree.tostring(el, encoding='unicode').strip()


# ------------------------------------------------------------ art catalog
P('==== art catalog: sample value types ====')
for i, (k, v) in enumerate(ART.items()):
    if i > 4:
        break
    P(repr(k), '=>', repr(v)[:200])
P('entries:', len(ART))
P('\n==== art catalog: finalfrontier unit files ====')
ff = sorted(k for k in ART if 'finalfrontier' in k and k.startswith('art/units/'))
for k in ff:
    P('  ', k, '=>', ART[k] if not isinstance(ART[k], dict) else json.dumps(ART[k]))
P('\n==== art catalog: other candidate dirs ====')
for pat in ('art/units/spacecraft_settler/', 'art/units/scifi/medevacdropship/', 'art/units/gunship/', 'art/units/dreadnought/', 'art/units/seedship/',
            'art/units/01_unitshadows/', 'art/units/nanite_repair_cloud/', 'art/units/scifi/nanite_spy/', 'art/units/lunar_rover/',
            'art/units/scifi/autom_infantry', 'art/units/stealthbomber/', 'art/units/scifi/'):
    ks = sorted(k for k in ART if k.startswith(pat))
    P('--', pat, len(ks))
    if len(ks) <= 60:
        for k in ks:
            P('    ', k)
    else:
        dirs = sorted(set(k.rsplit('/', 1)[0] for k in ks))
        for d in dirs:
            P('    [dir]', d)

# ------------------------------------------------------------ XSD
P('\n==== Caveman2Cosmos.xsd: UnitArtInfo ====')
xsd = open(os.path.join(MOD, 'Assets', 'XML', 'Schema', 'Caveman2Cosmos.xsd'), encoding='utf-8', errors='replace').read()
i = xsd.find('name="UnitArtInfo"')
P(xsd[max(0, i - 200): i + 5000])
for nm in ('ShadowDef', 'TrailDefinition', 'AudioRunSounds'):
    j = xsd.find('name="%s"' % nm)
    P('\n-- %s --' % nm)
    P(xsd[max(0, j - 100): j + 1200])

# ------------------------------------------------------------ live unit art defines
P('\n==== live UnitArtInfos using FinalFrontier or other space models ====')
afiles = R['kinds']['UnitArtInfo']['files']
P('art files:', afiles)
arts = collections.OrderedDict()
for rel in afiles:
    root = parse(os.path.join(MOD, rel))
    for e in root.iter():
        if ln(e) == 'UnitArtInfo':
            arts[kt(e, 'Type')] = (rel, e)
seen_nif = collections.defaultdict(list)
for t, (rel, e) in arts.items():
    nif = (kt(e, 'NIF') or '')
    seen_nif[nif.lower()].append(t)
P('\n-- distinct FinalFrontier NIFs used by live art defines --')
for nif, ts in sorted(seen_nif.items()):
    if 'finalfrontier' in nif:
        P('  %-70s x%d  e.g. %s' % (nif, len(ts), ', '.join(ts[:6])))
WANT = ['ART_DEF_UNIT_AUTOM_INFANTRY', 'ART_DEF_UNIT_SPACECRAFT_SETTLER', 'ART_DEF_UNIT_NANOWORKER', 'ART_DEF_UNIT_SEEDSHIP', 'ART_DEF_UNIT_FREIGHT',
        'ART_DEF_UNIT_FOOD_FREIGHT', 'ART_DEF_UNIT_ATTACKSHIP', 'ART_DEF_UNIT_MEDEVAC_DROPSHIP', 'ART_DEF_UNIT_DROPSHIP', 'ART_DEF_UNIT_ORBITAL_FIGHTER',
        'ART_DEF_UNIT_ORBITAL_BOMBER', 'ART_DEF_UNIT_CAPTURED_ASTEROID', 'ART_DEF_UNIT_SATELLITE']
for t in WANT:
    if t in arts:
        P('\n--', t, '(', arts[t][0], ')')
        P(dump_el(arts[t][1]))
    else:
        P('\n--', t, 'NOT FOUND')
P('\n-- one full example per distinct FinalFrontier NIF --')
for nif, ts in sorted(seen_nif.items()):
    if 'finalfrontier' in nif:
        t = ts[0]
        P('\n--', t, '(', arts[t][0], ')')
        P(dump_el(arts[t][1]))

# ------------------------------------------------------------ gate buildings in full
P('\n==== candidate gate buildings: full prerequisites ====')
bfiles = R['kinds']['BuildingInfo']['files']
B = collections.OrderedDict()
for rel in bfiles:
    root = parse(os.path.join(MOD, rel))
    for e in root.iter():
        if ln(e) == 'BuildingInfo':
            t = kt(e, 'Type')
            if t in B:
                for c in e:
                    if ln(c) and ln(c) != 'Type':
                        B[t][1][ln(c)] = c
            else:
                B[t] = (rel, collections.OrderedDict((ln(c), c) for c in e if ln(c)))
PRE = ('PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqNotInCityBuildings', 'PrereqAmountBuildings', 'Bonus', 'PrereqBonuses', 'PrereqTech', 'TechTypes',
       'ObsoleteTech', 'MapCategoryTypes', 'iCost', 'bAutoBuild', 'ConstructCondition', 'PrereqOrTerrain', 'PrereqAndTerrain', 'PrereqOrFeature',
       'iPrereqPopulation', 'FreeBuilding', 'ReplacementBuildings', 'ReplaceBuildings', 'ObsoletesToBuilding', 'iMaxGlobalInstances', 'iMaxPlayerInstances',
       'bRiver', 'bWater', 'PrereqOrImprovement', 'PrereqOrBonuses', 'NotGameOption', 'PrereqGameOption', 'PrereqOrGameOption', 'SpecialBuildingType',
       'bNoLimit', 'bCapital', 'ExtraFreeBonuses', 'Description')
CAND = ['BUILDING_CISLUNAR_DOCKING_BAY', 'BUILDING_CISLUNAR_SPACEPORT', 'BUILDING_CISLUNAR_DRYDOCK', 'BUILDING_CISLUNAR_FACTORY', 'BUILDING_SPACE_COLONY_CISLUNAR',
        'BUILDING_LUNAR_SPACE_PORT', 'BUILDING_LUNAR_LAUNCH_SITE', 'BUILDING_LUNAR_SHIPYARD', 'BUILDING_LUNAR_MANUFACTURING_PLANT', 'BUILDING_SPACE_COLONY_LUNAR_BASE',
        'BUILDING_MARTIAN_SPACEPORT', 'BUILDING_MARTIAN_MAGLEV_TERMINAL', 'BUILDING_MARTIAN_FACTORY', 'BUILDING_MARTIAN_ELECTRONICS_FACTORY', 'BUILDING_SPACE_COLONY_MARTIAN',
        'BUILDING_VENUS_MAGLEV_TERMINAL', 'BUILDING_VENUS_CARBONWORKS', 'BUILDING_SPACE_COLONY_VENUS', 'BUILDING_FB4_CLOUDPORT_FERRY_TERMINUS', 'BUILDING_VENUS_SURFACE_FACTORY',
        'BUILDING_DEEP_SPACE_DOCKING_BAY', 'BUILDING_DEEP_SPACE_SPACECRAFT_FACTORY', 'BUILDING_DEEP_SPACE_MAGLEV', 'BUILDING_SPACE_COLONY_DEEP_SPACE', 'BUILDING_DEEP_SPACE_FACTORY',
        'BUILDING_DEEP_SPACE_ORBITAL_BASE', 'BUILDING_TITAN_AIRPORT', 'BUILDING_FB5_KRAKEN_MARE_PORT', 'BUILDING_SPACE_COLONY_TITAN_BASE', 'BUILDING_TITAN_BIOFACTORY',
        'BUILDING_FB5_CALLISTO_STAGING_YARD', 'BUILDING_FB6_DOCKING_TRAFFIC_CONTROL', 'BUILDING_FB5_JOVIAN_DEFENSE_LATTICE', 'BUILDING_FB12_DRONE_WING_HANGARS',
        'BUILDING_FB11_PULSE_TUG_DEPOT', 'BUILDING_FB4_CISLUNAR_ORBITAL_DRYDOCK', 'BUILDING_FB8_DOCKING_CRADLE', 'BUILDING_RHEA_MILITARY_BASE', 'BUILDING_CALLISTO_RESUPPLY_BASE',
        'BUILDING_ASTEROID_CERES_TRADING_POST', 'BUILDING_FB12_STAR_LIFT_TERMINAL', 'BUILDING_FB5_KUIPER_ICE_TERMINAL', 'BUILDING_IO_BASE']
for b in CAND:
    if b not in B:
        P('\n--', b, 'NOT FOUND')
        continue
    rel, tags = B[b]
    k = R['buildings'].get(b, {})
    P('\n-- %s  "%s"  (%s) live=%s' % (b, k.get('name'), os.path.basename(rel), k.get('live')))
    for n in PRE:
        if n in tags:
            el = tags[n]
            if len(el):
                P('   ', re.sub(r'\s+', ' ', dump_el(el)))
            else:
                v = (el.text or '').strip()
                extra = ''
                if v.startswith('TECH_') and v in R['techs']:
                    tk = R['techs'][v]
                    extra = '   [%s x%d %s]' % (tk['era'], tk['x'], 'ON' if tk['enabled'] else 'DISABLED')
                P('    <%s>%s%s' % (n, v, extra))

P('\n==== ALL live buildings with TITANIC or JOVIAN category ====')
for want in ('MAPCATEGORY_TITANIC', 'MAPCATEGORY_JOVIAN'):
    P('--', want)
    rows = []
    for b, k in R['buildings'].items():
        if want in k['cats']:
            tk = R['techs'].get(k['tech'] or '', {})
            rows.append((tk.get('x', -1), b, k))
    rows.sort(key=lambda r: (r[0], r[1]))
    for x, b, k in rows:
        P('   x%-4s %-48s %-38s %-36s live=%s cls=%s cost=%s cats=%s' % (x, b, (k['name'] or '')[:38], k['tech'], k['live'], k['cls'], k['cost'],
                                                                       ','.join(c.replace('MAPCATEGORY_', '')[:4] for c in k['cats'])))

P('\n==== space colony cores (cost None / autobuild) ====')
for b, (rel, tags) in B.items():
    if b.startswith('BUILDING_SPACE_COLONY'):
        k = R['buildings'].get(b, {})
        P('  %-48s %-34s tech=%s live=%s cats=%s auto=%s' % (b, k.get('name'), k.get('tech'), k.get('live'), ','.join(k.get('cats', [])),
                                                         (tags['bAutoBuild'].text if 'bAutoBuild' in tags else None)))

# ------------------------------------------------------------ late techs
P('\n==== enabled techs with gridX >= 98 ====')
rows = []
for t, k in R['techs'].items():
    if k['x'] >= 98:
        rows.append((k['x'], k['y'], t, k))
rows.sort()
for x, y, t, k in rows:
    P('  x%-4d y%-3d %-46s %-16s %-9s %s' % (x, y, t, (k['era'] or '').replace('C2C_ERA_', ''), 'ON' if k['enabled'] else 'DISABLED', k.get('desc')))
out.close()
print('ok')
