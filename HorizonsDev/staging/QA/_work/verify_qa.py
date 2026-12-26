# -*- coding: utf-8 -*-
"""verify_qa.py - independent post-emit check of the generated QA files (does not import gen_qa).
Adapted from staging/OE/_work/verify_oe.py (round 3) and staging/EE/_work/verify_ee.py (round 2).

Re-derives the batch invariants from the XML on disk and from the live mod files (core XML + enabled modules):
  * schema order of child tags (order read from C2C_CIV4EventSchema.xml), no duplicate child tags
  * every Type referenced (tech, building, bonus, specialist, terrain, feature) exists live; techs are not disabled
  * trigger gotchas: iPercentGamesActive, iWeight (10-100, one-time), bPickCity, bShowPlot, EventArt name, plot block
  * tech windows: every obsolete tech comes after the trigger's prerequisites and after its gate building's tech; gate
    buildings that go obsolete or are replaced inside the window are reported; a building bonus whose building is
    later replaced is reported with the column at which it stops counting
  * named-tech research (Tech + iTechPercent): the tech is the trigger's obsolete tech and the trigger's AndPreReqs
    cover its prerequisites, so the choice can be taken whenever the trigger fires (CvPlayer::isValidEventTech)
  * current-research iTechPercent: an obsolete tech must be a mandatory ancestor of TECH_KARDASHEV_ASCENSION
    (int32 overflow guard, see the gotchas note), and the percent is at most 10
  * resource-appears choices (BonusType + iBonusChange): the trigger's plot conditions match the resource's placement
    rules in CvPlot::canHaveBonus (terrain / feature / feature-terrain, hills / flat / peak, no latitude limit,
    no-bonus features), so the choice is only ever greyed out by a resource already on the plot
  * choice availability: one choice per trigger with no gold cost, tech gate, tech percent, culture, population loss
    or plot change
  * building bonuses only where the trigger requires exactly that building; plot effects only on plot triggers
  * follow-ups: one level deep, with a LocalInfoText, never inapplicable, no permanent effects
  * no unsafe tags (iFood, BuildingExtraHappies/Healths, free buildings, Properties, Python ...)
  * text: every key defined once and referenced, ASCII, placeholders per kind, popup bodies 40-90 words, collisions
    with every other staged batch and with the mod's GameText tags
  * art_requests_QA.tsv: header + one event row per trigger, in file order, id = EventArt file name
"""
import os, re, sys, glob, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
problems, notes = [], []


def bad(msg):
    problems.append(msg)


def note(msg):
    notes.append(msg)


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()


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


def leaves(el, block, leaf):
    for c in el:
        if ln(c) == block:
            return [(x.text or '').strip() for x in c.iter() if ln(x) == leaf]
    return []


def pairs(el, block, a, b):
    out = []
    for c in el:
        if ln(c) == block:
            for item in kids(c):
                out.append((val(item, a), val(item, b)))
    return out


def schema_order(name):
    src = open(os.path.join(ASSETS, 'XML', 'Schema', 'C2C_CIV4EventSchema.xml'), encoding='utf-8', errors='replace').read()
    m = re.search(r'<ElementType name="%s"[^>]*>(.*?)</ElementType>' % name, src, re.S)
    return re.findall(r'<element type="(\w+)"', m.group(1))


def mlf_enabled_dirs():
    out = []

    def walk(d):
        mlf = os.path.join(d, 'MLF_CIV4ModularLoadingControls.xml')
        if not os.path.isfile(mlf):
            out.append(d)
            return
        root = parse(mlf)
        for m in root.iter():
            if ln(m) == 'Module':
                name, load = val(m, 'Directory'), val(m, 'bLoad')
                if name and load == '1':
                    walk(os.path.join(d, name))
    walk(os.path.join(ASSETS, 'Modules'))
    return out


MODULE_DIRS = mlf_enabled_dirs()


def live_types(kind_suffix, element):
    res = {}
    files = []
    for base, dirs, fs in os.walk(os.path.join(ASSETS, 'XML')):
        for f in fs:
            if f.lower().endswith(kind_suffix.lower()):
                files.append(os.path.join(base, f))
    for d in MODULE_DIRS:
        for base, dirs, fs in os.walk(d):
            for f in fs:
                if f.lower().endswith(kind_suffix.lower()):
                    files.append(os.path.join(base, f))
    for f in files:
        try:
            root = parse(f)
        except Exception as e:
            bad('cannot parse %s: %s' % (f, e))
            continue
        for el in root.iter():
            if ln(el) == element:
                t = val(el, 'Type')
                if t:
                    res.setdefault(t, []).append(el)
    return res


TECHS = live_types('CIV4TechInfos.xml', 'TechInfo')
BUILDINGS = live_types('CIV4BuildingInfos.xml', 'BuildingInfo')
BONUSES = live_types('CIV4BonusInfos.xml', 'BonusInfo')
FEATURES = live_types('CIV4FeatureInfos.xml', 'FeatureInfo')
TERRAINS = live_types('CIV4TerrainInfos.xml', 'TerrainInfo')
SPECIALISTS = live_types('CIV4SpecialistInfos.xml', 'SpecialistInfo')
print('live reference: %d techs, %d buildings, %d bonuses, %d features, %d terrains, %d specialists' % (
    len(TECHS), len(BUILDINGS), len(BONUSES), len(FEATURES), len(TERRAINS), len(SPECIALISTS)))


def first(d, t):
    return d[t][0] if t in d else None


def tech_x(t):
    e = first(TECHS, t)
    return int(val(e, 'iGridX') or 0) if e is not None else -1


def tech_disabled(t):
    return any(val(e, 'bDisable') == '1' for e in TECHS.get(t, []))


def tech_and(t):
    out = []
    for e in TECHS.get(t, []):
        out += leaves(e, 'AndPreReqs', 'PrereqTech')
    return [x for x in out if x in TECHS]


def tech_or(t):
    out = []
    for e in TECHS.get(t, []):
        out += leaves(e, 'OrPreReqs', 'PrereqTech')
    return [x for x in out if x in TECHS]


_mand = {}


def mandatory(t):
    """Techs that must be known before t can be researched (CvPlayer::canResearch: every enabled AND prerequisite, and
    one of the OR prerequisites), including t itself."""
    if t in _mand:
        return _mand[t]
    _mand[t] = {t}          # cycle guard
    res = {t}
    for a in tech_and(t):
        if not tech_disabled(a):
            res |= mandatory(a)
    ors = [o for o in tech_or(t) if not tech_disabled(o)]
    if ors:
        common = None
        for o in ors:
            m = mandatory(o)
            common = set(m) if common is None else (common & m)
        res |= common or set()
    _mand[t] = res
    return res


GUARDS = mandatory('TECH_KARDASHEV_ASCENSION') - {'TECH_KARDASHEV_ASCENSION'}
print('mandatory ancestors of TECH_KARDASHEV_ASCENSION: %d techs' % len(GUARDS))


def building_info(b):
    e = first(BUILDINGS, b)
    if e is None:
        return None
    return dict(tech=val(e, 'PrereqTech'), obs=val(e, 'ObsoleteTech'),
                repl=leaves(e, 'ReplacementBuildings', 'BuildingType'), cats=leaves(e, 'MapCategoryTypes', 'MapCategoryType'))


TRIG_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_QA_CIV4EventTriggerInfos.xml')
EVTS_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_QA_CIV4EventInfos.xml')
TEXT_PATH = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_QA_CIV4GameText.xml')
ART_PATH = os.path.join(OUT, 'art_requests_QA.tsv')
TRIG, EVTS, TEXT = parse(TRIG_PATH), parse(EVTS_PATH), parse(TEXT_PATH)
for p in (TRIG_PATH, EVTS_PATH, TEXT_PATH, ART_PATH):
    raw = open(p, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        bad('%s is not pure ASCII' % os.path.basename(p))
    if b'\r' in raw:
        bad('%s has CR characters' % os.path.basename(p))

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

# collisions with other staged batches (text keys and Types) and with the mod's GameText
other_keys, other_types = set(), set()
for f in glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    if os.path.abspath(f) == os.path.abspath(TEXT_PATH):
        continue
    for t in parse(f).iter():
        if ln(t) == 'TEXT':
            other_keys.add(val(t, 'Tag'))
for f in glob.glob(os.path.join(STAGING, '*', 'Modules', 'Horizons', '*_CIV4Event*.xml')):
    if os.path.abspath(f) in (os.path.abspath(TRIG_PATH), os.path.abspath(EVTS_PATH)):
        continue
    for el in parse(f).iter():
        if ln(el) in ('EventInfo', 'EventTriggerInfo'):
            other_types.add(val(el, 'Type'))
agt = os.path.join(HZ, 'survey', 'all_gametext_tags.txt')
if os.path.isfile(agt):
    for line in open(agt, encoding='utf-8', errors='replace'):
        other_keys.add(line.split('\t')[0].strip())
for k in texts:
    if k in other_keys:
        bad('text key %s already exists in the mod or another staged batch' % k)

events = collections.OrderedDict()
ev_order = schema_order('EventInfo')
tr_order = schema_order('EventTriggerInfo')
PY = ('PythonCallback', 'PythonExpireCheck', 'PythonCanDo', 'PythonHelp', 'PythonCanDoCity', 'PythonCanDoUnit')
PERMANENT = ('iHappy', 'iHealth', 'FreeSpecialistCounts', 'BuildingExtraYields', 'BuildingExtraCommerces',
             'BonusType', 'PlotExtraYields', 'FeatureType', 'ImprovementType')
FORBIDDEN = ('EventTimes', 'ClearEvents', 'Properties', 'PropertiesAllCities', 'CommerceModifiers', 'YieldModifiers',
             'BuildingCommerceModifiers', 'iFood', 'iFoodPercent', 'BuildingExtraHappies', 'BuildingExtraHealths',
             'Building', 'iBuildingChange', 'iSpaceProductionMod', 'TechFlavors', 'iTechCostPercent', 'bQuest',
             'bGlobal', 'bTeam', 'bGoldenAge', 'iInflationMod', 'iFreeUnitSupport', 'FeatureType', 'ImprovementType',
             'RouteType', 'BonusRevealed', 'BonusGift', 'bDeclareWar', 'iPopulationChange')


def check_order(el, order, name):
    tags = [ln(c) for c in kids(el)]
    idx = []
    for t in tags:
        if t not in order:
            bad('%s: tag <%s> is not in the schema' % (name, t))
            return
        idx.append(order.index(t))
    if idx != sorted(idx):
        bad('%s: child tags are not in schema order' % name)
    if len(set(tags)) != len(tags):
        bad('%s: duplicate child tag' % name)


for e in EVTS.iter():
    if ln(e) != 'EventInfo':
        continue
    typ = val(e, 'Type')
    if typ in events:
        bad('event %s defined twice' % typ)
    if typ in other_types:
        bad('event %s collides with another staged batch' % typ)
    events[typ] = e
    if not re.match(r'^EVENT_HZ_QA_[A-Z0-9_]+_\d$', typ):
        bad('event Type %s does not follow EVENT_HZ_QA_<NAME>_<n>' % typ)
    check_order(e, ev_order, typ)
    for tag in PY + FORBIDDEN:
        if any(ln(c) == tag for c in e):
            bad('%s: forbidden tag <%s>' % (typ, tag))
    if val(e, 'Description') != 'TXT_KEY_' + typ:
        bad('%s: Description key is %s' % (typ, val(e, 'Description')))
    if val(e, 'bPickCity') != '1':
        bad('%s: bPickCity is not 1' % typ)
    if not val(e, 'iAIValue') or not val(e, 'Button'):
        bad('%s: Button / iAIValue' % typ)
    g, rg = ival(e, 'iGold'), ival(e, 'iRandomGold')
    if (g or rg) and val(e, 'bGameSpeedScale') != '1':
        bad('%s: gold without bGameSpeedScale' % typ)
    if rg and not g:
        bad('%s: iRandomGold without iGold has no effect in the DLL' % typ)
    if g and rg and (g > 0) != (rg > 0):
        bad('%s: iGold and iRandomGold differ in sign' % typ)
    if val(e, 'bGameSpeedScale') == '1' and not (g or rg):
        bad('%s: bGameSpeedScale without gold' % typ)
    for k in ('Description', 'LocalInfoText'):
        v = val(e, k)
        if v:
            used[v] += 1
            if v not in texts:
                bad('%s: text key %s is not defined' % (typ, v))
    for b in leaves(e, 'BuildingExtraCommerces', 'Building'):
        if b not in BUILDINGS:
            bad('%s: building %s does not exist' % (typ, b))
    for c in leaves(e, 'BuildingExtraCommerces', 'CommerceType'):
        if c not in ('COMMERCE_GOLD', 'COMMERCE_RESEARCH', 'COMMERCE_CULTURE', 'COMMERCE_ESPIONAGE'):
            bad('%s: commerce type %s' % (typ, c))
    for y in leaves(e, 'PlotExtraYields', 'YieldType'):
        if y not in ('YIELD_FOOD', 'YIELD_PRODUCTION', 'YIELD_COMMERCE'):
            bad('%s: yield type %s' % (typ, y))
    for s in leaves(e, 'FreeSpecialistCounts', 'SpecialistType'):
        if s not in SPECIALISTS:
            bad('%s: specialist %s does not exist' % (typ, s))
    tp = ival(e, 'iTechPercent')
    if not (0 <= tp <= 10):
        bad('%s: iTechPercent %d outside 0..10' % (typ, tp))
    tech = val(e, 'Tech')
    if tech is not None:
        if not tp:
            bad('%s: <Tech> without iTechPercent' % typ)
        if tech not in TECHS or tech_disabled(tech):
            bad('%s: named tech %s missing or disabled' % (typ, tech))
        if tech == 'TECH_KARDASHEV_ASCENSION':
            bad('%s: named tech is the capstone (int32 overflow)' % typ)
    bonus = val(e, 'BonusType')
    if bonus is not None:
        if bonus not in BONUSES:
            bad('%s: bonus %s does not exist' % (typ, bonus))
        if ival(e, 'iBonusChange') != 1:
            bad('%s: BonusType without iBonusChange 1' % typ)
    if ival(e, 'iHappyTurns') < 0 or ival(e, 'iRevoltTurns') < 0 or ival(e, 'iHurryAnger') < 0:
        bad('%s: negative timer' % typ)
    if ival(e, 'iCulture') < 0:
        bad('%s: negative culture' % typ)
    if ival(e, 'iHappy') < 0 or ival(e, 'iHealth') < 0:
        bad('%s: negative permanent happy / health' % typ)
    for x in ('iHappy', 'iHealth', 'iHurryAnger'):
        if ival(e, x) > 2:
            bad('%s: %s %d above the early-game envelope (2)' % (typ, x, ival(e, x)))


def plot_fits_bonus(trig_el, bonus, where):
    """Mirror of CvPlot::canHaveBonus for a plot that satisfies the trigger's plot conditions."""
    be = first(BONUSES, bonus)
    if be is None:
        return
    terr = set(t for t, v in pairs(be, 'TerrainBooleans', 'TerrainType', 'bTerrain') if v == '1')
    feat = set(t for t, v in pairs(be, 'FeatureBooleans', 'FeatureType', 'bFeature') if v == '1')
    fterr = set(t for t, v in pairs(be, 'FeatureTerrainBooleans', 'TerrainType', 'bFeatureTerrain') if v == '1')
    req_terr = leaves(trig_el, 'TerrainsRequired', 'TerrainType')
    req_feat = leaves(trig_el, 'FeaturesRequired', 'FeatureType')
    ptype = val(trig_el, 'iPlotType')
    if not req_terr:
        bad('%s: resource %s on a plot trigger without TerrainsRequired (any terrain could be picked)' % (where, bonus))
    for tt in req_terr:
        if tt in terr:
            continue
        if req_feat and all(f in feat for f in req_feat) and tt in fterr:
            continue
        bad('%s: a picked plot of %s %s cannot hold %s (CvPlot::canHaveBonus)' % (
            where, tt, ('with ' + '/'.join(req_feat)) if req_feat else 'without a required feature', bonus))
    for f in req_feat:
        fe = first(FEATURES, f)
        if fe is not None and val(fe, 'bNoBonus') == '1':
            bad('%s: required feature %s has bNoBonus' % (where, f))
    flags = dict(hills=val(be, 'bHills') == '1', flat=val(be, 'bFlatlands') == '1', peak=val(be, 'bPeaks') == '1')
    if ptype == '1' and not flags['hills']:
        bad('%s: hills plot but %s is not a hills resource' % (where, bonus))
    elif ptype == '2' and not flags['flat']:
        bad('%s: flat plot but %s is not a flatlands resource' % (where, bonus))
    elif ptype is None and not (flags['hills'] and flags['flat']):
        bad('%s: no iPlotType although %s needs %s' % (where, bonus, 'hills' if flags['hills'] else 'flatlands'))
    lo, hi = int(val(be, 'iMinLatitude') or 0), int(val(be, 'iMaxLatitude') or 90)
    if lo > 0 or hi < 90:
        bad('%s: %s has a latitude limit %d-%d (degrees in CvPlot::getLatitude): the choice would be greyed out in '
            'most cities' % (where, bonus, lo, hi))
    if val(be, 'bBonusCoastalOnly') == '1':
        bad('%s: %s is coastal only and the trigger cannot require a coast' % (where, bonus))
    if val(be, 'bNoRiverSide') == '1':
        note('%s: %s cannot be placed beside a river; such picked plots grey the choice out' % (where, bonus))
    if val(be, 'TechReveal'):
        note('%s: %s is revealed by %s (x%d)' % (where, bonus, val(be, 'TechReveal'), tech_x(val(be, 'TechReveal'))))


offered, followups = set(), set()
trig_types = []
windows = []
for t in TRIG.iter():
    if ln(t) != 'EventTriggerInfo':
        continue
    typ = val(t, 'Type')
    trig_types.append(typ)
    if typ in other_types:
        bad('trigger %s collides with another staged batch' % typ)
    check_order(t, tr_order, typ)
    if not typ.startswith('EVENTTRIGGER_HZ_QA_'):
        bad('%s: prefix' % typ)
    name = typ[len('EVENTTRIGGER_HZ_'):]
    for tag in PY + ('bGlobal', 'bTeam', 'bRecurring', 'bProbabilityBuildingMultiply', 'bProbabilityUnitMultiply',
                     'PrereqEvents', 'iMaxPopulation', 'bPickPlayer', 'OrPreReqs', 'Civic'):
        if val(t, tag) is not None:
            bad('%s: unexpected tag <%s>' % (typ, tag))
    if val(t, 'iPercentGamesActive') != '100':
        bad('%s: iPercentGamesActive' % typ)
    w = ival(t, 'iWeight')
    if not (10 <= w <= 100):
        bad('%s: iWeight %d (one-time, rare: 10-100)' % (typ, w))
    if val(t, 'bPickCity') != '1':
        bad('%s: bPickCity' % typ)
    is_plot = val(t, 'iNumPlotsRequired') is not None
    if is_plot:
        if val(t, 'iNumPlotsRequired') != '1' or val(t, 'bOwnPlot') != '1':
            bad('%s: plot trigger needs iNumPlotsRequired 1 and bOwnPlot 1' % typ)
        if val(t, 'bShowPlot') is not None:
            bad('%s: plot trigger should keep the default bShowPlot (show the plot)' % typ)
    else:
        if val(t, 'bShowPlot') != '0':
            bad('%s: bShowPlot must be 0 without a plot requirement' % typ)
        for blk in ('FeaturesRequired', 'TerrainsRequired', 'BonusesRequired', 'ImprovementsRequired', 'iPlotType', 'bOwnPlot'):
            if val(t, blk) is not None:
                bad('%s: plot condition <%s> without iNumPlotsRequired' % (typ, blk))
    art = val(t, 'EventArt')
    if art != 'Art/Event_Images/Horizons/hz_%s.dds' % name.lower():
        bad('%s: EventArt is %s' % (typ, art))
    news = leaves(t, 'WorldNewsTexts', 'Text')
    body = leaves(t, 'TriggerTexts', 'Text')
    if news != ['TXT_KEY_EVENTTRIGGER_HZ_' + name] or body != ['TXT_KEY_EVENT_TRIGGER_HZ_%s_1' % name] or leaves(t, 'TriggerTexts', 'Era') != ['NONE']:
        bad('%s: text key naming' % typ)
    for k in news + body:
        used[k] += 1
        if k not in texts:
            bad('%s: text key %s is not defined' % (typ, k))
    # ---- types and windows
    req = leaves(t, 'BuildingsRequired', 'Building')
    if req and val(t, 'iNumBuildings') != '1':
        bad('%s: BuildingsRequired without iNumBuildings 1' % typ)
    if not req and not is_plot:
        bad('%s: no building and no plot condition' % typ)
    pre = leaves(t, 'AndPreReqs', 'PrereqTech')
    obs = leaves(t, 'ObsoleteTechs', 'ObsoleteTech')
    if not obs:
        bad('%s: no ObsoleteTechs' % typ)
    for x in pre + obs:
        if x not in TECHS:
            bad('%s: tech %s does not exist' % (typ, x))
        elif tech_disabled(x):
            bad('%s: tech %s is disabled' % (typ, x))
    starts = [tech_x(x) for x in pre]
    for b in req:
        bi = building_info(b)
        if bi is None:
            bad('%s: building %s does not exist' % (typ, b))
            continue
        if bi['tech'] and tech_disabled(bi['tech']):
            bad('%s: building %s hangs on a disabled tech' % (typ, b))
        starts.append(tech_x(bi['tech']) if bi['tech'] else 0)
    start = max(starts or [0])
    end = min([tech_x(o) for o in obs] or [999])
    if end <= start:
        bad('%s: window x%d..x%d is empty (obsolete tech not after the prerequisites)' % (typ, start, end))
    for b in req:
        bi = building_info(b)
        if bi is None:
            continue
        if bi['obs'] and tech_x(bi['obs']) <= end:
            note('%s: gate building %s goes obsolete at %s (x%d) inside the window' % (typ, b, bi['obs'], tech_x(bi['obs'])))
        for r in bi['repl']:
            ri = building_info(r)
            if ri and ri['tech'] and tech_x(ri['tech']) < end:
                if len(req) == 1:
                    note('%s: gate building %s can be replaced by %s (%s, x%d) inside the window; such cities drop out' % (
                        typ, b, r, ri['tech'], tech_x(ri['tech'])))
    for x in leaves(t, 'TerrainsRequired', 'TerrainType'):
        if x not in TERRAINS:
            bad('%s: terrain %s does not exist' % (typ, x))
    for x in leaves(t, 'FeaturesRequired', 'FeatureType'):
        if x not in FEATURES:
            bad('%s: feature %s does not exist' % (typ, x))
    for x in leaves(t, 'BonusesRequired', 'BonusType'):
        if x not in BONUSES:
            bad('%s: bonus %s does not exist' % (typ, x))
    windows.append((typ, start, end, w, req, is_plot))
    # ---- choices
    evs = leaves(t, 'Events', 'Event')
    if len(evs) != 3:
        bad('%s: %d choices (want 3)' % (typ, len(evs)))
    free = False
    for i, en in enumerate(evs):
        if en != 'EVENT_HZ_%s_%d' % (name, i + 1):
            bad('%s: choice %s is not named/numbered after the trigger' % (typ, en))
        e = events.get(en)
        if e is None:
            bad('%s: choice %s is not defined' % (typ, en))
            continue
        offered.add(en)
        if val(e, 'LocalInfoText'):
            bad('%s: a button choice with LocalInfoText (reserved for follow-ups here)' % en)
        cost = ival(e, 'iGold') + min(0, ival(e, 'iRandomGold'))
        if cost >= 0 and not val(e, 'PrereqTech') and not ival(e, 'iTechPercent') and not ival(e, 'iCulture') \
                and ival(e, 'iPopulationChange') >= 0 and val(e, 'BonusType') is None:
            free = True
        tp = ival(e, 'iTechPercent')
        tech = val(e, 'Tech')
        if tp and tech:
            if tech not in obs:
                bad('%s: named tech %s is not an obsolete tech of the trigger' % (en, tech))
            need_and = [a for a in tech_and(tech) if not tech_disabled(a)]
            need_or = [o for o in tech_or(tech) if not tech_disabled(o)]
            miss = [a for a in need_and if a not in pre]
            if miss:
                bad('%s: trigger lacks AND prerequisites %s of %s (the choice would be greyed out)' % (en, miss, tech))
            if need_or and not any(o in pre for o in need_or):
                bad('%s: trigger lacks one OR prerequisite of %s (%s)' % (en, tech, need_or))
        elif tp:
            if not (set(obs) & GUARDS):
                bad('%s: current-research iTechPercent without an obsolete tech among the mandatory ancestors of '
                    'Kardashev Ascension' % en)
        for b in leaves(e, 'BuildingExtraCommerces', 'Building'):
            if req != [b]:
                bad('%s: building bonus on %s but the trigger requires %s' % (en, b, req))
            bi = building_info(b)
            if bi:
                stop = [(r, building_info(r)['tech']) for r in bi['repl'] if building_info(r) and building_info(r)['tech']]
                if bi['obs']:
                    stop.append(('obsolete', bi['obs']))
                if stop:
                    first_stop = min(stop, key=lambda s: tech_x(s[1]))
                    note('%s: the bonus on %s stops counting at x%d (%s via %s)' % (en, b, tech_x(first_stop[1]), first_stop[1], first_stop[0]))
                else:
                    note('%s: the bonus on %s is permanent (no obsolete tech, no replacement)' % (en, b))
        if (val(e, 'BonusType') is not None or leaves(e, 'PlotExtraYields', 'YieldType')) and not is_plot:
            bad('%s: plot effect on a trigger without a plot requirement (would hit the city tile)' % en)
        if val(e, 'BonusType') is not None:
            plot_fits_bonus(t, val(e, 'BonusType'), en)
    if not free:
        bad('%s: no unconditional choice' % typ)
    mine = [e for n2, e in events.items() if re.match(r'^EVENT_HZ_%s_\d$' % re.escape(name), n2)]
    for e in mine:
        en = val(e, 'Type')
        for c in e:
            if ln(c) == 'AdditionalEvents':
                for chl in kids(c):
                    fe, pc = val(chl, 'Event'), ival(chl, 'iEventChance')
                    followups.add(fe)
                    if [ln(x) for x in kids(chl)] != ['Event', 'iEventChance']:
                        bad('%s: EventChance child order' % en)
                    if fe not in events or not fe.startswith('EVENT_HZ_%s_' % name) or fe in evs:
                        bad('%s: follow-up %s is missing, foreign or also a button' % (en, fe))
                    if not (0 < pc < 100):
                        bad('%s: follow-up chance %d' % (en, pc))

for fe in followups:
    e = events.get(fe)
    if e is None:
        continue
    if not val(e, 'LocalInfoText'):
        bad('%s: follow-up without LocalInfoText (the player would not be told)' % fe)
    if ival(e, 'iGold') < 0 or val(e, 'PrereqTech') or ival(e, 'iTechPercent') or ival(e, 'iCulture'):
        bad('%s: follow-up could be inapplicable when rolled' % fe)
    if any(ln(c) in ('AdditionalEvents', 'ClearEvents') for c in e):
        bad('%s: follow-up with its own AdditionalEvents/ClearEvents (keep chains one level deep)' % fe)
    for tag in PERMANENT:
        if any(ln(c) == tag for c in e):
            bad('%s: permanent effect <%s> in a follow-up' % (fe, tag))
for en in events:
    if en not in offered and en not in followups:
        bad('%s: event is neither a choice nor a follow-up' % en)
    if en in offered and en in followups:
        bad('%s: both a choice and a follow-up' % en)
if len(set(trig_types)) != len(trig_types):
    bad('duplicate trigger Types')

PH = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
for k, eng in texts.items():
    if used[k] == 0:
        bad('text key %s is never referenced' % k)
    if k.startswith('TXT_KEY_EVENTTRIGGER_HZ_QA_'):
        kind, allowed = 'news', {'%s1_civ_adjective', '%s2_city'}
    elif k.startswith('TXT_KEY_EVENT_TRIGGER_HZ_QA_'):
        kind, allowed = 'body', {'%s2_city'}
    elif k.startswith('TXT_KEY_NEWS_EVENT_HZ_QA_'):
        kind, allowed = 'local', {'%s1_civ_adjective', '%s2_city'}
    elif k.startswith('TXT_KEY_EVENT_HZ_QA_'):
        kind, allowed = 'button', set()
    else:
        bad('text key %s does not follow the naming scheme' % k)
        continue
    ph = set(PH.findall(eng))
    if ph - allowed:
        bad('%s: placeholders %s not valid in %s text' % (k, sorted(ph - allowed), kind))
    if '%' in PH.sub('', eng):
        bad('%s: bare percent sign' % k)
    for ch in '<>&[]"':
        if ch in eng:
            bad('%s: character %r' % (k, ch))
    n = len(eng.split())
    if kind == 'body' and not (40 <= n <= 90):
        bad('%s: %d words' % (k, n))
    if kind in ('body', 'local') and '%s2_city' not in eng:
        bad('%s: text does not name the city' % k)
    if kind == 'button' and (n > 14 or not eng.endswith('.')):
        bad('%s: button text length/punctuation' % k)

lines = open(ART_PATH, encoding='ascii').read().rstrip('\n').split('\n')
if lines[0] != 'id\tkind\ttitle\tsubject\tnotes':
    bad('art_requests_QA.tsv header is %r' % lines[0])
rows = [l.split('\t') for l in lines[1:]]
want = ['hz_' + t[len('EVENTTRIGGER_HZ_'):].lower() for t in trig_types]
if [r[0] for r in rows] != want:
    bad('art_requests_QA.tsv does not list the triggers one per row in file order')
for r in rows:
    if len(r) != 5 or r[1] != 'event' or len(r[3].split()) < 30 or 'no text' not in (r[3] + r[4]).lower():
        bad('art_requests_QA.tsv row %s' % r[:2])

print('triggers %d, events %d (choices %d, follow-ups %d), text keys %d, art rows %d' % (
    len(trig_types), len(events), len(offered), len(followups), len(texts), len(rows)))
print('tech windows (grid column of the latest prerequisite, gate building included .. first obsolete tech):')
for typ, s, e, w, req, is_plot in windows:
    print('  %-42s x%3d..x%3d  weight %3d  %s' % (typ, s, e, w, 'plot' if is_plot and not req else ('plot+building' if is_plot else 'building')))
for n_ in notes:
    print('NOTE ' + n_)
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_qa: all checks passed')
