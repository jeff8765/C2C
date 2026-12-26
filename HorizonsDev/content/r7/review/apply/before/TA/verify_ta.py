# -*- coding: ascii -*-
"""Checker for batch TA (round 7, thread the Arch): the rules of this batch that the general validator cannot know.

    python verify_ta.py

Reads the GENERATED files (not gen_ta.py) and checks:
  1  every building: PrereqTech is a TA technology; iCost = house table at the plan's cost_col x1/x2/x6
  2  every TA technology unlocks at least one ordinary building of the batch
  3  ObsoleteTech lies in a later column than the cost column of the PrereqTech
  4  every BUILDING_ / TECH_ / BONUS_ / SPECIALIST_ / TERRAIN_ / UNIT_ name is live or of this batch; no other
     round-7 batch's BUILDING_HZ_ Type is named anywhere
  5  positional lists are not too long (YieldChanges 3, CommerceChanges 4 ...)
  6  capstone NW: PrereqAmountBuildings names only TA ordinary buildings, at least one without ObsoleteTech, and its
     GlobalBuildingExtraCommerces strengthen TA buildings
  7  World Wonders: iMaxGlobalInstances 1, MovieDefineTag, iConquestProb 100; NW: iMaxPlayerInstances 1, bNeverCapture
  8  texts: every key, ASCII only, no percent sign / angle brackets / ampersand / square brackets, tech quote form,
     building names = names in the text file, display names not in names_existing_r7.tsv
  9  techs_TA.tsv: one row per plan technology, at most a third with an effect
 10  rehome_TA.tsv: old_tech equals the live PrereqTech of each Type; the moves are not later
 11  art_TA.tsv: one icon per technology and building, one splash per wonder
"""
import csv, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
TA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TA))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
TYPES = set(R['types'])
LIVE_B = R['buildings']
ERR = []


def err(msg):
    ERR.append(msg)


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


def read_tsv(p):
    with open(p, encoding='ascii', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


plan = {}
with open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8') as f:
    head = f.readline().rstrip('\n').split('\t')
    for line in f:
        c = dict(zip(head, line.rstrip('\n').split('\t')))
        plan[c['type']] = c
TA_TECHS = dict((t, p) for t, p in plan.items() if p['thread'] == 'TA')
ALL_PLAN = set(plan)

# --------------------------------------------------------------------------- buildings
bx = etree.parse(os.path.join(TA, 'Modules', 'Horizons', 'Horizons_TA_CIV4BuildingInfos.xml')).getroot()
B = {}
for info in bx.iter('{*}BuildingInfo'):
    t = info.find('{*}Type').text
    B[t] = info


def val(info, tag):
    e = info.find('{*}' + tag)
    return e.text.strip() if e is not None and e.text else None


def kind(info):
    if val(info, 'iMaxGlobalInstances') == '1':
        return 'WW'
    if val(info, 'iMaxPlayerInstances') == '1':
        return 'NW'
    return 'REG'


MULT = {'REG': 1, 'NW': 2, 'WW': 6}
POSITIONAL = {'YieldChanges': 3, 'YieldModifiers': 3, 'CommerceChanges': 4, 'CommerceModifiers': 4,
              'CommerceChangeDoubleTimes': 4}
for t, info in B.items():
    k = kind(info)
    pt = val(info, 'PrereqTech')
    if pt not in TA_TECHS:
        err('%s: PrereqTech %s is not a TA technology' % (t, pt))
        continue
    want = COST_BASE[int(TA_TECHS[pt]['cost_col'])] * MULT[k]
    if val(info, 'iCost') != str(want):
        err('%s: iCost %s, the table at cost column %s wants %d' % (t, val(info, 'iCost'), TA_TECHS[pt]['cost_col'], want))
    ob = val(info, 'ObsoleteTech')
    if ob:
        if ob not in R['techs'] or not R['techs'][ob]['enabled']:
            err('%s: ObsoleteTech %s unknown or disabled' % (t, ob))
        elif R['techs'][ob]['x'] <= int(TA_TECHS[pt]['cost_col']):
            err('%s: ObsoleteTech %s (x%d) is not later than %s' % (t, ob, R['techs'][ob]['x'], pt))
    if k == 'WW':
        for tag, v in (('MovieDefineTag', 'ART_DEF_MOVIE_' + t[len('BUILDING_'):]), ('iConquestProb', '100')):
            if val(info, tag) != v:
                err('%s: %s should be %s' % (t, tag, v))
    if k == 'NW':
        if val(info, 'bNeverCapture') != '1':
            err('%s: National Wonder without bNeverCapture' % t)
    if [c.text for c in info.find('{*}MapCategoryTypes')] != ['MAPCATEGORY_EARTH']:
        err('%s: not an Earth building' % t)
    for el in info.iter():
        tag = ln(el)
        if tag in POSITIONAL and len([c for c in el if ln(c)]) > POSITIONAL[tag]:
            err('%s: <%s> has more than %d values' % (t, tag, POSITIONAL[tag]))
        txt = (el.text or '').strip()
        if not txt or len(el):
            continue
        if re.match(r'^(BUILDING|TECH|BONUS|SPECIALIST|TERRAIN|UNIT|PROPERTY|FLAVOR|ADVISOR|MAPCATEGORY)_', txt):
            if txt.startswith('BUILDING_HZ_') and txt not in B and txt not in LIVE_B:
                err('%s: names %s, which is neither live nor of batch TA (other round-7 batches are off limits)' % (t, txt))
            elif txt.startswith('BUILDING_'):
                if txt not in B and txt not in LIVE_B:
                    err('%s: unknown building %s' % (t, txt))
            elif txt.startswith('TECH_'):
                if txt not in R['techs'] and txt not in ALL_PLAN:
                    err('%s: unknown tech %s' % (t, txt))
            elif txt not in TYPES and tag not in ('Type',):
                err('%s: unknown type %s in <%s>' % (t, txt, tag))

# 2 every technology unlocks an ordinary building
for tt in TA_TECHS:
    if not any(val(i, 'PrereqTech') == tt and kind(i) == 'REG' for i in B.values()):
        err('%s unlocks no ordinary building of batch TA' % tt)

# 6 capstone
nws = [t for t, i in B.items() if kind(i) == 'NW']
if len(nws) != 1:
    err('expected exactly one National Wonder (the capstone), found %d' % len(nws))
for t in nws:
    info = B[t]
    pab = info.find('{*}PrereqAmountBuildings')
    names = [p.find('{*}BuildingType').text for p in pab] if pab is not None else []
    if not 2 <= len(names) <= 3:
        err('%s: needs two or three thread buildings in PrereqAmountBuildings (found %d)' % (t, len(names)))
    for n in names:
        if n not in B or kind(B[n]) != 'REG':
            err('%s: PrereqAmountBuildings names %s, not an ordinary TA building' % (t, n))
    if not any(n in B and not val(B[n], 'ObsoleteTech') for n in names):
        err('%s: every required building obsoletes (an obsolete prerequisite is waived): name one that never does' % t)
    g = info.find('{*}GlobalBuildingExtraCommerces')
    boosted = [x.find('{*}BuildingType').text for x in g] if g is not None else []
    if not set(names) <= set(boosted):
        err('%s: does not strengthen all the buildings it requires' % t)
    pos = [int(TA_TECHS[x]['x_new']) for x in TA_TECHS]
    if int(TA_TECHS[val(info, 'PrereqTech')]['x_new']) < sorted(pos)[len(pos) // 2]:
        err('%s: capstone technology lies in the early half of the thread' % t)

# --------------------------------------------------------------------------- texts
tx = etree.parse(os.path.join(TA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TA_CIV4GameText.xml')).getroot()
TXT = {}
for e in tx.iter('{*}TEXT'):
    k = e.find('{*}Tag').text
    if k in TXT:
        err('text key %s twice' % k)
    TXT[k] = e.find('{*}English').text or ''
for k, v in TXT.items():
    if any(ord(c) > 126 for c in v) or re.search(r'[%<>&\[\]]', v):
        err('text %s holds a forbidden character' % k)
    if 'PENDING' in v.upper():
        err('text %s is still a placeholder' % k)
need = []
for t in TA_TECHS:
    need += ['TXT_KEY_%s%s' % (t, s) for s in ('', '_PEDIA', '_QUOTE', '_STRATEGY')]
    if TXT.get('TXT_KEY_' + t) != TA_TECHS[t]['name']:
        err('%s: name text is not the plan name %r' % (t, TA_TECHS[t]['name']))
    q = TXT.get('TXT_KEY_%s_QUOTE' % t, '')
    if not re.match(r'^"[^"]+" - [A-Z]', q) or len(q) > 220:
        err('%s: quote not in the form "..." - Author (<= 220 characters)' % t)
for t in B:
    need += ['TXT_KEY_%s%s' % (t, s) for s in ('', '_PEDIA', '_STRATEGY')]
for k in need:
    if k not in TXT:
        err('missing text ' + k)
extra = set(TXT) - set(need)
if extra:
    err('text keys that belong to nothing: %s' % ', '.join(sorted(extra)))


def norm(s):
    s = re.sub(r'^(the|le|la) ', '', s.strip().lower())
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


existing = {}
with open(os.path.join(HZ, 'content', 'r7', 'names_existing_r7.tsv'), encoding='utf-8') as f:
    f.readline()
    for line in f:
        c = line.rstrip('\n').split('\t')
        if len(c) > 2 and c[0] not in ('event', 'eventtrigger-title', 'outcome', 'concept', 'build', 'goody', 'control'):
            existing.setdefault(norm(c[2]), '%s %s' % (c[0], c[1]))
for t in B:
    n = TXT.get('TXT_KEY_' + t, '')
    if norm(n) in existing:
        err('%s: display name "%s" exists already (%s)' % (t, n, existing[norm(n)]))
    for p, pr in plan.items():
        if norm(pr['name']) == norm(n):
            err('%s: display name equals the technology %s' % (t, p))

# --------------------------------------------------------------------------- tables
rows = read_tsv(os.path.join(TA, 'techs_TA.tsv'))
if sorted(r['type'] for r in rows) != sorted(TA_TECHS):
    err('techs_TA.tsv does not hold exactly the plan technologies of TA')
n_eff = sum(1 for r in rows if r['effects'].strip())
if n_eff > len(TA_TECHS) // 3:
    err('techs_TA.tsv: %d technologies with an effect (at most %d)' % (n_eff, len(TA_TECHS) // 3))
for r in rows:
    if 'PENDING' in r['quote_source'].upper():
        err('%s: quote_source pending' % r['type'])

for r in read_tsv(os.path.join(TA, 'rehome_TA.tsv')):
    lb = LIVE_B.get(r['type'])
    if lb is None:
        err('rehome %s: not a live building' % r['type'])
        continue
    if lb['tech'] != r['old_tech']:
        err('rehome %s: old_tech %s, live PrereqTech %s' % (r['type'], r['old_tech'], lb['tech']))
    if r['new_tech'] not in TA_TECHS:
        err('rehome %s: new_tech not a TA technology' % r['type'])
    elif R['techs'][r['old_tech']]['x'] < int(TA_TECHS[r['new_tech']]['cost_col']):
        err('rehome %s: the move makes it LATER' % r['type'])
    if 'SAFE-' not in r['why']:
        err('rehome %s: no SAFE verdict' % r['type'])

art = read_tsv(os.path.join(TA, 'art_TA.tsv'))
have = set((a['id'], a['kind']) for a in art)
want = set(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon') for t in TA_TECHS)
for t, info in B.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    want.add((i, 'icon'))
    if kind(info) != 'REG':
        want.add((i, 'splash'))
for w in sorted(want - have):
    err('art_TA.tsv lacks %s %s' % w)
for w in sorted(have - want):
    err('art_TA.tsv has a row for nothing: %s %s' % w)

print('verify_ta: %d buildings (%s), %d technologies, %d text keys, %d art rows' % (
    len(B), ', '.join('%s %d' % (k, sum(1 for i in B.values() if kind(i) == k)) for k in ('REG', 'WW', 'NW')),
    len(TA_TECHS), len(TXT), len(art)))
for e in ERR:
    print('  ERROR ' + e)
print('verify_ta: %d errors' % len(ERR))
sys.exit(1 if ERR else 0)
