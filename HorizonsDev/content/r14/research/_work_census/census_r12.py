"""Round 12 census of the live game (core XML + every loaded module).  Read only.

    python -I census_r12.py <out dir>

Loader = survey/c2c_model.py (lxml, comments dropped, MLF module order, sparse merge / bForceOverwrite).
Writes TSVs + census.json (numbers for the paper) into <out dir>.
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict, OrderedDict

sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\survey")
import c2c_model as cm  # noqa: E402

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
leaves, disabled_dirs = cm.module_leaf_dirs('listed')
TEXT = cm.load_gametext()[0]


def eng(key):
    v = TEXT.get(key) if key else None
    return cm.clean_name(v) if v else ''


def files_for(suffix, core_base=None):
    suf = suffix.lower()
    core = []
    for base, dirs, files in os.walk(cm.XML):
        if 'Schema' in base or 'GameText' in base:
            continue
        for f in files:
            if f.lower().endswith(suf):
                core.append(os.path.join(base, f))
    core.sort(key=lambda p: (0 if os.path.basename(p).lower() == suf else 1, p.upper()))
    mods = []
    for d in leaves:
        mods += [p for p in cm.files_matching(d, suffix) if p.lower().endswith(suf)]
    return core + mods


CLASSES = OrderedDict([
    ('tech', ('CIV4TechInfos.xml', 'TechInfo')),
    ('building', ('CIV4BuildingInfos.xml', 'BuildingInfo')),
    ('unit', ('CIV4UnitInfos.xml', 'UnitInfo')),
    ('improvement', ('CIV4ImprovementInfos.xml', 'ImprovementInfo')),
    ('build', ('CIV4BuildInfos.xml', 'BuildInfo')),
    ('route', ('CIV4RouteInfos.xml', 'RouteInfo')),
    ('feature', ('CIV4FeatureInfos.xml', 'FeatureInfo')),
    ('terrain', ('CIV4TerrainInfos.xml', 'TerrainInfo')),
    ('bonus', ('CIV4BonusInfos.xml', 'BonusInfo')),
    ('civic', ('CIV4CivicInfos.xml', 'CivicInfo')),
    ('eventtrigger', ('CIV4EventTriggerInfos.xml', 'EventTriggerInfo')),
    ('event', ('CIV4EventInfos.xml', 'EventInfo')),
    ('project', ('CIV4ProjectInfo.xml', 'ProjectInfo')),
])
D = {}
FILES = {}
for k, (suf, tag) in CLASSES.items():
    FILES[k] = files_for(suf)
    D[k], _ = cm.load_infos(FILES[k], tag)


def is_hz(e):
    return '\\modules\\horizons\\' in (e.defined_in or '').lower()


def src(e):
    p = (e.defined_in or '').lower()
    if '\\modules\\horizons\\' in p:
        return 'Horizons'
    if '\\modules\\' in p:
        return 'module:' + os.path.relpath(e.defined_in, cm.MODULES).split(os.sep)[0]
    return 'core'


def g(e, tag, d=''):
    v = e.get(tag)
    return d if v is None else v


def gi(e, tag, d=0):
    v = e.get(tag)
    try:
        return int(v)
    except (TypeError, ValueError):
        return d


def lst(e, tag):
    el = e.el(tag)
    if el is None:
        return []
    return [cm.txt(c) for c in cm.kids(el)]


def yields(e, tag):
    el = e.el(tag)
    if el is None:
        return [0, 0, 0]
    v = [int(cm.txt(c) or 0) for c in cm.kids(el)]
    return (v + [0, 0, 0])[:3]


def deep(e, tag):
    """All texts of descendants named tag inside the entry's elements."""
    out = []
    for el in e.tags.values():
        for x in el.iter():
            if cm.ln(x) == tag:
                out.append(cm.txt(x))
    return out


# ---------------- techs
T = {}
for t, e in D['tech'].items():
    T[t] = dict(col=gi(e, 'iGridX'), row=gi(e, 'iGridY'), era=g(e, 'Era').replace('C2C_ERA_', ''), dis=g(e, 'bDisable') == '1' or t == 'TECH_DUMMY',
                name=eng(g(e, 'Description')), hz=is_hz(e), cost=gi(e, 'iCost'))
DIS = set(t for t, v in T.items() if v['dis'])


def techcol(ts):
    ts = [x for x in ts if x and x != 'NONE']
    if not ts:
        return None
    return max(ts, key=lambda x: T.get(x, {'col': -1})['col'])


def dead(ts):
    return any(x in DIS or (x and x != 'NONE' and x not in T) for x in ts)


def tc(t):
    return T[t]['col'] if t in T else ''


def te(t):
    return T[t]['era'] if t in T else ''


bycol = defaultdict(list)
for t, v in T.items():
    if not v['dis']:
        bycol[v['col']].append(t)
era_cols = defaultdict(list)
for c in sorted(bycol):
    era_cols[Counter(T[t]['era'] for t in bycol[c]).most_common(1)[0][0]].append(c)

# ---------------- buildings
B = {}
for t, e in D['building'].items():
    techs = [g(e, 'PrereqTech')] + lst(e, 'TechTypes')
    gl = gi(e, 'iMaxGlobalInstances', -1)
    pl = gi(e, 'iMaxPlayerInstances', -1)
    tm = gi(e, 'iMaxTeamInstances', -1)
    sb = g(e, 'SpecialBuildingType')
    kind = 'world' if gl != -1 else ('national' if pl != -1 or tm != -1 else 'ordinary')
    if sb == 'SPECIALBUILDING_C2C_CULTURE':
        kind = 'culture'
    tech = techcol(techs)
    B[t] = dict(e=e, kind=kind, tech=tech or '', dead=dead(techs), cost=gi(e, 'iCost'), hz=is_hz(e), src=src(e), name=eng(g(e, 'Description')),
                river=g(e, 'bRiver') == '1', water=g(e, 'bWater') == '1', fresh=g(e, 'bFreshWater') == '1',
                gives_fresh=g(e, 'bProvidesFreshWater') == '1', auto=g(e, 'bAutoBuild') == '1', sb=sb)
# ---------------- units
U = {}
for t, e in D['unit'].items():
    techs = [g(e, 'PrereqTech')] + lst(e, 'TechTypes')
    U[t] = dict(dead=dead(techs), hz=is_hz(e), cost=gi(e, 'iCost'), domain=g(e, 'Domain'))
# ---------------- builds, improvements
BU = {}
imp_builds = defaultdict(list)
route_builds = defaultdict(list)
for t, e in D['build'].items():
    fs = []
    fel = e.el('FeatureStructs')
    if fel is not None:
        for s in cm.kids(fel):
            fs.append((cm.kidtxt(s, 'FeatureType'), cm.kidtxt(s, 'PrereqTech'), cm.kidtxt(s, 'bRemove', '0')))
    BU[t] = dict(tech=g(e, 'PrereqTech'), obs=g(e, 'ObsoleteTech'), imp=g(e, 'ImprovementType'), route=g(e, 'RouteType'),
                 tchange=g(e, 'TerrainChange'), fchange=g(e, 'FeatureChange'), place=lst(e, 'PlaceBonusTypes'),
                 restore=g(e, 'bRestoreLand') == '1', gfx=g(e, 'bGraphicalOnly') == '1', time=gi(e, 'iTime'), cost=gi(e, 'iCost'),
                 kill=g(e, 'bKill') == '1', hz=is_hz(e), name=eng(g(e, 'Description')), fs=fs,
                 dead=dead([g(e, 'PrereqTech')]), bonus=lst(e, 'PrereqBonusTypes'))
    if BU[t]['imp'] and BU[t]['imp'] != 'NONE':
        imp_builds[BU[t]['imp']].append(t)
    if BU[t]['route'] and BU[t]['route'] != 'NONE':
        route_builds[BU[t]['route']].append(t)

THEMES = [
    ('water', r'IRRIGAT|CANAL|DAM\b|_DAM|DIKE|DYKE|POLDER|LEVEE|RESERVOIR|WELL\b|_WELL|CISTERN|QANAT|KAREZ|PADDY|AQUEDUCT|WATER|POND|FLOOD|DRAIN|SLUICE|WEIR|LOCK|LAKE|RIVER|OASIS|SPRING|MARSH|SWAMP|BOG|WETLAND|FISH|SALT_?PAN|CHINAMPA|SHADUF|NORIA|TANK'),
    ('terrace', r'TERRACE'),
    ('forest', r'FOREST|WOOD|JUNGLE|GROVE|TREE|TIMBER|LUMBER|PLANT|ORCHARD|MANGROVE|BAMBOO|SAVANNA'),
    ('reclaim', r'RECLAIM|RECLAMATION|TERRAFORM|RESTORE|GREEN|LUSH|FERTIL|DESERT|SOIL|ATMOSPH|CLIMATE|WEATHER|POLDER|LANDFILL|ISLAND'),
]


def themes(*texts):
    s = ' '.join(x.upper().replace(' ', '_') for x in texts if x)
    return ','.join(k for k, rx in THEMES if re.search(rx, s))


rows = []
for t, e in D['improvement'].items():
    bs = imp_builds.get(t, [])
    live_bs = [b for b in bs if not BU[b]['dead']]
    btech = min((BU[b]['tech'] for b in live_bs if BU[b]['tech'] in T), key=lambda x: T[x]['col'], default='')
    ptech = g(e, 'PrereqTech')
    tech = btech
    if ptech in T and (not tech or T[ptech]['col'] > T[tech]['col']):
        tech = ptech
    gfx = g(e, 'bGraphicalOnly') == '1'
    flags = [k for k, el in e.tags.items() if k.startswith('b') and cm.txt(el) == '1']
    status = 'live'
    if gfx:
        status = 'graphical'
    elif not live_bs:
        status = 'no live build'
    elif ptech in DIS:
        status = 'dead tech'
    tyc = []
    tel = e.el('TechYieldChanges')
    if tel is not None:
        for x in cm.kids(tel):
            tyc.append('%s:%s' % (cm.kidtxt(x, 'PrereqTech'), '/'.join((cm.txt(y) or '0') for y in cm.kids(cm.kid(x, 'TechYields')) if True) if cm.kid(x, 'TechYields') is not None else ''))
    terr = [cm.kidtxt(x, 'TerrainType') for x in cm.kids(e.el('TerrainMakesValids'))] if e.el('TerrainMakesValids') is not None else []
    feat = [cm.kidtxt(x, 'FeatureType') for x in cm.kids(e.el('FeatureMakesValids'))] if e.el('FeatureMakesValids') is not None else []
    mapcat = lst(e, 'MapCategoryTypes')
    rows.append(OrderedDict(
        type=t, name=eng(g(e, 'Description')), src=src(e), status=status, tech=tech, col=tc(tech), era=te(tech),
        builds=' '.join(bs), yields='/'.join(map(str, yields(e, 'YieldChanges'))),
        riverside='/'.join(map(str, yields(e, 'RiverSideYieldChange'))), irrigated='/'.join(map(str, yields(e, 'IrrigatedYieldChange'))),
        tech_yields=' '.join(tyc[:6]) + (' +%d' % (len(tyc) - 6) if len(tyc) > 6 else ''),
        needs=' '.join(f for f in flags if f in ('bRequiresRiverSide', 'bFreshWaterMakesValid', 'bRiverSideMakesValid', 'bHillsMakesValid', 'bPeakMakesValid',
                                                'bRequiresFlatlands', 'bRequiresIrrigation', 'bRequiresFeature', 'bNoFreshWater', 'bWaterImprovement', 'bOutsideBorders',
                                                'bPeakImprovement', 'bExtraterresial')),
        other_flags=' '.join(f for f in flags if f in ('bCarriesIrrigation', 'bPlacesBonus', 'bPlacesFeature', 'bPlacesTerrain', 'bActsAsCity', 'bGoody', 'bMilitaryStructure', 'bCanMoveSeaUnits', 'bSecondaryLayer')),
        terrains=' '.join(x.replace('TERRAIN_', '') for x in terr), features=' '.join(x.replace('FEATURE_', '') for x in feat),
        mapcat=' '.join(x.replace('MAPCATEGORY_', '') for x in mapcat), upgrade=g(e, 'ImprovementUpgrade'), health=g(e, 'iHealthPercent'),
        theme=themes(t, eng(g(e, 'Description')), *(BU[b]['tchange'] + ' ' + BU[b]['fchange'] for b in bs))))


def write(name, rws):
    with open(os.path.join(OUT, name), 'w', encoding='ascii', errors='replace', newline='\n') as f:
        f.write('\t'.join(rws[0].keys()) + '\n')
        for r in rws:
            f.write('\t'.join(str(v).replace('\t', ' ') for v in r.values()) + '\n')


rows.sort(key=lambda r: (r['status'] != 'live', r['col'] if r['col'] != '' else 999, r['type']))
write('improvements_r12.tsv', rows)
IMPROWS = rows

# builds table
brows = []
for t, v in BU.items():
    kind = 'improvement' if v['imp'] and v['imp'] != 'NONE' else ('route' if v['route'] and v['route'] != 'NONE' else 'other')
    tf = ' '.join(x for x in ['terrain->' + v['tchange'] if v['tchange'] and v['tchange'] != 'NONE' else '',
                               'feature->' + v['fchange'] if v['fchange'] and v['fchange'] != 'NONE' else '',
                               'bonus:' + ','.join(v['place']) if v['place'] else '', 'restore-land' if v['restore'] else ''] if x)
    removes = ' '.join('%s@%s' % (f.replace('FEATURE_', ''), tc(p)) for f, p, r in v['fs'] if r == '1')
    brows.append(OrderedDict(type=t, name=v['name'], src='Horizons' if v['hz'] else 'core/module', status='dead' if v['dead'] else 'live',
                             tech=v['tech'], col=tc(v['tech']), era=te(v['tech']), obsolete=v['obs'], kind=kind, target=v['imp'] if kind == 'improvement' else v['route'],
                             changes=tf, removes_features=removes, time=v['time'], cost=v['cost'], graphical=int(v['gfx']), bonus=' '.join(v['bonus']),
                             theme=themes(t, v['name'], v['tchange'], v['fchange'])))
brows.sort(key=lambda r: (r['status'] != 'live', r['col'] if r['col'] != '' else 999, r['type']))
write('builds_r12.tsv', brows)

# routes
rrows = []
for t, e in D['route'].items():
    bs = route_builds.get(t, [])
    live_bs = [b for b in bs if not BU[b]['dead']]
    tech = min((BU[b]['tech'] for b in live_bs if BU[b]['tech'] in T), key=lambda x: T[x]['col'], default='')
    rrows.append(OrderedDict(type=t, name=eng(g(e, 'Description')), src=src(e), status='live' if live_bs else 'no live build', tech=tech, col=tc(tech), era=te(tech),
                             builds=' '.join(bs), value=g(e, 'iValue'), movement=g(e, 'iMovement'), flat_movement=g(e, 'iFlatMovement'),
                             yields='/'.join(map(str, yields(e, 'Yields'))), bonus=' '.join(deep(e, 'BonusType')[:4]),
                             flags=' '.join(k for k, el in e.tags.items() if k.startswith('b') and cm.txt(el) == '1'),
                             theme=themes(t, eng(g(e, 'Description')))))
rrows.sort(key=lambda r: (r['col'] if r['col'] != '' else 999, r['type']))
write('routes_r12.tsv', rrows)

# features
frows = []
for t, e in D['feature'].items():
    flags = [k for k, el in e.tags.items() if k.startswith('b') and cm.txt(el) == '1']
    tb = []
    el = e.el('TerrainBooleans')
    if el is not None:
        tb = [cm.kidtxt(x, 'TerrainType') for x in cm.kids(el)]
    frows.append(OrderedDict(type=t, name=eng(g(e, 'Description')), src=src(e), yields='/'.join(map(str, yields(e, 'YieldChanges'))),
                             riverside='/'.join(map(str, yields(e, 'RiverYieldChange'))), health=g(e, 'iHealthPercent'), movement=g(e, 'iMovement'),
                             defense=g(e, 'iDefense'), appearance=g(e, 'iAppearance'), growth=g(e, 'iGrowth'), spread=g(e, 'iSpread'),
                             flags=' '.join(flags), terrains=' '.join(x.replace('TERRAIN_', '') for x in tb[:12]) + (' +%d' % (len(tb) - 12) if len(tb) > 12 else ''),
                             mapcat=' '.join(x.replace('MAPCATEGORY_', '') for x in lst(e, 'MapCategoryTypes')),
                             theme=themes(t, eng(g(e, 'Description')))))
write('features_r12.tsv', frows)

# terrains
trows = []
for t, e in D['terrain'].items():
    flags = [k for k, el in e.tags.items() if k.startswith('b') and cm.txt(el) == '1']
    trows.append(OrderedDict(type=t, name=eng(g(e, 'Description')), src=src(e), yields='/'.join(map(str, yields(e, 'Yields'))),
                             river='/'.join(map(str, yields(e, 'RiverYieldChange'))), movement=g(e, 'iMovement'), defense=g(e, 'iDefense'),
                             culture_distance=g(e, 'iCultureDistance'), flags=' '.join(flags), climate=g(e, 'ClimateZoneType'),
                             mapcat=' '.join(x.replace('MAPCATEGORY_', '') for x in lst(e, 'MapCategoryTypes')),
                             theme=themes(t, eng(g(e, 'Description')))))
write('terrains_r12.tsv', trows)

# ---------------- totals
tot = OrderedDict()
tot['technologies'] = (len(T), sum(1 for v in T.values() if not v['dis']), sum(1 for v in T.values() if not v['dis'] and v['hz']))
for kind in ('ordinary', 'national', 'world', 'culture'):
    sel = [v for v in B.values() if v['kind'] == kind]
    live = [v for v in sel if not v['dead'] and v['cost'] > 0]
    tot['buildings: ' + kind] = (len(sel), len(live), sum(1 for v in live if v['hz']))
allb = list(B.values())
tot['buildings: all with iCost > 0, live tech'] = (len(allb), sum(1 for v in allb if not v['dead'] and v['cost'] > 0), sum(1 for v in allb if not v['dead'] and v['cost'] > 0 and v['hz']))
tot['buildings: iCost <= 0 (given, never built)'] = (sum(1 for v in allb if v['cost'] <= 0), sum(1 for v in allb if v['cost'] <= 0 and not v['dead']), sum(1 for v in allb if v['cost'] <= 0 and not v['dead'] and v['hz']))
tot['units'] = (len(U), sum(1 for v in U.values() if not v['dead']), sum(1 for v in U.values() if not v['dead'] and v['hz']))
tot['units: trainable (iCost > 0)'] = (sum(1 for v in U.values() if v['cost'] > 0), sum(1 for v in U.values() if not v['dead'] and v['cost'] > 0), sum(1 for v in U.values() if not v['dead'] and v['cost'] > 0 and v['hz']))
tot['improvements'] = (len(IMPROWS), sum(1 for r in IMPROWS if r['status'] == 'live'), sum(1 for r in IMPROWS if r['status'] == 'live' and r['src'] == 'Horizons'))
tot['builds'] = (len(BU), sum(1 for v in BU.values() if not v['dead']), sum(1 for v in BU.values() if not v['dead'] and v['hz']))
tot['routes'] = (len(rrows), sum(1 for r in rrows if r['status'] == 'live'), sum(1 for r in rrows if r['status'] == 'live' and r['src'] == 'Horizons'))
tot['features'] = (len(frows), len(frows), sum(1 for r in frows if r['src'] == 'Horizons'))
tot['terrains'] = (len(trows), len(trows), sum(1 for r in trows if r['src'] == 'Horizons'))
bon = D['bonus']
bl = [(t, e) for t, e in bon.items() if not dead([g(e, 'TechReveal')])]
tot['bonuses'] = (len(bon), len(bl), sum(1 for t, e in bl if is_hz(e)))
bmap = [(t, e) for t, e in bl if g(e, 'BonusClassType') not in ('BONUSCLASS_CULTURE', 'BONUSCLASS_MANUFACTURED', 'BONUSCLASS_WONDER', 'BONUSCLASS_GENMODS')]
tot['bonuses: map resources'] = (len([1 for t, e in bon.items() if g(e, 'BonusClassType') not in ('BONUSCLASS_CULTURE', 'BONUSCLASS_MANUFACTURED', 'BONUSCLASS_WONDER', 'BONUSCLASS_GENMODS')]), len(bmap), sum(1 for t, e in bmap if is_hz(e)))
cv = D['civic']
cl = [(t, e) for t, e in cv.items() if not dead([g(e, 'TechPrereq')])]
tot['civics'] = (len(cv), len(cl), sum(1 for t, e in cl if is_hz(e)))
et = D['eventtrigger']
tot['event triggers'] = (len(et), sum(1 for t, e in et.items() if gi(e, 'iPercentGamesActive', 100) != 0), sum(1 for t, e in et.items() if gi(e, 'iPercentGamesActive', 100) != 0 and is_hz(e)))
ev = D['event']
tot['events'] = (len(ev), len(ev), sum(1 for e in ev.values() if is_hz(e)))
pj = D['project']
pl = [(t, e) for t, e in pj.items() if not dead([g(e, 'TechPrereq')])]
tot['projects'] = (len(pj), len(pl), sum(1 for t, e in pl if is_hz(e)))

census = dict(totals=tot, era_cols=dict((k, (min(v), max(v), len(v), sum(len(bycol[c]) for c in v))) for k, v in era_cols.items()),
              files=dict((k, len(v)) for k, v in FILES.items()), leaves=[os.path.relpath(d, cm.MODULES) for d in leaves],
              disabled_dirs=[os.path.relpath(d, cm.MODULES) for d in disabled_dirs], parse_notes=cm.parse_notes[:20])
json.dump(census, open(os.path.join(OUT, 'census.json'), 'w'), indent=1)

# ---------------- hydro techs
HYDRO = r'IRRIGAT|CANAL|HYDRAUL|HYDRO|\bDAM|DAMS|DREDG|RECLAM|CIVIL_ENGINEER|TERRAFORM|CLIMATE|WEATHER|PLANETARY|GEOENGINEER|GEO_ENGINEER|AQUEDUCT|DRAIN|LEVEE|POLDER|DIKE|DYKE|TERRACE|QANAT|WATER|RIVER|FLOOD|SURVEY|EARTH_?MOV|EXCAVAT|TUNNEL|BRIDGE|SANITATION|PLUMBING|ENGINEERING|ARCHITECT|CONSTRUCTION|ECOLOG|ATMOSPHER|MARS|VENUS|OCEAN|DESALIN|IRRIG|ARCOLOG|MEGASTRUCT|ENVIRONMENT|GEOLOG|HYDROLOG|COASTAL|SEA_?WALL|LOCK|PUMP|STEAM_POWER|DYNAMITE|EXPLOSIVE|CEMENT|CONCRETE|SURVEYING|MAP_?MAKING|CARTOGRAPH|GREEN|BIOSPHER|ECOSYSTEM|FORESTRY|AGRONOM|SOIL'
hrows = []
for t, v in T.items():
    s = (t + ' ' + v['name']).upper().replace(' ', '_')
    if re.search(HYDRO, s):
        hrows.append(OrderedDict(type=t, name=v['name'], col=v['col'], era=v['era'], disabled=int(v['dis']), pack='HZ' if v['hz'] else '',
                                 why=','.join(sorted(set(m.group(0) for m in re.finditer(HYDRO, s))))))
hrows.sort(key=lambda r: (r['col'], r['type']))
write('tech_hydro_candidates.tsv', hrows)

# ---------------- earthworks buildings (candidates; curated in a second pass)
EW = r'CANAL|\bDAM\b|_DAM\b|_DAM_|DAMS|DIKE|DYKE|DIJK|POLDER|AQUEDUCT|RESERVOIR|IRRIGAT|BRIDGE|TUNNEL|_MOLE|MOLE_|BREAKWATER|JETTY|LEVEE|RECLAM|TERRAFORM|QANAT|KAREZ|FOGGARA|CISTERN|STEPWELL|STEP_WELL|WATERWORKS|WATER_WORKS|DRAIN|SLUICE|WEIR|BARRAGE|FLOOD|ZUIDERZEE|DELTA_WORKS|AFSLUIT|SUEZ|PANAMA|KIEL|CORINTH|ERIE|HOOVER|GORGES|ITAIPU|ASWAN|COULEE|CHUNNEL|GOTTHARD|SEIKAN|GOLDEN_GATE|BROOKLYN|ARTIFICIAL_ISLAND|PALM|SEAWALL|SEA_WALL|TERRACE|AQUIFER|DESALIN|LOCKS|SPILLWAY|EMBANKMENT|CAUSEWAY|HARBOU?R_WALL|PORT_?WORKS|DOCKS?\b|GREEN_MARS|MIRROR|SUNSHADE|MAGNETIC_SHIELD|MAGNETOSPHER|PARATERRA|VOLATILE|COMET|ATMOSPHER|GEOENGINEER|CLIMATE|WEATHER|CLOUD_SEED|DE_?EXTINCT|REWILD|BIOSPHER|ECO_?DOME|GREAT_GREEN_WALL|GREEN_WALL|SHELTERBELT|SALT_?PAN|CHINAMPA|GHAT|BAOLI|NILOMETER|SHADUF|NORIA|WATERWHEEL|WATER_WHEEL|MILL_RACE|LAND_?FILL|ISLAND|SEASTEAD|MANGROVE|DUNE|SAND_FENCE|TIDAL|WAVE_POWER|HYDRO'
erows = []
for t, v in B.items():
    s = (t + ' ' + v['name']).upper().replace(' ', '_').replace('-', '_')
    if re.search(EW, s):
        erows.append((t, v, ','.join(sorted(set(m.group(0) for m in re.finditer(EW, s))))))


def effect(e):
    parts = []
    for tag, lab in (('YieldChanges', 'F/P/C'), ('YieldModifiers', 'F/P/C %'), ('CommerceChanges', 'G/R/C/E'), ('CommerceModifiers', 'G/R/C/E %'),
                     ('SeaPlotYieldChanges', 'sea plots F/P/C'), ('RiverPlotYieldChanges', 'river plots F/P/C'), ('GlobalSeaPlotYieldChanges', 'all sea plots F/P/C')):
        el = e.el(tag)
        if el is not None:
            v = [cm.txt(c) or '0' for c in cm.kids(el)]
            if any(x not in ('0', '') for x in v):
                parts.append('%s %s' % (lab, '/'.join(v)))
    for tag in ('iHappiness', 'iHealth', 'iGlobalHealth', 'iGlobalHappiness', 'iTradeRoutes', 'iCoastalTradeRoutes', 'iTradeRouteModifier', 'iFreeExperience',
                'iWorkerSpeedModifier', 'iMaintenanceModifier', 'iDefense', 'iGreatPeopleRateChange', 'iFoodKept', 'iAirlift', 'iMilitaryProductionModifier',
                'iWorkableRadius', 'iNumFreeBuildings', 'iAreaHealth', 'iAreaHappiness', 'iCulture', 'iExperience'):
        x = e.get(tag)
        if x not in (None, '', '0'):
            parts.append('%s %s' % (tag[1:], x))
    if e.get('bProvidesFreshWater') == '1':
        parts.append('provides fresh water')
    for tag in ('TerrainYieldChanges', 'PlotYieldChanges', 'BonusYieldChanges', 'ImprovementYieldChanges', 'TechYieldChanges', 'FreeBonuses', 'ExtraFreeBonuses',
                'FreePromoTypes', 'UnitCombatFreeExperiences', 'PropertyManipulators', 'BuildingHappinessChanges', 'SpecialistYieldChanges', 'GlobalBuildingExtraCommerces'):
        if e.el(tag) is not None and len(list(cm.kids(e.el(tag)))):
            parts.append(tag.replace('Changes', '').replace('Types', '').lower())
    return '; '.join(parts)[:220]


def needs(v):
    e = v['e']
    n = []
    if v['river']:
        n.append('river')
    if v['water']:
        n.append('coast')
    if v['fresh']:
        n.append('fresh water')
    for tag in ('PrereqOrTerrain', 'PrereqAndTerrain', 'PrereqOrFeature', 'PrereqOrImprovement'):
        x = deep(e, 'TerrainType') if 'Terrain' in tag else (deep(e, 'FeatureType') if 'Feature' in tag else deep(e, 'ImprovementType'))
        if e.el(tag) is not None and x:
            n.append('%s %s' % (tag.replace('Prereq', '').lower(), ','.join(y.split('_', 1)[1] for y in x[:4] if '_' in y)))
    mc = lst(e, 'MapCategoryTypes')
    if mc:
        n.append('map ' + ','.join(x.replace('MAPCATEGORY_', '') for x in mc))
    b = g(e, 'Bonus')
    if b and b != 'NONE':
        n.append('bonus ' + b)
    ob = deep(e, 'PrereqBonuses') if False else lst(e, 'PrereqBonuses')
    if ob:
        n.append('or-bonus ' + ','.join(ob[:3]))
    return '; '.join(n)


allrows = []
for t, v in B.items():
    allrows.append(OrderedDict(type=t, name=v['name'], kind=v['kind'], src=v['src'], status='dead' if v['dead'] else ('given (iCost<=0)' if v['cost'] <= 0 else 'live'),
                               tech=v['tech'], col=tc(v['tech']), era=te(v['tech']), cost=v['cost'], needs=needs(v), effect=effect(v['e'])))
write('buildings_all.tsv', allrows)
ewrows = []
for t, v, why in erows:
    e = v['e']
    ewrows.append(OrderedDict(type=t, name=v['name'], kind=v['kind'], src=v['src'], status='dead' if v['dead'] else ('given (iCost<=0)' if v['cost'] <= 0 else 'live'),
                              tech=v['tech'], col=tc(v['tech']), era=te(v['tech']), cost=v['cost'], needs=needs(v), effect=effect(e), match=why))
ewrows.sort(key=lambda r: (r['col'] if r['col'] != '' else 999, r['type']))
write('earthworks_candidates.tsv', ewrows)

# ---------------- what water / river / coast unlock
req = OrderedDict()
liveb = dict((t, v) for t, v in B.items() if not v['dead'] and v['cost'] > 0)
for lab, fn in (('bRiver (river in the city tile area)', lambda v: v['river']), ('bFreshWater', lambda v: v['fresh']), ('bWater (coastal)', lambda v: v['water']),
                ('bProvidesFreshWater (gives)', lambda v: v['gives_fresh'])):
    sel = [t for t, v in liveb.items() if fn(v)]
    req[lab] = (len(sel), Counter(liveb[t]['kind'] for t in sel), sum(1 for t in sel if liveb[t]['hz']),
                [(t, liveb[t]['name'], tc(liveb[t]['tech'])) for t in sorted(sel, key=lambda t: tc(liveb[t]['tech']) or 0)])
# terrain prereqs naming lake / coast
for lab, rx in (('PrereqOrTerrain/PrereqAndTerrain with TERRAIN_LAKE', r'TERRAIN_LAKE'), ('... with TERRAIN_COAST', r'TERRAIN_COAST'), ('... with an ocean / sea terrain', r'TERRAIN_(OCEAN|SEA|POLAR_COAST|TROPICAL_COAST|DEEP|SHALLOW)')):
    sel = []
    for t, v in liveb.items():
        x = []
        for tag in ('PrereqOrTerrain', 'PrereqAndTerrain'):
            if v['e'].el(tag) is not None:
                x += [cm.txt(y) for y in v['e'].el(tag).iter() if cm.ln(y) == 'TerrainType']
        if any(re.match(rx, y or '') for y in x):
            sel.append(t)
    req[lab] = (len(sel), Counter(liveb[t]['kind'] for t in sel), sum(1 for t in sel if liveb[t]['hz']),
                [(t, liveb[t]['name'], tc(liveb[t]['tech'])) for t in sorted(sel, key=lambda t: tc(liveb[t]['tech']) or 0)])
wat = [v for v in liveb.values() if v['water']]
req['bWater: iMinAreaSize distribution'] = (len(wat), Counter(gi(v['e'], 'iMinAreaSize', 0) for v in wat), sum(1 for v in wat if v['river']), [])
req['bWater + bRiver (river OR coast)'] = (sum(1 for v in wat if v['river']), Counter(v['kind'] for v in wat if v['river']), 0,
                                          [(t, v['name'], tc(v['tech'])) for t, v in liveb.items() if v['water'] and v['river']][:20])
json.dump(req, open(os.path.join(OUT, 'water_reqs.json'), 'w'), indent=0, default=str)
liveimp = [r for r in IMPROWS if r['status'] == 'live']
ireq = OrderedDict()
for f in ('bRequiresRiverSide', 'bRiverSideMakesValid', 'bFreshWaterMakesValid', 'bNoFreshWater', 'bWaterImprovement', 'bRequiresIrrigation', 'bHillsMakesValid', 'bRequiresFlatlands', 'bPeakMakesValid'):
    sel = [r for r in liveimp if f in r['needs'].split()]
    ireq[f] = (len(sel), [(r['type'], r['col']) for r in sel])
ireq['bCarriesIrrigation'] = (sum(1 for r in liveimp if 'bCarriesIrrigation' in r['other_flags']), [r['type'] for r in liveimp if 'bCarriesIrrigation' in r['other_flags']])
json.dump(ireq, open(os.path.join(OUT, 'imp_reqs.json'), 'w'), indent=0)

print(json.dumps(tot, indent=0))
print('eras', census['era_cols'])
print('earthworks candidates', len(ewrows), 'hydro techs', len(hrows))
print('parse notes', cm.parse_notes[:5])
