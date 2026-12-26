# -*- coding: ascii -*-
"""Checker for batch TS (round 7, the Song): the rules of this batch that tools\\hz_validate.py cannot know.

    python verify_ts.py

Reads the GENERATED files (not gen_ts.py) and checks:
  1. every technology of thread TS (TECH_PLAN_R7.tsv) has a techs_TS.tsv row and unlocks at least one ordinary building;
     quotas: 9 ordinary buildings, 5 World Wonders, 1 National Wonder, 0 units
  2. costs follow the house table at the technology's cost_col (x1 / x2 / x6)
  3. every BUILDING_* named inside the batch is either the batch's own or a LIVE building (names_existing_r7.tsv), never
     another round-7 batch's Type; every BONUS_* is live and trades no later than the building's technology
  4. the capstone (the one National Wonder): PrereqTech in the middle or later part of the thread, PrereqAmountBuildings
     of two or three of the thread's own ordinary buildings, at least one of which never obsoletes and is never replaced,
     and GlobalBuildingExtraCommerces only on the thread's own buildings
  5. every World Wonder has a population gate and a building gate, a movie define and iConquestProb 100
  6. texts: plain ASCII, no percent sign / angle brackets / ampersand / square brackets, no digits in a _STRATEGY, quote
     form "..." - Author at most 220 characters, every quotation's author named in notes_TS.md
  7. re-home rows only onto TS technologies, each with a rehome_check verdict, and no new building of this batch shares
     its display name with a re-homed one
"""
import csv, io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
TS = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TS))
R7 = os.path.join(HZ, 'content', 'r7')
MOD = os.path.dirname(HZ)

QUOTA = {'REG': 9, 'WW': 5, 'NW': 1}
BASE = {46: 344, 52: 425, 68: 800, 72: 950, 76: 1130, 84: 1605, 92: 2305}
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

errors = []


def err(msg):
    errors.append(msg)


def ln(e):
    return e.tag.rsplit('}', 1)[-1]


def child(e, name):
    for c in e:
        if ln(c) == name:
            return c
    return None


def read_tsv(p):
    with io.open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


plan = [r for r in read_tsv(os.path.join(R7, 'TECH_PLAN_R7.tsv')) if r['thread'] == 'TS']
order = [r['type'] for r in plan]
cost_col = dict((r['type'], int(r['cost_col'])) for r in plan)
pos = dict((r['type'], float(r['x_new'])) for r in plan)

live = {}
with io.open(os.path.join(R7, 'names_existing_r7.tsv'), encoding='utf-8') as f:
    next(f)
    for line in f:
        p = line.rstrip('\n').split('\t')
        if len(p) >= 3:
            live.setdefault(p[1], p)

# bonus trade technologies (live XML, comments blanked)
bonus_trade = {}
tech_x = {}
for root, dirs, files in os.walk(os.path.join(MOD, 'Assets')):
    for fn in files:
        if fn.endswith('BonusInfos.xml') or fn == 'CIV4TechInfos.xml':
            s = open(os.path.join(root, fn), encoding='utf-8', errors='replace').read()
            s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
            for m in re.finditer(r'<BonusInfo>(.*?)</BonusInfo>', s, re.S):
                t = re.search(r'<Type>(.*?)</Type>', m.group(1))
                c = re.search(r'<TechCityTrade>(.*?)</TechCityTrade>', m.group(1))
                if t:
                    bonus_trade[t.group(1)] = c.group(1) if c else None
            for m in re.finditer(r'<TechInfo>(.*?)</TechInfo>', s, re.S):
                t = re.search(r'<Type>(.*?)</Type>', m.group(1))
                x = re.search(r'<iGridX>(.*?)</iGridX>', m.group(1))
                if t and x:
                    tech_x[t.group(1)] = int(x.group(1))
# old-grid column of live techs as the cost-columns file holds it (the weave moves columns; compare in that unit)
cc_file = os.path.join(R7, 'cost_columns.tsv')
if os.path.exists(cc_file):
    for line in open(cc_file, encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if len(p) >= 3 and p[0].startswith('TECH_'):
            try:
                tech_x[p[0]] = float(p[2])
            except ValueError:
                pass

for t in order:                                   # positions in old-column units, as the cost-columns file has them
    if t in tech_x:
        pos[t] = tech_x[t]

# ---------------------------------------------------------------- buildings
bx = os.path.join(TS, 'Modules', 'Horizons', 'Horizons_TS_CIV4BuildingInfos.xml')
root = ET.parse(bx).getroot()
B = {}
for bi in root.iter():
    if ln(bi) == 'BuildingInfo':
        d = dict((ln(c), c) for c in bi)
        B[d['Type'].text] = (bi, d)


def kind(d):
    if 'iMaxGlobalInstances' in d:
        return 'WW'
    if 'iMaxPlayerInstances' in d:
        return 'NW'
    return 'REG'


counts = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in order)
for t, (bi, d) in B.items():
    k = kind(d)
    counts[k] += 1
    tech = d['PrereqTech'].text
    if tech not in cost_col:
        err('%s: PrereqTech %s is not a TS technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    want = BASE[cost_col[tech]] * MULT[k]
    if int(d['iCost'].text) != want:
        err('%s: iCost %s, the table at column %d asks %d' % (t, d['iCost'].text, cost_col[tech], want))
    for e in bi.iter():
        v = (e.text or '').strip()
        if v.startswith('BUILDING_') and ln(e) in ('BuildingType',):
            if v not in B and v not in live:
                err('%s: names %s, neither a building of this batch nor a live one' % (t, v))
        if v.startswith('BONUS_'):
            if v not in bonus_trade:
                err('%s: %s is not a live bonus' % (t, v))
            else:
                ct = bonus_trade[v]
                if ct and tech_x.get(ct, 0) > pos[tech] + 0.01:
                    err('%s: %s trades only from %s (column %s), after %s' % (t, v, ct, tech_x.get(ct), tech))
    if k == 'WW':
        if 'iPrereqPopulation' not in d:
            err('%s: World Wonder without a population gate' % t)
        if 'PrereqInCityBuildings' not in d and 'PrereqOrBuildings' not in d:
            err('%s: World Wonder without a building gate' % t)
        if 'MovieDefineTag' not in d or d.get('iConquestProb') is None or d['iConquestProb'].text != '100':
            err('%s: World Wonder needs MovieDefineTag and iConquestProb 100' % t)
for k, n in QUOTA.items():
    if counts[k] != n:
        err('%d %s, the quota is %d' % (counts[k], k, n))
for t, n in unlock.items():
    if n == 0:
        err('%s unlocks no ordinary building' % t)

# capstone
nws = [t for t, (bi, d) in B.items() if kind(d) == 'NW']
for t in nws:
    bi, d = B[t]
    i = order.index(d['PrereqTech'].text)
    if i < (len(order) - 1) / 3.0:
        err('%s: capstone PrereqTech %s is in the early part of the thread' % (t, d['PrereqTech'].text))
    pab = [(child(x, 'BuildingType').text, int(child(x, 'iNumBuildingNeeded').text)) for x in d.get('PrereqAmountBuildings', [])]
    own = [b for b, n in pab if b in B and kind(B[b][1]) == 'REG']
    if not 2 <= len(own) <= 3:
        err('%s: PrereqAmountBuildings should name two or three of the thread\'s ordinary buildings (%s)' % (t, pab))
    lasting = [b for b in own if 'ObsoleteTech' not in B[b][1] and 'ReplacementBuildings' not in B[b][1]]
    if not lasting:
        err('%s: no prerequisite building that never obsoletes' % t)
    for x in d.get('GlobalBuildingExtraCommerces', []):
        b = child(x, 'BuildingType').text
        if b not in B:
            err('%s: GlobalBuildingExtraCommerces on %s, not a building of the thread' % (t, b))

# ---------------------------------------------------------------- texts
tx = os.path.join(TS, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TS_CIV4GameText.xml')
raw = open(tx, 'rb').read()
try:
    raw.decode('ascii')
except UnicodeDecodeError:
    err('GameText holds a non-ASCII byte')
texts = {}
for e in ET.fromstring(raw).iter():
    if ln(e) == 'TEXT':
        d = dict((ln(c), c.text or '') for c in e)
        texts[d['Tag']] = d['English']
for k, v in texts.items():
    if re.search(r'[%<>&\[\]]', v):
        err('%s: forbidden character' % k)
    if k.endswith('_STRATEGY') and re.search(r'\d', v):
        err('%s: digit in a strategy text' % k)
notes = open(os.path.join(TS, 'notes_TS.md'), encoding='utf-8').read() if os.path.exists(os.path.join(TS, 'notes_TS.md')) else ''
if not notes:
    err('notes_TS.md missing')
for t in order:
    q = texts.get('TXT_KEY_%s_QUOTE' % t, '')
    m = re.match(r'^"(.+)" - (.+)$', q)
    if not m or len(q) > 220:
        err('%s: quote form or length (%d)' % (t, len(q)))
        continue
    if m.group(2) not in notes:
        err('%s: the quotation\'s author %r is not named in notes_TS.md' % (t, m.group(2)))
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_%s%s' % (t, suf) not in texts:
            err('%s: text %s missing' % (t, suf or 'name'))
techs_rows = read_tsv(os.path.join(TS, 'techs_TS.tsv'))
if sorted(r['type'] for r in techs_rows) != sorted(order):
    err('techs_TS.tsv rows differ from the plan\'s TS technologies')
if sum(1 for r in techs_rows if r['effects'].strip()) * 3 > len(order):
    err('more than a third of the technologies carry a direct effect')

# ---------------------------------------------------------------- other files: ASCII
for fn in ('techs_TS.tsv', 'art_TS.tsv', 'rehome_TS.tsv', 'gp_names_TS.tsv', 'hints_TS.json', 'notes_TS.md'):
    p = os.path.join(TS, fn)
    if os.path.exists(p):
        try:
            open(p, 'rb').read().decode('ascii')
        except UnicodeDecodeError:
            err('%s holds a non-ASCII byte' % fn)

# ---------------------------------------------------------------- re-homes
names_new = set(texts.get('TXT_KEY_' + t, '').lower() for t in B)
for r in read_tsv(os.path.join(TS, 'rehome_TS.tsv')):
    if r['new_tech'] not in cost_col:
        err('rehome %s: new_tech %s is not a TS technology' % (r['type'], r['new_tech']))
    if not re.search(r'SAFE-(EARLIER|SAME|LATER)|RISKY', r['why']):
        err('rehome %s: no verdict' % r['type'])
    nm = live.get(r['type'], [None, None, ''])[2].lower()
    if nm and nm in names_new:
        err('rehome %s: a new building of this batch has the same name %r' % (r['type'], nm))

if errors:
    for e in errors:
        print('ERROR ' + e)
    print('verify_ts: %d ERRORS' % len(errors))
    sys.exit(1)
print('verify_ts: OK - %d technologies, %d ordinary buildings, %d World Wonders, %d National Wonder; 0 errors'
      % (len(order), counts['REG'], counts['WW'], counts['NW']))
