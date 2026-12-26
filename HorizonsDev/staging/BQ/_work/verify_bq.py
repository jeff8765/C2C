# -*- coding: ascii -*-
"""Checker for batch BQ ("Wonders III", round 9): the batch's own rules (ROUND9_GUIDE 5 and 6.9), read from the
GENERATED files (not from the table), plus a few cross-checks against the table.

    python verify_bq.py            prints every finding and a last line "BQ CHECK: <n> errors, <m> warnings"
"""
import csv, io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BQ = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BQ))
R9 = os.path.join(HZ, 'content', 'r9')
sys.path.insert(0, HERE)
import gen_bq as G  # noqa: E402

ERR, WARN = [], []


def err(m):
    ERR.append(m)
    print('ERROR  ' + m)


def warn(m):
    WARN.append(m)
    print('WARN   ' + m)


def strip_ns(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def read_tsv(path):
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def ints(el, tag):
    x = el.find(tag)
    return [int(c.text) for c in x] if x is not None else []


def ival(el, tag):
    x = el.find(tag)
    return int(x.text) if x is not None else 0


def main():
    bx = os.path.join(BQ, 'Modules', 'Horizons', 'Horizons_BQ_CIV4BuildingInfos.xml')
    tx = os.path.join(BQ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BQ_CIV4GameText.xml')
    root = strip_ns(ET.parse(bx).getroot())
    troot = strip_ns(ET.parse(tx).getroot())
    texts = dict((t.find('Tag').text, t.find('English').text or '') for t in troot.iter('TEXT'))
    depth = dict((r['type'], r) for r in read_tsv(os.path.join(R9, 'TECH_DEPTH_R9.tsv')))
    live = {}
    for r in read_tsv(os.path.join(R9, 'names_existing_r9.tsv')):
        pass
    with io.open(os.path.join(R9, 'names_existing_r9.tsv'), encoding='utf-8-sig') as f:
        head = f.readline().rstrip('\n').split('\t')
        for ln in f:
            p = ln.rstrip('\n').split('\t')
            d = dict(zip(head, p))
            live[d.get('type', p[1] if len(p) > 1 else '')] = d
    spec = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
    blds = list(root.iter('BuildingInfo'))
    if len(blds) != 21:
        warn('%d wonders; target 21' % len(blds))
    techs, n_pp, n_build = {}, [], 0
    for b in blds:
        t = b.find('Type').text
        e = spec.get(t)
        if e is None:
            err('%s not in the table' % t)
            continue
        n_build += e['kind'] == 'build'
        if t in live:
            err('%s already exists in the game (%s)' % (t, live[t].get('source', '?')))
        tech = b.find('PrereqTech').text
        techs.setdefault(tech, []).append(t)
        d = depth.get(tech)
        if not d or d['era'] != 'Stellar':
            err('%s: %s is not a Stellar technology of TECH_DEPTH_R9' % (t, tech))
            continue
        if int(d['orb_wonders'] or 0) > 0:
            warn('%s: %s already has %s orbital wonder(s)' % (t, tech, d['orb_wonders']))
        # shape
        for tag, want in (('iMaxGlobalInstances', 1), ('iConquestProb', 100), ('iAsset', 20),
                          ('iHurryCostModifier', 10000)):
            if ival(b, tag) != want:
                err('%s: <%s> %s, want %s' % (t, tag, ival(b, tag), want))
        for tag in ('Strategy', 'Advisor', 'Flavors', 'MovieDefineTag', 'ArtDefineTag', 'ConstructSound'):
            if b.find(tag) is None:
                err('%s: no <%s>' % (t, tag))
        if b.find('iPrereqPopulation') is not None:
            err('%s: iPrereqPopulation (use the one-time ConstructCondition)' % t)
        # cost
        rule = G.COST_RULE[int(d['cost_col'])]
        cost = ival(b, 'iCost')
        if cost != rule:
            if not (rule < cost <= rule * 1.5 and cost % 100 == 55 and e['mega']):
                err('%s: iCost %d, rule_WW %d at cost_col %s' % (t, cost, rule, d['cost_col']))
        # map
        cats = [c.text for c in b.find('MapCategoryTypes')]
        gated = b.find('PrereqOrTerrain') is not None or b.find('PrereqOrFeature') is not None
        if sorted(cats) != sorted(G.ORBITAL):
            if len(cats) != 1 or cats[0] not in G.ORBITAL:
                err('%s: categories %s' % (t, cats))
            elif not gated:
                err('%s: %s alone without a terrain or feature gate' % (t, cats[0]))
        # effects: caps Stellar x4
        com = [max(0, v) for v in ints(b, 'CommerceChanges')] + [max(0, v) for v in ints(b, 'YieldChanges')[2:3]]
        if sum(com) > 360:
            err('%s: flat commerce %d over 360' % (t, sum(com)))
        y = ints(b, 'YieldChanges') + [0, 0, 0]
        if y[1] > 100:
            err('%s: flat production %d over 100' % (t, y[1]))
        if y[0] or any(b.find(x) is not None for x in ('YieldPerPopChanges', 'iFoodKept', 'TerrainYieldChanges')):
            err('%s: food or yields per citizen' % t)
        hh = sum(max(0, ival(b, x)) for x in ('iHappiness', 'iHealth', 'iGlobalHappiness', 'iGlobalHealth',
                                              'iAreaHappiness', 'iAreaHealth'))
        if hh > 20:
            err('%s: happiness + health %d over 20' % (t, hh))
        sp = b.find('SpecialistCounts')
        nsp = sum(int(s.find('iSpecialistCount').text) for s in sp) if sp is not None else 0
        if nsp > 8:
            err('%s: %d specialist slots over 8' % (t, nsp))
        for tag in ('CommerceModifiers', 'YieldModifiers'):
            for v in ints(b, tag):
                if v > 15:
                    err('%s: %s %d over 15' % (t, tag, v))
        for tag in ('GlobalCommerceModifiers', 'GlobalYieldModifiers'):
            for v in ints(b, tag):
                if v > 3:
                    err('%s: %s %d over 3' % (t, tag, v))
        if ival(b, 'iMaintenanceModifier') < -15:
            err('%s: iMaintenanceModifier below -15' % t)
        if ival(b, 'iTradeRoutes') > 1 or b.find('iGlobalTradeRoutes') is not None:
            err('%s: trade routes over +1' % t)
        cpp = ints(b, 'CommercePerPopChanges')
        if cpp:
            n_pp.append(t)
            if len([v for v in cpp if v]) != 1 or max(cpp) > 50:
                err('%s: per-citizen commerce %s (one of at most 50)' % (t, cpp))
        if b.find('iHappinessPercentPerPopulation') is not None or b.find('iHealthPercentPerPopulation') is not None:
            err('%s: per-citizen happiness / health' % t)
        for x in ('iGlobalPopulationChange', 'iPopulationChange', 'FreeTechs', 'iFreeTechs', 'bGoldenAge',
                  'iGoldenAgeModifier', 'FreeUnits', 'iWorkableRadius', 'VictoryThresholds', 'PropertySpawnUnit'):
            if b.find(x) is not None:
                err('%s: forbidden <%s>' % (t, x))
        pm = b.find('PropertyManipulators')
        if pm is not None:
            for s in pm:
                if abs(int(s.find('iAmountPerTurn').text)) > 140:
                    warn('%s: property source %s over 140' % (t, s.find('iAmountPerTurn').text))
        if ival(b, 'iGreatPeopleRateChange') > 3:
            err('%s: great-people points over 3' % t)
        # references to other Types
        for el in b.iter():
            if el.tag in ('BuildingType', 'TerrainType', 'FeatureType', 'SpecialistType', 'PropertyType',
                          'GreatPeopleUnitType'):
                if el.text not in live:
                    err('%s: unknown %s %s' % (t, el.tag, el.text))
        # texts
        base = 'TXT_KEY_' + t
        for k in (base, base + '_PEDIA', base + '_STRATEGY'):
            if not texts.get(k):
                err('%s: no text %s' % (t, k))
        p = texts.get(base + '_PEDIA', '')
        n = len(p.split())
        lo, hi = (90, 160) if e['real'] else (60, 110)
        if not lo <= n <= hi:
            warn('%s: pedia %d words (%d-%d)' % (t, n, lo, hi))
        s = texts.get(base + '_STRATEGY', '')
        if len(re.findall(r'[.!?](\s|$)', s)) > 2:
            warn('%s: Strategy has more than two sentences' % t)
        for k in (base, base + '_PEDIA', base + '_STRATEGY'):
            v = texts.get(k, '')
            if any(ord(ch) > 126 for ch in v) or re.search(r'[%<>]|&(?!#\d+;)', v):
                err('%s: non-ASCII or forbidden character in %s' % (t, k))
        nm = texts.get(base, '')
        for d2 in live.values():
            if d2.get('name', '').strip().lower() == nm.strip().lower() and nm:
                err('%s: display name "%s" exists (%s)' % (t, nm, d2.get('type')))
    for tech, lst in techs.items():
        if len(lst) > 1:
            err('%d wonders on %s: %s' % (len(lst), tech, ', '.join(lst)))
    if len(n_pp) > 2:
        err('%d wonders with a per-citizen commerce: %s' % (len(n_pp), ', '.join(n_pp)))
    if n_build * 3 < len(blds) * 2 - 1:
        warn('%d of %d are things a habitat builds; two thirds wanted' % (n_build, len(blds)))
    # art
    rows = read_tsv(os.path.join(BQ, 'art_BQ.tsv'))
    have = set((r['id'], r['kind']) for r in rows)
    for b in blds:
        i = 'hz_' + b.find('Type').text[len('BUILDING_HZ_'):].lower()
        for k in ('icon', 'splash'):
            if (i, k) not in have:
                err('%s: no %s art row' % (i, k))
    cols = sorted(int(depth[x]['cost_col']) for x in techs)
    print('wonders %d (built things %d, institutions %d); cost columns %s; per-citizen commerce: %s'
          % (len(blds), n_build, len(blds) - n_build, ' '.join(map(str, cols)), ', '.join(n_pp)))
    print('BQ CHECK: %d errors, %d warnings' % (len(ERR), len(WARN)))
    return 1 if ERR else 0


if __name__ == '__main__':
    sys.exit(main())
