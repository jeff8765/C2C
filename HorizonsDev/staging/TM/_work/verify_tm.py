# -*- coding: utf-8 -*-
"""Checker for batch TM (round 7, thread the Remedy): the rules of this batch that hz_validate.py cannot know.
Reads the GENERATED files (not gen_tm.py's table), so it checks what will be installed.

    python verify_tm.py
"""
import csv, glob, io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
TM = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TM))
MOD = os.path.dirname(HZ)
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = ''
problems, notes = [], []


def P(msg):
    problems.append(msg)


def tsv(path):
    with io.open(path, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def ln(e):
    return e.tag.split('}')[-1]


# ---------------------------------------------------------------- the plan and the frozen cost columns
plan = [r for r in tsv(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv')) if r['thread'] == 'TM']
plan_all = dict((r['type'], r) for r in tsv(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv')))
mine = [r['type'] for r in plan]
col = {}
for r in tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')):
    try:
        col[r.get('type') or r.get('Type')] = float(r['cost_col'])
    except (ValueError, KeyError):
        pass

# ---------------------------------------------------------------- the generated building file
bx = os.path.join(TM, 'Modules', 'Horizons', 'Horizons_TM_CIV4BuildingInfos.xml')
B = {}
for e in ET.parse(bx).getroot().iter():
    if ln(e) == 'BuildingInfo':
        d = dict((ln(c), c) for c in e)
        B[d['Type'].text] = d


def txt(d, tag):
    return d[tag].text.strip() if tag in d and d[tag].text else ''


def kids(d, tag, sub=None):
    if tag not in d:
        return []
    out = []
    for c in d[tag]:
        if sub is None:
            out.append(c.text.strip())
        else:
            out.append(dict((ln(x), x) for x in c))
    return out


def kind(d):
    if txt(d, 'iMaxGlobalInstances') == '1':
        return 'WW'
    if txt(d, 'iMaxPlayerInstances') == '1':
        return 'NW'
    return 'REG'


# live buildings: Type -> PrereqTech
live_tech = dict((t, v.get('tech')) for t, v in R['buildings'].items())
# live bonuses: Type -> TechCityTrade
bonus_trade = {}
for f in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Terrain', '*BonusInfos.xml')) + \
        glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BonusInfos.xml'), recursive=True):
    try:
        root = ET.parse(f).getroot()
    except ET.ParseError:
        continue
    for e in root.iter():
        if ln(e) == 'BonusInfo':
            d = dict((ln(c), (c.text or '').strip()) for c in e)
            if d.get('Type'):
                bonus_trade.setdefault(d['Type'], d.get('TechCityTrade', ''))

# other round-7 batches (their Types must never be named)
R7_BATCHES = set(r['thread'] for r in plan_all.values()) | set(['TV', 'TI', 'TR', 'TX', 'TY', 'ZA', 'ZB', 'ZC'])
foreign = set()
for b in R7_BATCHES - set(['TM']):
    for f in glob.glob(os.path.join(HZ, 'staging', b, 'Modules', '**', '*.xml'), recursive=True):
        try:
            for m in re.finditer(r'<Type>([A-Z0-9_]+)</Type>', open(f, encoding='utf-8', errors='replace').read()):
                foreign.add(m.group(1))
        except OSError:
            pass

# ---------------------------------------------------------------- 1. quotas and coverage
counts = {'REG': 0, 'WW': 0, 'NW': 0}
unlocks = dict((t, 0) for t in mine)
for t, d in B.items():
    counts[kind(d)] += 1
    pt = txt(d, 'PrereqTech')
    if pt not in mine:
        P('%s: PrereqTech %s is not a technology of thread TM' % (t, pt))
    elif kind(d) == 'REG':
        unlocks[pt] += 1
if counts['REG'] < 13:
    P('only %d ordinary buildings; the quota is 13' % counts['REG'])
if counts['WW'] != 6 or counts['NW'] != 1:
    P('World / National Wonders %d / %d; the quota is 6 / 1' % (counts['WW'], counts['NW']))
for t, n in unlocks.items():
    if not n:
        P('%s unlocks no ordinary building' % t)
if glob.glob(os.path.join(TM, 'Modules', 'Horizons', '*UnitInfos.xml')):
    P('the thread quota has no units, but a unit file exists')

# ---------------------------------------------------------------- 2. costs, house rules, references
SPACE = set(['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
             'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM'])
obs_of = dict((t, txt(d, 'ObsoleteTech')) for t, d in B.items())
for t, d in B.items():
    k = kind(d)
    tech = txt(d, 'PrereqTech')
    c = col.get(tech)
    cats = set(kids(d, 'MapCategoryTypes'))
    space = bool(cats & SPACE)
    cost = int(txt(d, 'iCost'))
    if space:
        if cats != SPACE:
            P('%s: a space building of this batch lists all seven space categories (Sol-wide)' % t)
        if txt(d, 'iHurryCostModifier') != '10000' or not str(cost).endswith('55') or not 4555 <= cost <= 5955:
            P('%s: space house rules (hurry 10000, Nanotech cost 4,555-5,955 ending in 55)' % t)
    else:
        if cats != set(['MAPCATEGORY_EARTH']):
            P('%s: Earth building without MAPCATEGORY_EARTH alone' % t)
        want = COST_BASE[int(c)] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
        if cost != want:
            P('%s: iCost %d, the table at cost column %d says %d' % (t, cost, c, want))
        if txt(d, 'iHurryCostModifier') != '100':
            P('%s: iHurryCostModifier must be 100 on Earth' % t)
    ob = txt(d, 'ObsoleteTech')
    if ob and col.get(ob, 0) <= c:
        P('%s: ObsoleteTech %s is not later than %s' % (t, ob, tech))
    # every building named: own or live, never another round-7 batch, available in time
    named = kids(d, 'PrereqInCityBuildings') + kids(d, 'PrereqOrBuildings') + \
        [x['BuildingType'].text for x in kids(d, 'PrereqAmountBuildings', 1)] + \
        [x['BuildingType'].text for x in kids(d, 'GlobalBuildingExtraCommerces', 1)] + \
        [x['BuildingType'].text for x in kids(d, 'BuildingHappinessChanges', 1)] + \
        ([txt(d, 'FreeBuilding')] if txt(d, 'FreeBuilding') else [])
    for b in named:
        if b in foreign:
            P('%s names %s, a Type of another round-7 batch' % (t, b))
        elif b not in B and b not in live_tech:
            P('%s names %s, which is neither live nor of this batch' % (t, b))
    gates = kids(d, 'PrereqInCityBuildings') + [x['BuildingType'].text for x in kids(d, 'PrereqAmountBuildings', 1)]
    for b in gates:
        bt = txt(B[b], 'PrereqTech') if b in B else live_tech.get(b)
        if bt and col.get(bt, 999) > c:
            P('%s: required building %s arrives at column %s, later than %s (%s)' % (t, b, col.get(bt), tech, c))
    ors = kids(d, 'PrereqOrBuildings')
    if ors:
        first = min(col.get(txt(B[b], 'PrereqTech') if b in B else live_tech.get(b), 999) for b in ors)
        if first > c:
            notes.append('%s: earliest of its OR buildings arrives at column %s (its tech: %s) - it waits for it' % (t, first, c))
    for bon in ([txt(d, 'Bonus')] if txt(d, 'Bonus') else []) + kids(d, 'PrereqBonuses'):
        tr = bonus_trade.get(bon)
        if tr is None:
            P('%s: bonus %s unknown' % (t, bon))
        elif col.get(tr, 999) > c:
            P('%s: required bonus %s is traded only from %s (column %s), later than %s' % (t, bon, tr, col.get(tr), c))
    if k == 'WW':
        # population gate: the continuous iPrereqPopulation or (since the round-7 review) the one-time
        # ConstructCondition <Greater><AttributeType>ATTRIBUTE_POPULATION ...
        pop_cc = 'ConstructCondition' in d and 'ATTRIBUTE_POPULATION' in ET.tostring(d['ConstructCondition'], encoding='unicode')
        if not (txt(d, 'iPrereqPopulation') or pop_cc) or not kids(d, 'PrereqInCityBuildings'):
            P('%s: a World Wonder of this batch has a population gate and a building of the thread or the craft in the city' % t)
        if 'MovieDefineTag' not in d:
            P('%s: World Wonder without MovieDefineTag' % t)
    if txt(d, 'FreeBuilding') and (txt(d, 'FreeBuilding') not in B or kind(B[txt(d, 'FreeBuilding')]) != 'REG'):
        P('%s: FreeBuilding must be an ordinary building of this batch' % t)

# ---------------------------------------------------------------- 3. the capstone
caps = [t for t, d in B.items() if kind(d) == 'NW']
for t in caps:
    d = B[t]
    if mine.index(txt(d, 'PrereqTech')) < 3:
        P('%s: the capstone sits on an early technology of the thread' % t)
    amt = kids(d, 'PrereqAmountBuildings', 1)
    req = [x['BuildingType'].text for x in amt]
    if not 2 <= len(req) <= 3 or any(b not in B or kind(B[b]) != 'REG' for b in req):
        P('%s: capstone must require two or three of the thread\'s own ordinary buildings' % t)
    if not any(not obs_of.get(b) for b in req):
        P('%s: no required building that never obsoletes (an obsolete prerequisite is waived)' % t)
    boosted = [x['BuildingType'].text for x in kids(d, 'GlobalBuildingExtraCommerces', 1)]
    if not set(req) <= set(boosted):
        P('%s: the capstone must strengthen the buildings it requires' % t)

# ---------------------------------------------------------------- 4. texts
gx = os.path.join(TM, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TM_CIV4GameText.xml')
raw = open(gx, 'rb').read()
if any(b > 126 for b in raw):
    P('GameText holds non-ASCII bytes')
text = {}
for e in ET.fromstring(raw).iter():
    if ln(e) == 'TEXT':
        d = dict((ln(c), c.text or '') for c in e)
        text[d['Tag']] = d.get('English', '')
for r in plan:
    k = 'TXT_KEY_' + r['type']
    if text.get(k) != r['name']:
        P('%s: name text %r, plan %r' % (r['type'], text.get(k), r['name']))
    q = text.get(k + '_QUOTE', '')
    if not re.match(r'^".+" - \S', q) or len(q) > 220 or re.search(r'[()\[\]]', q):
        P('%s: quote not in the form "Quotation." - Author (<= 220 chars, no brackets)' % r['type'])
for t in B:
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in text:
            P('%s: text %s missing' % (t, suf or 'name'))
for k, v in text.items():
    if re.search(r'[%<>&]|--', v):
        P('%s: forbidden character' % k)
names_seen = {}
for t in B:
    n = text.get('TXT_KEY_' + t, '').lower()
    if n in names_seen:
        P('display name %r used twice' % n)
    names_seen[n] = t
    if n in [r['name'].lower() for r in plan_all.values()]:
        P('%s: display name equals a technology name' % t)

# ---------------------------------------------------------------- 5. tables
tt = tsv(os.path.join(TM, 'techs_TM.tsv'))
if [r['type'] for r in tt] != mine:
    P('techs_TM.tsv does not list the thread\'s technologies in plan order')
if sum(1 for r in tt if r['effects'].strip()) * 3 > len(mine):
    P('more than a third of the technologies carry a direct effect')
art = tsv(os.path.join(TM, 'art_TM.tsv'))
have = set((r['id'], r['kind']) for r in art)
for r in plan:
    if ('hz_tech_' + r['type'][8:].lower(), 'icon') not in have:
        P('art: no icon for %s' % r['type'])
for t, d in B.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in have or (kind(d) != 'REG' and (i, 'splash') not in have):
        P('art: missing row for %s' % t)
rh = tsv(os.path.join(TM, 'rehome_TM.tsv'))
for r in rh:
    if r['new_tech'] not in mine or not re.search(r'SAFE-(EARLIER|SAME|LATER)', r['why']):
        P('rehome %s: not one of our technologies or no SAFE verdict' % r['type'])
gp = tsv(os.path.join(TM, 'gp_names_TM.tsv'))
if not 8 <= len(gp) <= 12:
    P('gp_names: %d names' % len(gp))
hints = json.load(open(os.path.join(TM, 'hints_TM.json'), encoding='utf-8'))
if len(hints) != 2:
    P('hints: %d' % len(hints))

# ---------------------------------------------------------------- report
print('batch TM: %d technologies, %d buildings (REG %d, WW %d, NW %d), %d re-homes, %d great-person names' % (
    len(mine), len(B), counts['REG'], counts['WW'], counts['NW'], len(rh), len(gp)))
for n in notes:
    print('  note: ' + n)
for p in problems:
    print('  PROBLEM: ' + p)
print('verify_tm: %d problems' % len(problems))
sys.exit(1 if problems else 0)
