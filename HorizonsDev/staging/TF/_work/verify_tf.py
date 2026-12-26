# -*- coding: ascii -*-
"""Checker for batch TF (round 7, the Furrow): the rules of this batch that the general validator cannot know.

    python verify_tf.py        -> prints every problem, then 'verify_tf: N problems'

Reads the GENERATED files (not the generator's table), so it also catches hand edits.
"""
import csv, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
TF = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TF))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
TNS = '{http://www.firaxis.com}'
P = []


def bad(msg):
    P.append(msg)


def words(s):
    return len(s.split())


# ---------------------------------------------------------------- the plan
plan = {}
rows = open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8').read().splitlines()
head = rows[0].split('\t')
for line in rows[1:]:
    c = dict(zip(head, line.split('\t')))
    plan[c['type']] = c
mine = dict((t, c) for t, c in plan.items() if c['thread'] == 'TF')
if len(mine) != 7:
    bad('plan: thread TF has %d technologies, expected 7' % len(mine))

# ---------------------------------------------------------------- buildings
bx = ET.parse(os.path.join(TF, 'Modules', 'Horizons', 'Horizons_TF_CIV4BuildingInfos.xml')).getroot()
B = {}
for bi in bx.iter(NS + 'BuildingInfo'):
    t = bi.find(NS + 'Type').text
    B[t] = bi


def val(bi, tag):
    e = bi.find(NS + tag)
    return e.text if e is not None else None


def kind(bi):
    if val(bi, 'iMaxGlobalInstances') == '1':
        return 'WW'
    if val(bi, 'iMaxPlayerInstances') == '1':
        return 'NW'
    return 'REG'


per_tech = dict((t, 0) for t in mine)
counts = {'REG': 0, 'WW': 0, 'NW': 0}
for t, bi in B.items():
    k = kind(bi)
    counts[k] += 1
    pt = val(bi, 'PrereqTech')
    if pt not in mine:
        bad('%s: PrereqTech %s is not a technology of thread TF' % (t, pt))
        continue
    if k == 'REG':
        per_tech[pt] += 1
    want = COST_BASE[int(mine[pt]['cost_col'])] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(val(bi, 'iCost')) != want:
        bad('%s: iCost %s, the cost table at cost column %s says %d' % (t, val(bi, 'iCost'), mine[pt]['cost_col'], want))
    cats = [c.text for c in bi.iter(NS + 'MapCategoryType')]
    if cats != ['MAPCATEGORY_EARTH']:
        bad('%s: map categories %s (all TF buildings are Earth buildings)' % (t, cats))
    if val(bi, 'iHurryCostModifier') != '100':
        bad('%s: iHurryCostModifier is not 100' % t)
    if k != 'REG' and val(bi, 'MovieDefineTag') != 'ART_DEF_MOVIE_' + t[len('BUILDING_'):]:
        bad('%s: wonder without its MovieDefineTag' % t)
    if k == 'REG' and val(bi, 'MovieDefineTag'):
        bad('%s: ordinary building with a MovieDefineTag' % t)
    ob = val(bi, 'ObsoleteTech')
    if ob:
        if ob not in R['techs'] or not R['techs'][ob]['enabled']:
            bad('%s: ObsoleteTech %s unknown or disabled' % (t, ob))
        elif R['techs'][ob]['x'] <= int(mine[pt]['x_new'].split('.')[0]):
            bad('%s: ObsoleteTech %s (x%s) is not later than %s (x%s)' % (t, ob, R['techs'][ob]['x'], pt, mine[pt]['x_new']))
    # every BUILDING_HZ_ named must be one of ours, or a live Horizons building (Haber-Bosch is not named)
    for el in bi.iter():
        if el.text and el.text.startswith('BUILDING_HZ_') and el.text not in B:
            bad('%s: names %s, which is not a building of batch TF' % (t, el.text))

for t, n in per_tech.items():
    if n < 1:
        bad('%s unlocks no ordinary building of the batch' % t)
if counts != {'REG': 9, 'WW': 4, 'NW': 1}:
    bad('quotas: %s, THREADS_R7.tsv asks for 9 ordinary, 4 World Wonders, 1 National Wonder' % counts)

# capstone: PrereqAmountBuildings, at least one building that never obsoletes, GlobalBuildingExtraCommerces on them
caps = [t for t, bi in B.items() if kind(bi) == 'NW']
for t in caps:
    bi = B[t]
    need = [pb.find(NS + 'BuildingType').text for pb in bi.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('%s: capstone names %d buildings in PrereqAmountBuildings (two or three)' % (t, len(need)))
    if not any(n in B and kind(B[n]) == 'REG' and not val(B[n], 'ObsoleteTech') for n in need):
        bad('%s: none of its required buildings is a never-obsoleting ordinary building of the batch' % t)
    boosted = [e.find(NS + 'BuildingType').text for e in bi.iter(NS + 'BuildingExtraCommerce')]
    if not set(need) <= set(boosted):
        bad('%s: does not strengthen every building it requires' % t)
    pt = val(bi, 'PrereqTech')
    order = sorted(mine, key=lambda x: float(mine[x]['x_new']))
    if order.index(pt) < 2:
        bad('%s: capstone sits on an early technology of the thread (%s)' % (t, pt))
    for n in need:
        if n in B and float(mine[val(B[n], 'PrereqTech')]['x_new']) > float(mine[pt]['x_new']):
            bad('%s: requires %s, which comes later than the capstone' % (t, n))

# ---------------------------------------------------------------- texts
tx = ET.parse(os.path.join(TF, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TF_CIV4GameText.xml')).getroot()
T = {}
for e in tx.iter(TNS + 'TEXT'):
    T[e.find(TNS + 'Tag').text] = e.find(TNS + 'English').text or ''
for k, v in T.items():
    if any(ord(ch) > 126 for ch in v) or any(ch in v for ch in '%<>&[]'):
        bad('%s: a character the game text must not carry' % k)
    if '--' in v:
        bad('%s: a double hyphen (long dash)' % k)
for t, c in mine.items():
    base = 'TXT_KEY_' + t
    if T.get(base) != c['name']:
        bad('%s: name %r is not the plan\'s %r' % (t, T.get(base), c['name']))
    n = words(T.get(base + '_PEDIA', ''))
    if not 120 <= n <= 200:
        bad('%s: pedia %d words (120-200)' % (t, n))
    q = T.get(base + '_QUOTE', '')
    if len(q) > 220 or not re.match(r'^"[^"]+" - \S', q) or '(' in q:
        bad('%s: quote form or length (%d): %s' % (t, len(q), q))
    s = T.get(base + '_STRATEGY', '')
    if not s or len(re.findall(r'[.!?](\s|$)', s)) > 2 or re.search(r'\d', s):
        bad('%s: strategy must be one or two sentences without numbers' % t)
for t, bi in B.items():
    base = 'TXT_KEY_' + t
    n = words(T.get(base + '_PEDIA', ''))
    if not 90 <= n <= 160:
        bad('%s: pedia %d words (90-160)' % (t, n))
    s = T.get(base + '_STRATEGY', '')
    if not s or len(re.findall(r'[.!?](\s|$)', s)) > 2 or re.search(r'\d', s):
        bad('%s: strategy must be one or two sentences without numbers' % t)

# display names: not in the game today (any kind), not twice in the batch
existing = {}
for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r7', 'names_existing_r7.tsv'), encoding='utf-8'), delimiter='\t'):
    existing.setdefault(re.sub(r'[^a-z0-9]', '', (r['name'] or '').lower()), []).append(r['type'])
seen = set()
for t in B:
    nm = re.sub(r'[^a-z0-9]', '', T.get('TXT_KEY_' + t, '').lower())
    if nm in seen:
        bad('%s: display name used twice in the batch' % t)
    seen.add(nm)
    if nm in existing:
        bad('%s: display name already in the game (%s)' % (t, ', '.join(existing[nm][:3])))
    if t in R['buildings'] and R['buildings'][t].get('live'):
        bad('%s: Type already live' % t)

# ---------------------------------------------------------------- techs_TF.tsv: at most a third carry an effect
rows = list(csv.DictReader(open(os.path.join(TF, 'techs_TF.tsv'), encoding='ascii'), delimiter='\t'))
eff = [r for r in rows if r['effects'].strip()]
if len(eff) * 3 > len(rows):
    bad('techs_TF.tsv: %d of %d technologies carry a direct effect' % (len(eff), len(rows)))
for r in rows:
    if 'FLAVOR_MILITARY' in r['flavors'] and int(re.search(r'FLAVOR_MILITARY:(\d+)', r['flavors']).group(1)) > 3:
        bad('%s: FLAVOR_MILITARY above 3' % r['type'])

# ---------------------------------------------------------------- art: one icon per tech and building, one splash per wonder
art = list(csv.DictReader(open(os.path.join(TF, 'art_TF.tsv'), encoding='ascii'), delimiter='\t'))
have = set((a['id'], a['kind']) for a in art)
for t in mine:
    if ('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon') not in have:
        bad('art: no icon for %s' % t)
for t, bi in B.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in have:
        bad('art: no icon for %s' % t)
    if kind(bi) != 'REG' and (i, 'splash') not in have:
        bad('art: no splash for %s' % t)
if len(art) != len(have):
    bad('art: a row is duplicated')

# ---------------------------------------------------------------- re-homes never point at a building this batch also makes
for r in csv.DictReader(open(os.path.join(TF, 'rehome_TF.tsv'), encoding='ascii'), delimiter='\t'):
    if r['new_tech'] not in mine:
        bad('rehome: %s targets %s, not a TF technology' % (r['type'], r['new_tech']))
    if r['type'] in B:
        bad('rehome: %s is a building of this batch' % r['type'])

for p in P:
    print('PROBLEM: ' + p)
print('verify_tf: %d problems (buildings %s, technologies %d, texts %d, art rows %d)' % (len(P), counts, len(mine), len(T), len(art)))
sys.exit(1 if P else 0)
