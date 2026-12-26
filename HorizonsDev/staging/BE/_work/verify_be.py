# -*- coding: ascii -*-
"""Checker for batch BE "Harbours" (round 9): reads the GENERATED files (not the table) and tests the batch's rules.

    python verify_be.py

Rules (ROUND9_GUIDE 4, 5, 6.4, 7): one building per BE slot, 5 National Wonders with at least one per era, both
orbital categories exactly, cost = cost table at cost_col, house shape, the flat caps per era (National Wonders x2),
at most one percent modifier (3; NW 8), at most 8 buildings with +1 trade route and their Strategy naming trajectory
routes, no food / per-citizen / free things, every text key present, ASCII, pedia length, an icon per building and a
splash per wonder, requirements earlier than the building.
Last line: 'BE CHECK: ERRORS n, WARNINGS m'.
"""
import collections
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BE = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BE))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9  # noqa: E402

BFILE = os.path.join(BE, 'Modules', 'Horizons', 'Horizons_BE_CIV4BuildingInfos.xml')
TFILE = os.path.join(BE, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BE_CIV4GameText.xml')
AFILE = os.path.join(BE, 'art_BE.tsv')
CAPS = {'Nanotech': (40, 10, 4), 'Transhuman': (60, 15, 5), 'Stellar': (90, 25, 5)}   # commerce, production, hap+hea
FORBIDDEN = ['YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
             'iHealthPercentPerPopulation', 'iGlobalPopulationChange', 'iFreeTechs', 'FreeTechs', 'FreeUnitClass',
             'iGoldenAge', 'iGlobalTradeRoutes', 'iPrereqPopulation', 'iWorkableRadius', 'NewCityFree',
             'VictoryThresholds', 'iFoodKept', 'iPopulationChange']
PERCENT = ['CommerceModifiers', 'YieldModifiers', 'iTradeRouteModifier', 'iForeignTradeRouteModifier',
           'iGreatPeopleRateModifier', 'iMilitaryProductionModifier', 'iSpaceProductionModifier']

errors, warns = [], []


def E(m):
    errors.append(m)


def W(m):
    warns.append(m)


def strip_ns(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def ints(el):
    return [int(c.text) for c in el] if el is not None else []


def main():
    slots = hz_r9.load_slots()
    costs = hz_r9.load_cost_levels()
    raw = io.open(BFILE, encoding='utf-8').read()
    try:
        raw.encode('ascii')
    except UnicodeEncodeError:
        E('building file is not ASCII')
    root = strip_ns(ET.fromstring(raw.encode('utf-8')))
    blds = root.findall('.//BuildingInfo')
    types = [b.findtext('Type') for b in blds]
    tech_of = dict((b.findtext('Type'), b.findtext('PrereqTech')) for b in blds)
    traw = io.open(TFILE, encoding='utf-8').read()
    for ch in '%':
        if ch in re.sub(r'<[^>]+>', '', traw):
            E('forbidden character %r in the text file' % ch)
    troot = strip_ns(ET.fromstring(traw.encode('utf-8')))
    texts = dict((t.findtext('Tag'), t.findtext('English') or '') for t in troot.findall('TEXT'))
    art = collections.defaultdict(set)
    for ln in io.open(AFILE, encoding='ascii').read().splitlines()[1:]:
        p = ln.split('\t')
        if len(p) != 4 or len(p[3].split()) < 12:
            E('art row malformed or brief too short: %s' % ln[:60])
        art[p[0]].add(p[1])

    # ---- slots and quotas
    want = hz_r9.slots_of('BE', slots)
    have = collections.Counter(tech_of.values())
    for t in set(want) | set(have):
        if want[t] != have[t]:
            E('slot mismatch on %s: %d slots, %d buildings' % (t, want[t], have[t]))
    nws = [b for b in blds if b.findtext('iMaxPlayerInstances') == '1']
    if len(blds) != 33:
        E('%d buildings, the plan says 33' % len(blds))
    if len(nws) != 5:
        E('%d National Wonders, the plan says 5' % len(nws))
    nw_eras = set(slots[b.findtext('PrereqTech')]['era'] for b in nws)
    for era in hz_r9.ERAS:
        if era not in nw_eras:
            E('no National Wonder in %s' % era)
    if len(set(types)) != len(types):
        E('duplicate Type')

    route_bldgs = 0
    for b in blds:
        t = b.findtext('Type')
        tech = b.findtext('PrereqTech')
        row = slots.get(tech)
        if row is None:
            E('%s: technology %s not in the slot plan' % (t, tech))
            continue
        era = row['era']
        nw = b.findtext('iMaxPlayerInstances') == '1'
        k = 'NW' if nw else 'REG'
        mult = 2 if nw else 1
        if not t.startswith('BUILDING_HZ_'):
            E('%s: Type prefix' % t)
        cats = [c.text for c in b.findall('MapCategoryTypes/MapCategoryType')]
        if sorted(cats) != ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']:
            E('%s: map categories %s' % (t, cats))
        cost = int(b.findtext('iCost'))
        if cost != costs[row['cost_col']][k]:
            E('%s: cost %d, table says %d' % (t, cost, costs[row['cost_col']][k]))
        shape = [b.findtext(x) for x in ('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                                         'iCostComplexityModifier')]
        if shape != (['1', '0', '0', '1'] if nw else ['1', '1', '1', '1']):
            E('%s: cost ratings %s' % (t, shape))
        if b.findtext('iHurryCostModifier') != '10000':
            E('%s: iHurryCostModifier' % t)
        if nw:
            if b.findtext('bNeverCapture') != '1' or not b.findtext('MovieDefineTag'):
                E('%s: National Wonder shape' % t)
        elif b.findtext('iConquestProb') != '66':
            E('%s: iConquestProb' % t)
        for tag in ('Description', 'Civilopedia', 'Strategy', 'Advisor', 'ArtDefineTag'):
            if not b.findtext(tag):
                E('%s: missing %s' % (t, tag))
        if b.find('Flavors/Flavor') is None:
            E('%s: no Flavors' % t)
        for tag in FORBIDDEN:
            if b.find('.//' + tag) is not None:
                E('%s: forbidden tag %s' % (t, tag))
        # caps
        ccap, pcap, hcap = CAPS[era]
        com = ints(b.find('CommerceChanges'))
        if sum(com) > ccap * mult:
            E('%s: flat commerce %d over %d' % (t, sum(com), ccap * mult))
        y = ints(b.find('YieldChanges'))
        if y and y[0]:
            E('%s: food %d' % (t, y[0]))
        if len(y) > 1 and y[1] > pcap * mult:
            E('%s: production %d over %d' % (t, y[1], pcap * mult))
        if len(y) > 2 and y[2]:
            W('%s: flat commerce yield %d' % (t, y[2]))
        hh = int(b.findtext('iHappiness') or 0) + int(b.findtext('iHealth') or 0)
        if hh > hcap * mult:
            E('%s: happiness + health %d over %d' % (t, hh, hcap * mult))
        sp = sum(int(s.findtext('iSpecialistCount')) for s in b.findall('SpecialistCounts/SpecialistCount'))
        if sp > 2 * mult:
            E('%s: %d specialist slots' % (t, sp))
        pm = []
        for tag in PERCENT:
            el = b.find(tag)
            if el is None:
                continue
            vals = ints(el) if len(el) else [int(el.text)]
            pm += [v for v in vals if v]
        if len(pm) > 1:
            E('%s: %d percent modifiers' % (t, len(pm)))
        if pm and max(pm) > (8 if nw else 3):
            E('%s: percent modifier %d' % (t, max(pm)))
        mm = int(b.findtext('iMaintenanceModifier') or 0)
        if mm and mm < (-10 if nw else -5):
            E('%s: maintenance modifier %d' % (t, mm))
        for ps in b.findall('PropertyManipulators/PropertySource'):
            v = int(ps.findtext('iAmountPerTurn'))
            if abs(v) > 35:
                E('%s: property source %d' % (t, v))
        gp = int(b.findtext('iGreatPeopleRateChange') or 0)
        if gp > 3 or (gp and b.findtext('GreatPeopleUnitType') != 'UNIT_MERCHANT'):
            E('%s: great people %d %s' % (t, gp, b.findtext('GreatPeopleUnitType')))
        tr = int(b.findtext('iTradeRoutes') or 0)
        strat = texts.get('TXT_KEY_%s_STRATEGY' % t, '')
        if tr:
            route_bldgs += 1
            if tr > 1:
                E('%s: %d trade routes' % (t, tr))
            if 'trajectory routes' not in strat:
                E('%s: route building without the trajectory-route sentence' % t)
        # requirements earlier
        for r in b.findall('PrereqInCityBuildings/BuildingType'):
            if r.text in tech_of:
                rr = slots[tech_of[r.text]]
                if (rr['cost_col'], rr['x']) > (row['cost_col'], row['x']):
                    E('%s: needs %s of a later technology' % (t, r.text))
            elif not r.text.startswith('BUILDING_HZ_') or r.text.startswith('BUILDING_HZ_CHARTER'):
                W('%s: requirement %s (not BE, not round 3 OH?)' % (t, r.text))
        for g in b.findall('GlobalBuildingExtraCommerces/BuildingExtraCommerce'):
            if sum(ints(g.find('CommerceChanges'))) > 5:      # DECISIONS_R9 12: at most 5 per copy (review r9)
                E('%s: GlobalBuildingExtraCommerces over 5 per copy' % t)
        # texts
        for suf in ('', '_PEDIA', '_STRATEGY'):
            s = texts.get('TXT_KEY_%s%s' % (t, suf))
            if not s:
                E('%s: text %s missing' % (t, suf or 'name'))
                continue
            try:
                s.encode('ascii')
            except UnicodeEncodeError:
                E('%s: non-ASCII text' % t)
        n = len(texts.get('TXT_KEY_%s_PEDIA' % t, '').split())
        if not 60 <= n <= 160:
            E('%s: pedia %d words' % (t, n))
        if not 8 <= len(strat.split()) <= 60:
            W('%s: strategy %d words' % (t, len(strat.split())))
        aid = 'hz_' + t[len('BUILDING_HZ_'):].lower()
        if 'icon' not in art[aid]:
            E('%s: no icon request' % t)
        if nw and 'splash' not in art[aid]:
            E('%s: no splash request' % t)
    if route_bldgs > 8:
        E('%d buildings with a trade route (at most 8)' % route_bldgs)
    if len(texts) != 3 * len(blds):
        E('%d text entries for %d buildings' % (len(texts), len(blds)))

    by = collections.Counter((slots[b.findtext('PrereqTech')]['era'],
                              'NW' if b.findtext('iMaxPlayerInstances') == '1' else 'REG') for b in blds)
    print('counts: ' + ', '.join('%s %s %d' % (e, k, by[(e, k)]) for e in hz_r9.ERAS for k in ('REG', 'NW')))
    print('trade-route buildings: %d' % route_bldgs)
    gold = sum(ints(b.find('CommerceChanges'))[0] if b.find('CommerceChanges') is not None else 0 for b in blds)
    print('flat gold of the whole batch in one city: %d' % gold)
    for m in errors:
        print('ERROR ' + m)
    for m in warns:
        print('WARN  ' + m)
    print('BE CHECK: ERRORS %d, WARNINGS %d' % (len(errors), len(warns)))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
