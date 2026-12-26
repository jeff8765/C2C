# -*- coding: ascii -*-
"""Checker for batch BC "Agora" (round 9): the batch's own rules (ROUND9_GUIDE 4, 5, 6.5, 7).

    python verify_bc.py

Reads the table of gen_bc.py and the files it wrote. Prints every problem and a last line
"BC CHECK: <n> problems". Exit code 1 on any problem.
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_bc as G  # noqa: E402

P = []


def bad(msg):
    P.append(msg)


ERA_CAPS = {  # commerce, production, happy+health, specialists, maintenance floor
    'Nanotech': (40, 10, 4, 2, -5), 'Transhuman': (60, 15, 5, 2, -10), 'Stellar': (90, 25, 5, 2, -15)}
PERCENT_TAGS = ('CommerceModifiers', 'YieldModifiers', 'iEspionageDefense', 'iGreatPeopleRateModifier',
                'iMilitaryProductionModifier', 'iSpaceProductionModifier', 'iTradeRouteModifier')
FORBIDDEN = ('YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
             'iHealthPercentPerPopulation', 'iFoodKept', 'iGlobalPopulationChange', 'FreeTechs', 'iFreeTechs',
             'FreeUnitClass', 'iGoldenAge', 'iGoldenAgeModifier', 'iWorkableRadius', 'iTradeRoutes', 'iiPrereqPopulation',
             'iPrereqPopulation', 'VictoryThresholds', 'PrereqNotInCityBuildings')

# ---------------------------------------------------------------- slots (guide 4)
slot_techs = [t for t, r in G.SLOT_ROWS.items() if 'BC' in r['slots'].split()]
used = {}
for e in G.SPEC:
    used.setdefault(e['tech'], []).append(e['key'])
for t in slot_techs:
    if len(used.get(t, [])) != 1:
        bad('slot %s holds %d buildings (want exactly 1): %s' % (t, len(used.get(t, [])), used.get(t)))
for t in used:
    if t not in slot_techs:
        bad('building on %s, which is not a BC slot' % t)
if len(G.SPEC) != 34:
    bad('34 slots, %d buildings' % len(G.SPEC))

# ---------------------------------------------------------------- National Wonders (5, one per era at least)
nws = [e for e in G.SPEC if e['kind'] == 'NW']
if len(nws) != 5:
    bad('%d National Wonders (want 5)' % len(nws))
for era in ERA_CAPS:
    if not any(G.SLOT_ROWS[e['tech']]['era'] == era for e in nws):
        bad('no National Wonder in %s' % era)

# ---------------------------------------------------------------- numbers (guide 5, 6.5)
gp_reg = 0
gp_all = 0
names = set()
for e in G.SPEC:
    k = e['key']
    era = G.SLOT_ROWS[e['tech']]['era']
    capc, capp, caph, caps, capm = ERA_CAPS[era]
    mult = 2 if e['kind'] == 'NW' else 1
    eff = dict(e['eff'])
    if len(eff) != len(e['eff']):
        bad('%s: a tag appears twice' % k)
    for tag in eff:
        if tag in FORBIDDEN:
            bad('%s: forbidden tag %s' % (k, tag))
    com = eff.get('CommerceChanges', ('list', '', []))[2]
    if sum(com) > capc * mult:
        bad('%s: commerce %d over cap %d' % (k, sum(com), capc * mult))
    yl = list(eff.get('YieldChanges', ('list', '', []))[2]) + [0, 0, 0]
    if yl[0]:
        bad('%s: food %d (BC gives no food)' % (k, yl[0]))
    if yl[1] > capp * mult:
        bad('%s: production %d over cap' % (k, yl[1]))
    hh = eff.get('iHappiness', 0) + eff.get('iHealth', 0)
    if hh > caph * mult:
        bad('%s: happiness + health %d over cap %d' % (k, hh, caph * mult))
    sp = sum(n for _, n in [(c[1][0][1], c[1][1][1]) for c in eff['SpecialistCounts'][1]]) \
        if 'SpecialistCounts' in eff else 0
    if sp > caps * mult:
        bad('%s: %d specialist slots over cap' % (k, sp))
    pcts = []
    for tag in PERCENT_TAGS:
        if tag in eff:
            v = eff[tag]
            vals = v[2] if isinstance(v, tuple) else [v]
            pcts += [x for x in vals if x]
    if e['kind'] == 'REG' and (len(pcts) > 1 or any(abs(x) > 3 for x in pcts)):
        bad('%s: percent modifiers %s (ordinary: at most one, at most 3)' % (k, pcts))
    if e['kind'] == 'NW' and any(abs(x) > 8 for x in pcts):
        bad('%s: percent modifiers %s over 8' % (k, pcts))
    floor = -5 if e['kind'] == 'REG' else -10      # validator R9-E7: ordinary / NW / WW = -5 / -10 / -15
    if eff.get('iMaintenanceModifier', 0) < floor:
        bad('%s: iMaintenanceModifier %d below %d' % (k, eff['iMaintenanceModifier'], floor))
    if 'PropertyManipulators' in eff:
        for src in eff['PropertyManipulators'][1]:
            amt = dict(src[1])['iAmountPerTurn']
            if not 5 <= abs(amt) <= 35:
                bad('%s: property source %d outside 5..35' % (k, amt))
    if e['gp']:
        gp_all += 1
        if e['gp'][0] not in ('UNIT_ARTIST', 'UNIT_GREAT_STATESMAN'):
            bad('%s: great person %s (BC: artists, statesmen)' % (k, e['gp'][0]))
        if e['kind'] == 'REG':
            gp_reg += 1
            if e['gp'][1] > 3:
                bad('%s: %d great-people points over 3' % (k, e['gp'][1]))
        elif e['gp'][1] > 6:
            bad('%s: %d great-people points over 6' % (k, e['gp'][1]))
    # texts
    for fld in ('name', 'pedia', 'strategy', 'summary', 'icon'):
        s = e[fld]
        if not all(32 <= ord(ch) < 127 for ch in s):
            bad('%s: non-ASCII in %s' % (k, fld))
        if fld != 'summary' and re.search(r'[%<>&]', s):
            bad('%s: %% < > or & in %s' % (k, fld))
    w = len(e['pedia'].split())
    if not 60 <= w <= 160:
        bad('%s: pedia %d words' % (k, w))
    ns = len(re.findall(r'[.!?](\s|$)', e['strategy']))
    if not 1 <= ns <= 2:
        bad('%s: strategy has %d sentences' % (k, ns))
    if re.search(r'\d', e['strategy']):
        bad('%s: strategy quotes a number' % k)
    if e['kind'] == 'NW' and not e.get('splash'):
        bad('%s: National Wonder without splash' % k)
    if e['name'].lower() in names:
        bad('%s: name used twice' % k)
    names.add(e['name'].lower())
    if not re.match(r'^HZ_[A-Z0-9_]+$', k):
        bad('%s: Type format' % k)
    if G.building_cost(e) != int(G.COST_ROWS[G.SLOT_ROWS[e['tech']]['cost_col']]['rule_' + e['kind']]):
        bad('%s: cost' % k)
if gp_all > 10:
    bad('%d buildings with great-people points (at most 10, National Wonders included)' % gp_all)

# ---------------------------------------------------------------- written files
BX = os.path.join(G.BC, 'Modules', 'Horizons', 'Horizons_BC_CIV4BuildingInfos.xml')
TX = os.path.join(G.BC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BC_CIV4GameText.xml')
for path in (BX, TX):
    raw = io.open(path, 'rb').read()
    if any(b > 127 for b in raw):
        bad('%s: non-ASCII bytes' % path)
    try:
        ET.fromstring(raw)
    except ET.ParseError as ex:
        bad('%s: XML %s' % (path, ex))
ns = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
root = ET.parse(BX).getroot()
types = [b.find(ns + 'Type').text for b in root.iter(ns + 'BuildingInfo')]
if len(types) != len(G.SPEC):
    bad('building file holds %d entries' % len(types))
for b in root.iter(ns + 'BuildingInfo'):
    cats = [c.text for c in b.iter(ns + 'MapCategoryType')]
    if cats != ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']:
        bad('%s: categories %s' % (b.find(ns + 'Type').text, cats))
    if b.find(ns + 'iHurryCostModifier').text != '10000':
        bad('%s: iHurryCostModifier' % b.find(ns + 'Type').text)
troot = ET.parse(TX).getroot()
fns = '{http://www.firaxis.com}'
keys = [t.find(fns + 'Tag').text for t in troot.iter(fns + 'TEXT')]
for t in types:
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in keys:
            bad('missing text TXT_KEY_%s%s' % (t, suf))
art = io.open(os.path.join(G.BC, 'art_BC.tsv'), encoding='ascii').read().splitlines()
if art[0] != 'id\tkind\tsubject\tbrief':
    bad('art header')
rows = [a.split('\t') for a in art[1:]]
for e in G.SPEC:
    i = 'hz_' + e['key'][3:].lower()
    kinds = [r[1] for r in rows if r[0] == i]
    want = ['icon', 'splash'] if e['kind'] == 'NW' else ['icon']
    if kinds != want:
        bad('%s: art rows %s' % (i, kinds))

# ---------------------------------------------------------------- summary
for msg in P:
    print('PROBLEM', msg)
era_n = {}
for e in G.SPEC:
    era_n.setdefault((G.SLOT_ROWS[e['tech']]['era'], e['kind']), 0)
    era_n[(G.SLOT_ROWS[e['tech']]['era'], e['kind'])] += 1
print('counts:', ', '.join('%s %s %d' % (a, b, n) for (a, b), n in sorted(era_n.items())))
print('buildings with great-people points: %d (%d ordinary)' % (gp_all, gp_reg))
cult = sum((dict(e['eff']).get('CommerceChanges', ('l', '', [0, 0, 0]))[2] + [0, 0, 0])[2] for e in G.SPEC)
print('flat culture over the batch: %d; culture percent over the batch: %d' % (
    cult, sum((dict(e['eff']).get('CommerceModifiers', ('l', '', []))[2] + [0, 0, 0])[2] for e in G.SPEC)))
print('BC CHECK: %d problems' % len(P))
sys.exit(1 if P else 0)
