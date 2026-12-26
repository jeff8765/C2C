# -*- coding: ascii -*-
"""Checker for batch TP (round 7, the Purse): the rules of this batch that hz_validate.py cannot know.

    python verify_tp.py

Reads the GENERATED files (not gen_tp.py's table), so it also catches a hand edit. Prints one line per problem and
a final 'verify_tp: N problems'.
"""
import csv, glob, io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
TP = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TP))
MOD = os.path.dirname(HZ)
R7 = os.path.join(HZ, 'content', 'r7')
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
QUOTA = {'ORD': 8, 'WW': 5, 'NW': 1}       # WW 5: the coordinator added the Palazzo San Giorgio
PROBLEMS = []


def bad(msg):
    PROBLEMS.append(msg)
    print('  PROBLEM ' + msg)


def read_tsv(path):
    with io.open(path, encoding='utf-8') as f:
        rows = list(csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    return [dict(zip(rows[0], r)) for r in rows[1:] if r]


def strip(tag):
    return tag.split('}', 1)[-1]


def kids(el):
    return list(el) if el is not None else []


PLAN = dict((r['type'], r) for r in read_tsv(os.path.join(R7, 'TECH_PLAN_R7.tsv')))
MINE = [t for t, r in PLAN.items() if r['thread'] == 'TP']
ORDER = sorted(MINE, key=lambda t: float(PLAN[t]['x_new']))
COLS = dict((r['type'], int(r['cost_col'])) for r in read_tsv(os.path.join(R7, 'cost_columns.tsv'))
            if r.get('cost_col', '').isdigit())
for t in MINE:
    COLS[t] = int(PLAN[t]['cost_col'])
COST = {}
for line in io.open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) >= 6 and p[0].isdigit():
        COST[int(p[0])] = {'ORD': int(p[2]), 'NW': int(p[3]), 'WW': int(p[5])}

# live bonuses: TechCityTrade (a bonus does nothing before it)
CITY_TRADE = {}
for f in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Terrain', '*BonusInfos.xml')):
    raw = io.open(f, encoding='utf-8', errors='replace').read()
    raw = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), raw, flags=re.S)
    for m in re.finditer(r'<BonusInfo>(.*?)</BonusInfo>', raw, re.S):
        t = re.search(r'<Type>(\w+)</Type>', m.group(1))
        c = re.search(r'<TechCityTrade>(\w+)</TechCityTrade>', m.group(1))
        if t:
            CITY_TRADE[t.group(1)] = c.group(1) if c else None

# live building Types and their techs (hz_refs.json, the validator's own cache) and the Types of other batches
REFS = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
LIVE_B = REFS['buildings']

# ------------------------------------------------------------------ buildings
bx = os.path.join(TP, 'Modules', 'Horizons', 'Horizons_TP_CIV4BuildingInfos.xml')
root = ET.parse(bx).getroot()
B = {}
for bi in root.iter(NS + 'BuildingInfo'):
    d = {}
    for c in bi:
        d[strip(c.tag)] = c
    B[d['Type'].text] = d


def kind(d):
    if 'iMaxGlobalInstances' in d:
        return 'WW'
    if 'iMaxPlayerInstances' in d:
        return 'NW'
    return 'ORD'


def names_in(d, tag, child='BuildingType'):
    if tag not in d:
        return []
    out = []
    for c in d[tag].iter():
        if strip(c.tag) == child:
            out.append(c.text)
    return out


count = {'ORD': 0, 'WW': 0, 'NW': 0}
unlocks = dict((t, []) for t in MINE)
for t, d in B.items():
    k = kind(d)
    count[k] += 1
    tech = d['PrereqTech'].text
    if tech not in MINE:
        bad('%s: PrereqTech %s is not a TP technology' % (t, tech))
        continue
    unlocks[tech].append((k, t))
    extra = names_in(d, 'TechTypes', 'PrereqTech')
    col = max([COLS[tech]] + [COLS[x] for x in extra])
    if int(d['iCost'].text) != COST[col][k]:
        bad('%s: iCost %s, the table at column %d says %d' % (t, d['iCost'].text, col, COST[col][k]))
    if 'ObsoleteTech' in d and COLS.get(d['ObsoleteTech'].text, 0) <= COLS[tech]:
        bad('%s: ObsoleteTech %s is not later than %s' % (t, d['ObsoleteTech'].text, tech))
    # every building named: own batch or live (never another round-7 batch)
    for tag in ('PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqAmountBuildings', 'GlobalBuildingExtraCommerces'):
        for n in names_in(d, tag):
            if n not in B and n not in LIVE_B:
                bad('%s: %s names %s, neither of this batch nor live' % (t, tag, n))
            elif n in LIVE_B and not LIVE_B[n].get('live', True):
                bad('%s: %s names %s, which is not live' % (t, tag, n))
    # bonuses must be tradeable in the city no later than the building's own column
    bons = [d['Bonus'].text] if 'Bonus' in d else []
    bons += names_in(d, 'PrereqBonuses', 'Bonus') + names_in(d, 'BonusCommercePercentChanges', 'BonusType')
    for bn in bons:
        if bn not in CITY_TRADE:
            bad('%s: bonus %s is not a live bonus' % (t, bn))
            continue
        ct = CITY_TRADE[bn]
        if ct and COLS.get(ct, 999) > col:
            bad('%s: bonus %s works only from %s (column %s), after the building (column %d)' % (t, bn, ct, COLS.get(ct), col))
    if k != 'ORD' and 'MovieDefineTag' not in d:
        bad('%s: wonder without MovieDefineTag' % t)
for k, n in QUOTA.items():
    if count[k] != n:
        bad('quota: %d %s, the thread row asks for %d' % (count[k], k, n))
for t in MINE:
    if not any(k == 'ORD' for k, _ in unlocks[t]):
        bad('%s unlocks no ordinary building of the batch' % t)

# the capstone
caps = [t for t, d in B.items() if kind(d) == 'NW']
for t in caps:
    d = B[t]
    pos = ORDER.index(d['PrereqTech'].text)
    if pos < 2:
        bad('%s: capstone on the %d. technology of %d (middle or later wanted)' % (t, pos + 1, len(ORDER)))
    need = names_in(d, 'PrereqAmountBuildings')
    own = [n for n in need if n in B and kind(B[n]) == 'ORD']
    if not 2 <= len(own) <= 3:
        bad('%s: PrereqAmountBuildings names %d of the thread\'s ordinary buildings (two or three wanted)' % (t, len(own)))
    if not any('ObsoleteTech' not in B[n] for n in own):
        bad('%s: every required building obsoletes (an obsolete prerequisite is waived)' % t)
    g = names_in(d, 'GlobalBuildingExtraCommerces')
    if not g or any(n not in B for n in g):
        bad('%s: GlobalBuildingExtraCommerces must strengthen the thread\'s own buildings (%s)' % (t, g))

# ------------------------------------------------------------------ texts
tx = os.path.join(TP, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TP_CIV4GameText.xml')
T = {}
for el in ET.parse(tx).getroot():
    tag = el.find('{http://www.firaxis.com}Tag')
    en = el.find('{http://www.firaxis.com}English')
    T[tag.text] = en.text or ''
raw = io.open(tx, 'rb').read()
if any(b > 126 for b in raw):
    bad('game text holds non-ASCII bytes')
for k, v in T.items():
    if any(ch in v for ch in '%<>&[]'):
        bad('%s: forbidden character' % k)
    if k.endswith('_STRATEGY') and re.search(r'\d', v):
        bad('%s: digits in a strategy text' % k)
for t in MINE:
    b = 'TXT_KEY_' + t
    if T.get(b) != PLAN[t]['name']:
        bad('%s: name %r is not the plan\'s %r' % (t, T.get(b), PLAN[t]['name']))
    q = T.get(b + '_QUOTE', '')
    if not re.match(r'^"[^"]+" - \S', q) or len(q) > 220 or '(' in q:
        bad('%s: quote shape' % t)
    n = len(T.get(b + '_PEDIA', '').split())
    if not 120 <= n <= 200:
        bad('%s: pedia %d words' % (t, n))
for t in B:
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in T:
            bad('%s: text %s missing' % (t, suf or 'name'))
    n = len(T.get('TXT_KEY_' + t + '_PEDIA', '').split())
    if not 90 <= n <= 160:
        bad('%s: pedia %d words' % (t, n))

# names: not a display name of the game, not of another staged batch
names_live = set()
for line in io.open(os.path.join(R7, 'names_existing_r7.tsv'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) >= 3:
        names_live.add(re.sub(r'[^a-z0-9]', '', p[2].lower()))
for t in B:
    if re.sub(r'[^a-z0-9]', '', T.get('TXT_KEY_' + t, '').lower()) in names_live:
        bad('%s: display name %r is already in the game' % (t, T.get('TXT_KEY_' + t)))

# ------------------------------------------------------------------ tables
techs = read_tsv(os.path.join(TP, 'techs_TP.tsv'))
if sorted(r['type'] for r in techs) != sorted(MINE):
    bad('techs_TP.tsv rows differ from the plan')
if sum(1 for r in techs if r['effects'].strip()) * 3 > len(MINE):
    bad('more than a third of the technologies carry a direct effect')
art = read_tsv(os.path.join(TP, 'art_TP.tsv'))
have = set((r['id'], r['kind']) for r in art)
for t in MINE:
    if ('hz_tech_' + t[8:].lower(), 'icon') not in have:
        bad('art: no icon for %s' % t)
for t, d in B.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in have:
        bad('art: no icon for %s' % t)
    if kind(d) != 'ORD' and (i, 'splash') not in have:
        bad('art: no splash for %s' % t)
reh = read_tsv(os.path.join(TP, 'rehome_TP.tsv'))
for r in reh:
    if r['new_tech'] not in MINE:
        bad('rehome %s: %s is not a TP technology' % (r['type'], r['new_tech']))
    if not re.search(r'SAFE-(SAME|EARLIER|LATER)', r['why']):
        bad('rehome %s: no SAFE verdict in why' % r['type'])
    if r['type'] not in LIVE_B:
        bad('rehome %s: not a live building' % r['type'])
    elif LIVE_B[r['type']]['tech'] != r['old_tech']:
        bad('rehome %s: old_tech %s, live %s' % (r['type'], r['old_tech'], LIVE_B[r['type']]['tech']))
gp = read_tsv(os.path.join(TP, 'gp_names_TP.tsv'))
if not 8 <= len(gp) <= 12:
    bad('gp names: %d rows' % len(gp))
hints = json.load(open(os.path.join(TP, 'hints_TP.json')))
if len(hints) != 2:
    bad('hints: %d' % len(hints))

print('buildings %d (ORD %d, WW %d, NW %d); technologies %d; re-homes %d; great people %d'
      % (len(B), count['ORD'], count['WW'], count['NW'], len(MINE), len(reh), len(gp)))
for t in ORDER:
    print('  %-34s col %-3d %s' % (t, COLS[t], ', '.join('%s %s' % (k, x[len('BUILDING_HZ_'):]) for k, x in unlocks[t])))
print('verify_tp: %d problems' % len(PROBLEMS))
sys.exit(1 if PROBLEMS else 0)
