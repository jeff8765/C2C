# -*- coding: utf-8 -*-
"""verify_qh.py - independent post-emit check of the generated QH files (does not import gen_qh).
Adapted from staging/OE/_work/verify_oe.py (round 3) and staging/EL/_work/verify_el.py (round 2).

Re-derives the batch invariants from the XML on disk and from the live mod files (core XML + MLF-enabled modules):
  * schema order of child tags (read from C2C_CIV4EventSchema.xml); no duplicate tags
  * techs exist and are enabled; every trigger has AndPreReqs + ObsoleteTechs and its window opens before it closes
  * required buildings exist, are Earth buildings, unlock before the window closes, and are not replaced inside the window
    by a building the trigger does not also list (a replaced building is inactive: CvCity::isActiveBuilding)
  * building-specific bonuses only where the trigger requires exactly that building
  * trigger gotchas: iPercentGamesActive 100, iWeight > 0, not recurring, bPickCity 1, bShowPlot 0 unless a plot trigger,
    iNumBuildings 1, EventArt name, plot triggers own the plot, pick-player triggers at peace (no bOtherPlayerWar)
  * one choice per trigger with no gold cost, tech gate, research percent, culture or population loss
  * attitude only on pick-player triggers and always both modifiers (canDoEvent greys out iAttitudeModifier against a
    human without iOurAttitudeModifier); bGoldToPlayer only as a payment; OtherPlayerPopup only with an other civ;
    no iTechPercent on pick-player triggers (CvPlayer::isValidEventTech needs the other civ to know the tech)
  * free units: unit exists, the event's PrereqTech is the unit's own tech, and it unlocks before the window closes
  * follow-ups: always applicable, one level deep, with a LocalInfoText
  * no unsafe tags (iFood, BuildingExtraHappies/Healths, free buildings, Python, war, player-wide modifiers ...)
  * text: every key defined once, referenced, ASCII, placeholder set per kind, popup bodies 40-90 words, buttons
  * no collision with text keys or Types of other staged batches
  * art_requests_QH.tsv: header + one event row per trigger, id = EventArt file name
"""
import os, re, sys, glob, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
problems = []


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
UNITS = live_types('CIV4UnitInfos.xml', 'UnitInfo')
SPECIALISTS = live_types('CIV4SpecialistInfos.xml', 'SpecialistInfo')
IMPROVEMENTS = live_types('CIV4ImprovementInfos.xml', 'ImprovementInfo')
print('live reference: %d techs, %d buildings, %d units, %d specialists, %d improvements' % (
    len(TECHS), len(BUILDINGS), len(UNITS), len(SPECIALISTS), len(IMPROVEMENTS)))


def tech_ok(t):
    return t in TECHS and not any(val(e, 'bDisable') == '1' for e in TECHS[t])


def tx(t):
    for e in TECHS.get(t, []):
        v = val(e, 'iGridX')
        if v:
            return int(v)
    return None


def tera(t):
    for e in TECHS.get(t, []):
        v = val(e, 'Era')
        if v:
            return v
    return '?'


def bfield(b, name):
    for e in BUILDINGS.get(b, []):
        v = val(e, name)
        if v:
            return v
    return None


def breplacements(b):
    out = []
    for e in BUILDINGS.get(b, []):
        out += leaves(e, 'ReplacementBuildings', 'BuildingType')
    return out


def bearth(b):
    for e in BUILDINGS.get(b, []):
        cats = set(leaves(e, 'MapCategoryTypes', 'MapCategoryType'))
        if 'MAPCATEGORY_EARTH' in cats:
            return True
    return False


def check_tech(t, where):
    if t not in TECHS:
        bad('%s: tech %s does not exist' % (where, t))
    elif not tech_ok(t):
        bad('%s: tech %s is disabled' % (where, t))


TRIG_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_QH_CIV4EventTriggerInfos.xml')
EVTS_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_QH_CIV4EventInfos.xml')
TEXT_PATH = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_QH_CIV4GameText.xml')
ART_PATH = os.path.join(OUT, 'art_requests_QH.tsv')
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
for f in glob.glob(os.path.join(STAGING, '*', 'Modules', 'Horizons', '*.xml')):
    if os.path.abspath(f) in (os.path.abspath(TRIG_PATH), os.path.abspath(EVTS_PATH)):
        continue
    for el in parse(f).iter():
        if ln(el) and ln(el).endswith('Info') and val(el, 'Type'):
            other_types.add(val(el, 'Type'))
for k in texts:
    if k in other_keys:
        bad('text key %s already exists in another staged batch' % k)

ev_order = schema_order('EventInfo')
tr_order = schema_order('EventTriggerInfo')
PY = ('PythonCallback', 'PythonExpireCheck', 'PythonCanDo', 'PythonHelp', 'PythonCanDoCity', 'PythonCanDoUnit')
PERMANENT = ('iHappy', 'iHealth', 'FreeSpecialistCounts', 'BuildingExtraYields', 'BuildingExtraCommerces', 'PlotExtraYields')
FORBIDDEN_EV = ('EventTimes', 'Properties', 'PropertiesAllCities', 'CommerceModifiers', 'YieldModifiers',
                'BuildingCommerceModifiers', 'iFood', 'iFoodPercent', 'BuildingExtraHappies', 'BuildingExtraHealths',
                'iSpaceProductionMod', 'Tech', 'TechFlavors', 'iTechCostPercent', 'bQuest', 'bGlobal', 'bTeam', 'Building',
                'iBuildingChange', 'bDeclareWar', 'iMinPillage', 'iMaxPillage', 'bGoldenAge', 'iInflationMod',
                'iFreeUnitSupport', 'bDisbandUnit', 'ClearEvents', 'iConvertOwnCities', 'iConvertOtherCities', 'BonusGift',
                'bPickOtherPlayerCity', 'iEspionagePoints')
FORBIDDEN_TR = ('bGlobal', 'bTeam', 'bRecurring', 'bProbabilityBuildingMultiply', 'bProbabilityUnitMultiply', 'PrereqEvents',
                'iMaxPopulation', 'bOtherPlayerWar', 'bPickOtherPlayerCity', 'Civic', 'bPickReligion', 'ReligionsRequired')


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
    if not re.match(r'^EVENT_HZ_QH_[A-Z0-9_]+_\d$', typ):
        bad('event Type %s does not follow EVENT_HZ_QH_<NAME>_<n>' % typ)
    check_order(e, ev_order, typ)
    for tag in PY + FORBIDDEN_EV:
        if any(ln(c) == tag for c in e):
            bad('%s: forbidden tag <%s>' % (typ, tag))
    if val(e, 'Description') != 'TXT_KEY_' + typ:
        bad('%s: Description key is %s' % (typ, val(e, 'Description')))
    if val(e, 'bPickCity') != '1':
        bad('%s: bPickCity is not 1 (every QH effect is a city effect)' % typ)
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
    if val(e, 'bGoldToPlayer') == '1' and g >= 0:
        bad('%s: bGoldToPlayer on a choice that does not pay the other civ' % typ)
    for k in ('Description', 'LocalInfoText', 'OtherPlayerPopup'):
        v = val(e, k)
        if v:
            used[v] += 1
            if v not in texts:
                bad('%s: text key %s is not defined' % (typ, v))
    for c in leaves(e, 'BuildingExtraCommerces', 'CommerceType'):
        if c not in ('COMMERCE_GOLD', 'COMMERCE_RESEARCH', 'COMMERCE_CULTURE', 'COMMERCE_ESPIONAGE'):
            bad('%s: commerce type %s' % (typ, c))
    for y in leaves(e, 'BuildingExtraYields', 'YieldType') + leaves(e, 'PlotExtraYields', 'YieldType'):
        if y not in ('YIELD_FOOD', 'YIELD_PRODUCTION', 'YIELD_COMMERCE'):
            bad('%s: yield type %s' % (typ, y))
    for b in leaves(e, 'BuildingExtraCommerces', 'Building') + leaves(e, 'BuildingExtraYields', 'Building'):
        if b not in BUILDINGS:
            bad('%s: building %s does not exist' % (typ, b))
    for s in leaves(e, 'FreeSpecialistCounts', 'SpecialistType'):
        if s not in SPECIALISTS:
            bad('%s: specialist %s does not exist' % (typ, s))
    if not (0 <= ival(e, 'iTechPercent') <= 10):
        bad('%s: iTechPercent %d outside 0..10' % (typ, ival(e, 'iTechPercent')))
    if ival(e, 'iHappyTurns') < 0 or ival(e, 'iRevoltTurns') < 0 or ival(e, 'iHurryAnger') < 0:
        bad('%s: negative timer' % typ)
    if ival(e, 'iCulture') < 0:
        bad('%s: negative culture' % typ)
    if ival(e, 'iPopulationChange') < 0:
        bad('%s: population loss (none planned in this batch)' % typ)
    if val(e, 'PrereqTech'):
        check_tech(val(e, 'PrereqTech'), typ)
    fu = val(e, 'FreeUnit')
    if fu:
        if fu not in UNITS:
            bad('%s: free unit %s does not exist' % (typ, fu))
        else:
            ut = val(UNITS[fu][0], 'PrereqTech')
            if ut != val(e, 'PrereqTech'):
                bad('%s: free unit %s needs %s but the choice is gated on %s' % (typ, fu, ut, val(e, 'PrereqTech')))
        if ival(e, 'iNumFreeUnits') != 1:
            bad('%s: iNumFreeUnits %d' % (typ, ival(e, 'iNumFreeUnits')))
    our, their = ival(e, 'iOurAttitudeModifier'), ival(e, 'iAttitudeModifier')
    if our != their:
        bad('%s: iOurAttitudeModifier %d and iAttitudeModifier %d differ' % (typ, our, their))

def costs_something(e, depth=0):
    """True if an event costs anything (gold, anger, disorder, happiness, health, relations, population, yields) or has a
    chance follow-up that does - a risk counts as a cost (round-4 rule: one choice per trigger must be fully free)."""
    cost = ival(e, 'iGold') + min(0, ival(e, 'iRandomGold'))
    negs = [int((x.text or '0').strip()) for x in e.iter()
            if ln(x) in ('iExtraCommerce', 'iExtraYield') and (x.text or '').strip().lstrip('-').isdigit()]
    if cost < 0 or ival(e, 'iHurryAnger') or ival(e, 'iRevoltTurns') or ival(e, 'iHappy') < 0 or ival(e, 'iHealth') < 0 \
            or ival(e, 'iAttitudeModifier') < 0 or ival(e, 'iOurAttitudeModifier') < 0 or ival(e, 'iPopulationChange') < 0 \
            or any(n < 0 for n in negs):
        return True
    if depth > 3:
        return False
    for c in e:
        if ln(c) == 'AdditionalEvents':
            for chn in kids(c):
                fe = events.get(val(chn, 'Event'))
                if fe is not None and ival(chn, 'iEventChance') > 0 and costs_something(fe, depth + 1):
                    return True
    return False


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
    if not typ.startswith('EVENTTRIGGER_HZ_QH_'):
        bad('%s: prefix' % typ)
    name = typ[len('EVENTTRIGGER_HZ_QH_'):]
    for tag in PY + FORBIDDEN_TR:
        if val(t, tag) is not None:
            bad('%s: forbidden tag <%s>' % (typ, tag))
    if val(t, 'iPercentGamesActive') != '100':
        bad('%s: iPercentGamesActive' % typ)
    w = ival(t, 'iWeight')
    if w <= 0:
        bad('%s: iWeight %d (must be a positive weight: none of these is a milestone)' % (typ, w))
    pick = val(t, 'bPickPlayer') == '1'
    plot = ival(t, 'iNumPlotsRequired') > 0
    if val(t, 'bPickCity') != '1':
        bad('%s: bPickCity' % typ)
    if plot:
        if val(t, 'bOwnPlot') != '1' or ival(t, 'iNumPlotsRequired') != 1 or val(t, 'bShowPlot') is not None:
            bad('%s: plot trigger needs iNumPlotsRequired 1, bOwnPlot 1 and the default bShowPlot' % typ)
        for imp in leaves(t, 'ImprovementsRequired', 'ImprovementType'):
            if imp not in IMPROVEMENTS:
                bad('%s: improvement %s does not exist' % (typ, imp))
    elif val(t, 'bShowPlot') != '0':
        bad('%s: bShowPlot must be 0 on a trigger without a plot' % typ)
    if pick and ival(t, 'iOtherPlayerShareBorders') < 1:
        bad('%s: a bloodless border quarrel needs iOtherPlayerShareBorders' % typ)
    art = val(t, 'EventArt')
    if art != 'Art/Event_Images/Horizons/hz_qh_%s.dds' % name.lower():
        bad('%s: EventArt is %s' % (typ, art))
    news = leaves(t, 'WorldNewsTexts', 'Text')
    body = leaves(t, 'TriggerTexts', 'Text')
    if news != ['TXT_KEY_EVENTTRIGGER_HZ_QH_' + name] or body != ['TXT_KEY_EVENT_TRIGGER_HZ_QH_%s_1' % name] \
            or leaves(t, 'TriggerTexts', 'Era') != ['NONE']:
        bad('%s: text key naming' % typ)
    for k in news + body:
        used[k] += 1
        if k not in texts:
            bad('%s: text key %s is not defined' % (typ, k))
    # era window
    pre = leaves(t, 'AndPreReqs', 'PrereqTech')
    obs = leaves(t, 'ObsoleteTechs', 'ObsoleteTech')
    if not pre or not obs:
        bad('%s: needs AndPreReqs and ObsoleteTechs' % typ)
        continue
    for x in pre + obs:
        check_tech(x, typ)
    lo = max(tx(x) or 0 for x in pre)
    hi = min(tx(x) or 999 for x in obs)
    if not lo < hi:
        bad('%s: window x%d..x%d is empty' % (typ, lo, hi))
    req = leaves(t, 'BuildingsRequired', 'Building')
    if req and val(t, 'iNumBuildings') != '1':
        bad('%s: iNumBuildings' % typ)
    if len(set(req)) != len(req):
        bad('%s: duplicate required building' % typ)
    for b in req:
        if b not in BUILDINGS:
            bad('%s: building %s does not exist' % (typ, b))
            continue
        if not bearth(b):
            bad('%s: building %s is not an Earth building' % (typ, b))
        bt = bfield(b, 'PrereqTech')
        if bt:
            if not tech_ok(bt):
                bad('%s: building %s hangs on a disabled tech' % (typ, b))
            elif tx(bt) >= hi:
                bad('%s: building %s (x%d) unlocks only after the window closes (x%d)' % (typ, b, tx(bt), hi))
        for r in breplacements(b):
            rt = bfield(r, 'PrereqTech')
            if rt and tx(rt) is not None and tx(rt) < hi and r not in req:
                bad('%s: required %s is replaced by %s (x%d) inside the window and the trigger does not list it' % (
                    typ, b, r, tx(rt)))
    windows.append((typ, lo, hi, tera(max(pre, key=lambda x: tx(x) or 0)), w, req))
    evs = leaves(t, 'Events', 'Event')
    if len(evs) != 3:
        bad('%s: %d choices' % (typ, len(evs)))
    free = False
    costless = False
    for i, en in enumerate(evs):
        if en != 'EVENT_HZ_QH_%s_%d' % (name, i + 1):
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
                and ival(e, 'iPopulationChange') >= 0:
            free = True
        if not costs_something(e):
            costless = True
        if not pick and (ival(e, 'iAttitudeModifier') or ival(e, 'iOurAttitudeModifier') or val(e, 'OtherPlayerPopup')
                         or val(e, 'bGoldToPlayer')):
            bad('%s: other-civ effect on a trigger without bPickPlayer' % en)
        if pick and ival(e, 'iTechPercent'):
            bad('%s: iTechPercent on a pick-player trigger' % en)
        if not plot and any(ln(c) == 'PlotExtraYields' for c in e):
            bad('%s: PlotExtraYields on a trigger without a plot (the event plot would be the city tile)' % en)
        for b in leaves(e, 'BuildingExtraCommerces', 'Building') + leaves(e, 'BuildingExtraYields', 'Building'):
            if req != [b]:
                bad('%s: bonus on %s but the trigger requires %s' % (en, b, req))
        fu = val(e, 'FreeUnit')
        if fu and fu in UNITS:
            ut = val(UNITS[fu][0], 'PrereqTech')
            if ut and tx(ut) is not None and tx(ut) >= hi:
                bad('%s: free unit %s unlocks only after the window closes' % (en, fu))
    if not free:
        bad('%s: no unconditional choice' % typ)
    if not costless:
        bad('%s: no choice that costs nothing (gold, anger, disorder, happiness, health, relations, population, yields, '
            'or a follow-up risk of any of these)' % typ)
    mine = [e for n2, e in events.items() if re.match(r'^EVENT_HZ_QH_%s_\d$' % re.escape(name), n2)]
    for e in mine:
        en = val(e, 'Type')
        for c in e:
            if ln(c) == 'AdditionalEvents':
                for chn in kids(c):
                    fe, pc = val(chn, 'Event'), ival(chn, 'iEventChance')
                    followups.add(fe)
                    if [ln(x) for x in kids(chn)] != ['Event', 'iEventChance']:
                        bad('%s: EventChance child order' % en)
                    if fe not in events or not fe.startswith('EVENT_HZ_QH_%s_' % name) or fe in evs:
                        bad('%s: follow-up %s is missing, foreign or also a button' % (en, fe))
                    if not (0 < pc < 100):
                        bad('%s: follow-up chance %d' % (en, pc))

for fe in followups:
    e = events.get(fe)
    if e is None:
        continue
    if not val(e, 'LocalInfoText'):
        bad('%s: follow-up without LocalInfoText (the player would not be told)' % fe)
    if ival(e, 'iGold') < 0 or val(e, 'PrereqTech') or ival(e, 'iTechPercent') or ival(e, 'iPopulationChange') < 0 \
            or ival(e, 'iCulture') or ival(e, 'iAttitudeModifier') or val(e, 'FreeUnit') or val(e, 'OtherPlayerPopup'):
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

# placeholders per kind (CvPlayer::initTriggeredData fills the popup body, applyEvent the others)
pick_names = set(val(t, 'Type')[len('EVENTTRIGGER_HZ_QH_'):] for t in TRIG.iter()
                 if ln(t) == 'EventTriggerInfo' and val(t, 'bPickPlayer') == '1')
bld_names = set(val(t, 'Type')[len('EVENTTRIGGER_HZ_QH_'):] for t in TRIG.iter()
                if ln(t) == 'EventTriggerInfo' and leaves(t, 'BuildingsRequired', 'Building'))
PH = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
for k, eng in texts.items():
    if used[k] == 0:
        bad('text key %s is never referenced' % k)
    m = re.match(r'^TXT_KEY_(EVENTTRIGGER|EVENT_TRIGGER|NEWS_EVENT|EVENTOTHER|EVENT)_HZ_QH_([A-Z0-9_]+?)(?:_(\d))?$', k)
    if not m:
        bad('text key %s does not follow the naming scheme' % k)
        continue
    kind, nm = m.group(1), m.group(2)
    if kind == 'EVENTTRIGGER':
        allowed = {'%s1_civ_adjective', '%s2_city'} | ({'%s4_civ_adjective'} if nm in pick_names else set())
    elif kind == 'EVENT_TRIGGER':
        allowed = {'%s2_city'} | ({'%s1_civ_adjective'} if nm in pick_names else set()) | (
            {'%s5_building'} if nm in bld_names else set())
    elif kind in ('NEWS_EVENT', 'EVENTOTHER'):
        allowed = {'%s1_civ_adjective', '%s2_city'}
    else:
        allowed = set()
    ph = set(PH.findall(eng))
    if ph - allowed:
        bad('%s: placeholders %s not valid in this text' % (k, sorted(ph - allowed)))
    if '%' in PH.sub('', eng):
        bad('%s: bare percent sign' % k)
    for ch in '<>&[]"!':
        if ch in eng:
            bad('%s: character %r' % (k, ch))
    n = len(eng.split())
    if kind == 'EVENT_TRIGGER' and not (40 <= n <= 90):
        bad('%s: %d words' % (k, n))
    if kind != 'EVENT' and '%s2_city' not in eng:
        bad('%s: text does not name the city' % k)
    if kind == 'EVENT' and (n > 14 or not eng.endswith('.')):
        bad('%s: button text length/punctuation' % k)
    if kind == 'EVENT_TRIGGER' and nm in pick_names and '%s1_civ_adjective' not in eng:
        bad('%s: pick-player popup does not name the other civilization' % k)

lines = open(ART_PATH, encoding='ascii').read().rstrip('\n').split('\n')
if lines[0] != 'id\tkind\ttitle\tsubject\tnotes':
    bad('art_requests_QH.tsv header is %r' % lines[0])
rows = [l.split('\t') for l in lines[1:]]
want = ['hz_qh_' + t[len('EVENTTRIGGER_HZ_QH_'):].lower() for t in trig_types]
if [r[0] for r in rows] != want:
    bad('art_requests_QH.tsv does not list the triggers one per row in file order')
for r in rows:
    if len(r) != 5 or r[1] != 'event' or len(r[3].split()) < 30 or 'no letters' not in (r[3] + r[4]).lower():
        bad('art_requests_QH.tsv row %s' % r[:2])

print('triggers %d, events %d (choices %d, follow-ups %d), text keys %d, art rows %d' % (
    len(trig_types), len(events), len(offered), len(followups), len(texts), len(rows)))
print('windows (grid x of the latest prerequisite .. first obsolete tech):')
for typ, lo, hi, era, w, req in windows:
    print('  %-38s x%-3d..x%-3d %-22s weight %-3d %s' % (typ[len('EVENTTRIGGER_HZ_QH_'):], lo, hi, era, w,
                                                       ', '.join(b[9:] for b in req) or '-'))
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_qh: all checks passed')
