# -*- coding: utf-8 -*-
"""Generates batch AG: the in-game guide to round 6 "Atlas" (Civilopedia, Concepts, "Atlas 1" ... "Atlas n"), its
loading-screen hints and the great-people names of the round.

    python tools/gen_ag.py            (no arguments; tools/assemble.py runs it the same way)

Reads the staged round-6 batches (AN, AS natural wonders; AB landmark buildings; AV, AW wonder stories; AY the Great
Survey; AA Spirit of the Age; AP, AQ peoples; AO, AX outbound) and the live mod (text, NaturalWonders.py), and writes
    staging/AG/Modules/Horizons/Horizons_AG_CIV4NewConceptInfos.xml
    staging/AG/Modules/Horizons/Horizons_AG_CIV4Hints.xml
    staging/AG/Modules/Horizons/zDepend_Horizons_AG_CIV4UnitInfos.xml   (great-person names, merge entries)
    staging/AG/XML/GameText/Modules/Horizons/Horizons_AG_CIV4GameText.xml
Every name, number, technology and effect on the pages is read from the staged files at run time; nothing is copied.
Effects of buildings are put into words by one renderer (effects()); a tag it does not know stops the run, so a
reviewer's change can never be silently left out. Long lists are split over several pages (PAGE_LIMIT characters per
page, the size of the pages of rounds 3-5). Hints: staging/AG/_work/hints_AG.json; names: staging/AG/_work/gp_names_AG.tsv.
"""
import ast, csv, glob, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
STAGING = os.path.join(S, 'staging')
MOD = os.path.dirname(S)
OUT_M = os.path.join(STAGING, 'AG', 'Modules', 'Horizons')
OUT_T = os.path.join(STAGING, 'AG', 'XML', 'GameText', 'Modules', 'Horizons')
WORK = os.path.join(STAGING, 'AG', '_work')
R = json.load(open(os.path.join(HERE, 'hz_refs.json'), encoding='utf-8'))
import hz_r7_techs; hz_r7_techs.extend(R)     # round 7: the woven-in TECH_HZ_* (re-homed older buildings name them)
ERA_NAME = {'C2C_ERA_PREHISTORIC': 'Prehistoric', 'C2C_ERA_ANCIENT': 'Ancient', 'C2C_ERA_CLASSICAL': 'Classical',
            'C2C_ERA_MEDIEVAL': 'Medieval', 'C2C_ERA_RENAISSANCE': 'Renaissance', 'C2C_ERA_INDUSTRIAL': 'Industrial',
            'C2C_ERA_ATOMIC': 'Atomic', 'C2C_ERA_INFORMATION': 'Information', 'C2C_ERA_NANOTECH': 'Nanotech',
            'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar'}
ERAS = R['eras']
BATCHES = ('AN', 'AS', 'AB', 'AV', 'AW', 'AY', 'AA', 'AP', 'AQ', 'AO', 'AX')
GP_UNITS = ('UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_GREAT_ENGINEER', 'UNIT_DOCTOR', 'UNIT_ARTIST', 'UNIT_PROPHET',
            'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY')
PAGE_LIMIT = 8000       # characters of one page body; rounds 3-5 shipped pages of 1,000-12,600 (most under 7,600)
NW_PREFIX = 'FEATURE_PLATY_HZ_NW_'


# ------------------------------------------------------------------------------------------------ XML helpers
def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


def kid(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def kids(el, name=None):
    return [c for c in el if ln(c) is not None and (name is None or ln(c) == name)]


def kidtxt(el, name, default=''):
    c = kid(el, name)
    return (c.text or '').strip() if c is not None and c.text else default


def num(el, name, default=0):
    try:
        return int(kidtxt(el, name, str(default)))
    except ValueError:
        return default


def leaves(el, block, prefix=''):
    """text of every leaf under child <block>, in order (optionally only those starting with prefix)"""
    c = kid(el, block)
    if c is None:
        return []
    return [(x.text or '').strip() for x in c.iter() if ln(x) is not None and len(x) == 0
            and (x.text or '').strip() and (x.text or '').strip().startswith(prefix)]


def ints(el, block):
    c = kid(el, block)
    if c is None:
        return []
    out = []
    for x in kids(c):
        try:
            out.append(int((x.text or '0').strip()))
        except ValueError:
            out.append(0)
    return out


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()


def infos(batch, suffix, node):
    d = os.path.join(STAGING, batch, 'Modules', 'Horizons')
    out = []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.lower().endswith(suffix.lower()) and not f.lower().startswith('zdepend'):
                out += [e for e in parse(os.path.join(d, f)).iter() if ln(e) == node]
    return out


def load_text(root):
    text = {}
    for base, dirs, files in os.walk(root):
        for f in files:
            if f.lower().endswith('.xml') and 'gametext' in f.lower():
                doc = parse(os.path.join(base, f))
                for t in doc.iter():
                    if ln(t) == 'TEXT':
                        tag, en = kidtxt(t, 'Tag'), kid(t, 'English')
                        if tag and en is not None:
                            text[tag] = (en.text or '').strip()
    return text


TEXT = {}
for b in BATCHES:
    TEXT.update(load_text(os.path.join(STAGING, b)))
LIVE = load_text(os.path.join(MOD, 'Assets', 'XML', 'GameText'))


def txt(key):
    v = TEXT.get(key) or LIVE.get(key)
    if not v:
        raise SystemExit('gen_ag: no text for %s' % key)
    return v


def name_of(el):
    return txt(kidtxt(el, 'Description'))


def tech_name(t):
    return LIVE.get('TXT_KEY_' + t) or (R['techs'].get(t) or {}).get('desc') or t.replace('TECH_', '').replace('_', ' ').title()


def era_idx(tech):
    t = R['techs'].get(tech)
    if not t:
        raise SystemExit('gen_ag: technology %s is not in hz_refs.json' % tech)
    return ERAS.index(t['era'])


def era_name(i):
    return ERA_NAME.get(ERAS[i], ERAS[i]) if 0 <= i < len(ERAS) else '?'


def tx(tech):
    t = R['techs'].get(tech)
    return t['x'] if t else 0


def bld_name(t):
    if t in BLD:
        return name_of(BLD[t])
    b = R['buildings'].get(t)
    if b and b.get('name'):
        return b['name']
    return txt('TXT_KEY_' + t)


def L(target, label):
    return '[LINK=%s]%s[\\LINK]' % (target, label)


def LT(tech):
    return L(tech, tech_name(tech))


def LB(t):
    return L(t, bld_name(t))


def B(s):
    return '[BOLD]%s[\\BOLD]' % s


P = '[PARAGRAPH:2]'
NL = '[NEWLINE]'
BU = '[ICON_BULLET]'


def n(v):
    return '{:,}'.format(v)


NUMWORD = ('No', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve')


def cap_num(v):
    """a count at the start of a sentence"""
    return NUMWORD[v] if 0 <= v < len(NUMWORD) else n(v)


def signed(v):
    return ('+' if v >= 0 else '-') + n(abs(v))


def join_or(items, word='or'):
    items = list(items)
    if len(items) <= 1:
        return ''.join(items)
    return ', '.join(items[:-1]) + ' ' + word + ' ' + items[-1]


def plural(v, one, many=None):
    return one if abs(v) == 1 else (many or one + 's')


# ------------------------------------------------------------------------------------------------ the staged content
FEAT = {}
for b in ('AN', 'AS'):
    for e in infos(b, '_CIV4FeatureInfos.xml', 'FeatureInfo'):
        FEAT[kidtxt(e, 'Type')] = (b, e)
EARTH = [e for t, (b, e) in FEAT.items() if b == 'AN']
SPACE = [e for t, (b, e) in FEAT.items() if b == 'AS']
BLD = {}
for b in ('AB', 'AA', 'AO', 'AX'):
    for e in infos(b, '_CIV4BuildingInfos.xml', 'BuildingInfo'):
        BLD[kidtxt(e, 'Type')] = e
AB_B = infos('AB', '_CIV4BuildingInfos.xml', 'BuildingInfo')
WON = {}           # feature Type -> its own Wonder of Nature building (the only one listing just that feature)
GENERIC = []
for e in AB_B:
    feats = leaves(e, 'PrereqOrFeature', 'FEATURE_')
    if len(feats) == 1 and feats[0] in FEAT:
        if feats[0] in WON:
            raise SystemExit('gen_ag: two landmark buildings for %s' % feats[0])
        WON[feats[0]] = e
    else:
        GENERIC.append(e)
for t in FEAT:
    if t not in WON:
        raise SystemExit('gen_ag: natural wonder %s has no Wonder of Nature building in batch AB' % t)
GENERIC.sort(key=lambda e: tx(kidtxt(e, 'PrereqTech')))
STORY = {}         # feature Type -> (batch, trigger)
for b in ('AV', 'AW'):
    for t in infos(b, '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo'):
        f = leaves(t, 'FeaturesRequired', 'FEATURE_')
        if len(f) != 1 or f[0] not in FEAT:
            raise SystemExit('gen_ag: story trigger %s does not name exactly one new wonder' % kidtxt(t, 'Type'))
        STORY[f[0]] = (b, t)
SURVEY = infos('AY', '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo')
SURVEY_EV = dict((kidtxt(e, 'Type'), e) for e in infos('AY', '_CIV4EventInfos.xml', 'EventInfo'))
AGE_T = infos('AA', '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo')
AGE_E = dict((kidtxt(e, 'Type'), e) for e in infos('AA', '_CIV4EventInfos.xml', 'EventInfo'))
CIVS = infos('AP', '_CIV4CivilizationInfos.xml', 'CivilizationInfo') + infos('AQ', '_CIV4CivilizationInfos.xml', 'CivilizationInfo')
for _c in CIVS:
    if kidtxt(_c, 'bPlayable') != '1' or kidtxt(_c, 'bAIPlayable') != '1':
        raise SystemExit('gen_ag: %s is not playable by humans and AI - the Peoples page says it is' % kidtxt(_c, 'Type'))
LEADERS = dict((kidtxt(e, 'Type'), e) for e in infos('AP', '_CIV4LeaderHeadInfos.xml', 'LeaderHeadInfo') + infos('AQ', '_CIV4LeaderHeadInfos.xml', 'LeaderHeadInfo'))
AO_B = sorted(infos('AO', '_CIV4BuildingInfos.xml', 'BuildingInfo'), key=lambda e: tx(kidtxt(e, 'PrereqTech')))
AO_T = infos('AO', '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo')
AX_B = infos('AX', '_CIV4BuildingInfos.xml', 'BuildingInfo')
AX_U = sorted(infos('AX', '_CIV4UnitInfos.xml', 'UnitInfo'), key=lambda e: (tx(kidtxt(e, 'PrereqTech')), num(e, 'iCost')))
AX_T = infos('AX', '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo')
YARD = [e for e in AX_B if kidtxt(e, 'iMaxPlayerInstances') == '1']
if len(YARD) != 1:
    raise SystemExit('gen_ag: expected one national wonder (the Worldship Yard) in batch AX, found %d' % len(YARD))
YARD = YARD[0]


def python_source(path):
    with io.open(path, encoding='utf-8') as f:
        return f.read()


# the per-map share of Earth wonders (batch AY) and the discovery gold (live map script)
ATLAS_PY = python_source(os.path.join(STAGING, 'AY', 'Python', 'Contrib', 'HzAtlas.py'))
QUOTA, QUOTA_ALL = None, None
for node in ast.parse(ATLAS_PY).body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
        if node.targets[0].id == 'EARTH_QUOTA':
            QUOTA = ast.literal_eval(node.value)
        elif node.targets[0].id == 'EARTH_ALL_SIZES':
            QUOTA_ALL = ast.literal_eval(node.value)
if not QUOTA or not QUOTA_ALL:
    raise SystemExit('gen_ag: EARTH_QUOTA / EARTH_ALL_SIZES not found in HzAtlas.py')
QUOTA = sorted(QUOTA.items(), key=lambda kv: kv[1])
# integer constants of HzAtlas.py; the pacing of stories, reports and letters (round-6 review) lives there
ATLAS_CONST = {}
for node in ast.parse(ATLAS_PY).body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
        try:
            v = ast.literal_eval(node.value)
        except ValueError:
            continue
        if isinstance(v, int) and not isinstance(v, bool):
            ATLAS_CONST[node.targets[0].id] = v
STORY_PACE, AX_LETTERS, AX_HALLS = None, None, None
for node in ast.parse(ATLAS_PY).body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1:
        nm = getattr(node.targets[0], 'id', '')
        if nm == 'STORY_PACE':
            STORY_PACE = dict((p, (per, step)) for p, per, step in ast.literal_eval(node.value))
        elif nm == 'AX_LETTERS':
            AX_LETTERS = list(ast.literal_eval(node.value))
        elif nm == 'AX_HALLS':
            AX_HALLS = list(ast.literal_eval(node.value))


def pace():
    """the story pacer of HzAtlas.storyTurn. Stories and reports: cyclic slots - a trigger of a prefix may fire only on
    turns where turn % period == (rank * step) % period. Letters (AX_LETTERS, in that order): letter r may fire once
    AX_SPACING * (r + 1) turns have passed since the player's earliest Departure Hall. None if HzAtlas has no pacer."""
    if not STORY_PACE:
        return None
    for t in [x for b, x in STORY.values()] + AO_T + AX_T:
        if kidtxt(t, 'PythonCanDo') != 'hzAtlasStoryTurn':
            return None
    out = {}
    for prefix, count in (('EVENTTRIGGER_HZ_AV_', len(STORY)), ('EVENTTRIGGER_HZ_AO_', len(AO_T))):
        if prefix not in STORY_PACE:
            raise SystemExit('gen_ag: HzAtlas.STORY_PACE has no entry for %s' % prefix)
        per, step = STORY_PACE[prefix]
        slots = {}
        for r in range(count):
            slots[(r * step) % per] = slots.get((r * step) % per, 0) + 1
        out[prefix] = dict(period=per, step=step, per_turn=max(slots.values()))
    if out['EVENTTRIGGER_HZ_AO_']['per_turn'] != 1:
        raise SystemExit('gen_ag: reports can now share a turn - rewrite "N turns apart"')
    if 'EVENTTRIGGER_HZ_AX_' in STORY_PACE or not AX_LETTERS or 'AX_SPACING' not in ATLAS_CONST:
        raise SystemExit('gen_ag: the letters are no longer timed from the first departure (AX_LETTERS / AX_SPACING) - rewrite the Letters paragraph')
    if sorted(AX_LETTERS) != sorted(kidtxt(t, 'Type') for t in AX_T):
        raise SystemExit('gen_ag: HzAtlas.AX_LETTERS does not list exactly the staged letters')
    if sorted(AX_HALLS or []) != sorted(kidtxt(b, 'Type') for b in AX_B if kidtxt(b, 'iCost') == '-1'):
        raise SystemExit('gen_ag: HzAtlas.AX_HALLS does not list exactly the staged Departure Halls')
    return dict(story_window=out['EVENTTRIGGER_HZ_AV_']['period'], story_per_turn=out['EVENTTRIGGER_HZ_AV_']['per_turn'],
                report_gap=out['EVENTTRIGGER_HZ_AO_']['step'], letter_gap=ATLAS_CONST['AX_SPACING'])


PACE = pace()
m = re.search(r'self\.iFirstGold\s*=\s*(\d+)', python_source(os.path.join(MOD, 'Assets', 'Python', 'Platyping', 'NaturalWonders.py')))
if not m:
    raise SystemExit('gen_ag: iFirstGold not found in NaturalWonders.py')
FIRST_GOLD = int(m.group(1))


def size_word(t):
    return t.replace('WORLDSIZE_', '').title()


# the AV story titles live in the batch's one table (gen_av.py: story(name, era, techs, obsolete, title, ...))
AV_TITLE = {}
for node in ast.walk(ast.parse(python_source(os.path.join(STAGING, 'AV', '_work', 'gen_av.py')))):
    if isinstance(node, ast.Call) and getattr(node.func, 'id', '') == 'story' and len(node.args) >= 5:
        AV_TITLE[NW_PREFIX + ast.literal_eval(node.args[0])] = ast.literal_eval(node.args[4])
# batch AW has no story titles: these name the true story each one tells (its trigger text); checked to cover AW exactly
AW_TITLE = {
    'TYCHO': 'Surveyor 7 on the rays', 'SHACKLETON': 'The crater of endless night', 'CALORIS': 'The basin of heat',
    'MAXWELL_MONTES': 'Mountains no eye has seen', 'OLYMPUS_MONS': 'Summits above the dust storm',
    'VALLES_MARINERIS': 'The canyon named for a spacecraft', 'GREAT_RED_SPOT': 'The storm watched since 1831',
    'LOKI_PATERA': 'Linda Morabito\'s plume', 'CONAMARA_CHAOS': 'The broken ice of Europa',
    'VALHALLA': 'The great scar of Callisto', 'SATURN_HEXAGON': 'The six-sided storm', 'SHANGRI_LA': 'Dunes under the haze',
    'TIGER_STRIPES': 'Cassini flies through the spray', 'WUNDA': 'A bright ring on a dark moon',
    'GREAT_DARK_SPOT': 'The storm that went away', 'TRITON_GEYSERS': 'Plumes on a frozen moon',
    'HALLEY': 'The comet that came back', 'ARROKOTH': 'The farthest flyby'}
for t, (b, trig) in STORY.items():
    short = t[len(NW_PREFIX):]
    if b == 'AV' and t not in AV_TITLE:
        raise SystemExit('gen_ag: no title for the AV story of %s in gen_av.py' % t)
    if b == 'AW' and short not in AW_TITLE:
        raise SystemExit('gen_ag: no title for the AW story of %s (add it to AW_TITLE)' % t)
for k in AW_TITLE:
    if (NW_PREFIX + k) not in STORY or STORY[NW_PREFIX + k][0] != 'AW':
        raise SystemExit('gen_ag: AW_TITLE names %s, which has no AW story' % k)
# subjects of the outbound reports and letters (their texts have no title); checked to cover the triggers exactly
AO_TITLE = {'HELIOPAUSE': 'a Voyager crosses the heliopause', 'PLUTO_DOWNLINK': 'the last Pluto pictures come home',
            'CENSUS_OF_WORLDS': 'six thousand known planets', 'ARGUED_SIGNATURE': 'a possible sign of life, disputed',
            'CHILDS_QUESTION': 'a child asks if anyone is out there', 'PROXIMA_FLYBY': 'the Proxima b flyby',
            'CARRIER_WAVE': 'the probe found again after weeks of silence', 'HELIOSPHERE_SHAPE': 'the shape of the heliosphere',
            'BRACEWELL_NULL': 'no visitor\'s probe in any quiet orbit', 'SEEDS_RETURNED': 'seeds from the Moon after a blight',
            'ALPHA_CEN_A': 'a giant planet at Alpha Centauri A', 'VOYAGER_OVERTAKEN': 'a test sail overtakes Voyager',
            'COMET_CENSUS': 'the first census of the Oort cloud', 'ANOTHER_EARTH': 'the first face of another world',
            'BARNARD_FLYBY': 'the Barnard\'s Star flyby'}
AX_TITLE = {'FIRST_CHILD': 'the first child born under way', 'HELIOPAUSE': 'past the wind of the Sun',
            'THE_VOTE': 'a quarrel settled by vote', 'FIRST_HARVEST': 'the first harvest',
            'SUN_A_STAR': 'the day the Sun became a star', 'OLD_SONGS': 'the old songs',
            'SILENCE': 'the carrier returns after a silence', 'THE_FOCUS': 'through the lens of the Sun'}


def check_titles(table, trigs, prefix):
    have = set(kidtxt(t, 'Type')[len(prefix):] for t in trigs)
    if have != set(table):
        raise SystemExit('gen_ag: titles for %s do not match the staged triggers: missing %s, extra %s' % (
            prefix, sorted(have - set(table)), sorted(set(table) - have)))


check_titles(AO_TITLE, AO_T, 'EVENTTRIGGER_HZ_AO_')
check_titles(AX_TITLE, AX_T, 'EVENTTRIGGER_HZ_AX_')

# ------------------------------------------------------------------------------------------------ words for effects
YIELD = ('food', 'production', 'commerce')
COMMERCE = ('gold', 'research', 'culture', 'espionage')
GP_WORD = {'UNIT_SCIENTIST': 'Great Scientist', 'UNIT_ARTIST': 'Great Artist', 'UNIT_PROPHET': 'Great Prophet',
           'UNIT_GREAT_ENGINEER': 'Great Engineer', 'UNIT_MERCHANT': 'Great Merchant', 'UNIT_DOCTOR': 'Great Doctor',
           'UNIT_GREAT_STATESMAN': 'Great Statesman', 'UNIT_GREAT_GENERAL': 'Great General'}
PROP_WORD = {'PROPERTY_TOURISM': 'tourism', 'PROPERTY_EDUCATION': 'education', 'PROPERTY_DISEASE': 'disease',
             'PROPERTY_CRIME': 'crime', 'PROPERTY_AIR_POLLUTION': 'air pollution', 'PROPERTY_WATER_POLLUTION': 'water pollution'}
NOT_EFFECTS = {'Type', 'Description', 'Civilopedia', 'Strategy', 'Advisor', 'ArtDefineTag', 'MovieDefineTag', 'PrereqTech',
               'MapCategoryTypes', 'PrereqOrFeature', 'PrereqOrTerrain', 'PrereqInCityBuildings', 'iCost', 'iCostSizeModifier',
               'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier', 'iHurryCostModifier',
               'iConquestProb', 'iAsset', 'fVisibilityPriority', 'Flavors', 'ConstructSound', 'bNukeImmune', 'bNeverCapture',
               'ConstructCondition', 'ObsoleteTech', 'iMaxGlobalInstances', 'iMaxPlayerInstances',
               'ObsoletesToBuilding', 'ReplacementBuildings'}   # the replacement chains (2026-11-18): a life-cycle tag like ObsoleteTech (tools-B 2026-11-29)
TECH_LADDERS = ('TechCommerceChanges', 'TechYieldChanges', 'TechHappinessChanges', 'TechHealthChanges', 'TechSpecialistChanges')


def specialist_word(t):
    return LIVE.get('TXT_KEY_' + t) or t.replace('SPECIALIST_', '').replace('_', ' ').title()


def per(vals, words, fmt):
    return [fmt % (signed(v), w) for v, w in zip(vals, words) if v]


def effects(el, ladders=True):
    """the building's effects in words, in a fixed order; an unknown tag stops the run"""
    out = []
    for c in kids(el):
        t = ln(c)
        if t in NOT_EFFECTS or t in TECH_LADDERS or t in ('GreatPeopleUnitType', 'iGreatPeopleRateChange'):
            continue
        if t in ('YieldChanges', 'CommerceChanges'):
            out += per(ints(el, t), YIELD if t == 'YieldChanges' else COMMERCE, '%s %s')
        elif t in ('YieldModifiers', 'CommerceModifiers'):
            out += per(ints(el, t), YIELD if t == 'YieldModifiers' else COMMERCE, '%s percent %s')
        elif t in ('GlobalYieldModifiers', 'GlobalCommerceModifiers'):
            out += per(ints(el, t), YIELD if t == 'GlobalYieldModifiers' else COMMERCE, '%s percent %s in every city')
        elif t in ('YieldPerPopChanges', 'CommercePerPopChanges'):
            # hundredths per citizen of the city (as round 3's districts)
            for v, w in zip(ints(el, t), YIELD if t == 'YieldPerPopChanges' else COMMERCE):
                if v:
                    s = ('%.2f' % (abs(v) / 100.0)).rstrip('0').rstrip('.')
                    out.append('%s%s %s per citizen of the city' % ('+' if v > 0 else '-', s, w))
        elif t == 'iHappiness':
            out.append('%s happiness' % signed(num(el, t)))
        elif t == 'iGlobalHappiness':
            out.append('%s happiness in every city' % signed(num(el, t)))
        elif t == 'iHealth':
            out.append('%s health' % signed(num(el, t)))
        elif t == 'iGlobalHealth':
            out.append('%s health in every city' % signed(num(el, t)))
        elif t == 'iTradeRoutes':
            out.append('%s %s' % (signed(num(el, t)), plural(num(el, t), 'trade route')))
        elif t == 'iGlobalTradeRoutes':
            out.append('%s %s in every city' % (signed(num(el, t)), plural(num(el, t), 'trade route')))
        elif t == 'iGlobalMaintenanceModifier':
            out.append('%s percent maintenance in every city' % signed(num(el, t)))
        elif t == 'iWorkerSpeedModifier':
            out.append('workers %s percent faster' % signed(num(el, t)))
        elif t == 'iGlobalGreatPeopleRateModifier':
            out.append('%s percent Great People rate in every city' % signed(num(el, t)))
        elif t == 'iGreatGeneralRateModifier':
            out.append('%s percent Great General rate' % signed(num(el, t)))
        elif t == 'iGlobalHurryModifier':
            v = num(el, t)
            out.append('hurrying costs %d percent %s in every city' % (abs(v), 'less' if v < 0 else 'more'))
        elif t == 'iDefense':
            out.append('%s percent defence' % signed(num(el, t)))
        elif t == 'iLineOfSight':
            out.append('%s sight' % signed(num(el, t)))
        elif t == 'bProvidesFreshWater':
            if kidtxt(el, t) == '1':
                out.append('fresh water')
        elif t in ('SpecialistCounts', 'FreeSpecialistCounts'):
            for sc in kids(c):
                v = num(sc, 'iSpecialistCount') or num(sc, 'iFreeSpecialistCount')
                w = specialist_word(kidtxt(sc, 'SpecialistType'))
                out.append(('%d %s %s' % (v, w, plural(v, 'slot'))) if t == 'SpecialistCounts' else
                           ('%d free %s%s' % (v, w, 's' if v > 1 and not w.endswith('s') else '')))
        elif t == 'GlobalBuildingExtraCommerces':
            for bec in kids(c):
                bits = per(ints(bec, 'CommerceChanges'), COMMERCE, '%s %s')
                out.append('%s on every %s you own' % (' and '.join(bits), LB(kidtxt(bec, 'BuildingType'))))
        elif t == 'PropertyManipulators':
            for ps in kids(c, 'PropertySource'):
                v = num(ps, 'iAmountPerTurn')
                w = PROP_WORD.get(kidtxt(ps, 'PropertyType'))
                if w is None or not v:
                    raise SystemExit('gen_ag: %s: property source %s not put into words' % (kidtxt(el, 'Type'), kidtxt(ps, 'PropertyType')))
                cond = ''
                act = kid(ps, 'Active')
                if act is not None:
                    ids = [(x.text or '').strip() for x in act.iter() if ln(x) == 'ID']
                    if len(ids) != 1 or not ids[0].startswith('TECH_'):
                        raise SystemExit('gen_ag: %s: property condition not put into words' % kidtxt(el, 'Type'))
                    cond = ' from %s' % tech_name(ids[0])
                out.append('%s %s a turn%s' % (signed(v), w, cond))
        else:
            raise SystemExit('gen_ag: %s: tag %s is not put into words (teach effects() about it)' % (kidtxt(el, 'Type'), t))
    gp = kidtxt(el, 'GreatPeopleUnitType')
    if gp and num(el, 'iGreatPeopleRateChange'):
        v = num(el, 'iGreatPeopleRateChange')
        out.append('%d %s %s' % (v, GP_WORD.get(gp, gp), plural(v, 'point')))
    if ladders:
        techs = []
        for t in TECH_LADDERS:
            c = kid(el, t)
            if c is not None:
                for x in c.iter():
                    if ln(x) in ('TechType', 'PrereqTech') and (x.text or '').strip() not in techs:
                        techs.append((x.text or '').strip())
        if techs:
            out.append('more with %d later %s' % (len(techs), plural(len(techs), 'technology', 'technologies')))
    return out


def cls_of(el):
    if kidtxt(el, 'iMaxGlobalInstances') == '1':
        return 'World Wonder'
    if kidtxt(el, 'iMaxPlayerInstances') == '1':
        return 'National Wonder'
    return 'building'


# ------------------------------------------------------------------------------------------------ pages
PAGES = []          # [key, title, body]; titles get their numbers at the end ("Atlas n - ...")


def page(key, title, parts):
    PAGES.append([key, title, ''.join(parts)])


def page_rows(key, title, intro, rows, outro=None, title2=None, intro2=''):
    """one page, or as many as needed: rows are never split, every page stays within PAGE_LIMIT, and the pages of a
    split list are about equally long"""
    items = [''.join(intro)] + list(rows) + ([''.join(outro)] if outro else [])
    total = sum(len(x) for x in items)
    want = -(-total // PAGE_LIMIT)
    target = min(PAGE_LIMIT, -(-total // want) + 200)
    chunks, cur = [], [items[0]]
    for r in items[1:]:
        size = len(''.join(cur))
        if (size + len(r) > PAGE_LIMIT or size + len(r) // 2 > target) and len(cur) > 1:
            chunks.append(cur)
            cur = [intro2]
        cur.append(r)
    chunks.append(cur)
    for i, ch in enumerate(chunks):
        k = key if i == 0 else '%s_%d' % (key, i + 1)
        t = title if len(chunks) == 1 else '%s (%d of %d)' % (title2 or title, i + 1, len(chunks))
        PAGES.append([k, t, ''.join(ch)])


def ref(key, label=None):
    """a link to another Atlas page; the label "Atlas n" is filled in when the pages are numbered"""
    return L('CONCEPT_HZ_' + key, label or '{{N:%s}}' % key)


# terrains in plain words; the bodies of the Solar System by terrain (a terrain not listed stops the run)
EARTH_TERRAINS = set()


def terrain_word(t):
    """Earth terrains in lower case ("salt flats"); space terrains keep their proper names ("Mercury", "Martian rocky")"""
    w = txt('TXT_KEY_' + t)
    if t in EARTH_TERRAINS:
        return w.lower()
    return w[0] + w[1:].lower()


BODY = [('the Moon', ('TERRAIN_LUNAR_HIGHLAND', 'TERRAIN_LUNAR_REGOLITH')), ('Mercury', ('TERRAIN_MERCURY',)),
        ('Venus', ('TERRAIN_VENUS_HIGHLANDS',)),
        ('Mars', ('TERRAIN_MARTIAN_ROCKY', 'TERRAIN_MARTIAN_PLAINS', 'TERRAIN_MARTIAN_BARREN', 'TERRAIN_MARTIAN_DESERT')),
        ('Jupiter', ('TERRAIN_JUPITER',)), ('Io', ('TERRAIN_IO',)), ('Europa', ('TERRAIN_EUROPA',)),
        ('Callisto', ('TERRAIN_CALLISTO',)), ('Saturn', ('TERRAIN_SATURN',)), ('Titan', ('TERRAIN_TITAN',)),
        ('Enceladus', ('TERRAIN_ENCELADUS',)), ('Umbriel', ('TERRAIN_UMBRIEL',)), ('Neptune', ('TERRAIN_NEPTUNE',)),
        ('Triton', ('TERRAIN_TRITON',)),
        ('beyond Neptune', ('TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE', 'TERRAIN_KUIPER_BELT_OBJECT'))]
WATER = {'TERRAIN_COAST', 'TERRAIN_COAST_POLAR', 'TERRAIN_COAST_TROPICAL', 'TERRAIN_SEA', 'TERRAIN_SEA_POLAR',
         'TERRAIN_SEA_TROPICAL', 'TERRAIN_OCEAN', 'TERRAIN_OCEAN_POLAR', 'TERRAIN_OCEAN_TROPICAL'}


def terrains(f):
    out = []
    tb = kid(f, 'TerrainBooleans')
    for x in kids(tb):
        if kidtxt(x, 'bTerrain') == '1':
            out.append(kidtxt(x, 'TerrainType'))
    return out


for _f in EARTH:
    EARTH_TERRAINS.update(terrains(_f))
for _f in EARTH + SPACE:
    for _tag in ('bNoCity', 'bNoImprovement'):
        if kidtxt(_f, _tag) != '1':
            raise SystemExit('gen_ag: %s lacks %s 1 - the pages say no city and no improvement on a wonder' % (kidtxt(_f, 'Type'), _tag))
OLD_NW = set(t for t in R['types'] if t.startswith('FEATURE_PLATY_') and not t.startswith(NW_PREFIX))


def is_free(ev):
    """a choice with no cost at all: no negative number among its direct effect tags"""
    for c in kids(ev):
        if len(c) == 0 and ln(c) not in ('iAIValue',):
            try:
                if int((c.text or '0').strip()) < 0:
                    return False
            except ValueError:
                pass
    return True


STORY_E = {}
for _b in ('AV', 'AW'):
    for _e in infos(_b, '_CIV4EventInfos.xml', 'EventInfo'):
        STORY_E[kidtxt(_e, 'Type')] = _e
for _ft, (_b, _t) in STORY.items():
    _evs = [STORY_E[e] for e in leaves(_t, 'Events', 'EVENT_')]
    if not any(is_free(e) for e in _evs):
        raise SystemExit('gen_ag: story %s has no free choice - the Landmarks page says one always is' % kidtxt(_t, 'Type'))
    if any(kid(e, 'FeatureType') is not None or num(e, 'iFeatureChange') for e in _evs):
        raise SystemExit('gen_ag: story %s changes a feature - the Landmarks page says no choice harms the wonder' % kidtxt(_t, 'Type'))


def capital_words():
    """the start-position clean-up (CvGame::normalizeRemoveBadFeatures) removes every feature that gives neither food nor
    production from the plots around each starting position; say which wonders, old and new, survive it"""
    src = os.path.join(S, 'engine', 'c2c', 'Sources', 'CvGame.cpp')
    if os.path.exists(src):
        body = python_source(src)
        if not re.search(r'normalizeRemoveBadFeatures\(\)\s*\{.*?getYieldChange\(YIELD_FOOD\) <= 0.*?getYieldChange\(YIELD_PRODUCTION\) <= 0', body, re.S):
            raise SystemExit('gen_ag: normalizeRemoveBadFeatures no longer tests food and production - rewrite "Near a capital"')
    old_safe = []
    for p in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Terrain', '*FeatureInfos.xml')):
        for e in parse(p).iter():
            if ln(e) == 'FeatureInfo' and kidtxt(e, 'Type') in OLD_NW:
                y = (ints(e, 'YieldChanges') + [0, 0])[:2]
                if y[0] > 0 or y[1] > 0:
                    old_safe.append('%s, which gives %s' % (txt(kidtxt(e, 'Description')), 'food' if y[0] > 0 else 'production'))
    bare = [f for f in EARTH if feature_yield(f)[0] <= 0 and feature_yield(f)[1] <= 0]
    s = ('When a map is made, the game clears from the land around every starting position each feature that gives neither food '
         'nor production. That is why none of the %d older natural wonders%s is ever found right beside a capital. ' % (
             len(OLD_NW), (' (except %s)' % join_or(old_safe, 'and')) if old_safe else ''))
    if not bare:
        s += 'All %d new wonders of the Earth give food or production, so they are safe from that clean-up and may lie close to a capital.' % len(EARTH)
    else:
        s += 'The new wonders give food or production and are safe from it, except %s, which may be cleared from beside a capital like the old ones.' % (
            join_or([name_of(f) for f in bare], 'and'))
    return s


def story_shape(ft, trig):
    """'keeper': bPickCity + BuildingsRequired = exactly the wonder's own Wonder of Nature (the city that built it hears the
    story); 'plot': the first shape (bOwnPlot + the feature, no buildings: the holder of the wonder's plot). Anything
    else stops the run - the pages would not know whom the story reaches."""
    blds = leaves(trig, 'BuildingsRequired', 'BUILDING_')
    if kidtxt(trig, 'bPickCity') == '1' and blds == [kidtxt(WON[ft], 'Type')]:
        return 'keeper'
    if not blds and kidtxt(trig, 'bOwnPlot') == '1' and kidtxt(trig, 'bPickCity') != '1':
        return 'plot'
    raise SystemExit('gen_ag: story trigger %s has neither the plot shape (bOwnPlot) nor the keeper shape (bPickCity + its '
                     'Wonder of Nature in BuildingsRequired)' % kidtxt(trig, 'Type'))


SHAPES = set(story_shape(ft, trig) for ft, (b, trig) in STORY.items())
if len(SHAPES) != 1:
    raise SystemExit('gen_ag: the story triggers mix the plot and keeper shapes - the pages describe one rule')
KEEPER = SHAPES.pop() == 'keeper'


def hurry_words(els, what):
    hs = set(num(e, 'iHurryCostModifier') for e in els)
    if len(hs) != 1:
        raise SystemExit('gen_ag: %s do not share one hurry cost modifier: %s' % (what, sorted(hs)))
    h = hs.pop()
    if h == 100 or h == 0:
        return 'can be hurried as usual'
    if h % 100 == 0:
        return 'cost %d times the usual gold to hurry' % (h // 100)
    return 'cost %d percent of the usual gold to hurry' % h


def body_of(f):
    ts = terrains(f)
    for i, (body, tt) in enumerate(BODY):
        if all(t in tt for t in ts):
            return i, body
    raise SystemExit('gen_ag: the terrains %s of %s belong to no body in BODY' % (ts, kidtxt(f, 'Type')))


def feature_yield(f):
    y = (ints(f, 'YieldChanges') + [0, 0, 0])[:3]
    return y


def yield_words(y):
    return ', '.join('%s %s' % (signed(v), w) for v, w in zip(y, YIELD) if v) or 'nothing'


def feature_rules(f, space=False):
    r = []
    if kidtxt(f, 'bCountsAsPeak') == '1':
        r.append('counts as a mountain: it cannot be entered and yields nothing until you know %s' % LT('TECH_MOUNTAINEERING'))
    if kidtxt(f, 'bAddsFreshWater') == '1':
        r.append('fresh water for the land around it')
    hp = num(f, 'iHealthPercent')
    if hp:
        r.append('%s health in every city that has it among the 37 plots around it' % signed(hp // 100) if hp % 100 == 0
                 else '%s percent of a health point in every city that has it among the 37 plots around it' % signed(hp))
    if num(f, 'iDefense'):
        r.append('%s percent defence for units on it' % signed(num(f, 'iDefense')))
    if num(f, 'iTurnDamage'):
        r.append('hazard: units on it lose %d percent of their strength each turn' % num(f, 'iTurnDamage'))
    return r


def placement(f):
    ts = terrains(f)
    words = join_or([terrain_word(t) for t in ts])
    water = all(t in WATER for t in ts)
    s = words + (' (water)' if water else '')
    extra = []
    if kidtxt(f, 'bRequiresFlatlands') == '1':
        extra.append('flat land')
    if kidtxt(f, 'bNoCoast') == '1':
        extra.append('away from the coast')
    if kidtxt(f, 'bCoastalOnly') == '1':
        extra.append('beside the shore' if water else 'on the coast')
    if kidtxt(f, 'bNoRiver') == '1':
        extra.append('not beside a river')
    if extra:
        s += ', ' + ', '.join(extra)
    return s


def won_line(f):
    el = WON[kidtxt(f, 'Type')]
    return L(kidtxt(el, 'Type'), name_of(el)) + ': ' + ', '.join(effects(el)) + '.'


# ---------------------------------------------------------------- Atlas: overview
n_ev_stories = len(STORY)
n_spirits = sum(len(leaves(t, 'Events', 'EVENT_')) for t in AGE_T)
n_letters = len(AX_T)
page('ATLAS_OVERVIEW', 'A Wider World', [
    'The sixth part of the Horizons pack widens the world itself: new places on the map, new peoples, a choice that marks '
    'each age, and a slow road out of the Solar System, travelled no faster than light.', P,
    B('What there is'), NL,
    BU, '%d new natural wonders on Earth and %d in the Solar System, each with a "Wonder of Nature" building for the cities '
    'beside it (%s, %s).' % (len(EARTH), len(SPACE), ref('ATLAS_EARTH'), ref('ATLAS_SPACE')), NL,
    BU, '%d landmark buildings any city near a natural wonder can build, one true story for each new wonder (%d in all), and '
    'the Great Survey, which puts the new wonders into a game whose map has none (%s).' % (len(GENERIC), n_ev_stories, ref('ATLAS_LANDMARKS')), NL,
    BU, 'Spirit of the Age: on entering each of %d eras every civilization chooses one of three spirits (%d in all) (%s).' % (
        len(AGE_T), n_spirits, ref('ATLAS_SPIRITS')), NL,
    BU, '%d new civilizations with %d leaders (%s).' % (len(CIVS), len(LEADERS), ref('ATLAS_PEOPLES')), NL,
    BU, 'Outbound: %d World Wonders that look and listen beyond the Sun and %d reports that come back from them (%s); the Worldship '
    'Yard, %d worldships that leave for good, and %d letters from the people aboard (%s).' % (
        len(AO_B), len(AO_T), ref('ATLAS_OUTBOUND'), len(AX_U), n_letters, ref('ATLAS_WORLDSHIPS')), NL,
    P, B('Where to look'), NL,
    'Natural wonders have their own list in the Civilopedia, and each one\'s page names the buildings it allows. The new '
    'civilizations and leaders are under Civilizations and Leaders; the worldships under Units. Costs on these pages are base '
    'costs; the game scales them, and gold and culture from events, with the game speed.', P,
    B('No Events'), NL,
    'The game option No Events switches off the Spirit of the Age, the wonder stories, the reports, the letters and the Great '
    'Survey together. The natural wonders, the buildings, the peoples and the worldships themselves are not affected.'])

# ---------------------------------------------------------------- Atlas: Earth
earth_won_cost = sorted(set((kidtxt(WON[kidtxt(f, 'Type')], 'PrereqTech'), num(WON[kidtxt(f, 'Type')], 'iCost')) for f in EARTH))
if len(earth_won_cost) != 1:
    raise SystemExit('gen_ag: the Earth Wonder of Nature buildings no longer share one technology and cost: %s' % earth_won_cost)
WON_TECH, WON_COST = earth_won_cost[0]
quota_words = ', '.join('%s %d' % (size_word(k), v) for k, v in QUOTA) + ', %s: all %d' % (
    join_or([size_word(k) for k in QUOTA_ALL], 'and'), len(EARTH))
intro = [
    'A natural wonder is a place on the map, not a building. Every newly generated map gets one copy of each, on a random wild plot '
    'that suits it, if it has one: the right terrain, no resource, no other feature, and no other natural wonder within two plots. Of the %d new '
    'wonders of the Earth a map gets a random share by its size: %s. The %d wonders that were in the game before are placed as always.' % (
        len(EARTH), quota_words, len(OLD_NW)), P,
    B('Finding one'), NL,
    'The first civilization to see a natural wonder is rewarded with %d gold (scaled by game speed) for each of its players; the '
    'others hear of the find. A player who discovers one is shown its picture and then its story.' % FIRST_GOLD, P,
    B('Living beside one'), NL,
    'No city can be founded on a natural wonder and nothing can be built on its plot, but a city can work it: the plot keeps its '
    'terrain\'s yield and adds the wonder\'s own. A city that has the wonder within its work radius, on a plot that is its own or '
    'nobody\'s, can build that wonder\'s Wonder of Nature building, which needs %s and costs only %s hammers. The wonder is '
    'checked only when the building is begun: the building stays if the plot is lost later.' % (LT(WON_TECH), n(WON_COST)),
    (' Build it early: each wonder\'s story comes only to a city that has built its Wonder of Nature (%s).' % ref('ATLAS_LANDMARKS'))
    if KEEPER else '', P,
    B('Near a capital'), NL, capital_words(), P,
    B('The wonders of the Earth'), ' (where a map can put it; what it adds to its plot; special rules; its landmark)', NL]
rows = []
for f in sorted(EARTH, key=name_of):
    bits = [placement(f), 'plot ' + yield_words(feature_yield(f))] + feature_rules(f)
    rows.append(''.join([BU, B(L(kidtxt(f, 'Type'), name_of(f))), ': ', '; '.join(bits), '. ', won_line(f), NL]))
page_rows('ATLAS_EARTH', 'Wonders of Nature on Earth', intro, rows, title2='Wonders of Nature on Earth',
          intro2='The new natural wonders of the Earth, continued (see the first page for how they work).' + P)

# ---------------------------------------------------------------- Atlas: space
intro = [
    'The Solar System has wonders of its own: %d of them, on the Moon, the planets, their moons and beyond Neptune. Every new map made '
    'by the Sol map script gets all of them, one copy each, on a wild plot of the right body; the map-size share of the Earth\'s '
    'wonders does not apply to them (on the smallest maps the Moon and Mars are so small that their second wonder now and then finds '
    'no room). They are found, worked and rewarded like the wonders of the Earth: no city on the plot, the '
    'plot keeps the ground\'s own yield and adds the wonder\'s.' % len(SPACE), P,
    B('Their landmarks'), NL,
    'Each has a Wonder of Nature building of its own for a space city that has the wonder within its work radius and the colony '
    'core named below. These are ordinary buildings of the space age, sized like others of their era and leaning to research and '
    'culture; each needs a technology of its own, and they %s.' % hurry_words([WON[kidtxt(f, 'Type')] for f in SPACE],
                                                                      'the space Wonder of Nature buildings'),
    (' Unlike the cheap landmarks of the Earth they cost real work - and here too a wonder\'s story comes only to the city that '
     'has built it (%s).' % ref('ATLAS_LANDMARKS')) if KEEPER else '', P,
    B('The wonders, by body'), NL]
rows = []
for f in sorted(SPACE, key=lambda f: (body_of(f)[0], SPACE.index(f))):
    el = WON[kidtxt(f, 'Type')]
    core = leaves(el, 'PrereqInCityBuildings', 'BUILDING_')
    bi, body = body_of(f)
    where = body
    if len(BODY[bi][1]) > 1:
        where += ' (%s)' % join_or([terrain_word(t) for t in terrains(f)])
    bits = [where, 'plot ' + yield_words(feature_yield(f))] + feature_rules(f, True)
    rows.append(''.join([BU, B(L(kidtxt(f, 'Type'), name_of(f))), ': ', '; '.join(bits), '. ', L(kidtxt(el, 'Type'), name_of(el)),
                         ' - ', LT(kidtxt(el, 'PrereqTech')), ', %s hammers%s: ' % (
                             n(num(el, 'iCost')), (', needs ' + ' and '.join(LB(c) for c in core)) if core else ''),
                         ', '.join(effects(el)), '.', NL]))
page_rows('ATLAS_SPACE', 'Wonders of the Solar System', intro, rows,
          intro2='The natural wonders of the Solar System, continued.' + P)

# ---------------------------------------------------------------- Atlas: landmarks, stories, survey
n_old = len([1 for t in R['types'] if t.startswith('FEATURE_PLATY_') and not t.startswith(NW_PREFIX)])
intro = ['Besides its own Wonder of Nature, a natural wonder lets nearby cities build a line of landmarks that follows the '
         'ages: places where people come to look, paint, study and walk. Like the Wonder of Nature, each needs one of the listed '
         'wonders in the city\'s work radius, on its own or unclaimed land, when it is begun.', P, B('Landmarks'), NL]
rows = []
for el in GENERIC:
    feats = leaves(el, 'PrereqOrFeature', 'FEATURE_')
    n_new_e = len([x for x in feats if x in FEAT and FEAT[x][0] == 'AN'])
    n_new_s = len([x for x in feats if x in FEAT and FEAT[x][0] == 'AS'])
    n_other = len(feats) - n_new_e - n_new_s
    old = set(x for x in feats if x in OLD_NW)
    if n_new_s and not n_new_e and not n_other:
        where = 'near %s of the %d wonders of the Solar System' % ('any' if n_new_s == len(SPACE) else str(n_new_s), len(SPACE))
    elif n_new_e == len(EARTH) and not n_new_s and old == OLD_NW:
        where = 'near any natural wonder of the Earth, old or new'
    else:
        where = 'near any of %d listed natural wonders' % len(feats)
    end = ''
    if kidtxt(el, 'ObsoleteTech'):
        end = '; ends with %s' % LT(kidtxt(el, 'ObsoleteTech'))
    rows.append(''.join([BU, B(LB(kidtxt(el, 'Type'))), ' (%s, ' % era_name(era_idx(kidtxt(el, 'PrereqTech'))),
                         LT(kidtxt(el, 'PrereqTech')), ', %s hammers; %s%s): ' % (n(num(el, 'iCost')), where, end),
                         ', '.join(effects(el)), '.', NL]))
who = ('a city that has the wonder within reach and has built its Wonder of Nature' if KEEPER
       else 'the civilization that holds the wonder\'s plot')
if PACE:
    arrive = ('It is not drawn by chance: it comes once, to %s, when its people know the technology of the story\'s age - '
              'within %d turns of that, and never more than %d stories on one turn, so a people who keep many wonders hear '
              'them a few turns apart.' % (who, PACE['story_window'], PACE['story_per_turn']))
else:
    arrive = 'It is a random event, once, for %s, from the age named below.' % who
ANY_OBSOLETE = any(leaves(trig, 'ObsoleteTechs', 'TECH_') for b, trig in STORY.values())
if KEEPER:
    arrive += (' So to hear a wonder\'s story, build its Wonder of Nature in the city beside it: on Earth it costs only %s hammers; '
               'in space it needs its own technology and real work.' % n(WON_COST))
outro = [P, B('Voices of the wild'), NL,
         'Each new wonder has one true story, told as if it happened to your own people. ', arrive,
         ' Its choices land in %s; one choice is always free, and none harms the wonder. %s' % (
             'that city' if KEEPER else 'your city nearest to the wonder',
             'Some stories of first ascents and first descriptions stop once later ages make them absurd: a story whose age has '
             'passed does not come.' if ANY_OBSOLETE else 'No story expires: a Wonder of Nature built late, in any later age, still '
             'brings its story.'), NL]
srt = sorted(STORY.items(), key=lambda kv: (0 if kv[1][0] == 'AV' else 1, max([era_idx(t) for t in leaves(kv[1][1], 'AndPreReqs', 'TECH_')] or [0]), name_of(FEAT[kv[0]][1])))
st_rows = []
for ft, (b, trig) in srt:
    techs = leaves(trig, 'AndPreReqs', 'TECH_') + leaves(trig, 'OrPreReqs', 'TECH_')
    era = era_name(max([era_idx(t) for t in techs] or [0]))
    title = AV_TITLE[ft] if b == 'AV' else AW_TITLE[ft[len(NW_PREFIX):]]
    obs = leaves(trig, 'ObsoleteTechs', 'TECH_')
    tail = (', until %s' % ' or '.join(tech_name(t) for t in obs)) if obs else ''
    st_rows.append('%s - %s (%s%s)' % (name_of(FEAT[ft][1]), title, era, tail))
outro += ['; '.join(st_rows), '.']
sv = SURVEY[0]
sv_events = leaves(sv, 'Events', 'EVENT_')
_consts = {}
for node in ast.parse(ATLAS_PY).body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], 'id', '') in (
            'EVENT_COMMISSION', 'EVENT_RESERVES', 'RESERVE_VEGETATION', 'RESERVE_IMPROVED', 'RESERVE_SPACE', 'SPACING'):
        _consts[node.targets[0].id] = ast.literal_eval(node.value)
EV_COMMISSION = _consts.get('EVENT_COMMISSION', sv_events[0])
EV_RESERVES = _consts.get('EVENT_RESERVES')
EV_LEAVE = [e for e in sv_events if not kidtxt(SURVEY_EV[e], 'PythonCallback')]
if EV_COMMISSION not in sv_events or len(EV_LEAVE) != 1 or (EV_RESERVES and EV_RESERVES not in sv_events):
    raise SystemExit('gen_ag: the Great Survey choices no longer match HzAtlas (EVENT_COMMISSION / EVENT_RESERVES / a do-nothing choice)')
if _consts.get('SPACING') != 2:
    raise SystemExit('gen_ag: HzAtlas.SPACING is no longer 2 - the survey paragraph says "within two plots"')


def sv_name(e):
    # the option's first words (decision 35, tools/colon_fix.py: from round 13 on "... survey - new natural ...")
    return re.split(r':| - ', txt(kidtxt(SURVEY_EV[e], 'Description')))[0].rstrip('.')


def feature_word(t):
    k = 'TXT_KEY_' + t
    return (LIVE.get(k) or t.replace('FEATURE_', '').replace('_', ' ').title()).lower()


sv_text = ['Some maps have none of the new wonders - a scenario or a hand-made map, for instance. In a game on such a map the Great '
           'Survey is offered once, to a human player, at the start of a turn: should the chroniclers set the marvels travellers '
           'tell of on the maps? It offers %s choices:' % NUMWORD[len(sv_events)].lower(), NL,
           BU, B(sv_name(EV_COMMISSION)), ': every missing new wonder is placed on open land that suits it - a plot with no '
           'feature, resource, city, unit, road or improvement, and no other natural wonder within two plots: the Earth\'s up to '
           'the share of the map\'s size given on %s (counting the wonders really placed), and, on a Sol map, all %d of the Solar '
           'System. Where no open land is left anywhere, this choice is greyed out.' % (ref('ATLAS_EARTH'), len(SPACE)), NL]
def py_func(name):
    """the source of one top-level function of HzAtlas.py (to read which rules it applies)"""
    m = re.search(r'\ndef %s\(.*?(?=\ndef |\Z)' % name, ATLAS_PY, re.S)
    if not m:
        raise SystemExit('gen_ag: HzAtlas.%s not found - the reserve rules on the Landmarks page cannot be read' % name)
    return m.group(0)


if EV_RESERVES:
    veg = _consts.get('RESERVE_VEGETATION', ())
    _rsv = py_func('_reservable')
    # RESERVE_SPACE switches space wonders in or out (HzAtlas._reservable: EARTH_NAMES or (RESERVE_SPACE and SPACE_NAMES))
    if 'RESERVE_SPACE' not in _consts or 'RESERVE_SPACE' not in _rsv:
        raise SystemExit('gen_ag: HzAtlas.RESERVE_SPACE is missing or no longer used by _reservable - rewrite the reserves bullet')
    space_reserves = bool(_consts['RESERVE_SPACE'])
    if 'EARTH_NAMES' not in _rsv:
        raise SystemExit('gen_ag: HzAtlas._reservable no longer serves the Earth wonders - rewrite the reserves bullet')
    personal = 'GAMEOPTION_MAP_PERSONALIZED' in py_func('_personalised') and '_personalised()' in py_func('_reserveScan')
    # the reserves choice's own help line says whether a reserve may lie in another nation's land
    anywhere = 'another nation' in TEXT.get('TXT_KEY_EVENT_HZ_GREAT_SURVEY_3_HELP', '')
    sv_text += [BU, B(sv_name(EV_RESERVES)), ': the same, but a wonder %sthat finds no open land may take a reserve: a plot '
                '%swith plain vegetation (%s)%s. The %s, roads stay. A reserve is never a resource, a city, a plot with units, a '
                'peak, a fort or other improvement that acts as a city, or a goody hut; other features (ancient forest, flood '
                'plains, oases, reefs, ice and the like) are never touched, and %s.%s%s' % (
                    '' if space_reserves else 'of the Earth ',
                    'in your land or another nation\'s ' if anywhere else '',
                    join_or([feature_word(f) for f in veg]),
                    ', an improvement and / or a road' if _consts.get('RESERVE_IMPROVED') else ' and / or a road',
                    'improvement is removed and the woods are cleared' if _consts.get('RESERVE_IMPROVED') else 'woods are cleared',
                    'plots without an improvement are used first' if _consts.get('RESERVE_IMPROVED') else 'no improvement is taken',
                    '' if space_reserves else ' Space wonders never take reserves.',
                    (' With the game option %s on, no wooded plot is used at all (clearing it could erase a landmark of that '
                     'map): only plots with an improvement or a road and no vegetation can become reserves.' % txt('TXT_KEY_GAMEOPTION_MAP_PERSONALIZED'))
                    if personal else ''), NL]
sv_text += [BU, B(sv_name(EV_LEAVE[0])), ': nothing happens.', NL,
            'Wonders in lands you know are named to you at once; the others reveal themselves, with the usual reward, to whoever finds '
            'them. The answer holds for the whole world: with several human players, the first one asked decides for all, and the '
            'question is never asked again in that game - nor in any game whose map already has one of the new wonders. Computer '
            'players never answer it. On a scenario map or in a game that has run for a long time most land is already improved, '
            'settled or crossed by roads, so the first choice may find room for only a part of the wonders%s. %s' % (
                ' - that is what the reserves are for' if EV_RESERVES else ', mostly on wild land and on water',
                'A wonder placed late brings its story only if the story\'s age has not yet passed (see above).' if ANY_OBSOLETE
                else 'A wonder placed late still brings its story, to the city that builds its Wonder of Nature.')]
outro += [P, B('The Great Survey'), NL] + sv_text
_cut = outro.index(B('The Great Survey')) - 1      # the stories and the survey are separate blocks, so a split can fall between them
page_rows('ATLAS_LANDMARKS', 'Landmarks, Stories and the Great Survey', intro, rows + [''.join(outro[:_cut]), ''.join(outro[_cut:])],
          intro2='Landmarks, stories and the Great Survey, continued.' + P)

# ---------------------------------------------------------------- Atlas: Spirit of the Age
rows = []
gateways = []
SPIRIT_ENDS = []
for t in sorted(AGE_T, key=lambda t: era_idx(leaves(t, 'OrPreReqs', 'TECH_')[0])):
    gw = leaves(t, 'OrPreReqs', 'TECH_')
    if len(gw) != 1:
        raise SystemExit('gen_ag: %s has %d gateway techs' % (kidtxt(t, 'Type'), len(gw)))
    gateways.append(gw[0])
    sp = []
    ends = []
    for e in leaves(t, 'Events', 'EVENT_'):
        b = kidtxt(AGE_E[e], 'Building')
        el = BLD[b]
        fx = effects(el)
        sp.append('%s %s' % (B(LB(b)), ', '.join(fx)))
        ends.append(kidtxt(el, 'ObsoleteTech'))
    if len(set(ends)) == 1:
        end = ('ends with %s' % LT(ends[0])) if ends[0] else 'never ends'
    else:
        end = 'ends: ' + ', '.join((tech_name(x) if x else 'never') for x in ends)
    rows.append(''.join([BU, B(era_name(era_idx(gw[0]))), ' (asked on learning ', LT(gw[0]), '; ', end, '): ', '; '.join(sp), '.', NL]))
    SPIRIT_ENDS.append((era_name(era_idx(gw[0])), sorted(set(ends))))
# the sentence "lasts its own era and the next" must be true: every ending technology is the gateway two eras on
for i, (era, ends) in enumerate(SPIRIT_ENDS):
    if ends != [''] and (i + 2 >= len(gateways) or ends != [gateways[i + 2]]):
        raise SystemExit('gen_ag: the %s spirits end with %s, not with the gateway two eras later - rewrite the page' % (era, ends))
forever = [era for era, ends in SPIRIT_ENDS if ends == ['']]
intro = ['A new age asks a people what it values. On the first turn a civilization knows the technology that opens an era, it '
         'chooses one of three spirits for that age. The choice is free; the three are always different kinds of strength. Human '
         'and computer players alike choose (the computer at random).', P,
         B('How a spirit works'), NL,
         BU, 'The spirit is a building that appears in your capital. Its effect reaches every city of your civilization.', NL,
         BU, 'It lasts its own era and the next. When you learn the technology that opens the era after that, the spirit ends and '
         'its building is removed. The %s spirits never end.' % join_or(forever, 'and'), NL,
         BU, 'It stays in the city that was the capital on the day it was chosen; moving the palace does not move it. If that city '
         'changes hands - conquered, traded, or turned by culture, even if you win it back - the spirit is gone for good. Guard it.', NL,
         BU, 'A spirit is chosen on entering an era, once. An era passed within a single turn (two opening technologies at once) '
         'gives no spirit. A game begun in a later era is asked about its starting era only.', P,
         B('The spirits'), NL]
page_rows('ATLAS_SPIRITS', 'Spirit of the Age', intro, rows, intro2='The spirits, continued.' + P)

# ---------------------------------------------------------------- Atlas: peoples
rows = []
for c in CIVS:
    cities = leaves(c, 'Cities')
    if not cities:
        raise SystemExit('gen_ag: %s has no cities' % kidtxt(c, 'Type'))
    cap = txt(cities[0]) if cities[0].startswith('TXT_KEY') else cities[0]
    lds = [x for x in leaves(c, 'Leaders', 'LEADER_')]
    lb = []
    for l in lds:
        el = LEADERS[l]
        traits = []
        for tr in leaves(el, 'Traits', 'TRAIT_'):
            base = re.sub(r'\d+$', '', tr)
            if base not in traits:
                traits.append(base)
        civic = leaves(el, 'FavoriteCivic', 'CIVIC_') or ([kidtxt(el, 'FavoriteCivic')] if kidtxt(el, 'FavoriteCivic') else [])
        lb.append('%s (%s; favourite civic %s)' % (B(L(l, name_of(el))), ', '.join(txt('TXT_KEY_' + x) for x in traits),
                                                   ', '.join(L(x, txt('TXT_KEY_' + x)) for x in civic if x and x != 'NONE') or 'none'))
    rows.append(''.join([BU, B(L(kidtxt(c, 'Type'), name_of(c))), ', capital %s, %d city names. ' % (cap, len(cities)), '; '.join(lb), '.', NL]))
intro = ['%d peoples join the game, each with its own leaders, city names, colours, flag and music: %s. They can be chosen when '
         'a new game is set up, like any other civilization, and computer players may lead them. The Civilopedia tells each '
         'people\'s history and each leader\'s life.' % (
             len(CIVS), join_or([txt(kidtxt(c, 'ShortDescription')) for c in CIVS], 'and')), P,
         B('The peoples and their leaders'), ' (traits as the game names them; positive and negative traits are listed together)', NL]
page_rows('ATLAS_PEOPLES', 'New Peoples', intro, rows, intro2='The new peoples, continued.' + P)


# ---------------------------------------------------------------- Atlas: outbound wonders and reports
def where_of(el):
    w = []
    cats = leaves(el, 'MapCategoryTypes', 'MAPCATEGORY_')
    core = leaves(el, 'PrereqInCityBuildings', 'BUILDING_')
    if core:
        w.append('a city with ' + ' and '.join(LB(x) for x in core))
    elif cats:
        w.append('a city of the ' + join_or([c.replace('MAPCATEGORY_', '').lower().replace('_', ' ') for c in cats]) + ' map')
    ters = leaves(el, 'PrereqOrTerrain', 'TERRAIN_')
    feats = leaves(el, 'PrereqOrFeature', 'FEATURE_')
    if ters:
        w.append(join_or([terrain_word(t) for t in ters]) + ' in its work radius')
    if feats:
        w.append(join_or([txt('TXT_KEY_' + f).lower() if f.startswith('FEATURE_') and ('TXT_KEY_' + f) in LIVE else name_of(FEAT[f][1]) for f in feats]) + ' in its work radius')
    return '; '.join(w)


rows = []
for el in AO_B:
    rows.append(''.join([BU, B(LB(kidtxt(el, 'Type'))), ' (%s, ' % cls_of(el), LT(kidtxt(el, 'PrereqTech')), ', %s hammers; %s): ' % (
        n(num(el, 'iCost')), where_of(el)), ', '.join(effects(el)), '.', NL]))
rep = {}
for t in AO_T:
    bs = leaves(t, 'BuildingsRequired', 'BUILDING_')
    if len(bs) != 1:
        raise SystemExit('gen_ag: report %s needs %d wonders' % (kidtxt(t, 'Type'), len(bs)))
    rep.setdefault(bs[0], []).append(t)
rep_rows = []
for b in sorted(rep, key=lambda b: min(tx(t) for x in rep[b] for t in leaves(x, 'AndPreReqs', 'TECH_'))):
    items = []
    for t in sorted(rep[b], key=lambda x: tx(leaves(x, 'AndPreReqs', 'TECH_')[0])):
        items.append('%s (after %s)' % (AO_TITLE[kidtxt(t, 'Type')[len('EVENTTRIGGER_HZ_AO_'):]],
                                        ' and '.join(LT(x) for x in leaves(t, 'AndPreReqs', 'TECH_'))))
    rep_rows.append(''.join([BU, LB(b), ': ', '; '.join(items), '.', NL]))
AO_E = infos('AO', '_CIV4EventInfos.xml', 'EventInfo')
if any(num(e, 'iGold') < 0 for e in AO_E):
    raise SystemExit('gen_ag: a report choice now costs gold - the Outbound page says none does')
classes = sorted(set(cls_of(e) for e in AO_B))
intro = ['There is no faster-than-light travel in this game: the stars are reached by looking, by probes that take decades, and by '
         'people who leave and never come back. %s new %ss look and reach outward. Each must stand where the real thing would: '
         'on the Moon, in Earth orbit, or in a deep-space colony with the right body in its work radius (see each one\'s needs). '
         'They %s.' % (cap_num(len(AO_B)), ' and '.join(classes), hurry_words(AO_B, 'the outbound wonders')), P, B('The wonders'), NL]
if PACE:
    rep_when = ('Years after a wonder is built, the news comes back. It is not drawn by chance: each report comes once, to the '
                'civilization that owns its wonder, when it knows the technology named, and a civilization that qualifies for several '
                'hears them %d turns apart.' % PACE['report_gap'])
else:
    rep_when = ('Years after a wonder is built, the news comes back: a random event, once, for the civilization that owns the '
                'wonder, when it knows the technology named.')
outro = [P, B('Reports from beyond'), NL, rep_when,
         ' It lands in the wonder\'s city and offers three different rewards; none of them costs gold. Some reports hang on wonders '
         'that were already in the game.', NL] + rep_rows
page_rows('ATLAS_OUTBOUND', 'Looking Outward', intro, rows, outro, intro2='Looking outward, continued.' + P)


# ---------------------------------------------------------------- Atlas: worldships
def ship_numbers(u):
    """citizens taken, citizens that must stay, the hall, culture: read from the unit's Depart outcome and its Python"""
    py = ''.join((x.text or '') for x in u.iter() if ln(x) == 'Python')
    m1 = re.search(r'city\.changePopulation\(-(\d+)\)', py)
    m2 = re.search(r'city\.getPopulation\(\)\s*-\s*(\d+)\s*>=\s*(\d+)', py)
    m3 = re.search(r"getInfoTypeForString\('(BUILDING_HZ_DEPARTURE_\w+)'\)", py)
    if not (m1 and m2 and m3) or m1.group(1) != m2.group(1):
        raise SystemExit('gen_ag: cannot read the Depart numbers of %s' % kidtxt(u, 'Type'))
    for call, words in (('setFood', 'keeps only part of its food store'), ('changeHappinessTimer', 'a celebration begins'),
                        ('addMessage', 'every other civilization hears the news'), ('isOccupation', 'not while occupied')):
        if call not in py:
            raise SystemExit('gen_ag: %s: Depart no longer calls %s - the page says "%s"' % (kidtxt(u, 'Type'), call, words))
    culture = 0
    for o in u.iter():
        if ln(o) == 'Outcome':
            cm = kid(o, 'Commerces')
            if cm is not None:
                vals = kids(cm)
                if len(vals) > 2:
                    k = [x for x in vals[2].iter() if ln(x) == 'Constant']
                    culture = int(((k[0].text if k else vals[2].text) or '0').strip())
    return int(m1.group(1)), int(m2.group(2)), m3.group(1), culture


gate = None
cc = kid(YARD, 'ConstructCondition')
if cc is not None:
    for g in cc.iter():
        if ln(g) == 'Greater' and kidtxt(g, 'AttributeType') == 'ATTRIBUTE_POPULATION':
            gate = int(kidtxt(g, 'Constant', '0'))
if gate is None:
    raise SystemExit('gen_ag: the Worldship Yard has no population gate')
hurry = num(YARD, 'iHurryCostModifier')
if set(leaves(YARD, 'MapCategoryTypes', 'MAPCATEGORY_')) != set(['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']):
    raise SystemExit('gen_ag: the Worldship Yard map categories changed - the page says only an orbital city can build it')
if set(num(u, 'iHurryCostModifier') for u in AX_U) != set([hurry]) or hurry % 100:
    raise SystemExit('gen_ag: the worldships and the yard no longer share one hurry modifier in whole hundreds')
for u in AX_U:
    # "computer players never build them" rests on AX's finding that AI_unitValue gives a MERCHANT-only unit 0
    if kidtxt(u, 'DefaultUnitAI') != 'UNITAI_MERCHANT' or leaves(u, 'UnitAIs', 'UNITAI_') != ['UNITAI_MERCHANT'] or kidtxt(u, 'iMaxGlobalInstances') != '1':
        raise SystemExit('gen_ag: %s is no longer a world unit with only UNITAI_MERCHANT - the Worldships page is wrong' % kidtxt(u, 'Type'))
SHIPS = [ship_numbers(u) for u in AX_U]
STAY = set(s[1] for s in SHIPS)
if len(STAY) != 1:
    raise SystemExit('gen_ag: the worldships keep different numbers of citizens: %s' % sorted(STAY))
STAY = STAY.pop()
CUL = sorted(s[3] for s in SHIPS)
# round 3's liners (batch OU) that settle passengers into an existing orbital city: name and number, from their help text
OU_TEXT = load_text(os.path.join(STAGING, 'OU'))
LINERS = []
for u in infos('OU', '_CIV4UnitInfos.xml', 'UnitInfo'):
    m = re.search(r'the city gains (\d+) population', OU_TEXT.get(kidtxt(u, 'Help'), ''))
    if m:
        LINERS.append((kidtxt(u, 'Type'), OU_TEXT.get(kidtxt(u, 'Description')) or LIVE.get(kidtxt(u, 'Description')) or kidtxt(u, 'Type'), int(m.group(1))))
AX_E = dict((kidtxt(e, 'Type'), e) for e in infos('AX', '_CIV4EventInfos.xml', 'EventInfo'))
for t in AX_T:
    if not any(is_free(AX_E[e]) for e in leaves(t, 'Events', 'EVENT_')):
        raise SystemExit('gen_ag: letter %s has no free choice - the Worldships page says one always is' % kidtxt(t, 'Type'))
parts = ['A worldship is a city in a hull, bound for another star, that will not arrive for centuries. Nobody aboard will see the '
         'end of the voyage, and nobody comes back.', P,
         B(LB(kidtxt(YARD, 'Type'))), ' (%s, ' % cls_of(YARD), LT(kidtxt(YARD, 'PrereqTech')),
         ', %s hammers): only an orbital city can build it, and only while it has more than %d citizens. It gives %s. It is never '
         'captured: if its city falls, the yard is destroyed.' % (n(num(YARD, 'iCost')), gate, ', '.join(effects(YARD))), P,
         B('The %s worldships' % cap_num(len(AX_U)).lower()), NL,
         'Each is built in the yard\'s city and can be built only ONCE in the whole game, by anybody: once a ship of that name has been '
         'built, no one can build it again, even after it has left or been lost.%s Computer players never build them.' % (
             ' While one is built the city\'s surplus food goes into its stores instead of growth.' if all(kidtxt(u, 'bFood') == '1' for u in AX_U)
             else ''), NL,
         'Gold can still hurry a ship, at %d times the usual price; in a very rich empire that price is no obstacle. The real gates '
         'are the technologies and the size of the city.' % (hurry // 100), NL]
for u, (take, stay, hall, cul) in zip(AX_U, SHIPS):
    parts += [BU, B(L(kidtxt(u, 'Type'), name_of(u))), ' (', LT(kidtxt(u, 'PrereqTech')), ', %s hammers): takes %d citizens; the city '
              'must have at least %d. Its hall, %s: %s.' % (n(num(u, 'iCost')), take, take + stay, LB(hall), ', '.join(effects(BLD[hall]))), NL]
parts += [P, B('Depart'), NL,
          'In the yard\'s city, a ship can Depart: its citizens leave for good (at least %d always stay), the city keeps only part of '
          'its food store, a celebration begins, the city gains %s to %s culture by ship (scaled by game speed), the ship\'s Departure '
          'Hall rises there, and every other civilization hears the news. A hall is never captured: if its city falls, the hall is '
          'lost, and since its ship can never be built again, it is lost for ever. A city cannot send a ship while it is in disorder '
          'or occupied.' % (STAY, n(CUL[0]), n(CUL[-1]))]
if LINERS:
    parts += [' To fill the city again, the liners of the orbital age bring newcomers from Earth: %s.' % join_or(
        ['%s (%d citizens)' % (L(t, nm), v) for t, nm, v in LINERS], 'or')]
if PACE:
    letters_when = ('They are not drawn by chance: a civilization receives each letter once, in the order of the voyage as '
                    'listed - the first %d turns after its first ship departs, each of the others %d turns after the one '
                    'before. They come to a city with a Departure Hall.' % (PACE['letter_gap'], PACE['letter_gap']))
else:
    letters_when = 'Each is a random event, once, in a city with a Departure Hall.'
parts += [P, B('Letters'), NL,
          'Messages come back from the ships for years, each delayed by the time light takes to cross the growing distance: %s. %s '
          'Each offers three choices, of which one is always free.' % ('; '.join(
              AX_TITLE[t[len('EVENTTRIGGER_HZ_AX_'):]] for t in (AX_LETTERS if PACE else [kidtxt(x, 'Type') for x in AX_T])), letters_when)]
page('ATLAS_WORLDSHIPS', 'Worldships', parts)

# ---------------------------------------------------------------- numbering
for i, p in enumerate(PAGES, 1):
    p[1] = 'Atlas %d - %s' % (i, p[1])
NUM = dict((p[0], p[1].split(' - ')[0]) for p in PAGES)
for p in PAGES:
    p[2] = re.sub(r'\{\{N:(\w+)\}\}', lambda m: NUM[m.group(1)], p[2])
    if len(p[2]) > PAGE_LIMIT + 4000:
        raise SystemExit('gen_ag: page %s is %d characters long' % (p[0], len(p[2])))

# ---------------------------------------------------------------- hints, names
HINTS = json.load(io.open(os.path.join(WORK, 'hints_AG.json'), encoding='utf-8')) if os.path.exists(os.path.join(WORK, 'hints_AG.json')) else []


def clean(s):
    try:
        s.encode('ascii')
    except UnicodeEncodeError as e:
        raise SystemExit('non-ASCII text: %r' % s[max(0, e.start - 30):e.start + 30])
    if '%' in s:
        raise SystemExit('percent sign in guide text: %r' % s[max(0, s.index('%') - 40):s.index('%') + 20])
    return s.replace('&', 'and').replace('<', '(').replace('>', ')')


def main():
    os.makedirs(OUT_M, exist_ok=True)
    os.makedirs(OUT_T, exist_ok=True)
    c = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch AG: player guide to round 6 "Atlas" (Civilopedia, Concepts). Generated by tools/gen_ag.py -->',
         '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         '\t<NewConceptInfos>']
    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for key, title, body in PAGES:
        c += ['\t\t<NewConceptInfo>', '\t\t\t<Type>CONCEPT_HZ_%s</Type>' % key, '\t\t\t<Description>TXT_KEY_CONCEPT_HZ_%s</Description>' % key,
              '\t\t\t<Civilopedia>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Civilopedia>' % key, '\t\t</NewConceptInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s</Tag>' % key, '\t\t<English>%s</English>' % clean(title), '\t</TEXT>',
              '\t<TEXT>', '\t\t<Tag>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Tag>' % key, '\t\t<English>%s</English>' % clean(body), '\t</TEXT>']
    c += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    h = ['<?xml version="1.0"?>', '<!-- Horizons module, batch AG: loading-screen hints of round 6 "Atlas". Generated by tools/gen_ag.py -->',
         '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<HintInfos>']
    for i, s in enumerate(HINTS, 1):
        h += ['\t\t<HintInfo>', '\t\t\t<Description>TXT_KEY_HZ_ATLAS_HINT_%d</Description>' % i, '\t\t</HintInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_HZ_ATLAS_HINT_%d</Tag>' % i, '\t\t<English>%s</English>' % clean(s), '\t</TEXT>']
    h += ['\t</HintInfos>', '</Civ4Hints>', '']
    t += ['</Civ4GameText>', '']
    gp_path = os.path.join(WORK, 'gp_names_AG.tsv')
    gp = list(csv.DictReader(io.open(gp_path, encoding='utf-8'), delimiter='\t')) if os.path.exists(gp_path) else []
    by_unit = {}
    for r in gp:
        key = 'TXT_KEY_GREAT_PERSON_HZ_' + re.sub(r'[^A-Z0-9]+', '_', r['name'].upper()).strip('_')
        by_unit.setdefault(r['unit_type'], []).append(key)
        t[-2:-2] = ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % clean(r['name']), '\t</TEXT>']
    if not set(by_unit) <= set(GP_UNITS):
        raise SystemExit('gen_ag: unknown great-person unit types %s' % sorted(set(by_unit) - set(GP_UNITS)))
    if gp:
        u = ["<?xml version='1.0' encoding='UTF-8'?>",
             '<!-- Horizons module, batch AG: great-person names of naturalists, explorers, guides, planetary scientists and of the new peoples of round 6.',
             '     Merge entries (Type + UniqueNames + restated FormationType) exactly as zDepend_Horizons_PJ_CIV4UnitInfos.xml. Generated by tools/gen_ag.py -->',
             '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
        for unit in GP_UNITS:
            if unit in by_unit:
                u += ['\t\t<UnitInfo>', '\t\t\t<Type>%s</Type>' % unit, '\t\t\t<UniqueNames>']
                u += ['\t\t\t\t<UniqueName>%s</UniqueName>' % k for k in by_unit[unit]]
                u += ['\t\t\t</UniqueNames>', '\t\t\t<FormationType>FORMATION_TYPE_DEFAULT</FormationType>', '\t\t</UnitInfo>']
        u += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
        io.open(os.path.join(OUT_M, 'zDepend_Horizons_AG_CIV4UnitInfos.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(u))
        print('wrote zDepend_Horizons_AG_CIV4UnitInfos.xml: %d great-person names' % len(gp))
    for path, lines in ((os.path.join(OUT_M, 'Horizons_AG_CIV4NewConceptInfos.xml'), c), (os.path.join(OUT_M, 'Horizons_AG_CIV4Hints.xml'), h),
                        (os.path.join(OUT_T, 'Horizons_AG_CIV4GameText.xml'), t)):
        io.open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines))
        print('wrote', os.path.relpath(path, S))
    for key, title, body in PAGES:
        print('  %-28s %-52s %6d chars' % (key, title, len(body)))
    print('%d pages, %d hints, %d names; Earth wonders %d, space wonders %d, landmarks %d, stories %d, spirits %d, civs %d, leaders %d, '
          'outbound wonders %d, reports %d, worldships %d, letters %d' % (
              len(PAGES), len(HINTS), len(gp), len(EARTH), len(SPACE), len(GENERIC), len(STORY), n_spirits, len(CIVS), len(LEADERS),
              len(AO_B), len(AO_T), len(AX_U), len(AX_T)))


if __name__ == '__main__':
    main()
