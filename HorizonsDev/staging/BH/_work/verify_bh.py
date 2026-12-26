# -*- coding: ascii -*-
"""Checker of batch BH "Commons" (round 9): reads the GENERATED files (not the table) and tests the batch's rules.

    python verify_bh.py

Rules (ROUND9_GUIDE 4, 5, 6.5, 7): one building per BH slot of SLOTS_R9.tsv; 5 National Wonders with at least one per
era; both orbital categories exactly; cost = cost table at cost_col (rule_REG / rule_NW); shape (hurry 10000, ratings,
conquest / never-capture, asset, max instances, MovieDefineTag for NW); flat caps per era (NW x2); at most one percent
modifier per building (<= 3, NW <= 8); food <= 15 each and <= 120 in all; per-citizen effects only
iHappinessPercentPerPopulation / iHealthPercentPerPopulation of 2 on exactly two buildings each; nothing forbidden
(free techs, units, golden ages, population, trade routes, work radius, GP); properties |v| <= 35; in-city
requirements resolve (own Types or live); texts present, ASCII, no forbidden characters, pedia length 60-160 words;
art rows: an icon for every building, a splash for every NW. Ends with 'CHECK: n errors'.
"""
import collections, io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BH = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BH))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9  # noqa: E402

ERR = []


def err(m):
    ERR.append(m)
    print('ERROR ' + m)


def strip_ns(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def ival(b, tag, default=0):
    el = b.find(tag)
    return int(el.text) if el is not None and el.text and el.text.strip() else default


def ilist(b, tag):
    el = b.find(tag)
    return [int(c.text) for c in el] if el is not None else []


CAPS = {'Nanotech': (40, 10, 4, 2), 'Transhuman': (60, 15, 5, 2), 'Stellar': (90, 25, 5, 2)}
FORBIDDEN = ['FreeTechs', 'iFreeTechs', 'FreeUnitClass', 'iGoldenAge', 'iGlobalPopulationChange', 'iPopulationChange',
             'iWorkableRadius', 'YieldPerPopChanges', 'CommercePerPopChanges', 'GreatPeopleUnitType',
             'iGreatPeopleRateChange', 'iGreatPeopleRateModifier', 'iTradeRoutes', 'iTradeRouteModifier',
             'VictoryThresholds', 'iPrereqPopulation', 'FreeBonus', 'ExtraFreeBonuses', 'iFreeExperience']
PCT_TAGS = ['CommerceModifiers', 'YieldModifiers', 'iMilitaryProductionModifier', 'iSpaceProductionModifier',
            'iGreatPeopleRateModifier']


def main():
    slots = hz_r9.load_slots()
    costs = hz_r9.load_cost_levels()
    mine = hz_r9.slots_of('BH', slots)
    bx = os.path.join(BH, 'Modules', 'Horizons', 'Horizons_BH_CIV4BuildingInfos.xml')
    tx = os.path.join(BH, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BH_CIV4GameText.xml')
    raw = io.open(bx, encoding='utf-8').read()
    for i, ch in enumerate(raw):
        if ord(ch) > 127:
            err('non-ASCII in building XML at %d' % i)
            break
    root = strip_ns(ET.fromstring(raw.encode('utf-8')))
    blds = root.findall('.//BuildingInfo')
    texts = {}
    troot = strip_ns(ET.parse(tx).getroot())
    for t in troot.findall('TEXT'):
        texts[t.find('Tag').text] = t.find('English').text or ''
    types = [b.find('Type').text for b in blds]
    if len(types) != len(set(types)):
        err('duplicate Types')
    names = set(l.split('\t')[1] for l in io.open(hz_r9.NAMES, encoding='utf-8') if '\t' in l)

    per_tech = collections.Counter()
    nw_era = collections.Counter()
    food_total = 0
    happy_pct, health_pct = [], []
    for b in blds:
        t = b.find('Type').text
        tech = b.find('PrereqTech').text
        per_tech[tech] += 1
        if tech not in slots:
            err('%s: technology %s has no slot row' % (t, tech))
            continue
        era = slots[tech]['era']
        nw = b.find('iMaxPlayerInstances') is not None
        kind = 'NW' if nw else 'REG'
        mult = 2 if nw else 1
        if nw:
            nw_era[era] += 1
        if not t.startswith('BUILDING_HZ_'):
            err('%s: Type prefix' % t)
        cats = [c.text for c in b.findall('MapCategoryTypes/MapCategoryType')]
        if sorted(cats) != ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']:
            err('%s: categories %s' % (t, cats))
        want = costs[slots[tech]['cost_col']][kind]
        if ival(b, 'iCost') != want:
            err('%s: cost %d, table says %d' % (t, ival(b, 'iCost'), want))
        if ival(b, 'iHurryCostModifier') != 10000:
            err('%s: hurry' % t)
        rat = tuple(ival(b, 'iCost%sModifier' % m) for m in ('Size', 'Count', 'Materials', 'Complexity'))
        if nw:
            if rat[1] != 0 or rat[2] != 0 or ival(b, 'bNeverCapture') != 1 or ival(b, 'iMaxPlayerInstances') != 1:
                err('%s: National Wonder shape %s' % (t, rat))
            if b.find('MovieDefineTag') is None:
                err('%s: no MovieDefineTag' % t)
        else:
            if rat != (1, 1, 1, 1) or ival(b, 'iConquestProb') != 66:
                err('%s: ordinary shape %s' % (t, rat))
        if b.find('Flavors/Flavor') is None or b.find('Advisor') is None or b.find('Strategy') is None:
            err('%s: Flavors / Advisor / Strategy missing' % t)
        # caps
        ccap, pcap, hcap, scap = CAPS[era]
        com = ilist(b, 'CommerceChanges')
        yl = ilist(b, 'YieldChanges') + [0, 0, 0]
        hh = ival(b, 'iHappiness') + ival(b, 'iHealth')
        spec = sum(int(s.find('iSpecialistCount').text) for s in b.findall('SpecialistCounts/SpecialistCount'))
        if sum(com) > ccap * mult:
            err('%s: commerce %d > %d' % (t, sum(com), ccap * mult))
        if yl[1] > pcap * mult:
            err('%s: production %d' % (t, yl[1]))
        if hh > hcap * mult:
            err('%s: happiness + health %d > %d' % (t, hh, hcap * mult))
        if spec > scap * mult:
            err('%s: %d specialist slots' % (t, spec))
        if yl[0] > 15:
            err('%s: food %d > 15' % (t, yl[0]))
        food_total += yl[0]
        if yl[2]:
            err('%s: commerce yield' % t)
        if ival(b, 'iHappinessPercentPerPopulation'):
            happy_pct.append((t, ival(b, 'iHappinessPercentPerPopulation')))
        if ival(b, 'iHealthPercentPerPopulation'):
            health_pct.append((t, ival(b, 'iHealthPercentPerPopulation')))
        pct = []
        for tag in PCT_TAGS:
            el = b.find(tag)
            if el is None:
                continue
            vals = [int(c.text) for c in el] if len(el) else [int(el.text)]
            pct += [v for v in vals if v]
        if len(pct) > 1 or any(v > (8 if nw else 3) or v < 0 for v in pct):
            err('%s: percent modifiers %s' % (t, pct))
        mm = ival(b, 'iMaintenanceModifier')
        if mm and mm < -15:
            err('%s: maintenance %d' % (t, mm))
        for tag in FORBIDDEN:
            if b.find(tag) is not None and tag != 'iGreatPeopleRateModifier':
                err('%s: forbidden tag %s' % (t, tag))
        for ps in b.findall('PropertyManipulators/PropertySource'):
            v = int(ps.find('iAmountPerTurn').text)
            if abs(v) > 35 or abs(v) < 5:
                err('%s: property %s %d outside 5-35' % (t, ps.find('PropertyType').text, v))
        for r in b.findall('PrereqInCityBuildings/BuildingType'):
            if r.text not in types and r.text not in names:
                err('%s: needs unknown %s' % (t, r.text))
            if r.text in types:
                rb = blds[types.index(r.text)]
                if slots[rb.find('PrereqTech').text]['x'] > slots[tech]['x']:
                    err('%s: needs %s of a later technology' % (t, r.text))
        # texts
        for suf in ('', '_PEDIA', '_STRATEGY'):
            k = 'TXT_KEY_%s%s' % (t, suf)
            v = texts.get(k)
            if not v:
                err('%s: text %s missing' % (t, k))
                continue
            if re.search(r'[^\x20-\x7e]|[%<>&]', v):
                err('%s: forbidden character in %s' % (t, k))
            if suf == '_PEDIA' and not 60 <= len(v.split()) <= 160:
                err('%s: pedia %d words' % (t, len(v.split())))
            if suf == '_STRATEGY' and len(v.split()) > 45:
                err('%s: strategy %d words' % (t, len(v.split())))
    # slots
    for tech, n in mine.items():
        if per_tech[tech] != n:
            err('slot %s: %d buildings for %d slots' % (tech, per_tech[tech], n))
    for tech in per_tech:
        if tech not in mine:
            err('building on %s, which holds no BH slot (slot move not listed?)' % tech)
    if sum(nw_era.values()) != 5 or any(nw_era[e] < 1 for e in hz_r9.ERAS):
        err('National Wonders per era %s' % dict(nw_era))
    if food_total > 120:
        err('food %d > 120' % food_total)
    if len(happy_pct) != 2 or len(health_pct) != 2 or any(v != 2 for _, v in happy_pct + health_pct):
        err('per-citizen effects: happiness %s, health %s' % (happy_pct, health_pct))
    # art
    art = [l.rstrip('\n').split('\t') for l in io.open(os.path.join(BH, 'art_BH.tsv'), encoding='ascii')]
    if art[0] != ['id', 'kind', 'subject', 'brief']:
        err('art header')
    rows = set((r[0], r[1]) for r in art[1:])
    for b in blds:
        i = 'hz_' + b.find('Type').text[len('BUILDING_HZ_'):].lower()
        if (i, 'icon') not in rows:
            err('art: no icon for %s' % i)
        if b.find('iMaxPlayerInstances') is not None and (i, 'splash') not in rows:
            err('art: no splash for %s' % i)
    print('%d buildings (%d NW: %s), %d slots, food %d, per-citizen happiness %d / health %d' % (
        len(blds), sum(nw_era.values()), dict(nw_era), sum(mine.values()), food_total, len(happy_pct), len(health_pct)))
    print('CHECK: %d errors' % len(ERR))
    return 1 if ERR else 0


if __name__ == '__main__':
    sys.exit(main())
