# -*- coding: utf-8 -*-
# Checker for Horizons batch TD (round 7, thread "the Deep"): the rules of this batch that hz_validate.py cannot know.
#   python verify_td.py [--no-rehome]      (exit 0 = all rules hold)
#  1 quotas (11 ordinary, 5 World Wonders, 1 National Wonder) and every thread technology unlocks an ordinary building
#  2 iCost = cost table at the technology's cost_col (TECH_PLAN_R7.tsv) x1 / x2 / x6 - for SPACE buildings too
#    (hz_validate only checks Earth buildings); iHurryCostModifier 10000 in space, 100 on Earth
#  3 the capstone: one NW, PrereqTech in the middle or later part of the thread, PrereqAmountBuildings names only this
#    batch's ordinary buildings (none obsolete), and its GlobalBuildingExtraCommerces strengthens each of them
#  4 display names: unique, not in names_existing_r7.tsv (any kind), not a plan technology name, and not the display
#    name of anything another staged batch defines
#  5 texts: ASCII, no percent / angle brackets / ampersand / double hyphen, quote form and length, word counts,
#    technology names equal to the plan, sober wording (no weapons vocabulary: these are civil technologies)
#  6 every referenced Type is live (names_existing_r7.tsv) or this batch's own; no other round-7 batch's Types
#  7 map categories: Earth buildings only EARTH, space buildings never EARTH; a FreeBuilding is an ordinary building
#    of this batch that the giver also requires in its own city
#  8 techs_TD.tsv: one row per plan technology of the thread, at most a third with a direct effect, quote_source given
#  9 rehome_TD.tsv: re-runs tools\rehome_check.py on the table and compares each verdict with the one written in `why`;
#    RISKY is accepted only for a JOINT move (every stranded thing is itself a row moving to the same technology)
import collections
import csv
import glob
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
import gen_td as G  # noqa: E402

BATCH = 'TD'
QUOTA = (11, 5, 1)
# coordinator's decisions of 2026-11-14 on the re-home proposals
#  - rejected: never a row of rehome_TD.tsv, never referenced by a building of this batch, never named in a text
REJECTED = {'BUILDING_FB7_DEEP_REPLICATOR_GRID': 'Self-Replicating Assembly Grid',
            'BUILDING_FB10_CLARKE_ORBITAL_RING': 'Clarke Ring'}
#  - the Worldship Yard moves in any case: if the two worldship unit rows fall (unit merge entries), the ships simply
#    wait for the yard, so RISKY is accepted for it even without the joint rows
ACCEPTED_RISKY = set(['BUILDING_HZ_WORLDSHIP_YARD'])
SOBER = re.compile(r'\b(weapon\w*|warhead\w*|bomb\w*|missile\w*|ordnance|military|enemy|enemies|warfare|war)\b', re.I)
errs, warns = [], []


def err(m):
    errs.append(m)


def warn(m):
    warns.append(m)


def tsv(path):
    with io.open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def norm(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def nwords(s):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s))


plan = dict((r['type'], r) for r in tsv(os.path.join(R7, 'TECH_PLAN_R7.tsv')))
mine = [t for t, r in plan.items() if r['thread'] == BATCH]
base = {}
for line in io.open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if p and p[0].isdigit() and len(p) >= 3:
        base[int(p[0])] = int(p[2])
names = collections.defaultdict(list)
types = {}
for r in tsv(os.path.join(R7, 'names_existing_r7.tsv')):
    names[norm(r['name'])].append((r['kind'], r['type']))
    types[r['type']] = r
R7_BATCHES = set(r['thread'] for r in plan.values())

# ---------------------------------------------------------------- read what the generator wrote
xml = os.path.join(B, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % BATCH)
root = etree.parse(xml).getroot()
ns = lambda e: e.tag.split('}')[-1] if isinstance(e.tag, str) else None
blds = collections.OrderedDict()
for e in root.iter():
    if ns(e) == 'BuildingInfo':
        d = {}
        for c in e:
            if ns(c):
                if ns(c) in d:
                    err('%s: tag <%s> twice' % (d.get('Type').text if 'Type' in d else '?', ns(c)))
                d[ns(c)] = c
        blds[d['Type'].text] = (e, d)
txt = collections.OrderedDict()
for e in etree.parse(os.path.join(B, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % BATCH)).getroot():
    if ns(e) == 'TEXT':
        kv = dict((ns(c), c.text or '') for c in e if ns(c))
        if kv['Tag'] in txt:
            err('text key %s twice' % kv['Tag'])
        txt[kv['Tag']] = kv['English']
own = set(blds)


def val(d, tag):
    return d[tag].text.strip() if tag in d and d[tag].text else None


def klass(d):
    return 'WW' if val(d, 'iMaxGlobalInstances') == '1' else ('NW' if val(d, 'iMaxPlayerInstances') == '1' else 'REG')


def listed(d, tag, child='BuildingType'):
    return [x.text.strip() for x in d[tag].iter() if ns(x) == child and x.text] if tag in d else []


# 1 quotas
cls = collections.Counter()
reg_by_tech = collections.Counter()
for t, (e, d) in blds.items():
    c = klass(d)
    cls[c] += 1
    if c == 'REG':
        reg_by_tech[val(d, 'PrereqTech')] += 1
if (cls['REG'], cls['WW'], cls['NW']) != QUOTA:
    err('quotas: %s (want %d ordinary, %d WW, %d NW)' % ((dict(cls),) + QUOTA))
for t in mine:
    if not reg_by_tech[t]:
        err('%s unlocks no ordinary building' % t)
for t in blds:
    pt = val(blds[t][1], 'PrereqTech')
    if pt not in mine:
        err('%s sits on %s, not a technology of the thread' % (t, pt))

# 2 cost and hurry; 7 categories
for t, (e, d) in blds.items():
    c = klass(d)
    pt = val(d, 'PrereqTech')
    if pt not in plan:
        continue
    cc = int(plan[pt]['cost_col'])
    want = base[cc] * {'REG': 1, 'NW': 2, 'WW': 6}[c]
    if int(val(d, 'iCost')) != want:
        err('%s: iCost %s, cost table at cost_col %d gives %d' % (t, val(d, 'iCost'), cc, want))
    cats = listed(d, 'MapCategoryTypes', 'MapCategoryType')
    earth = cats == ['MAPCATEGORY_EARTH']
    if not cats:
        err('%s has no map category' % t)
    if 'MAPCATEGORY_EARTH' in cats and not earth:
        err('%s mixes Earth and space categories' % t)
    hurry = val(d, 'iHurryCostModifier')
    if earth and hurry != '100':
        err('%s: Earth building with iHurryCostModifier %s (want 100)' % (t, hurry))
    if not earth and hurry != '10000':
        err('%s: space building with iHurryCostModifier %s (want 10000)' % (t, hurry))
    if earth and listed(d, 'PrereqOrTerrain', 'TerrainType'):
        err('%s: Earth building with a space terrain gate' % t)
    if 'ObsoleteTech' in d:
        warn('%s has an ObsoleteTech (buildings of this batch are meant to stay)' % t)
    if 'iPrereqPopulation' in d:
        err('%s uses iPrereqPopulation (continuous): use the one-time ConstructCondition gate' % t)
    if c == 'WW' and val(d, 'iConquestProb') != '100':
        err('%s: World Wonder without iConquestProb 100' % t)
    if c == 'NW' and val(d, 'bNeverCapture') != '1':
        err('%s: National Wonder without bNeverCapture' % t)
    if c != 'REG' and val(d, 'MovieDefineTag') != 'ART_DEF_MOVIE_' + t[len('BUILDING_'):]:
        err('%s: wonder without its MovieDefineTag' % t)
    fb = val(d, 'FreeBuilding')
    if fb:
        if fb not in own or klass(blds[fb][1]) != 'REG':
            err('%s: FreeBuilding %s is not an ordinary building of this batch' % (t, fb))
        elif fb not in listed(d, 'PrereqInCityBuildings'):
            warn('%s gives %s free without requiring it in its own city' % (t, fb))
    for b in listed(d, 'PrereqInCityBuildings'):
        if b in own:
            bx = float(plan[val(blds[b][1], 'PrereqTech')]['x_new'])
            if bx > float(plan[pt]['x_new']):
                err('%s requires %s, which only arrives with a later technology' % (t, b))

# 3 capstone
nws = [t for t, (e, d) in blds.items() if klass(d) == 'NW']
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
    my_x = float(plan[val(d, 'PrereqTech')]['x_new'])
    for b, n in req:
        if b not in own:
            err('capstone requires %s, not a building of this batch' % b)
            continue
        bd = blds[b][1]
        if klass(bd) != 'REG':
            err('capstone requires the wonder %s' % b)
        if 'ObsoleteTech' in bd:
            err('capstone requires %s, which obsoletes (an obsolete prerequisite is waived)' % b)
        if b not in boosted:
            err('capstone does not strengthen %s, which it requires' % b)
        if float(plan[val(bd, 'PrereqTech')]['x_new']) > my_x:
            err('capstone requires %s, which arrives after the capstone\'s own technology' % b)
    if val(d, 'bForceNoPrereqScaling') != '1':
        warn('capstone counts scale with map size')

# 4 names
seen = set()
plan_names = set(norm(r['name']) for r in plan.values())
my_names = {}
for b in G.BLD:
    k = norm(b['name'])
    if k in seen:
        err('display name %s used twice' % b['name'])
    seen.add(k)
    my_names[k] = b['name']
    if k in names:
        err('display name %s already in the game: %s' % (b['name'], names[k][:3]))
    if k in plan_names:
        err('display name %s is a round-7 technology name' % b['name'])
    if ('BUILDING_' + b['key']) in types:
        err('Type BUILDING_%s already exists' % b['key'])
    if txt.get('TXT_KEY_BUILDING_' + b['key']) != b['name']:
        err('BUILDING_%s: name text differs from the table' % b['key'])
for t in G.TECHS:
    if txt.get('TXT_KEY_' + t['type']) != plan[t['type']]['name']:
        err('%s: name text differs from the plan' % t['type'])
# display names and Types of the other staged batches
n_other = 0
for path in glob.glob(os.path.join(HZ, 'staging', '*', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    batch = os.path.relpath(path, os.path.join(HZ, 'staging')).split(os.sep)[0]
    if batch == BATCH:
        continue
    n_other += 1
    try:
        s = io.open(path, encoding='utf-8', errors='replace').read()
    except IOError:
        continue
    for m in re.finditer(r'<Tag>([^<]*)</Tag>\s*<English>([^<]{1,70})</English>', s):
        if norm(m.group(2)) in my_names and not m.group(1).endswith(('_PEDIA', '_STRATEGY', '_QUOTE', '_HELP')):
            err('display name %s is also %s of staged batch %s' % (my_names[norm(m.group(2))], m.group(1), batch))
    for k in txt:
        if '<Tag>%s</Tag>' % k in s:
            err('text key %s is also defined by staged batch %s' % (k, batch))

# 5 texts
for k, s in txt.items():
    if any(ord(ch) > 127 for ch in s):
        err('%s: non-ASCII' % k)
    for bad in ('%', '<', '>', '&', '--', '[', ']', '\t'):
        if bad in s:
            err('%s: holds %r' % (k, bad))
    m = SOBER.search(s)
    if m:
        err('%s: wording "%s" (keep the texts civil: no weapons vocabulary)' % (k, m.group(0)))
    n = nwords(s)
    tech = k.startswith('TXT_KEY_TECH_')
    if k.endswith('_QUOTE'):
        if not re.match(r'^"[^"]+" - \S.*$', s) or len(s) > 220 or '(' in s or ')' in s:
            err('%s: quote form or length (%d)' % (k, len(s)))
    elif k.endswith('_PEDIA'):
        lo, hi = (120, 200) if tech else (60, 160)
        if not lo <= n <= hi:
            err('%s: %d words (want %d-%d)' % (k, n, lo, hi))
    elif k.endswith('_STRATEGY'):
        if n > 60 or len(re.findall(r'[.!?](?:\s|$)', s)) > 3:
            err('%s: strategy is too long (%d words)' % (k, n))
    elif len(s) > 40:
        err('%s: display name of %d characters' % (k, len(s)))
for b in G.BLD:
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if ('TXT_KEY_BUILDING_' + b['key'] + suf) not in txt:
            err('BUILDING_%s: text %s missing' % (b['key'], suf or 'name'))
for t in mine:
    for suf in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
        if ('TXT_KEY_' + t + suf) not in txt:
            err('%s: text %s missing' % (t, suf or 'name'))

# 6 references
for t, (e, d) in blds.items():
    for x in e.iter():
        tag = ns(x)
        if tag in ('Type', None) or len(x) or not x.text:
            continue
        v = x.text.strip()
        if not re.match(r'^(BUILDING|BONUS|TECH|TERRAIN|FEATURE|SPECIALIST|UNIT|PROPERTY|FLAVOR|ADVISOR|MAPCATEGORY)_', v):
            continue
        if v in own or (v in plan and plan[v]['thread'] == BATCH):
            continue
        if v.startswith(('FLAVOR_', 'ADVISOR_', 'MAPCATEGORY_', 'PROPERTY_', 'SPECIALIST_')):
            continue        # checked by hz_validate against the live game
        if v not in types:
            err('%s: <%s> %s is not a Type of the installed game' % (t, tag, v))
        elif types[v].get('hz_batch') in R7_BATCHES:
            err('%s: <%s> %s belongs to round-7 batch %s' % (t, tag, v, types[v]['hz_batch']))
        elif (types[v].get('state') or '').startswith(('gated', 'disabled')):
            err('%s: <%s> %s is dead content (%s)' % (t, tag, v, types[v]['state']))

# 8 techs table
rows = tsv(os.path.join(B, 'techs_%s.tsv' % BATCH))
if sorted(r['type'] for r in rows) != sorted(mine):
    err('techs_%s.tsv does not hold exactly the %d technologies of the thread' % (BATCH, len(mine)))
n_eff = sum(1 for r in rows if (r.get('effects') or '').strip())
if n_eff * 3 > len(mine):
    err('%d of %d technologies carry a direct effect (at most a third)' % (n_eff, len(mine)))
for r in rows:
    if not (r.get('quote_source') or '').strip():
        err('%s: no quote_source' % r['type'])
    fl = [x for x in (r.get('flavors') or '').split(';') if x]
    if not 2 <= len(fl) <= 4:
        err('%s: %d flavours (want two to four)' % (r['type'], len(fl)))
    for f in fl:
        nm, v = f.split(':')
        if not 1 <= int(v) <= 10 or (nm == 'FLAVOR_MILITARY' and int(v) > 3):
            err('%s: flavour %s out of range' % (r['type'], f))

# 9 re-homes
table = os.path.join(B, 'rehome_%s.tsv' % BATCH)
rh = tsv(table)
moving = dict((r['type'], r['new_tech']) for r in rh)
for r in rh:
    if r['new_tech'] not in mine:
        err('rehome %s: %s is not a technology of the thread' % (r['type'], r['new_tech']))
    if r['type'] in own:
        err('rehome %s is a building of this very batch' % r['type'])
    if r['type'] not in types:
        err('rehome %s is not a Type of the installed game' % r['type'])
    if r['type'] in REJECTED:
        err('rehome %s was REJECTED by the coordinator (2026-11-14): take the row out' % r['type'])
raw_xml = io.open(xml, encoding='utf-8').read()
for rt, rname in REJECTED.items():
    if rt in raw_xml:
        err('a building of this batch refers to %s, whose re-home was rejected' % rt)
    for k, s in txt.items():
        if rname.lower() in s.lower():
            err('%s names "%s", whose re-home was rejected' % (k, rname))
n_joint = 0
if '--no-rehome' not in sys.argv:
    tool = os.path.join(HZ, 'tools', 'rehome_check.py')
    p = subprocess.run([sys.executable, tool, '--table', table], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding='utf-8', errors='replace', cwd=HZ)
    got = {}
    for block in re.split(r'(?m)^={20,}\s*$', p.stdout):
        m = re.search(r'(?m)^((?:BUILDING|UNIT)_\w+) "', block)
        v = re.search(r'(?m)^VERDICT: (\S+)', block)
        if not m or not v:
            continue
        stranded = []
        s = re.search(r'(?ms)^  STRANDED if it only arrives at .*?\n((?:    \S.*\n)+)', block)
        if s:
            stranded = re.findall(r'(?m)^    ((?:BUILDING|UNIT)_\w+) ', s.group(1))
        got[m.group(1)] = (v.group(1), stranded)
    for r in rh:
        if r['type'] not in got:
            err('rehome %s: the tool gave no verdict' % r['type'])
            continue
        v, stranded = got[r['type']]
        if v not in r['why']:
            err('rehome %s: tool says %s, the row says: %s' % (r['type'], v, r['why']))
        if v == 'FORBIDDEN':
            err('rehome %s: verdict FORBIDDEN' % r['type'])
        elif v == 'RISKY':
            loose = [x for x in stranded if moving.get(x) != r['new_tech']]
            if (loose or not stranded) and r['type'] in ACCEPTED_RISKY:
                warn('rehome %s: RISKY and not a full joint move; ACCEPTED by the coordinator (%s wait for it)'
                     % (r['type'], ', '.join(loose) or 'its dependants'))
            elif loose or not stranded:
                err('rehome %s: RISKY and not a joint move (stranded: %s)' % (r['type'], ', '.join(loose) or 'unknown'))
            else:
                n_joint += 1
                warn('rehome %s: RISKY alone; accepted as a JOINT move (%s move to %s with it)'
                     % (r['type'], ', '.join(stranded), r['new_tech']))
        elif not v.startswith('SAFE-'):
            err('rehome %s: verdict %s' % (r['type'], v))

for w in warns:
    print('WARN  ' + w)
for e in errs:
    print('ERROR ' + e)
print('verify_td: %d buildings (%d ordinary, %d WW, %d NW), %d technologies, %d texts, %d re-homes (%d joint), '
      '%d other staged text files read, %d errors, %d warnings'
      % (len(blds), cls['REG'], cls['WW'], cls['NW'], len(rows), len(txt), len(rh), n_joint, n_other, len(errs), len(warns)))
sys.exit(1 if errs else 0)
