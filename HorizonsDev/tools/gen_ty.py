# -*- coding: utf-8 -*-
"""Generates batch TY: the in-game guide to round 7 "Tapestry" (Civilopedia, Concepts, "Tapestry 1" ... "Tapestry n"),
its loading-screen hints and the great-people names of the round.

    python tools/gen_ty.py            (no arguments; tools/assemble.py runs it the same way)

Reads, AT RUN TIME, everything it describes:
    content/r7/TECH_PLAN_R7.tsv, THREADS_R7.tsv, weave/columns.tsv, tech_graph.tsv (through tools/hz_r7.py)
    content/r7/names_existing_r7.tsv          display names of live Types; names already in the game
    content/r7/rehome_accepted.tsv            the accepted re-homes (if it does not exist: every batch's rehome_<B>.tsv,
                                              rows of kind building / unit only)
    staging/<thread>/  techs_<B>.tsv, Horizons_<B>_CIV4BuildingInfos.xml (+ UnitInfos), GameText, gp_names_<B>.tsv,
                       hints_<B>.json                                         (the 19 threads TL ... TD)
    staging/TV, TI     civics and the two new civic categories
    staging/TR         map resources, the improvements that work them, the buildings that use them
    staging/ZA ZB ZC   the stories (triggers; titles from each batch's generator table, _work/gen_z?.py)
    staging/TX         Python/Contrib/HzTapestry.py and its event texts (the Old Books, the Prospectors, the pacer)
and writes
    staging/TY/Modules/Horizons/Horizons_TY_CIV4NewConceptInfos.xml
    staging/TY/Modules/Horizons/Horizons_TY_CIV4Hints.xml
    staging/TY/Modules/Horizons/zDepend_Horizons_TY_CIV4UnitInfos.xml   (great-person names, merge entries as round 6)
    staging/TY/XML/GameText/Modules/Horizons/Horizons_TY_CIV4GameText.xml
    staging/TY/notes_TY.md                                               (counts of this run, names left out and why)
Nothing is copied from the staged files into this script: names, numbers and effects are read every run. Effects of
buildings and civics are put into words by two renderers (b_effects(), c_effects()); a tag they do not know stops the
run, so a change in a batch can never be silently left out. Each file is read once; a file that cannot be read (for
instance while its own generator rewrites it) stops the run with a message naming it.
"""
import ast, collections, glob, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r7      # noqa: E402  the round's shared tables (plan, graph, batch registry)

HZ = os.path.dirname(HERE)
STAGING = os.path.join(HZ, 'staging')
R7 = hz_r7.R7
TY = os.path.join(STAGING, 'TY')
OUT_M = os.path.join(TY, 'Modules', 'Horizons')
OUT_T = os.path.join(TY, 'XML', 'GameText', 'Modules', 'Horizons')
PAGE_LIMIT = 8000           # characters of one page body, as round 6 (rounds 3-5 shipped 1,000-12,600)
TITLE = 'Tapestry'
THREADS = list(hz_r7.THREADS)
STORY_BATCHES = list(hz_r7.STORY_BATCHES)
R7_BATCHES = [b for b in hz_r7.BATCHES if b != 'TY']
GP_UNITS = ('UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_GREAT_ENGINEER', 'UNIT_DOCTOR', 'UNIT_ARTIST', 'UNIT_PROPHET',
            'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
            'UNIT_GREAT_DETECTIVE')
ERA_NAME = {'C2C_ERA_PREHISTORIC': 'Prehistoric', 'C2C_ERA_ANCIENT': 'Ancient', 'C2C_ERA_CLASSICAL': 'Classical',
            'C2C_ERA_MEDIEVAL': 'Medieval', 'C2C_ERA_RENAISSANCE': 'Renaissance', 'C2C_ERA_INDUSTRIAL': 'Industrial',
            'C2C_ERA_ATOMIC': 'Atomic', 'C2C_ERA_INFORMATION': 'Information', 'C2C_ERA_NANOTECH': 'Nanotech',
            'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar'}


def die(msg):
    raise SystemExit('gen_ty: ' + msg)


# ------------------------------------------------------------------------------------------------ reading, once each
def rel(p):
    return os.path.relpath(p, HZ)


def parse(path):
    try:
        return etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()
    except Exception as e:
        die('cannot read %s (%s) - is its generator rewriting it right now? Run again when it is done.' % (rel(path), e))


def read_file(path):
    try:
        with io.open(path, encoding='utf-8-sig') as f:
            return f.read()
    except Exception as e:
        die('cannot read %s (%s)' % (rel(path), e))


def read_tsv(path):
    try:
        return hz_r7.read_tsv(path)
    except Exception as e:
        die('cannot read %s (%s)' % (rel(path), e))


def read_json(path):
    try:
        return json.loads(read_file(path))
    except SystemExit:
        raise
    except Exception as e:
        die('cannot read %s as JSON (%s)' % (rel(path), e))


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


def ints(el, block):
    c = kid(el, block) if isinstance(block, str) else block
    if c is None:
        return []
    out = []
    for x in kids(c):
        try:
            out.append(int((x.text or '0').strip()))
        except ValueError:
            out.append(0)
    return out


def leaves(el, block, prefix=''):
    c = kid(el, block)
    if c is None:
        return []
    return [(x.text or '').strip() for x in c.iter() if ln(x) is not None and len(x) == 0
            and (x.text or '').strip() and (x.text or '').strip().startswith(prefix)]


def staged_files(batch, suffix):
    d = os.path.join(STAGING, batch, 'Modules', 'Horizons')
    return sorted(p for p in glob.glob(os.path.join(d, '*' + suffix))
                  if not os.path.basename(p).lower().startswith('zdepend'))


def infos(batch, suffix, node):
    out = []
    for p in staged_files(batch, suffix):
        out += [e for e in parse(p).iter() if ln(e) == node]
    return out


def load_text(root):
    text = {}
    for base, dirs, files in os.walk(root):
        for f in sorted(files):
            if f.lower().endswith('.xml') and 'gametext' in f.lower():
                for t in parse(os.path.join(base, f)).iter():
                    if ln(t) == 'TEXT':
                        tag, en = kidtxt(t, 'Tag'), kid(t, 'English')
                        if tag and en is not None:
                            text[tag] = (en.text or '').strip()
    return text


# ------------------------------------------------------------------------------------------------ the plan and the tree
PLAN, _problems = hz_r7.load_plan()
if _problems:
    die('the plan has problems: %s' % '; '.join(_problems[:5]))
if not hz_r7.plan_is_final() or any(t['state'] != 'final' for t in PLAN.values()):
    die('TECH_PLAN_R7.tsv is not final (%d rows)' % len(PLAN))
try:
    GRAPH = hz_r7.load_graph()
except Exception as _e:
    die('cannot read %s (%s)' % (rel(hz_r7.GRAPH), _e))
INSERTED = hz_r7.inserted_columns()
if not INSERTED or len(INSERTED) != len(read_tsv(hz_r7.COLUMNS)[1]):
    die('cannot read the inserted columns from %s' % rel(hz_r7.COLUMNS))
_th_head, _th_rows = read_tsv(os.path.join(R7, 'THREADS_R7.tsv'))
THREAD_ROW = dict((r['batch'], r) for r in _th_rows)
for b in THREADS:
    if b not in THREAD_ROW:
        die('THREADS_R7.tsv has no row for thread %s' % b)

# names of the live game; names already taken (great people); rows written by round-7 batches are left out so that a
# table rebuilt after the round is installed does not count the round against itself
NAMES, NAME_KIND, TAKEN_NAMES, TAKEN_KEYS = {}, {}, {}, set()
_ne = os.path.join(R7, 'names_existing_r7.tsv')
_ne_head, _ne_rows = read_tsv(_ne)
for r in _ne_rows:
    if r.get('hz_batch', '') in hz_r7.BATCHES:
        continue
    kind, typ, nm = r.get('kind', ''), r.get('type', ''), r.get('name', '')
    if typ and nm:
        NAMES.setdefault(typ, nm)
        NAME_KIND.setdefault(typ, kind)
        TAKEN_NAMES.setdefault(re.sub(r'[^a-z0-9]', '', nm.lower()), (kind, typ))
    if kind == 'greatperson-name':
        TAKEN_KEYS.add(typ)
if not NAMES:
    die('%s is empty' % rel(_ne))

TEXT = {}
for b in R7_BATCHES:
    TEXT.update(load_text(os.path.join(STAGING, b, 'XML')))


def txt(key, where=''):
    v = TEXT.get(key)
    if not v:
        die('no staged text for %s%s' % (key, (' (' + where + ')') if where else ''))
    return v


# ------------------------------------------------------------------------------------------------ the staged content
STAGED = {}         # Type -> (batch, kind, element) of every round-7 entry the guide lists
BLD = collections.OrderedDict()
for b in THREADS + ['TR']:
    for e in infos(b, '_CIV4BuildingInfos.xml', 'BuildingInfo'):
        t = kidtxt(e, 'Type')
        if t in STAGED:
            die('%s is staged twice (%s and %s)' % (t, STAGED[t][0], b))
        STAGED[t] = (b, 'building', e)
        BLD[t] = (b, e)
UNITS = collections.OrderedDict()
for b in THREADS:
    for e in infos(b, '_CIV4UnitInfos.xml', 'UnitInfo'):
        t = kidtxt(e, 'Type')
        STAGED[t] = (b, 'unit', e)
        UNITS[t] = (b, e)
CIVICS = collections.OrderedDict()
OPTIONS = collections.OrderedDict()
for b in hz_r7.CIVIC_BATCHES:
    for e in infos(b, '_CIV4CivicOptionInfos.xml', 'CivicOptionInfo'):
        OPTIONS[kidtxt(e, 'Type')] = (b, e)
        STAGED[kidtxt(e, 'Type')] = (b, 'civicoption', e)
    for e in infos(b, '_CIV4CivicInfos.xml', 'CivicInfo'):
        t = kidtxt(e, 'Type')
        STAGED[t] = (b, 'civic', e)
        CIVICS[t] = (b, e)
BONUSES = collections.OrderedDict()
for e in infos('TR', '_CIV4BonusInfos.xml', 'BonusInfo'):
    t = kidtxt(e, 'Type')
    STAGED[t] = ('TR', 'bonus', e)
    BONUSES[t] = e
IMPROVE = collections.OrderedDict()        # bonus Type -> [improvement Types] (TR's merge entries)
for e in infos('TR', '_CIV4ImprovementInfos.xml', 'ImprovementInfo'):
    for s in kids(kid(e, 'BonusTypeStructs') if kid(e, 'BonusTypeStructs') is not None else e, 'BonusTypeStruct'):
        IMPROVE.setdefault(kidtxt(s, 'BonusType'), []).append(kidtxt(e, 'Type'))
STORIES = []        # (batch, trigger element)
for b in STORY_BATCHES:
    STORIES += [(b, e) for e in infos(b, '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo')]
if not BLD or not CIVICS or not BONUSES or not STORIES:
    die('staged content missing: %d buildings, %d civics, %d resources, %d stories' % (len(BLD), len(CIVICS), len(BONUSES), len(STORIES)))

# the technologies' own tables (direct effects)
TECH_EFFECTS = {}
for b in THREADS:
    p = os.path.join(STAGING, b, 'techs_%s.tsv' % b)
    if not os.path.exists(p):
        die('%s is missing' % rel(p))
    head, rows = read_tsv(p)
    for r in rows:
        TECH_EFFECTS[r['type']] = [x.strip() for x in (r.get('effects') or '').split(';') if x.strip()]

# re-homes: the coordinator's accepted table, else the proposals (buildings and units only)
REHOME_SRC = hz_r7.REHOME_ACCEPTED
REHOMES = []
if os.path.exists(REHOME_SRC):
    head, rows = read_tsv(REHOME_SRC)
    for col in ('type', 'kind', 'old_tech', 'new_tech'):
        if col not in head:
            die('%s has no column %s (header: %s)' % (rel(REHOME_SRC), col, ' '.join(head)))
    REHOMES = [r for r in rows if r.get('type')]
    REHOME_FROM = rel(REHOME_SRC)
else:
    for b in THREADS:
        p = os.path.join(STAGING, b, 'rehome_%s.tsv' % b)
        if os.path.exists(p):
            head, rows = read_tsv(p)
            REHOMES += [r for r in rows if r.get('type') and r.get('kind') in ('building', 'unit')]
    REHOME_FROM = 'the batches\' rehome_<B>.tsv (content\\r7\\rehome_accepted.tsv does not exist yet; bonus rows left out)'
for r in REHOMES:
    if r.get('new_tech') not in PLAN:
        die('re-home %s names %s, which is not a technology of the plan (%s)' % (r['type'], r.get('new_tech'), REHOME_FROM))
    if r.get('kind') not in ('building', 'unit', 'bonus-reveal', 'bonus-trade'):
        die('re-home %s has unknown kind %r' % (r['type'], r.get('kind')))
RH_THINGS = [r for r in REHOMES if r['kind'] in ('building', 'unit')]
RH_BONUS = sorted(set(r['type'] for r in REHOMES if r['kind'].startswith('bonus-')))
REHOME_BY_TECH = collections.OrderedDict()
for r in REHOMES:
    REHOME_BY_TECH.setdefault(r['new_tech'], []).append(r)

# batch TX: the Python and its texts
TAPESTRY_PY = read_file(os.path.join(STAGING, 'TX', 'Python', 'Contrib', 'HzTapestry.py'))
TX_TRIGGERS = dict((kidtxt(e, 'Type'), e) for e in infos('TX', '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo'))
TX_EVENTS = dict((kidtxt(e, 'Type'), e) for e in infos('TX', '_CIV4EventInfos.xml', 'EventInfo'))


def py_const(name):
    for node in ast.parse(TAPESTRY_PY).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], 'id', '') == name:
            return ast.literal_eval(node.value)
    die('HzTapestry.py has no constant %s - re-read it and rewrite the paragraph that uses it' % name)


def py_has(*snippets):
    for s in snippets:
        if s not in TAPESTRY_PY:
            die('HzTapestry.py no longer contains %r - re-read it and rewrite the paragraph that describes it' % s)


# ------------------------------------------------------------------------------------------------ names and words
def tech_name(t):
    if t in PLAN:
        return TEXT.get('TXT_KEY_' + t) or PLAN[t]['name']
    if t in GRAPH:
        return GRAPH[t]['name']
    if t in NAMES:
        return NAMES[t]
    # round 11 (tools-B 2026-11-28): a round-7 building re-homed onto a round-11 technology (rehome_apply_r11.py, mark
    # "hz-rehome r11") - its name from content/r11's plan or draft (not with HZ_NO_R11=1)
    import hz_r11
    if not hz_r11.no_r11() and hz_r11.tech_name(t):
        return TEXT.get('TXT_KEY_' + t) or hz_r11.tech_name(t)
    die('unknown technology %s' % t)


def name(t):
    if t.startswith('TECH_'):
        return tech_name(t)
    if t in STAGED:
        return txt(kidtxt(STAGED[t][2], 'Description'), t)
    if t in NAMES:
        return NAMES[t]
    die('no display name for %s (neither staged nor in names_existing_r7.tsv)' % t)


def L(target, label=None):
    return '[LINK=%s]%s[\\LINK]' % (target, name(target) if label is None else label)


def B(s):
    return '[BOLD]%s[\\BOLD]' % s


P = '[PARAGRAPH:2]'
NL = '[NEWLINE]'
BU = '[ICON_BULLET]'


def n(v):
    return '{:,}'.format(v)


NUMWORD = ('no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve')


def word(v):
    return NUMWORD[v] if 0 <= v < len(NUMWORD) else n(v)


def signed(v):
    return ('+' if v >= 0 else '-') + n(abs(v))


def join_and(items, w='and'):
    items = list(items)
    if len(items) <= 1:
        return ''.join(items)
    return ', '.join(items[:-1]) + ' ' + w + ' ' + items[-1]


def plural(v, one, many=None):
    return one if abs(v) == 1 else (many or one + 's')


def era_of(t):
    if t in PLAN:
        return PLAN[t]['era']
    if t in GRAPH:
        return GRAPH[t]['era']
    die('no era for %s' % t)


def era_word(era):
    return ERA_NAME.get(era) or die('unknown era %s' % era)


def pos_of(t):
    """position in the woven tree in old column units (hz_r7.plan_position), for ordering only"""
    if t in PLAN:
        return hz_r7.plan_position(PLAN[t], INSERTED)[0]
    if t in GRAPH:
        return float(GRAPH[t]['x'])
    return 0.0


def lower_name(t):
    """terrain and feature names in running text ("ancient forest")"""
    return name(t).lower()


YIELD = ('food', 'production', 'commerce')
COMMERCE = ('gold', 'research', 'culture', 'espionage')
GP_WORD = {'UNIT_SCIENTIST': 'Great Scientist', 'UNIT_ARTIST': 'Great Artist', 'UNIT_PROPHET': 'Great Prophet',
           'UNIT_GREAT_ENGINEER': 'Great Engineer', 'UNIT_MERCHANT': 'Great Merchant', 'UNIT_DOCTOR': 'Great Doctor',
           'UNIT_GREAT_STATESMAN': 'Great Statesman', 'UNIT_GREAT_GENERAL': 'Great General', 'UNIT_GREAT_ADMIRAL': 'Great Admiral',
           'UNIT_GREAT_HUNTER': 'Great Hunter', 'UNIT_GREAT_SPY': 'Great Spy', 'UNIT_GREAT_DETECTIVE': 'Great Detective'}
PROP_WORD = {'PROPERTY_TOURISM': 'tourism', 'PROPERTY_EDUCATION': 'education', 'PROPERTY_DISEASE': 'disease',
             'PROPERTY_CRIME': 'crime', 'PROPERTY_AIR_POLLUTION': 'air pollution', 'PROPERTY_WATER_POLLUTION': 'water pollution',
             'PROPERTY_FLAMMABILITY': 'fire risk'}
PLOT_WORD = {'PLOT_HILLS': 'hills', 'PLOT_PEAK': 'peaks', 'PLOT_LAND': 'flat land', 'PLOT_OCEAN': 'water'}
HURRY_WORD = {'HURRY_GOLD': 'buying production with gold', 'HURRY_POPULATION': 'sacrificing population to finish production'}


def per(vals, words, fmt):
    return [fmt % (signed(v), w) for v, w in zip(vals, words) if v]


def domain_word(t):
    return {'DOMAIN_SEA': 'ships', 'DOMAIN_LAND': 'land units', 'DOMAIN_AIR': 'aircraft'}.get(t) or die('unknown domain %s' % t)


def combat_word(t):
    nm = name(t)
    m = re.match(r'Heals As \((\w+)\)$', nm)
    if m:
        w = m.group(1).lower()
        return 'units that heal as %s' % (w if w.endswith('s') or w == 'people' else w + ' units')
    return nm + ' units' if not nm.endswith('s') else nm


def grouped(items):
    """[(head, link, tail)] -> phrases, the links of equal head and tail joined: "+1 gold on every A, B and C you own" """
    groups = collections.OrderedDict()
    for head, link, tail in items:
        groups.setdefault((head, tail), []).append(link)
    return ['%s%s%s' % (head, join_and(links), tail) for (head, tail), links in groups.items()]


def faster(v, what, more='faster', less='slower'):
    return '%s %d percent %s' % (what, abs(v), more if v >= 0 else less)


def space_word(cats):
    return ', '.join(name(c).replace(' Plot', '') for c in cats)


def prop_sources(el, who):
    out = []
    c = kid(el, 'PropertyManipulators')
    for ps in kids(c):
        if ln(ps) != 'PropertySource' or kidtxt(ps, 'PropertySourceType') != 'PROPERTYSOURCE_CONSTANT':
            die('%s: property manipulator %s not put into words' % (who, ln(ps)))
        w = PROP_WORD.get(kidtxt(ps, 'PropertyType'))
        v = num(ps, 'iAmountPerTurn')
        rel_ = kidtxt(ps, 'RelationType')
        if w is None or not v or (rel_ and rel_ != 'RELATION_ASSOCIATED') or kid(ps, 'Active') is not None:
            die('%s: property source %s not put into words' % (who, kidtxt(ps, 'PropertyType')))
        out.append((v, w, kidtxt(ps, 'GameObjectType'), num(ps, 'iDistance')))
    return out


# ------------------------------------------------------------------------------------------------ buildings in words
NOT_EFFECTS = {'Type', 'Description', 'Civilopedia', 'Strategy', 'Advisor', 'ArtDefineTag', 'MovieDefineTag', 'PrereqTech',
               'MapCategoryTypes', 'iCost', 'iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
               'iCostComplexityModifier', 'iHurryCostModifier', 'iConquestProb', 'iAsset', 'fVisibilityPriority', 'Flavors',
               'ConstructSound', 'bNukeImmune', 'iMaxGlobalInstances', 'iMaxPlayerInstances', 'bForceNoPrereqScaling',
               'GreatPeopleUnitType', 'iGreatPeopleRateChange'}
NEEDS = ('PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqAmountBuildings', 'Bonus', 'PrereqBonuses', 'RawVicinityBonus',
         'bRiver', 'bWater', 'bFreshWater', 'bPrereqPower', 'iPrereqPopulation', 'ConstructCondition', 'iMinAreaSize',
         'PrereqOrTerrain', 'PrereqOrFeature', 'TechTypes')
LIFE = ('ObsoleteTech', 'ReplacementBuildings', 'ObsoletesToBuilding')
TECH_LADDERS = ('TechCommerceChanges', 'TechYieldChanges', 'TechHappinessChanges', 'TechHealthChanges', 'TechSpecialistChanges')
STATIC_PROPS = {'PROPERTY_FLAMMABILITY'}     # static "Properties" values the pages leave out (fire hazard of the building)


def cls_of(el):
    if kidtxt(el, 'iMaxGlobalInstances') == '1':
        return 'World Wonder'
    if kidtxt(el, 'iMaxPlayerInstances') == '1':
        return 'National Wonder'
    return 'building'


def b_needs(el):
    """what the city must have, in words"""
    who = kidtxt(el, 'Type')
    out = []
    v = leaves(el, 'PrereqInCityBuildings', 'BUILDING_')
    if v:
        out.append(join_and([L(x) for x in v]) + ' in the city')
    v = leaves(el, 'PrereqOrBuildings', 'BUILDING_')
    if v:
        out.append(('one of ' if len(v) > 1 else '') + join_and([L(x) for x in v], 'or') + ' in the city')
    c = kid(el, 'PrereqAmountBuildings')
    if c is not None:
        bits = ['%s (%d)' % (L(kidtxt(pb, 'BuildingType')), num(pb, 'iNumBuildingNeeded')) for pb in kids(c, 'PrereqBuilding')]
        out.append('in the empire: %s%s' % (join_and(bits), '' if kidtxt(el, 'bForceNoPrereqScaling') == '1'
                                             else ' (the numbers grow with the map size)'))
    if kidtxt(el, 'Bonus'):
        out.append(L(kidtxt(el, 'Bonus')))
    v = leaves(el, 'PrereqBonuses', 'BONUS_')
    if v:
        out.append(('one of ' if len(v) > 1 else '') + join_and([L(x) for x in v], 'or'))
    if kidtxt(el, 'RawVicinityBonus'):
        out.append('%s on your own land within the city\'s radius' % L(kidtxt(el, 'RawVicinityBonus')))
    water, river = kidtxt(el, 'bWater') == '1', kidtxt(el, 'bRiver') == '1'
    if water and river:
        out.append('a coast or a river')
    elif water:
        out.append('a coast')
    elif river:
        out.append('a river')
    if num(el, 'iMinAreaSize') and not water:
        out.append('a land mass of at least %d plots' % num(el, 'iMinAreaSize'))
    if kidtxt(el, 'bFreshWater') == '1':
        out.append('fresh water')
    if kidtxt(el, 'bPrereqPower') == '1':
        out.append('power')
    if num(el, 'iPrereqPopulation'):
        out.append('a population of %d' % num(el, 'iPrereqPopulation'))
    c = kid(el, 'ConstructCondition')
    if c is not None:
        g = kids(c)
        if len(g) != 1 or ln(g[0]) != 'Greater' or kidtxt(g[0], 'AttributeType') != 'ATTRIBUTE_POPULATION':
            die('%s: ConstructCondition not put into words' % who)
        out.append('more than %d citizens' % num(g[0], 'Constant'))
    c = kid(el, 'PrereqOrTerrain')
    if c is not None:
        ts = [kidtxt(x, 'TerrainType') for x in kids(c, 'PrereqTerrain')]
        earth = 'MAPCATEGORY_EARTH' in leaves(el, 'MapCategoryTypes', 'MAPCATEGORY_')
        # Earth terrains in lower case ("salt flats"); the terrains of other worlds keep their proper names ("Europa")
        out.append(join_and([lower_name(x) if earth else name(x) for x in ts], 'or') + ' near the city')
    c = kid(el, 'PrereqOrFeature')
    if c is not None:
        fs = [kidtxt(x, 'FeatureType') for x in kids(c, 'PrereqFeature')]
        out.append(join_and([name(x) for x in fs], 'or') + ' near the city')
    v = leaves(el, 'TechTypes', 'TECH_')
    if v:
        out.append(join_and([L(x) for x in v]))
    return out


def b_life(el):
    out = []
    if kidtxt(el, 'ObsoleteTech'):
        out.append('obsolete with %s' % L(kidtxt(el, 'ObsoleteTech')))
    v = leaves(el, 'ReplacementBuildings', 'BUILDING_')
    to = kidtxt(el, 'ObsoletesToBuilding')
    if v:
        out.append('replaced by %s%s' % (join_and([L(x) for x in v], 'or'),
                                         (', and turns into %s when it goes out of date' % (L(to) if len(v) > 1 else 'it')) if to in v else ''))
    if to and to not in v:
        out.append('turns into %s when it goes out of date' % L(to))
    return out


def b_effects(el, ladders=True):
    """the building's effects in words, in its tag order; an unknown tag stops the run"""
    who = kidtxt(el, 'Type')
    out = []
    for c in kids(el):
        t = ln(c)
        if t in NOT_EFFECTS or t in NEEDS or t in LIFE or t in TECH_LADDERS:
            continue
        if t in ('YieldChanges', 'CommerceChanges'):
            out += per(ints(el, t), YIELD if t == 'YieldChanges' else COMMERCE, '%s %s')
        elif t in ('YieldModifiers', 'CommerceModifiers'):
            out += per(ints(el, t), YIELD if t == 'YieldModifiers' else COMMERCE, '%s percent %s')
        elif t in ('GlobalYieldModifiers', 'GlobalCommerceModifiers'):
            out += per(ints(el, t), YIELD if t == 'GlobalYieldModifiers' else COMMERCE, '%s percent %s in every city')
        elif t == 'PowerYieldModifiers':
            out += per(ints(el, t), YIELD, '%s percent %s while the city has power')
        elif t in ('YieldPerPopChanges', 'CommercePerPopChanges'):
            for v, w in zip(ints(el, t), YIELD if t == 'YieldPerPopChanges' else COMMERCE):
                if v:
                    s = ('%.2f' % (abs(v) / 100.0)).rstrip('0').rstrip('.')
                    out.append('%s%s %s per citizen' % ('+' if v > 0 else '-', s, w))
        elif t == 'CommerceChangeDoubleTimes':
            for v, w in zip(ints(el, t), COMMERCE):
                if v:
                    out.append('its %s doubles after %s years' % (w, n(v)))
        elif t == 'iHappiness':
            out.append('%s happiness' % signed(num(el, t)))
        elif t == 'iGlobalHappiness':
            out.append('%s happiness in every city' % signed(num(el, t)))
        elif t == 'iHealth':
            out.append('%s health' % signed(num(el, t)))
        elif t == 'iGlobalHealth':
            out.append('%s health in every city' % signed(num(el, t)))
        elif t == 'iAreaHealth':
            out.append('%s health in every city of yours on the same land mass' % signed(num(el, t)))
        elif t == 'iHealthPercentPerPopulation':
            out.append('health worth %d percent of the city\'s population' % num(el, t))
        elif t == 'iTradeRoutes':
            out.append('%s %s' % (signed(num(el, t)), plural(num(el, t), 'trade route')))
        elif t == 'iCoastalTradeRoutes':
            out.append('%s %s in every coastal city' % (signed(num(el, t)), plural(num(el, t), 'trade route')))
        elif t == 'iGlobalTradeRoutes':
            out.append('%s %s in every city' % (signed(num(el, t)), plural(num(el, t), 'trade route')))
        elif t == 'iTradeRouteModifier':
            out.append('%s percent trade route yield' % signed(num(el, t)))
        elif t == 'iForeignTradeRouteModifier':
            out.append('%s percent yield from foreign trade routes' % signed(num(el, t)))
        elif t == 'iGlobalMaintenanceModifier':
            out.append('%s percent maintenance in every city' % signed(num(el, t)))
        elif t == 'iMaintenanceModifier':
            out.append('%s percent maintenance' % signed(num(el, t)))
        elif t == 'iWorkerSpeedModifier':
            out.append(faster(num(el, t), 'workers'))
        elif t == 'iGlobalGreatPeopleRateModifier':
            out.append('%s percent Great People rate in every city' % signed(num(el, t)))
        elif t == 'iGreatPeopleRateModifier':
            out.append('%s percent Great People rate' % signed(num(el, t)))
        elif t == 'iGreatGeneralRateModifier':
            out.append('%s percent Great General rate' % signed(num(el, t)))
        elif t == 'iGlobalHurryModifier':
            v = num(el, t)
            out.append('hurrying costs %d percent %s in every city' % (abs(v), 'less' if v < 0 else 'more'))
        elif t == 'iDefense':
            out.append('%s percent defence' % signed(num(el, t)))
        elif t == 'iLineOfSight':
            out.append('%s sight' % signed(num(el, t)))
        elif t == 'iEspionageDefense':
            out.append('%s percent defence against spies' % signed(num(el, t)))
        elif t == 'iMilitaryProductionModifier':
            out.append('%s percent production of military units' % signed(num(el, t)))
        elif t == 'iFoodKept':
            out.append('keeps %d percent of its food when it grows' % num(el, t))
        elif t == 'iGlobalPopulationChange':
            out.append('%s %s in every city' % (signed(num(el, t)), plural(num(el, t), 'citizen')))
        elif t == 'iAnarchyModifier':
            out.append('%s percent length of anarchy' % signed(num(el, t)))
        elif t == 'iEnemyWarWearinessModifier':
            out.append('%s percent war weariness for your enemies' % signed(num(el, t)))
        elif t == 'iGlobalWarWearinessModifier':
            out.append('%s percent war weariness in every city' % signed(num(el, t)))
        elif t == 'iWarWearinessModifier':
            out.append('%s percent war weariness' % signed(num(el, t)))
        elif t == 'iFreeSpecialist':
            out.append('%d free %s' % (num(el, t), plural(num(el, t), 'specialist')))
        elif t == 'bProvidesFreshWater':
            if kidtxt(el, t) == '1':
                out.append('fresh water')
        elif t == 'bPower':
            if kidtxt(el, t) == '1':
                out.append('power for the city')
        elif t == 'bNeverCapture':
            if kidtxt(el, t) == '1':
                out.append('never captured')
        elif t in ('SpecialistCounts', 'FreeSpecialistCounts'):
            for sc in kids(c):
                v = num(sc, 'iSpecialistCount') or num(sc, 'iFreeSpecialistCount')
                w = name(kidtxt(sc, 'SpecialistType'))
                out.append(('%d %s %s' % (v, w, plural(v, 'slot'))) if t == 'SpecialistCounts' else
                           ('%d free %s%s' % (v, w, 's' if v > 1 and not w.endswith('s') else '')))
        elif t == 'LocalSpecialistCommerceChanges':
            for x in kids(c):
                bits = per(ints(x, 'CommerceChanges'), COMMERCE, '%s %s')
                out.append('%s for each %s here' % (' and '.join(bits), name(kidtxt(x, 'SpecialistType'))))
        elif t == 'GlobalBuildingExtraCommerces':
            out += grouped([(' and '.join(per(ints(x, 'CommerceChanges'), COMMERCE, '%s %s')) + ' on every ', L(kidtxt(x, 'BuildingType')),
                             ' you own') for x in kids(c)])
        elif t in ('GlobalBuildingProductionModifiers', 'BuildingProductionModifiers'):
            out += grouped([('%s percent production of ' % signed(num(x, 'iProductionModifier')), L(kidtxt(x, 'BuildingType')),
                             ' in every city' if t.startswith('Global') else '') for x in kids(c)])
        elif t == 'BuildingHappinessChanges':
            out += grouped([('%s happiness in every city with ' % signed(num(x, 'iHappinessChange')), L(kidtxt(x, 'BuildingType')), '')
                            for x in kids(c)])
        elif t == 'BonusHappinessChanges':
            out += grouped([('%s happiness from ' % signed(num(x, 'iHappinessChange')), L(kidtxt(x, 'BonusType')), '') for x in kids(c)])
        elif t == 'BonusHealthChanges':
            out += grouped([('%s health from ' % signed(num(x, 'iHealthChange')), L(kidtxt(x, 'BonusType')), '') for x in kids(c)])
        elif t == 'BonusYieldChanges':
            out += grouped([(join_and(per(ints(x, 'YieldChanges'), YIELD, '%s %s')) + ' with ', L(kidtxt(x, 'BonusType')), '')
                            for x in kids(c)])
        elif t == 'BonusYieldModifiers':
            out += grouped([(join_and(per(ints(x, 'YieldModifiers'), YIELD, '%s percent %s')) + ' with ', L(kidtxt(x, 'BonusType')), '')
                            for x in kids(c)])
        elif t == 'BonusProductionModifiers':
            for x in kids(c):
                v = num(x, 'iProductonModifier') or num(x, 'iProductionModifier')
                out.append('%s percent production with %s' % (signed(v), L(kidtxt(x, 'BonusType'))))
        elif t == 'BonusCommercePercentChanges':
            groups = collections.OrderedDict()
            for x in kids(c):
                for v, w in zip(ints(x, 'CommercePercents'), COMMERCE):
                    if v:
                        s = ('%.2f' % (abs(v) / 100.0)).rstrip('0').rstrip('.')
                        groups.setdefault('%s%s %s' % ('+' if v > 0 else '-', s, w), []).append(L(kidtxt(x, 'BonusType')))
            for k, bs in groups.items():
                out.append('%s for each of %s the city has' % (k, join_and(bs)) if len(bs) > 1 else '%s with %s' % (k, bs[0]))
        elif t == 'ExtraFreeBonuses':
            for x in kids(c):
                v = num(x, 'iNumFreeBonuses')
                out.append('provides %s%s' % (('%d x ' % v) if v != 1 else '', L(kidtxt(x, 'FreeBonus'))))
        elif t == 'FreeBuilding':
            out.append('a free %s in every city' % L(kidtxt(el, t)))
        elif t == 'FreeAreaBuilding':
            out.append('a free %s in every city of yours on the same land mass' % L(kidtxt(el, t)))
        elif t == 'FreePromoTypes':
            for x in kids(c):
                out.append('units built here start with %s' % L(kidtxt(x, 'PromotionType')))
        elif t == 'DomainFreeExperiences':
            for x in kids(c):
                out.append('%s experience for new %s' % (signed(num(x, 'iExperience')), domain_word(kidtxt(x, 'DomainType'))))
        elif t == 'UnitCombatFreeExperiences':
            for x in kids(c):
                out.append('%s experience for new %s' % (signed(num(x, 'iExperience')), combat_word(kidtxt(x, 'UnitCombatType'))))
        elif t == 'DomainProductionModifiers':
            for x in kids(c):
                out.append('%s percent production of %s' % (signed(num(x, 'iProductionModifier')), domain_word(kidtxt(x, 'DomainType'))))
        elif t == 'UnitProductionModifiers':
            out += grouped([('%s percent production of ' % signed(num(x, 'iProductionModifier')), L(kidtxt(x, 'UnitType')), '')
                            for x in kids(c)])
        elif t == 'UnitCombatProdModifiers':
            for x in kids(c):
                out.append('%s percent production of %s' % (signed(num(x, 'iUnitCombatProdModifier')), combat_word(kidtxt(x, 'UnitCombatProd'))))
        elif t == 'HealUnitCombatTypes':
            for x in kids(c):
                out.append('%s healing a turn for %s' % (signed(num(x, 'iHeal')), combat_word(kidtxt(x, 'UnitCombatType'))))
        elif t == 'TerrainYieldChanges':
            out += grouped([(join_and(per(ints(x, 'YieldChanges'), YIELD, '%s %s')) + ' on ', lower_name(kidtxt(x, 'TerrainType')), '')
                            for x in kids(c)])
        elif t == 'PlotYieldChanges':
            for x in kids(c):
                pw = PLOT_WORD.get(kidtxt(x, 'PlotType')) or die('%s: plot type %s not put into words' % (who, kidtxt(x, 'PlotType')))
                out.append('%s on %s' % (join_and(per(ints(x, 'Yields'), YIELD, '%s %s')), pw))
        elif t == 'PropertyManipulators':
            for v, w, obj, dist in prop_sources(el, who):
                if obj or dist:
                    die('%s: property source on %s not put into words' % (who, obj))
                out.append('%s %s a turn' % (signed(v), w))
        elif t == 'Properties':
            for p in kids(c):
                if kidtxt(p, 'PropertyType') not in STATIC_PROPS:
                    die('%s: static property %s not put into words' % (who, kidtxt(p, 'PropertyType')))
        else:
            die('%s: tag %s is not put into words (teach b_effects() about it)' % (who, t))
    gp = kidtxt(el, 'GreatPeopleUnitType')
    if gp and num(el, 'iGreatPeopleRateChange'):
        v = num(el, 'iGreatPeopleRateChange')
        out.append('%d %s %s' % (v, GP_WORD.get(gp) or die('%s: great person %s' % (who, gp)), plural(v, 'point')))
    if ladders:
        techs = []
        for t in TECH_LADDERS:
            c = kid(el, t)
            if c is not None:
                for x in c.iter():
                    if ln(x) in ('TechType', 'PrereqTech') and (x.text or '').strip() not in techs:
                        techs.append((x.text or '').strip())
        if techs:
            out.append('more with %s' % join_and([L(x) for x in techs]))
    return out


def b_row(t):
    """one bullet line for a staged building"""
    b, el = BLD[t]
    cls = cls_of(el)
    bits = []
    if cls != 'building':
        bits.append(cls + (', the capstone of the thread' if cls == 'National Wonder' and b in THREADS else ''))
    bits.append('%s hammers' % n(num(el, 'iCost')))
    cats = leaves(el, 'MapCategoryTypes', 'MAPCATEGORY_')
    if cats and cats != ['MAPCATEGORY_EARTH']:
        if 'MAPCATEGORY_EARTH' in cats:
            bits.append('Earth and %s' % space_word([c for c in cats if c != 'MAPCATEGORY_EARTH']))
        else:
            bits.append('space cities: %s' % space_word(cats))
    parts = []
    needs = b_needs(el)
    if needs:
        parts.append('needs ' + '; '.join(needs))
    eff = b_effects(el)
    if eff:
        parts.append(', '.join(eff))
    parts += b_life(el)
    return BU + B(L(t)) + ' (' + ', '.join(bits) + '): ' + '. '.join(cap(x) for x in parts) + '.' + NL


def cap(s):
    return s[:1].upper() + s[1:] if s and not s.startswith('[') else s


def u_row(t):
    b, el = UNITS[t]
    bits = ['%s hammers' % n(num(el, 'iCost'))]
    if num(el, 'iCombat'):
        bits.append('strength %d' % num(el, 'iCombat'))
    if num(el, 'iMoves'):
        bits.append('%d %s' % (num(el, 'iMoves'), plural(num(el, 'iMoves'), 'move')))
    return BU + B(L(t)) + ' (unit, ' + ', '.join(bits) + ').' + NL


# ------------------------------------------------------------------------------------------------ technology effects
def tech_effect_words(t):
    out = []
    for e in TECH_EFFECTS.get(t, []):
        tag, _, val = e.partition(':')
        if tag == 'DomainExtraMoves':
            dom, _, v = val.partition('=')
            out.append('%s %s for %s' % (signed(int(v)), plural(int(v), 'move'), domain_word(dom)))
            continue
        v = int(val)
        if tag == 'bGoodyTech':
            out.append('can be found in a goody hut')
        elif tag == 'iHappiness':
            out.append('%s happiness in every city' % signed(v))
        elif tag == 'iHealth':
            out.append('%s health in every city' % signed(v))
        elif tag == 'iTradeRoutes':
            out.append('%s %s in every city' % (signed(v), plural(v, 'trade route')))
        elif tag == 'iWorkerSpeedModifier':
            out.append('workers %s percent faster' % signed(v))
        elif tag == 'iFeatureProductionModifier':
            out.append('%s percent production from clearing forests and jungles' % signed(v))
        elif tag == 'iGlobalTradeModifier':
            out.append('%s percent yield of all trade routes' % signed(v))
        elif tag == 'iGlobalForeignTradeModifier':
            out.append('%s percent yield of foreign trade routes' % signed(v))
        elif tag == 'iTradeMissionModifier':
            out.append('%s percent gold from trade missions' % signed(v))
        elif tag == 'iPower':
            continue            # military weight for the AI only
        else:
            die('%s: direct effect %s not put into words' % (t, e))
    return out


# ------------------------------------------------------------------------------------------------ civics in words
C_NOT_EFFECTS = {'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'CivicOptionType', 'TechPrereq', 'Flavors',
                 'WeLoveTheKing', 'iAIWeight', 'Upkeep', 'iAnarchyLength'}
C_REVOLUTION = {'iRevIdxLocal', 'iRevIdxNational', 'iRevIdxSwitchTo', 'iRevDemocracyLevel', 'iRevLaborFreedom',
                'iRevReligiousFreedom', 'iRevEnvironmentalProtection', 'bCanDoElection', 'bCommunism'}
C_SCALAR = {
    'iCivicHappiness': '%s happiness in every city',
    'iExtraHealth': '%s health in every city',
    'iWarWearinessModifier': '%s percent war weariness',
    'iMilitaryProductionModifier': '%s percent production of military units',
    'iFreeExperience': '%s experience for new units',
    'iGreatPeopleRateModifier': '%s percent Great People rate',
    'iGreatGeneralRateModifier': '%s percent Great General rate',
    'iForeignTradeRouteModifier': '%s percent yield from foreign trade routes',
    'iStateReligionHappiness': '%s happiness from the state religion',
    'iNonStateReligionHappiness': '%s happiness from each other religion in a city',
    'iStateReligionBuildingProductionModifier': '%s percent production of state religion buildings',
    'iStateReligionGreatPeopleRateModifier': '%s percent Great People rate in cities with the state religion',
    'iLargestCityHappiness': '%s happiness in your largest cities',
    'iNationalCaptureProbabilityModifier': '%s percent chance to capture defeated units',
    'iNationalCaptureResistanceModifier': '%s percent resistance to having your units captured',
    'iExpInBorderModifier': '%s percent experience for units fighting inside your borders',
    'iDistanceMaintenanceModifier': '%s percent maintenance from distance to the palace',
    'iNumCitiesMaintenanceModifier': '%s percent maintenance from the number of cities',
    'iCorporationMaintenanceModifier': '%s percent corporation maintenance',
    'iFreeUnitUpkeepMilitaryPopPercent': '%s free military unit upkeep per 100 citizens',
}


def c_effects(el):
    who = kidtxt(el, 'Type')
    out = []
    for c in kids(el):
        t = ln(c)
        if t in C_NOT_EFFECTS or t in C_REVOLUTION:
            continue
        v = num(el, t)
        if t in C_SCALAR:
            out.append(C_SCALAR[t] % signed(v))
        elif t == 'iWorkerSpeedModifier':
            out.append(faster(v, 'workers'))
        elif t == 'iImprovementUpgradeRateModifier':
            out.append(faster(v, 'improvements grow'))
        elif t == 'iTradeRoutes':
            out.append('%s %s in every city' % (signed(v), plural(v, 'trade route')))
        elif t in ('YieldModifiers', 'CommerceModifiers'):
            out += per(ints(el, t), YIELD if t == 'YieldModifiers' else COMMERCE, '%s percent %s')
        elif t in ('CapitalYieldModifiers', 'CapitalCommerceModifiers'):
            out += per(ints(el, t), YIELD if t == 'CapitalYieldModifiers' else COMMERCE, '%s percent %s in the capital')
        elif t == 'TradeYieldModifiers':
            out += per(ints(el, t), YIELD, '%s percent %s from trade routes')
        elif t == 'SpecialistExtraCommerces':
            out += per(ints(el, t), COMMERCE, '%s %s from every specialist')
        elif t == 'iPopulationgrowthratepercentage':
            out.append('cities need %d percent %s food to grow' % (abs(v), 'less' if v < 0 else 'more'))
        elif t == 'iCivicPercentAnger':
            out.append('anger %s percent of the population' % signed(v))
        elif t == 'iMaxConscript':
            out.append('can draft %d %s a turn' % (v, plural(v, 'unit')))
        elif t == 'bStateReligion':
            if kidtxt(el, t) == '1':
                out.append('allows a state religion')
        elif t == 'iAttitudeShareMod':
            out.append('computer rulers who also run it: attitude %s' % signed(v))
        elif t == 'BuildingHappinessChanges':
            out += grouped([('%s happiness from each ' % signed(num(x, 'iHappinessChange')), L(kidtxt(x, 'BuildingType')), '')
                            for x in kids(c)])
        elif t == 'BuildingHealthChanges':
            out += grouped([('%s health from each ' % signed(num(x, 'iHealthChange')), L(kidtxt(x, 'BuildingType')), '')
                            for x in kids(c)])
        elif t == 'BuildingProductionModifiers':
            out += grouped([('%s percent production of ' % signed(num(x, 'iProductionModifier')), L(kidtxt(x, 'BuildingType')), '')
                            for x in kids(c)])
        elif t == 'UnitProductionModifiers':
            out += grouped([('%s percent production of ' % signed(num(x, 'iProductionModifier')), L(kidtxt(x, 'UnitType')), '')
                            for x in kids(c)])
        elif t == 'UnitCombatProductionModifiers':
            out += grouped([('%s percent production of ' % signed(num(x, 'iProductionModifier')), combat_word(kidtxt(x, 'UnitCombatType')), '')
                            for x in kids(c)])
        elif t == 'FreeSpecialistCounts':
            for x in kids(c):
                k = num(x, 'iFreeSpecialistCount')
                out.append('%d free %s in every city' % (k, name(kidtxt(x, 'SpecialistType'))))
        elif t == 'SpecialistValids':
            sp = [name(kidtxt(x, 'SpecialistType')) for x in kids(c) if kidtxt(x, 'bValid') == '1']
            out.append('unlimited %s' % join_and(s + 's' for s in sp))
        elif t == 'Hurrys':
            for x in kids(c):
                if kidtxt(x, 'bHurry') == '1':
                    out.append('allows %s' % (HURRY_WORD.get(kidtxt(x, 'HurryType')) or die('%s: hurry %s' % (who, kidtxt(x, 'HurryType')))))
        elif t == 'ImprovementYieldChanges':
            groups = collections.OrderedDict()
            for x in kids(c):
                groups.setdefault(join_and(per(ints(x, 'ImprovementYields'), YIELD, '%s %s')), []).append(L(kidtxt(x, 'ImprovementType')))
            for y, imps in groups.items():
                out.append('%s on every %s' % (y, join_and(imps, 'and every')))
        elif t == 'PropertyManipulators':
            for v2, w, obj, dist in prop_sources(el, who):
                if obj not in ('', 'GAMEOBJECT_CITY') or dist:
                    die('%s: property source on %s not put into words' % (who, obj))
                out.append('%s %s a turn in every city' % (signed(v2), w))
        elif t == 'CivicAttitudeChanges':
            bits = ['%s (%s)' % (L(kidtxt(x, 'CivicType')), signed(num(x, 'iAttitudeChange'))) for x in kids(c)]
            out.append('a computer ruler who runs it judges others by their civic: %s' % ', '.join(bits))
        else:
            die('%s: civic tag %s is not put into words (teach c_effects() about it)' % (who, t))
    return out


def c_cost(el):
    up = kidtxt(el, 'Upkeep')
    words = [(name(up).lower() if up else 'no upkeep')]
    a = num(el, 'iAnarchyLength')
    words.append('anarchy %d' % a if a else 'no anarchy')
    return ', '.join(words)


# ------------------------------------------------------------------------------------------------ pages
PAGES = []          # [key, title, body]; titles get their numbers at the end ("Tapestry n - ...")
ENTRIES = {}        # Type -> page key where it is listed (a bold entry)


def page_rows(key, title, intro, rows, intro2=''):
    """one page, or as few as needed: rows are never split, every page stays within PAGE_LIMIT, and the rows are cut
    where the longest page is shortest (the intro stays with the first row)"""
    items = [''.join(intro) + (rows[0] if rows else '')] + list(rows[1:])
    sizes = [len(x) for x in items]
    nn = len(items)

    def best(k):
        # cost[j][i]: the smallest possible longest page when the first i items fill j pages
        INF = float('inf')
        cost = [[INF] * (nn + 1) for _ in range(k + 1)]
        cut = [[0] * (nn + 1) for _ in range(k + 1)]
        cost[0][0] = 0
        for j in range(1, k + 1):
            for i in range(1, nn + 1):
                for s in range(j - 1, i):
                    page_len = sum(sizes[s:i]) + (len(intro2) if s > 0 else 0)
                    c = max(cost[j - 1][s], page_len)
                    if c < cost[j][i]:
                        cost[j][i], cut[j][i] = c, s
        if cost[k][nn] > PAGE_LIMIT:
            return None
        bounds, i = [], nn
        for j in range(k, 0, -1):
            bounds.append((cut[j][i], i))
            i = cut[j][i]
        return bounds[::-1]

    bounds = None
    for k in range(1, nn + 1):
        bounds = best(k)
        if bounds:
            break
    if not bounds:
        die('page %s: one row block is longer than the page limit' % key)
    chunks = [([intro2] if s > 0 else []) + items[s:e] for s, e in bounds]
    keys = []
    for i, ch in enumerate(chunks):
        k = key if i == 0 else '%s_%d' % (key, i + 1)
        t = title if len(chunks) == 1 else '%s (%d of %d)' % (title, i + 1, len(chunks))
        body = ''.join(ch)
        if len(body) > PAGE_LIMIT:
            die('page %s: one row block is longer than the page limit (%d characters)' % (k, len(body)))
        PAGES.append([k, t, body])
        keys.append(k)
        for typ in re.findall(r'\[BOLD\]\[LINK=([A-Z0-9_]+)\]', body):
            if typ in ENTRIES:
                die('%s is listed twice (pages %s and %s)' % (typ, ENTRIES[typ], k))
            ENTRIES[typ] = k
    return keys


def ref(key):
    """a link to another Tapestry page; the label "Tapestry n" is filled in when the pages are numbered"""
    return '[LINK=CONCEPT_HZ_%s]{{N:%s}}[\\LINK]' % (key, key)


def pkey(code):
    return 'TAPESTRY_' + code


THREAD_TECHS = collections.OrderedDict()
for b in THREADS:
    THREAD_TECHS[b] = sorted((t for t in PLAN if PLAN[t]['thread'] == b), key=lambda t: (PLAN[t]['x_new'], PLAN[t]['y']))
BLD_BY_TECH = collections.OrderedDict()
for t, (b, el) in BLD.items():
    if b in THREADS:
        pt = kidtxt(el, 'PrereqTech')
        if PLAN.get(pt, {}).get('thread') != b:
            import hz_r11
            if not hz_r11.no_r11() and hz_r11.tech_name(pt):
                # round 11 (tools-B): re-homed onto a round-11 technology (rehome_apply_r11.py) - round 11's guide
                # (batch KZ) lists it there; the thread page of round 7 leaves it out
                print('  note: %s (batch %s) is re-homed onto the round-11 technology %s - not on its round-7 thread page'
                      % (t, b, pt))
                continue
            die('%s (batch %s) has PrereqTech %s, which is not a technology of its thread' % (t, b, pt))
        BLD_BY_TECH.setdefault(pt, []).append(t)
UNIT_BY_TECH = collections.OrderedDict()
for t, (b, el) in UNITS.items():
    UNIT_BY_TECH.setdefault(kidtxt(el, 'PrereqTech'), []).append(t)
for v in BLD_BY_TECH.values():
    order = {'building': 0, 'National Wonder': 1, 'World Wonder': 2}
    v.sort(key=lambda t: (order[cls_of(BLD[t][1])], num(BLD[t][1], 'iCost')))
CIVIC_BY_TECH = collections.OrderedDict()
for t, (b, el) in CIVICS.items():
    CIVIC_BY_TECH.setdefault(kidtxt(el, 'TechPrereq'), []).append(t)
BONUS_BY_TECH = collections.OrderedDict()
for t, el in BONUSES.items():
    for tag, w in (('TechReveal', 'reveals'), ('TechCityTrade', 'lets trade')):
        BONUS_BY_TECH.setdefault(kidtxt(el, tag), []).append((w, t))

# ---------------------------------------------------------------- counts used on several pages
N_TECHS = len(PLAN)
N_COLS = len(INSERTED)
OLD_CHANGED = sorted(set(s.split(':')[0] for t in PLAN.values() for s in t['required_by'] if not s.startswith('TECH_HZ_')))
WW = [t for t, (b, el) in BLD.items() if b in THREADS and cls_of(el) == 'World Wonder']
NW = [t for t, (b, el) in BLD.items() if b in THREADS and cls_of(el) == 'National Wonder']
ORD = [t for t, (b, el) in BLD.items() if b in THREADS and cls_of(el) == 'building']
CAPSTONE = {}
for t in NW:
    CAPSTONE.setdefault(BLD[t][0], []).append(t)
for b in THREADS:
    if len(CAPSTONE.get(b, [])) != 1:
        die('thread %s has %d National Wonders - the pages call exactly one the capstone' % (b, len(CAPSTONE.get(b, []))))
    CAPSTONE[b] = CAPSTONE[b][0]
NEW_OPTIONS = list(OPTIONS)
if len(NEW_OPTIONS) != 2:
    die('expected two new civic categories, found %d' % len(NEW_OPTIONS))
DEFAULT_CIVIC = {}
for o in NEW_OPTIONS:
    tl = [t for t, (b, el) in CIVICS.items() if kidtxt(el, 'CivicOptionType') == o and kidtxt(el, 'TechPrereq') in ('', 'NONE')]
    if len(tl) != 1:
        die('category %s has %d civics without a technology (one default expected)' % (o, len(tl)))
    if c_effects(CIVICS[tl[0]][1]) or kidtxt(CIVICS[tl[0]][1], 'Upkeep'):
        die('the default civic %s of %s has an effect or an upkeep - the pages say it has none' % (tl[0], o))
    DEFAULT_CIVIC[o] = tl[0]
MAP_BONUSES = [t for t, el in BONUSES.items() if num(el, 'iPlacementOrder', -1) > -1]

# the cost rule: a new technology costs what the old technologies of its cost column cost
_cost_by_col = collections.defaultdict(set)
for t, g in GRAPH.items():
    if not g['disabled'] and g['cost']:
        _cost_by_col[g['x']].add(g['cost'])
_ins_x = set(xn for a, xn in INSERTED)


def _between(t):
    lo, hi = _cost_by_col.get(PLAN[t]['cost_col']), _cost_by_col.get(PLAN[t]['cost_col'] + 1)
    return bool(lo and hi and len(lo) == 1 and len(hi) == 1 and min(lo) < PLAN[t]['cost'] < min(hi))


# True when: a new technology in an old column costs what that column costs, and one in an inserted column costs
# more than the column before it and less than the column after it
COST_RULE = all((_between(t) if PLAN[t]['x_new'] in _ins_x else _cost_by_col.get(PLAN[t]['cost_col']) == {PLAN[t]['cost']})
                for t in PLAN)

# the story pacer
STORY_SPACING = py_const('STORY_SPACING')
py_has('STORY_PREFIX = "EVENTTRIGGER_HZ_Z"', 'def storyTurn(')
STORY_ERA = collections.OrderedDict()
for b, e in STORIES:
    m = re.match(r'EVENTTRIGGER_HZ_Z[A-Z]_E(\d\d)_', kidtxt(e, 'Type'))
    if not m:
        die('story %s does not have the pacer\'s name shape' % kidtxt(e, 'Type'))
    if kidtxt(e, 'PythonCanDo') != hz_r7.STORY_HOOK:
        die('story %s is not paced by %s - the Stories page says all are' % (kidtxt(e, 'Type'), hz_r7.STORY_HOOK))
    STORY_ERA.setdefault(int(m.group(1)), []).append((b, e))


def story_titles():
    """trigger Type -> title, from each story batch's generator table: calls story(...) whose parameters include
    'name' and 'title' (bound by the function's own parameter list)"""
    out = {}
    for b in STORY_BATCHES:
        p = os.path.join(STAGING, b, '_work', 'gen_%s.py' % b.lower())
        tree = ast.parse(read_file(p))
        params = None
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == 'story':
                params = [a.arg for a in node.args.args]
        if not params or 'name' not in params or 'title' not in params:
            die('%s: no story(...) with name and title parameters' % rel(p))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, 'id', '') == 'story':
                bound = dict(zip(params, node.args))
                bound.update((k.arg, k.value) for k in node.keywords)
                try:
                    out[(b, ast.literal_eval(bound['name']))] = ast.literal_eval(bound['title'])
                except (KeyError, ValueError):
                    die('%s: a story(...) call whose name or title is not a literal' % rel(p))
    return out


TITLES = story_titles()


def story_title(b, e):
    nm = re.sub(r'^EVENTTRIGGER_HZ_Z[A-Z]_E\d\d_', '', kidtxt(e, 'Type'))
    if (b, nm) not in TITLES:
        die('no title for story %s in %s/_work/gen_%s.py' % (kidtxt(e, 'Type'), b, b.lower()))
    return TITLES[(b, nm)]


def story_thread(e):
    techs = leaves(e, 'AndPreReqs', 'TECH_HZ_') + leaves(e, 'OrPreReqs', 'TECH_HZ_') + leaves(e, 'PrereqTechs', 'TECH_HZ_')
    if len(techs) != 1 or techs[0] not in PLAN:
        die('story %s does not need exactly one technology of the plan' % kidtxt(e, 'Type'))
    return techs[0]


# ================================================================ page: the weave
OLD_BOOKS = TX_TRIGGERS.get('EVENTTRIGGER_HZ_OLD_BOOKS')
PROSPECT = TX_TRIGGERS.get('EVENTTRIGGER_HZ_PROSPECTORS')
if OLD_BOOKS is None or PROSPECT is None:
    die('batch TX lacks EVENTTRIGGER_HZ_OLD_BOOKS or EVENTTRIGGER_HZ_PROSPECTORS')
MIN_GAPS = py_const('MIN_GAPS')
SHARE = py_const('PROSPECT_SHARE')
py_has('pTeam.setHasTech(iTech, True, iPlayer, False, False)', 'return bool(pPlayer.isHuman())',
       # the Old Books order (2026-11-14 18:21): humans first; an AI in a team with a human never asked; an AI waits
       # while a living human seat (isHuman: an autoplayed seat is not) with MIN_GAPS gaps has not chosen
       'def _humanToBeAsked(iAsker):', 'return not _humanToBeAsked(iPlayer)',
       'if GC.getTeam(iTeam).isHuman():\n\t\treturn False',
       'if pPlayerX is None or not pPlayerX.isAlive() or not pPlayerX.isHuman():',
       'if _hasAnswered(pPlayerX):', 'iCount -= MAP.getNumBonuses(iBonus)',
       'lNew = _newMapBonuses()\n\tif lNew:\n\t\tMAP = GC.getMap()', 'canHaveBonus', 'if not _isAsked(ePlayer):')
if kidtxt(PROSPECT, 'bGlobal') != '1' or kidtxt(OLD_BOOKS, 'bRecurring') == '1' or kidtxt(PROSPECT, 'bRecurring') == '1':
    die('the Old Books / Prospectors triggers changed their once-only shape')
OB1, OB2 = txt('TXT_KEY_EVENT_HZ_OLD_BOOKS_1'), txt('TXT_KEY_EVENT_HZ_OLD_BOOKS_2')
OB_TIME = txt('TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP_TIME')       # the accept choice's help: how long it can take
txt('TXT_KEY_EVENT_HZ_OLD_BOOKS_2_HELP')                        # the decline choice's help (paraphrased on the page)
if 'minute' not in OB_TIME or 'shared' not in TEXT['TXT_KEY_EVENT_HZ_OLD_BOOKS_2_HELP']:
    die('the Old Books help texts changed - re-read them and rewrite the Old Books paragraph')
PR1, PR2 = txt('TXT_KEY_EVENT_HZ_PROSPECTORS_1'), txt('TXT_KEY_EVENT_HZ_PROSPECTORS_2')
EVENT_ERAS = sorted(STORY_ERA)

parts = ['The seventh part of the Horizons pack adds %d new technologies, and they are not a side branch: they are '
         'woven INTO the tech tree. Each stands between old technologies, and old technologies now require it - '
         '%d of the existing technologies have a new prerequisite. The new technologies fall into %d threads, each a '
         'craft or a line of thought that runs through the ages; together they are the Tapestry.' % (N_TECHS, len(OLD_CHANGED), len(THREADS)), P,
         B('The tree'), NL,
         'The tree is %d columns longer: new columns were inserted between old ones, and every later technology moved '
         'to the right. ' % N_COLS]
if COST_RULE:
    parts.append('Research costs follow the columns: a new technology in an old column costs exactly what the old '
                 'technologies of that column cost, and one in an inserted column costs between the columns on either '
                 'side. ')
parts += ['The costs of the old technologies do not change. So the road through an era is a little longer; the new '
          'buildings, wonders, civics and resources are the payment for it.', P,
          B('What each thread brings'), NL]
for b in THREADS:
    ts = THREAD_TECHS[b]
    nb = [t for x in ts for t in BLD_BY_TECH.get(x, [])]
    parts += [BU, ref(pkey(b)), ' ', B(hz_r7.THREADS[b][0].upper() + hz_r7.THREADS[b][1:]), ' (%s): %d %s, %s to %s; %d buildings and wonders.' % (
        THREAD_ROW[b]['scope'], len(ts), plural(len(ts), 'technology', 'technologies'), era_word(PLAN[ts[0]]['era']),
        era_word(PLAN[ts[-1]]['era']), len(nb)), NL]
parts += [BU, ref(pkey('CIVICS')), ' ', B('Civics'), ': %d new civics, among them two new categories, %s and %s.' % (
              len(CIVICS), name(NEW_OPTIONS[0]), name(NEW_OPTIONS[1])), NL,
          BU, ref(pkey('RESOURCES')), ' ', B('Resources'), ': %d new map resources and %d buildings that use them.' % (
              len(BONUSES), sum(1 for t, (b, el) in BLD.items() if b == 'TR')), NL,
          BU, ref(pkey('STORIES')), ' ', B('Stories'), ': %d true stories, three for each thread.' % len(STORIES), NL,
          BU, ref(pkey('OLD_GAMES')), ' ', B('Old games'), ': what happens in a game begun before this round, and before '
          'you remove the pack.']
page_rows(pkey('WEAVE'), 'The Weave', parts, [])
parts = [B('A game begun before this round'), NL,
          'Load it as usual. The new technologies appear in the tree as unresearched prerequisites behind you: you own '
          'old technologies whose new prerequisites you never learnt. Nothing you own is taken away. Such a '
          'technology is cheap next to your current research, and several can be finished in a single turn. To build '
          'more of an existing building that moved onto a new technology, you need that technology.', P,
          B('The Old Books'), NL,
          'Once per player, at the start of a turn, the game checks which new technologies your team lacks although it '
          'owns a technology that requires them (when a technology needs one of several, only if you own none of '
          'them), together with the new technologies those require in turn. With %d or more of them, the event "The '
          'Old Books" asks what to do:' % MIN_GAPS, NL,
          BU, B(OB1.rstrip('.')), ': all of them are entered in your records at once, prerequisites first, without '
          'research, without splash screens and without the bonuses for discovering a technology first. Point at this '
          'choice to see how many there are and which. %s' % OB_TIME, NL,
          BU, B(OB2.rstrip('.')), ': nothing is entered now; research them like any other technology. One that later '
          'reaches you through knowledge shared with other nations arrives the usual way, with its own announcement.', NL,
          'The question comes once and never again. Human players are asked first: no computer player enters its old '
          'books while a human player who lacks %d or more of them has not yet chosen. Either choice releases them, and '
          'they enter theirs in their next turns - so a player who accepts has every gap filled, silently, before any '
          'of these technologies can reach them through knowledge shared with other nations. A computer player always '
          'enters them; a seat played by the AI (autoplay) counts as a computer player, and in a team with a human '
          'player the human decides. A game begun with this round never has such gaps and is never asked.' % MIN_GAPS, P,
          B('The Prospectors'), NL,
          'A map made before this round has none of the %d new map resources. Once per game, a human player is asked '
          'while at least %s of them have no copy on the map and the map has ground for at least one of them:' % (
              len(MAP_BONUSES), {(2, 3): 'two thirds', (1, 2): 'half', (1, 1): 'all'}.get(tuple(SHARE)) or die('PROSPECT_SHARE %r' % (SHARE,))), NL,
          BU, B(PR1.rstrip('.')), ': each new resource is brought up to the number of copies a new map of this size '
          'would have (fewer if some were found meanwhile), on plots that can bear it - in your land, in others\' and '
          'in nobody\'s, never under a city; plots without an improvement are used first, and an improvement on a '
          'plot that gets one stays.', NL,
          BU, B(PR2.rstrip('.')), ': nothing changes; new deposits can still turn up on worked land by chance, as '
          'resources always can.', NL,
          'The answer holds for the whole world; computer players are never asked.', P,
          B('The stories'), NL,
          'Each story comes once to each civilization, in a city of a certain size, after it learns the story\'s '
          'technology. Stories are paced: the stories of one era take turns, so that at most one of them can come '
          'every %d turns, and a game that learns many technologies at once is not flooded. More on %s.' % (
              STORY_SPACING, ref(pkey('STORIES'))), P,
          B('No Events'), NL,
          'With the game option No Events there are no stories, no Old Books and no Prospectors: research the new '
          'technologies one by one.', P,
          B('Before you remove the pack'), NL,
          'A game saved after any civilization has learnt or queued one of the new technologies cannot be loaded once '
          'the pack is removed: the game refuses it as an unreadable save. Keep the pack installed for such games, or '
          'start a new game after removing it.']
page_rows(pkey('OLD_GAMES'), 'Old Games and the New Tree', parts, [])


# ================================================================ pages: the threads
def tech_block(t):
    rec = PLAN[t]
    ors, ands = rec['ors'], rec['ands']
    need = []
    if ors:
        need.append(L(ors[0]) if len(ors) == 1 else 'one of ' + join_and([L(x) for x in ors], 'or'))
    need += [L(x) for x in ands]
    req = []
    for s in rec['required_by']:
        x = s.split(':')[0]
        if x not in req:
            req.append(x)
    head = [B(L(t)), ' (%s; column %d): needs %s.' % (era_word(rec['era']), rec['x_new'], join_and(need) if need else 'nothing')]
    if req:
        head.append(' Now required by %s.' % join_and([L(x) for x in req]))
    eff = tech_effect_words(t)
    if eff:
        head.append(' Effect: %s.' % '; '.join(eff))
    extra = []
    if t in CIVIC_BY_TECH:
        extra.append('opens the %s %s' % (plural(len(CIVIC_BY_TECH[t]), 'civic'), join_and([L(c) for c in CIVIC_BY_TECH[t]])))
    rv = [bn for w, bn in BONUS_BY_TECH.get(t, []) if w == 'reveals']
    tr = [bn for w, bn in BONUS_BY_TECH.get(t, []) if w == 'lets trade']
    if rv:
        extra.append('shows %s on the map' % join_and([L(x) for x in rv]))
    if tr:
        extra.append('lets %s be traded' % join_and([L(x) for x in tr]))
    if extra:
        head.append(' It also %s.' % join_and(extra))
    rows = [''.join(head), NL]
    for b in BLD_BY_TECH.get(t, []):
        rows.append(b_row(b))
    for u in UNIT_BY_TECH.get(t, []):
        rows.append(u_row(u))
    bonus_rows = collections.OrderedDict()      # one line per resource: its reveal and trade rows together
    for r in REHOME_BY_TECH.get(t, []):
        x, k, old = r['type'], r['kind'], r.get('old_tech', '')
        if k in ('building', 'unit'):
            rows.append('%s%s (existing %s): now needs %s instead of %s.%s' % (BU, B(L(x)), k, L(t), L(old), NL))
        else:
            bonus_rows.setdefault(x, []).append((k, old))
    for x, ks in bonus_rows.items():
        kinds = [k for k, old in ks]
        if len(kinds) != len(set(kinds)):
            die('re-home of %s onto %s: kind listed twice (%s)' % (x, t, REHOME_FROM))
        verb = join_and([{'bonus-reveal': 'revealed', 'bonus-trade': 'traded'}[k] for k in sorted(kinds, key=lambda k: k != 'bonus-reveal')])
        olds = []
        for k, old in sorted(ks, key=lambda kv: kv[0] != 'bonus-reveal'):
            if old not in olds:
                olds.append(old)
        was = join_and([L(o) for o in olds]) if len(olds) == 1 else '; '.join(
            '%s %s' % ({'bonus-reveal': 'revealed with', 'bonus-trade': 'traded with'}[k], L(old))
            for k, old in sorted(ks, key=lambda kv: kv[0] != 'bonus-reveal'))
        rows.append('%s%s (existing resource) is now %s with %s (was %s).%s' % (BU, B(L(x)), verb, L(t), was, NL))
    return ''.join(rows) + NL


for b in THREADS:
    ts = THREAD_TECHS[b]
    nb = [x for t in ts for x in BLD_BY_TECH.get(t, [])]
    nw = sum(1 for x in nb if cls_of(BLD[x][1]) == 'World Wonder')
    rk = collections.Counter(k for k, x in set((r['kind'].split('-')[0], r['type']) for t in ts for r in REHOME_BY_TECH.get(t, [])))
    moved = join_and(['%d %s' % (v, plural(v, {'building': 'building', 'unit': 'unit', 'bonus': 'resource'}[k]))
                      for k, v in sorted(rk.items())])
    title = hz_r7.THREADS[b][0].upper() + hz_r7.THREADS[b][1:]
    intro = ['%s: %s. Its %d technologies run from the %s era (%s) to the %s era (%s); they bring %d buildings, %d World '
             'Wonders and the National Wonder %s, which crowns the thread.%s' % (
                 title, THREAD_ROW[b]['scope'], len(ts), era_word(PLAN[ts[0]]['era']), L(ts[0]), era_word(PLAN[ts[-1]]['era']),
                 L(ts[-1]), len(nb) - nw - 1, nw, L(CAPSTONE[b]),
                 (' Existing content moved onto them: %s.' % moved) if moved else ''),
             P, 'The technologies in the order of the tree, each with what it needs, what now needs it and what it brings '
             '(costs are base costs in hammers):', P]
    page_rows(pkey(b), title, intro, [tech_block(t) for t in ts], '%s, continued.%s' % (title, P))


# ================================================================ page: civics
CAT_ORDER = []
for t, (b, el) in CIVICS.items():
    o = kidtxt(el, 'CivicOptionType')
    if o not in CAT_ORDER:
        CAT_ORDER.append(o)
CAT_ORDER = [o for o in CAT_ORDER if o not in NEW_OPTIONS] + [o for o in CAT_ORDER if o in NEW_OPTIONS]
crow = []
for o in CAT_ORDER:
    cs = sorted((t for t, (b, el) in CIVICS.items() if kidtxt(el, 'CivicOptionType') == o),
                key=lambda t: (pos_of(kidtxt(CIVICS[t][1], 'TechPrereq')) if kidtxt(CIVICS[t][1], 'TechPrereq') not in ('', 'NONE') else -1, t))
    lines = [B(name(o) + (' (new category)' if o in NEW_OPTIONS else '')), NL]
    for t in cs:
        el = CIVICS[t][1]
        tech = kidtxt(el, 'TechPrereq')
        if tech in ('', 'NONE'):
            lines.append('%s%s (no technology; the default, which everybody starts with): no effect, no upkeep.%s' % (BU, B(L(t)), NL))
            continue
        eff = c_effects(el)
        lines.append('%s%s (%s; %s): %s.%s' % (BU, B(L(t)), L(tech), c_cost(el), '; '.join(eff) if eff else 'no effect', NL))
    crow.append(''.join(lines) + NL)
intro = ['The round adds %d civics: %d in the existing categories and ten in each of two new categories, %s and %s. '
         'Each new civic is a choice beside the old ones of its era, not a step above them: what it gives, it pays for '
         'with upkeep or with a drawback.' % (len(CIVICS), sum(1 for t, (b, el) in CIVICS.items() if kidtxt(el, 'CivicOptionType') not in NEW_OPTIONS),
                                               name(NEW_OPTIONS[0]), name(NEW_OPTIONS[1])), P,
         B('The new categories'), NL,
         'Every civilization starts in %s with %s and in %s with %s. These two defaults need no technology, cost no '
         'upkeep and do nothing at all; a game begun before this round receives them when it is loaded, and nothing '
         'in it changes. The other civics of the two categories come with their technologies. The civics screen shows '
         'every category in the order of the tech tree.' % (name(NEW_OPTIONS[0]), L(DEFAULT_CIVIC[NEW_OPTIONS[0]]),
                                                            name(NEW_OPTIONS[1]), L(DEFAULT_CIVIC[NEW_OPTIONS[1]])), P,
         'By category, each civic with the technology that opens it, its upkeep and anarchy, and its effects (percent '
         'values change the city\'s yield and commerce modifiers; "a turn" values change the city\'s crime, education '
         'and the like). Civics also carry values for the Revolution game option, which these pages leave out.', P]
page_rows(pkey('CIVICS'), 'Civics', intro, crow, 'The new civics, continued.' + P)


# ================================================================ page: resources
def where_words(el):
    who = kidtxt(el, 'Type')
    bits = []
    terr = [kidtxt(x, 'TerrainType') for x in kids(kid(el, 'TerrainBooleans'))] if kid(el, 'TerrainBooleans') is not None else []
    feat = [kidtxt(x, 'FeatureType') for x in kids(kid(el, 'FeatureBooleans'))] if kid(el, 'FeatureBooleans') is not None else []
    fter = [kidtxt(x, 'TerrainType') for x in kids(kid(el, 'FeatureTerrainBooleans'))] if kid(el, 'FeatureTerrainBooleans') is not None else []
    if terr:
        bits.append('on ' + join_and([lower_name(x) for x in terr], 'or'))
    if feat:
        bits.append('in %s%s' % (join_and([lower_name(x) for x in feat], 'or'),
                                 (' (on ' + join_and([lower_name(x) for x in fter], 'or') + ')') if fter else ''))
    if not bits:
        die('%s: no terrain or feature rule to put into words' % who)
    s = '; or '.join(bits)
    relief = [w for tag, w in (('bHills', 'hills'), ('bFlatlands', 'flat land')) if kidtxt(el, tag) == '1']
    if relief:
        s += '; %s' % ' or '.join(relief)
    if kidtxt(el, 'bBonusCoastalOnly') == '1':
        s += ', only on a coast'
    lo, hi = num(el, 'iMinLatitude'), num(el, 'iMaxLatitude')
    if lo or hi:
        s += ', latitude %s' % ('%d to %d' % (lo, hi) if hi else 'from %d' % lo)
    return s


bonus_users = collections.defaultdict(list)       # bonus -> staged buildings outside batch TR that name it
for t, (b, el) in BLD.items():
    if b == 'TR':
        continue
    for x in el.iter():
        v = (x.text or '').strip()
        if v in BONUSES and t not in bonus_users[v]:
            bonus_users[v].append(t)
tr_by_bonus = collections.defaultdict(list)
for t, (b, el) in BLD.items():
    if b == 'TR':
        rb = kidtxt(el, 'RawVicinityBonus')
        if rb not in BONUSES:
            die('%s (batch TR) has no RawVicinityBonus of a new resource' % t)
        tr_by_bonus[rb].append(t)
rrows = []
for t, el in BONUSES.items():
    gives = []
    y = join_and(per(ints(el, 'YieldChanges'), YIELD, '%s %s'))
    if y:
        gives.append('its plot ' + y)
    hh = per([num(el, 'iHealth'), num(el, 'iHappiness')], ('health', 'happiness'), '%s %s')
    if hh:
        gives.append(join_and(hh) + ' in the cities it supplies')
    imps = IMPROVE.get(t, [])
    rv, tr = kidtxt(el, 'TechReveal'), kidtxt(el, 'TechCityTrade')
    seen = ('Seen and traded with %s.' % L(rv)) if rv == tr else ('Seen with %s, traded with %s.' % (L(rv), L(tr)))
    line = [BU, B(L(t)), ' (%s): %s. %s Gives %s.' % (
        'sea' if kidtxt(el, 'BonusClassType') == 'BONUSCLASS_SEAFOOD' else 'land', cap(where_words(el)), seen,
        '; '.join(gives) if gives else 'nothing by itself')]
    if imps:
        line.append(' Worked by %s.' % join_and([L(x) for x in imps], 'or'))
    if bonus_users.get(t):
        line.append(' Also used by %s.' % join_and([L(x) for x in bonus_users[t]]))
    line.append(NL)
    for x in tr_by_bonus.get(t, []):
        line.append(b_row(x).replace(BU, '[SPACE][SPACE]' + BU, 1))
    rrows.append(''.join(line) + NL)
intro = ['%d new resources join the map, all on Earth. A new map places them like every other resource; a map made '
         'before this round gets them through the Prospectors (%s). Each one is used by buildings of its own, which '
         'need the resource on a plot of your own inside the city\'s radius; it needs no improvement and no '
         'connection for that.' % (len(BONUSES), ref(pkey('OLD_GAMES'))), P,
         'Each resource: where it appears, the technology that shows it on the map and the one that lets it be traded, '
         'what it gives, the improvements that work it, and its buildings:', P]
page_rows(pkey('RESOURCES'), 'Resources', intro, rrows, 'The new resources, continued.' + P)


# ================================================================ page: stories
srows = []
for era in EVENT_ERAS:
    lst = STORY_ERA[era]
    bits = []
    for b, e in lst:
        th = PLAN[story_thread(e)]['thread']
        bits.append('%s (%s)' % (story_title(b, e), hz_r7.THREADS[th]))
    srows.append('%s%s: %d %s, one every %d turns at most, a full round every %d turns: %s.%s' % (
        BU, B(era_word(hz_r7.ERAS[era])), len(lst), plural(len(lst), 'story', 'stories'), STORY_SPACING,
        STORY_SPACING * len(lst), '; '.join(bits), NL))
obs_ok = []
for b, e in STORIES:
    era = int(re.match(r'EVENTTRIGGER_HZ_Z[A-Z]_E(\d\d)_', kidtxt(e, 'Type')).group(1))
    obs = leaves(e, 'ObsoleteTechs', 'TECH_')
    want = hz_r7.GATEWAYS[era + 2] if era + 2 < len(hz_r7.GATEWAYS) else None
    obs_ok.append(obs == ([want] if want else []))
pops = sorted(set(num(e, 'iMinPopulation') for b, e in STORIES if num(e, 'iMinPopulation')))
intro = ['Three stories for each thread, %d in all: the moment a new technology changed somebody\'s life, told as if it '
         'happened now to your people, each a true episode with its real place and time. Each offers three choices, '
         'with modest effects in the city where it happens.' % len(STORIES), P,
         B('When they come'), NL,
         'A story comes once to each civilization, after it learns the story\'s technology, in one of its cities%s. ' % (
             (' that has at least %d citizens (more in later eras)' % pops[0]) if pops else '')]
if all(obs_ok):
    intro.append('It is no longer told once the civilization reaches the era two after the story\'s own (the stories of '
                 'the last two eras are always told), so a late game does not hear Bronze Age tales. ')
intro += ['The stories of one era take turns: each has its own turn in a round of %d turns per story of the era, so at '
          'most one story of an era can come every %d turns. A story whose city or technology is not ready on its turn '
          'waits for the next round.' % (STORY_SPACING, STORY_SPACING), P,
          B('By era'), ' (title, thread)', NL]
page_rows(pkey('STORIES'), 'Stories', intro, srows, 'The stories, continued.' + P)

# ---------------------------------------------------------------- numbering
for i, p in enumerate(PAGES, 1):
    p[1] = '%s %d - %s' % (TITLE, i, p[1])
NUM = dict((p[0], p[1].split(' - ')[0]) for p in PAGES)
for p in PAGES:
    p[2] = re.sub(r'\{\{N:(\w+)\}\}', lambda m: NUM.get(m.group(1)) or die('link to unknown page %s' % m.group(1)), p[2])
    if len(p[2]) > PAGE_LIMIT:
        die('page %s is %d characters long' % (p[0], len(p[2])))

# ---------------------------------------------------------------- hints
HINTS = []          # (source batch, text)
for b in R7_BATCHES:
    for d in (os.path.join(STAGING, b), os.path.join(STAGING, b, '_work')):
        p = os.path.join(d, 'hints_%s.json' % b)
        if os.path.isfile(p):
            hs = read_json(p)
            if not isinstance(hs, list) or not all(isinstance(h, str) for h in hs):
                die('%s is not a JSON list of strings' % rel(p))
            HINTS += [(b, h.strip()) for h in hs if h.strip()]
reveal_new = [(t, kidtxt(el, 'TechReveal')) for t, el in BONUSES.items() if kidtxt(el, 'TechReveal') in PLAN]
OWN_HINTS = [
    'Round 7 weaves %d new technologies into the tech tree in %d threads: %d existing technologies now require one of '
    'them, so they are part of the road, not a side branch.' % (N_TECHS, len(THREADS), len(OLD_CHANGED)),
    'The tech tree is %d columns longer. The old technologies keep their research costs%s.' % (
        N_COLS, '; a new one costs about what its neighbours in the tree cost' if COST_RULE else ''),
    'In a game saved before round 7, "The Old Books" offers once to enter the new technologies you skipped in your '
    'records at once; or research them one by one - they are cheap, and several can finish in one turn.',
    'A game saved after any civilization learnt a technology of round 7 can no longer be loaded once the Horizons pack '
    'is removed.',
    'Two new civic categories, %s and %s, start every civilization on %s and %s, which do nothing and cost nothing; '
    'their other civics come with the new technologies.' % (name(NEW_OPTIONS[0]), name(NEW_OPTIONS[1]),
                                                            name(DEFAULT_CIVIC[NEW_OPTIONS[0]]), name(DEFAULT_CIVIC[NEW_OPTIONS[1]])),
    'Each of the %d threads is crowned by a National Wonder that needs several of the thread\'s own buildings in your '
    'empire.' % len(THREADS),
    'On a map made before round 7, "The Prospectors" offer once to place the %d new map resources; computer players '
    'are never asked, and the answer holds for the whole world.' % len(MAP_BONUSES),
    'The buildings of the new resources only need the resource on your own land inside the city\'s radius; it does '
    'not have to be improved or connected.',
    'The %d stories of round 7 take turns within their era: at most one story of an era can come every %d turns.' % (
        len(STORIES), STORY_SPACING),
    'With the game option No Events there are no round-7 stories, no Old Books and no Prospectors.',
]
if reveal_new:
    OWN_HINTS.append('%s %s on the map only once you know %s.' % (
        join_and([name(t) for t, x in reveal_new]), 'shows' if len(reveal_new) == 1 else 'show',
        join_and(sorted(set(name(x) for t, x in reveal_new)), 'or')))
HINTS += [('TY', h) for h in OWN_HINTS]
_seen = set()
for b, h in HINTS:
    k = h.strip().lower()
    if k in _seen:
        die('hint listed twice: %r' % h[:80])
    _seen.add(k)

# ---------------------------------------------------------------- great-people names
GP_ROWS, GP_DROPPED = [], []      # (batch, unit, name, key); (batch, name, why)
_gp_seen = {}
for b in R7_BATCHES:
    for d in (os.path.join(STAGING, b), os.path.join(STAGING, b, '_work')):
        p = os.path.join(d, 'gp_names_%s.tsv' % b)
        if not os.path.isfile(p):
            continue
        head, rows = read_tsv(p)
        if head[:2] != ['unit', 'name']:
            die('%s: header %s (expected unit  name  note)' % (rel(p), head))
        for r in rows:
            nm, unit = r['name'].strip(), r['unit'].strip()
            if not nm:
                continue
            if unit not in GP_UNITS:
                die('%s: %s has unknown unit %s' % (rel(p), nm, unit))
            k = re.sub(r'[^a-z0-9]', '', nm.lower())
            if k in TAKEN_NAMES:
                GP_DROPPED.append((b, nm, 'already in the game (%s %s)' % TAKEN_NAMES[k]))
                continue
            if k in _gp_seen:
                GP_DROPPED.append((b, nm, 'also named by batch %s' % _gp_seen[k]))
                continue
            _gp_seen[k] = b
            key = 'TXT_KEY_GREAT_PERSON_HZ_' + re.sub(r'[^A-Z0-9]+', '_', nm.upper()).strip('_')
            if key in TAKEN_KEYS or key in NAMES:
                die('text key %s of %s (%s) already exists in the game' % (key, nm, b))
            if any(key == x[3] for x in GP_ROWS):
                die('two names give the key %s' % key)
            GP_ROWS.append((b, unit, nm, key))


# ---------------------------------------------------------------- writing
def clean(s):
    if '%' in s:
        die('percent sign in guide text: %r' % s[max(0, s.index('%') - 40):s.index('%') + 20])
    s = s.replace('&', 'and').replace('<', '(').replace('>', ')')
    out = []
    for ch in s:
        if ord(ch) < 128:
            out.append(ch)
        elif ch in '–—':
            out.append('-')
        elif ch in '‘’':
            out.append("'")
        elif ch in '“”':
            out.append('"')
        else:
            out.append('&#%d;' % ord(ch))
    return ''.join(out)


def write(path, lines):
    data = '\n'.join(lines)
    data.encode('ascii')
    tmp = path + '.tmp'
    with io.open(tmp, 'w', encoding='ascii', newline='\n') as f:
        f.write(data)
    os.replace(tmp, path)
    print('wrote', rel(path))


def notes():
    cnt = collections.Counter(cls_of(el) for t, (b, el) in BLD.items() if b in THREADS)
    L_ = ['# Batch TY - the guide to round 7 "Tapestry" (generated by tools/gen_ty.py; do not edit by hand)', '',
          'Pages in the Civilopedia under Concepts, "%s 1" to "%s %d"; loading-screen hints; great-person names. '
          'Everything is read from the staged batches and the plan at run time (see the docstring of tools/gen_ty.py). '
          'Checker: `python staging/TY/_work/verify_ty.py`.' % (TITLE, TITLE, len(PAGES)), '',
          '## Last run', '',
          '| page | key | characters |', '|---|---|---|']
    L_ += ['| %s | %s | %s |' % (t, k, n(len(body))) for k, t, body in PAGES]
    L_ += ['', '| what | count |', '|---|---|',
           '| technologies | %d |' % N_TECHS, '| inserted columns | %d |' % N_COLS,
           '| old technologies with a new prerequisite | %d |' % len(OLD_CHANGED),
           '| thread buildings (ordinary) | %d |' % cnt['building'], '| World Wonders | %d |' % cnt['World Wonder'],
           '| National Wonders (capstones) | %d |' % cnt['National Wonder'], '| thread units | %d |' % len(UNITS),
           '| civics | %d |' % len(CIVICS), '| map resources | %d |' % len(BONUSES),
           '| resource buildings (TR) | %d |' % sum(1 for t, (b, el) in BLD.items() if b == 'TR'),
           '| re-homes | %d buildings and units; %d resources (%d reveal / trade rows); from %s |' % (
               len(RH_THINGS), len(RH_BONUS), len(REHOMES) - len(RH_THINGS), REHOME_FROM), '| stories | %d |' % len(STORIES),
           '| hints | %d (%d from the batches, %d of the guide) |' % (len(HINTS), len(HINTS) - len(OWN_HINTS), len(OWN_HINTS)),
           '| great-person names | %d written, %d left out |' % (len(GP_ROWS), len(GP_DROPPED)), '']
    L_ += ['## Names left out', '']
    L_ += ['* %s (%s): %s' % (nm, b, why) for b, nm, why in GP_DROPPED] or ['none']
    L_ += ['', '## Decisions', '',
           '* Re-homes: `content/r7/rehome_accepted.tsv` when it exists (all its rows, resource rows included); until then '
           'the batches\' proposals, buildings and units only. Re-run the generator after the coordinator writes the table.',
           '* A row is "listed" where it is a bold entry `[BOLD][LINK=Type]`; links elsewhere (a technology line naming its '
           'civics and resources) are cross-references. The resource buildings of batch TR are listed under their resource '
           'on the Resources pages, not under their technology.',
           '* The capstone is the one National Wonder of each thread (the generator stops if a thread has another number).',
           '* Revolution-option values of civics are left out (the option is off in the player\'s game); the Civics page says so.',
           '* The "Properties" fire-hazard value (PROPERTY_FLAMMABILITY) of buildings is left out; any other static property stops the run.',
           '* Story titles come from each story batch\'s generator table (`_work/gen_z?.py`, the story(...) calls), because the '
           'titles live only there and in XML comments.',
           '* Great-person names: every batch\'s gp_names table in batch order; a name already in the game '
           '(names_existing_r7.tsv, any kind, rows of round-7 batches ignored) or named by an earlier batch is left out.',
           '* The guide\'s own hints are written in the generator (with numbers read at run time), not in a hints_TY.json, '
           'so that the validator\'s per-batch hint rules (two per batch, none shared) are not applied to the collected list.',
           '']
    write(os.path.join(TY, 'notes_TY.md'), L_)


def main():
    os.makedirs(OUT_M, exist_ok=True)
    os.makedirs(OUT_T, exist_ok=True)
    c = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch TY: player guide to round 7 "Tapestry" (Civilopedia, Concepts). Generated by tools/gen_ty.py -->',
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
    h = ['<?xml version="1.0"?>', '<!-- Horizons module, batch TY: loading-screen hints of round 7 "Tapestry" (the threads\' own and the guide\'s). Generated by tools/gen_ty.py -->',
         '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<HintInfos>']
    for i, (b, s) in enumerate(HINTS, 1):
        h += ['\t\t<HintInfo>', '\t\t\t<Description>TXT_KEY_HZ_TAPESTRY_HINT_%d</Description>' % i, '\t\t</HintInfo>']
        t += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_HZ_TAPESTRY_HINT_%d</Tag>' % i, '\t\t<English>%s</English>' % clean(s), '\t</TEXT>']
    h += ['\t</HintInfos>', '</Civ4Hints>', '']
    by_unit = collections.OrderedDict()
    for b, unit, nm, key in GP_ROWS:
        by_unit.setdefault(unit, []).append(key)
        t += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % clean(nm), '\t</TEXT>']
    t += ['</Civ4GameText>', '']
    zp = os.path.join(OUT_M, 'zDepend_Horizons_TY_CIV4UnitInfos.xml')
    if GP_ROWS:
        u = ["<?xml version='1.0' encoding='UTF-8'?>",
             '<!-- Horizons module, batch TY: great-person names of the people of round 7\'s threads (their batches\' gp_names tables).',
             '     Merge entries (Type + UniqueNames + restated FormationType) exactly as zDepend_Horizons_AG_CIV4UnitInfos.xml. Generated by tools/gen_ty.py -->',
             '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
        for unit in GP_UNITS:
            if unit in by_unit:
                u += ['\t\t<UnitInfo>', '\t\t\t<Type>%s</Type>' % unit, '\t\t\t<UniqueNames>']
                u += ['\t\t\t\t<UniqueName>%s</UniqueName>' % k for k in by_unit[unit]]
                u += ['\t\t\t</UniqueNames>', '\t\t\t<FormationType>FORMATION_TYPE_DEFAULT</FormationType>', '\t\t</UnitInfo>']
        u += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
        write(zp, u)
    elif os.path.exists(zp):
        os.remove(zp)
    write(os.path.join(OUT_M, 'Horizons_TY_CIV4NewConceptInfos.xml'), c)
    write(os.path.join(OUT_M, 'Horizons_TY_CIV4Hints.xml'), h)
    write(os.path.join(OUT_T, 'Horizons_TY_CIV4GameText.xml'), t)
    notes()
    for key, title, body in PAGES:
        print('  %-26s %-50s %6d chars' % (key, title, len(body)))
    print('%d pages, %d hints, %d names (%d left out); technologies %d, buildings %d, World Wonders %d, National Wonders %d, '
          'units %d, civics %d, resources %d (+%d buildings), re-homes %d buildings/units + %d resources (%d rows), '
          'stories %d; re-homes from %s' % (
              len(PAGES), len(HINTS), len(GP_ROWS), len(GP_DROPPED), N_TECHS, len(ORD), len(WW), len(NW), len(UNITS),
              len(CIVICS), len(BONUSES), sum(1 for t, (b, el) in BLD.items() if b == 'TR'), len(RH_THINGS), len(RH_BONUS),
              len(REHOMES) - len(RH_THINGS), len(STORIES), REHOME_FROM))


if __name__ == '__main__':
    main()
