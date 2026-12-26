# -*- coding: utf-8 -*-
"""verify_out.py - independent post-emit check of the three generated EV files (does not import gen_ev).

Re-derives the batch invariants from the XML on disk and from the live mod files:
  * schema order of child tags (order read from C2C_CIV4EventSchema.xml)
  * every building / tech / specialist referenced exists in live XML; techs are not disabled
  * trigger gotchas (iPercentGamesActive, iWeight, iNumBuildings, bPickCity, bShowPlot, EventArt name)
  * choice availability: one choice per trigger with no gold cost, tech gate, tech percent, culture or negative population
  * iTechPercent only on triggers that go obsolete at a mandatory prerequisite of TECH_KARDASHEV_ASCENSION
  * building-specific bonuses only where the trigger requires exactly that building
  * recurring triggers carry no permanent effects; follow-ups are always applicable and have a LocalInfoText
  * text: every key defined once, referenced, ASCII, placeholder set per kind, popup bodies 40-90 words
"""
import os, re, sys, glob, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
ASSETS = os.path.join(MOD, 'Assets')
STAGING = os.path.dirname(OUT)
HZ_WONDERS = {'BUILDING_HZ_NOBEL_FOUNDATION', 'BUILDING_HZ_TOUR_DE_FRANCE', 'BUILDING_HZ_YELLOWSTONE', 'BUILDING_HZ_GUTENBERGS_PRESS',
              'BUILDING_HZ_ROYAL_SOCIETY', 'BUILDING_HZ_GUIDE_MICHELIN'}
problems = []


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


# ---------------------------------------------------------------- live reference data, read straight from the mod
def schema_order(name):
    src = open(os.path.join(ASSETS, 'XML', 'Schema', 'C2C_CIV4EventSchema.xml'), encoding='utf-8', errors='replace').read()
    m = re.search(r'<ElementType name="%s"[^>]*>(.*?)</ElementType>' % name, src, re.S)
    return re.findall(r'<element type="(\w+)"', m.group(1))


def mlf_enabled_dirs():
    """Module directories enabled through the chain of MLF files (bLoad 1)."""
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
    """Type -> element for every live info of one kind (core XML tree + enabled module leaves)."""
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
SPECIALISTS = live_types('CIV4SpecialistInfos.xml', 'SpecialistInfo')
print('live reference: %d techs, %d buildings, %d specialists' % (len(TECHS), len(BUILDINGS), len(SPECIALISTS)))


def tech_disabled(t):
    return any(val(e, 'bDisable') == '1' for e in TECHS[t])


def building_live(b):
    """A building is live when one of its definitions has no tech or an enabled tech."""
    for e in BUILDINGS[b]:
        pt = val(e, 'PrereqTech')
        if pt:
            return pt in TECHS and not tech_disabled(pt)
    return True


staged_wonders = set()
for f in glob.glob(os.path.join(STAGING, 'H*', 'Modules', 'Horizons', '*_CIV4BuildingInfos.xml')):
    for el in parse(f).iter():
        if ln(el) == 'BuildingInfo':
            staged_wonders.add(val(el, 'Type'))

kard = TECHS['TECH_KARDASHEV_ASCENSION'][0]
kard_or = leaves(kard, 'OrPreReqs', 'PrereqTech')
kard_and = leaves(kard, 'AndPreReqs', 'PrereqTech')
GUARDS = set(kard_and) | (set(kard_or) if len(kard_or) == 1 else set())
print('Kardashev Ascension: iCost %s; mandatory prerequisites usable as overflow guards: %s' % (val(kard, 'iCost'), sorted(GUARDS)))

# ---------------------------------------------------------------- the generated files
TRIG = parse(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EV_CIV4EventTriggerInfos.xml'))
EVTS = parse(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EV_CIV4EventInfos.xml'))
TEXT_PATH = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_EV_CIV4GameText.xml')
TEXT = parse(TEXT_PATH)
for p in (os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EV_CIV4EventTriggerInfos.xml'),
          os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EV_CIV4EventInfos.xml'), TEXT_PATH, os.path.join(OUT, 'event_art.tsv')):
    raw = open(p, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        bad('%s is not pure ASCII' % os.path.basename(p))
    if b'\r' in raw:
        bad('%s has CR characters (expected plain LF)' % os.path.basename(p))

texts = collections.OrderedDict()
for t in TEXT.iter():
    if ln(t) == 'TEXT':
        tags = [ln(c) for c in kids(t)]
        if tags != ['Tag', 'English']:
            bad('TEXT entry with children %s' % tags)
        k = val(t, 'Tag')
        if k in texts:
            bad('text key %s defined twice' % k)
        texts[k] = val(t, 'English')
used = collections.Counter()

existing_keys = set()
agt = os.path.join(os.path.dirname(STAGING), 'survey', 'all_gametext_tags.txt')
if os.path.isfile(agt):
    for line in open(agt, encoding='utf-8', errors='replace'):
        existing_keys.add(line.split('\t')[0].strip())
for k in texts:
    if k in existing_keys:
        bad('text key %s already exists in the mod' % k)

events = collections.OrderedDict()
ev_order = schema_order('EventInfo')
tr_order = schema_order('EventTriggerInfo')
PY = ('PythonCallback', 'PythonExpireCheck', 'PythonCanDo', 'PythonHelp', 'PythonCanDoCity', 'PythonCanDoUnit')
PERMANENT = ('iHappy', 'iHealth', 'FreeSpecialistCounts', 'BuildingExtraYields', 'BuildingExtraCommerces', 'BuildingExtraHappies',
             'BuildingExtraHealths', 'bGoldenAge', 'iInflationMod', 'iFreeUnitSupport', 'Building', 'iBuildingChange')
FORBIDDEN = ('EventTimes', 'Properties', 'PropertiesAllCities', 'CommerceModifiers', 'YieldModifiers', 'BuildingCommerceModifiers',
             'iFood', 'iFoodPercent', 'BuildingExtraHappies', 'BuildingExtraHealths', 'iSpaceProductionMod', 'Tech', 'TechFlavors',
             'iTechCostPercent', 'bQuest', 'bGlobal', 'bTeam')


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


def check_building(b, where):
    if b in HZ_WONDERS:
        if b not in staged_wonders:
            bad('%s: tie-in wonder %s is not in any staged batch yet' % (where, b))
        return
    if b not in BUILDINGS:
        bad('%s: building %s does not exist in live XML' % (where, b))
    elif not building_live(b):
        bad('%s: building %s hangs on a disabled tech' % (where, b))


def check_tech(t, where):
    if t not in TECHS:
        bad('%s: tech %s does not exist' % (where, t))
    elif tech_disabled(t):
        bad('%s: tech %s is disabled' % (where, t))


for e in EVTS.iter():
    if ln(e) != 'EventInfo':
        continue
    typ = val(e, 'Type')
    if typ in events:
        bad('event %s defined twice' % typ)
    events[typ] = e
    if not re.match(r'^EVENT_HZ_[A-Z0-9_]+_\d$', typ):
        bad('event Type %s does not follow EVENT_HZ_<NAME>_<n>' % typ)
    check_order(e, ev_order, typ)
    for tag in PY + FORBIDDEN:
        if val(e, tag) is not None or any(ln(c) == tag for c in e):
            bad('%s: forbidden tag <%s>' % (typ, tag))
    if val(e, 'Description') != 'TXT_KEY_' + typ:
        bad('%s: Description key is %s' % (typ, val(e, 'Description')))
    if val(e, 'bPickCity') != '1':
        bad('%s: bPickCity is not 1' % typ)
    if val(e, 'iAIValue') != '1' or not val(e, 'Button'):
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
    pt = val(e, 'PrereqTech')
    if pt:
        check_tech(pt, typ)
    for b in leaves(e, 'BuildingExtraCommerces', 'Building') + leaves(e, 'BuildingExtraYields', 'Building'):
        check_building(b, typ)
    for c in leaves(e, 'BuildingExtraCommerces', 'CommerceType'):
        if c not in ('COMMERCE_GOLD', 'COMMERCE_RESEARCH', 'COMMERCE_CULTURE', 'COMMERCE_ESPIONAGE'):
            bad('%s: commerce type %s' % (typ, c))
    for y in leaves(e, 'BuildingExtraYields', 'YieldType'):
        if y not in ('YIELD_FOOD', 'YIELD_PRODUCTION', 'YIELD_COMMERCE'):
            bad('%s: yield type %s' % (typ, y))
    for s in leaves(e, 'FreeSpecialistCounts', 'SpecialistType'):
        if s not in SPECIALISTS:
            bad('%s: specialist %s does not exist' % (typ, s))
    for n in leaves(e, 'FreeSpecialistCounts', 'iFreeSpecialistCount'):
        if int(n) <= 0:
            bad('%s: free specialist count must be positive (the DLL ignores others)' % typ)
    if ival(e, 'iTechPercent') > 10 or ival(e, 'iTechPercent') < 0:
        bad('%s: iTechPercent %d outside 1..10' % (typ, ival(e, 'iTechPercent')))
    if ival(e, 'iHappyTurns') < 0 or ival(e, 'iRevoltTurns') < 0 or ival(e, 'iHurryAnger') < 0:
        bad('%s: negative timer' % typ)

offered, followups = set(), set()
trig_types = []
for t in TRIG.iter():
    if ln(t) != 'EventTriggerInfo':
        continue
    typ = val(t, 'Type')
    trig_types.append(typ)
    check_order(t, tr_order, typ)
    name = typ[len('EVENTTRIGGER_HZ_'):]
    if not typ.startswith('EVENTTRIGGER_HZ_'):
        bad('%s: prefix' % typ)
    for tag in PY + ('bGlobal', 'bTeam', 'bProbabilityBuildingMultiply', 'bProbabilityUnitMultiply', 'PrereqEvents'):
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
        for b in leaves(e, 'BuildingExtraCommerces', 'Building') + leaves(e, 'BuildingExtraYields', 'Building'):
            if req != [b]:
                bad('%s: bonus on %s but the trigger requires %s' % (en, b, req))
    if not free:
        bad('%s: no unconditional choice' % typ)
    if has_techpct and not (set(obs) & GUARDS):
        bad('%s: iTechPercent without an ObsoleteTech among %s' % (typ, sorted(GUARDS)))
    if obs and not has_techpct:
        bad('%s: ObsoleteTechs without an iTechPercent choice (unexpected)' % typ)
    # follow-ups reachable from this trigger's choices
    mine = [e for n2, e in events.items() if n2.startswith('EVENT_HZ_%s_' % name) and re.match(r'^EVENT_HZ_%s_\d$' % re.escape(name), n2)]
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
        # the installed (Sep 2024) DLL's AI_eventValue recurses through AdditionalEvents without a cycle guard
        bad('%s: follow-up with its own AdditionalEvents/ClearEvents (keep chains one level deep)' % fe)
for en in events:
    if en not in offered and en not in followups:
        bad('%s: event is neither a choice nor a follow-up' % en)
    if en in offered and en in followups:
        bad('%s: both a choice and a follow-up' % en)
if len(set(trig_types)) != len(trig_types):
    bad('duplicate trigger Types')

# ---------------------------------------------------------------- text rules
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
    if kind == 'body' and '%s2_city' not in eng:
        bad('%s: popup body does not name the city' % k)
    if kind == 'button' and (n > 14 or not eng.endswith('.')):
        bad('%s: button text length/punctuation' % k)
    for w in ('alien', 'extraterrestrial life', 'warp', 'faster than light', 'hyperspace', 'another star', 'other stars', 'interstellar'):
        if w in eng.lower():
            bad('%s: theme word %r' % (k, w))

# ---------------------------------------------------------------- art list
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(OUT, 'event_art.tsv'), encoding='ascii')]
if [r[1] for r in rows] != trig_types:
    bad('event_art.tsv does not list the triggers one per line in file order')
for r in rows:
    if len(r) != 3 or r[0] != 'hz_' + r[1][len('EVENTTRIGGER_HZ_'):].lower() or len(r[2].split()) < 12:
        bad('event_art.tsv row %s' % r[:2])

print('triggers %d, events %d (choices %d, follow-ups %d), text keys %d, art rows %d' % (
    len(trig_types), len(events), len(offered), len(followups), len(texts), len(rows)))
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_out: all checks passed')
