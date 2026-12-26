# -*- coding: utf-8 -*-
"""verify_sr.py - independent post-emit check of the generated SR files (imports neither gen_sr nor srdata).
Adapted from staging/QZ/_work/verify_qz.py and staging/OE/_work/verify_oe.py.

Re-derives the World Race invariants from the XML on disk, the live mod XML, the map scripts and the DLL source:
  * schema order of EventInfo / EventTriggerInfo children (read from C2C_CIV4EventSchema.xml)
  * per race, the base game's quest shape (review finding 6, approved by the coordinator 2026-11-12): opening trigger
    (iWeight -1, NOT global, NO world news, iPercentGamesActive 100, enabled AndPreReqs, no city / plot / unit /
    ObsoleteTechs, bShowPlot 0, its only choice is the OPEN event); OPEN is not global, has no effect and applies
    exactly the quest through AdditionalEvents at 100; the QUEST has bQuest, QuestFailText and is not global; the done
    trigger has iWeight -1, bGlobal, PrereqEvents = exactly the quest, no ObsoleteTechs, a city in its data
    (bPickCity, or iNumPlotsRequired without bPickCity - never both), world news, three choices that are all bGlobal
    and all clear the quest at 100; exactly one grants the race's trophy (bPickCity, Building, iBuildingChange 1); at
    least one costs nothing at all
  * Everest: a Peak on Taiga, Tundra, Permafrost, Ice or Jagged terrain, each named in the quest line (finding 2);
    space races: the quest line says "Space maps only" and names the gate building as the game does (finding 3)
  * no AdditionalEvents chain deeper than one level; no ClearEvents / AdditionalEvents to foreign events
  * Sol races: the opening needs an empire-wide count of a building that only space map categories allow, and the
    quest line says "Sol map only"; Earth races have no such gate
  * unit lists: the rule for each line re-evaluated on the live unit XML (terrain impassables with pass techs, map
    categories, domain, all-terrain, impassable features) - every listed unit can reach the goal, and every unit of the
    line that can reach it is listed
  * goal terrains / features exist on real maps: Earth water climates in CvMapGeneratorUtil.placeC2CBonuses, Ice in the
    terrain generator, Sol terrains in PrivateMaps/C2C_Sol.py
  * required buildings exist, are live, and every replacement is listed or justified
  * trophies: iCost -1, no PrereqTech, nothing a city could build them with, no continuous condition, map categories,
    granted by exactly one choice; the DLL grant path re-checked in the source
  * DLL facts the pattern relies on (text checks in engine/c2c/Sources)
  * text: every key defined once and referenced, ASCII, placeholders per kind, word counts; names unused in the mod
  * art_requests_SR.tsv: six columns, two event rows per race (= the EventArt files), one icon row per trophy

Environment: SR_VERIFY_OUT=<folder> checks a copy of the five output files in that folder instead of staging/SR
(test_verify_sr.py uses it to prove that broken copies are refused).
"""
import os, re, sys, glob, json, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
SR_DIR = os.path.dirname(HERE)
# SR_VERIFY_OUT lets test_verify_sr.py run the checks on a mutated copy of the five output files
OUT = os.environ.get('SR_VERIFY_OUT') or SR_DIR
STAGING = os.path.dirname(SR_DIR)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
SRC = os.path.join(HZ, 'engine', 'c2c', 'Sources')
problems, notes = [], []


def bad(msg):
    problems.append(msg)


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True, recover=True)).getroot()


def kids(el):
    return [c for c in el if ln(c)]


def val(el, name, default=None):
    for c in el:
        if ln(c) == name:
            return (c.text or '').strip()
    return default


def ival(el, name):
    v = val(el, name)
    return int(v) if v not in (None, '') else 0


def has(el, name):
    return any(ln(c) == name for c in el)


def leaves(el, block, leaf):
    for c in el:
        if ln(c) == block:
            return [(x.text or '').strip() for x in c.iter() if ln(x) == leaf]
    return []


# ------------------------------------------------------------------ live reference (own loader)
XMLD = os.path.join(ASSETS, 'XML')


def module_dirs():
    out = []

    def walk(d):
        mlf = os.path.join(d, 'MLF_CIV4ModularLoadingControls.xml')
        if not os.path.isfile(mlf):
            out.append(d)
            return
        for m in parse(mlf).iter():
            if ln(m) == 'Module' and val(m, 'bLoad') == '1' and val(m, 'Directory'):
                walk(os.path.join(d, val(m, 'Directory')))
    walk(os.path.join(ASSETS, 'Modules'))
    return out


MODDIRS = module_dirs()


def live_files(suffix, core):
    fs = sorted(glob.glob(os.path.join(XMLD, core, '*' + suffix)))
    for d in MODDIRS:
        fs += sorted(glob.glob(os.path.join(d, '**', '*' + suffix), recursive=True))
    # once SR is installed (Assets/Modules/Horizons/Horizons_SR_*), its own files are not "the mod" it may collide with
    return [f for f in fs if not os.path.basename(f).lower().startswith('horizons_sr_')]


def infos(paths, element):
    res = collections.OrderedDict()
    for p in paths:
        for el in parse(p).iter():
            if ln(el) == element and val(el, 'Type'):
                t = val(el, 'Type')
                if t in res and val(el, 'bForceOverwrite') != '1':
                    res[t] = (res[t] if isinstance(res[t], list) else [res[t]]) + [el]
                else:
                    res[t] = el
    return res


TECHS = infos([os.path.join(XMLD, 'Technologies', 'CIV4TechInfos.xml')], 'TechInfo')
UNITS_RAW = infos(live_files('CIV4UnitInfos.xml', 'Units'), 'UnitInfo')
BUILDINGS_RAW = infos(live_files('_CIV4BuildingInfos.xml', 'Buildings'), 'BuildingInfo')
TERRAINS = infos([os.path.join(XMLD, 'Terrain', 'CIV4TerrainInfos.xml')] +
                 [f for d in MODDIRS for f in glob.glob(os.path.join(d, '**', '*CIV4TerrainInfos.xml'), recursive=True)],
                 'TerrainInfo')
FEATURES = infos([os.path.join(XMLD, 'Terrain', 'CIV4FeatureInfos.xml')] +
                 [f for d in MODDIRS for f in glob.glob(os.path.join(d, '**', '*CIV4FeatureInfos.xml'), recursive=True)],
                 'FeatureInfo')
COMBATS = infos(sorted(glob.glob(os.path.join(XMLD, 'Units', '*CIV4UnitCombatInfos.xml'))), 'UnitCombatInfo')
LIVE_EVENTS = infos([os.path.join(XMLD, 'Events', 'CIV4EventInfos.xml')], 'EventInfo')


def merged(entry):
    """A unit / building that module entries merge into: field lookups take the last entry that has the field."""
    return entry if isinstance(entry, list) else [entry]


def mval(entry, name):
    v = None
    for e in merged(entry):
        x = val(e, name)
        if x is not None:
            v = x
    return v


def mleaves(entry, block, leaf):
    v = []
    for e in merged(entry):
        x = leaves(e, block, leaf)
        if x:
            v = x
    return v


def mpairs(entry, block, item, key, tech):
    d = {}
    for e in merged(entry):
        for c in e:
            if ln(c) == block:
                d = dict((val(p, key), val(p, tech)) for p in c if ln(p) == item)
    return d


def tech_ok(t):
    return bool(t) and t in TECHS and val(TECHS[t], 'bDisable') != '1'


def tx(t):
    return int(val(TECHS[t], 'iGridX'))


class U(object):
    def __init__(self, t, e):
        self.t = t
        self.domain = mval(e, 'Domain')
        self.combat = mval(e, 'Combat')
        self.prereq = mval(e, 'PrereqTech')
        self.ai = mval(e, 'DefaultUnitAI')
        self.allterrain = mval(e, 'bCanMoveAllTerrain') == '1'
        self.impassable = mval(e, 'bCanMoveImpassable') == '1'
        self.maps = mleaves(e, 'MapCategoryTypes', 'MapCategoryType')
        self.timp = mleaves(e, 'TerrainImpassableTypes', 'TerrainType')
        self.fimp = mleaves(e, 'FeatureImpassableTypes', 'FeatureType')
        self.tpass = mpairs(e, 'TerrainPassableTechs', 'TerrainPassableTech', 'TerrainType', 'PassableTech')
        self.fpass = mpairs(e, 'FeaturePassableTechs', 'FeaturePassableTech', 'FeatureType', 'PassableTech')
        self.live = (not self.prereq) or tech_ok(self.prereq)


UNITS = dict((t, U(t, e)) for t, e in UNITS_RAW.items())
TCATS = dict((t, leaves(e if not isinstance(e, list) else e[-1], 'MapCategoryTypes', 'MapCategoryType'))
             for t, e in TERRAINS.items())
FIMPASSABLE = dict((t, mval(e, 'bImpassable') == '1') for t, e in FEATURES.items())
print('live reference: %d techs, %d units, %d buildings, %d terrains, %d features, %d module folders' % (
    len(TECHS), len(UNITS), len(BUILDINGS_RAW), len(TERRAINS), len(FEATURES), len(MODDIRS)))


def enters_terrain(u, terrain):
    tc = TCATS.get(terrain, [])
    if tc and u.maps and not set(tc) & set(u.maps):
        return False
    if terrain in u.timp and not tech_ok(u.tpass.get(terrain)):
        return False
    return True


def enters_feature(u, feature):
    if feature in u.fimp and not tech_ok(u.fpass.get(feature)):
        return False
    if FIMPASSABLE.get(feature) and not u.impassable:
        return False
    return True


# the rules, restated (see notes_SR.md); kept independent of gen_sr.py on purpose
R_SHIP = {'UNITCOMBAT_WOODEN_SHIPS', 'UNITCOMBAT_STEAM_SHIPS', 'UNITCOMBAT_DIESEL_SHIPS', 'UNITCOMBAT_NUCLEAR_SHIPS',
          'UNITCOMBAT_SUBMARINE', 'UNITCOMBAT_TRADE'}
R_POWERED = {'UNITCOMBAT_STEAM_SHIPS', 'UNITCOMBAT_DIESEL_SHIPS', 'UNITCOMBAT_NUCLEAR_SHIPS', 'UNITCOMBAT_SUBMARINE'}
R_SPACE = {'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
           'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM'}


def is_ship(u):
    return u.domain == 'DOMAIN_SEA' and u.combat in R_SHIP and u.live and (not u.maps or 'MAPCATEGORY_EARTH' in u.maps)


def is_powered(u):
    if u.combat in R_POWERED:
        return True
    return u.combat == 'UNITCOMBAT_TRADE' and u.prereq in TECHS and tx(u.prereq) >= tx('TECH_STEAM_POWER')


def is_explorer(u, extra=()):
    return u.domain == 'DOMAIN_LAND' and (u.combat in ('UNITCOMBAT_RECON', 'UNITCOMBAT_HUNTER') or u.t in extra) \
        and u.live and (not u.maps or 'MAPCATEGORY_EARTH' in u.maps)


def is_aircraft(u):
    if u.t == 'UNIT_HZ_AIR_FREIGHTER':
        return u.live
    return u.domain == 'DOMAIN_AIR' and u.live and u.combat not in ('UNITCOMBAT_MISSILE', 'UNITCOMBAT_DOOM') \
        and u.t != 'UNIT_BARRAGE_BALLOON' and u.ai not in ('UNITAI_ICBM', 'UNITAI_MISSILE_AIR')


def is_crew(u):
    return u.domain == 'DOMAIN_LAND' and u.combat in ('UNITCOMBAT_SPACE_WORKER', 'UNITCOMBAT_TRADE', 'UNITCOMBAT_SETTLER',
                                                      'UNITCOMBAT_ENTERTAINER') \
        and u.live and bool(set(u.maps) & R_SPACE) and not u.t.endswith('_REWARD') \
        and u.t not in ('UNIT_PLANET_PROBE', 'UNIT_SATELLITE', 'UNIT_INTERSTELLAR_PROBE', 'UNIT_CAPTURED_ASTEROID',
                        'UNIT_CAPTURED_COMET')


def expected_units(line, terrains, feature, plottype, route, water):
    out = set()
    for t, u in UNITS.items():
        if line == 'ships' and is_ship(u) and any(enters_terrain(u, x) for x in terrains):
            out.add(t)
        elif line == 'powered' and is_ship(u) and is_powered(u) and any(enters_terrain(u, x) for x in terrains):
            out.add(t)
        elif line == 'submarines' and is_ship(u) and u.combat == 'UNITCOMBAT_SUBMARINE' and enters_feature(u, feature) \
                and any(enters_terrain(u, x) for x in terrains):
            out.add(t)
        elif line == 'explorers' and is_explorer(u) and any(enters_terrain(u, x) for x in terrains):
            out.add(t)
        elif line == 'climbers' and is_explorer(u, ('UNIT_HZ_MOUNTAIN_INFANTRY',)) \
                and not ('TERRAIN_PEAK' in u.timp and not tech_ok(u.tpass.get('TERRAIN_PEAK'))) \
                and any(enters_terrain(u, x) for x in terrains):
            out.add(t)
        elif line == 'aircraft' and is_aircraft(u):
            out.add(t)
        elif line == 'crew' and is_crew(u) and all(enters_terrain(u, x) for x in terrains + route) \
                and (not water or u.allterrain) and (not feature or enters_feature(u, feature)):
            out.add(t)
    return out


# the races, as this checker expects them (goal line and opening era); the XML must match
RACES = collections.OrderedDict([
    ('ROUND_LIBYA', dict(era='C2C_ERA_ANCIENT', line='ships')),
    ('CITY_OF_A_MILLION', dict(era='C2C_ERA_CLASSICAL', line=None)),
    ('THULE', dict(era='C2C_ERA_CLASSICAL', line='ships')),
    ('OPEN_OCEAN', dict(era='C2C_ERA_MEDIEVAL', line='ships')),
    ('LONGITUDE', dict(era='C2C_ERA_RENAISSANCE', line=None)),
    ('AROUND_THE_WORLD', dict(era='C2C_ERA_INDUSTRIAL', line='powered')),
    ('SOUTH_POLE', dict(era='C2C_ERA_INDUSTRIAL', line='explorers')),
    ('ORTEIG_PRIZE', dict(era='C2C_ERA_ATOMIC', line='aircraft')),
    ('NORTH_POLE', dict(era='C2C_ERA_ATOMIC', line='submarines', terrains=['TERRAIN_COAST_POLAR', 'TERRAIN_SEA_POLAR',
                                                                          'TERRAIN_OCEAN_POLAR', 'TERRAIN_TRENCH_POLAR'])),
    # review finding 2: the player's map has 469 peaks and none on Tundra, Permafrost or Ice; 90 on Taiga or Jagged
    ('EVEREST', dict(era='C2C_ERA_ATOMIC', line='climbers', goal_terrains=['TERRAIN_TAIGA', 'TERRAIN_TUNDRA',
                                                                           'TERRAIN_PERMAFROST', 'TERRAIN_ICE',
                                                                           'TERRAIN_JAGGED'])),
    ('CHESS_MACHINE', dict(era='C2C_ERA_ATOMIC', line=None, goal_era='C2C_ERA_INFORMATION')),
    ('ASTEROID', dict(era='C2C_ERA_NANOTECH', line='crew', sol=True, route=['TERRAIN_INNER_SOLAR_SYSTEM'],
                      gate=('BUILDING_SPACE_COLONY_CISLUNAR', 'Space Colony - Cislunar'))),
    ('TITAN_SEAS', dict(era='C2C_ERA_TRANSHUMAN', line='crew', sol=True, route=['TERRAIN_TITAN'], water=True,
                        gate=('BUILDING_SPACE_COLONY_TITAN_BASE', 'Space Colony - Titan Base'))),
    ('OORT_CLOUD', dict(era='C2C_ERA_GALACTIC', line='crew', sol=True, route=['TERRAIN_OUTER_SOLAR_SYSTEM'],
                        gate=('BUILDING_SPACE_COLONY_DEEP_SPACE', 'Space Colony - Deep Space'))),
])
REPLACED_OK = {('LONGITUDE', 'BUILDING_WATCHMAKERS_SHOP', 'BUILDING_HYPERMARKET')}


def live_english(keys):
    """English text of the given keys in the live game text (core and modules; not this batch)."""
    keys, out = set(k for k in keys if k), {}
    files = glob.glob(os.path.join(XMLD, 'GameText', '**', '*.xml'), recursive=True)
    for d in MODDIRS:
        files += glob.glob(os.path.join(d, '**', '*GameText*.xml'), recursive=True)
    for f in files:
        if os.path.basename(f).lower().startswith('horizons_sr_') or not keys - set(out):
            continue
        s = open(f, encoding='utf-8', errors='replace').read()
        if not any(k in s for k in keys - set(out)):
            continue
        for m in re.finditer(r'<Tag>(\w+)</Tag>\s*<English>(.*?)</English>', s, re.S):
            if m.group(1) in keys and m.group(1) not in out:
                out[m.group(1)] = m.group(2).strip()
    return out


NAME_KEYS = {}
for _spec in RACES.values():
    if _spec.get('gate'):
        _b = BUILDINGS_RAW.get(_spec['gate'][0])
        NAME_KEYS[_spec['gate'][0]] = mval(_b, 'Description') if _b is not None else None
    for _x in _spec.get('goal_terrains', []):
        NAME_KEYS[_x] = mval(TERRAINS[_x], 'Description') if _x in TERRAINS else None
LIVE_NAMES = live_english(NAME_KEYS.values())


def live_name(t):
    return LIVE_NAMES.get(NAME_KEYS.get(t))

# ------------------------------------------------------------------ the batch
P = lambda *a: os.path.join(OUT, *a)
TRIG_PATH = P('Modules', 'Horizons', 'Horizons_SR_CIV4EventTriggerInfos.xml')
EVTS_PATH = P('Modules', 'Horizons', 'Horizons_SR_CIV4EventInfos.xml')
BLDG_PATH = P('Modules', 'Horizons', 'Horizons_SR_CIV4BuildingInfos.xml')
TEXT_PATH = P('XML', 'GameText', 'Modules', 'Horizons', 'Horizons_SR_CIV4GameText.xml')
ART_PATH = P('art_requests_SR.tsv')
for p in (TRIG_PATH, EVTS_PATH, BLDG_PATH, TEXT_PATH, ART_PATH):
    raw = open(p, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        bad('%s is not pure ASCII' % os.path.basename(p))
    if b'\r' in raw:
        bad('%s has CR characters' % os.path.basename(p))
TRIG, EVTS, BLDG, TEXT = parse(TRIG_PATH), parse(EVTS_PATH), parse(BLDG_PATH), parse(TEXT_PATH)

texts = collections.OrderedDict()
for t in TEXT.iter():
    if ln(t) == 'TEXT':
        if [ln(c) for c in kids(t)] != ['Tag', 'English']:
            bad('TEXT entry with children %s' % [ln(c) for c in kids(t)])
        k = val(t, 'Tag')
        if k in texts:
            bad('text key %s defined twice' % k)
        texts[k] = val(t, 'English')
used = collections.Counter()

other_keys, other_types, other_art = set(), set(), set()


def own(f):
    """A file of this batch (the real SR folder, or the folder under test)."""
    a = os.path.abspath(f).lower()
    return any(a.startswith(os.path.abspath(d).lower() + os.sep) for d in (SR_DIR, OUT))


for f in glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    if not own(f):
        for t in parse(f).iter():
            if ln(t) == 'TEXT':
                other_keys.add(val(t, 'Tag'))
for f in glob.glob(os.path.join(STAGING, '*', 'Modules', 'Horizons', '*.xml')):
    if own(f):
        continue
    for el in parse(f).iter():
        if ln(el) and ln(el).endswith('Info') and val(el, 'Type'):
            other_types.add(val(el, 'Type'))
for f in glob.glob(os.path.join(STAGING, '*', 'art_requests_*.tsv')):
    if not own(f):
        for line in open(f, encoding='utf-8', errors='replace'):
            other_art.add(line.split('\t')[0].strip().lower())
agt = os.path.join(HZ, 'survey', 'all_gametext_tags.txt')
if os.path.isfile(agt):
    for line in open(agt, encoding='utf-8', errors='replace'):
        other_keys.add(line.split('\t')[0].strip())
for k in texts:
    if k in other_keys:
        bad('text key %s already exists in the mod or another staged batch' % k)


def schema_order(name):
    src = open(os.path.join(XMLD, 'Schema', 'C2C_CIV4EventSchema.xml'), encoding='utf-8', errors='replace').read()
    m = re.search(r'<ElementType name="%s"[^>]*>(.*?)</ElementType>' % name, src, re.S)
    return re.findall(r'<element type="(\w+)"', m.group(1))


ev_order, tr_order = schema_order('EventInfo'), schema_order('EventTriggerInfo')


def check_order(el, order, name):
    tags = [ln(c) for c in kids(el)]
    if any(t not in order for t in tags):
        bad('%s: tag(s) not in the schema: %s' % (name, [t for t in tags if t not in order]))
        return
    idx = [order.index(t) for t in tags]
    if idx != sorted(idx):
        bad('%s: child tags are not in schema order' % name)
    if len(set(tags)) != len(tags):
        bad('%s: duplicate child tag' % name)


# ------------------------------------------------------------------ trophies
TROPHY = collections.OrderedDict()
CONTINUOUS = ('PrereqTech', 'TechTypes', 'ObsoleteTech', 'Bonus', 'PrereqBonuses', 'PrereqAndBonus', 'PrereqOrBonuses',
              'PrereqVicinityBonus', 'PrereqOrVicinityBonuses', 'PrereqRawVicinityBonus', 'iPrereqPopulation',
              'iMaxPopAllowed', 'bPrereqPower', 'bFreshWater', 'bPrereqWar', 'bRequiresActiveCivics', 'PrereqOrCivics',
              'PrereqAndCivics', 'ReligionType', 'PrereqReligion', 'StateReligion', 'ReplacementBuildings',
              'iNumPopulationEmployed', 'bAutoBuild', 'FreeBuilding', 'iHurryCostModifier', 'PrereqInCityBuildings',
              'PrereqOrBuildings', 'PrereqAmountBuildings', 'iMaxGlobalInstances', 'iMaxPlayerInstances', 'MovieDefineTag',
              'SpecialBuildingType', 'PrereqOrTerrain', 'ConstructCondition', 'bWater', 'bRiver', 'NewCityFree')
ALL_CATS = ['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
            'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
for b in BLDG.iter():
    if ln(b) != 'BuildingInfo':
        continue
    t = val(b, 'Type')
    TROPHY[t] = b
    if t in BUILDINGS_RAW or t in other_types:
        bad('%s: building Type collides with the mod or another staged batch' % t)
    if val(b, 'iCost') != '-1':
        bad('%s: iCost must be -1 (no city may build a trophy)' % t)
    for tag in CONTINUOUS:
        if has(b, tag):
            bad('%s: <%s> on a trophy (no build path, no condition that can switch it off)' % (t, tag))
    if val(b, 'iConquestProb') != '100' or val(b, 'bNukeImmune') != '1':
        bad('%s: iConquestProb 100 and bNukeImmune 1 required' % t)
    cats = leaves(b, 'MapCategoryTypes', 'MapCategoryType')
    if cats not in (['MAPCATEGORY_EARTH'], ALL_CATS):
        bad('%s: MapCategoryTypes must be EARTH, or EARTH plus every space category' % t)
    if val(b, 'ArtDefineTag') != 'ART_DEF_' + t:
        bad('%s: ArtDefineTag' % t)
    for tag, suf in (('Description', ''), ('Civilopedia', '_PEDIA'), ('Strategy', '_STRATEGY')):
        k = val(b, tag)
        used[k] += 1
        if k != 'TXT_KEY_%s%s' % (t, suf) or k not in texts:
            bad('%s: <%s> key %s missing or misnamed' % (t, tag, k))
    for uc in leaves(b, 'UnitCombatFreeExperiences', 'UnitCombatType'):
        if uc not in COMBATS:
            bad('%s: unknown unit combat %s' % (t, uc))
    gpu = val(b, 'GreatPeopleUnitType')
    if gpu and gpu not in UNITS:
        bad('%s: unknown great person %s' % (t, gpu))
    if ival(b, 'iHappiness') > 4 or ival(b, 'iGlobalHappiness') > 2 or ival(b, 'iTradeRoutes') > 2 \
            or ival(b, 'iGreatPeopleRateChange') > 4:
        bad('%s: an effect above the World Wonder envelope of this pack' % t)
print('trophies: %d' % len(TROPHY))

# ------------------------------------------------------------------ events
events = collections.OrderedDict()
FORBIDDEN = ('PythonCallback', 'PythonExpireCheck', 'PythonCanDo', 'PythonHelp', 'EventTimes', 'Properties',
             'PropertiesAllCities', 'CommerceModifiers', 'YieldModifiers', 'BuildingCommerceModifiers', 'iFood',
             'iFoodPercent', 'BuildingExtraHappies', 'BuildingExtraHealths', 'Tech', 'TechFlavors', 'iTechPercent',
             'iTechCostPercent', 'iGold', 'iRandomGold', 'iCulture', 'iPopulationChange', 'iHurryAnger', 'iRevoltTurns',
             'bDeclareWar', 'PrereqTech', 'UnitName', 'LocalInfoText', 'WorldNewsTexts')
for e in EVTS.iter():
    if ln(e) != 'EventInfo':
        continue
    typ = val(e, 'Type')
    if typ in events:
        bad('event %s defined twice' % typ)
    if typ in other_types or typ in LIVE_EVENTS:
        bad('event %s collides with the mod or another staged batch' % typ)
    events[typ] = e
    check_order(e, ev_order, typ)
    for tag in FORBIDDEN:
        if has(e, tag):
            bad('%s: forbidden tag <%s>' % (typ, tag))
    if val(e, 'Description') != 'TXT_KEY_' + typ:
        bad('%s: Description key is %s' % (typ, val(e, 'Description')))
    for k in ('Description', 'QuestFailText'):
        v = val(e, k)
        if v:
            used[v] += 1
            if v not in texts:
                bad('%s: text key %s is not defined' % (typ, v))
    if re.search(r'_DONE_\d$', typ) and val(e, 'bGlobal') != '1':
        bad('%s: every done event must be global (its ClearEvents must reach every civilization, CvPlayer.cpp '
            '21862-21868)' % typ)
    if not val(e, 'Button') or val(e, 'iAIValue') is None:
        bad('%s: Button / iAIValue' % typ)


def chances(e, block):
    out = []
    for c in e:
        if ln(c) == block:
            for ch in kids(c):
                out.append((val(ch, 'Event'), ival(ch, 'iEventChance')))
    return out


def costless(e):
    """Rule 9: no gold, tech, culture, population, anger; no building the city might have; no follow-up with a cost."""
    if has(e, 'Building') or ival(e, 'iGold') < 0 or has(e, 'iTechPercent') or has(e, 'PrereqTech') \
            or has(e, 'iCulture') or ival(e, 'iPopulationChange') < 0 or has(e, 'iHurryAnger'):
        return False
    for fe, pc in chances(e, 'AdditionalEvents'):
        f = events.get(fe)
        if f is None or has(f, 'Building') or ival(f, 'iGold') < 0:
            return False
    return True


# ------------------------------------------------------------------ triggers
trig = collections.OrderedDict()
for t in TRIG.iter():
    if ln(t) == 'EventTriggerInfo':
        trig[val(t, 'Type')] = t
        check_order(t, tr_order, val(t, 'Type'))
        if val(t, 'Type') in other_types:
            bad('trigger %s collides with another staged batch' % val(t, 'Type'))
if len(trig) != 2 * len(RACES):
    bad('%d triggers, expected %d' % (len(trig), 2 * len(RACES)))

PLOT_TAGS = ('iNumPlotsRequired', 'bOwnPlot', 'iPlotType', 'FeaturesRequired', 'TerrainsRequired', 'ImprovementsRequired',
             'BonusesRequired', 'RoutesRequired', 'bUnitsOnPlot', 'UnitsRequired', 'iNumUnits', 'bPickCity',
             'bPickOtherPlayerCity', 'bPickPlayer', 'ObsoleteTechs', 'iMinPopulation', 'bRecurring', 'OrPreReqs')
granted = collections.defaultdict(list)
offered, reached = set(), set()
summary = []
mapgen = open(os.path.join(ASSETS, 'Python', 'CvMapGeneratorUtil.py'), encoding='utf-8', errors='replace').read()
solmap = open(os.path.join(MOD, 'PrivateMaps', 'C2C_Sol.py'), encoding='utf-8', errors='replace').read()

for name, spec in RACES.items():
    T1, T2 = 'EVENTTRIGGER_HZ_SR_' + name, 'EVENTTRIGGER_HZ_SR_%s_DONE' % name
    OPEN, QUEST = 'EVENT_HZ_SR_%s_OPEN' % name, 'EVENT_HZ_SR_%s_QUEST' % name
    if T1 not in trig or T2 not in trig:
        bad('%s: opening or done trigger missing' % name)
        continue
    t1, t2 = trig[T1], trig[T2]
    # --- shared trigger rules
    for t, typ, art in ((t1, T1, 'hz_sr_%s' % name.lower()), (t2, T2, 'hz_sr_%s_done' % name.lower())):
        if val(t, 'iPercentGamesActive') != '100' or val(t, 'iWeight') != '-1':
            bad('%s: iPercentGamesActive 100 and iWeight -1 required' % typ)
        # the base game's quest shape (review finding 6): the opener is each civilization's own, the done trigger global
        if typ == T1 and val(t, 'bGlobal') not in (None, '0'):
            bad('%s: an opening trigger must not be global (each civilization joins the race on its own)' % typ)
        if typ == T2 and val(t, 'bGlobal') != '1':
            bad('%s: a done trigger must be global (it fires for the winner and then for nobody)' % typ)
        if val(t, 'EventArt') != 'Art/Event_Images/Horizons/%s.dds' % art:
            bad('%s: EventArt %s' % (typ, val(t, 'EventArt')))
        if leaves(t, 'TriggerTexts', 'Era') != ['NONE']:
            bad('%s: one TriggerText with Era NONE' % typ)
        news = leaves(t, 'WorldNewsTexts', 'Text')
        body = leaves(t, 'TriggerTexts', 'Text')
        want_news = ['TXT_KEY_EVENTTRIGGER_HZ_SR_%s_DONE' % name] if typ == T2 else []
        want_body = 'TXT_KEY_EVENT_TRIGGER_HZ_SR_%s%s_1' % (name, '_DONE' if typ == T2 else '')
        if typ == T1 and news:
            bad('%s: no world news on an opening trigger (every civilization joining would be announced to all)' % typ)
        elif news != want_news or body != [want_body]:
            bad('%s: text keys %s %s' % (typ, news, body))
        for k in news + body:
            used[k] += 1
            if k not in texts:
                bad('%s: text key %s not defined' % (typ, k))
        for x in leaves(t, 'AndPreReqs', 'PrereqTech') + leaves(t, 'OrPreReqs', 'PrereqTech'):
            if not tech_ok(x):
                bad('%s: tech %s missing or disabled' % (typ, x))
        for tag in ('PythonCanDo', 'PythonCallback', 'PythonCanDoCity', 'PythonCanDoUnit', 'iNumBuildingsGlobal',
                    'iNumUnitsGlobal', 'bTeam', 'bPickPlayer'):
            if has(t, tag):
                bad('%s: forbidden tag <%s>' % (typ, tag))
    # --- opening trigger
    for tag in PLOT_TAGS:
        if has(t1, tag):
            bad('%s: opening trigger must carry no city, plot, unit or obsolete condition (<%s>)' % (T1, tag))
    if val(t1, 'bShowPlot') != '0':
        bad('%s: bShowPlot 0 required (no plot)' % T1)
    ot = leaves(t1, 'AndPreReqs', 'PrereqTech')
    if len(ot) != 1:
        bad('%s: exactly one opening tech expected' % T1)
    elif tech_ok(ot[0]) and val(TECHS[ot[0]], 'Era') != spec['era']:
        bad('%s: opening tech %s is in %s, expected %s' % (T1, ot[0], val(TECHS[ot[0]], 'Era'), spec['era']))
    if leaves(t1, 'Events', 'Event') != [OPEN]:
        bad('%s: its only choice must be %s' % (T1, OPEN))
    gate = leaves(t1, 'BuildingsRequired', 'Building')
    if spec.get('sol'):
        gtype, gname = spec['gate']
        if len(gate) != 1 or val(t1, 'iNumBuildings') != '1':
            bad('%s: a Sol race needs exactly one gate building with iNumBuildings 1' % T1)
        elif gate[0] != gtype:
            bad('%s: gate %s, expected %s' % (T1, gate[0], gtype))
        else:
            gb = BUILDINGS_RAW.get(gate[0])
            gcats = mleaves(gb, 'MapCategoryTypes', 'MapCategoryType') if gb is not None else []
            if gb is None or not gcats or 'MAPCATEGORY_EARTH' in gcats:
                bad('%s: gate %s is not a building that exists only in space (%s)' % (T1, gate[0], gcats))
            if live_name(gtype) != gname:
                bad('%s: the game calls %s "%s", not "%s"' % (name, gtype, live_name(gtype), gname))
        # review finding 3: these races also run on the shipped space maps (the player's Snofru map), not on C2C_Sol only
        want = 'Space maps only: the race opens for a civilization when it owns a %s.' % gname
        if want not in texts.get('TXT_KEY_EVENT_HZ_SR_%s_QUEST' % name, ''):
            bad('%s: quest line does not say "%s"' % (name, want))
    elif gate:
        bad('%s: an Earth race must open on its tech alone' % T1)
    # --- OPEN and QUEST
    eo, eq = events.get(OPEN), events.get(QUEST)
    if eo is None or eq is None:
        bad('%s: OPEN or QUEST event missing' % name)
        continue
    offered.add(OPEN)
    # the opening pattern (review finding 6, approved 2026-11-12): opener -> OPEN (not global, no effect, always
    # doable) -> AdditionalEvents = exactly the quest (not global) at 100, one level deep. After a win canDoEvent
    # refuses the quest and applyEvent skips the follow-up (22172-22183): a late joiner gets the story and nothing else.
    if val(eo, 'bGlobal') not in (None, '0'):
        bad('%s: the OPEN event must not be global (each civilization joins the race on its own)' % OPEN)
    if chances(eo, 'AdditionalEvents') != [(QUEST, 100)] or has(eo, 'ClearEvents') or has(eo, 'bPickCity') \
            or has(eo, 'bQuest'):
        bad('%s: must only apply %s at 100 (AdditionalEvents), with no city effect' % (OPEN, QUEST))
    if [ln(c) for c in kids(eo)] != ['Type', 'Description', 'AdditionalEvents', 'Button', 'iAIValue']:
        bad('%s: unexpected tags %s' % (OPEN, [ln(c) for c in kids(eo)]))
    if not costless(eo):
        bad('%s: the opening trigger\'s only choice must cost nothing (rule 9)' % OPEN)
    reached.add(QUEST)
    if val(eq, 'bQuest') != '1' or not val(eq, 'QuestFailText') or val(eq, 'QuestFailText') != 'TXT_KEY_EVENT_HZ_SR_%s_FAIL' % name:
        bad('%s: bQuest 1 and QuestFailText required' % QUEST)
    if val(eq, 'bGlobal') not in (None, '0'):
        bad('%s: the quest must not be global (each quest-log line under the civilization\'s own trigger ID)' % QUEST)
    elif [ln(c) for c in kids(eq)] != ['Type', 'Description', 'QuestFailText', 'bQuest', 'Button', 'iAIValue']:
        bad('%s: a quest event carries no effects (%s)' % (QUEST, [ln(c) for c in kids(eq)]))
    # --- done trigger
    if leaves(t2, 'PrereqEvents', 'Event') != [QUEST]:
        bad('%s: PrereqEvents must be exactly %s' % (T2, QUEST))
    if has(t2, 'ObsoleteTechs') or has(t2, 'bRecurring') or has(t2, 'bOwnPlot'):
        bad('%s: no ObsoleteTechs, bRecurring or bOwnPlot on a done trigger' % T2)
    pick = val(t2, 'bPickCity') == '1'
    plots = ival(t2, 'iNumPlotsRequired')
    if not pick and plots < 1:
        bad('%s: no city in the trigger data (needs bPickCity or a picked plot)' % T2)
    if pick and plots > 0:
        bad('%s: a city race must not search plots - the DLL tests one random qualifying city per turn and only then '
            'its plots (CvPlayer.cpp 20956-20976; review finding 5)' % T2)
    if pick and val(t2, 'bShowPlot') != '0':
        bad('%s: a city race shows no plot' % T2)
    choices = leaves(t2, 'Events', 'Event')
    if choices != ['EVENT_HZ_SR_%s_DONE_%d' % (name, i) for i in (1, 2, 3)]:
        bad('%s: choices %s' % (T2, choices))
    free = []
    trophies = []
    for i, en in enumerate(choices):
        e = events.get(en)
        if e is None:
            bad('%s: %s not defined' % (T2, en))
            continue
        offered.add(en)
        if chances(e, 'ClearEvents') != [(QUEST, 100)]:
            bad('%s: must clear exactly %s at 100' % (en, QUEST))
        if has(e, 'AdditionalEvents'):
            bad('%s: a done choice opens nothing' % en)
        if costless(e) and not has(e, 'bPickCity'):
            free.append(i + 1)
        if has(e, 'Building'):
            if val(e, 'bPickCity') != '1' or val(e, 'iBuildingChange') != '1':
                bad('%s: a building grant needs bPickCity 1 and iBuildingChange 1' % en)
            trophies.append(val(e, 'Building'))
            granted[val(e, 'Building')].append(en)
        if has(e, 'FreeUnit'):
            u = val(e, 'FreeUnit')
            if u not in UNITS or val(e, 'bPickCity') != '1' or val(e, 'iNumFreeUnits') != '1':
                bad('%s: free unit %s must exist and be granted with bPickCity 1, iNumFreeUnits 1' % (en, u))
            elif UNITS[u].combat != 'UNITCOMBAT_PRODIGY':
                bad('%s: free unit %s is not a great person (UNITCOMBAT_PRODIGY)' % (en, u))
    if not free:
        bad('%s: no choice that costs nothing and needs no city (rule 9)' % T2)
    if len(trophies) != 1 or trophies[0] not in TROPHY:
        bad('%s: exactly one choice must grant one of this batch\'s trophies (%s)' % (T2, trophies))
    # --- goal: units
    units = leaves(t2, 'UnitsRequired', 'UnitType')
    terr = leaves(t2, 'TerrainsRequired', 'TerrainType')
    feat = leaves(t2, 'FeaturesRequired', 'FeatureType')
    ptype = val(t2, 'iPlotType')
    if spec['line']:
        if val(t2, 'iNumUnits') != '1':
            bad('%s: UnitsRequired needs iNumUnits 1' % T2)
        terrains = terr or spec.get('terrains', [])
        exp = expected_units(spec['line'], terrains, feat[0] if feat else None, ptype, spec.get('route', []),
                             spec.get('water', False))
        missing, extra = exp - set(units), set(units) - exp
        if missing:
            bad('%s: units of the line that can reach the goal but are not listed: %s' % (T2, sorted(missing)))
        if extra:
            bad('%s: listed units that cannot reach the goal or are not of the line: %s' % (T2, sorted(extra)))
        if len(set(units)) != len(units):
            bad('%s: duplicate unit in UnitsRequired' % T2)
        if spec['line'] != 'aircraft':
            if val(t2, 'bUnitsOnPlot') != '1' or plots != 1:
                bad('%s: a unit race needs bUnitsOnPlot 1 and iNumPlotsRequired 1' % T2)
            if pick:
                bad('%s: a unit race must not pick a city - bPickCity limits the plot search to that city\'s radius '
                    '(CvPlayer.cpp 20967-20976); without it the whole map is searched and the nearest city recorded'
                    % T2)
        elif has(t2, 'bUnitsOnPlot'):
            bad('%s: the aircraft may be anywhere (no bUnitsOnPlot)' % T2)
    elif units:
        bad('%s: unexpected UnitsRequired' % T2)
    if ptype is not None and ptype != '0':
        bad('%s: iPlotType %s (only 0 = peak is used)' % (T2, ptype))
    if spec.get('goal_terrains'):
        if sorted(terr) != sorted(spec['goal_terrains']) or ptype != '0':
            bad('%s: goal terrains %s, iPlotType %s - expected a Peak on %s (review finding 2: the player\'s map has '
                'no peak on Tundra, Permafrost or Ice)' % (name, terr, ptype, spec['goal_terrains']))
        q = texts.get('TXT_KEY_EVENT_HZ_SR_%s_QUEST' % name, '')
        for x in spec['goal_terrains']:
            if not live_name(x) or not re.search(r'\b%s\b' % re.escape(live_name(x)), q):
                bad('%s: the quest line does not name %s ("%s" in the game)' % (name, x, live_name(x)))
    if ptype == '0' and spec['line'] != 'climbers':
        bad('%s: iPlotType on a race that is not the summit race' % T2)
    # --- goal: terrains and features exist on real maps
    for x in terr:
        if x not in TERRAINS:
            bad('%s: unknown terrain %s' % (T2, x))
    for x in feat:
        if x not in FEATURES:
            bad('%s: unknown feature %s' % (T2, x))
    if spec.get('sol'):
        for x in terr + feat:
            if not re.search(r'["\']%s["\']' % x, solmap):
                bad('%s: %s is never placed by PrivateMaps/C2C_Sol.py' % (T2, x))
    else:
        generated = [x for x in terr if x in mapgen or x == 'TERRAIN_ICE' and 'terrainIce' in mapgen]
        if terr and not generated:
            bad('%s: none of %s is generated by the C2C map utilities' % (T2, terr))
        if feat and 'FEATURE_ICE' in feat and 'featureIce' not in mapgen:
            bad('%s: FEATURE_ICE is not placed by the C2C feature generator' % T2)
        notes.append('%s: goal terrains generated on every C2C map script: %s%s' % (
            name, generated or '-', (' (+ %s on C2C_World only)' % [x for x in terr if x not in generated]) if
            [x for x in terr if x not in generated] else ''))
    # --- goal: buildings
    req = leaves(t2, 'BuildingsRequired', 'Building')
    if req and val(t2, 'iNumBuildings') != '1':
        bad('%s: BuildingsRequired without iNumBuildings 1' % T2)
    for b in req:
        e = BUILDINGS_RAW.get(b)
        if e is None:
            bad('%s: required building %s does not exist' % (T2, b))
            continue
        pt = mval(e, 'PrereqTech')
        if pt and not tech_ok(pt):
            bad('%s: required building %s is dead (tech %s)' % (T2, b, pt))
        for r in mleaves(e, 'ReplacementBuildings', 'BuildingType'):
            if r not in req and (name, b, r) not in REPLACED_OK:
                bad('%s: %s is replaced by %s, which the goal does not list' % (T2, b, r))
    for x in leaves(t2, 'AndPreReqs', 'PrereqTech'):
        if spec.get('goal_era') and tech_ok(x) and val(TECHS[x], 'Era') != spec['goal_era']:
            bad('%s: goal tech %s not in %s' % (T2, x, spec['goal_era']))
    summary.append((name, ot[0] if ot else '?', len(units), pick, plots, gate))

for en in events:
    if en not in offered and en not in reached:
        bad('%s: event is neither a choice nor reached by AdditionalEvents' % en)
for b in TROPHY:
    if len(granted.get(b, [])) != 1:
        bad('trophy %s is granted by %d choices (want exactly one)' % (b, len(granted.get(b, []))))
if len(TROPHY) != len(RACES):
    bad('%d trophies for %d races' % (len(TROPHY), len(RACES)))
# one level deep: nothing reached through AdditionalEvents has its own AdditionalEvents
for en in reached:
    if en in events and has(events[en], 'AdditionalEvents'):
        bad('%s: AdditionalEvents chain deeper than one level' % en)

# ------------------------------------------------------------------ DLL facts the pattern relies on
def src(fn):
    return open(os.path.join(SRC, fn), encoding='latin-1').read()


def body_of(code, signature):
    i = code.find(signature)
    if i < 0:
        return None
    j = code.find('{', i)
    depth, k = 0, j
    while k < len(code):
        if code[k] == '{':
            depth += 1
        elif code[k] == '}':
            depth -= 1
            if depth == 0:
                return code[j:k + 1]
        k += 1
    return None


dll = []
pl = src('CvPlayer.cpp')
seo = body_of(pl, 'void CvPlayer::setEventOccured(')
if seo and 'addQuestMessage' in seo and 'isGlobal()' in seo and 'setEventOccured(eEvent, kEventTriggered, false)' in seo:
    dll.append('setEventOccured: a quest goes into the quest log, and a global event is set for every player')
else:
    bad('DLL: setEventOccured global/quest handling not found')
stf = body_of(pl, 'void CvPlayer::setTriggerFired(')
if stf and 'kTrigger.isGlobal()' in stf and 'setTriggerFired(kTriggeredData, false, false)' in stf and 'm_szGlobalText' in stf:
    dll.append('setTriggerFired: a global trigger is marked fired for every player; world news to everyone who has met')
else:
    bad('DLL: setTriggerFired global handling not found')
ae = body_of(pl, 'void CvPlayer::applyEvent(')
if ae and 'resetEventOccured((EventTypes)iEvent, j != getID())' in ae and 'getAdditionalEventChance' in ae \
        and 'applyEvent((EventTypes)iEvent, iEventTriggeredId, false)' in ae and 'pCity->applyEvent(eEvent, pTriggeredData)' in ae:
    dll.append('applyEvent: a global done event\'s ClearEvents reset every civilization\'s own quest (fail text to all '
               'but the winner); AdditionalEvents apply at once; city effects go to the trigger data\'s city')
else:
    bad('DLL: applyEvent clear / follow-up / city dispatch not as expected')
if ae and 'iFollowupChance > 0 && canDoEvent((EventTypes)iEvent, *pTriggeredData)' in ae:
    dll.append('applyEvent: an AdditionalEvents follow-up is applied only if canDoEvent allows it - a civilization that '
               'joins after the race is won gets OPEN and its story, the quest is skipped, nothing leaks')
else:
    bad('DLL: AdditionalEvents are no longer gated by canDoEvent (a late joiner would get a dead quest)')
itd = body_of(pl, 'EventTriggeredData* CvPlayer::initTriggeredData(')
if itd and 'GC.getMap().findCity(pPlot->getX(), pPlot->getY(), getID(), NO_TEAM, false)' in itd \
        and 'for (int iPlot = 0; iPlot < GC.getMap().numPlots(); ++iPlot)' in itd \
        and 'pickTriggerUnit(eEventTrigger, pPlot, kTrigger.isUnitsOnPlot())' in itd:
    dll.append('initTriggeredData: without bPickCity a plot trigger searches the whole map and records the nearest own '
               'city; units are picked with bUnitsOnPlot')
else:
    bad('DLL: initTriggeredData plot / nearest-city / unit logic not as expected')
cde = body_of(pl, 'bool CvPlayer::canDoEvent(')
if cde and 'kEvent.isQuest()' in cde and 'isTriggerFired((EventTriggerTypes)iTrigger)' in cde:
    dll.append('canDoEvent: a quest cannot be applied once a non-recurring trigger that needs it has fired - the '
               'global done trigger is fired for everybody the moment a race is won')
else:
    bad('DLL: canDoEvent quest check not found')
cee = body_of(pl, 'bool CvPlayer::checkExpireEvent(')
if cee and 'm_iCityId != -1' in cee and 'm_iUnitId != -1' in cee and 'getNumObsoleteTechs' in cee:
    dll.append('checkExpireEvent: a quest dies only with its trigger\'s city, unit, other player or obsolete tech - '
               'the opening triggers record none of them')
else:
    bad('DLL: checkExpireEvent conditions not as expected')
iig = body_of(pl, 'void CvPlayer::initInGame(')
if iig and 'getEventOccured((EventTypes)iI, true)' in iig and 'kTrigger.isGlobal()' in iig \
        and 'setTriggerFired( *pEvent, false, false )' in iig:
    dll.append('initInGame: a civilization created later inherits "fired" for every global trigger whose event any '
               'player still holds (expired included) - the kept global DONE events stop it from winning a race that '
               'is already won; the opening triggers are its own and fire when it learns the techs')
else:
    bad('DLL: initInGame global-trigger inheritance not found')
geo = body_of(pl, 'const EventTriggeredData* CvPlayer::getEventOccured(')
exe = body_of(pl, 'void CvPlayer::expireEvent(')
dev = body_of(pl, 'void CvPlayer::doEvents(')
if geo and 'm_bExpired && !bIncludeExpiredEvents' in geo and exe and 'kTriggeredData.m_bExpired = true' in exe \
        and 'erase(it)' not in exe.replace('m_listGameMessages.erase(it)', '') and dev \
        and 'expireEvent(it->first, it->second, true)' in dev and 'resetEventOccured' not in dev:
    dll.append('doEvents / expireEvent / getEventOccured: a non-quest event that expires after two turns is only '
               'flagged, never erased (only ClearEvents erase), and initInGame asks for expired events too - so '
               'the global DONE events stay visible to it for the rest of the game')
else:
    bad('DLL: expired events are no longer kept (the DONE events would vanish after two turns)')
sta = body_of(pl, 'void CvPlayer::setTurnActive(')
if sta and 'Moved AI turn processing to the START of the turn' in sta and 'doTurn();' in sta:
    dll.append('setTurnActive: each player\'s doTurn, and with it doEvents, runs at the start of its own turn - in a '
               'single-player game the human answers a done popup before any AI acts, so a race has one winner')
else:
    bad('DLL: doTurn no longer runs at the start of each player\'s turn (re-check the notes on ties)')
if dev and 'if (iWeight == -1)' in dev and 'trigger((EventTriggerTypes)i)' in dev:
    dll.append('doEvents: an iWeight -1 trigger is tried every turn outside the random roll')
else:
    bad('DLL: doEvents -1 handling not found')
pt = src('CvPlot.cpp')
pct = body_of(pt, 'bool CvPlot::canTrigger(')
if pct and 'kTrigger.isUnitsOnPlot()' in pct and 'getTerrainType()' in pct and 'getPlotType() != kTrigger.getPlotType()' in pct:
    dll.append('CvPlot::canTrigger: plot type, feature, terrain lists and "one of the player\'s listed units on the plot"')
else:
    bad('DLL: CvPlot::canTrigger not as expected')
cu = src('CvUnit.cpp')
gtv = body_of(cu, 'int CvUnit::getTriggerValue(')
if gtv and 'getUnitType() == kTrigger.getUnitRequired(i)' in gtv:
    dll.append('CvUnit::getTriggerValue: the unit type must be one of UnitsRequired')
else:
    bad('DLL: CvUnit::getTriggerValue not as expected')
ci = src('CvCity.cpp')
cae = body_of(ci, 'bool CvCity::canApplyEvent(')
cappl = body_of(ci, 'void CvCity::applyEvent(')
if cae and 'hasBuilding((BuildingTypes)kEvent.getBuilding())' in cae and 'canConstruct' not in cae and cappl \
        and 'changeHasBuilding(eventBuilding, kEvent.getBuildingChange() > 0)' in cappl and 'initUnit(eUnit' in cappl:
    dll.append('CvCity::canApplyEvent / applyEvent: the trophy is granted with no cost or construction test; a free '
               'great person is created in the city')
else:
    bad('DLL: city grant path not as expected')
bi = src('CvBuildingInfo.cpp')
if 'GetOptionalChildXmlValByName(&m_iProductionCost, L"iCost", -1)' in bi:
    dll.append('CvBuildingInfo::read: iCost -1 is the "cannot be built" default of 698 live buildings')
else:
    bad('DLL: iCost default not found')
iab = body_of(ci, 'bool CvCity::isActiveBuilding(')
if iab and 'isDisabledBuilding' in iab:
    dll.append('CvCity::isActiveBuilding: a replaced or switched-off building does not count for BuildingsRequired')
else:
    bad('DLL: isActiveBuilding not as expected')

# ------------------------------------------------------------------ text
PH = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')


def kind_of(k):
    if re.match(r'^TXT_KEY_EVENTTRIGGER_HZ_SR_\w+_DONE$', k):
        return 'done_news', {'%s1_civ_adjective', '%s2_city'}, (10, 40)
    if k.startswith('TXT_KEY_EVENTTRIGGER_HZ_SR_'):
        return 'open_news', {'%s1_civ_adjective'}, (10, 40)
    if re.match(r'^TXT_KEY_EVENT_TRIGGER_HZ_SR_\w+_DONE_1$', k):
        return 'done_body', {'%s2_city'}, (40, 90)
    if k.startswith('TXT_KEY_EVENT_TRIGGER_HZ_SR_'):
        return 'open_body', set(), (40, 90)
    if k.endswith('_QUEST'):
        return 'quest', set(), (20, 80)
    if k.endswith('_FAIL'):
        return 'fail', set(), (8, 30)
    if k.startswith('TXT_KEY_EVENT_HZ_SR_'):
        return 'button', set(), (2, 14)
    if k.startswith('TXT_KEY_BUILDING_HZ_'):
        if k.endswith('_PEDIA'):
            return 'pedia', set(), (90, 160)
        if k.endswith('_STRATEGY'):
            return 'strategy', set(), (8, 45)
        return 'name', set(), (1, 6)
    return None, None, None


for k, eng in texts.items():
    if used[k] == 0:
        bad('text key %s is never referenced' % k)
    kind, allowed, (lo, hi) = (lambda r: (r[0], r[1], r[2] or (0, 0)))(kind_of(k))
    if kind is None:
        bad('text key %s does not follow the naming scheme' % k)
        continue
    ph = set(PH.findall(eng))
    if ph - allowed:
        bad('%s: placeholders %s not valid in %s text' % (k, sorted(ph - allowed), kind))
    if '%' in PH.sub('', eng):
        bad('%s: bare percent sign' % k)
    for ch in '<>&"':
        if ch in eng:
            bad('%s: character %r' % (k, ch))
    stripped = eng.replace('[PARAGRAPH:1]', ' ') if kind == 'quest' else eng
    if '[' in stripped or ']' in stripped:
        bad('%s: markup other than the quest line\'s [PARAGRAPH:1]' % k)
    if kind == 'quest' and eng.count('[PARAGRAPH:1]') != 1:
        bad('%s: quest line must read Title[PARAGRAPH:1]Goal' % k)
    n = len(stripped.split())
    if not (lo <= n <= hi):
        bad('%s: %s has %d words (want %d-%d)' % (k, kind, n, lo, hi))
    if kind == 'button' and not eng.endswith('.'):
        bad('%s: button without closing full stop' % k)
    if kind == 'strategy' and re.search(r'\d', eng):
        bad('%s: strategy quotes a number' % k)
    if kind == 'done_body' and '%s2_city' not in eng:
        bad('%s: done popup does not name the city' % k)

np_ = os.path.join(HZ, 'tools', 'hz_names.json')
if os.path.exists(np_):
    allnames = json.load(open(np_, encoding='utf-8'))

    def norm(s):
        s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
        s = re.sub(r'^(the|le|la) ', '', s)
        return re.sub(r'[^a-z0-9]+', ' ', s).strip()
    for b in TROPHY:
        nm = texts.get('TXT_KEY_' + b, '')
        # keys of this batch itself do not count (hz_names.json may be rebuilt after SR is installed)
        users = [k for k in allnames.get(norm(nm), []) if not k.startswith('TXT_KEY_' + b)
                 and not k.startswith('TXT_KEY_EVENT_HZ_SR_') and not k.startswith('TXT_KEY_EVENTTRIGGER_HZ_SR_')
                 and not k.startswith('TXT_KEY_EVENT_TRIGGER_HZ_SR_')]
        if users:
            bad('%s: English name "%s" is already used in the mod by %s' % (b, nm, users[:3]))

# ------------------------------------------------------------------ art requests
lines = open(ART_PATH, encoding='ascii').read().rstrip('\n').split('\n')
if lines[0] != 'id\tkind\ttitle\tsubject\tnotes\titem':
    bad('art_requests_SR.tsv header is %r' % lines[0])
rows = [l.split('\t') for l in lines[1:]]
want_ev = []
for name in RACES:
    want_ev += ['hz_sr_%s' % name.lower(), 'hz_sr_%s_done' % name.lower()]
art_files = [val(t, 'EventArt') for t in trig.values()]
want_files = ['Art/Event_Images/Horizons/%s.dds' % i for i in want_ev]
if sorted(art_files) != sorted(want_files):
    bad('EventArt files do not match the art rows')
want_ic = [b[len('BUILDING_'):].lower() for b in TROPHY]
got_ev = [r[0] for r in rows if len(r) == 6 and r[1] == 'event' and r[5] == 'event']
got_ic = [r[0] for r in rows if len(r) == 6 and r[1] == 'icon' and r[5] == 'building']
if got_ev != want_ev:
    bad('art_requests_SR.tsv: event rows %s do not match %s' % (got_ev, want_ev))
if got_ic != want_ic:
    bad('art_requests_SR.tsv: icon rows %s do not match the trophies %s' % (got_ic, want_ic))
for r in rows:
    if len(r) != 6 or len(r[3].split()) < 15 or 'no text' not in r[4].lower():
        bad('art_requests_SR.tsv row %s: six columns, a concrete subject and a no-text note are required' % r[:2])
    if r[0] in other_art:
        bad('art id %s is already requested by another batch' % r[0])

# ------------------------------------------------------------------ report
print('races %d, triggers %d, events %d, trophies %d, text keys %d, art rows %d' % (
    len(RACES), len(trig), len(events), len(TROPHY), len(texts), len(rows)))
for name, ot, nu, pick, plots, gate in summary:
    print('  %-18s opens %-28s %s%s%s' % (name, ot, 'city goal' if pick else 'plot goal',
                                          (', %d units' % nu) if nu else '', (', gate %s' % gate[0]) if gate else ''))
print('DLL facts:')
for d in dll:
    print('  + ' + d)
for n in notes:
    print('NOTE ' + n)
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_sr: all checks passed')
