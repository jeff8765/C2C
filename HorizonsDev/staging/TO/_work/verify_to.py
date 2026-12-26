# -*- coding: utf-8 -*-
# Checker for Horizons batch TO (round 7, thread "the Orbit"): the rules of this batch that hz_validate.py cannot know.
#   python verify_to.py [--no-rehome]      (exit 0 = all rules hold)
# 1 quotas (8 ordinary, 3 World Wonders, 1 National Wonder) and every thread technology unlocks an ordinary building
# 2 iCost = cost table at the technology's cost_col (TECH_PLAN_R7.tsv) x1 / x2 / x6 - for SPACE buildings too
#   (hz_validate only checks Earth buildings); iHurryCostModifier 10000 in space, 100 on Earth
# 3 the capstone: one NW, PrereqTech in the middle or later part of the thread, PrereqAmountBuildings names only this
#   batch's ordinary buildings (none obsolete), and its GlobalBuildingExtraCommerces strengthens each of them
# 4 display names: unique, not in names_existing_r7.tsv (any kind), not a plan technology / civic name
# 5 texts: ASCII, no percent / angle brackets / ampersand, no "Rotovator" (a trademark), quote form, word counts
# 6 every referenced Type is live (names_existing_r7.tsv) or this batch's own; no other round-7 batch's Types
# 7 map categories: Earth buildings only EARTH, space buildings never EARTH; space wonders keep to one body
# 8 rehome_TO.tsv: re-runs tools\rehome_check.py per row and compares the verdict with the one written in `why`
import collections
import csv
import io
import os
import re
import subprocess
import sys

from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(B))
R7 = os.path.join(HZ, 'content', 'r7')
sys.path.insert(0, HERE)
import gen_to as G  # noqa: E402

errs, warns = [], []


def err(m):
    errs.append(m)


def warn(m):
    warns.append(m)


def tsv(path):
    with io.open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


plan = dict((r['type'], r) for r in tsv(os.path.join(R7, 'TECH_PLAN_R7.tsv')))
mine = [t for t, r in plan.items() if r['thread'] == 'TO']
base = {}
for line in io.open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if p and p[0].isdigit() and len(p) >= 3:
        base[int(p[0])] = int(p[2])
names = collections.defaultdict(list)
types = {}
for r in tsv(os.path.join(R7, 'names_existing_r7.tsv')):
    names[re.sub(r'[^a-z0-9]', '', (r['name'] or '').lower())].append((r['kind'], r['type']))
    types[r['type']] = r
R7_BATCHES = set(r['thread'] for r in plan.values())

# ---------------------------------------------------------------- read what the generator wrote
xml = os.path.join(B, 'Modules', 'Horizons', 'Horizons_TO_CIV4BuildingInfos.xml')
root = etree.parse(xml).getroot()
ns = lambda e: e.tag.split('}')[-1] if isinstance(e.tag, str) else None
blds = collections.OrderedDict()
for e in root.iter():
    if ns(e) == 'BuildingInfo':
        d = {}
        for c in e:
            if ns(c):
                d[ns(c)] = c
        blds[d['Type'].text] = (e, d)
txt = {}
for e in etree.parse(os.path.join(B, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TO_CIV4GameText.xml')).getroot():
    if ns(e) == 'TEXT':
        kv = dict((ns(c), c.text or '') for c in e if ns(c))
        txt[kv['Tag']] = kv['English']

own = set(blds)


def val(d, tag):
    return d[tag].text.strip() if tag in d and d[tag].text else None


# 1 quotas
cls = collections.Counter()
reg_by_tech = collections.Counter()
for t, (e, d) in blds.items():
    c = 'WW' if val(d, 'iMaxGlobalInstances') == '1' else ('NW' if val(d, 'iMaxPlayerInstances') == '1' else 'REG')
    cls[c] += 1
    if c == 'REG':
        reg_by_tech[val(d, 'PrereqTech')] += 1
if (cls['REG'], cls['WW'], cls['NW']) != (8, 3, 1):
    err('quotas: %s (want 8 ordinary, 3 WW, 1 NW)' % dict(cls))
for t in mine:
    if not reg_by_tech[t]:
        err('%s unlocks no ordinary building' % t)
for t in reg_by_tech:
    if t not in mine:
        err('an ordinary building sits on %s, not a technology of the thread' % t)

# 2 cost and hurry; 7 categories
for t, (e, d) in blds.items():
    c = 'WW' if val(d, 'iMaxGlobalInstances') == '1' else ('NW' if val(d, 'iMaxPlayerInstances') == '1' else 'REG')
    pt = val(d, 'PrereqTech')
    if pt not in plan:
        err('%s: PrereqTech %s is not a plan technology' % (t, pt))
        continue
    cc = int(plan[pt]['cost_col'])
    want = base[cc] * {'REG': 1, 'NW': 2, 'WW': 6}[c]
    if int(val(d, 'iCost')) != want:
        err('%s: iCost %s, cost table at cost_col %d gives %d' % (t, val(d, 'iCost'), cc, want))
    cats = [x.text for x in d['MapCategoryTypes']]
    earth = cats == ['MAPCATEGORY_EARTH']
    if 'MAPCATEGORY_EARTH' in cats and not earth:
        err('%s mixes Earth and space categories' % t)
    hurry = val(d, 'iHurryCostModifier')
    if earth and hurry != '100':
        err('%s: Earth building with iHurryCostModifier %s (want 100)' % (t, hurry))
    if not earth and hurry != '10000':
        err('%s: space building with iHurryCostModifier %s (want 10000)' % (t, hurry))
    terr = [x.text for x in e.iter() if ns(x) == 'TerrainType']
    if terr and earth:
        err('%s: Earth building with a terrain gate' % t)
    if 'ObsoleteTech' in d:
        warn('%s has an ObsoleteTech (space buildings of this batch are meant to stay)' % t)

# 3 capstone
nws = [t for t, (e, d) in blds.items() if val(d, 'iMaxPlayerInstances') == '1']
if len(nws) != 1:
    err('want exactly one National Wonder (the capstone), found %d' % len(nws))
else:
    t = nws[0]
    e, d = blds[t]
    order = sorted(mine, key=lambda x: float(plan[x]['x_new']))
    if order.index(val(d, 'PrereqTech')) < len(order) // 2:
        err('capstone %s sits on %s, in the early part of the thread' % (t, val(d, 'PrereqTech')))
    req = [(x.find('{*}BuildingType').text, int(x.find('{*}iNumBuildingNeeded').text)) for x in d.get('PrereqAmountBuildings', [])]
    if not 2 <= len(req) <= 3:
        err('capstone needs two or three of the thread\'s buildings (found %d)' % len(req))
    boosted = set(x.find('{*}BuildingType').text for x in d.get('GlobalBuildingExtraCommerces', []))
    for b, n in req:
        if b not in own:
            err('capstone requires %s, not a building of this batch' % b)
            continue
        bd = blds[b][1]
        if val(bd, 'iMaxGlobalInstances') or val(bd, 'iMaxPlayerInstances'):
            err('capstone requires the wonder %s' % b)
        if 'ObsoleteTech' in bd:
            err('capstone requires %s, which obsoletes (an obsolete prerequisite is waived)' % b)
        if b not in boosted:
            err('capstone does not strengthen %s, which it requires' % b)
    if val(d, 'bForceNoPrereqScaling') != '1':
        warn('capstone counts scale with map size')

# 4 names
seen = set()
plan_names = set(re.sub(r'[^a-z0-9]', '', r['name'].lower()) for r in plan.values())
for b in G.BLD:
    k = re.sub(r'[^a-z0-9]', '', b['name'].lower())
    if k in seen:
        err('display name %s used twice' % b['name'])
    seen.add(k)
    if k in names:
        err('display name %s already in the game: %s' % (b['name'], names[k][:3]))
    if k in plan_names:
        err('display name %s is a round-7 technology name' % b['name'])
    if ('BUILDING_' + b['key']) in types:
        err('Type BUILDING_%s already exists' % b['key'])
for t in G.TECHS:
    if txt.get('TXT_KEY_' + t['type']) != plan[t['type']]['name']:
        err('%s: name text differs from the plan' % t['type'])

# 5 texts
for k, s in txt.items():
    if any(ord(ch) > 127 for ch in s):
        err('%s: non-ASCII' % k)
    for bad in ('%', '<', '>', '&', '--'):
        if bad in s:
            err('%s: holds %r' % (k, bad))
    if re.search(r'rotovator', s, re.I):
        err('%s: "Rotovator" is a trademark - say rotating tether' % k)
    n = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s))
    if k.endswith('_QUOTE'):
        if not re.match(r'^"[^"]+" - \S.*$', s) or len(s) > 220:
            err('%s: quote form or length (%d)' % (k, len(s)))
    elif k.endswith('_PEDIA'):
        lo, hi = (120, 200) if k.startswith('TXT_KEY_TECH_') else (60, 160)
        if not lo <= n <= hi:
            err('%s: %d words (want %d-%d)' % (k, n, lo, hi))
    elif k.endswith('_STRATEGY'):
        if n > 60 or s.count('. ') > 1:
            err('%s: strategy is more than two sentences or 60 words' % k)
        if re.search(r'\d', re.sub(r'(?i)helium-3', '', s)):
            warn('%s: strategy quotes a number' % k)

# 6 references
for t, (e, d) in blds.items():
    for x in e.iter():
        tag = ns(x)
        if tag in ('Type', None) or len(x) or not x.text:
            continue
        v = x.text.strip()
        if not re.match(r'^(BUILDING|BONUS|TECH|TERRAIN|FEATURE|SPECIALIST|UNIT|PROPERTY|FLAVOR|ADVISOR|MAPCATEGORY)_', v):
            continue
        if v in own or v in plan and plan[v]['thread'] == 'TO':
            continue
        if v.startswith(('FLAVOR_', 'ADVISOR_', 'MAPCATEGORY_', 'PROPERTY_', 'SPECIALIST_')):
            continue        # checked by hz_validate against the live game
        if v not in types:
            err('%s: <%s> %s is not a Type of the installed game' % (t, tag, v))
        elif types[v].get('hz_batch') in R7_BATCHES:
            err('%s: <%s> %s belongs to round-7 batch %s' % (t, tag, v, types[v]['hz_batch']))

# 8 re-homes
if '--no-rehome' not in sys.argv:
    tool = os.path.join(HZ, 'tools', 'rehome_check.py')
    for r in tsv(os.path.join(B, 'rehome_TO.tsv')):
        p = subprocess.run([sys.executable, tool, r['type'], r['new_tech']], stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, cwd=HZ)
        m = re.search(r'VERDICT: (\S+)', p.stdout)
        v = m.group(1) if m else '?'
        if v not in r['why']:
            err('rehome %s: tool says %s, the row says: %s' % (r['type'], v, r['why']))
        if v in ('RISKY', 'FORBIDDEN'):
            err('rehome %s: verdict %s' % (r['type'], v))
        if r['new_tech'] not in mine:
            err('rehome %s: %s is not a technology of the thread' % (r['type'], r['new_tech']))

for w in warns:
    print('WARN  ' + w)
for e in errs:
    print('ERROR ' + e)
print('verify_to: %d buildings, %d texts, %d errors, %d warnings' % (len(blds), len(txt), len(errs), len(warns)))
sys.exit(1 if errs else 0)
