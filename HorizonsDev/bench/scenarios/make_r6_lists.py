# -*- coding: utf-8 -*-
"""Writes bench/scenarios/r6_lists.tsv for the in-game test atlas_check.py (round 6 "Atlas"): every natural wonder,
building, event trigger, event, unit, civilization and leader of the round-6 batches, with what the test has to set up
and check.  Reads the STAGED batches (HorizonsDev/staging/<B>/Modules/Horizons/*.xml); a batch that is not there yet
is reported and skipped, so the file can simply be written again whenever the staging changes.

    python bench/scenarios/make_r6_lists.py [batch ...]          (default: every round-6 batch)

Line format (tab separated):  kind  Type  era  key=value;key=value ...   (list values comma separated)
  W  one of the 46 natural wonders FIXED by ROUND6_GUIDE.md (written even when its batch is not staged yet)
  F  feature (AN, AS)      B  building        T  event trigger     E  event       U  unit
  C  civilization          L  leader          A  spirit era (derived from the AA triggers: gateway, next, spirits)
  X  expected counts of the design (kind=..;n=..), for the T1 summary
  D  a worldship's Depart case from staging/AX/py_check/table.txt (citizens taken, minimum population, memorial)
era = index into hz_refs.json "eras" (-1 = no tech)."""
import io, json, os, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(HERE))
STAGING = os.path.join(HZ, 'staging')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
ERAS = R['eras']
ALL = ['AN', 'AS', 'AB', 'AV', 'AW', 'AY', 'AP', 'AQ', 'AA', 'AO', 'AX', 'AG']
BATCHES = [a.upper() for a in sys.argv[1:]] or ALL

# ROUND6_GUIDE.md "The batches": the 46 wonders are fixed (name, body / region, guide terrains)
EARTH = [
    ('GRAND_CANYON', 'ROCKY BADLAND DESERT SCRUB'), ('MONUMENT_VALLEY', 'DESERT SCRUB BADLAND'),
    ('BEAR_LODGE', 'PLAINS GRASSLAND'), ('GIANT_SEQUOIAS', 'GRASSLAND TAIGA LUSH'),
    ('GREAT_GEYSIR', 'TUNDRA TAIGA PERMAFROST ROCKY'), ('TORRES_DEL_PAINE', 'TUNDRA TAIGA PLAINS'),
    ('SALAR_DE_UYUNI', 'SALT_FLATS DESERT'), ('IGUAZU_FALLS', 'LUSH GRASSLAND MUDDY'),
    ('PERITO_MORENO', 'TUNDRA PERMAFROST ICE TAIGA'), ('GALAPAGOS', 'COAST_TROPICAL SEA_TROPICAL'),
    ('MATTERHORN', 'TUNDRA TAIGA PERMAFROST JAGGED ROCKY'), ('MAELSTROM', 'COAST_POLAR SEA_POLAR COAST SEA'),
    ('CAPPADOCIA', 'ROCKY PLAINS BARREN'), ('TSINGY', 'SCRUB PLAINS LUSH'), ('RICHAT', 'DESERT DUNES'),
    ('DALLOL', 'SALT_FLATS DESERT'), ('SOSSUSVLEI', 'DUNES DESERT'), ('BAOBABS', 'SCRUB PLAINS'),
    ('ZHANGJIAJIE', 'LUSH GRASSLAND MUDDY'), ('ZHANGYE_DANXIA', 'ROCKY BADLAND BARREN'),
    ('KAILASH', 'JAGGED PERMAFROST TUNDRA ROCKY'), ('HA_LONG_BAY', 'COAST_TROPICAL COAST'),
    ('CHOCOLATE_HILLS', 'GRASSLAND LUSH'), ('HEAVEN_LAKE', 'TAIGA ROCKY TUNDRA'),
    ('BUNGLE_BUNGLE', 'SCRUB PLAINS BARREN'), ('TWELVE_APOSTLES', 'COAST SEA'), ('EREBUS', 'ICE PERMAFROST'),
    ('GREAT_BLUE_HOLE', 'COAST_TROPICAL SEA_TROPICAL')]
SPACE = [
    ('TYCHO', 'Moon', 'LUNAR_HIGHLAND'), ('SHACKLETON', 'Moon', 'LUNAR_HIGHLAND LUNAR_REGOLITH'),
    ('CALORIS', 'Mercury', 'MERCURY'), ('MAXWELL_MONTES', 'Venus', 'VENUS_HIGHLANDS'),
    ('OLYMPUS_MONS', 'Mars', 'MARTIAN_ROCKY MARTIAN_PLAINS MARTIAN_BARREN'),
    ('VALLES_MARINERIS', 'Mars', 'MARTIAN_ROCKY MARTIAN_BARREN MARTIAN_DESERT'), ('GREAT_RED_SPOT', 'Jupiter', 'JUPITER'),
    ('LOKI_PATERA', 'Io', 'IO'), ('CONAMARA_CHAOS', 'Europa', 'EUROPA'), ('VALHALLA', 'Callisto', 'CALLISTO'),
    ('SATURN_HEXAGON', 'Saturn', 'SATURN'), ('SHANGRI_LA', 'Titan', 'TITAN'), ('TIGER_STRIPES', 'Enceladus', 'ENCELADUS'),
    ('WUNDA', 'Umbriel', 'UMBRIEL'), ('GREAT_DARK_SPOT', 'Neptune', 'NEPTUNE'), ('TRITON_GEYSERS', 'Triton', 'TRITON'),
    ('HALLEY', 'beyond Neptune', 'OUTER_SOLAR_SYSTEM TRANSNEPTUNIAN_SPACE'),
    ('ARROKOTH', 'Kuiper belt', 'TRANSNEPTUNIAN_SPACE KUIPER_BELT_OBJECT')]
# design numbers (ROUND6_GUIDE.md); the test reports differences, it does not fail on them
EXPECT = [('F_earth', 28), ('F_space', 18), ('B_wonder_of_nature', 46), ('B_landmark_line', 7), ('T_AV', 28), ('T_AW', 18),
          ('T_AGE', 10), ('B_spirit', 30), ('C', 16), ('L', 17), ('B_AO_wonder', 6), ('U_worldship', 6)]
WATER_WORDS = ('COAST', 'SEA', 'OCEAN', 'LAKE', 'METHANE_OCEAN')


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


def kid(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def txt(el, name, default=''):
    c = kid(el, name)
    return (c.text or '').strip() if c is not None and c.text else default


def values(el, name, prefix=''):
    """every leaf text value starting with `prefix` anywhere inside the child block `name`"""
    c = kid(el, name)
    out = []
    if c is not None:
        for d in c.iter():
            if ln(d) is None:
                continue
            v = (d.text or '').strip()
            if v and v.startswith(prefix) and len(d) == 0:
                out.append(v)
    return out


def pairs(el, block, key, flag):
    """[key value] of every entry of `block` whose `flag` child is 1 (TerrainBooleans, PrereqOrFeature ...)"""
    c = kid(el, block)
    out = []
    if c is not None:
        for e in c:
            if ln(e) is None:
                continue
            k = txt(e, key)
            if k and txt(e, flag, '1') == '1':
                out.append(k)
    return out


def ints(el, block):
    c = kid(el, block)
    return [int((d.text or '0').strip() or 0) for d in c if ln(d) is not None] if c is not None else []


def freespec(e):
    """['SPECIALIST_X:n', ...] from a FreeSpecialistCounts block (events and buildings, round-6 revision)"""
    out = []
    c = kid(e, 'FreeSpecialistCounts')
    if c is not None:
        for f in c:
            if ln(f) is None:
                continue
            s, n = txt(f, 'SpecialistType'), txt(f, 'iFreeSpecialistCount', '0')
            if s and n not in ('', '0'):
                out.append('%s:%s' % (s, n))
    return out


def popmin(e):
    """smallest city population a ConstructCondition on ATTRIBUTE_POPULATION accepts ('' if none)"""
    c = kid(e, 'ConstructCondition')
    if c is None:
        return ''
    for g in c.iter():
        if ln(g) in ('Greater', 'GreaterEqual', 'Equal') and txt(g, 'AttributeType') == 'ATTRIBUTE_POPULATION':
            k = int(txt(g, 'Constant', '0') or 0)
            return str(k + 1 if ln(g) == 'Greater' else k)
    return ''


def era_of(tech):
    t = R['techs'].get(tech)
    return ERAS.index(t['era']) if t else -1


present, missing = [], []


def infos(suffix, node, batches=None):
    out = []
    for b in (batches or BATCHES):
        d = os.path.join(STAGING, b, 'Modules', 'Horizons')
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if f.endswith(suffix) and not f.lower().startswith('zdepend'):
                try:
                    root = etree.parse(os.path.join(d, f), etree.XMLParser(remove_comments=True)).getroot()
                except etree.XMLSyntaxError as e:
                    print('!!! %s: XML error %s - skipped' % (f, e))
                    continue
                out += [(b, e) for e in root.iter() if ln(e) == node]
    return out


def fmt(d):
    return ';'.join('%s=%s' % (k, ','.join(v) if isinstance(v, list) else v) for k, v in d.items() if v not in ('', [], None))


for b in BATCHES:
    (present if os.path.isdir(os.path.join(STAGING, b, 'Modules', 'Horizons')) else missing).append(b)

lines = []
for k, n in EXPECT:
    lines.append('X\t%s\t0\tn=%d' % (k, n))
for name, terr in EARTH:
    lines.append('W\tFEATURE_PLATY_HZ_NW_%s\t-1\t%s' % (name, fmt(dict(batch='AN', space='0', terr=['TERRAIN_' + t for t in terr.split()]))))
for name, body, terr in SPACE:
    lines.append('W\tFEATURE_PLATY_HZ_NW_%s\t-1\t%s' % (name, fmt(dict(batch='AS', space='1', body=body.replace(' ', '_'),
                                                                          terr=['TERRAIN_' + t for t in terr.split()]))))

def feature_art():
    """{ART_DEF_FEATURE_*: (first model file, number of models, button, source file)} from the INSTALLED art-define
    files (core + every module), then the staged ones for defines not installed yet"""
    MOD = os.path.dirname(HZ)
    files = [os.path.join(MOD, 'Assets', 'XML', 'Art', 'CIV4ArtDefines_Feature.xml')]
    for dp, dn, fn in os.walk(os.path.join(MOD, 'Assets', 'Modules')):
        files += [os.path.join(dp, f) for f in fn if f.lower().endswith('_civ4artdefines_feature.xml')]
    for b in ALL + ['_spike3d']:
        d = os.path.join(STAGING, b, 'Modules', 'Horizons')
        if os.path.isdir(d):
            files += [os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith('_civ4artdefines_feature.xml')]
    out = {}
    for f in files:
        if not os.path.isfile(f):
            continue
        try:
            root = etree.parse(f, etree.XMLParser(remove_comments=True)).getroot()
        except etree.XMLSyntaxError as e:
            print('!!! %s: XML error %s' % (f, e))
            continue
        where = 'installed' if os.path.normcase(f).startswith(os.path.normcase(os.path.join(MOD, 'Assets'))) else 'staged'
        for a in root.iter():
            if ln(a) != 'FeatureArtInfo':
                continue
            t = txt(a, 'Type')
            if t in out and out[t][4] == 'installed':
                continue
            models = [(m.text or '').strip() for m in a.iter() if ln(m) == 'ModelFile' and (m.text or '').strip()]
            out[t] = ((models or [''])[0], len(models), txt(a, 'Button'), os.path.basename(f), where)
    return out


def model_state(path):
    """'ok' (a Gamebryo / NetImmerse header), 'BADHEADER', 'missing', or 'not-in-mod' (may be in the base game or a
    packed .fpk - not checkable here)"""
    if not path:
        return 'none'
    MOD = os.path.dirname(HZ)
    p = os.path.join(MOD, 'Assets', path.replace('/', os.sep))
    if not os.path.isfile(p):
        if 'terrain/horizons' in path.lower().replace('\\', '/'):
            return 'missing'
        return 'not-in-mod'
    head = open(p, 'rb').read(40)
    if head.startswith(b'Gamebryo File Format') or head.startswith(b'NetImmerse File Format'):
        return 'ok'
    return 'BADHEADER'


ART = feature_art()

for b, e in infos('_CIV4FeatureInfos.xml', 'FeatureInfo'):
    T = txt(e, 'Type')
    terr = pairs(e, 'TerrainBooleans', 'TerrainType', 'bTerrain')
    adef = txt(e, 'ArtDefineTag')
    model, nmod, button, afile, awhere = ART.get(adef, ('', 0, '', '', 'NO ART DEFINE'))
    y = (ints(e, 'YieldChanges') + [0, 0, 0])[:3]
    d = dict(batch=b, terr=terr, y=[str(v) for v in y], peak=txt(e, 'bCountsAsPeak'), flat=txt(e, 'bRequiresFlatlands'),
             nocoast=txt(e, 'bNoCoast'), coastal=txt(e, 'bCoastalOnly'), noriver=txt(e, 'bNoRiver'),
             reqriver=txt(e, 'bRequiresRiver'), fresh=txt(e, 'bAddsFreshWater'), move=txt(e, 'iMovement'),
             imp=txt(e, 'bImpassable'), health=txt(e, 'iHealthPercent'), defense=txt(e, 'iDefense'),
             water=('1' if terr and all(any(w in t for w in WATER_WORDS) for t in terr) else ''),
             space=('1' if b == 'AS' else ''),
             art=adef, artsrc=('%s %s' % (awhere, afile)).strip(), model=model.replace(';', ','), nmodels=str(nmod),
             newmodel=('1' if 'terrain/horizons' in model.lower().replace('\\', '/') else ''), modelstate=model_state(model))
    lines.append('F\t%s\t-1\t%s' % (T, fmt(d)))

for b, e in infos('_CIV4BuildingInfos.xml', 'BuildingInfo'):
    T = txt(e, 'Type')
    techs = [txt(e, 'PrereqTech')] + values(e, 'TechTypes', 'TECH_')
    era = max([era_of(t) for t in techs if t] or [-1])
    cls = 'WW' if txt(e, 'iMaxGlobalInstances') == '1' else ('NW' if txt(e, 'iMaxPlayerInstances') == '1' else 'B')
    feat = pairs(e, 'PrereqOrFeature', 'FeatureType', 'bPrereqFeature') or values(e, 'PrereqOrFeature', 'FEATURE_')
    role = ''
    if T.startswith('BUILDING_HZ_WONDER_OF_NATURE_'):
        role = 'won'
    elif T.startswith('BUILDING_HZ_SPIRIT_'):
        role = 'spirit'
    elif b == 'AB' and len(feat) > 1:
        role = 'line'
    d = dict(batch=b, cls=cls, role=role, tech=txt(e, 'PrereqTech'), cats=values(e, 'MapCategoryTypes', 'MAPCATEGORY_'),
             feat=feat, obs=txt(e, 'ObsoleteTech'), cost=txt(e, 'iCost'),
             nocost=('1' if txt(e, 'iCost') in ('', '-1') else ''),
             incity=values(e, 'PrereqInCityBuildings', 'BUILDING_'), orb=values(e, 'PrereqOrBuildings', 'BUILDING_'),
             amount=values(e, 'PrereqAmountBuildings', 'BUILDING_'),
             bonus=([txt(e, 'Bonus')] if txt(e, 'Bonus') else []) + values(e, 'PrereqBonuses', 'BONUS_'),
             pop=(popmin(e) or txt(e, 'iPrereqPopulation') or txt(e, 'PrereqPopulation')),
             terrain=values(e, 'PrereqOrTerrain', 'TERRAIN_') + values(e, 'PrereqAndTerrain', 'TERRAIN_'),
             freespec=freespec(e))
    lines.append('B\t%s\t%d\t%s' % (T, era, fmt(d)))

for b, e in infos('_CIV4UnitInfos.xml', 'UnitInfo'):
    T = txt(e, 'Type')
    d = dict(batch=b, tech=txt(e, 'PrereqTech'), cats=values(e, 'MapCategoryTypes', 'MAPCATEGORY_'),
             bld=sorted(set(values(e, 'PrereqBuildings', 'BUILDING_') + values(e, 'PrereqAndBuildings', 'BUILDING_') +
                            values(e, 'PrereqOrBuildings', 'BUILDING_') + values(e, 'TrainCondition', 'BUILDING_'))),
             maxglobal=txt(e, 'iMaxGlobalInstances'), maxplayer=txt(e, 'iMaxPlayerInstances'),
             missions=values(e, 'Actions', 'MISSION_'), outcomes=values(e, 'Actions', 'OUTCOME_'), cost=txt(e, 'iCost'))
    lines.append('U\t%s\t%d\t%s' % (T, era_of(txt(e, 'PrereqTech')), fmt(d)))

trig = {}
for b, e in infos('_CIV4EventTriggerInfos.xml', 'EventTriggerInfo'):
    T = txt(e, 'Type')
    andt = values(e, 'AndPreReqs', 'TECH_')
    ort = values(e, 'OrPreReqs', 'TECH_')
    era = max([era_of(t) for t in andt] + ([min(era_of(t) for t in ort)] if ort else []) + [0])
    d = dict(batch=b, andt=andt, ort=ort, obs=values(e, 'ObsoleteTechs', 'TECH_'), events=values(e, 'Events', 'EVENT_'),
             bld=values(e, 'BuildingsRequired', 'BUILDING_'), nbld=txt(e, 'iNumBuildings'),
             minpop=txt(e, 'iMinPopulation'), treasury=txt(e, 'iMinTreasury'),
             plots=txt(e, 'iNumPlotsRequired'), plottype=txt(e, 'iPlotType'), ownplot=txt(e, 'bOwnPlot'),
             terr=values(e, 'TerrainsRequired', 'TERRAIN_'), feat=values(e, 'FeaturesRequired', 'FEATURE_'),
             imp=values(e, 'ImprovementsRequired', 'IMPROVEMENT_'), bon=values(e, 'BonusesRequired', 'BONUS_'),
             units=values(e, 'UnitsRequired', 'UNIT'), city=txt(e, 'bPickCity'), glob=txt(e, 'bGlobal'),
             recurring=txt(e, 'bRecurring'), weight=txt(e, 'iWeight'), percent=txt(e, 'iPercentGamesActive'),
             prereq=values(e, 'PrereqEvents', 'EVENT_'), pycan=txt(e, 'PythonCanDo'), pycity=txt(e, 'PythonCanDoCity'),
             pycb=txt(e, 'PythonCallback'))
    trig[T] = d
    lines.append('T\t%s\t%d\t%s' % (T, era, fmt(d)))

events = {}
for b, e in infos('_CIV4EventInfos.xml', 'EventInfo'):
    T = txt(e, 'Type')
    bld = []        # the building the event grants: direct <Building> + <iBuildingChange> > 0 (round-4/5 pattern)
    if txt(e, 'Building').startswith('BUILDING_') and txt(e, 'iBuildingChange', '0') not in ('0', ''):
        if not txt(e, 'iBuildingChange').startswith('-'):
            bld.append(txt(e, 'Building'))
    d = dict(batch=b, bld=sorted(set(bld)), adds=values(e, 'AdditionalEvents', 'EVENT_'), gold=txt(e, 'iGold'),
             feat=txt(e, 'FeatureType'), featchange=txt(e, 'iFeatureChange'), pyhelp=txt(e, 'PythonHelp'),
             pycb=txt(e, 'PythonCallback'), pycan=txt(e, 'PythonCanDo'), freespec=freespec(e))
    events[T] = d
    lines.append('E\t%s\t-1\t%s' % (T, fmt(d)))

for b, e in infos('_CIV4CivilizationInfos.xml', 'CivilizationInfo'):
    T = txt(e, 'Type')
    leaders = []
    lc = kid(e, 'Leaders')
    if lc is not None:
        for l in lc:
            if ln(l) is None:
                continue
            nm = txt(l, 'LeaderName')
            if nm and txt(l, 'bLeaderAvailability', '1') == '1':
                leaders.append(nm)
    d = dict(batch=b, leaders=leaders, ncities=str(len(values(e, 'Cities', 'TXT_KEY'))), desc=txt(e, 'Description'),
             short=txt(e, 'ShortDescription'), adj=txt(e, 'Adjective'), playable=txt(e, 'bPlayable'),
             aiplayable=txt(e, 'bAIPlayable'))
    lines.append('C\t%s\t-1\t%s' % (T, fmt(d)))

for b, e in infos('_CIV4LeaderHeadInfos.xml', 'LeaderHeadInfo'):
    lines.append('L\t%s\t-1\t%s' % (txt(e, 'Type'), fmt(dict(batch=b, desc=txt(e, 'Description')))))

# spirits of the age: one row per era trigger EVENTTRIGGER_HZ_AGE_<ERA>
for T, d in sorted(trig.items(), key=lambda kv: min([era_of(t) for t in kv[1]['ort']] or [99])):
    if not T.startswith('EVENTTRIGGER_HZ_AGE_'):
        continue
    spirits = []
    for ev in d['events']:
        spirits += [x for x in events.get(ev, {}).get('bld', []) if x.startswith('BUILDING_HZ_SPIRIT_')]
    gate = d['ort'][0] if len(d['ort']) == 1 else ''
    lines.append('A\t%s\t%d\t%s' % (T, era_of(gate) if gate else -1,
                                    fmt(dict(gate=gate, ort=d['ort'], next=d['obs'], spirits=spirits, events=d['events']))))

# every INSTALLED event trigger (core + modules) with what CvPlayer::isEventTriggerPossible / getEventTriggerWeight
# test (the weight is not exposed to Python): rows Z, for the event-lottery measurement (review B, 2026-11-13)
def all_triggers():
    MOD = os.path.dirname(HZ)
    files = [os.path.join(MOD, 'Assets', 'XML', 'Events', 'CIV4EventTriggerInfos.xml')]
    for dp, dn, fn in os.walk(os.path.join(MOD, 'Assets', 'Modules')):
        if 'zwip' in dp.lower():
            continue        # work-in-progress modules are not loaded by the game (their Types made noise in Xml_MissingTypes.log)
        files += [os.path.join(dp, f) for f in sorted(fn) if f.lower().endswith('_civ4eventtriggerinfos.xml')]
    out = {}
    for f in files:
        if not os.path.isfile(f):
            continue
        root = etree.parse(f, etree.XMLParser(remove_comments=True)).getroot()
        for e in root.iter():
            if ln(e) != 'EventTriggerInfo':
                continue
            T = txt(e, 'Type')
            out[T] = dict(w=txt(e, 'iWeight', '0'), rec=txt(e, 'bRecurring'), glob=txt(e, 'bGlobal'),
                          andt=values(e, 'AndPreReqs', 'TECH_'), ort=values(e, 'OrPreReqs', 'TECH_'),
                          obs=values(e, 'ObsoleteTechs', 'TECH_'), prereq=values(e, 'PrereqEvents', 'EVENT_'),
                          civic=txt(e, 'Civic'), treasury=txt(e, 'iMinTreasury'), umul=txt(e, 'bProbabilityUnitMultiply'),
                          bmul=txt(e, 'bProbabilityBuildingMultiply'), events=values(e, 'Events', 'EVENT_'),
                          bld=values(e, 'BuildingsRequired', 'BUILDING_'), units=values(e, 'UnitsRequired', 'UNIT'),
                          src=os.path.basename(f))
    return out


for T, d in sorted(all_triggers().items()):
    lines.append('Z\t%s\t-1\t%s' % (T, fmt(d)))


# map categories of every installed terrain (rows M) - no Python API reads them; the save probe uses them to sort the
# player's cities by map category (coordinator 2026-11-13: what the six outbound wonders need)
def terrain_cats():
    MOD = os.path.dirname(HZ)
    files = [os.path.join(MOD, 'Assets', 'XML', 'Terrain', 'CIV4TerrainInfos.xml')]
    for dp, dn, fn in os.walk(os.path.join(MOD, 'Assets', 'Modules')):
        files += [os.path.join(dp, f) for f in sorted(fn) if f.lower().endswith('_civ4terraininfos.xml')]
    out = {}
    for f in files:
        if not os.path.isfile(f):
            continue
        root = etree.parse(f, etree.XMLParser(remove_comments=True)).getroot()
        for e in root.iter():
            if ln(e) == 'TerrainInfo' and txt(e, 'Type'):
                cats = values(e, 'MapCategoryTypes', 'MAPCATEGORY_')
                if cats or txt(e, 'Type') not in out:
                    out[txt(e, 'Type')] = cats
    return out


for T, cats in sorted(terrain_cats().items()):
    lines.append('M\t%s\t-1\t%s' % (T, fmt(dict(cats=cats))))

# worldship Depart cases: the AX author's table (staging/AX/py_check/table.txt: ship, citizens, min_population ...)
tab = os.path.join(STAGING, 'AX', 'py_check', 'table.txt')
if 'AX' in BATCHES and os.path.isfile(tab):
    rows_ = [l.rstrip('\n').split('\t') for l in io.open(tab, encoding='utf-8') if l.strip()]
    head = rows_[0]
    for r in rows_[1:]:
        d = dict(zip(head, r))
        ship = d.get('ship', '')
        lines.append('D\t%s\t-1\t%s' % (ship, fmt(dict(citizens=d.get('citizens', ''), minpop=d.get('min_population', ''),
                                                      memorial='BUILDING_HZ_DEPARTURE_' + ship.replace('UNIT_HZ_WORLDSHIP_', ''),
                                                      python=d.get('python', '')))))

out = os.path.join(HERE, 'r6_lists.tsv')
io.open(out, 'w', encoding='ascii', errors='replace', newline='\n').write('\n'.join(lines) + '\n')
kinds = {}
for l in lines:
    kinds[l[0]] = kinds.get(l[0], 0) + 1
print('wrote %s: %s' % (out, ', '.join('%s %d' % (k, n) for k, n in sorted(kinds.items()))))
print('batches staged: %s; not staged yet: %s' % (' '.join(present) or '-', ' '.join(missing) or '-'))
