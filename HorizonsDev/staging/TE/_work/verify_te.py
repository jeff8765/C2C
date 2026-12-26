# -*- coding: utf-8 -*-
"""Batch TE checker: the rules of this batch that the general validator (tools/hz_validate.py) cannot know.

    python verify_te.py        (Python 3.11; reads gen_te.py's table and the files it wrote)
Exit code 1 on any FAIL.
"""
import csv, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, HERE)
import gen_te as G

fails, notes = [], []
def fail(m): fails.append(m)
def ok(m): notes.append(m)

# ---------------------------------------------------------------- plan and cost table
plan = [r for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8'), delimiter='\t')
        if r['thread'] == 'TE']
plan_by = {r['type']: r for r in plan}
base = {}
for line in open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) >= 4 and p[0].isdigit():
        base[int(p[0])] = int(p[2])

# ---------------------------------------------------------------- techs
tt = [t['type'] for t in G.TECHS]
if sorted(tt) != sorted(plan_by):
    fail('technologies %s differ from the plan %s' % (tt, sorted(plan_by)))
n_eff = 0
for t in G.TECHS:
    p = plan_by.get(t['type'])
    if p and t['name'] != p['name']:
        fail('%s: name %r, plan %r' % (t['type'], t['name'], p['name']))
    w = len(t['pedia'].split())
    if not 120 <= w <= 200:
        fail('%s: pedia has %d words (120-200)' % (t['type'], w))
    q = t['quote']
    if len(q) > 220 or not re.match(r'^"[^"]+" - \S', q) or '[' in q:
        fail('%s: quote form/length (%d): %s' % (t['type'], len(q), q))
    if len(re.findall(r'[.!?](\s|$)', t['strategy'])) > 2:
        fail('%s: strategy longer than two sentences' % t['type'])
    if t['effects']:
        n_eff += 1
    if not t['quote_source']:
        fail('%s: no quote_source' % t['type'])
if n_eff > len(G.TECHS) // 3:
    fail('%d technologies carry an effect (max %d)' % (n_eff, len(G.TECHS) // 3))

# ---------------------------------------------------------------- buildings
own = set('BUILDING_HZ_' + b['name'] for b in G.BUILDINGS)
counts = {'REG': 0, 'WW': 0, 'NW': 0}
per_tech = {t: 0 for t in tt}
LIVE_HZ_OK = {'BUILDING_HZ_PHASED_ARRAY_TRANSMITTER'}          # live Horizons (round 3, batch OP)
for b in G.BUILDINGS:
    t = 'BUILDING_HZ_' + b['name']
    counts[b['cls']] += 1
    if b['tech'] not in per_tech:
        fail('%s: PrereqTech %s is not a TE technology' % (t, b['tech']))
        continue
    if b['cls'] == 'REG':
        per_tech[b['tech']] += 1
    col = int(plan_by[b['tech']]['cost_col'])
    if b['cats'] == G.EARTH:
        want = base[col] * {'REG': 1, 'NW': 2, 'WW': 6}[b['cls']]
        if b['cost'] != want:
            fail('%s: cost %d, table at cost_col %d wants %d' % (t, b['cost'], col, want))
    else:
        if not (b['cost'] % 100 == 55 and 4555 <= b['cost'] <= 5955):
            fail('%s: space cost %d outside the Nanotech house style 4555-5955 ending in 55' % (t, b['cost']))
        hurry = [v for k, v in b['body'] if k == 'iHurryCostModifier']
        if hurry != ['10000']:
            fail('%s: space building needs iHurryCostModifier 10000' % t)
    w = len(b['pedia'].split())
    lo, hi = (60, 110) if b['cats'] != G.EARTH else (90, 160)
    if not lo <= w <= hi:
        fail('%s: pedia has %d words (%d-%d)' % (t, w, lo, hi))
    if len(re.findall(r'[.!?](\s|$)', b['strategy'])) > 2:
        fail('%s: strategy longer than two sentences' % t)
    # references to other round-7 / Horizons buildings
    flat = json.dumps(b['body'])
    for ref in set(re.findall(r'BUILDING_HZ_[A-Z0-9_]+', flat)):
        if ref not in own and ref not in LIVE_HZ_OK:
            fail('%s names %s, which is neither this batch\'s nor a live Horizons building' % (t, ref))
    if b['cls'] in ('WW', 'NW') and not any(k == 'iConquestProb' or k == 'bNeverCapture' for k, v in b['body']):
        fail('%s: wonder without iConquestProb / bNeverCapture' % t)
for t, n in per_tech.items():
    if n < 1:
        fail('%s unlocks no ordinary building' % t)
want_q = {'REG': 9, 'WW': 4, 'NW': 1}
if counts != want_q:
    fail('quotas %s, thread row asks %s' % (counts, want_q))

# capstone
cap = [b for b in G.BUILDINGS if b['cls'] == 'NW']
for b in cap:
    body = dict(b['body'])
    reqs = [c[1][0][1] for c in body.get('PrereqAmountBuildings', [])]
    if not 2 <= len(reqs) <= 3 or any(r not in own for r in reqs):
        fail('capstone needs 2-3 of the thread\'s own buildings, has %s' % reqs)
    nonobs = [r for r in reqs if not any(k == 'ObsoleteTech' for k, v in
                                         next(x for x in G.BUILDINGS if 'BUILDING_HZ_' + x['name'] == r)['body'])]
    if not nonobs:
        fail('capstone: every required building obsoletes')
    if 'GlobalBuildingExtraCommerces' not in body:
        fail('capstone strengthens nothing (GlobalBuildingExtraCommerces)')
    if plan_by[b['tech']]['type'] not in tt[2:]:
        fail('capstone tech must sit in the middle or later part of the thread')

# ---------------------------------------------------------------- ascii and forbidden characters in all texts
def check_text(where, s):
    if any(ord(c) > 126 for c in s):
        fail('%s: non-ASCII character' % where)
    for bad in ('%', '<', '>', '&', '--'):
        if bad in s:
            fail('%s: forbidden %r' % (where, bad))
for t in G.TECHS:
    for k in ('name', 'pedia', 'quote', 'strategy'):
        check_text(t['type'] + '.' + k, t[k])
for b in G.BUILDINGS:
    for k in ('disp', 'pedia', 'strategy'):
        check_text(b['name'] + '.' + k, b[k])

# ---------------------------------------------------------------- names against the game
existing = set()
for r in csv.reader(open(os.path.join(HZ, 'content', 'r7', 'names_existing_r7.tsv'), encoding='utf-8'), delimiter='\t'):
    if len(r) > 2:
        existing.add(r[2].strip().lower())
        existing.add(r[1].strip())
for b in G.BUILDINGS:
    if b['disp'].lower() in existing:
        fail('display name %r already exists in the game' % b['disp'])
    if 'BUILDING_HZ_' + b['name'] in existing:
        fail('Type BUILDING_HZ_%s already exists' % b['name'])
for u, n, _ in G.GP_NAMES:
    if n.lower() in existing:
        fail('great-person name %r already in the game' % n)
if not 8 <= len(G.GP_NAMES) <= 12:
    fail('%d great-person names (8-12)' % len(G.GP_NAMES))
if len(G.HINTS) != 2:
    fail('%d hints (2)' % len(G.HINTS))

# ---------------------------------------------------------------- written files agree with the table
xml = os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_TE_CIV4BuildingInfos.xml')
root = etree.parse(xml).getroot()
types = [e.text for e in root.iter('{*}Type')]
if types != ['BUILDING_HZ_' + b['name'] for b in G.BUILDINGS]:
    fail('building XML is stale: run gen_te.py')
art = list(csv.DictReader(open(os.path.join(ROOT, 'art_TE.tsv'), encoding='utf-8'), delimiter='\t'))
have = set((r['id'], r['kind']) for r in art)
for t in G.TECHS:
    if ('hz_tech_' + t['type'][8:].lower(), 'icon') not in have:
        fail('art row missing for %s' % t['type'])
for b in G.BUILDINGS:
    if ('hz_' + b['name'].lower(), 'icon') not in have:
        fail('icon row missing for %s' % b['name'])
    if b['cls'] in ('WW', 'NW') and ('hz_' + b['name'].lower(), 'splash') not in have:
        fail('splash row missing for %s' % b['name'])
txt = etree.parse(os.path.join(ROOT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TE_CIV4GameText.xml')).getroot()
tags = [e.text for e in txt.iter('{*}Tag')]
if len(tags) != len(set(tags)) or len(tags) != 4 * len(G.TECHS) + 3 * len(G.BUILDINGS):
    fail('GameText has %d tags, expected %d' % (len(tags), 4 * len(G.TECHS) + 3 * len(G.BUILDINGS)))

for m in notes:
    print('ok   ', m)
for m in fails:
    print('FAIL ', m)
print('verify_te: %d technologies, %d buildings (%s) - %d FAIL' % (len(G.TECHS), len(G.BUILDINGS),
      ', '.join('%s %d' % kv for kv in sorted(counts.items())), len(fails)))
sys.exit(1 if fails else 0)
