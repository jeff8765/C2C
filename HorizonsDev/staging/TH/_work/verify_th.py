# -*- coding: utf-8 -*-
# Checker for batch TH: the rules of this batch that the general validator does not know. Reads the GENERATED files.
#   python verify_th.py        -> one line per problem, last line "verify_th: N problems"
import os, sys, re, csv, json
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
TH = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TH))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M

R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'WW': 6, 'NW': 2, 'REG': 1}
problems = []


def bad(msg):
    problems.append(msg)


def ln(e):
    return etree.QName(e).localname


PLAN = {}
with open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8') as f:
    for row in csv.DictReader(f, delimiter='\t'):
        PLAN[row['type']] = row
MINE = [t for t, r in PLAN.items() if r['thread'] == 'TH']


def col(tech):
    if tech in PLAN:
        return int(PLAN[tech]['cost_col'])
    return R['techs'][tech]['x']


# ---- the generated building file
bx = etree.parse(os.path.join(TH, 'Modules', 'Horizons', 'Horizons_TH_CIV4BuildingInfos.xml')).getroot()
B = {}
for e in bx.iter('{*}BuildingInfo'):
    d = {}
    for c in e:
        if isinstance(c.tag, str):
            d[ln(c)] = c
    B[d['Type'].text] = d


def kind(d):
    if 'iMaxGlobalInstances' in d:
        return 'WW'
    if 'iMaxPlayerInstances' in d:
        return 'NW'
    return 'REG'


def texts(d, tag, child=None):
    if tag not in d:
        return []
    return [(x.text or '').strip() for x in d[tag].iter() if isinstance(x.tag, str) and (child is None or ln(x) == child)
            and len(x) == 0]


# bonus trade technologies (the live model)
m = M.build()
files = [os.path.join(M.XML, 'Terrain', f) for f in os.listdir(os.path.join(M.XML, 'Terrain')) if f.endswith('BonusInfos.xml')]
for d_ in m.leaves:
    files += M.files_matching(d_, '_CIV4BonusInfos.xml')
BON, _ = M.load_infos(files, 'BonusInfo')

other_r7 = set()
for b in os.listdir(os.path.join(HZ, 'staging')):
    if b == 'TH' or not re.match(r'^T[A-Z]$', b):
        continue
    for root, _, fs in os.walk(os.path.join(HZ, 'staging', b)):
        for f in fs:
            if f.endswith('_CIV4BuildingInfos.xml'):
                for e in etree.parse(os.path.join(root, f)).getroot().iter('{*}Type'):
                    other_r7.add(e.text)

unlock = dict((t, 0) for t in MINE)
for t, d in B.items():
    k = kind(d)
    tech = d['PrereqTech'].text
    if tech not in MINE:
        bad('%s: PrereqTech %s is not a TH technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    want = COST_BASE[col(tech)] * MULT[k]
    if int(d['iCost'].text) != want:
        bad('%s: iCost %s, the table at cost column %d asks %d' % (t, d['iCost'].text, col(tech), want))
    if 'MAPCATEGORY_EARTH' not in texts(d, 'MapCategoryTypes'):
        bad('%s: not an Earth building' % t)
    if 'ObsoleteTech' in d and col(d['ObsoleteTech'].text) <= col(tech):
        bad('%s: obsolete no later than it arrives' % t)
    # bonuses must trade no later than the building (else it silently waits)
    for tag in ('Bonus', 'PrereqBonuses'):
        for bn in ([d['Bonus'].text] if tag == 'Bonus' and 'Bonus' in d else texts(d, tag) if tag != 'Bonus' else []):
            e = BON.get(bn)
            if e is None:
                bad('%s: unknown bonus %s' % (t, bn))
                continue
            ct = e.get('TechCityTrade')
            if ct and col(ct) > col(tech):
                note = 'OR-alternative' if tag == 'PrereqBonuses' and len(texts(d, tag)) > 1 else 'REQUIRED'
                msg = '%s: %s %s trades only from column %d (building column %d)' % (t, note, bn, col(ct), col(tech))
                if note == 'REQUIRED':
                    bad(msg)
                else:
                    print('note  ' + msg)
    # building references: live, or this batch; never another round-7 thread batch
    for tag in ('PrereqInCityBuildings', 'PrereqOrBuildings', 'ReplacementBuildings', 'PrereqAmountBuildings',
                'GlobalBuildingExtraCommerces', 'BuildingHappinessChanges'):
        for v in texts(d, tag, 'BuildingType'):
            if v in other_r7:
                bad('%s: %s names %s of another round-7 batch' % (t, tag, v))
            elif v.startswith('BUILDING_HZ_') and v not in B and v not in R['buildings']:
                bad('%s: %s names unknown %s' % (t, tag, v))
            elif v not in B and v not in R['buildings']:
                bad('%s: %s names unknown %s' % (t, tag, v))
    if k in ('WW', 'NW') and 'MovieDefineTag' not in d:
        bad('%s: wonder without MovieDefineTag' % t)
    # capstone
    if 'PrereqAmountBuildings' in d:
        mem = texts(d, 'PrereqAmountBuildings', 'BuildingType')
        if k != 'NW':
            bad('%s: only the capstone NW counts buildings' % t)
        if not [x for x in mem if x in B and 'ObsoleteTech' not in B[x]]:
            bad('%s: no never-obsolete anchor among %s' % (t, mem))
        for x in mem:
            if x not in B or kind(B[x]) != 'REG':
                bad('%s: member %s is not an ordinary building of TH' % (t, x))
            elif col(B[x]['PrereqTech'].text) > col(tech):
                bad('%s: member %s unlocks later' % (t, x))
        if not texts(d, 'GlobalBuildingExtraCommerces', 'BuildingType'):
            bad('%s: the capstone strengthens nothing' % t)
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building of TH' % t)
n = dict((c, sum(1 for d in B.values() if kind(d) == c)) for c in ('REG', 'WW', 'NW'))
if n['REG'] < 9 or n['WW'] < 4 or n['NW'] < 1:
    bad('quotas (9 ordinary, 4 WW, 1 NW) not met: %s' % n)

# ---- texts
gx = etree.parse(os.path.join(TH, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TH_CIV4GameText.xml')).getroot()
TXT = {}
for e in gx.iter('{*}TEXT'):
    TXT[e.find('{*}Tag').text] = e.find('{*}English').text or ''
for k, v in TXT.items():
    if any(ord(ch) > 126 or ord(ch) < 32 for ch in v) or any(ch in v for ch in '%<>&[]'):
        bad('%s: forbidden character' % k)
    if '--' in v:
        bad('%s: double hyphen (reads as a long dash)' % k)
for t in MINE:
    k = 'TXT_KEY_' + t
    for s in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
        if k + s not in TXT:
            bad('%s missing' % (k + s))
    if TXT.get(k) != PLAN[t]['name']:
        bad('%s: name %r, plan %r' % (k, TXT.get(k), PLAN[t]['name']))
    q = TXT.get(k + '_QUOTE', '')
    if not re.match(r'^"[^"]+" - \S', q) or len(q) > 220:
        bad('%s: quote form or length (%d)' % (k, len(q)))
for t in B:
    for s in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + s not in TXT:
            bad('TXT_KEY_%s%s missing' % (t, s))
    if re.search(r'\d', TXT.get('TXT_KEY_' + t + '_STRATEGY', '')):
        bad('%s: strategy quotes a number' % t)

# ---- names against the game
names = {}
with open(os.path.join(HZ, 'content', 'r7', 'names_existing_r7.tsv'), encoding='utf-8') as f:
    for row in csv.DictReader(f, delimiter='\t'):
        names.setdefault((row['name'] or '').strip().lower(), row['type'])
for t in B:
    nm = TXT.get('TXT_KEY_' + t, '').lower()
    if nm in names and names[nm] != t:
        bad('%s: display name collides with %s' % (t, names[nm]))
    if t in names.values():
        bad('%s: Type exists in the game already' % t)

# ---- art table: icon per technology and building, splash per wonder
art = {}
with open(os.path.join(TH, 'art_TH.tsv'), encoding='ascii') as f:
    for row in csv.DictReader(f, delimiter='\t'):
        art.setdefault(row['id'], set()).add(row['kind'])
for t in MINE:
    i = 'hz_tech_' + t[len('TECH_HZ_'):].lower()
    if 'icon' not in art.get(i, ()):
        bad('art: no icon %s' % i)
for t, d in B.items():
    i = t[len('BUILDING_'):].lower()
    if 'icon' not in art.get(i, ()):
        bad('art: no icon %s' % i)
    if kind(d) in ('WW', 'NW') and 'splash' not in art.get(i, ()):
        bad('art: no splash %s' % i)

# ---- re-home rows must not duplicate a subject this batch builds itself
with open(os.path.join(TH, 'rehome_TH.tsv'), encoding='ascii') as f:
    for row in csv.DictReader(f, delimiter='\t'):
        if row['new_tech'] not in MINE:
            bad('rehome %s: new_tech %s is not TH' % (row['type'], row['new_tech']))
        if 'VERDICT:' not in row['why']:
            bad('rehome %s: no verdict' % row['type'])

for p in problems:
    print('PROBLEM ' + p)
print('verify_th: %d problems (%d buildings, %d technologies, %d texts)' % (len(problems), len(B), len(MINE), len(TXT)))
