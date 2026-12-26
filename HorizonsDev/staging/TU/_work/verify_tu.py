# -*- coding: ascii -*-
"""Checker for batch TU (the Lamp): the rules of this batch that hz_validate.py cannot know.

    python verify_tu.py

Reads the GENERATED files (not gen_tu.py's table), so it also catches a hand edit:
  1  every technology of the thread unlocks at least one ORDINARY building of this batch;
  2  every iCost = the mod's cost table at the technology's cost_col (x1 / x2 NW / x6 WW);
  3  every BUILDING_HZ_* named anywhere is a building of THIS batch; every TECH_HZ_* named is of thread TU
     (or, as ObsoleteTech, any plan technology);
  4  a building that is replaced (ReplacementBuildings) is never required alone (PrereqInCityBuildings,
     PrereqAmountBuildings) - only in a PrereqOrBuildings list together with what replaces it;
  5  the capstone: exactly one National Wonder; its PrereqTech is in the second half of the thread; it needs at
     least one thread building in PrereqAmountBuildings that never obsoletes and is never replaced; its
     GlobalBuildingExtraCommerces name only this batch's buildings;
  6  World Wonders: iMaxGlobalInstances 1, MovieDefineTag, a splash row; every building an icon row; every
     technology an icon row;
  7  texts: ASCII, none of % < > & [ ], technology names = plan names, pedia word counts, quote form and length,
     strategy texts without digits;
  8  techs_TU.tsv: one row per technology, at most a third with an effect;
  9  rehome_TU.tsv: new_tech of thread TU, every row carries a rehome_check verdict; gp_names 8-12 rows; 2 hints.
Exit 0 when everything holds.
"""
import csv
import io
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
TU = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TU))
B = 'TU'
NS = '{http://www.firaxis.com}'


def read_tsv(path):
    with io.open(path, encoding='utf-8') as f:
        rows = list(csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    return [dict(zip(rows[0], r)) for r in rows[1:] if r]


PLAN_ALL = dict((r['type'], r) for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv')))
PLAN = dict((t, r) for t, r in PLAN_ALL.items() if r['thread'] == B)
ORDER = [t for t, r in sorted(PLAN.items(), key=lambda kv: (int(kv[1]['cost_col']), kv[0]))]
COST_BASE = {}
for line in io.open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if p and p[0].isdigit() and len(p) >= 6:
        COST_BASE[int(p[0])] = int(p[-4])

errors = []


def err(where, msg):
    errors.append('%s: %s' % (where, msg))


def kids(e):
    return list(e)


def txt(e):
    return (e.text or '').strip() if e is not None else ''


# ------------------------------------------------------------------ buildings
broot = ET.parse(os.path.join(TU, 'Modules', 'Horizons', 'Horizons_TU_CIV4BuildingInfos.xml')).getroot()
for _e in broot.iter():                       # drop the x-schema namespace
    _e.tag = _e.tag.split('}')[-1]
blds = {}
for e in broot.iter():
    if e.tag.endswith('BuildingInfo') and not e.tag.endswith('BuildingInfos'):
        blds[txt(e.find('Type'))] = e


def kind_of(e):
    if txt(e.find('iMaxGlobalInstances')) == '1':
        return 'WW'
    if txt(e.find('iMaxPlayerInstances')) == '1':
        return 'NW'
    return 'B'


def all_values(e):
    return [(c.tag, txt(c)) for c in e.iter() if not list(c)]


replaced = set()
for t, e in blds.items():
    rb = e.find('ReplacementBuildings')
    if rb is not None:
        replaced.add(t)
unlock = dict((t, 0) for t in PLAN)
for t, e in blds.items():
    k = kind_of(e)
    pt = txt(e.find('PrereqTech'))
    if pt not in PLAN:
        err(t, 'PrereqTech %s is not a technology of thread TU' % pt)
        continue
    if k == 'B':
        unlock[pt] += 1
    want = COST_BASE[int(PLAN[pt]['cost_col'])] * {'B': 1, 'NW': 2, 'WW': 6}[k]
    if txt(e.find('iCost')) != str(want):
        err(t, 'iCost %s, the cost table at column %s asks %d' % (txt(e.find('iCost')), PLAN[pt]['cost_col'], want))
    for tag, v in all_values(e):
        if v.startswith('BUILDING_HZ_') and v not in blds:
            err(t, '%s names %s, which is not a building of this batch' % (tag, v))
        if v.startswith('TECH_HZ_'):
            if tag == 'ObsoleteTech' and v in PLAN_ALL:
                continue
            if v not in PLAN:
                err(t, '%s names %s, not a technology of thread TU' % (tag, v))
    for path in ('PrereqInCityBuildings/BuildingType', 'PrereqAmountBuildings/PrereqBuilding/BuildingType'):
        for c in e.findall(path):
            if txt(c) in replaced:
                err(t, '%s requires %s alone, but it is replaced (it would lock out)' % (path.split('/')[0], txt(c)))
    if k == 'WW':
        if e.find('MovieDefineTag') is None or txt(e.find('iConquestProb')) != '100':
            err(t, 'World Wonder without MovieDefineTag or iConquestProb 100')
    ob = txt(e.find('ObsoleteTech'))
    if ob and ob in PLAN_ALL and int(PLAN_ALL[ob]['cost_col']) <= int(PLAN[pt]['cost_col']):
        err(t, 'ObsoleteTech %s is not later than %s' % (ob, pt))
for t, n in unlock.items():
    if not n:
        err(t, 'unlocks no ordinary building of this batch')

nws = [t for t, e in blds.items() if kind_of(e) == 'NW']
if len(nws) != 1:
    err('capstone', '%d National Wonders, expected exactly one' % len(nws))
for t in nws:
    e = blds[t]
    pt = txt(e.find('PrereqTech'))
    if ORDER.index(pt) < len(ORDER) // 2:
        err(t, 'capstone PrereqTech %s is in the first half of the thread' % pt)
    need = [txt(c) for c in e.findall('PrereqAmountBuildings/PrereqBuilding/BuildingType')]
    lasting = [b for b in need if b in blds and blds[b].find('ObsoleteTech') is None and b not in replaced]
    if not lasting:
        err(t, 'no building of PrereqAmountBuildings is a thread building that never obsoletes')
    for c in e.findall('GlobalBuildingExtraCommerces/BuildingExtraCommerce/BuildingType'):
        if txt(c) not in blds:
            err(t, 'GlobalBuildingExtraCommerces names %s, not a building of this batch' % txt(c))

# ------------------------------------------------------------------ texts
troot = ET.parse(os.path.join(TU, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TU_CIV4GameText.xml')).getroot()
texts = {}
for e in troot.iter():
    if e.tag.endswith('TEXT'):
        tag = e.find(NS + 'Tag') if e.find(NS + 'Tag') is not None else e.find('Tag')
        en = e.find(NS + 'English') if e.find(NS + 'English') is not None else e.find('English')
        texts[txt(tag)] = en.text or ''
for k, v in texts.items():
    if any(ord(ch) > 126 for ch in v) or any(ch in v for ch in '%<>&[]'):
        err(k, 'forbidden character')
    if k.endswith('_STRATEGY') and re.search(r'\d', v):
        err(k, 'strategy text holds a digit')
for t, r in PLAN.items():
    base = 'TXT_KEY_' + t
    for s in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
        if base + s not in texts:
            err(t, 'missing ' + base + s)
    if texts.get(base) != r['name']:
        err(t, 'name %r, plan says %r' % (texts.get(base), r['name']))
    n = len(texts.get(base + '_PEDIA', '').split())
    if not 120 <= n <= 200:
        err(t, 'pedia %d words' % n)
    q = texts.get(base + '_QUOTE', '')
    if len(q) > 220 or not re.match(r'^".+" - \S', q):
        err(t, 'quote form or length (%d)' % len(q))
for t in blds:
    base = 'TXT_KEY_' + t
    for s in ('', '_PEDIA', '_STRATEGY'):
        if base + s not in texts:
            err(t, 'missing ' + base + s)
    n = len(texts.get(base + '_PEDIA', '').split())
    if not 90 <= n <= 160:
        err(t, 'pedia %d words' % n)

# ------------------------------------------------------------------ tables
art = read_tsv(os.path.join(TU, 'art_TU.tsv'))
have = set((r['id'], r['kind']) for r in art)
for t in PLAN:
    if ('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon') not in have:
        err(t, 'no icon row')
for t, e in blds.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in have:
        err(t, 'no icon row')
    if kind_of(e) != 'B' and (i, 'splash') not in have:
        err(t, 'no splash row')
techs = read_tsv(os.path.join(TU, 'techs_TU.tsv'))
if sorted(r['type'] for r in techs) != sorted(PLAN):
    err('techs_TU.tsv', 'rows do not match the thread')
neff = sum(1 for r in techs if r['effects'].strip())
if neff * 3 > len(PLAN):
    err('techs_TU.tsv', '%d technologies carry an effect' % neff)
for r in read_tsv(os.path.join(TU, 'rehome_TU.tsv')):
    if r['new_tech'] not in PLAN:
        err(r['type'], 're-home to %s, not a TU technology' % r['new_tech'])
    if not re.search(r'VERDICT: (SAFE-EARLIER|SAFE-SAME|SAFE-LATER|RISKY)', r['why']):
        err(r['type'], 'no rehome_check verdict in why')
    if r['type'] in blds:
        err(r['type'], 'a building of this batch cannot be re-homed')
gp = read_tsv(os.path.join(TU, 'gp_names_TU.tsv'))
if not 8 <= len(gp) <= 12:
    err('gp_names_TU.tsv', '%d names' % len(gp))
hints = json.load(io.open(os.path.join(TU, 'hints_TU.json'), encoding='utf-8'))
if len(hints) != 2:
    err('hints_TU.json', '%d hints' % len(hints))

nb = sum(1 for e in blds.values() if kind_of(e) == 'B')
nw = sum(1 for e in blds.values() if kind_of(e) == 'WW')
print('verify_tu: %d technologies, %d buildings (ordinary %d, World Wonders %d, National Wonders %d), %d texts, %d art rows'
      % (len(PLAN), len(blds), nb, nw, len(nws), len(texts), len(art)))
for x in errors:
    print('  ERROR ' + x)
print('verify_tu: %s (%d errors)' % ('OK' if not errors else 'FAILED', len(errors)))
sys.exit(1 if errors else 0)
