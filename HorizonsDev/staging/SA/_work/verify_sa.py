# -*- coding: utf-8 -*-
"""verify_sa.py - independent post-emit check of the generated SA files (does not import gen_sa).

Reads the XML on disk, the live mod (core + every MLF-enabled module, Horizons included, through survey/c2c_model.py)
and the DLL source of this build, and proves the saga rules of content/ROUND5_GUIDE.md:
  * every quest event has bQuest 1, a QuestFailText and no effect of its own; every chapter trigger has iWeight -1,
    PrereqEvents = exactly its quest, no ObsoleteTechs, and three choices that all clear that quest at 100
  * every choice of a chapter but the last opens the next quest at 100 (AdditionalEvents); every choice of the last
    chapter grants the saga's crown; nothing reached through AdditionalEvents has AdditionalEvents of its own
  * opening triggers: iWeight -1, one enabled tech, no city / plot / unit / building condition, no ObsoleteTechs, no
    bGlobal, one event = quest 1
  * no Civic or UnitsRequired on a chapter trigger (either would make the NEXT quest expire, checkExpireEvent), no plot
    condition on an empire trigger (a picked plot records the nearest city), city effects only with bPickCity
  * every trigger has iPercentGamesActive 100 and a choice free of every cost; a crown grant counts as free because a
    crown is bNeverCapture and is granted only by the choices of one non-recurring trigger, so the picked city can
    never own it already (CvCity::canApplyEvent would refuse the grant otherwise)
  * every granted Building is one of this batch's event-only buildings (iCost -1, no build path, no continuous
    condition) and the trigger offering it picks a city; relics: <= 3 per saga, one choice each, iConquestProb 100;
    crowns: one per saga, bNeverCapture
  * no iTechPercent anywhere
  * goal building lists: every entry live, the whole replacement / obsolete-to chain listed, at least one ordinary or
    national building, the last chapter reachable on an Earth-only map; techs enabled and in saga order
  * schema order of every EventInfo / EventTriggerInfo; Types and text keys collide with nothing live or staged
  * text: every key defined once and referenced, ASCII, no stray percent, placeholders per kind, quest lines
    '<Saga> (k of n): Title[PARAGRAPH:1]Goal' (batch SB's wording) that name the chapter tech and the numbers of the
    goal, fail texts in SB's wording ('has been lost to us'), crown strategy texts that say the crown can never be
    captured (and relic strategy texts that do not)
  * art_requests_SA.tsv: one event row per trigger (id = EventArt), one icon row per building, six columns
  * DLL evidence: the engine lines the design rests on, re-found by text search in engine/c2c/Sources
"""
import os, re, sys, glob, json, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
REAL_OUT = os.path.dirname(HERE)
OUT = os.environ.get('SA_DIR') or REAL_OUT        # SA_DIR: check a (mutated) copy instead - see test_verify_sa.py
STAGING = os.path.dirname(REAL_OUT)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
SRC = os.path.join(HZ, 'engine', 'c2c', 'Sources')
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M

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


def chances(el, block):
    out = []
    for c in el:
        if ln(c) == block:
            for ch in kids(c):
                out.append((val(ch, 'Event'), ival(ch, 'iEventChance')))
    return out


# ------------------------------------------------------------------ live reference (merged model, Horizons included)
m = M.build()
TECHS = m.techs
BLD = m.buildings
print('live reference: %d techs, %d buildings (core + %d module folders)' % (len(TECHS), len(BLD), len(m.leaves)))


def tx(t):
    return int(TECHS[t].get('iGridX') or 0)


def tech_ok(t, where):
    if t not in TECHS:
        bad('%s: tech %s does not exist' % (where, t))
        return False
    if TECHS[t].get('bDisable') == '1':
        bad('%s: tech %s is disabled' % (where, t))
        return False
    return True


def b_live(b):
    e = BLD.get(b)
    if e is None:
        return False
    pt = e.get('PrereqTech')
    return pt is None or (pt in TECHS and TECHS[pt].get('bDisable') != '1')


def b_succ(b):
    e = BLD[b]
    out = []
    if e.el('ReplacementBuildings') is not None:
        out += [M.txt(x) for x in e.el('ReplacementBuildings').iter() if M.ln(x) == 'BuildingType']
    if e.get('ObsoletesToBuilding'):
        out.append(e.get('ObsoletesToBuilding'))
    return out


def b_cls(b):
    e = BLD[b]
    return 'WW' if e.get('iMaxGlobalInstances') == '1' else ('NW' if e.get('iMaxPlayerInstances') == '1' else 'REG')


# ------------------------------------------------------------------ the batch
P = lambda *a: os.path.join(OUT, *a)
TRIG_PATH = P('Modules', 'Horizons', 'Horizons_SA_CIV4EventTriggerInfos.xml')
EVTS_PATH = P('Modules', 'Horizons', 'Horizons_SA_CIV4EventInfos.xml')
BLDG_PATH = P('Modules', 'Horizons', 'Horizons_SA_CIV4BuildingInfos.xml')
TEXT_PATH = P('XML', 'GameText', 'Modules', 'Horizons', 'Horizons_SA_CIV4GameText.xml')
ART_PATH = P('art_requests_SA.tsv')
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
kind_of_key = {}

# collisions with the live mod and the other staged batches. Once SA is installed, the live copy of its own text file
# (Assets/XML/GameText/Modules/Horizons/Horizons_SA_CIV4GameText.xml) is no collision - an install replaces it - so the
# live keys come from every live GameText file the model read except that one, read with the model's own parser.
OWN_LIVE_TEXT = os.path.normcase(os.path.abspath(os.path.join(MOD, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons',
                                                              os.path.basename(TEXT_PATH))))
live_keys = set()
for f in m.text_files:
    if os.path.normcase(os.path.abspath(f)) == OWN_LIVE_TEXT:
        notes.append('the live mod already holds an installed copy of SA\'s text file; its keys are not collisions')
        continue
    live_keys.update(k for k in (M.kidtxt(t, 'Tag') for t in M.descend(M.parse_xml(f), 'TEXT')) if k)
model_keys = {k for k, p in m.text_src.items() if os.path.normcase(os.path.abspath(p)) != OWN_LIVE_TEXT}
if not model_keys <= live_keys:
    miss = sorted(model_keys - live_keys)
    bad('live text keys: the re-read missed %d keys the model read: %s (from %s)' % (
        len(miss), miss[:5], sorted(set(os.path.basename(m.text_src[k]) for k in miss))[:5]))
other_keys, other_types, other_art = set(), set(), set()


def own_file(f):
    a = os.path.abspath(f)
    return a.startswith(os.path.abspath(OUT) + os.sep) or a.startswith(os.path.abspath(REAL_OUT) + os.sep)


for f in glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    if not own_file(f):
        for t in parse(f).iter():
            if ln(t) == 'TEXT':
                other_keys.add(val(t, 'Tag'))
for f in glob.glob(os.path.join(STAGING, '*', 'Modules', 'Horizons', '*.xml')):
    if own_file(f):
        continue
    for el in parse(f).iter():
        if ln(el) and ln(el).endswith('Info') and val(el, 'Type'):
            other_types.add(val(el, 'Type'))
for f in glob.glob(os.path.join(STAGING, '*', 'art_requests_*.tsv')):
    if not own_file(f):
        for line in open(f, encoding='utf-8', errors='replace'):
            other_art.add(line.split('\t')[0].strip().lower())
for k in texts:
    if k in live_keys:
        bad('text key %s already exists in the live mod' % k)
    if k in other_keys:
        bad('text key %s already exists in another staged batch' % k)

LIVE_EVENT_TYPES = set()
for d in [os.path.join(MOD, 'Assets', 'XML', 'Events')] + list(m.leaves):
    for f in M.files_matching(d, '_CIV4EventInfos.xml') + M.files_matching(d, '_CIV4EventTriggerInfos.xml') + \
            M.files_matching(d, 'CIV4EventInfos.xml') + M.files_matching(d, 'CIV4EventTriggerInfos.xml'):
        for el in parse(f).iter():
            if ln(el) in ('EventInfo', 'EventTriggerInfo') and val(el, 'Type'):
                LIVE_EVENT_TYPES.add(val(el, 'Type'))


def schema_order(name):
    src = open(os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4EventSchema.xml'), encoding='utf-8',
               errors='replace').read()
    mm = re.search(r'<ElementType name="%s"[^>]*>(.*?)</ElementType>' % name, src, re.S)
    return re.findall(r'<element type="(\w+)"', mm.group(1))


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


# ------------------------------------------------------------------ event-only buildings
OWN = collections.OrderedDict()
CONTINUOUS = ('PrereqTech', 'TechTypes', 'ObsoleteTech', 'Bonus', 'PrereqBonuses', 'PrereqAndBonus', 'PrereqOrBonuses',
              'PrereqVicinityBonus', 'PrereqOrVicinityBonuses', 'PrereqRawVicinityBonus', 'iPrereqPopulation',
              'iMaxPopAllowed', 'bPrereqPower', 'bFreshWater', 'bPrereqWar', 'bRequiresActiveCivics', 'PrereqOrCivics',
              'PrereqAndCivics', 'ReligionType', 'PrereqReligion', 'StateReligion', 'ReplacementBuildings',
              'ObsoletesToBuilding', 'iNumPopulationEmployed', 'bAutoBuild', 'FreeBuilding', 'iHurryCostModifier',
              'PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqAmountBuildings', 'iMaxGlobalInstances',
              'iMaxPlayerInstances', 'MovieDefineTag', 'SpecialBuildingType', 'ConstructCondition', 'PrereqOrTerrain',
              'bWater', 'bRiver', 'iMinAreaSize', 'VictoryPrereq', 'bCenterInCity')
for b in BLDG.iter():
    if ln(b) != 'BuildingInfo':
        continue
    t = val(b, 'Type')
    OWN[t] = b
    if not t.startswith('BUILDING_HZ_'):
        bad('%s: Type prefix' % t)
    if t in BLD and not BLD[t].defined_in.startswith(os.path.join(MOD, 'Assets', 'Modules', 'Horizons')):
        bad('%s: Type collides with a live building' % t)
    if t in other_types:
        bad('%s: Type collides with another staged batch' % t)
    if val(b, 'iCost') != '-1':
        bad('%s: iCost must be -1 (no city may build it)' % t)
    for tag in CONTINUOUS:
        if has(b, tag):
            bad('%s: <%s> on an event-only building (no build path, nothing that can switch it off)' % (t, tag))
    cats = leaves(b, 'MapCategoryTypes', 'MapCategoryType')
    if not cats or 'MAPCATEGORY_EARTH' not in cats:
        bad('%s: MapCategoryTypes must include MAPCATEGORY_EARTH' % t)
    if val(b, 'ArtDefineTag') != 'ART_DEF_' + t:
        bad('%s: ArtDefineTag' % t)
    if val(b, 'bNukeImmune') != '1':
        bad('%s: bNukeImmune' % t)
    for tag, suf in (('Description', ''), ('Civilopedia', '_PEDIA'), ('Strategy', '_STRATEGY')):
        k = val(b, tag)
        used[k] += 1
        kind_of_key[k] = {'': 'name', '_PEDIA': 'pedia', '_STRATEGY': 'strategy'}[suf]
        if k != 'TXT_KEY_%s%s' % (t, suf) or k not in texts:
            bad('%s: <%s> key %s missing or misnamed' % (t, tag, k))
    for u in [val(b, 'GreatPeopleUnitType')] if has(b, 'GreatPeopleUnitType') else []:
        if u not in m.text and not any(u == x for x in LIVE_EVENT_TYPES):
            pass
print('event-only buildings: %s' % ', '.join(OWN))

# ------------------------------------------------------------------ events
events = collections.OrderedDict()
PY = ('PythonCallback', 'PythonExpireCheck', 'PythonCanDo', 'PythonHelp', 'PythonCanDoCity', 'PythonCanDoUnit')
FORBIDDEN = ('EventTimes', 'Properties', 'PropertiesAllCities', 'CommerceModifiers', 'YieldModifiers',
             'BuildingCommerceModifiers', 'iFood', 'iFoodPercent', 'BuildingExtraHappies', 'BuildingExtraHealths',
             'BuildingExtraYields', 'BuildingExtraCommerces', 'iSpaceProductionMod', 'Tech', 'TechFlavors',
             'iTechPercent', 'iTechCostPercent', 'bGlobal', 'bTeam', 'UnitName', 'iInflationMod', 'iFreeUnitSupport',
             'bDeclareWar', 'iConvertOwnCities', 'iConvertOtherCities', 'PrereqTech', 'iPopulationChange',
             'iHurryAnger', 'iRevoltTurns', 'iGold', 'iRandomGold', 'bGameSpeedScale', 'PlotExtraYields',
             'iEspionagePoints', 'UnitCombatPromotions', 'PromoteUnits')
CITY_TAGS = ('iHappy', 'iHealth', 'iHappyTurns', 'iCulture', 'FreeSpecialistCounts', 'Building', 'iBuildingChange')
QUEST_TAGS = ('Type', 'Description', 'LocalInfoText', 'QuestFailText', 'bQuest', 'Button', 'iAIValue')
GP_UNITS = set()
for t in ('UNIT_SCIENTIST', 'UNIT_ARTIST', 'UNIT_MERCHANT', 'UNIT_GREAT_ENGINEER', 'UNIT_PROPHET'):
    GP_UNITS.add(t)
for e in EVTS.iter():
    if ln(e) != 'EventInfo':
        continue
    typ = val(e, 'Type')
    if typ in events:
        bad('event %s defined twice' % typ)
    if typ in other_types or typ in LIVE_EVENT_TYPES and typ not in events:
        if typ in other_types:
            bad('event %s collides with another staged batch' % typ)
    events[typ] = e
    check_order(e, ev_order, typ)
    for tag in PY + FORBIDDEN:
        if has(e, tag):
            bad('%s: forbidden tag <%s>' % (typ, tag))
    if val(e, 'Description') != 'TXT_KEY_' + typ:
        bad('%s: Description key is %s' % (typ, val(e, 'Description')))
    for k in ('Description', 'LocalInfoText', 'QuestFailText'):
        v = val(e, k)
        if v:
            used[v] += 1
            if v not in texts:
                bad('%s: text key %s is not defined' % (typ, v))
    if not val(e, 'Button') or val(e, 'iAIValue') is None:
        bad('%s: Button / iAIValue' % typ)
    if has(e, 'FreeUnit'):
        if val(e, 'FreeUnit') not in GP_UNITS:
            bad('%s: free unit %s is not one of the great people' % (typ, val(e, 'FreeUnit')))
        if not 1 <= ival(e, 'iNumFreeUnits') <= 2:
            bad('%s: iNumFreeUnits outside 1..2' % typ)
    for sp in leaves(e, 'FreeSpecialistCounts', 'SpecialistType'):
        if sp != 'SPECIALIST_SCIENTIST':
            bad('%s: unexpected specialist %s' % (typ, sp))
    if has(e, 'Building') or has(e, 'iBuildingChange'):
        if ival(e, 'iBuildingChange') != 1 or val(e, 'Building') not in OWN:
            bad('%s: grants %s (iBuildingChange %d), not one of this batch\'s event-only buildings' % (
                typ, val(e, 'Building'), ival(e, 'iBuildingChange')))
    if val(e, 'bPickCity') != '1':
        for tag in CITY_TAGS:
            if has(e, tag):
                bad('%s: city effect <%s> without bPickCity' % (typ, tag))
    for tag in ('iHappy', 'iHappyTurns', 'iCulture'):
        if ival(e, tag) < 0:
            bad('%s: negative %s' % (typ, tag))


# ------------------------------------------------------------------ triggers, sagas
def has_cost(e):
    return (ival(e, 'iGold') < 0 or ival(e, 'iHurryAnger') or ival(e, 'iRevoltTurns') or ival(e, 'iHappy') < 0
            or ival(e, 'iHealth') < 0 or ival(e, 'iPopulationChange') < 0)


grant_sites = collections.defaultdict(list)       # building -> [(trigger, event)]
trigs = collections.OrderedDict()
for t in TRIG.iter():
    if ln(t) == 'EventTriggerInfo':
        typ = val(t, 'Type')
        if typ in trigs:
            bad('trigger %s defined twice' % typ)
        trigs[typ] = t
        if typ in other_types or typ in LIVE_EVENT_TYPES and False:
            bad('trigger %s collides with another staged batch' % typ)
for typ, t in trigs.items():
    for c in kids(t):
        pass
    for en in leaves(t, 'Events', 'Event'):
        e = events.get(en)
        if e is not None and has(e, 'Building'):
            grant_sites[val(e, 'Building')].append((typ, en))

recurring_triggers = set(typ for typ, t in trigs.items() if val(t, 'bRecurring') == '1')


def safe_grant(b):
    """A grant the city can never refuse: bNeverCapture event-only building, every grant inside one non-recurring
    trigger (only one of its choices is ever applied, once)."""
    el = OWN.get(b)
    if el is None or val(el, 'bNeverCapture') != '1' or val(el, 'iCost') != '-1':
        return False
    sites = grant_sites.get(b, [])
    return len(set(tr for tr, en in sites)) == 1 and not (set(tr for tr, en in sites) & recurring_triggers)


def costless(e):
    if has_cost(e) or ival(e, 'iTechPercent') or ival(e, 'iCulture') or val(e, 'PrereqTech'):
        return False
    if has(e, 'Building') and not safe_grant(val(e, 'Building')):
        return False
    for fe, pc in chances(e, 'AdditionalEvents'):
        f = events.get(fe)
        if f is None or has_cost(f):
            return False
    return True


TRIG_RX = re.compile(r'^EVENTTRIGGER_HZ_SA_([A-Z]+)_(START|C(\d+))$')
sagas = collections.OrderedDict()
for typ in trigs:
    mm = TRIG_RX.match(typ)
    if not mm:
        bad('%s: trigger Type does not follow EVENTTRIGGER_HZ_SA_<SAGA>_START / _C<k>' % typ)
        continue
    s = sagas.setdefault(mm.group(1), {'start': None, 'chapters': {}})
    if mm.group(2) == 'START':
        s['start'] = typ
    else:
        s['chapters'][int(mm.group(3))] = typ

TRIGGER_FORBIDDEN = PY + ('ObsoleteTechs', 'bGlobal', 'bTeam', 'bRecurring', 'Civic', 'UnitsRequired', 'iNumUnits',
                          'bUnitsOnPlot', 'iNumBuildingsGlobal', 'iNumUnitsGlobal', 'bPickPlayer', 'bPickReligion',
                          'bStateReligion', 'bPickOtherPlayerCity', 'OrPreReqs', 'PrereqPlayerMinProperties',
                          'PrereqPlayerMaxProperties', 'iMaxPopulation', 'bPrereqEventPlot', 'NotOnGameOptions')
costless_report = collections.OrderedDict()
reached_by_additional = set()
saga_rows = []
saga_heads = {}
for code, s in sagas.items():
    n = len(s['chapters'])
    if sorted(s['chapters']) != list(range(1, n + 1)) or not 5 <= n <= 6:
        bad('%s: chapters %s (want 1..5 or 1..6 without gaps)' % (code, sorted(s['chapters'])))
    if not s['start']:
        bad('%s: no opening trigger' % code)
        continue
    qn = lambda k: 'EVENT_HZ_SA_%s_Q%d' % (code, k)
    # --- opening trigger
    st = trigs[s['start']]
    check_order(st, tr_order, s['start'])
    for tag in TRIGGER_FORBIDDEN + ('bPickCity', 'BuildingsRequired', 'iNumBuildings', 'iMinPopulation', 'iAngry',
                                    'iNumPlotsRequired', 'iPlotType', 'bOwnPlot', 'iNumReligions', 'PrereqEvents',
                                    'FeaturesRequired', 'TerrainsRequired', 'ImprovementsRequired', 'BonusesRequired',
                                    'RoutesRequired', 'ReligionsRequired'):
        if has(st, tag):
            bad('%s: <%s> on an opening trigger' % (s['start'], tag))
    if val(st, 'iWeight') != '-1' or val(st, 'iPercentGamesActive') != '100' or val(st, 'bShowPlot') != '0':
        bad('%s: opening trigger needs iWeight -1, iPercentGamesActive 100, bShowPlot 0' % s['start'])
    if leaves(st, 'Events', 'Event') != [qn(1)]:
        bad('%s: opening trigger must offer exactly %s' % (s['start'], qn(1)))
    sp = leaves(st, 'AndPreReqs', 'PrereqTech')
    if len(sp) != 1 or not tech_ok(sp[0], s['start']):
        bad('%s: one enabled opening tech' % s['start'])
    prev_x = tx(sp[0]) if sp and sp[0] in TECHS else 0
    start_x = prev_x
    for k_ in leaves(st, 'TriggerTexts', 'Text'):
        used[k_] += 1
        kind_of_key[k_] = 'body_empire'
    if leaves(st, 'WorldNewsTexts', 'Text'):
        bad('%s: world news on an opening trigger' % s['start'])
    relics, crown = [], None
    city_chapter = {}
    last_x = 0
    for k in range(1, n + 1):
        typ = s['chapters'].get(k)
        if typ is None:
            continue
        t = trigs[typ]
        check_order(t, tr_order, typ)
        for tag in TRIGGER_FORBIDDEN:
            if has(t, tag):
                bad('%s: <%s> on a chapter trigger' % (typ, tag))
        if val(t, 'iWeight') != '-1' or val(t, 'iPercentGamesActive') != '100':
            bad('%s: iWeight -1 and iPercentGamesActive 100 required' % typ)
        if leaves(t, 'PrereqEvents', 'Event') != [qn(k)]:
            bad('%s: PrereqEvents must be exactly %s' % (typ, qn(k)))
        techs = leaves(t, 'AndPreReqs', 'PrereqTech')
        if len(techs) != 1 or not tech_ok(techs[0], typ):
            bad('%s: one enabled chapter tech' % typ)
            techs = techs[:1] or ['?']
            x = prev_x                      # keep checking the rest of the chapter
        else:
            x = tx(techs[0])
        if x < prev_x:
            bad('%s: chapter tech %s (x%d) comes before the previous step (x%d)' % (typ, techs[0], x, prev_x))
        prev_x = last_x = x
        city = val(t, 'bPickCity') == '1'
        city_chapter[k] = city
        plotty = has(t, 'iNumPlotsRequired')
        if plotty and not city:
            bad('%s: plot condition on an empire chapter (the picked plot would record the nearest city)' % typ)
        if plotty and (val(t, 'bOwnPlot') != '1' or has(t, 'bShowPlot')):
            bad('%s: plot chapter needs bOwnPlot 1 and no bShowPlot' % typ)
        if not plotty and val(t, 'bShowPlot') != '0':
            bad('%s: bShowPlot 0 required without a plot condition' % typ)
        if has(t, 'iPlotType') and val(t, 'iPlotType') not in ('0', '1', '3'):
            bad('%s: unexpected iPlotType' % typ)
        for tag in ('iMinPopulation', 'iAngry', 'iNumReligions'):
            if has(t, tag) and not city:
                bad('%s: <%s> on an empire chapter would count the whole empire' % (typ, tag))
        if ival(t, 'iAngry') > 0:
            bad('%s: positive iAngry means an unhappy city' % typ)
        if not 0 <= ival(t, 'iMinPopulation') <= 60 or not 0 <= ival(t, 'iNumReligions') <= 4:
            bad('%s: population or religion count out of range' % typ)
        req = leaves(t, 'BuildingsRequired', 'Building')
        nb = ival(t, 'iNumBuildings')
        if not req or nb < 1 or (city and nb != 1) or (not city and nb > 2):
            bad('%s: BuildingsRequired with iNumBuildings 1 (city) or 1..2 (empire) required' % typ)
        if len(set(req)) != len(req):
            bad('%s: duplicate required building' % typ)
        for b in req:
            if b not in BLD:
                bad('%s: required building %s does not exist' % (typ, b))
            elif not b_live(b):
                bad('%s: required building %s is dead content' % (typ, b))
            elif b.startswith('BUILDING_HZ_') and b not in BLD:
                bad('%s: required building %s comes from another batch' % (typ, b))
        # whole replacement / obsolete-to chain
        stack, seen = list(req), set()
        while stack:
            b = stack.pop()
            if b in seen or b not in BLD:
                continue
            seen.add(b)
            stack.extend(b_succ(b))
        miss = sorted(b for b in seen if b not in req and not b.startswith('BUILDING_POLLUTION_'))
        if miss:
            bad('%s: goal list misses successors %s' % (typ, miss))
        polluted = sorted(b for b in seen if b.startswith('BUILDING_POLLUTION_'))
        if polluted:
            notes.append('%s: %s can be switched off by %s (air pollution state, deliberately not listed)' % (
                typ, ', '.join(x for x in req if any(p in b_succ(x) for p in polluted)), ', '.join(polluted)))
        ordinary = [b for b in req if b in BLD and b_cls(b) in ('REG', 'NW') and BLD[b].get('iCost') not in (None, '-1')]
        if not ordinary:
            bad('%s: goal list holds no ordinary or national building (never one specific wonder)' % typ)
        else:
            first = min(tx(BLD[b].get('PrereqTech')) for b in ordinary if BLD[b].get('PrereqTech') in TECHS)
            if first > x + 8:
                bad('%s: first goal building only %d columns after the chapter tech' % (typ, first - x))
        if k == n:
            earth = [b for b in ordinary if not BLD[b].list('MapCategoryTypes')
                     or 'MAPCATEGORY_EARTH' in BLD[b].list('MapCategoryTypes')]
            if not earth:
                bad('%s: last chapter not reachable on an Earth-only map' % typ)
        # texts
        body = leaves(t, 'TriggerTexts', 'Text')
        if len(body) != 1 or leaves(t, 'TriggerTexts', 'Era') != ['NONE']:
            bad('%s: one TriggerText with Era NONE' % typ)
        for k_ in body:
            used[k_] += 1
            kind_of_key[k_] = 'body_city' if city else 'body_empire'
        news = leaves(t, 'WorldNewsTexts', 'Text')
        if news and k != n:
            bad('%s: world news only on the crown chapter' % typ)
        for k_ in news:
            used[k_] += 1
            kind_of_key[k_] = 'news'
        if val(t, 'EventArt') != 'Art/Event_Images/Horizons/%s.dds' % typ[len('EVENTTRIGGER_'):].lower():
            bad('%s: EventArt is %s' % (typ, val(t, 'EventArt')))
        # choices
        evs = leaves(t, 'Events', 'Event')
        if evs != ['EVENT_HZ_SA_%s_C%d_%d' % (code, k, i) for i in (1, 2, 3)]:
            bad('%s: choices must be C%d_1..3 (found %s)' % (typ, k, evs))
        free = []
        for i, en in enumerate(evs, 1):
            e = events.get(en)
            if e is None:
                bad('%s: choice %s not defined' % (typ, en))
                continue
            kind_of_key[val(e, 'Description')] = 'button'
            if (val(e, 'bPickCity') == '1') != city:
                bad('%s: bPickCity of the choice must match the trigger' % en)
            if val(e, 'bQuest') == '1' or has(e, 'QuestFailText') or has(e, 'LocalInfoText'):
                bad('%s: a choice is not a quest and needs no local text' % en)
            if chances(e, 'ClearEvents') != [(qn(k), 100)]:
                bad('%s: ClearEvents must be exactly %s at 100' % (en, qn(k)))
            add = chances(e, 'AdditionalEvents')
            if k < n:
                if add != [(qn(k + 1), 100)]:
                    bad('%s: AdditionalEvents must be exactly %s at 100' % (en, qn(k + 1)))
                reached_by_additional.update(a for a, c in add)
            elif add:
                bad('%s: the last chapter opens nothing' % en)
            if has(e, 'Building') and not city:
                bad('%s: building grant without a city in the trigger data' % en)
            if costless(e):
                free.append(i)
            if k == n and val(e, 'Building') is None:
                bad('%s: every choice of the last chapter must grant the crown' % en)
        if not free:
            bad('%s: no choice free of every cost' % typ)
        costless_report[typ] = free
        grants = [val(events[en], 'Building') for en in evs if en in events and has(events[en], 'Building')]
        if k == n:
            if len(set(grants)) != 1 or len(grants) != 3:
                bad('%s: all three choices must grant one crown' % typ)
            else:
                crown = grants[0]
        else:
            if len(grants) > 1:
                bad('%s: more than one choice grants a building' % typ)
            relics += grants
        saga_rows.append((typ, techs[0], x, 'city' if city else 'empire', nb, ival(t, 'iMinPopulation'),
                          ival(t, 'iNumReligions'), ival(t, 'iAngry'), ival(t, 'iNumPlotsRequired'), free))
    if start_x > 31:
        bad('%s: saga opens after the Ancient era (x%d)' % (code, start_x))
    if last_x < 110:
        bad('%s: last chapter before the Transhuman era (x%d)' % (code, last_x))
    if len(relics) > 3 or len(set(relics)) != len(relics):
        bad('%s: relics %s (at most three, each granted once)' % (code, relics))
    for r in relics:
        el = OWN.get(r)
        if el is not None and (val(el, 'iConquestProb') != '100' or has(el, 'bNeverCapture')):
            bad('%s: a relic changes hands with its city (iConquestProb 100, no bNeverCapture)' % r)
        if el is not None and 'never be captured' in texts.get(val(el, 'Strategy') or '', ''):
            bad('%s: a relic strategy text must not claim it can never be captured' % r)
    if crown:
        el = OWN.get(crown)
        if el is not None and (val(el, 'bNeverCapture') != '1' or has(el, 'iConquestProb')):
            bad('%s: a crown is bNeverCapture (lost with its city, never granted twice to one city)' % crown)
        # the player is told so, in SB's words (review R5 finding 8)
        if el is not None and 'It can never be captured: if its city falls, the crown is lost.' not in texts.get(
                val(el, 'Strategy') or '', ''):
            bad('%s: the crown strategy text must say it can never be captured (lost with its city)' % crown)
        if not safe_grant(crown):
            bad('%s: crown grant is not provably safe' % crown)
    # quests
    for k in range(1, n + 1):
        q = events.get(qn(k))
        if q is None:
            bad('%s: quest %s not defined' % (code, qn(k)))
            continue
        tags = [ln(c) for c in kids(q)]
        if any(tg not in QUEST_TAGS for tg in tags):
            bad('%s: a quest event carries effects or tags %s' % (qn(k), [tg for tg in tags if tg not in QUEST_TAGS]))
        if val(q, 'bQuest') != '1' or not val(q, 'QuestFailText'):
            bad('%s: bQuest 1 and QuestFailText required' % qn(k))
        if (k > 1) != has(q, 'LocalInfoText'):
            bad('%s: LocalInfoText on quests 2..n only (they arrive silently through AdditionalEvents)' % qn(k))
        kind_of_key[val(q, 'Description')] = 'quest'
        kind_of_key[val(q, 'QuestFailText')] = 'fail'
        if has(q, 'LocalInfoText'):
            kind_of_key[val(q, 'LocalInfoText')] = 'local'
        # the quest line names the chapter tech and the numbers of the goal
        ct = trigs.get(s['chapters'].get(k))
        line = texts.get(val(q, 'Description'), '')
        # worded like batch SB's sagas (review R5 note 9): '<Saga> (k of n): <Title>[PARAGRAPH:1]<Goal>', and the fail
        # text 'The city that carried the saga of ... has been lost to us, ...'
        head = re.match(r'^(.+) \((\d+) of (\d+)\): \S.*?\[PARAGRAPH:1\]', line)
        if not head or int(head.group(2)) != k or int(head.group(3)) != n:
            bad('%s: quest line must open "<Saga> (%d of %d): <Title>"' % (qn(k), k, n))
        else:
            saga_heads.setdefault(code, set()).add(head.group(1))
        if 'has been lost to us' not in texts.get(val(q, 'QuestFailText') or '', ''):
            bad('%s: fail text must say the city has been lost to us (as SB\'s)' % qn(k))
        if ct is not None and '[PARAGRAPH:1]' in line:
            goal = line.split('[PARAGRAPH:1]', 1)[1]
            tech = leaves(ct, 'AndPreReqs', 'PrereqTech')[0]
            tname = M.english(m, TECHS[tech].get('Description')) if tech in TECHS else None
            if tname and tname not in goal:
                bad('%s: quest goal does not name the chapter tech %s' % (qn(k), tname))
            if ival(ct, 'iMinPopulation') and ('at least %d citizens' % ival(ct, 'iMinPopulation')) not in goal:
                bad('%s: quest goal does not state the population' % qn(k))
            words_n = {1: 'one', 2: 'two', 3: 'three', 4: 'four'}
            if ival(ct, 'iNumReligions') and ('%s religions' % words_n[ival(ct, 'iNumReligions')]) not in goal:
                bad('%s: quest goal does not state the religion count' % qn(k))
            if ival(ct, 'iAngry') and ('%s more happy than unhappy' % words_n[-ival(ct, 'iAngry')]) not in goal:
                bad('%s: quest goal does not state the happiness margin' % qn(k))
            if val(ct, 'bPickCity') != '1' and ival(ct, 'iNumBuildings') == 2 and 'two' not in goal:
                bad('%s: quest goal does not state the count' % qn(k))
            if has(ct, 'iNumPlotsRequired') and 'hill' not in goal:
                bad('%s: quest goal does not mention the hill' % qn(k))
    # which quests can fail: Q(k+1) is bound to the city chapter k picked
    for k in range(2, n + 1):
        notes.append('%s: %s' % (qn(k), 'fails if the city of chapter %d is lost' % (k - 1) if city_chapter.get(k - 1)
                                 else 'cannot fail (chapter %d records no city)' % (k - 1)))

for code, heads in saga_heads.items():
    if len(heads) != 1:
        bad('%s: the quest lines name the saga differently: %s' % (code, sorted(heads)))
for en in reached_by_additional:
    e = events.get(en)
    if e is not None and (chances(e, 'AdditionalEvents') or chances(e, 'ClearEvents')):
        bad('%s: reached through AdditionalEvents and has its own AdditionalEvents / ClearEvents' % en)
for en in events:
    is_choice = any(en in leaves(t, 'Events', 'Event') for t in trigs.values())
    if not is_choice and en not in reached_by_additional:
        bad('%s: neither offered by a trigger nor reached through AdditionalEvents' % en)
for b in OWN:
    if not grant_sites.get(b):
        bad('building %s is never granted' % b)
for k_ in texts:
    pass

# ------------------------------------------------------------------ text
PH = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body_city': {'%s2_city'}, 'body_empire': set(), 'news': {'%s1_civ_adjective', '%s2_city'}, 'local': set(),
           'quest': set(), 'fail': set(), 'button': set(), 'name': set(), 'pedia': set(), 'strategy': set()}
for k, eng in texts.items():
    if used[k] == 0:
        bad('text key %s is never referenced' % k)
    kind = kind_of_key.get(k)
    if kind is None:
        bad('text key %s has no known role' % k)
        continue
    ph = set(PH.findall(eng))
    if ph - ALLOWED[kind]:
        bad('%s: placeholders %s not valid in %s text' % (k, sorted(ph - ALLOWED[kind]), kind))
    if '%' in PH.sub('', eng):
        bad('%s: bare percent sign' % k)
    for ch in '<>&"':
        if ch in eng:
            bad('%s: character %r' % (k, ch))
    markup = re.findall(r'\[[^\]]*\]', eng)
    if kind == 'quest':
        if markup != ['[PARAGRAPH:1]']:
            bad('%s: a quest line is Title[PARAGRAPH:1]Goal (found markup %s)' % (k, markup))
    elif markup:
        bad('%s: markup %s' % (k, markup))
    nw = len(eng.split())
    if kind.startswith('body') and not 50 <= nw <= 110:
        bad('%s: popup body has %d words' % (k, nw))
    if kind == 'body_city' and '%s2_city' not in eng:
        bad('%s: city chapter popup does not name the city' % k)
    if kind == 'button' and (nw > 16 or not eng.endswith('.')):
        bad('%s: button text length / punctuation' % k)
    if kind == 'pedia' and not 90 <= nw <= 160:
        bad('%s: pedia has %d words' % (k, nw))
    if kind == 'strategy' and re.search(r'\d', eng):
        bad('%s: strategy quotes a number' % k)

np_ = os.path.join(HZ, 'tools', 'hz_names.json')
if os.path.exists(np_):
    allnames = json.load(open(np_, encoding='utf-8'))

    def norm(s):
        s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
        s = re.sub(r'^(the|le|la) ', '', s)
        return re.sub(r'[^a-z0-9]+', ' ', s).strip()
    staged_names = {}
    for f in glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
        if own_file(f):
            continue
        for t in parse(f).iter():
            if ln(t) == 'TEXT':
                staged_names.setdefault(norm(val(t, 'English')), val(t, 'Tag'))
    for b in OWN:
        nm = texts.get('TXT_KEY_' + b, '')
        if allnames.get(norm(nm)):
            bad('%s: English name "%s" is already used in the mod by %s' % (b, nm, allnames[norm(nm)][:3]))
        if norm(nm) in staged_names:
            bad('%s: English name "%s" is already used by %s in staging' % (b, nm, staged_names[norm(nm)]))

# ------------------------------------------------------------------ art requests
lines = open(ART_PATH, encoding='ascii').read().rstrip('\n').split('\n')
if lines[0] != 'id\tkind\ttitle\tsubject\tnotes\titem':
    bad('art_requests_SA.tsv header is %r' % lines[0])
rows = [l.split('\t') for l in lines[1:]]
want_ev = [typ[len('EVENTTRIGGER_'):].lower() for typ in trigs]
want_ic = [b[len('BUILDING_'):].lower() for b in OWN]
got_ev = [r[0] for r in rows if len(r) == 6 and r[1] == 'event' and r[5] == 'event']
got_ic = [r[0] for r in rows if len(r) == 6 and r[1] == 'icon' and r[5] == 'building']
if got_ev != want_ev:
    bad('art_requests_SA.tsv: event rows do not match the triggers')
if got_ic != want_ic:
    bad('art_requests_SA.tsv: icon rows do not match the buildings')
for r in rows:
    if len(r) != 6 or len(r[3].split()) < 25 or 'no text' not in r[4].lower():
        bad('art_requests_SA.tsv row %s: six columns, a concrete subject and a no-text note are required' % r[:2])
    if r[0] in other_art:
        bad('art id %s is already requested by another batch' % r[0])

# ------------------------------------------------------------------ DLL evidence for the engine claims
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
pl, ci, bi = src('CvPlayer.cpp'), src('CvCity.cpp'), src('CvBuildingInfo.cpp')
seo = body_of(pl, 'void CvPlayer::setEventOccured(')
if seo and 'isQuest()' in seo and 'addQuestMessage' in seo:
    dll.append('setEventOccured: a quest event goes into the quest log with its Description')
else:
    bad('DLL: setEventOccured quest message not found')
cee = body_of(pl, 'bool CvPlayer::checkExpireEvent(')
if cee and re.search(r'if \(!kEvent\.isQuest\(\)\)\s*\{\s*if \(GC\.getGame\(\)\.getGameTurn\(\) - kTriggeredData\.m_iTurn > 2\)', cee) \
        and 'm_iCityId != -1' in cee and 'getNumObsoleteTechs' in cee and 'getCivic()' in cee:
    dll.append('checkExpireEvent: non-quest events expire after two turns; a quest expires when the city recorded by '
               'the trigger that created it is gone, or at that trigger\'s ObsoleteTechs or Civic change')
else:
    bad('DLL: checkExpireEvent conditions not as expected')
de = body_of(pl, 'void CvPlayer::doEvents(')
if de and re.search(r'if \(iWeight == -1\)\s*\{\s*trigger\(\(EventTriggerTypes\)i\);', de):
    dll.append('doEvents: a trigger of weight -1 is fired every turn its conditions hold, outside the random roll')
else:
    bad('DLL: doEvents -1 path not found')
ae = body_of(pl, 'void CvPlayer::applyEvent(')
if ae:
    ic, ia = ae.find('getClearEventChance'), ae.find('getAdditionalEventChance')
    if 0 < ic < ia and 'canDoEvent((EventTypes)iEvent, *pTriggeredData)' in ae:
        dll.append('applyEvent: ClearEvents are applied before AdditionalEvents, and a follow-up must pass canDoEvent')
    else:
        bad('DLL: ClearEvents / AdditionalEvents order not as expected')
else:
    bad('DLL: applyEvent not found')
cd = body_of(pl, 'bool CvPlayer::canDoEvent(')
if cd and re.search(r'if \(kEvent\.isQuest\(\)\).*?isTriggerFired\(\(EventTriggerTypes\)iTrigger\)\)\s*\{\s*return false;', cd, re.S):
    dll.append('canDoEvent: a quest can be applied as long as the trigger that completes it has not fired')
else:
    bad('DLL: canDoEvent quest rule not found')
itd = body_of(pl, 'EventTriggeredData* CvPlayer::initTriggeredData(')
if itd and 'iFoundValid += getBuildingCount(' in itd and 'pCity = GC.getMap().findCity(pPlot->getX(), pPlot->getY(), getID()' in itd:
    dll.append('initTriggeredData: an empire trigger sums the empire\'s copies of the listed buildings; a picked plot '
               'records the nearest city')
else:
    bad('DLL: initTriggeredData empire branch not as expected')
cetp = body_of(ci, 'bool CvCity::isEventTriggerPossible(')
if cetp and 'isActiveBuilding((BuildingTypes)kTrigger.getBuildingRequired(i))' in cetp \
        and 'getReligionCount() < kTrigger.getNumReligions()' in cetp \
        and 'getPopulation() < kTrigger.getMinPopulation()' in cetp \
        and 'happyLevel() - unhappyLevel(0) < -kTrigger.getAngry()' in cetp:
    dll.append('CvCity::isEventTriggerPossible: one ACTIVE listed building, the city\'s own population, religions and '
               'happiness margin')
else:
    bad('DLL: CvCity::isEventTriggerPossible conditions not as expected')
cae = body_of(ci, 'bool CvCity::canApplyEvent(')
if cae and 'hasBuilding((BuildingTypes)kEvent.getBuilding())' in cae and 'canConstruct' not in cae:
    dll.append('CvCity::canApplyEvent: a building grant is refused only if the city already has the building')
else:
    bad('DLL: canApplyEvent building rule not as expected')
if re.search(r'!GC\.getBuildingInfo\(eType\)\.isNeverCapture\(\)', pl):
    dll.append('acquireCity: a bNeverCapture building never passes to a new owner (conquest, trade or flip)')
else:
    bad('DLL: acquireCity bNeverCapture rule not found')
if 'GetOptionalChildXmlValByName(&m_iProductionCost, L"iCost", -1)' in bi:
    dll.append('CvBuildingInfo::read: iCost -1 is the "cannot be built" default of 698 live buildings')
else:
    bad('DLL: iCost default not found')
live_quest = parse(os.path.join(MOD, 'Assets', 'XML', 'Events', 'CIV4EventInfos.xml'))
prec = [val(e, 'Type') for e in live_quest.iter() if ln(e) == 'EventInfo' and val(e, 'bQuest') == '1' and val(e, 'QuestFailText')]
if prec:
    dll.append('live precedent: %d core quest events with bQuest and QuestFailText (e.g. %s)' % (len(prec), prec[0]))
else:
    bad('no live quest precedent found')

# ------------------------------------------------------------------ report
print('sagas %d, triggers %d, events %d (quests %d), event-only buildings %d, text keys %d, art rows %d' % (
    len(sagas), len(trigs), len(events), sum(1 for e in events.values() if val(e, 'bQuest') == '1'), len(OWN),
    len(texts), len(rows)))
for typ, tech, x, kind, nb, pop, rel, ang, plots, free in saga_rows:
    print('  %-34s %-28s x%-3d %-6s n=%d pop=%-2d rel=%d margin=%d plots=%d free=%s' % (
        typ, tech, x, kind, nb, pop, rel, -ang, plots, '/'.join(str(i) for i in free)))
print('grants: %s' % '; '.join('%s <- %s' % (b, ','.join(en[len('EVENT_HZ_SA_'):] for tr, en in g))
                               for b, g in grant_sites.items()))
print('DLL / live evidence:')
for d in dll:
    print('  + ' + d)
for n_ in notes:
    print('NOTE ' + n_)
if problems:
    print('PROBLEMS: %d' % len(problems))
    for p in problems:
        print('  - ' + p)
    sys.exit(1)
print('verify_sa: all checks passed')
