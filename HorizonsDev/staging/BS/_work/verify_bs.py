# -*- coding: ascii -*-
"""Checker for batch BS (round 9 "Instruments"): the batch's own rules from ROUND9_GUIDE 4, 5, 6.1 and 7, read
from the GENERATED files (not from the generator's table).

    python verify_bs.py            prints every problem, then 'BS CHECK: n problems'
"""
import csv, io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BS = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BS))
R9 = os.path.join(HZ, 'content', 'r9')
BLD = os.path.join(BS, 'Modules', 'Horizons', 'Horizons_BS_CIV4BuildingInfos.xml')
TXT = os.path.join(BS, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BS_CIV4GameText.xml')
ART = os.path.join(BS, 'art_BS.tsv')

sys.path.insert(0, HERE)
import gen_bs  # noqa: E402   (only for the 'moved' and 'real' markers, which the XML cannot carry)

PROBLEMS = []


def bad(msg):
    PROBLEMS.append(msg)


def read_tsv(path):
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


SLOTS = dict((r['type'], r) for r in read_tsv(os.path.join(R9, 'SLOTS_R9.tsv')))
RULE = {}
for r in read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')):
    if (r.get('cost_col') or '').strip() and (r.get('rule_REG') or '').strip():
        RULE.setdefault(int(r['cost_col']), {'REG': int(r['rule_REG']), 'NW': int(r['rule_NW'])})
ORB_NOW = read_tsv(os.path.join(R9, 'orbital_buildings_now_r9.tsv'))
LIVE_X = dict((r['type'], int(r['x'])) for r in ORB_NOW if r.get('x'))

CAP_COMMERCE = {'Nanotech': 40, 'Transhuman': 60, 'Stellar': 90}
CAP_PROD = {'Nanotech': 10, 'Transhuman': 15, 'Stellar': 25}
CAP_HH = {'Nanotech': 4, 'Transhuman': 5, 'Stellar': 5}
CAP_MAINT = {'Nanotech': -5, 'Transhuman': -10, 'Stellar': -15}
FORBIDDEN = ['YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
             'iHealthPercentPerPopulation', 'FreeTechs', 'iFreeTechs', 'FreeUnits', 'iGoldenAge', 'iGlobalPopulationChange',
             'iPopulationChange', 'iWorkableRadius', 'iTradeRoutes', 'VictoryThresholds', 'iPrereqPopulation',
             'FreeSpecialistCounts', 'iFoodKept', 'GlobalYieldModifiers', 'GlobalCommerceModifiers']
PERCENT_TAGS = ['CommerceModifiers', 'YieldModifiers', 'iGreatPeopleRateModifier', 'iMilitaryProductionModifier',
                'iSpaceProductionModifier', 'iTradeRouteModifier', 'iExperience']


def strip_ns(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def ints(el, child):
    return [int(x.text) for x in el.findall(child)] if el is not None else []


def val(b, tag, default=0):
    el = b.find(tag)
    return int(el.text) if el is not None else default


def main():
    raw = io.open(BLD, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        bad('building file is not ASCII')
    root = strip_ns(ET.fromstring(raw))
    blds = root.findall('./BuildingInfos/BuildingInfo')
    spec = dict(('BUILDING_' + e['key'], e) for e in gen_bs.SPEC)
    types = [b.findtext('Type') for b in blds]
    if len(blds) != 33:
        bad('%d buildings, 33 slots' % len(blds))
    if len(set(types)) != len(types):
        bad('duplicate Types')
    era_of = {}
    tech_of = {}
    nw_eras = []
    gp_count = 0
    other_use = 0
    moves = []
    used_slots = {}
    for b in blds:
        t = b.findtext('Type')
        e = spec.get(t)
        if not t.startswith('BUILDING_HZ_'):
            bad('%s: Type not BUILDING_HZ_' % t)
        tech = b.findtext('PrereqTech')
        row = SLOTS.get(tech)
        if row is None:
            bad('%s: technology %s not in SLOTS_R9.tsv' % (t, tech))
            continue
        era = row['era']
        era_of[t] = era
        tech_of[t] = tech
        slot_tech = (e or {}).get('moved') or tech
        srow = SLOTS.get(slot_tech)
        if 'BS' not in (srow or {}).get('slots', '').split():
            bad('%s: %s holds no BS slot' % (t, slot_tech))
        used_slots[slot_tech] = used_slots.get(slot_tech, 0) + 1
        if slot_tech != tech:
            moves.append((t, slot_tech, tech))
            if srow['era'] != era or abs(int(srow['cost_col']) - int(row['cost_col'])) > 3:
                bad('%s: slot move %s -> %s leaves the era or more than three cost columns' % (t, slot_tech, tech))
        nw = b.find('iMaxPlayerInstances') is not None
        kind = 'NW' if nw else 'REG'
        if e and e['kind'] != kind:
            bad('%s: kind %s in the table, %s in the XML' % (t, e['kind'], kind))
        if nw:
            nw_eras.append(era)
        mult = 2 if nw else 1
        # shape
        cats = [c.text for c in b.findall('./MapCategoryTypes/MapCategoryType')]
        if sorted(cats) != ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']:
            bad('%s: map categories %s' % (t, cats))
        if val(b, 'iCost') != RULE[int(row['cost_col'])][kind]:
            bad('%s: iCost %d, cost table %d' % (t, val(b, 'iCost'), RULE[int(row['cost_col'])][kind]))
        if val(b, 'iHurryCostModifier') != 10000:
            bad('%s: iHurryCostModifier' % t)
        ratings = tuple(val(b, x, None) for x in ('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                                                    'iCostComplexityModifier'))
        if nw:
            if val(b, 'iMaxPlayerInstances') != 1 or val(b, 'bNeverCapture') != 1 or ratings[1] != 0 or ratings[2] != 0:
                bad('%s: National Wonder shape' % t)
            if not b.findtext('MovieDefineTag'):
                bad('%s: National Wonder without MovieDefineTag' % t)
        else:
            if ratings != (1, 1, 1, 1) or val(b, 'iConquestProb') != 66:
                bad('%s: ordinary shape %s / conquest %d' % (t, ratings, val(b, 'iConquestProb')))
        for tag in ('Strategy', 'Advisor', 'Flavors', 'ArtDefineTag', 'Civilopedia', 'Description'):
            if b.find(tag) is None:
                bad('%s: no %s' % (t, tag))
        for tag in FORBIDDEN:
            if b.find(tag) is not None:
                bad('%s: forbidden tag %s' % (t, tag))
        # numbers
        com = ints(b.find('CommerceChanges'), 'iCommerce')
        yc = ints(b.find('YieldChanges'), 'iYield')
        if sum(com) > CAP_COMMERCE[era] * mult or min(com + [0]) < 0:
            bad('%s: commerce %s over %d' % (t, com, CAP_COMMERCE[era] * mult))
        if yc and yc[0] != 0:
            bad('%s: food' % t)
        if len(yc) > 1 and yc[1] > CAP_PROD[era] * mult:
            bad('%s: production %d' % (t, yc[1]))
        if len(yc) > 2 and yc[2]:
            bad('%s: commerce yield' % t)
        hh = val(b, 'iHappiness') + val(b, 'iHealth')
        if hh > CAP_HH[era] * mult or val(b, 'iHappiness') < 0 or val(b, 'iHealth') < 0:
            bad('%s: happiness + health %d' % (t, hh))
        spc = sum(int(x.text) for x in b.findall('./SpecialistCounts/SpecialistCount/iSpecialistCount'))
        if spc > 2 * mult:
            bad('%s: %d specialist slots' % (t, spc))
        pcount = 0
        for tag in PERCENT_TAGS:
            el = b.find(tag)
            if el is None:
                continue
            vals = [int(x.text) for x in el] if len(el) else [int(el.text)]
            for v in vals:
                if v:
                    pcount += 1
                    if v > (8 if nw else 3) or v < 0:
                        bad('%s: percent modifier %s %d' % (t, tag, v))
        if pcount > 1:
            bad('%s: %d percent modifiers' % (t, pcount))
        m = val(b, 'iMaintenanceModifier')
        if m and (m > 0 or m < CAP_MAINT[era]):
            bad('%s: maintenance modifier %d' % (t, m))
        for ps in b.findall('./PropertyManipulators/PropertySource'):
            amt = int(ps.findtext('iAmountPerTurn'))
            if not (1 <= abs(amt) <= 35):
                bad('%s: property %s %d' % (t, ps.findtext('PropertyType'), amt))
        gpr = val(b, 'iGreatPeopleRateChange')
        if gpr:
            gp_count += 1
            if gpr > 3:
                bad('%s: %d great-people points' % (t, gpr))
        if com and any(com[i] for i in range(len(com)) if i != 1) or spc or gpr or hh or \
                b.find('PropertyManipulators') is not None or (len(yc) > 1 and yc[1]):
            other_use += 1
        if not com or len(com) < 2 or com[1] <= 0:
            bad('%s: no research (main output)' % t)
        def gx_of(gt):
            if gt in spec:
                return int(SLOTS[spec[gt]['tech']]['x'])
            if gt in LIVE_X:
                return LIVE_X[gt]
            bad('%s: prerequisite %s unknown' % (t, gt))
            return None
        for g in b.findall('./PrereqInCityBuildings/BuildingType'):
            gx = gx_of(g.text)
            if gx is not None and gx > int(row['x']):
                bad('%s: prerequisite %s comes at x%d, after x%s' % (t, g.text, gx, row['x']))
        ors = [gx_of(g.text) for g in b.findall('./PrereqOrBuildings/BuildingType')]
        ors = [x for x in ors if x is not None]
        if ors and min(ors) > int(row['x']):
            bad('%s: no alternative of PrereqOrBuildings is reachable by x%s' % (t, row['x']))
    # quotas
    bs_slots = [k for k, r in SLOTS.items() if 'BS' in r.get('slots', '').split()]
    for k in bs_slots:
        if used_slots.get(k, 0) != 1:
            bad('slot %s filled %d times' % (k, used_slots.get(k, 0)))
    if len(bs_slots) != 33:
        bad('SLOTS_R9 lists %d BS slots' % len(bs_slots))
    if len(moves) > 6:
        bad('%d slot moves' % len(moves))
    if len(nw_eras) != 5 or set(nw_eras) != {'Nanotech', 'Transhuman', 'Stellar'}:
        bad('National Wonders: %s' % nw_eras)
    if gp_count > 6:
        bad('%d buildings with great-people points' % gp_count)
    if other_use * 3 < len(blds):
        bad('only %d buildings do something besides research' % other_use)
    # texts
    raw = io.open(TXT, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        bad('text file is not ASCII')
    troot = strip_ns(ET.fromstring(raw))
    texts = dict((x.findtext('Tag'), x.findtext('English')) for x in troot.findall('TEXT'))
    names = []
    for t in types:
        for suf in ('', '_PEDIA', '_STRATEGY'):
            k = 'TXT_KEY_' + t + suf
            s = texts.get(k)
            if not s:
                bad('missing text %s' % k)
                continue
            if re.search(r'[%<>&]', s) or '--' in s:
                bad('%s: forbidden character' % k)
        names.append((texts.get('TXT_KEY_' + t) or '').lower())
        p = texts.get('TXT_KEY_' + t + '_PEDIA') or ''
        n = len(p.split())
        lo, hi = (90, 160) if spec[t]['real'] else (60, 110)
        if not lo <= n <= hi:
            bad('%s: pedia %d words (%d-%d)' % (t, n, lo, hi))
        st = texts.get('TXT_KEY_' + t + '_STRATEGY') or ''
        if len(re.findall(r'[.!?](\s|$)', st)) > 2:
            bad('%s: strategy longer than two sentences' % t)
        if re.search(r'\d', st):
            bad('%s: strategy quotes a number' % t)
    if len(set(names)) != len(names):
        bad('duplicate display names')
    if len(texts) != 3 * len(types):
        bad('%d texts for %d buildings' % (len(texts), len(types)))
    # art
    art = read_tsv(ART)
    have = set((r['id'], r['kind']) for r in art)
    for b in blds:
        t = b.findtext('Type')
        i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
        if (i, 'icon') not in have:
            bad('%s: no icon request' % t)
        if b.find('iMaxPlayerInstances') is not None and (i, 'splash') not in have:
            bad('%s: no splash request' % t)
    for r in art:
        if len(r['brief'].split()) < 12:
            bad('art %s %s: brief too short' % (r['id'], r['kind']))

    by = {}
    for t in types:
        by.setdefault((era_of.get(t), 'NW' if spec[t]['kind'] == 'NW' else 'REG'), []).append(t)
    for p in PROBLEMS:
        print('PROBLEM ' + p)
    print('counts: ' + ', '.join('%s %s %d' % (k[0], k[1], len(v)) for k, v in sorted(by.items())))
    print('slot moves: %s' % (', '.join('%s %s -> %s' % m for m in moves) or 'none'))
    print('great-people buildings %d, buildings with a second use %d of %d' % (gp_count, other_use, len(blds)))
    print('BS CHECK: %d problems' % len(PROBLEMS))
    return 1 if PROBLEMS else 0


if __name__ == '__main__':
    sys.exit(main())
