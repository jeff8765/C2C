# -*- coding: ascii -*-
"""Batch BY's own rules (ROUND9_GUIDE 5 and 6.9), checked on the GENERATED files (real XML parser), not on the table.

    python verify_by.py          -> prints every finding, last line "verify_by: N problems"
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BY = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BY))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9  # noqa: E402

BFILE = os.path.join(BY, 'Modules', 'Horizons', 'Horizons_BY_CIV4BuildingInfos.xml')
TFILE = os.path.join(BY, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BY_CIV4GameText.xml')
AFILE = os.path.join(BY, 'art_BY.tsv')
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'

# guide 5: a World Wonder may reach four times the flat caps of one ordinary Transhuman building
CAP_COMMERCE, CAP_PROD, CAP_HAPHEA, CAP_SPEC = 4 * 60, 4 * 15, 4 * 5, 4 * 2
CAP_CITY_PCT, CAP_EMPIRE_PCT, CAP_PROP = 15, 3, 35
TARGET = 18
ORBITAL = {'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM'}
PCT_TAGS = ['CommerceModifiers', 'YieldModifiers', 'iMilitaryProductionModifier', 'iGreatPeopleRateModifier',
            'iSpaceProductionModifier', 'iTradeRouteModifier', 'BuildingProductionModifiers']
GLOBAL_PCT_TAGS = ['GlobalCommerceModifiers', 'GlobalYieldModifiers', 'GlobalBuildingProductionModifiers']
FORBIDDEN = ['YieldPerPopChanges', 'iHappinessPercentPerPopulation', 'iHealthPercentPerPopulation', 'iFreeTechs',
             'FreeUnits', 'iGoldenAge', 'iGlobalPopulationChange', 'iWorkableRadius', 'iPopulationChange',
             'FreeBuilding', 'iPrereqPopulation', 'VictoryThresholds', 'iGlobalTradeRoutes']

problems = []


def bad(msg):
    problems.append(msg)
    print('PROBLEM ' + msg)


def strip(tag):
    return tag.split('}')[-1]


def kids(e, name):
    return [c for c in e if strip(c.tag) == name]


def val(e, name, default=None):
    k = kids(e, name)
    return k[0].text.strip() if k and k[0].text else default


def ints(e, name):
    k = kids(e, name)
    return [int(c.text) for c in k[0]] if k else []


def main():
    depth = hz_r9.load_depth()
    costs = hz_r9.load_cost_levels()
    orb = {r['type']: r for r in hz_r9.read_tsv(hz_r9.ORB_NOW)}
    root = ET.parse(BFILE).getroot()
    infos = [b for b in root.iter() if strip(b.tag) == 'BuildingInfo']
    texts = {}
    troot = ET.parse(TFILE).getroot()
    for t in troot.iter():
        if strip(t.tag) == 'TEXT':
            k = [c for c in t if strip(c.tag) == 'Tag'][0].text
            v = [c for c in t if strip(c.tag) == 'English'][0].text or ''
            texts[k] = v
    art = [ln.split('\t') for ln in io.open(AFILE, encoding='ascii').read().splitlines()[1:] if ln.strip()]
    art_have = set((a[0], a[1]) for a in art)

    if len(infos) != TARGET:
        bad('count %d, target %d' % (len(infos), TARGET))
    techs_used, cpp_n, cols = {}, 0, {}
    for b in infos:
        t = val(b, 'Type')
        key = t.replace('BUILDING_', '')
        tech = val(b, 'PrereqTech')
        d = depth.get(tech)
        if not d or d['era'] != 'Transhuman':
            bad('%s: technology %s is not a Transhuman technology' % (t, tech))
            continue
        if tech in techs_used:
            bad('%s: second wonder on %s (also %s)' % (t, tech, techs_used[tech]))
        techs_used[tech] = t
        cols[int(d['x'])] = cols.get(int(d['x']), 0) + 1
        cats = set(c.text for c in kids(b, 'MapCategoryTypes')[0])
        if not cats or not cats <= ORBITAL:
            bad('%s: categories %s' % (t, sorted(cats)))
        if val(b, 'iMaxGlobalInstances') != '1' or val(b, 'iConquestProb') != '100' or val(b, 'iAsset') != '20':
            bad('%s: World Wonder shape (iMaxGlobalInstances 1, iConquestProb 100, iAsset 20)' % t)
        if val(b, 'iHurryCostModifier') != '10000':
            bad('%s: iHurryCostModifier' % t)
        if not val(b, 'MovieDefineTag'):
            bad('%s: no MovieDefineTag' % t)
        rule = costs[int(d['cost_col'])]['WW']
        c = int(val(b, 'iCost'))
        if c != rule and not (rule < c <= rule * 1.5 and c % 100 == 55):
            bad('%s: cost %d, rule_WW %d (megastructure: up to x1.5, ending in 55)' % (t, c, rule))
        # effects
        com = ints(b, 'CommerceChanges')
        if sum(com) > CAP_COMMERCE:
            bad('%s: flat commerce %d > %d' % (t, sum(com), CAP_COMMERCE))
        y = ints(b, 'YieldChanges')
        if y and y[0]:
            bad('%s: gives food' % t)
        if len(y) > 1 and y[1] > CAP_PROD:
            bad('%s: production %d > %d' % (t, y[1], CAP_PROD))
        hh = int(val(b, 'iHappiness', 0)) + int(val(b, 'iHealth', 0))
        if hh > CAP_HAPHEA:
            bad('%s: happiness + health %d > %d' % (t, hh, CAP_HAPHEA))
        if int(val(b, 'iGlobalHappiness', 0)) or int(val(b, 'iGlobalHealth', 0)):
            bad('%s: global happiness / health (keep wonders local)' % t)
        spec = sum(int(val(s, 'iSpecialistCount')) for k in kids(b, 'SpecialistCounts') for s in k)
        if spec > CAP_SPEC:
            bad('%s: specialist slots %d > %d' % (t, spec, CAP_SPEC))
        if int(val(b, 'iTradeRoutes', 0)) > 1:
            bad('%s: more than +1 trade route' % t)
        if int(val(b, 'iGreatPeopleRateChange', 0)) > 3:
            bad('%s: great people points > 3' % t)
        npct = 0
        for tag in PCT_TAGS:
            for e in kids(b, tag):
                vals = [int(x.text) for x in e.iter() if x.text and re.match(r'^-?\d+$', x.text.strip())] \
                    if len(e) else [int(e.text)]
                for v in vals:
                    if v:
                        npct += 1
                        if v > CAP_CITY_PCT:
                            bad('%s: %s %d > %d' % (t, tag, v, CAP_CITY_PCT))
        for tag in GLOBAL_PCT_TAGS:
            for e in kids(b, tag):
                for x in e.iter():
                    if x.text and re.match(r'^-?\d+$', x.text.strip()) and int(x.text):
                        npct += 1
                        if int(x.text) > CAP_EMPIRE_PCT:
                            bad('%s: %s %s > %d' % (t, tag, x.text, CAP_EMPIRE_PCT))
        if npct > 1:
            bad('%s: %d percent modifiers (at most one)' % (t, npct))
        if int(val(b, 'iMaintenanceModifier', 0)) < -15:
            bad('%s: iMaintenanceModifier below -15' % t)
        for tag in FORBIDDEN:
            if kids(b, tag):
                bad('%s: forbidden tag %s' % (t, tag))
        cpp = ints(b, 'CommercePerPopChanges')
        if cpp:
            cpp_n += 1
            if len([v for v in cpp if v]) != 1 or max(cpp) > 50:
                bad('%s: per-citizen commerce must be ONE kind of at most 50 hundredths: %s' % (t, cpp))
        for pm in kids(b, 'PropertyManipulators'):
            for ps in pm:
                a = int(val(ps, 'iAmountPerTurn'))
                if abs(a) > CAP_PROP:
                    bad('%s: property source %d beyond +-%d' % (t, a, CAP_PROP))
        # gates
        for e in kids(b, 'PrereqInCityBuildings'):
            for x in e:
                r = orb.get(x.text)
                if not r:
                    bad('%s: needs %s, which is not a live orbital building' % (t, x.text))
                    continue
                rc = set('MAPCATEGORY_' + c for c in r['categories'].split(','))
                if not cats <= rc:
                    bad('%s: needs %s, which cannot stand in %s' % (t, x.text, sorted(cats - rc)))
                rx = int(r['x'] or 0)
                if rx > int(d['x']):
                    bad('%s: needs %s from a later column (%s > %s)' % (t, x.text, rx, d['x']))
        for e in kids(b, 'ConstructCondition'):
            g = [x for x in e.iter() if strip(x.tag) == 'Greater']
            if not g or val(g[0], 'AttributeType') != 'ATTRIBUTE_POPULATION':
                bad('%s: ConstructCondition is not the one-time population form' % t)
        # texts
        for suffix in ('', '_PEDIA', '_STRATEGY'):
            k = 'TXT_KEY_' + t + suffix
            if k not in texts:
                bad('%s: missing text %s' % (t, k))
        pw = len(texts.get('TXT_KEY_' + t + '_PEDIA', '').split())
        if not 90 <= pw <= 160:
            bad('%s: pedia %d words (90-160)' % (t, pw))
        st = texts.get('TXT_KEY_' + t + '_STRATEGY', '')
        if len(re.findall(r'[.!?](\s|$)', st)) > 2:
            bad('%s: strategy longer than two sentences' % t)
        for k in ('icon', 'splash'):
            if (key.lower(), k) not in art_have:
                bad('%s: no %s request' % (t, k))
    if cpp_n > 2:
        bad('%d wonders carry per-citizen commerce (at most 2)' % cpp_n)
    allt = ''.join(texts.values())
    if any(ord(ch) > 126 for ch in allt) or re.search(r'[%<>&]', allt):
        bad('non-ASCII or forbidden character in texts')
    xs = sorted(int(depth[x]['x']) for x in depth if depth[x]['era'] == 'Transhuman')
    empty = [x for x in sorted(set(xs)) if x not in cols]
    print('columns used: %s; empty Transhuman columns: %s' % (
        ' '.join('%d:%d' % kv for kv in sorted(cols.items())), ' '.join(map(str, empty)) or '-'))
    print('verify_by: %d wonders, %d problems' % (len(infos), len(problems)))


if __name__ == '__main__':
    main()
