# -*- coding: utf-8 -*-
"""verify_qz.py - independent post-emit check of the generated QZ files (does not import gen_qz).
Adapted from staging/OE/_work/verify_oe.py and staging/EL/_work/verify_el.py.

Re-derives the batch invariants from the XML on disk, the live mod XML and the DLL source of this build:
  * schema order of EventInfo / EventTriggerInfo children (order read from C2C_CIV4EventSchema.xml)
  * every tech / building / unit / promotion / unit combat / feature / improvement exists in live XML; techs enabled
  * tech windows: opening column (AndPreReqs, required building) before the ObsoleteTechs column; a required building
    neither goes obsolete nor is replaced by an unlisted building inside the window
  * trigger gotchas (iPercentGamesActive 100, positive iWeight, iNumBuildings, bPickCity, bShowPlot, EventArt name)
  * one choice per trigger that costs nothing: no gold cost, anger, disorder, happiness / health / population / yield
    loss, research percent, tech gate, culture or grant, and no chance of a follow-up that costs something
  * follow-ups: applicable when rolled, one level deep, with LocalInfoText, reached by a choice
  * no unsafe tags (iFood, BuildingExtraHappies/Healths, Python, Properties ...); PlotExtraYields only on plot triggers
  * memorial buildings: iCost -1 and nothing a city could build them with; no continuous requirement that could switch
    them off; granted by exactly one button choice (Building + iBuildingChange 1, bPickCity) of a non-recurring trigger
  * DLL proof of the grant path (text checks in engine/c2c/Sources) and the live precedent (an event granting a
    building that has no iCost)
  * text: every key defined once and referenced, ASCII, placeholders per kind, word counts, no clash with the mod or
    other staged batches; English building names unused anywhere in the mod (tools/hz_names.json)
  * art_requests_QZ.tsv: six columns, one event row per trigger (id = EventArt file), one icon row per memorial
"""
import os, re, sys, glob, json, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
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


def has(el, name):
    return any(ln(c) == name for c in el)


def leaves(el, block, leaf):
    for c in el:
        if ln(c) == block:
            return [(x.text or '').strip() for x in c.iter() if ln(x) == leaf]
    return []


def infos(paths, element):
    res = {}
    for p in paths:
        for el in parse(p).iter():
            if ln(el) == element:
                t = val(el, 'Type')
                if t:
                    res[t] = el
    return res


# ------------------------------------------------------------------ live reference
XMLD = os.path.join(ASSETS, 'XML')
TECHS = infos([os.path.join(XMLD, 'Technologies', 'CIV4TechInfos.xml')], 'TechInfo')
BUILDINGS = infos(sorted(glob.glob(os.path.join(XMLD, 'Buildings', '*_CIV4BuildingInfos.xml'))), 'BuildingInfo')
UNITS = infos(sorted(glob.glob(os.path.join(XMLD, 'Units', '*_CIV4UnitInfos.xml'))), 'UnitInfo')
PROMOS = infos([os.path.join(XMLD, 'Units', 'CIV4PromotionInfos.xml')], 'PromotionInfo')
COMBATS = infos(sorted(glob.glob(os.path.join(XMLD, 'Units', '*CIV4UnitCombatInfos.xml'))), 'UnitCombatInfo')
FEATURES = infos([os.path.join(XMLD, 'Terrain', 'CIV4FeatureInfos.xml')], 'FeatureInfo')
IMPROVEMENTS = infos([os.path.join(XMLD, 'Terrain', 'CIV4ImprovementInfos.xml')], 'ImprovementInfo')
LIVE_EVENTS = infos([os.path.join(XMLD, 'Events', 'CIV4EventInfos.xml')], 'EventInfo')
print('live reference: %d techs, %d core buildings, %d units, %d promotions, %d unit combats, %d features, %d improvements'
      % (len(TECHS), len(BUILDINGS), len(UNITS), len(PROMOS), len(COMBATS), len(FEATURES), len(IMPROVEMENTS)))


def tx(t):
    return int(val(TECHS[t], 'iGridX'))


def tech_ok(t, where):
    if t not in TECHS:
        bad('%s: tech %s does not exist' % (where, t))
        return False
    if val(TECHS[t], 'bDisable') == '1':
        bad('%s: tech %s is disabled' % (where, t))
        return False
    return True


# ------------------------------------------------------------------ the batch
P = lambda *a: os.path.join(OUT, *a)
TRIG_PATH = P('Modules', 'Horizons', 'Horizons_QZ_CIV4EventTriggerInfos.xml')
EVTS_PATH = P('Modules', 'Horizons', 'Horizons_QZ_CIV4EventInfos.xml')
BLDG_PATH = P('Modules', 'Horizons', 'Horizons_QZ_CIV4BuildingInfos.xml')
TEXT_PATH = P('XML', 'GameText', 'Modules', 'Horizons', 'Horizons_QZ_CIV4GameText.xml')
ART_PATH = P('art_requests_QZ.tsv')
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

# collisions with the mod and with other staged batches
other_keys, other_types, other_art = set(), set(), set()
for f in glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    if os.path.abspath(f) != os.path.abspath(TEXT_PATH):
        for t in parse(f).iter():
            if ln(t) == 'TEXT':
                other_keys.add(val(t, 'Tag'))
for f in glob.glob(os.path.join(STAGING, '*', 'Modules', 'Horizons', '*.xml')):
    if os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(f)))) == os.path.abspath(OUT):
        continue
    for el in parse(f).iter():
        if ln(el) and ln(el).endswith('Info') and val(el, 'Type'):
            other_types.add(val(el, 'Type'))
for f in glob.glob(os.path.join(STAGING, '*', 'art_requests_*.tsv')):
    if os.path.abspath(f) != os.path.abspath(ART_PATH):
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


# ------------------------------------------------------------------ memorial buildings
MEMO = collections.OrderedDict()
CONTINUOUS = ('PrereqTech', 'TechTypes', 'ObsoleteTech', 'Bonus', 'PrereqBonuses', 'PrereqAndBonus', 'PrereqOrBonuses',
              'PrereqVicinityBonus', 'PrereqOrVicinityBonuses', 'PrereqRawVicinityBonus', 'iPrereqPopulation',
              'iMaxPopAllowed', 'bPrereqPower', 'bFreshWater', 'bPrereqWar', 'bRequiresActiveCivics', 'PrereqOrCivics',
              'PrereqAndCivics', 'ReligionType', 'PrereqReligion', 'StateReligion', 'ReplacementBuildings',
              'iNumPopulationEmployed', 'bAutoBuild', 'FreeBuilding', 'iCostSizeModifier', 'iHurryCostModifier',
              'PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqAmountBuildings', 'iMaxGlobalInstances',
              'iMaxPlayerInstances', 'MovieDefineTag', 'SpecialBuildingType')
for b in BLDG.iter():
    if ln(b) != 'BuildingInfo':
        continue
    t = val(b, 'Type')
    MEMO[t] = b
    if t in BUILDINGS or t in other_types:
        bad('%s: building Type collides with the mod or another staged batch' % t)
    if val(b, 'iCost') != '-1':
        bad('%s: iCost must be -1 (no city may build a memorial)' % t)
    for tag in CONTINUOUS:
        if has(b, tag):
            bad('%s: <%s> on a memorial (it must have no build path and no condition that can switch it off)' % (t, tag))
    if leaves(b, 'MapCategoryTypes', 'MapCategoryType') != ['MAPCATEGORY_EARTH']:
        bad('%s: MapCategoryTypes must be exactly MAPCATEGORY_EARTH' % t)
    if val(b, 'ArtDefineTag') != 'ART_DEF_' + t:
        bad('%s: ArtDefineTag' % t)
    for tag, suf in (('Description', ''), ('Civilopedia', '_PEDIA'), ('Strategy', '_STRATEGY')):
        k = val(b, tag)
        used[k] += 1
        if k != 'TXT_KEY_%s%s' % (t, suf) or k not in texts:
            bad('%s: <%s> key %s missing or misnamed' % (t, tag, k))
    if ival(b, 'iHappiness') > 1:
        bad('%s: more than +1 happiness for a small memorial' % t)
    cc = [int(x) for x in leaves(b, 'CommerceChanges', 'iCommerce')]
    if cc and max(cc) > 3:
        bad('%s: commerce above +3 for a small memorial' % t)
    for uc in leaves(b, 'UnitCombatFreeExperiences', 'UnitCombatType'):
        if uc not in COMBATS:
            bad('%s: unknown unit combat %s' % (t, uc))
print('memorials: %s' % ', '.join(MEMO))

# ------------------------------------------------------------------ events
events = collections.OrderedDict()
PY = ('PythonCallback', 'PythonExpireCheck', 'PythonCanDo', 'PythonHelp', 'PythonCanDoCity', 'PythonCanDoUnit')
FORBIDDEN = ('EventTimes', 'Properties', 'PropertiesAllCities', 'CommerceModifiers', 'YieldModifiers',
             'BuildingCommerceModifiers', 'iFood', 'iFoodPercent', 'BuildingExtraHappies', 'BuildingExtraHealths',
             'iSpaceProductionMod', 'Tech', 'TechFlavors', 'iTechCostPercent', 'bQuest', 'bGlobal', 'bTeam', 'UnitName',
             'iInflationMod', 'iFreeUnitSupport', 'bDeclareWar', 'iConvertOwnCities', 'iConvertOtherCities')
PERMANENT = ('iHappy', 'iHealth', 'FreeSpecialistCounts', 'BuildingExtraYields', 'BuildingExtraCommerces', 'Building',
             'iBuildingChange', 'PlotExtraYields', 'UnitCombatPromotions', 'PromoteUnits')
grants = collections.defaultdict(list)
for e in EVTS.iter():
    if ln(e) != 'EventInfo':
        continue
    typ = val(e, 'Type')
    if typ in events:
        bad('event %s defined twice' % typ)
    if typ in other_types or typ in LIVE_EVENTS:
        bad('event %s collides with the mod or another staged batch' % typ)
    events[typ] = e
    if not re.match(r'^EVENT_HZ_QZ_[A-Z0-9_]+_\d$', typ):
        bad('event Type %s does not follow EVENT_HZ_QZ_<NAME>_<n>' % typ)
    check_order(e, ev_order, typ)
    for tag in PY + FORBIDDEN:
        if has(e, tag):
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
    if not (0 <= ival(e, 'iTechPercent') <= 10):
        bad('%s: iTechPercent %d outside 0..10' % (typ, ival(e, 'iTechPercent')))
    for k in ('iHappyTurns', 'iRevoltTurns', 'iHurryAnger', 'iCulture'):
        if ival(e, k) < 0:
            bad('%s: negative %s' % (typ, k))
    if has(e, 'FreeUnit'):
        u = val(e, 'FreeUnit')
        if u not in UNITS:
            bad('%s: unknown unit %s' % (typ, u))
        else:
            if val(UNITS[u], 'iCost') != '-1' or val(UNITS[u], 'Combat') != 'UNITCOMBAT_SUBDUED':
                bad('%s: free unit %s is not a subdued animal (iCost -1, UNITCOMBAT_SUBDUED)' % (typ, u))
            if leaves(UNITS[u], 'MapCategoryTypes', 'MapCategoryType') != ['MAPCATEGORY_EARTH']:
                bad('%s: free unit %s is not an Earth unit' % (typ, u))
        if ival(e, 'iNumFreeUnits') != 1:
            bad('%s: iNumFreeUnits must be 1' % typ)
    for uc in leaves(e, 'UnitCombatPromotions', 'UnitCombat'):
        if uc not in COMBATS:
            bad('%s: unknown unit combat %s' % (typ, uc))
    for pr in leaves(e, 'UnitCombatPromotions', 'Promotion'):
        if pr not in PROMOS:
            bad('%s: unknown promotion %s' % (typ, pr))
    for y in leaves(e, 'PlotExtraYields', 'YieldType'):
        if y not in ('YIELD_FOOD', 'YIELD_PRODUCTION', 'YIELD_COMMERCE'):
            bad('%s: yield type %s' % (typ, y))
    if has(e, 'Building') or has(e, 'iBuildingChange'):
        b = val(e, 'Building')
        if ival(e, 'iBuildingChange') != 1:
            bad('%s: iBuildingChange must be 1' % typ)
        if b not in MEMO:
            bad('%s: grants %s, which is not a memorial of this batch' % (typ, b))
        grants[b].append(typ)

# ------------------------------------------------------------------ triggers
def has_cost(e):
    """The event takes something away: gold, anger, disorder, happiness, health, population or a yield / commerce."""
    negs = [int((x.text or '0').strip()) for x in e.iter()
            if ln(x) in ('iExtraYield', 'iExtraCommerce') and (x.text or '').strip().lstrip('-').isdigit()]
    return (ival(e, 'iGold') + min(0, ival(e, 'iRandomGold')) < 0 or ival(e, 'iHurryAnger') != 0
            or ival(e, 'iRevoltTurns') != 0 or ival(e, 'iHappy') < 0 or ival(e, 'iHealth') < 0
            or ival(e, 'iPopulationChange') < 0 or any(n < 0 for n in negs))


def costless(e):
    """Round-4 rule for the always-available choice: costs nothing and can never be greyed out - no cost of any kind,
    no research percent or tech gate, no culture (refused near the int32 culture ceiling), no building grant (refused
    if the city has it), and no chance of a follow-up that costs something."""
    if has_cost(e) or val(e, 'PrereqTech') or ival(e, 'iTechPercent') or ival(e, 'iCulture') or has(e, 'Building'):
        return False
    for c in e:
        if ln(c) == 'AdditionalEvents':
            for ch in kids(c):
                fe = events.get(val(ch, 'Event'))
                if fe is None or has_cost(fe):
                    return False
    return True


costless_choices = collections.OrderedDict()
offered, followups, trig_types, windows = set(), set(), [], []
for t in TRIG.iter():
    if ln(t) != 'EventTriggerInfo':
        continue
    typ = val(t, 'Type')
    trig_types.append(typ)
    name = typ[len('EVENTTRIGGER_HZ_QZ_'):]
    if not typ.startswith('EVENTTRIGGER_HZ_QZ_'):
        bad('%s: prefix' % typ)
    if typ in other_types:
        bad('trigger %s collides with another staged batch' % typ)
    check_order(t, tr_order, typ)
    for tag in PY + ('bGlobal', 'bTeam', 'bRecurring', 'bProbabilityBuildingMultiply', 'bProbabilityUnitMultiply',
                     'PrereqEvents', 'iMaxPopulation', 'bPickPlayer', 'UnitsRequired'):
        if has(t, tag):
            bad('%s: unexpected tag <%s> (all QZ triggers are one-time city events)' % (typ, tag))
    if val(t, 'iPercentGamesActive') != '100':
        bad('%s: iPercentGamesActive' % typ)
    w = ival(t, 'iWeight')
    if w <= 0:
        bad('%s: iWeight %d' % (typ, w))
    if val(t, 'bPickCity') != '1':
        bad('%s: bPickCity' % typ)
    plotty = has(t, 'iNumPlotsRequired')
    if plotty:
        if val(t, 'iNumPlotsRequired') != '1' or val(t, 'bOwnPlot') != '1' or has(t, 'bShowPlot'):
            bad('%s: plot trigger needs iNumPlotsRequired 1, bOwnPlot 1 and no bShowPlot' % typ)
        for f in leaves(t, 'FeaturesRequired', 'FeatureType'):
            if f not in FEATURES:
                bad('%s: unknown feature %s' % (typ, f))
        for i in leaves(t, 'ImprovementsRequired', 'ImprovementType'):
            if i not in IMPROVEMENTS:
                bad('%s: unknown improvement %s' % (typ, i))
        if not (leaves(t, 'FeaturesRequired', 'FeatureType') or leaves(t, 'ImprovementsRequired', 'ImprovementType')):
            bad('%s: plot trigger without a feature or improvement requirement' % typ)
    elif val(t, 'bShowPlot') != '0':
        bad('%s: bShowPlot must be 0 on a trigger without a plot requirement' % typ)
    art = val(t, 'EventArt')
    if art != 'Art/Event_Images/Horizons/hz_qz_%s.dds' % name.lower():
        bad('%s: EventArt is %s' % (typ, art))
    news = leaves(t, 'WorldNewsTexts', 'Text')
    body = leaves(t, 'TriggerTexts', 'Text')
    if news != ['TXT_KEY_EVENTTRIGGER_HZ_QZ_' + name] or body != ['TXT_KEY_EVENT_TRIGGER_HZ_QZ_%s_1' % name] \
            or leaves(t, 'TriggerTexts', 'Era') != ['NONE']:
        bad('%s: text key naming' % typ)
    for k in news + body:
        used[k] += 1
        if k not in texts:
            bad('%s: text key %s is not defined' % (typ, k))
    # tech window
    pre = leaves(t, 'AndPreReqs', 'PrereqTech')
    obs = leaves(t, 'ObsoleteTechs', 'ObsoleteTech')
    req = leaves(t, 'BuildingsRequired', 'Building')
    if req and val(t, 'iNumBuildings') != '1':
        bad('%s: BuildingsRequired without iNumBuildings 1' % typ)
    if len(set(req)) != len(req):
        bad('%s: duplicate required building' % typ)
    for x in pre + obs:
        tech_ok(x, typ)
    if not obs:
        bad('%s: no ObsoleteTechs (era gating)' % typ)
    opens = [tx(x) for x in pre if x in TECHS]
    btechs = []
    for b in req:
        if b not in BUILDINGS:
            bad('%s: required building %s is not a live core building' % (typ, b))
            continue
        bt = val(BUILDINGS[b], 'PrereqTech')
        if bt and tech_ok(bt, '%s (via %s)' % (typ, b)):
            btechs.append(tx(bt))
    if btechs:
        opens.append(min(btechs))
    lo = max(opens) if opens else 0
    hi = min(tx(o) for o in obs if o in TECHS) if obs else 999
    if lo >= hi:
        bad('%s: window empty (opens x%d, obsolete x%d)' % (typ, lo, hi))
    for b in req:
        if b not in BUILDINGS:
            continue
        ot = val(BUILDINGS[b], 'ObsoleteTech')
        if ot and ot in TECHS and lo < tx(ot) < hi and not any(r in req for r in leaves(BUILDINGS[b], 'ReplacementBuildings', 'BuildingType')):
            notes.append('%s: required %s goes obsolete at x%d inside the window' % (typ, b, tx(ot)))
        for r in leaves(BUILDINGS[b], 'ReplacementBuildings', 'BuildingType'):
            rt = val(BUILDINGS[r], 'PrereqTech') if r in BUILDINGS else None
            if rt in TECHS and tx(rt) < hi and r not in req:
                bad('%s: %s can be replaced by %s (x%d) inside the window x%d-%d and the trigger does not list it'
                    % (typ, b, r, tx(rt), lo, hi))
    windows.append((typ, lo, hi, w))
    # choices
    evs = leaves(t, 'Events', 'Event')
    if len(evs) != 3:
        bad('%s: %d choices' % (typ, len(evs)))
    free = False
    for i, en in enumerate(evs):
        if en != 'EVENT_HZ_QZ_%s_%d' % (name, i + 1):
            bad('%s: choice %s is not named/numbered after the trigger' % (typ, en))
        e = events.get(en)
        if e is None:
            bad('%s: choice %s is not defined' % (typ, en))
            continue
        offered.add(en)
        if val(e, 'LocalInfoText'):
            bad('%s: a button choice with LocalInfoText (reserved for follow-ups)' % en)
        if costless(e):
            free = True
            costless_choices.setdefault(typ, []).append(i + 1)
        if has(e, 'PlotExtraYields') and not plotty:
            bad('%s: PlotExtraYields on a trigger without a plot requirement (it would land on the city tile)' % en)
    if not free:
        bad('%s: no choice that costs nothing (no gold cost, anger, disorder, happiness/health/population/yield loss, '
            'research percent, tech gate, culture, grant, or chance of a follow-up that costs something)' % typ)
    mine = [(n2, e) for n2, e in events.items() if re.match(r'^EVENT_HZ_QZ_%s_\d$' % re.escape(name), n2)]
    for en, e in mine:
        for c in e:
            if ln(c) == 'AdditionalEvents':
                for ch in kids(c):
                    fe, pc = val(ch, 'Event'), ival(ch, 'iEventChance')
                    followups.add(fe)
                    if [ln(x) for x in kids(ch)] != ['Event', 'iEventChance']:
                        bad('%s: EventChance child order' % en)
                    if fe not in events or not fe.startswith('EVENT_HZ_QZ_%s_' % name) or fe in evs:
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
            or ival(e, 'iCulture') or has(e, 'Building') or has(e, 'FreeUnit'):
        bad('%s: follow-up could be inapplicable when rolled' % fe)
    if has(e, 'AdditionalEvents') or has(e, 'ClearEvents'):
        bad('%s: follow-up with its own AdditionalEvents/ClearEvents (keep chains one level deep)' % fe)
for en in events:
    if en not in offered and en not in followups:
        bad('%s: event is neither a choice nor a follow-up' % en)
    if en in offered and en in followups:
        bad('%s: both a choice and a follow-up' % en)
if len(set(trig_types)) != len(trig_types):
    bad('duplicate trigger Types')
for b in MEMO:
    g = grants.get(b, [])
    if len(g) != 1:
        bad('memorial %s is granted by %d events %s (want exactly one)' % (b, len(g), g))
    elif g[0] not in offered:
        bad('memorial %s is granted by %s, which is not a button choice' % (b, g[0]))

# ------------------------------------------------------------------ DLL proof of the grant path + live precedent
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
bi = src('CvBuildingInfo.cpp')
if 'GetOptionalChildXmlValByName(&m_iProductionCost, L"iCost", -1)' in bi:
    dll.append('CvBuildingInfo::read: a building without <iCost> gets -1, so <iCost>-1</iCost> is the same thing')
else:
    bad('DLL: iCost default -1 not found in CvBuildingInfo::read')
pl = src('CvPlayer.cpp')
cc = body_of(pl, 'bool CvPlayer::canConstructInternal(')
ch = src('CvCity.h')
if cc and re.search(r'if \(!bIgnoreCost && kBuilding\.getProductionCost\(\) == -1\)\s*\{\s*return false;', cc) \
        and re.search(r'bool canConstruct\(BuildingTypes eType, bool bContinue = false, bool bTestVisible = false, '
                      r'bool bIgnoreCost = false', ch):
    dll.append('CvPlayer::canConstructInternal refuses cost -1 unless bIgnoreCost; CvCity::canConstruct defaults '
               'bIgnoreCost to false (only CvUnit::canConstruct, for unit-built buildings, passes true)')
else:
    bad('DLL: canConstruct cost -1 refusal not found')
ci = src('CvCity.cpp')
ca = body_of(ci, 'bool CvCity::canApplyEvent(')
if ca and 'kEvent.getBuildingChange() > 0' in ca and 'hasBuilding((BuildingTypes)kEvent.getBuilding())' in ca \
        and 'canConstruct' not in ca:
    dll.append('CvCity::canApplyEvent: a grant only needs the city not to own the building yet (no canConstruct)')
else:
    bad('DLL: canApplyEvent building check not as expected')
ae = body_of(ci, 'void CvCity::applyEvent(')
if ae and re.search(r'changeHasBuilding\(eventBuilding, kEvent\.getBuildingChange\(\) > 0\)', ae) and 'canConstruct' not in ae:
    dll.append('CvCity::applyEvent: Building + iBuildingChange > 0 -> changeHasBuilding(eventBuilding, true)')
else:
    bad('DLL: applyEvent grant not as expected')
chb = body_of(ci, 'void CvCity::changeHasBuilding(')
shb = body_of(ci, 'void CvCity::setHasBuilding(')
if chb and 'setHasBuilding(eIndex, true, getOwner()' in chb and shb and 'processBuilding(eType, 1' in shb \
        and 'canConstruct' not in shb and 'getProductionCost' not in shb:
    dll.append('CvCity::changeHasBuilding -> setHasBuilding -> processBuilding(+1): no cost, tech or canConstruct test')
else:
    bad('DLL: changeHasBuilding / setHasBuilding path not as expected')
cb = body_of(ci, 'void CvCity::checkBuildings(')
if cb and 'canConstruct' not in cb and 'getProductionCost' not in cb and 'getPrereqAndTech' not in cb:
    dll.append('CvCity::checkBuildings switches buildings off only for replacement, bonus, war, civics, power, fresh '
               'water, population and banned religion - a memorial has none of these')
else:
    bad('DLL: checkBuildings unexpectedly tests construction')
pa = body_of(pl, 'void CvPlayer::applyEvent(')
if pa and 'pCity->applyEvent(eEvent, pTriggeredData)' in pa:
    dll.append('CvPlayer::applyEvent hands city events (bPickCity) to CvCity::applyEvent for the picked city')
else:
    bad('DLL: CvPlayer::applyEvent city dispatch not found')
prec = []
for en, e in LIVE_EVENTS.items():
    b = val(e, 'Building')
    if b and ival(e, 'iBuildingChange') > 0 and b in BUILDINGS and not has(BUILDINGS[b], 'iCost'):
        prec.append('%s grants %s (no iCost)' % (en, b))
if prec:
    dll.append('live precedent: ' + '; '.join(prec))
else:
    bad('no live event grants a building without iCost (precedent missing)')

# ------------------------------------------------------------------ text
PH = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
for k, eng in texts.items():
    if used[k] == 0:
        bad('text key %s is never referenced' % k)
    if k.startswith('TXT_KEY_EVENTTRIGGER_HZ_QZ_'):
        kind, allowed = 'news', {'%s1_civ_adjective', '%s2_city'}
    elif k.startswith('TXT_KEY_EVENT_TRIGGER_HZ_QZ_'):
        kind, allowed = 'body', {'%s2_city'}
    elif k.startswith('TXT_KEY_NEWS_EVENT_HZ_QZ_'):
        kind, allowed = 'local', {'%s1_civ_adjective', '%s2_city'}
    elif k.startswith('TXT_KEY_EVENT_HZ_QZ_'):
        kind, allowed = 'button', set()
    elif k.startswith('TXT_KEY_BUILDING_HZ_'):
        kind = 'pedia' if k.endswith('_PEDIA') else ('strategy' if k.endswith('_STRATEGY') else 'name')
        allowed = set()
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
    if kind == 'button' and (n > 14 or not eng.endswith(('.', '?'))):
        bad('%s: button text length/punctuation' % k)
    if kind == 'pedia' and not (90 <= n <= 160):
        bad('%s: pedia has %d words' % (k, n))
    if kind == 'strategy' and re.search(r'\d', eng):
        bad('%s: strategy quotes a number' % k)

np_ = os.path.join(HZ, 'tools', 'hz_names.json')
if os.path.exists(np_):
    allnames = json.load(open(np_, encoding='utf-8'))

    def norm(s):
        s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
        s = re.sub(r'^(the|le|la) ', '', s)
        return re.sub(r'[^a-z0-9]+', ' ', s).strip()
    for b in MEMO:
        nm = texts.get('TXT_KEY_' + b, '')
        if allnames.get(norm(nm)):
            bad('%s: English name "%s" is already used in the mod by %s' % (b, nm, allnames[norm(nm)][:3]))

# ------------------------------------------------------------------ art requests
lines = open(ART_PATH, encoding='ascii').read().rstrip('\n').split('\n')
if lines[0] != 'id\tkind\ttitle\tsubject\tnotes\titem':
    bad('art_requests_QZ.tsv header is %r' % lines[0])
rows = [l.split('\t') for l in lines[1:]]
want_ev = ['hz_qz_' + t[len('EVENTTRIGGER_HZ_QZ_'):].lower() for t in trig_types]
want_ic = [b[len('BUILDING_'):].lower() for b in MEMO]
got_ev = [r[0] for r in rows if len(r) == 6 and r[1] == 'event' and r[5] == 'event']
got_ic = [r[0] for r in rows if len(r) == 6 and r[1] == 'icon' and r[5] == 'building']
if got_ev != want_ev:
    bad('art_requests_QZ.tsv: event rows %s do not match the triggers %s' % (got_ev, want_ev))
if got_ic != want_ic:
    bad('art_requests_QZ.tsv: icon rows %s do not match the memorials %s' % (got_ic, want_ic))
for r in rows:
    if len(r) != 6 or len(r[3].split()) < 25 or 'no text' not in r[4].lower():
        bad('art_requests_QZ.tsv row %s: six columns, a concrete subject and a no-text note are required' % r[:2])
    if r[0] in other_art:
        bad('art id %s is already requested by another batch' % r[0])

# ------------------------------------------------------------------ report
print('triggers %d, events %d (choices %d, follow-ups %d), memorials %d, text keys %d, art rows %d' % (
    len(trig_types), len(events), len(offered), len(followups), len(MEMO), len(texts), len(rows)))
for typ, lo, hi, w in windows:
    print('  %-44s window x%-3d .. x%-3d  weight %d' % (typ, lo, hi, w))
print('memorial grants: %s' % '; '.join('%s <- %s' % (b, ', '.join(g)) for b, g in grants.items()))
print('choices that cost nothing: %s' % '; '.join('%s %s' % (t[len('EVENTTRIGGER_HZ_QZ_'):], '/'.join(str(i) for i in c))
                                                  for t, c in costless_choices.items()))
print('DLL / live evidence for the memorial grant:')
for d in dll:
    print('  + ' + d)
for n in notes:
    print('NOTE ' + n)
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_qz: all checks passed')
