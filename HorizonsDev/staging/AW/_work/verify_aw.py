# -*- coding: utf-8 -*-
"""verify_aw.py - independent post-emit check of the generated AW files (does not import gen_aw).
Adapted from staging/QA/_work/verify_qa.py (round 4).

Re-derives the batch rules from the XML on disk and the live mod (core XML + enabled modules):
  * schema order of child tags (read from C2C_CIV4EventSchema.xml), no duplicate child tags
  * exactly the 18 space wonders of ROUND6_GUIDE (AS table), one trigger each, bound to exactly its own feature
    (FeaturesRequired = [FEATURE_PLATY_HZ_NW_<NAME>]), iNumPlotsRequired 1, bOwnPlot 1, NO bPickCity, not recurring,
    no ObsoleteTechs, iWeight -1 with PythonCanDo hzAtlasStoryTurn (review A, AV-1), iPercentGamesActive 100, EventArt hz_av_<name>.dds, text key naming
  * the prerequisite tech exists, is enabled (no bDisable) and is late (grid column 99 or later)
  * three events per trigger, named after it, each bPickCity 1 (the nearest city gets the effects)
  * a free choice in every story (no gold cost, anger, disorder, negative happy / health, culture, population change)
  * the three choices are of different kinds (different effect signatures)
  * no forbidden effect: iFeatureChange / FeatureType (would delete the wonder), improvements, bonuses, routes,
    iTechPercent / Tech (int32 overflow on the capstone), buildings, iFood, BuildingExtraHappies / Healths, population,
    player-wide modifiers, Properties, Python, follow-ups, quests
  * PlotExtraYields at most +1 per yield; specialists exist
  * texts: every key defined once and referenced, ASCII, no percent sign, allowed placeholders, popup body 60-120 words
    naming the city and the wonder, buttons up to 14 words ending in a full stop; no collision with other staged
    batches or the mod's GameText
  * art_AW.tsv: header + one alias row per trigger "hz_av_<name> event = hz_nw_<name>"
Features not yet installed (batch AS) are listed as PENDING, not counted as problems.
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

WONDERS = ['TYCHO', 'SHACKLETON', 'CALORIS', 'MAXWELL_MONTES', 'OLYMPUS_MONS', 'VALLES_MARINERIS', 'GREAT_RED_SPOT',
           'LOKI_PATERA', 'CONAMARA_CHAOS', 'VALHALLA', 'SATURN_HEXAGON', 'SHANGRI_LA', 'TIGER_STRIPES', 'WUNDA',
           'GREAT_DARK_SPOT', 'TRITON_GEYSERS', 'HALLEY', 'ARROKOTH']
# word(s) that must appear in the popup body so the player knows which wonder it is (the text has no feature argument)
WONDER_WORDS = {'TYCHO': ['tycho'], 'SHACKLETON': ['shackleton'], 'CALORIS': ['caloris'], 'MAXWELL_MONTES': ['maxwell montes'],
                'OLYMPUS_MONS': ['olympus mons'], 'VALLES_MARINERIS': ['valles marineris'], 'GREAT_RED_SPOT': ['great red spot'],
                'LOKI_PATERA': ['loki patera'], 'CONAMARA_CHAOS': ['conamara chaos'], 'VALHALLA': ['valhalla'],
                'SATURN_HEXAGON': ['hexagon', 'saturn'], 'SHANGRI_LA': ['shangri-la', 'dune'], 'TIGER_STRIPES': ['tiger stripes', 'enceladus'],
                'WUNDA': ['wunda'], 'GREAT_DARK_SPOT': ['great dark spot'], 'TRITON_GEYSERS': ['triton', 'geysers'],
                'HALLEY': ['halley', 'comet'], 'ARROKOTH': ['arrokoth']}


def bad(msg):
    problems.append(msg)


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
        for m in parse(mlf).iter():
            if ln(m) == 'Module' and val(m, 'Directory') and val(m, 'bLoad') == '1':
                walk(os.path.join(d, val(m, 'Directory')))
    walk(os.path.join(ASSETS, 'Modules'))
    return out


MODULE_DIRS = mlf_enabled_dirs()


def live_types(kind_suffix, element, extra_roots=()):
    res = {}
    files = []
    roots = [os.path.join(ASSETS, 'XML')] + MODULE_DIRS + list(extra_roots)
    for r in roots:
        for base, dirs, fs in os.walk(r):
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
            if ln(el) == element and val(el, 'Type'):
                res.setdefault(val(el, 'Type'), []).append(el)
    return res


TECHS = live_types('CIV4TechInfos.xml', 'TechInfo')
FEATURES = live_types('CIV4FeatureInfos.xml', 'FeatureInfo')
STAGED_FEATURES = {}
for f in glob.glob(os.path.join(STAGING, '*', 'Modules', 'Horizons', '*_CIV4FeatureInfos.xml')):
    for el in parse(f).iter():
        if ln(el) == 'FeatureInfo' and val(el, 'Type'):
            STAGED_FEATURES[val(el, 'Type')] = os.path.relpath(f, STAGING)
SPECIALISTS = live_types('CIV4SpecialistInfos.xml', 'SpecialistInfo')
# the 18 landmarks: live (once installed) or staged by batch AB
LANDMARKS = {}
for t, els in live_types('CIV4BuildingInfos.xml', 'BuildingInfo').items():
    if t.startswith('BUILDING_HZ_WONDER_OF_NATURE_'):
        LANDMARKS[t] = els[0]
for f in glob.glob(os.path.join(STAGING, 'AB', 'Modules', 'Horizons', '*_CIV4BuildingInfos.xml')):
    for el in parse(f).iter():
        if ln(el) == 'BuildingInfo' and (val(el, 'Type') or '').startswith('BUILDING_HZ_WONDER_OF_NATURE_'):
            LANDMARKS.setdefault(val(el, 'Type'), el)
print('live reference: %d techs, %d features (+%d staged), %d specialists' % (len(TECHS), len(FEATURES), len(STAGED_FEATURES), len(SPECIALISTS)))

TRIG_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_AW_CIV4EventTriggerInfos.xml')
EVTS_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_AW_CIV4EventInfos.xml')
TEXT_PATH = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AW_CIV4GameText.xml')
ART_PATH = os.path.join(OUT, 'art_AW.tsv')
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

other_keys, other_types = set(), set()
for f in glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    if os.path.abspath(f) != os.path.abspath(TEXT_PATH):
        for t in parse(f).iter():
            if ln(t) == 'TEXT':
                other_keys.add(val(t, 'Tag'))
for f in glob.glob(os.path.join(STAGING, '*', 'Modules', 'Horizons', '*_CIV4Event*.xml')):
    if os.path.abspath(f) not in (os.path.abspath(TRIG_PATH), os.path.abspath(EVTS_PATH)):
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

ev_order, tr_order = schema_order('EventInfo'), schema_order('EventTriggerInfo')
FORBIDDEN_EVENT = ('FeatureType', 'iFeatureChange', 'ImprovementType', 'iImprovementChange', 'BonusType', 'iBonusChange',
                   'RouteType', 'iRouteChange', 'BonusRevealed', 'BonusGift', 'Tech', 'TechFlavors', 'iTechPercent',
                   'iTechCostPercent', 'PrereqTech', 'Building', 'iBuildingChange', 'BuildingExtraYields',
                   'BuildingExtraCommerces', 'BuildingExtraHappies', 'BuildingExtraHealths', 'iFood', 'iFoodPercent',
                   'iPopulationChange', 'CommerceModifiers', 'YieldModifiers', 'BuildingCommerceModifiers', 'Properties',
                   'PropertiesAllCities', 'PythonCallback', 'PythonExpireCheck', 'PythonCanDo', 'PythonHelp',
                   'AdditionalEvents', 'ClearEvents', 'EventTimes', 'bQuest', 'bGlobal', 'bTeam', 'bGoldenAge',
                   'bDeclareWar', 'FreeUnit', 'iNumFreeUnits', 'iSpaceProductionMod', 'iInflationMod', 'LocalInfoText')
FORBIDDEN_TRIGGER = ('bOwnPlot', 'bRecurring', 'bGlobal', 'bTeam', 'ObsoleteTechs', 'TerrainsRequired',
                     'ImprovementsRequired', 'BonusesRequired', 'RoutesRequired', 'iPlotType', 'bPickPlayer',
                     'PrereqEvents', 'PythonCanDoCity', 'PythonCanDoUnit', 'PythonCallback', 'bShowPlot')
PACER = 'hzAtlasStoryTurn'   # batch AY, HzAtlas module: gameTurn % 12 == rank of the trigger among EVENTTRIGGER_HZ_AV_*
EFFECTS = ('iGold', 'iRandomGold', 'iCulture', 'iHappy', 'iHealth', 'iHurryAnger', 'iHappyTurns', 'iRevoltTurns',
           'FreeSpecialistCounts', 'PlotExtraYields')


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


events = collections.OrderedDict()
for e in EVTS.iter():
    if ln(e) != 'EventInfo':
        continue
    typ = val(e, 'Type')
    if typ in events:
        bad('event %s defined twice' % typ)
    if typ in other_types:
        bad('event %s collides with another staged batch' % typ)
    events[typ] = e
    check_order(e, ev_order, typ)
    for tag in FORBIDDEN_EVENT:
        if any(ln(c) == tag for c in e):
            bad('%s: forbidden tag <%s>' % (typ, tag))
    if val(e, 'Description') != 'TXT_KEY_' + typ:
        bad('%s: Description key is %s' % (typ, val(e, 'Description')))
    used[val(e, 'Description')] += 1
    if val(e, 'Description') not in texts:
        bad('%s: text key missing' % typ)
    if val(e, 'bPickCity') != '1':
        bad('%s: bPickCity is not 1 (the nearest city must receive the effects)' % typ)
    if not val(e, 'Button') or val(e, 'iAIValue') is None:
        bad('%s: Button / iAIValue' % typ)
    g, rg = ival(e, 'iGold'), ival(e, 'iRandomGold')
    if (g or rg) and val(e, 'bGameSpeedScale') != '1':
        bad('%s: gold without bGameSpeedScale' % typ)
    if rg and not g:
        bad('%s: iRandomGold without iGold' % typ)
    if g and rg and (g > 0) != (rg > 0):
        bad('%s: iGold and iRandomGold differ in sign' % typ)
    if not any(ival(e, x) for x in EFFECTS[:-2]) and not leaves(e, 'FreeSpecialistCounts', 'SpecialistType') \
            and not leaves(e, 'PlotExtraYields', 'YieldType'):
        bad('%s: no effect at all' % typ)
    for s, n in pairs(e, 'FreeSpecialistCounts', 'SpecialistType', 'iFreeSpecialistCount'):
        if s not in SPECIALISTS:
            bad('%s: specialist %s does not exist' % (typ, s))
        if not (1 <= int(n) <= 2):
            bad('%s: %s free specialists (1-2 wanted)' % (typ, n))
    ys = pairs(e, 'PlotExtraYields', 'YieldType', 'iExtraYield')
    if len(set(y for y, _ in ys)) != len(ys):
        bad('%s: a yield listed twice in PlotExtraYields' % typ)
    for y, n in ys:
        if y not in ('YIELD_FOOD', 'YIELD_PRODUCTION', 'YIELD_COMMERCE') or int(n) != 1:
            bad('%s: plot yield %s %s (only +1 allowed)' % (typ, y, n))
    for x in ('iHappyTurns', 'iHurryAnger', 'iRevoltTurns', 'iCulture'):
        if ival(e, x) < 0:
            bad('%s: negative %s' % (typ, x))
    if ival(e, 'iRevoltTurns') or ival(e, 'iHurryAnger'):
        bad('%s: disorder / anger is not used in this batch (review A, AW-1)' % typ)


def signature(e):
    sig = set()
    for x in ('iCulture', 'iHappy', 'iHealth', 'iHappyTurns'):
        if ival(e, x) > 0:
            sig.add(x)
    if ival(e, 'iGold') > 0:
        sig.add('gold+')
    for s, _ in pairs(e, 'FreeSpecialistCounts', 'SpecialistType', 'iFreeSpecialistCount'):
        sig.add(s)
    for y, _ in pairs(e, 'PlotExtraYields', 'YieldType', 'iExtraYield'):
        sig.add('plot:' + y)
    return frozenset(sig)


trig_types, offered, table = [], set(), []
for t in TRIG.iter():
    if ln(t) != 'EventTriggerInfo':
        continue
    typ = val(t, 'Type')
    trig_types.append(typ)
    if typ in other_types:
        bad('trigger %s collides with another staged batch' % typ)
    check_order(t, tr_order, typ)
    m = re.match(r'^EVENTTRIGGER_HZ_AV_([A-Z_]+)$', typ)
    name = m.group(1) if m else None
    if name not in WONDERS:
        bad('%s: not one of the 18 space wonders' % typ)
        continue
    for tag in FORBIDDEN_TRIGGER:
        if val(t, tag) is not None:
            bad('%s: unexpected tag <%s>' % (typ, tag))
    if val(t, 'iPercentGamesActive') != '100':
        bad('%s: iPercentGamesActive' % typ)
    if ival(t, 'iWeight') != -1:
        bad('%s: iWeight %d (review A, AV-1: -1, paced by %s)' % (typ, ival(t, 'iWeight'), PACER))
    if val(t, 'PythonCanDo') != PACER:
        bad('%s: PythonCanDo is %s, want the pacer %s' % (typ, val(t, 'PythonCanDo'), PACER))
    # lead's decision 2026-11-13: the city that keeps the wonder's own landmark, then the wonder among its 37 plots
    if val(t, 'iNumPlotsRequired') != '1' or val(t, 'bPickCity') != '1' or val(t, 'iNumBuildings') != '1':
        bad('%s: needs bPickCity 1, iNumBuildings 1 and iNumPlotsRequired 1' % typ)
    land = 'BUILDING_HZ_WONDER_OF_NATURE_' + name
    if leaves(t, 'BuildingsRequired', 'Building') != [land]:
        bad('%s: BuildingsRequired is %s, want exactly [%s]' % (typ, leaves(t, 'BuildingsRequired', 'Building'), land))
    lb = LANDMARKS.get(land)
    land_x = -1
    if lb is None:
        bad('%s: landmark %s is neither live nor staged' % (typ, land))
    else:
        if leaves(lb, 'PrereqOrFeature', 'FeatureType') != ['FEATURE_PLATY_HZ_NW_' + name]:
            bad('%s: %s does not require exactly its own wonder in PrereqOrFeature' % (typ, land))
        if val(lb, 'ObsoleteTech') or leaves(lb, 'ReplacementBuildings', 'BuildingType'):
            bad('%s: %s can go obsolete or be replaced (the trigger needs it ACTIVE)' % (typ, land))
        bt = val(lb, 'PrereqTech')
        land_x = int(val(TECHS[bt][0], 'iGridX') or 0) if bt in TECHS else -1
    feats = leaves(t, 'FeaturesRequired', 'FeatureType')
    want = 'FEATURE_PLATY_HZ_NW_' + name
    if feats != [want]:
        bad('%s: FeaturesRequired is %s, want exactly [%s]' % (typ, feats, want))
    if want in FEATURES:
        pass
    elif want in STAGED_FEATURES:
        notes.append('PENDING %s: staged in %s, not yet installed' % (want, STAGED_FEATURES[want]))
    else:
        notes.append('PENDING %s: not installed and not staged yet (batch AS)' % want)
    if val(t, 'EventArt') != 'Art/Event_Images/Horizons/hz_av_%s.dds' % name.lower():
        bad('%s: EventArt %s' % (typ, val(t, 'EventArt')))
    news, body = leaves(t, 'WorldNewsTexts', 'Text'), leaves(t, 'TriggerTexts', 'Text')
    if news != ['TXT_KEY_EVENTTRIGGER_HZ_AV_' + name] or body != ['TXT_KEY_EVENT_TRIGGER_HZ_AV_%s_1' % name] \
            or leaves(t, 'TriggerTexts', 'Era') != ['NONE']:
        bad('%s: text key naming' % typ)
    for k in news + body:
        used[k] += 1
        if k not in texts:
            bad('%s: text key %s missing' % (typ, k))
    if body and body[0] in texts:
        low = texts[body[0]].lower()
        for w in WONDER_WORDS[name]:
            if w not in low:
                bad('%s: popup body does not name the wonder (%r)' % (typ, w))
    pre = leaves(t, 'AndPreReqs', 'PrereqTech') + leaves(t, 'OrPreReqs', 'PrereqTech')
    if len(pre) != 1:
        bad('%s: want exactly one prerequisite tech, found %s' % (typ, pre))
    xs = []
    for x in pre:
        if x not in TECHS:
            bad('%s: tech %s does not exist' % (typ, x))
            continue
        if any(val(e, 'bDisable') == '1' for e in TECHS[x]):
            bad('%s: tech %s is disabled' % (typ, x))
        gx = int(val(TECHS[x][0], 'iGridX') or 0)
        xs.append(gx)
        if gx < 99:
            bad('%s: tech %s (x%d) is not late (Nanotech or later wanted)' % (typ, x, gx))
        if gx < land_x:
            bad('%s: story tech %s (x%d) is pointlessly earlier than its landmark tech (x%d)' % (typ, x, gx, land_x))
    evs = leaves(t, 'Events', 'Event')
    if evs != ['EVENT_HZ_AV_%s_%d' % (name, i) for i in (1, 2, 3)]:
        bad('%s: events %s (want _1.._3)' % (typ, evs))
    free, sigs = False, []
    for en in evs:
        e = events.get(en)
        if e is None:
            bad('%s: event %s not defined' % (typ, en))
            continue
        offered.add(en)
        sigs.append(signature(e))
        if ival(e, 'iGold') >= 0 and ival(e, 'iRandomGold') >= 0 and not ival(e, 'iHurryAnger') and not ival(e, 'iRevoltTurns') \
                and ival(e, 'iHappy') >= 0 and ival(e, 'iHealth') >= 0 and not ival(e, 'iCulture') and not ival(e, 'iGold'):
            free = True
    if not free:
        bad('%s: no choice that costs nothing at all' % typ)
    if len(set(sigs)) != len(sigs):
        bad('%s: two choices of the same kind (effect signatures %s)' % (typ, [sorted(s) for s in sigs]))
    table.append((name, pre[0] if pre else '?', xs[0] if xs else -1, ival(t, 'iWeight'),
                  val(lb, 'PrereqTech') if lb is not None else '?', land_x))

if sorted(r[0] for r in table) != sorted(WONDERS):
    bad('triggers do not cover exactly the 18 space wonders: missing %s' % sorted(set(WONDERS) - set(r[0] for r in table)))
for en in events:
    if en not in offered:
        bad('%s: event is not offered by any trigger' % en)

PH = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
for k, eng in texts.items():
    if used[k] == 0:
        bad('text key %s is never referenced' % k)
    if k.startswith('TXT_KEY_EVENTTRIGGER_HZ_AV_'):
        kind, allowed = 'news', {'%s1_civ_adjective', '%s2_city'}
    elif k.startswith('TXT_KEY_EVENT_TRIGGER_HZ_AV_'):
        kind, allowed = 'body', {'%s2_city'}
    elif k.startswith('TXT_KEY_EVENT_HZ_AV_'):
        kind, allowed = 'button', set()
    else:
        bad('text key %s does not follow the naming scheme' % k)
        continue
    if set(PH.findall(eng)) - allowed:
        bad('%s: placeholders %s not valid in %s text' % (k, sorted(set(PH.findall(eng)) - allowed), kind))
    if '%' in PH.sub('', eng):
        bad('%s: bare percent sign' % k)
    for c in '<>&[]"':
        if c in eng:
            bad('%s: character %r' % (k, c))
    n = len(eng.split())
    if kind == 'body' and not (60 <= n <= 120):
        bad('%s: body has %d words (60-120)' % (k, n))
    if kind == 'news' and not (10 <= n <= 30):
        bad('%s: news has %d words (10-30)' % (k, n))
    if kind in ('body', 'news') and '%s2_city' not in eng:
        bad('%s: does not name the city' % k)
    if kind == 'button' and (n > 14 or not eng.endswith('.')):
        bad('%s: button text length / punctuation' % k)
    for w in ('alien', 'extraterrestrial', 'warp', 'hyperspace', 'wormhole', 'interstellar', 'discovered by'):
        if re.search(r'\b%s' % w, eng.lower()):
            bad('%s: banned phrase %r' % (k, w))
    # British spelling, as the rest of the pack (review A, AW-3)
    for w in re.findall(r'\b(\w*(?:meters?|center|centers|vapor|color|gray|harbor|favor|neighbor|\w{3,}iz(?:e|es|ed|ing|ation)))\b', eng.lower()):
        if w not in ('size', 'sizes', 'prize', 'seize', 'seized', 'magnetometer', 'magnetometers', 'altimeter'):
            bad('%s: American spelling %r' % (k, w))
    if 'kilometer' in eng.lower():
        bad('%s: American spelling kilometer' % k)

lines = open(ART_PATH, encoding='ascii').read().rstrip('\n').split('\n')
if lines[0] != 'id\tkind\tsubject\tbrief':
    bad('art_AW.tsv header is %r' % lines[0])
rows = [l.split('\t') for l in lines[1:]]
want_rows = [('hz_av_' + t[len('EVENTTRIGGER_HZ_AV_'):].lower()) for t in trig_types]
if [r[0] for r in rows] != want_rows:
    bad('art_AW.tsv does not list the triggers one per row in file order')
for r in rows:
    if len(r) != 4 or r[1] != 'event' or r[2] != '= hz_nw_' + r[0][len('hz_av_'):]:
        bad('art_AW.tsv row %s is not an alias row' % r[:3])

print('triggers %d, events %d, text keys %d, art rows %d' % (len(trig_types), len(events), len(texts), len(rows)))
print('  wonder             story tech                          landmark tech                       first possible')
for name, tech, x, w, btech, bx in table:
    print('  %-18s %-34s x%3d  %-34s x%3d  x%3d' % (name, tech, x, btech, bx, max(x, bx)))
for n_ in notes:
    print('NOTE ' + n_)
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_aw: all checks passed')
