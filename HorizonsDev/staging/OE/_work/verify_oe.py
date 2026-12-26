# -*- coding: utf-8 -*-
"""verify_oe.py - independent post-emit check of the generated OE files (does not import gen_oe).
Adapted from staging/EV/_work/verify_out.py.

Re-derives the batch invariants from the XML on disk and from the live mod files:
  * schema order of child tags (order read from C2C_CIV4EventSchema.xml)
  * every building / tech referenced exists in live XML (or is a round-3 OH Type from ROUND3_GUIDE.md, reported apart);
    techs are not disabled; live buildings are orbital (MapCategoryTypes CISLUNAR / SOLAR_SYSTEM)
  * trigger gotchas (iPercentGamesActive, iWeight, iNumBuildings, bPickCity, bShowPlot, EventArt name, iMinPopulation)
  * choice availability: one choice per trigger with no gold cost, tech gate, tech percent, culture or population loss
  * iTechPercent only on triggers that go obsolete at a mandatory prerequisite of TECH_KARDASHEV_ASCENSION, <= 10
  * building-specific bonuses only where the trigger requires exactly that building
  * recurring triggers carry no permanent effects; follow-ups always applicable, one level deep, with a LocalInfoText
  * no unsafe tags (iFood, BuildingExtraHappies/Healths, Properties, Python ...)
  * text: every key defined once, referenced, ASCII, placeholder set per kind, popup bodies 40-90 words
  * art_requests_OE.tsv: header + one event row per trigger, id = EventArt file name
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


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()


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


def live_types(kind_suffix, element):
    res = {}
    files = []
    for base, dirs, fs in os.walk(os.path.join(ASSETS, 'XML')):
        for f in fs:
            if f.lower().endswith(kind_suffix.lower()):
                files.append(os.path.join(base, f))
    for d in mlf_enabled_dirs():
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
print('live reference: %d techs, %d buildings' % (len(TECHS), len(BUILDINGS)))

# OH Types promised by the round-3 guide (the coordinator's batch; may not be staged yet)
guide = open(os.path.join(HZ, 'content', 'ROUND3_GUIDE.md'), encoding='utf-8').read()
oh_section = guide[guide.index('## OH roster'):guide.index('## House rules')]
OH_TYPES = set(re.findall(r'BUILDING_HZ_[A-Z0-9_]+', oh_section))
staged_hz = set()
for f in glob.glob(os.path.join(STAGING, '*', 'Modules', 'Horizons', '*_CIV4BuildingInfos.xml')):
    for el in parse(f).iter():
        if ln(el) == 'BuildingInfo':
            staged_hz.add(val(el, 'Type'))
print('OH roster in ROUND3_GUIDE.md: %d Types; staged HZ buildings found: %d' % (len(OH_TYPES), len(staged_hz)))


def tech_disabled(t):
    return any(val(e, 'bDisable') == '1' for e in TECHS[t])


def building_live(b):
    for e in BUILDINGS[b]:
        pt = val(e, 'PrereqTech')
        if pt:
            return pt in TECHS and not tech_disabled(pt)
    return True


def building_orbital(b):
    for e in BUILDINGS[b]:
        cats = set(leaves(e, 'MapCategoryTypes', 'MapCategoryType'))
        if cats and cats <= {'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM'}:
            return True
    return False


pending_oh = set()


def check_building(b, where):
    if b.startswith('BUILDING_HZ_'):
        if b in staged_hz:
            return
        if b in OH_TYPES:
            pending_oh.add(b)
            return
        bad('%s: Horizons building %s is neither staged nor in the OH roster' % (where, b))
        return
    if b not in BUILDINGS:
        bad('%s: building %s does not exist in live XML' % (where, b))
    elif not building_live(b):
        bad('%s: building %s hangs on a disabled tech' % (where, b))
    elif not building_orbital(b):
        bad('%s: building %s is not an orbital-only building' % (where, b))


def check_tech(t, where):
    if t not in TECHS:
        bad('%s: tech %s does not exist' % (where, t))
    elif tech_disabled(t):
        bad('%s: tech %s is disabled' % (where, t))


kard = TECHS['TECH_KARDASHEV_ASCENSION'][0]
kard_or = leaves(kard, 'OrPreReqs', 'PrereqTech')
kard_and = leaves(kard, 'AndPreReqs', 'PrereqTech')
GUARDS = set(kard_and) | (set(kard_or) if len(kard_or) == 1 else set())
print('Kardashev Ascension iCost %s; mandatory prerequisites usable as overflow guards: %s' % (val(kard, 'iCost'), sorted(GUARDS)))

TRIG_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_OE_CIV4EventTriggerInfos.xml')
EVTS_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_OE_CIV4EventInfos.xml')
TEXT_PATH = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_OE_CIV4GameText.xml')
ART_PATH = os.path.join(OUT, 'art_requests_OE.tsv')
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

# collisions with other staged batches (text keys and Types)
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
PERMANENT = ('iHappy', 'iHealth', 'FreeSpecialistCounts', 'BuildingExtraYields', 'BuildingExtraCommerces', 'BuildingExtraHappies',
             'BuildingExtraHealths', 'bGoldenAge', 'iInflationMod', 'iFreeUnitSupport', 'Building', 'iBuildingChange')
FORBIDDEN = ('EventTimes', 'Properties', 'PropertiesAllCities', 'CommerceModifiers', 'YieldModifiers', 'BuildingCommerceModifiers',
             'iFood', 'iFoodPercent', 'BuildingExtraHappies', 'BuildingExtraHealths', 'iSpaceProductionMod', 'Tech', 'TechFlavors',
             'iTechCostPercent', 'bQuest', 'bGlobal', 'bTeam', 'Building', 'iBuildingChange', 'FreeUnit', 'PrereqTech')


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
    if not re.match(r'^EVENT_HZ_[A-Z0-9_]+_\d$', typ):
        bad('event Type %s does not follow EVENT_HZ_<NAME>_<n>' % typ)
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
    for b in leaves(e, 'BuildingExtraCommerces', 'Building') + leaves(e, 'BuildingExtraYields', 'Building'):
        check_building(b, typ)
    for c in leaves(e, 'BuildingExtraCommerces', 'CommerceType'):
        if c not in ('COMMERCE_GOLD', 'COMMERCE_RESEARCH', 'COMMERCE_CULTURE', 'COMMERCE_ESPIONAGE'):
            bad('%s: commerce type %s' % (typ, c))
    for y in leaves(e, 'BuildingExtraYields', 'YieldType'):
        if y not in ('YIELD_FOOD', 'YIELD_PRODUCTION', 'YIELD_COMMERCE'):
            bad('%s: yield type %s' % (typ, y))
    if not (0 <= ival(e, 'iTechPercent') <= 10):
        bad('%s: iTechPercent %d outside 0..10' % (typ, ival(e, 'iTechPercent')))
    if ival(e, 'iHappyTurns') < 0 or ival(e, 'iRevoltTurns') < 0 or ival(e, 'iHurryAnger') < 0:
        bad('%s: negative timer' % typ)
    if ival(e, 'iCulture') < 0:
        bad('%s: negative culture' % typ)

offered, followups = set(), set()
trig_types = []
for t in TRIG.iter():
    if ln(t) != 'EventTriggerInfo':
        continue
    typ = val(t, 'Type')
    trig_types.append(typ)
    if typ in other_types:
        bad('trigger %s collides with another staged batch' % typ)
    check_order(t, tr_order, typ)
    name = typ[len('EVENTTRIGGER_HZ_'):]
    if not typ.startswith('EVENTTRIGGER_HZ_'):
        bad('%s: prefix' % typ)
    for tag in PY + ('bGlobal', 'bTeam', 'bProbabilityBuildingMultiply', 'bProbabilityUnitMultiply', 'PrereqEvents', 'iMaxPopulation'):
        if val(t, tag) is not None:
            bad('%s: forbidden tag <%s>' % (typ, tag))
    if val(t, 'iPercentGamesActive') != '100':
        bad('%s: iPercentGamesActive' % typ)
    w = ival(t, 'iWeight')
    rec = val(t, 'bRecurring') == '1'
    if w == 0 or w < -1 or (w == -1 and rec):
        bad('%s: iWeight %d / recurring %s' % (typ, w, rec))
    if val(t, 'bPickCity') != '1' or val(t, 'bShowPlot') != '0' or val(t, 'iNumBuildings') != '1':
        bad('%s: bPickCity / bShowPlot / iNumBuildings' % typ)
    minpop = ival(t, 'iMinPopulation')
    if minpop < 20:
        bad('%s: iMinPopulation %d (OE triggers are megacity events)' % (typ, minpop))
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
    req = leaves(t, 'BuildingsRequired', 'Building')
    if not req or len(set(req)) != len(req):
        bad('%s: BuildingsRequired empty or with duplicates' % typ)
    for b in req:
        check_building(b, typ)
    obs = leaves(t, 'ObsoleteTechs', 'ObsoleteTech')
    for o in obs:
        check_tech(o, typ)
    evs = leaves(t, 'Events', 'Event')
    if not (2 <= len(evs) <= 3):
        bad('%s: %d choices' % (typ, len(evs)))
    free = False
    has_techpct = False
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
        if cost >= 0 and not val(e, 'PrereqTech') and not ival(e, 'iTechPercent') and not ival(e, 'iCulture') and ival(e, 'iPopulationChange') >= 0:
            free = True
        if ival(e, 'iTechPercent'):
            has_techpct = True
        for k in ('iHappy', 'iHealth'):
            if 0 < abs(ival(e, k)) < 3:
                bad('%s: %s %d is noise in a megacity (rescale 2026-11-12: at least 3)' % (en, k, ival(e, k)))
        if 0 < ival(e, 'iHurryAnger') < 4:
            bad('%s: iHurryAnger %d is noise in a megacity (at least 4)' % (en, ival(e, 'iHurryAnger')))
        if cost < 0 and ival(e, 'iHappyTurns') and not (ival(e, 'iCulture') or ival(e, 'iHappy') or ival(e, 'iHealth')
                                                        or ival(e, 'iPopulationChange') > 0 or any(ln(c) in ('BuildingExtraCommerces', 'BuildingExtraYields') for c in e)):
            bad('%s: gold-costing choice whose only reward is iHappyTurns' % en)
        if ival(e, 'iPopulationChange') < 0 and minpop + ival(e, 'iPopulationChange') < 1:
            bad('%s: population loss can be greyed out at the minimum size' % en)
        if w == -1 and (cost < 0 or ival(e, 'iHurryAnger') or ival(e, 'iRevoltTurns') or ival(e, 'iPopulationChange') < 0
                        or ival(e, 'iHappy') < 0 or ival(e, 'iHealth') < 0 or any(ln(c) == 'AdditionalEvents' for c in e)):
            bad('%s: milestone choice with a cost' % en)
        for b in leaves(e, 'BuildingExtraCommerces', 'Building') + leaves(e, 'BuildingExtraYields', 'Building'):
            if req != [b]:
                bad('%s: bonus on %s but the trigger requires %s' % (en, b, req))
    if not free:
        bad('%s: no unconditional choice' % typ)
    if has_techpct and not (set(obs) & GUARDS):
        bad('%s: iTechPercent without an ObsoleteTech among %s' % (typ, sorted(GUARDS)))
    if obs and not has_techpct:
        bad('%s: ObsoleteTechs without an iTechPercent choice (unexpected)' % typ)
    mine = [e for n2, e in events.items() if re.match(r'^EVENT_HZ_%s_\d$' % re.escape(name), n2)]
    for e in mine:
        en = val(e, 'Type')
        for c in e:
            if ln(c) == 'AdditionalEvents':
                for ch in kids(c):
                    fe, pc = val(ch, 'Event'), ival(ch, 'iEventChance')
                    followups.add(fe)
                    if [ln(x) for x in kids(ch)] != ['Event', 'iEventChance']:
                        bad('%s: EventChance child order' % en)
                    if fe not in events or not fe.startswith('EVENT_HZ_%s_' % name) or fe in evs:
                        bad('%s: follow-up %s is missing, foreign or also a button' % (en, fe))
                    if not (0 < pc < 100):
                        bad('%s: follow-up chance %d' % (en, pc))
        if rec:
            for tag in PERMANENT:
                if any(ln(c) == tag for c in e):
                    bad('%s: permanent effect <%s> on a recurring trigger' % (en, tag))

for fe in followups:
    e = events.get(fe)
    if e is None:
        continue
    if not val(e, 'LocalInfoText'):
        bad('%s: follow-up without LocalInfoText (the player would not be told)' % fe)
    if ival(e, 'iGold') < 0 or val(e, 'PrereqTech') or ival(e, 'iTechPercent') or ival(e, 'iPopulationChange') < 0 or ival(e, 'iCulture'):
        bad('%s: follow-up could be inapplicable when rolled' % fe)
    if any(ln(c) in ('AdditionalEvents', 'ClearEvents') for c in e):
        bad('%s: follow-up with its own AdditionalEvents/ClearEvents (keep chains one level deep)' % fe)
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
    if k.startswith('TXT_KEY_EVENTTRIGGER_HZ_'):
        kind, allowed = 'news', {'%s1_civ_adjective', '%s2_city'}
    elif k.startswith('TXT_KEY_EVENT_TRIGGER_HZ_'):
        kind, allowed = 'body', {'%s2_city', '%s5_building'}
    elif k.startswith('TXT_KEY_NEWS_EVENT_HZ_'):
        kind, allowed = 'local', {'%s1_civ_adjective', '%s2_city'}
    elif k.startswith('TXT_KEY_EVENT_HZ_'):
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
    for w in ('alien', 'extraterrestrial', 'warp', 'faster than light', 'hyperspace', 'wormhole', 'another star', 'other stars', 'interstellar'):
        if re.search(r'\b' + w, eng.lower()):
            bad('%s: theme word %r' % (k, w))

lines = open(ART_PATH, encoding='ascii').read().rstrip('\n').split('\n')
if lines[0] != 'id\tkind\ttitle\tsubject\tnotes':
    bad('art_requests_OE.tsv header is %r' % lines[0])
rows = [l.split('\t') for l in lines[1:]]
want = ['hz_' + t[len('EVENTTRIGGER_HZ_'):].lower() for t in trig_types]
if [r[0] for r in rows] != want:
    bad('art_requests_OE.tsv does not list the triggers one per row in file order')
for r in rows:
    if len(r) != 5 or r[1] != 'event' or len(r[3].split()) < 30:
        bad('art_requests_OE.tsv row %s' % r[:2])

print('triggers %d, events %d (choices %d, follow-ups %d), text keys %d, art rows %d' % (
    len(trig_types), len(events), len(offered), len(followups), len(texts), len(rows)))
if pending_oh:
    print('OH Types referenced but not staged yet (expected until batch OH lands): %s' % ', '.join(sorted(pending_oh)))
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_oe: all checks passed')
