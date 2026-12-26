# -*- coding: ascii -*-
"""Checker for batch BI (round 9 "Foundries"): reads the GENERATED files (not the table) and tests the batch's own
rules from ROUND9_GUIDE 4, 5 and 6.3.

    python verify_bi.py          prints every finding, last line "verify_bi: ERRORS n, WARNINGS m"
"""
import collections, io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BI = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BI))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
sys.path.insert(0, HERE)
import hz_r9  # noqa: E402
import gen_bi  # noqa: E402  (only for the real / extrapolated flag of each pedia)

ERR, WARN = [], []
SLOTS = hz_r9.load_slots()
COSTS = hz_r9.load_cost_levels()
REFS = json.load(io.open(os.path.join(HZ, 'content', 'r9', 'tools_wip', 'hz_refs_r9_installed.json'), encoding='utf-8'))
LIVE = set(REFS['types'])
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
# guide 5: ordinary caps per era (commerce, production, happy+health, specialists); NW twice
CAPS = {'Nanotech': (40, 10, 4, 2), 'Transhuman': (60, 15, 5, 2), 'Stellar': (90, 25, 5, 2)}
MAINT = {'Nanotech': -5, 'Transhuman': -10, 'Stellar': -15}
PCT_TAGS = ['YieldModifiers', 'CommerceModifiers', 'iMilitaryProductionModifier', 'iSpaceProductionModifier',
            'iGreatPeopleRateModifier', 'BonusYieldModifiers', 'BonusCommercePercentChanges', 'DomainProductionModifiers',
            'iTradeRouteModifier', 'iExperience']
FORBIDDEN = ['YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
             'iHealthPercentPerPopulation', 'iPrereqPopulation', 'FreeTechs', 'iFreeTechs', 'FreeUnits', 'iGoldenAge',
             'iGlobalPopulationChange', 'iPopulationChange', 'iWorkableRadius', 'iTradeRoutes', 'iFoodKept',
             'VictoryThresholds', 'NewCityFree']


def strip_ns(root):
    for el in root.iter():
        el.tag = el.tag.split('}', 1)[-1]
    return root


def ints(el, child):
    return [int(x.text) for x in el.findall(child)] if el is not None else []


def err(m):
    ERR.append(m)


def warn(m):
    WARN.append(m)


MODD = os.path.join(BI, 'Modules', 'Horizons')
broot = strip_ns(ET.parse(os.path.join(MODD, 'Horizons_BI_CIV4BuildingInfos.xml')).getroot())
groot = strip_ns(ET.parse(os.path.join(MODD, 'Horizons_BI_CIV4BonusInfos.xml')).getroot())
troot = strip_ns(ET.parse(os.path.join(BI, 'XML', 'GameText', 'Modules', 'Horizons',
                                      'Horizons_BI_CIV4GameText.xml')).getroot())
TEXT = dict((t.findtext('Tag'), t.findtext('English')) for t in troot.iter('TEXT'))
NEW_GOODS = [b.findtext('Type') for b in groot.iter('BonusInfo')]
GOOD_TECH = dict((b.findtext('Type'), b.findtext('TechReveal')) for b in groot.iter('BonusInfo'))
SPEC = dict(('BUILDING_' + e['key'], e) for e in gen_bi.SPEC)

# ------------------------------------------------------------------ the new goods (OP shape, guide 6.3)
for b in groot.iter('BonusInfo'):
    t = b.findtext('Type')
    tags = [c.tag for c in b]
    if tags != ['Type', 'Description', 'Civilopedia', 'BonusClassType', 'ArtDefineTag', 'TechReveal', 'TechCityTrade']:
        err('%s: bonus tags differ from the seven-tag OP shape: %s' % (t, tags))
    if not t.startswith('BONUS_HZ_'):
        err('%s: new good must be BONUS_HZ_<NAME>' % t)
    if b.findtext('TechReveal') not in SLOTS:
        warn('%s: reveal technology %s is not a round-9 slot technology' % (t, b.findtext('TechReveal')))
    if t in LIVE:
        err('%s: Type already exists in the game' % t)
if len(NEW_GOODS) > 8:
    err('more than 8 new goods (%d)' % len(NEW_GOODS))

# ------------------------------------------------------------------ buildings
slot_have = collections.Counter()
nw_era = collections.Counter()
kinds = collections.Counter()
makers = collections.defaultdict(list)
users = collections.defaultdict(list)
live_makers = []
names = {}
types = []
for b in broot.iter('BuildingInfo'):
    t = b.findtext('Type')
    types.append(t)
    e = SPEC.get(t)
    tech = b.findtext('PrereqTech')
    s = SLOTS.get(tech)
    if s is None:
        err('%s: technology %s is not in SLOTS_R9.tsv' % (t, tech))
        continue
    era = s['era']
    slot_have[tech] += 1
    nw = b.find('iMaxPlayerInstances') is not None
    kind = 'NW' if nw else 'REG'
    kinds[kind] += 1
    if b.find('iMaxGlobalInstances') is not None:
        err('%s: no World Wonders in a slot batch' % t)
    if nw:
        nw_era[era] += 1
        if b.findtext('bNeverCapture') != '1' or b.findtext('iCostCountModifier') != '0' or \
                b.findtext('iCostMaterialsModifier') != '0' or b.findtext('MovieDefineTag') is None:
            err('%s: National Wonder shape (bNeverCapture 1, count / materials 0, MovieDefineTag)' % t)
    else:
        if b.findtext('iConquestProb') != '66' or [b.findtext(x) for x in (
                'iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier')] != ['1'] * 4:
            err('%s: ordinary shape (ratings 1/1/1/1, iConquestProb 66)' % t)
    if b.findtext('iHurryCostModifier') != '10000':
        err('%s: iHurryCostModifier must be 10000' % t)
    want = COSTS[s['cost_col']][kind]
    if int(b.findtext('iCost')) != want:
        err('%s: iCost %s, the table at cost_col %s says %s' % (t, b.findtext('iCost'), s['cost_col'], want))
    cats = [c.text for c in b.iter('MapCategoryType')]
    if cats != ORBITAL:
        err('%s: MapCategoryTypes %s (default both orbital categories)' % (t, cats))
    for tag in ('Strategy', 'Advisor', 'Flavors', 'ArtDefineTag', 'Civilopedia', 'Description'):
        if b.find(tag) is None:
            err('%s: missing %s' % (t, tag))
    for f in FORBIDDEN:
        if b.find(f) is not None:
            err('%s: forbidden tag %s (guide 5)' % (t, f))
    # caps
    mult = 2 if nw else 1
    ccap, pcap, hcap, scap = [x * mult for x in CAPS[era]]
    com = sum(ints(b.find('CommerceChanges'), 'iCommerce'))
    yl = ints(b.find('YieldChanges'), 'iYield') + [0, 0, 0]
    hh = int(b.findtext('iHealth') or 0) + int(b.findtext('iHappiness') or 0)
    sp = sum(int(x.text) for x in b.iter('iSpecialistCount'))
    if yl[0] or yl[2]:
        err('%s: YieldChanges food / commerce must be 0 (food: none)' % t)
    if com > ccap:
        err('%s: commerce %d > cap %d' % (t, com, ccap))
    if yl[1] > pcap:
        err('%s: production %d > cap %d' % (t, yl[1], pcap))
    if hh > hcap:
        err('%s: happiness + health %d > cap %d' % (t, hh, hcap))
    if sp > scap:
        err('%s: specialists %d > cap %d' % (t, sp, scap))
    for fy in b.iter('YieldModifiers'):
        v = [int(x.text) for x in fy.findall('iYield')]
        if v and v[0]:
            err('%s: a food modifier' % t)
    # percent modifiers
    pct = []
    for tag in PCT_TAGS:
        el = b.find(tag)
        if el is None:
            continue
        vals = [int(x.text) for x in el.iter() if x.text and re.match(r'^-?\d+$', x.text.strip())]
        pct.append((tag, max(vals, key=abs) if vals else 0))
    if not nw and len(pct) > 1:
        err('%s: more than one percent modifier %s' % (t, pct))
    for tag, v in pct:
        lim = 8 if nw else (5 if tag == 'BonusYieldModifiers' else 3)
        if abs(v) > lim:
            err('%s: %s %d above %d' % (t, tag, v, lim))
    mm = int(b.findtext('iMaintenanceModifier') or 0)
    if mm and (mm > 0 or mm < MAINT[era]):
        err('%s: iMaintenanceModifier %d outside 0..%d' % (t, mm, MAINT[era]))
    for ps in b.iter('iAmountPerTurn'):
        if abs(int(ps.text)) > 35:
            err('%s: property source %s beyond the era range' % (t, ps.text))
    for bp in b.iter('iProductonModifier'):
        if int(bp.text) > 5:
            err('%s: bonus production modifier %s above 5' % (t, bp.text))
    # goods
    for fb in b.iter('FreeBonus'):
        makers[fb.text].append(t)
        if fb.text in NEW_GOODS:
            pass
        elif fb.text in LIVE:
            live_makers.append(t)
        else:
            err('%s: makes unknown resource %s' % (t, fb.text))
    used = set(x.text for x in b.findall('PrereqBonuses/Bonus')) | set(x.text for x in b.findall('Bonus'))
    for tag in ('BonusYieldModifiers', 'BonusProductionModifiers', 'BonusHealthChanges', 'BonusHappinessChanges'):
        used |= set(x.text for x in b.iter('BonusType') if b.find(tag) is not None and x in list(b.find(tag).iter()))
    for u in used:
        users[u].append(t)
        if u not in NEW_GOODS and u not in LIVE:
            err('%s: uses unknown resource %s' % (t, u))
        if u in NEW_GOODS:
            gx = SLOTS[GOOD_TECH[u]]['x']
            if gx > s['x']:
                warn('%s (x%d) uses %s, revealed later (x%d)' % (t, s['x'], u, gx))
    for pb in b.findall('PrereqInCityBuildings/BuildingType'):
        if pb.text not in LIVE and pb.text not in SPEC:
            err('%s: in-city prerequisite %s unknown' % (t, pb.text))
    # texts
    key = 'TXT_KEY_' + t
    nm = TEXT.get(key)
    if nm in names:
        err('%s: display name %r used twice' % (t, nm))
    names[nm] = t
    ped, strat = TEXT.get(key + '_PEDIA', ''), TEXT.get(key + '_STRATEGY', '')
    n = len(ped.split())
    lo, hi = (90, 160) if e and e['real'] else (60, 110)
    if not lo <= n <= hi:
        err('%s: pedia %d words, wants %d-%d' % (t, n, lo, hi))
    if re.search(r'\d', strat.replace('Helium-3', '')):
        warn('%s: Strategy quotes a number' % t)
    if len(re.findall(r'[.!?](\s|$)', strat)) > 2:
        err('%s: Strategy longer than two sentences' % t)

for k, v in TEXT.items():
    if any(ord(ch) > 126 for ch in v) or re.search(r'[%<>&]', v.replace('[COLOR_HIGHLIGHT_TEXT]', '')
                                                     .replace('[COLOR_REVERT]', '')):
        err('%s: non-ASCII or forbidden character' % k)
for g in NEW_GOODS:
    if 'TXT_KEY_' + g not in TEXT or 'TXT_KEY_' + g + '_PEDIA' not in TEXT:
        err('%s: texts missing' % g)
    elif not TEXT['TXT_KEY_' + g + '_PEDIA'].startswith('[COLOR_HIGHLIGHT_TEXT]'):
        err('%s: pedia must start with the highlighted name' % g)
    mk = makers.get(g, [])
    us = [u for u in users.get(g, []) if u not in mk]
    if not 1 <= len(mk) <= 2:
        err('%s: made by %d buildings (1-2)' % (g, len(mk)))
    if len(us) < 2:
        err('%s: used by %d other buildings (at least 2)' % (g, len(us)))

# ------------------------------------------------------------------ slots, quotas
want = hz_r9.slots_of('BI', SLOTS)
for tech in set(want) | set(slot_have):
    if want[tech] != slot_have[tech]:
        err('slot %s: plan %d, batch %d' % (tech, want[tech], slot_have[tech]))
if kinds['NW'] != 5:
    err('National Wonders: %d (want 5)' % kinds['NW'])
for era in hz_r9.ERAS:
    if not nw_era[era]:
        err('no National Wonder in %s' % era)
if len(set(live_makers)) < 10:
    err('only %d buildings make a live resource (at least 10)' % len(set(live_makers)))
for t in types:
    if t in LIVE:
        err('%s: Type already live' % t)

# ------------------------------------------------------------------ art
art = [ln.split('\t') for ln in io.open(os.path.join(BI, 'art_BI.tsv'), encoding='ascii').read().splitlines()]
if art[0] != ['id', 'kind', 'subject', 'brief']:
    err('art_BI.tsv header')
have = set((r[0], r[1]) for r in art[1:])
for t in types:
    aid = t[len('BUILDING_'):].lower()
    if (aid, 'icon') not in have:
        err('%s: no icon request' % t)
    if SPEC[t]['kind'] == 'NW' and (aid, 'splash') not in have:
        err('%s: no splash request' % t)
for g in NEW_GOODS:
    if ('hz_' + g[len('BONUS_HZ_'):].lower(), 'icon') not in have:
        err('%s: no icon request' % g)

# ------------------------------------------------------------------ report
tot = collections.Counter()
for b in broot.iter('BuildingInfo'):
    yl = ints(b.find('YieldChanges'), 'iYield') + [0, 0]
    tot['production'] += yl[1]
    c = ints(b.find('CommerceChanges'), 'iCommerce') + [0, 0, 0, 0]
    tot['gold'] += c[0]
    tot['research'] += c[1]
    for ym in b.findall('YieldModifiers'):
        v = ints(ym, 'iYield') + [0, 0]
        tot['production percent'] += v[1]
    for ym in b.findall('BonusYieldModifiers/BonusYieldModifier/YieldModifiers'):
        v = ints(ym, 'iYield') + [0, 0]
        tot['production percent (with goods)'] += v[1]
for m in WARN:
    print('WARN  ' + m)
for m in ERR:
    print('ERROR ' + m)
print('batch totals (every BI building in one city): ' + ', '.join('%s %d' % kv for kv in sorted(tot.items())))
print('counts: %s; NW per era %s; live-resource makers %d; new goods %d'
      % (dict(kinds), dict(nw_era), len(set(live_makers)), len(NEW_GOODS)))
print('verify_bi: ERRORS %d, WARNINGS %d' % (len(ERR), len(WARN)))
sys.exit(1 if ERR else 0)
