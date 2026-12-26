# -*- coding: utf-8 -*-
"""verify_sb.py - independent post-emit check of the generated SB files (does not import gen_sb).
Adapted from staging/QZ/_work/verify_qz.py (round 4) for the quest / saga mechanics of round 5.

Re-derives every batch invariant from the XML on disk, the live mod XML (merged like the game merges modules, through
survey/c2c_model.py) and the DLL source of this build:
  * quests: bQuest 1, a QuestFailText, a LocalInfoText, no effects; START triggers have no city, plot, ObsoleteTechs or
    bGlobal and offer exactly the first quest; every chapter trigger has iWeight -1, PrereqEvents = exactly its quest,
    three choices that all clear that quest at 100 and all open the next quest (or, in the last chapter, the crown
    follow-up) at 100; no AdditionalEvents chain deeper than one level; the chain START -> Q1 -> C1 -> Q2 ... -> crown is
    complete and in order
  * every trigger: iPercentGamesActive 100, iWeight -1, no ObsoleteTechs, no bRecurring / bGlobal, bShowPlot 0, techs
    enabled, and a choice free of every cost (no gold, culture, research percent, tech gate, building grant or loss)
  * goals: city goals (bPickCity) have a population and one-of building list; empire goals record no city (no
    bPickCity, no plot condition) and use no city-only condition; every listed building is live, its whole forward
    replacement chain is listed, the list is not just a World Wonder, some member never goes obsolete and some member
    is available by the chapter's own techs
  * choices: city effects only on bPickCity events of bPickCity triggers; per-building player effects (BuildingExtra*)
    only on events without bPickCity; promotions only as live-proven unit-combat / promotion pairs; free units are great
    people; no iTechPercent, gold, food or Python
  * buildings: iCost -1, no PrereqTech, no instance limits, no continuous requirement, bNukeImmune; relics iConquestProb
    100 (they change hands), crowns bNeverCapture 1 (lost with their city, never a second copy); map categories (crowns
    cover their last chapter's goal), granted by exactly one SB event from a city; <= 3 relics a saga; effects inside the
    envelope written in notes_SB.md
  * text: every key defined once and referenced, ASCII, placeholders per kind, only [PARAGRAPH:1] markup (quest lines),
    no clash with the mod or other staged batches, building names unused anywhere in the mod
  * DLL evidence for each engine claim (text checks in engine/c2c/Sources with line numbers)
  * art_requests_SB.tsv: six columns, one event row per trigger (id = EventArt file), one icon row per building
"""
import os, re, sys, glob, json, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
XMLD = os.path.join(ASSETS, 'XML')
SRC = os.path.join(HZ, 'engine', 'c2c', 'Sources')
problems, notes, evidence = [], [], []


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


def child(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def leaves(el, block, leaf):
    c = child(el, block)
    return [(x.text or '').strip() for x in c.iter() if ln(x) == leaf] if c is not None else []


def chances(el, block):
    """[(event, chance)] of an AdditionalEvents / ClearEvents block."""
    c = child(el, block)
    out = []
    if c is not None:
        for ec in kids(c):
            out.append((val(ec, 'Event'), ival(ec, 'iEventChance')))
    return out


# ------------------------------------------------------------------ live reference (merged like the game merges modules)
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as cm  # noqa: E402

M = cm.build()
TECHS = M.techs
BLD = M.buildings


def own_installed(path):
    """True for the installed copy of this batch's own files (Assets/Modules/Horizons/Horizons_SB_*,
    Assets/XML/GameText/Modules/Horizons/Horizons_SB_*): after integration SB is live, and its own entries there are
    not collisions."""
    return bool(path) and os.path.basename(path).startswith('Horizons_SB_')


LIVE_TEXT = dict((k, v) for k, v in M.text.items() if not own_installed(M.text_src.get(k)))
OWN_LIVE_BLD = set(t for t, e in BLD.items() if own_installed(e.defined_in))
if OWN_LIVE_BLD:
    print('note: %d SB buildings are installed in the live mod; their installed copies are not counted as collisions'
          % len(OWN_LIVE_BLD))
TX = {}
for t, e in TECHS.items():
    try:
        TX[t] = int(e.get('iGridX') or 0)
    except ValueError:
        TX[t] = 0


def tech_ok(t, where):
    e = TECHS.get(t)
    if e is None:
        bad('%s: tech %s does not exist' % (where, t))
        return False
    if e.get('bDisable') == '1':
        bad('%s: tech %s is disabled' % (where, t))
        return False
    return True


def b_list(t, tag):
    e = BLD.get(t)
    return e.list(tag) if e else []


def b_get(t, tag):
    e = BLD.get(t)
    return e.get(tag) if e else None


def b_live(t):
    pt = b_get(t, 'PrereqTech')
    return t in BLD and (not pt or (pt in TECHS and TECHS[pt].get('bDisable') != '1'))


def b_constructible(t):
    """A building a city can actually construct (not auto-built, not cost -1, not a pollution / crime / disease state)."""
    if t not in BLD or b_get(t, 'bAutoBuild') == '1' or b_get(t, 'iCost') in (None, '-1'):
        return False
    return not t.startswith(('BUILDING_POLLUTION_', 'BUILDING_CRIME_', 'BUILDING_DISEASE_')) and b_live(t)


def b_x(t):
    pt = b_get(t, 'PrereqTech')
    return TX.get(pt, 0) if pt else 0


def b_obs_x(t):
    ot = b_get(t, 'ObsoleteTech')
    return TX.get(ot, 9999) if ot else 9999


def b_wonder(t):
    return b_get(t, 'iMaxGlobalInstances') == '1'


LIVE_EVENTS = {}
for el in parse(os.path.join(XMLD, 'Events', 'CIV4EventInfos.xml')).iter():
    if ln(el) == 'EventInfo' and val(el, 'Type'):
        LIVE_EVENTS[val(el, 'Type')] = el
LIVE_UCP = set()
for e in LIVE_EVENTS.values():
    blk = child(e, 'UnitCombatPromotions')
    if blk is not None:
        for p in kids(blk):
            LIVE_UCP.add((val(p, 'UnitCombat'), val(p, 'Promotion')))
UNITS = {}
for f in sorted(glob.glob(os.path.join(XMLD, 'Units', '*_CIV4UnitInfos.xml'))):
    for el in parse(f).iter():
        if ln(el) == 'UnitInfo' and val(el, 'Type'):
            UNITS[val(el, 'Type')] = el
SPECIALISTS = set()
for el in parse(os.path.join(XMLD, 'GameInfo', 'CIV4SpecialistInfos.xml')).iter():
    if ln(el) == 'SpecialistInfo' and val(el, 'Type'):
        SPECIALISTS.add(val(el, 'Type'))
print('live reference: %d techs, %d buildings (merged), %d live events, %d units, %d specialists, %d live promotion pairs'
      % (len(TECHS), len(BLD), len(LIVE_EVENTS), len(UNITS), len(SPECIALISTS), len(LIVE_UCP)))

# ------------------------------------------------------------------ the batch
P = lambda *a: os.path.join(OUT, *a)
TRIG_PATH = P('Modules', 'Horizons', 'Horizons_SB_CIV4EventTriggerInfos.xml')
EVTS_PATH = P('Modules', 'Horizons', 'Horizons_SB_CIV4EventInfos.xml')
BLDG_PATH = P('Modules', 'Horizons', 'Horizons_SB_CIV4BuildingInfos.xml')
TEXT_PATH = P('XML', 'GameText', 'Modules', 'Horizons', 'Horizons_SB_CIV4GameText.xml')
ART_PATH = P('art_requests_SB.tsv')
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


def use_key(k, where):
    used[k] += 1
    if k not in texts:
        bad('%s: text key %s is not defined' % (where, k))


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
    if k in other_keys or k in LIVE_TEXT:
        bad('text key %s already exists in the mod or another staged batch' % k)


def schema_order(name):
    src = open(os.path.join(XMLD, 'Schema', 'C2C_CIV4EventSchema.xml'), encoding='utf-8', errors='replace').read()
    m = re.search(r'<ElementType name="%s"[^>]*>(.*?)</ElementType>' % name, src, re.S)
    return re.findall(r'<element type="(\w+)"', m.group(1))


EV_ORDER, TR_ORDER = schema_order('EventInfo'), schema_order('EventTriggerInfo')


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

# ------------------------------------------------------------------ buildings of the batch
SB_BLD = collections.OrderedDict()
for b in BLDG.iter():
    if ln(b) == 'BuildingInfo':
        SB_BLD[val(b, 'Type')] = b

# ------------------------------------------------------------------ events
events = collections.OrderedDict()
for e in EVTS.iter():
    if ln(e) != 'EventInfo':
        continue
    typ = val(e, 'Type')
    if typ in events:
        bad('event %s defined twice' % typ)
    if typ in other_types or typ in LIVE_EVENTS:
        bad('event %s collides with the mod or another staged batch' % typ)
    events[typ] = e
    check_order(e, EV_ORDER, typ)
    for k in ('Description', 'LocalInfoText', 'QuestFailText'):
        if has(e, k):
            use_key(val(e, k), typ)
    if not val(e, 'Button') or val(e, 'iAIValue') is None:
        bad('%s: Button / iAIValue missing' % typ)

PY = ('PythonCallback', 'PythonExpireCheck', 'PythonCanDo', 'PythonHelp', 'PythonCanDoCity', 'PythonCanDoUnit')
FORBIDDEN_EV = ('EventTimes', 'Properties', 'PropertiesAllCities', 'CommerceModifiers', 'YieldModifiers',
                'BuildingCommerceModifiers', 'iFood', 'iFoodPercent', 'Tech', 'TechFlavors', 'iTechPercent',
                'iTechCostPercent', 'bGlobal', 'bTeam', 'UnitName', 'iInflationMod', 'iFreeUnitSupport', 'bDeclareWar',
                'iConvertOwnCities', 'iConvertOtherCities', 'iGold', 'iRandomGold', 'bGameSpeedScale', 'PrereqTech',
                'iPopulationChange', 'iHurryAnger', 'iRevoltTurns', 'PlotExtraYields', 'PromoteUnits', 'BuildingExtraYields')
CITY_TAGS = ('iHappy', 'iHealth', 'iHappyTurns', 'iCulture', 'FreeSpecialistCounts', 'Building', 'iBuildingChange')
PLAYER_BLD_TAGS = ('BuildingExtraHappies', 'BuildingExtraHealths', 'BuildingExtraCommerces')
EFFECT_TAGS = CITY_TAGS + PLAYER_BLD_TAGS + ('bGoldenAge', 'FreeUnit', 'UnitCombatPromotions')
for typ, e in events.items():
    for tag in PY + FORBIDDEN_EV:
        if has(e, tag):
            bad('%s: tag <%s> is not used by this batch (forbidden or unsafe)' % (typ, tag))
    city_fx = [t for t in CITY_TAGS if has(e, t)]
    if city_fx and val(e, 'bPickCity') != '1':
        bad('%s: city effect %s without bPickCity' % (typ, city_fx))
    pl_fx = [t for t in PLAYER_BLD_TAGS if has(e, t)]
    if pl_fx and val(e, 'bPickCity') == '1':
        bad('%s: %s on a bPickCity event (city semantics: SET, not add) - player events only' % (typ, pl_fx))
    for t in ('iHappy', 'iHealth', 'iHappyTurns', 'iCulture'):
        if ival(e, t) < 0:
            bad('%s: negative %s' % (typ, t))
    if has(e, 'FreeUnit'):
        u = val(e, 'FreeUnit')
        if u not in UNITS:
            bad('%s: unknown unit %s' % (typ, u))
        elif val(UNITS[u], 'iCost') != '-1' or val(UNITS[u], 'Special') != 'SPECIALUNIT_PEOPLE':
            bad('%s: free unit %s is not a great person' % (typ, u))
        if ival(e, 'iNumFreeUnits') != 1:
            bad('%s: iNumFreeUnits must be 1' % typ)
    blk = child(e, 'UnitCombatPromotions')
    if blk is not None:
        for p in kids(blk):
            pair = (val(p, 'UnitCombat'), val(p, 'Promotion'))
            if pair not in LIVE_UCP:
                bad('%s: unit combat / promotion pair %s has no live precedent' % (typ, pair))
    for sp in leaves(e, 'FreeSpecialistCounts', 'SpecialistType'):
        if sp not in SPECIALISTS:
            bad('%s: unknown specialist %s' % (typ, sp))
    for blk_name in PLAYER_BLD_TAGS:
        for b in leaves(e, blk_name, 'Building'):
            if not b_constructible(b):
                bad('%s: %s names %s, which no city can build' % (typ, blk_name, b))
    if has(e, 'Building'):
        if val(e, 'Building') not in SB_BLD or ival(e, 'iBuildingChange') != 1:
            bad('%s: grants %s (must be an SB event-only building, iBuildingChange 1)' % (typ, val(e, 'Building')))


def is_quest(e):
    return val(e, 'bQuest') == '1'


def costless(e):
    """Rule 9: the choice can always be applied - no gold, culture, research percent, tech gate, building grant,
    population or happiness loss (the batch forbids every cost tag; culture and grants are the refusable ones)."""
    if any(has(e, t) for t in ('iGold', 'iRandomGold', 'iTechPercent', 'PrereqTech', 'iCulture', 'Building',
                               'iPopulationChange', 'iHurryAnger', 'iRevoltTurns')):
        return False
    return ival(e, 'iHappy') >= 0 and ival(e, 'iHealth') >= 0


for typ, e in events.items():
    if is_quest(e):
        if not val(e, 'QuestFailText') or not val(e, 'LocalInfoText'):
            bad('%s: a quest needs a QuestFailText and a LocalInfoText' % typ)
        fx = [t for t in EFFECT_TAGS + ('bPickCity', 'AdditionalEvents', 'ClearEvents') if has(e, t)]
        if fx:
            bad('%s: a quest event carries effects %s (its Description is the quest-log line; keep it bare)' % (typ, fx))
        if not texts.get(val(e, 'Description'), '').count('[PARAGRAPH:1]') == 1:
            bad('%s: quest line must be Title[PARAGRAPH:1]Goal' % typ)

# ------------------------------------------------------------------ triggers, chains and goals
triggers = collections.OrderedDict()
for t in TRIG.iter():
    if ln(t) == 'EventTriggerInfo':
        triggers[val(t, 'Type')] = t
sagas = collections.OrderedDict()
for typ in triggers:
    m = re.match(r'^EVENTTRIGGER_HZ_SB_([A-Z]+)_(START|C(\d+))$', typ)
    if not m:
        bad('trigger %s does not follow EVENTTRIGGER_HZ_SB_<SAGA>_START / _C<n>' % typ)
        continue
    sagas.setdefault(m.group(1), {})[0 if m.group(2) == 'START' else int(m.group(3))] = typ
PLOT_TAGS = ('iNumPlotsRequired', 'bOwnPlot', 'iPlotType', 'FeaturesRequired', 'TerrainsRequired',
             'ImprovementsRequired', 'BonusesRequired', 'RoutesRequired', 'UnitsRequired', 'bUnitsOnPlot')
granted = collections.defaultdict(list)          # building -> [(event, trigger)]
reached = collections.Counter()                  # event -> number of AdditionalEvents pointing at it
offered = collections.Counter()
costless_by_trigger = collections.OrderedDict()
goal_rows = []
for code, steps in sagas.items():
    n = max(steps)
    if sorted(steps) != list(range(0, n + 1)) or n not in (5, 6):
        bad('saga %s: steps %s (want START and 5-6 chapters)' % (code, sorted(steps)))
        continue
    crown_ev = 'EVENT_HZ_SB_%s_CROWN' % code
    saga_relics = []
    for k in range(0, n + 1):
        typ = steps[k]
        t = triggers[typ]
        check_order(t, TR_ORDER, typ)
        for tag in PY + ('bGlobal', 'bTeam', 'bRecurring', 'ObsoleteTechs', 'bPickPlayer', 'iNumBuildingsGlobal',
                         'PrereqPlayerMinProperties', 'iMaxPopulation', 'OrPreReqs'):
            if has(t, tag):
                bad('%s: unexpected tag <%s>' % (typ, tag))
        if val(t, 'iPercentGamesActive') != '100' or val(t, 'iWeight') != '-1' or val(t, 'bShowPlot') != '0':
            bad('%s: needs iPercentGamesActive 100, iWeight -1 and bShowPlot 0' % typ)
        if any(has(t, x) for x in PLOT_TAGS):
            bad('%s: plot or unit condition (would record a city / slow the pick)' % typ)
        for k2 in leaves(t, 'WorldNewsTexts', 'Text') + leaves(t, 'TriggerTexts', 'Text'):
            use_key(k2, typ)
        if has(t, 'WorldNewsTexts') != (k == n):
            bad('%s: world news belongs to the finale (chapter %d) only (review R5, note 3)' % (typ, n))
        if leaves(t, 'TriggerTexts', 'Era') != ['NONE']:
            bad('%s: TriggerText era must be NONE' % typ)
        art = val(t, 'EventArt') or ''
        if not re.match(r'^Art/Event_Images/Horizons/hz_sb_[a-z0-9_]+\.dds$', art):
            bad('%s: EventArt %s' % (typ, art))
        techs = leaves(t, 'AndPreReqs', 'PrereqTech')
        if not techs:
            bad('%s: no AndPreReqs tech' % typ)
        for x in techs:
            tech_ok(x, typ)
        evs = leaves(t, 'Events', 'Event')
        for en in evs:
            offered[en] += 1
            if en not in events:
                bad('%s: offers undefined event %s' % (typ, en))
        if k == 0:
            q1 = 'EVENT_HZ_SB_%s_Q1' % code
            if evs != [q1] or not is_quest(events.get(q1, etree.Element('x'))):
                bad('%s: START must offer exactly the first quest %s' % (typ, q1))
            for tag in ('bPickCity', 'BuildingsRequired', 'iMinPopulation', 'PrereqEvents', 'iNumReligions'):
                if has(t, tag):
                    bad('%s: START must record no city and test no goal (<%s>)' % (typ, tag))
            costless_by_trigger[typ] = [1] if q1 in events and costless(events[q1]) else []
            continue
        quest = 'EVENT_HZ_SB_%s_Q%d' % (code, k)
        nxt = crown_ev if k == n else 'EVENT_HZ_SB_%s_Q%d' % (code, k + 1)
        if leaves(t, 'PrereqEvents', 'Event') != [quest] or quest not in events or not is_quest(events[quest]):
            bad('%s: PrereqEvents must be exactly the quest %s' % (typ, quest))
        if evs != ['EVENT_HZ_SB_%s_C%d_%d' % (code, k, i) for i in (1, 2, 3)]:
            bad('%s: choices must be _C%d_1.._3, got %s' % (typ, k, evs))
        pick = val(t, 'bPickCity') == '1'
        goal = leaves(t, 'BuildingsRequired', 'Building')
        need = ival(t, 'iNumBuildings')
        if not goal or need < 1:
            bad('%s: no building goal' % typ)
        if pick:
            if need != 1 or ival(t, 'iMinPopulation') < 1:
                bad('%s: city goal needs iNumBuildings 1 and a population' % typ)
        else:
            for tag in ('iMinPopulation', 'iAngry', 'iUnhealthy'):
                if has(t, tag):
                    bad('%s: empire goal with the city condition <%s> (it would mean the empire total)' % (typ, tag))
            if k == n:
                bad('%s: the last chapter must pick a city (the crown is granted there)' % typ)
        if ival(t, 'iAngry') > 0 or ival(t, 'iUnhealthy') > 0:
            bad('%s: iAngry / iUnhealthy must be negative (a surplus) or absent' % typ)
        # goal list: live, whole forward chain, not only a wonder, reachable by the chapter's techs, lasting
        chap_x = max(TX.get(x, 0) for x in techs) if techs else 0
        for b in goal:
            if b not in BLD:
                bad('%s: goal building %s does not exist' % (typ, b))
                continue
            if not b_live(b):
                bad('%s: goal building %s is dead content' % (typ, b))
            for r in b_list(b, 'ReplacementBuildings'):
                if r not in goal and b_constructible(r):
                    bad('%s: %s is replaced by %s, which the list lacks (a replaced building is not ACTIVE)'
                        % (typ, b, r))
            if b_obs_x(b) <= chap_x:
                notes.append('%s: %s is already obsolete at the chapter tech (kept as a legacy alternative)' % (typ, b))
        if goal and all(b_wonder(b) for b in goal if b in BLD):
            bad('%s: the goal is only World Wonders' % typ)
        if not any(b_x(b) <= chap_x for b in goal if b in BLD):
            bad('%s: no listed building is available by the chapter techs (x%d)' % (typ, chap_x))
        if not any(b_obs_x(b) == 9999 for b in goal if b in BLD):
            bad('%s: every listed building goes obsolete; the goal could become unreachable' % typ)
        cats = sorted(set(c for b in goal for c in b_list(b, 'MapCategoryTypes')))
        goal_rows.append((typ, 'city' if pick else 'empire', chap_x, len(goal), need, ival(t, 'iMinPopulation'),
                          -ival(t, 'iAngry'), -ival(t, 'iUnhealthy'), ival(t, 'iNumReligions'), cats))
        # choices
        free = []
        for i, en in enumerate(evs, 1):
            e = events.get(en)
            if e is None:
                continue
            if (val(e, 'bPickCity') == '1') != pick:
                bad('%s: bPickCity of the choice must match the trigger' % en)
            if chances(e, 'ClearEvents') != [(quest, 100)]:
                bad('%s: must clear exactly its quest %s at 100' % (en, quest))
            if chances(e, 'AdditionalEvents') != [(nxt, 100)]:
                bad('%s: must open exactly %s at 100' % (en, nxt))
            reached[nxt] += 1
            if not any(has(e, x) for x in EFFECT_TAGS):
                bad('%s: a choice without any reward' % en)
            if costless(e):
                free.append(i)
            if has(e, 'Building'):
                if not pick:
                    bad('%s: building grant on a trigger without a city' % en)
                granted[val(e, 'Building')].append((en, typ))
                saga_relics.append(val(e, 'Building'))
                if k == n:
                    bad('%s: last-chapter choices grant the crown through %s, not directly' % (en, crown_ev))
        costless_by_trigger[typ] = free
        if not free:
            bad('%s: no choice free of every cost (rule 9: the trigger would re-fire and leak every turn)' % typ)
    # the crown follow-up
    ce = events.get(crown_ev)
    if ce is None:
        bad('saga %s: crown event %s missing' % (code, crown_ev))
    else:
        if val(ce, 'bPickCity') != '1' or val(ce, 'Building') not in SB_BLD or ival(ce, 'iBuildingChange') != 1:
            bad('%s: must be bPickCity with Building = an SB crown and iBuildingChange 1' % crown_ev)
        if has(ce, 'AdditionalEvents') or has(ce, 'ClearEvents') or is_quest(ce) or not val(ce, 'LocalInfoText'):
            bad('%s: a follow-up must be one level deep, not a quest, and announce itself (LocalInfoText)' % crown_ev)
        if reached[crown_ev] != 3:
            bad('%s: reached by %d choices (want all three of the last chapter)' % (crown_ev, reached[crown_ev]))
        granted[val(ce, 'Building')].append((crown_ev, steps[n]))
        crown_goal = leaves(triggers[steps[n]], 'BuildingsRequired', 'Building')
        ccats = set(leaves(SB_BLD.get(val(ce, 'Building'), etree.Element('x')), 'MapCategoryTypes', 'MapCategoryType'))
        need_cats = set(c for b in crown_goal for c in b_list(b, 'MapCategoryTypes'))
        if not need_cats <= ccats:
            bad('%s: crown map categories %s do not cover its goal buildings %s' % (code, sorted(ccats),
                                                                                   sorted(need_cats)))
    if len(saga_relics) > 3:
        bad('saga %s: %d relics (at most 3)' % (code, len(saga_relics)))
    for k in range(1, n + 1):
        q = 'EVENT_HZ_SB_%s_Q%d' % (code, k)
        want = 1 if k == 1 else 3
        got = offered[q] if k == 1 else reached[q]
        if got != want:
            bad('saga %s: quest %s is opened %d times (want %d: by START, or by the three choices of chapter %d)'
                % (code, q, got, want, k - 1))
for en, e in events.items():
    if not offered[en] and not reached[en]:
        bad('%s: event is neither offered by a trigger nor opened by a choice' % en)
    for fe, ch_ in chances(e, 'AdditionalEvents'):
        f = events.get(fe)
        if f is not None and has(f, 'AdditionalEvents'):
            bad('%s -> %s: AdditionalEvents chain deeper than one level' % (en, fe))

# ------------------------------------------------------------------ event-only buildings
CONTINUOUS = ('PrereqTech', 'TechTypes', 'ObsoleteTech', 'Bonus', 'PrereqBonuses', 'PrereqAndBonus', 'PrereqOrBonuses',
              'PrereqVicinityBonus', 'PrereqOrVicinityBonuses', 'PrereqRawVicinityBonus', 'iPrereqPopulation',
              'iMaxPopAllowed', 'bPrereqPower', 'bFreshWater', 'bPrereqWar', 'bRequiresActiveCivics', 'PrereqOrCivics',
              'PrereqAndCivics', 'ReligionType', 'PrereqReligion', 'StateReligion', 'ReplacementBuildings',
              'iNumPopulationEmployed', 'bAutoBuild', 'FreeBuilding', 'PrereqInCityBuildings', 'PrereqOrBuildings',
              'PrereqAmountBuildings', 'iMaxGlobalInstances', 'iMaxPlayerInstances', 'MovieDefineTag',
              'SpecialBuildingType', 'bWater', 'bRiver', 'PrereqOrTerrain', 'ConstructCondition')
# envelopes (see notes_SB.md): relic = a good National Wonder of its era, crown = the strongest final-era wonders
ENVELOPE = {
    'relic': dict(iGlobalHealth=0, iGlobalHappiness=0, iGlobalTradeRoutes=0, iTradeRoutes=2, iHappiness=2, iHealth=5,
                  iWorkerSpeedModifier=0, iGlobalGreatPeopleRateModifier=0, iGreatPeopleRateChange=3,
                  iTradeRouteModifier=50, iForeignTradeRouteModifier=25, commerce=10, commod=10, yields=6,
                  disease=50, education=15, tourism=10, domainxp=4, freespec=0),
    'crown': dict(iGlobalHealth=3, iGlobalHappiness=2, iGlobalTradeRoutes=2, iTradeRoutes=3, iHappiness=3, iHealth=10,
                  iWorkerSpeedModifier=25, iGlobalGreatPeopleRateModifier=15, iGreatPeopleRateChange=4,
                  iTradeRouteModifier=50, iForeignTradeRouteModifier=50, commerce=60, commod=25, yields=10,
                  disease=200, education=50, tourism=20, domainxp=4, freespec=3)}
crown_types = set(val(events[e], 'Building') for e in events if e.endswith('_CROWN'))
for t, b in SB_BLD.items():
    kind = 'crown' if t in crown_types else 'relic'
    if not t.startswith('BUILDING_HZ_'):
        bad('%s: Type prefix' % t)
    if (t in BLD and t not in OWN_LIVE_BLD) or t in other_types:
        bad('%s: building Type collides with the mod or another staged batch' % t)
    if val(b, 'iCost') != '-1':
        bad('%s: iCost must be -1 (no city may build it)' % t)
    for tag in CONTINUOUS:
        if has(b, tag):
            bad('%s: <%s> on an event-only building (no build path, nothing that can switch it off)' % (t, tag))
    if val(b, 'bNukeImmune') != '1':
        bad('%s: needs bNukeImmune 1' % t)
    if kind == 'relic' and (val(b, 'iConquestProb') != '100' or has(b, 'bNeverCapture')):
        bad('%s: a relic changes hands with its city: iConquestProb 100 and no bNeverCapture' % t)
    if kind == 'crown' and (val(b, 'bNeverCapture') != '1' or has(b, 'iConquestProb')):
        bad('%s: a crown is never captured (one per player, empire-wide effects): bNeverCapture 1, no iConquestProb'
            % t)
    cats = leaves(b, 'MapCategoryTypes', 'MapCategoryType')
    if not cats or any(not c.startswith('MAPCATEGORY_') for c in cats) or len(set(cats)) != len(cats):
        bad('%s: MapCategoryTypes %s' % (t, cats))
    if kind == 'relic' and cats != ['MAPCATEGORY_EARTH']:
        bad('%s: a relic of an Earth chapter must be MAPCATEGORY_EARTH only' % t)
    if kind == 'relic':
        # relics change hands and acquireCity keeps every captured copy: a player-wide effect would stack (review R5,
        # finding 4) - only city-local effects on relics (player-wide tags: memory c2c-xml-validation-gotchas)
        wide = [ln(c) for c in kids(b) if ln(c).startswith(('iGlobal', 'Global')) or ln(c) in (
            'iWorkerSpeedModifier', 'iAnarchyModifier', 'SpecialistYieldChanges', 'SpecialistCommerceChanges',
            'BuildingHappinessChanges', 'iGreatGeneralRateModifier', 'iUnitUpgradePriceModifier', 'iRevIdxNational',
            'iCoastalTradeRoutes', 'FreeBuilding', 'FreeAreaBuilding')]
        if wide:
            bad('%s: player-wide effect %s on a capturable relic (captured copies would stack)' % (t, wide))
    if val(b, 'ArtDefineTag') != 'ART_DEF_' + t:
        bad('%s: ArtDefineTag' % t)
    for tag, suf in (('Description', ''), ('Civilopedia', '_PEDIA'), ('Strategy', '_STRATEGY')):
        k = val(b, tag)
        use_key(k, t)
        if k != 'TXT_KEY_%s%s' % (t, suf):
            bad('%s: <%s> key %s misnamed' % (t, tag, k))
    env = ENVELOPE[kind]
    for tag in ('iGlobalHealth', 'iGlobalHappiness', 'iGlobalTradeRoutes', 'iTradeRoutes', 'iHappiness', 'iHealth',
                'iWorkerSpeedModifier', 'iGlobalGreatPeopleRateModifier', 'iGreatPeopleRateChange',
                'iTradeRouteModifier', 'iForeignTradeRouteModifier'):
        if ival(b, tag) > env[tag]:
            bad('%s: %s %d above the %s envelope %d' % (t, tag, ival(b, tag), kind, env[tag]))
    for blk, leaf, key in (('CommerceChanges', 'iCommerce', 'commerce'), ('CommerceModifiers', 'iCommerce', 'commod'),
                           ('YieldChanges', 'iYield', 'yields')):
        vals = [int(x) for x in leaves(b, blk, leaf)]
        if vals and max(vals) > env[key]:
            bad('%s: %s %s above the %s envelope %d' % (t, blk, vals, kind, env[key]))
    pm = child(b, 'PropertyManipulators')
    if pm is not None:
        for src_ in kids(pm):
            pt, amt = val(src_, 'PropertyType'), ival(src_, 'iAmountPerTurn')
            if val(src_, 'PropertySourceType') != 'PROPERTYSOURCE_CONSTANT':
                bad('%s: only constant property sources' % t)
            lim = {'PROPERTY_DISEASE': env['disease'], 'PROPERTY_EDUCATION': env['education'],
                   'PROPERTY_TOURISM': env['tourism']}.get(pt)
            if lim is None or abs(amt) > lim or (pt == 'PROPERTY_DISEASE' and amt > 0) or (pt != 'PROPERTY_DISEASE'
                                                                                        and amt < 0):
                bad('%s: property source %s %d outside the %s envelope' % (t, pt, amt, kind))
    for n_ in leaves(b, 'DomainFreeExperiences', 'iExperience'):
        if int(n_) > env['domainxp']:
            bad('%s: domain experience above the envelope' % t)
    for n_ in leaves(b, 'FreeSpecialistCounts', 'iFreeSpecialistCount'):
        if int(n_) > env['freespec']:
            bad('%s: free specialists above the envelope' % t)
    gpu = val(b, 'GreatPeopleUnitType')
    if gpu and (gpu not in UNITS or val(UNITS[gpu], 'Special') != 'SPECIALUNIT_PEOPLE'):
        bad('%s: GreatPeopleUnitType %s is not a great person' % (t, gpu))
    if len(granted.get(t, [])) != 1:
        bad('%s: granted by %d events %s (want exactly one)' % (t, len(granted.get(t, [])), granted.get(t, [])))

# ------------------------------------------------------------------ text
PH = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
city_triggers = set(typ for typ, t in triggers.items() if val(t, 'bPickCity') == '1')


def kind_of(k):
    m = re.match(r'^TXT_KEY_EVENT_TRIGGER_HZ_SB_([A-Z]+)_(START|C\d+)$', k)
    if m:
        return 'body' if 'EVENTTRIGGER_HZ_SB_%s_%s' % m.groups() in city_triggers else 'body0'
    m = re.match(r'^TXT_KEY_EVENTTRIGGER_HZ_SB_([A-Z]+)_C\d+$', k)
    if m:
        return 'news' if k[len('TXT_KEY_'):] in city_triggers else 'news0'
    if re.match(r'^TXT_KEY_EVENT_HZ_SB_[A-Z]+_Q\d+$', k):
        return 'quest'
    if re.match(r'^TXT_KEY_NEWS_EVENT_HZ_SB_[A-Z]+_Q\d+$', k):
        return 'qlocal'
    if re.match(r'^TXT_KEY_NEWS_EVENT_HZ_SB_[A-Z]+_CROWN$', k):
        return 'local'
    if re.match(r'^TXT_KEY_EVENT_HZ_SB_[A-Z]+_C\d+_\d$', k):
        return 'button'
    if re.match(r'^TXT_KEY_EVENT_HZ_SB_[A-Z]+_CROWN$', k):
        return 'crowndesc'
    if re.match(r'^TXT_KEY_EVENT_HZ_SB_[A-Z]+_QUEST_FAIL$', k):
        return 'fail'
    if k.startswith('TXT_KEY_BUILDING_HZ_'):
        return 'pedia' if k.endswith('_PEDIA') else ('strategy' if k.endswith('_STRATEGY') else 'name')
    return None


ALLOWED = {'body0': set(), 'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'},
           'news0': {'%s1_civ_adjective'}, 'quest': set(), 'qlocal': set(), 'button': set(), 'crowndesc': set(),
           'local': {'%s1_civ_adjective', '%s2_city'}, 'fail': set(), 'name': set(), 'pedia': set(), 'strategy': set()}
for k, eng in texts.items():
    kind = kind_of(k)
    if kind is None:
        bad('text key %s does not follow the naming scheme' % k)
        continue
    if used[k] == 0:
        bad('text key %s is never referenced' % k)
    ph = set(PH.findall(eng))
    if ph - ALLOWED[kind]:
        bad('%s: placeholders %s not valid in %s text' % (k, sorted(ph - ALLOWED[kind]), kind))
    if '%' in PH.sub('', eng):
        bad('%s: bare percent sign' % k)
    if re.search(r'%s1_civ_adjective (have|has|are|is|now)\b', eng):
        bad('%s: the civilization adjective is used as a noun ("The Roman have ...")' % k)
    rest = eng.replace('[PARAGRAPH:1]', '') if kind == 'quest' else eng
    for chx in '<>&[]"':
        if chx in rest:
            bad('%s: character %r' % (k, chx))
    n = len(PH.sub('X', rest).split())
    if kind in ('body', 'body0') and not (50 <= n <= 115):
        bad('%s: popup of %d words' % (k, n))
    if kind == 'body' and '%s2_city' not in eng:
        bad('%s: a city chapter popup must name the city' % k)
    if kind == 'button' and (n > 16 or not eng.endswith('.')):
        bad('%s: button text length / punctuation' % k)
    if kind == 'pedia' and not (90 <= n <= 160):
        bad('%s: pedia has %d words' % (k, n))
    if kind == 'strategy' and re.search(r'\d', eng):
        bad('%s: strategy quotes a number' % k)
np_ = os.path.join(HZ, 'tools', 'hz_names.json')
allnames = json.load(open(np_, encoding='utf-8')) if os.path.exists(np_) else {}


def norm(s):
    s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
    s = re.sub(r'^(the|le|la) ', '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


live_names = collections.defaultdict(list)
for k, eng in LIVE_TEXT.items():
    if eng and (k.startswith('TXT_KEY_BUILDING_') or k.startswith('TXT_KEY_PROJECT_') or k.startswith('TXT_KEY_UNIT_')) \
            and not k.endswith(('_PEDIA', '_STRATEGY', '_HELP')):
        live_names[norm(eng)].append(k)
for f in glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    if os.path.abspath(f) != os.path.abspath(TEXT_PATH):
        for t in parse(f).iter():
            if ln(t) == 'TEXT' and re.match(r'^TXT_KEY_(BUILDING|PROJECT|UNIT)_[A-Z0-9_]+$', val(t, 'Tag') or '') \
                    and not val(t, 'Tag').endswith(('_PEDIA', '_STRATEGY', '_HELP')):
                live_names[norm(val(t, 'English'))].append(val(t, 'Tag'))
for b in SB_BLD:
    nm = norm(texts.get('TXT_KEY_' + b, ''))
    if allnames.get(nm) or live_names.get(nm):
        bad('%s: English name already used by %s' % (b, (allnames.get(nm) or live_names.get(nm))[:3]))

# ------------------------------------------------------------------ DLL evidence (this build's source)
_src_cache = {}


def src_lines(fn):
    if fn not in _src_cache:
        _src_cache[fn] = open(os.path.join(SRC, fn), encoding='latin-1').read().split('\n')
    return _src_cache[fn]


def func_range(fn, signature):
    L = src_lines(fn)
    for i, line in enumerate(L):
        if line.startswith(signature):
            depth, started = 0, False
            for j in range(i, len(L)):
                depth += L[j].count('{') - L[j].count('}')
                if '{' in L[j]:
                    started = True
                if started and depth == 0:
                    return i, j
    return None


def prove(claim, fn, signature, *needles):
    """Every needle (a plain substring) must occur inside the function, in this order; records file:line evidence."""
    r = func_range(fn, signature)
    if r is None:
        bad('DLL: %s not found in %s (%s)' % (signature, fn, claim))
        return
    L = src_lines(fn)
    pos, lines = r[0], []
    for nd in needles:
        hit = next((j for j in range(pos, r[1] + 1) if nd in L[j]), None)
        if hit is None:
            bad('DLL: %s - %r not found in order in %s' % (claim, nd, signature))
            return
        lines.append(hit + 1)
        pos = hit
    evidence.append('%s  [%s %s]' % (claim, fn, ', '.join(str(x) for x in lines)))


prove('a quest event enters the quest log with its Description', 'CvPlayer.cpp', 'void CvPlayer::setEventOccured(',
      'isQuest()', 'getDescription()', 'addQuestMessage(')
prove('non-quest events expire after two turns; quests expire only if the recorded city / unit is gone or an obsolete '
      'tech of the creating trigger is known', 'CvPlayer.cpp', 'bool CvPlayer::checkExpireEvent(',
      'if (!kEvent.isQuest())', 'getGameTurn() - kTriggeredData.m_iTurn > 2', 'm_iCityId != -1',
      '!kPlayer.getCity(kTriggeredData.m_iCityId)', 'getObsoleteTech(iI)')
prove('iWeight -1 triggers are tried every turn outside the random roll', 'CvPlayer.cpp', 'void CvPlayer::doEvents(',
      'if (iWeight == -1)', 'trigger((EventTriggerTypes)i);')
prove('a trigger with PrereqEvents waits for its quest; non-recurring triggers fire once', 'CvPlayer.cpp',
      'bool CvPlayer::isEventTriggerPossible(', '!kTrigger.isRecurring() && isTriggerFired(eTrigger)',
      'getEventOccured((EventTypes)kTrigger.getPrereqEvent(iI))')
prove('ClearEvents are applied before AdditionalEvents; a non-global clear is silent; AdditionalEvents at 100 apply the '
      'next event at once if it can be done', 'CvPlayer.cpp', 'void CvPlayer::applyEvent(',
      'getClearEventChance(iEvent) > 0', 'resetEventOccured((EventTypes)iEvent, false);',
      'getAdditionalEventChance(iEvent)', 'canDoEvent((EventTypes)iEvent, *pTriggeredData)',
      'applyEvent((EventTypes)iEvent, iEventTriggeredId, false);')
prove('a quest cannot be reopened once its completing trigger has fired', 'CvPlayer.cpp',
      'bool CvPlayer::canDoEvent(', 'if (kEvent.isQuest())', 'isTriggerFired((EventTriggerTypes)iTrigger)')
prove('empire goals: the sum of the listed buildings and the religions present in the empire; no city is recorded',
      'CvPlayer.cpp', 'EventTriggeredData* CvPlayer::initTriggeredData(', 'if (kTrigger.isPickCity())',
      'getBuildingCount((BuildingTypes)kTrigger.getBuildingRequired(i))', 'getHasReligionCount(',
      'pTriggerData->m_iCityId = pCity ? pCity->getID() : -1;')
prove('city goals: an ACTIVE listed building, religions, population, happy and healthy surplus in one city', 'CvCity.cpp',
      'bool CvCity::isEventTriggerPossible(', 'isActiveBuilding((BuildingTypes)kTrigger.getBuildingRequired(i))',
      'getReligionCount() < kTrigger.getNumReligions()', 'getPopulation() < kTrigger.getMinPopulation()',
      'happyLevel() - unhappyLevel(0) < -kTrigger.getAngry()', 'goodHealth() - badHealth(false, 0) < -kTrigger.getUnhealthy()')
prove('a building grant is refused only if the city already has it', 'CvCity.cpp', 'bool CvCity::canApplyEvent(',
      'kEvent.getBuildingChange() > 0', 'hasBuilding((BuildingTypes)kEvent.getBuilding())')
prove('the grant itself: changeHasBuilding with no cost, tech or canConstruct test', 'CvCity.cpp',
      'void CvCity::applyEvent(', 'changeHasBuilding(eventBuilding, kEvent.getBuildingChange() > 0);')
prove('player events: per-building happiness and health are player modifiers; a free unit without a city appears in the '
      'capital', 'CvPlayer.cpp', 'void CvPlayer::applyEvent(', 'changeExtraBuildingHappiness((BuildingTypes)i',
      'changeExtraBuildingHealth((BuildingTypes)i', 'pUnitCity = getCapitalCity();')
prove('no city can build an iCost -1 building', 'CvPlayer.cpp', 'bool CvPlayer::canConstructInternal(',
      'getProductionCost() == -1')
prove('a new owner keeps a building only if it is not bNeverCapture (any change of owner) and, on conquest, wins the '
      'iConquestProb roll - so crowns are lost with their city and relics always change hands', 'CvPlayer.cpp',
      'void CvPlayer::acquireCity(', '!GC.getBuildingInfo(eType).isNeverCapture()', 'getConquestProbability()')
prove('the AI values an unbuildable granted building at 300 and a great person at 200 (times hammer cost percent)',
      'CvPlayerAI.cpp', 'int CvPlayerAI::AI_eventValue(', 'iUnitValue = 200;', 'iBuildingValue = 300;')
prec = [en for en, e in LIVE_EVENTS.items() if val(e, 'bQuest') == '1' and val(e, 'QuestFailText')]
if prec:
    evidence.append('live quest precedents: %d events with bQuest and QuestFailText, e.g. %s' % (len(prec), prec[0]))
else:
    bad('no live quest precedent found')

# ------------------------------------------------------------------ art requests
lines = open(ART_PATH, encoding='ascii').read().rstrip('\n').split('\n')
if lines[0] != 'id\tkind\ttitle\tsubject\tnotes\titem':
    bad('art_requests_SB.tsv header is %r' % lines[0])
rows = [l.split('\t') for l in lines[1:]]
want_ev = [os.path.basename(val(t, 'EventArt'))[:-4] for t in triggers.values()]
want_ic = [b[len('BUILDING_'):].lower() for b in SB_BLD]
got_ev = [r[0] for r in rows if len(r) == 6 and r[1] == 'event' and r[5] == 'event']
got_ic = [r[0] for r in rows if len(r) == 6 and r[1] == 'icon' and r[5] == 'building']
if got_ev != want_ev:
    bad('art_requests_SB.tsv: event rows %s do not match the triggers %s' % (got_ev, want_ev))
if sorted(got_ic) != sorted(want_ic):
    bad('art_requests_SB.tsv: icon rows %s do not match the buildings %s' % (got_ic, want_ic))
for r in rows:
    if len(r) != 6 or len(r[3].split()) < 20 or 'no text' not in r[4].lower():
        bad('art_requests_SB.tsv row %s: six columns, a concrete subject and a no-text note are required' % r[:2])
    elif r[0] in other_art:
        bad('art id %s is already requested by another batch' % r[0])
if len(set(r[0] for r in rows)) != len(rows):
    bad('duplicate art id')

# ------------------------------------------------------------------ report
print('sagas %s; triggers %d, events %d (quests %d), buildings %d, text keys %d, art rows %d' % (
    ', '.join(sagas), len(triggers), len(events), sum(1 for e in events.values() if is_quest(e)), len(SB_BLD),
    len(texts), len(rows)))
print('goals (trigger, kind, chapter tech column, list size, copies needed, pop, happy surplus, health surplus, '
      'religions, map categories of the list):')
for r in goal_rows:
    print('  %-30s %-6s x%-4d list %-2d need %d pop %-2d happy+%d health+%d rel %d %s' % (
        r[0][len('EVENTTRIGGER_HZ_SB_'):], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8],
        ','.join(c[len('MAPCATEGORY_'):] for c in r[9])))
print('grants: %s' % '; '.join('%s <- %s' % (b, ', '.join(e for e, t in g)) for b, g in granted.items()))
print('choices free of every cost: %s' % '; '.join('%s %s' % (t[len('EVENTTRIGGER_HZ_SB_'):], '/'.join(map(str, c)))
                                                   for t, c in costless_by_trigger.items()))
print('DLL evidence:')
for d in evidence:
    print('  + ' + d)
for n_ in notes:
    print('NOTE ' + n_)
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_sb: all checks passed')
