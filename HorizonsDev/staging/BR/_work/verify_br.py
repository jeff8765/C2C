# -*- coding: utf-8 -*-
"""Batch BR checker: the batch's own rules (ROUND9_GUIDE 6.8, DECISIONS 11, BR_STAGE1.md), on the table AND the XML.

    python verify_br.py            prints every check, the parity table, then "BR CHECK: n problems"

Rules:
  C1  counts: 14 resources, 14 buildings (one per resource, RawVicinityBonus), every resource worked by one improvement,
      every improvement works >= 1 resource; glyphs -100 ... -87, unique
  C2  resources: space terrains only, food <= 1, health / happiness <= 1, reveal = trade = a live late tech,
      zone map category, no latitude, bFlatlands (XML)
  C3  improvements valid ONLY through their resources: no TerrainMakesValids / FeatureMakesValids in the XML, every
      BonusTypeStruct makes valid AND trades; improvement tech <= the reveal tech of each of its resources;
      improvement food 0..2 at every column; build iTime < 10000; the three space workers carry every build
  C4  parity (DECISIONS 11, Q-D): for every resource, at every cost column from its reveal tech to 137, the value
      10 F + 8 P + 6 C of improvement + resource tile is >= the best live improvement of that terrain and <= 1.25 x it
  C5  building caps (guide 5, BR): commerce 40 / 60 / 90, production 10 / 15 / 25, happiness + health 4 / 5 / 5,
      food <= 10 each, specialist slots <= 2, at most one percent modifier <= 3, no ExtraFreeBonuses, ordinary
  C6  texts: ASCII, no % < > &; pedia words (buildings 60-160)
"""
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import br_table as T  # noqa: E402
import live_space as LS  # noqa: E402
import gen_br as G  # noqa: E402

BR = os.path.dirname(HERE)
P = []


def bad(msg):
    P.append(msg)
    print('  PROBLEM ' + msg)


def ok(msg):
    print('  ok ' + msg)


def read(rel):
    with open(os.path.join(BR, rel), encoding='utf-8', errors='replace') as f:
        return re.sub(r'<!--.*?-->', ' ', f.read(), flags=re.S)       # comments out (AGENT_RULES 4)


def imp_yields_at(i, c):
    f, p, m = i['base']
    for tech, (a, b, x) in i['rungs']:
        if G.cost_col(tech) <= c:
            f, p, m = f + a, p + b, m + x
    return (f, p, m)


def val(y):
    return 10 * y[0] + 8 * y[1] + 6 * y[2]


def main():
    print('C1 counts')
    if len(T.R) != 14 or len(T.B) != 14:
        bad('expected 14 resources and 14 buildings, found %d / %d' % (len(T.R), len(T.B)))
    else:
        ok('14 resources, 14 buildings, %d improvements' % len(T.I))
    per = {}
    for b in T.B:
        per[b['res']] = per.get(b['res'], 0) + 1
    for r in T.R:
        if per.get(r['key']) != 1:
            bad('%s: %d buildings' % (r['key'], per.get(r['key'], 0)))
        if r['imp'] not in [i['key'] for i in T.I]:
            bad('%s: improvement %s unknown' % (r['key'], r['imp']))
    for i in T.I:
        if not [r for r in T.R if r['imp'] == i['key']]:
            bad('%s works no resource' % i['key'])
    gl = [r['glyph'] for r in T.R]
    if sorted(gl) != list(range(-100, -86)):
        bad('glyphs %s are not -100 ... -87' % gl)
    else:
        ok('glyphs -100 ... -87 unique')

    print('C2 resources')
    bx = read(r'Modules\Horizons\Horizons_BR_CIV4BonusInfos.xml')
    for r in T.R:
        for t in r['terr']:
            if t not in T.CAT:
                bad('%s: %s not a space terrain' % (r['key'], t))
        if abs(r['yields'][0]) > 1 or r.get('health', 0) > 1 or r.get('happy', 0) > 1:
            bad('%s: food / health / happiness above 1' % r['key'])
        if r['reveal'] not in G.SLOTS:
            bad('%s: reveal %s not a late tech' % (r['key'], r['reveal']))
    if 'Latitude' in bx:
        bad('a latitude tag in the bonus XML')
    if bx.count('<bFlatlands>1</bFlatlands>') != 14 or bx.count('<BonusClassType>BONUSCLASS_MISC') != 14:
        bad('bFlatlands / MISC not on all 14')
    if 'MAPCATEGORY_EARTH' in bx or 'bNormalize' in bx:
        bad('EARTH category or bNormalize in the bonus XML')
    ok('terrains, yields, techs, flags')

    print('C3 improvements')
    ix = read(r'Modules\Horizons\Horizons_BR_CIV4ImprovementInfos.xml')
    if 'MakesValids' in ix:
        bad('TerrainMakesValids / FeatureMakesValids in the improvement XML: they must be valid only on their resources')
    if ix.count('<bBonusMakesValid>1') != 14 or ix.count('<bBonusTrade>1') != 14:
        bad('every resource needs one struct with bBonusMakesValid and bBonusTrade')
    for i in T.I:
        rs = [r for r in T.R if r['imp'] == i['key']]
        ic = G.cost_col(i['tech'])
        for r in rs:
            if G.cost_col(r['reveal']) < ic:
                bad('%s: improvement tech column %d after the reveal of %s (%d)' % (i['key'], ic, r['key'],
                                                                                  G.cost_col(r['reveal'])))
        for c in range(ic, 138):
            f = imp_yields_at(i, c)[0]
            if not 0 <= f <= 2:
                bad('%s: improvement food %d at column %d' % (i['key'], f, c))
                break
        if i['time'] >= 10000:
            bad('%s: iTime %d' % (i['key'], i['time']))
    ux = read(r'Modules\Horizons\zDepend_Horizons_BR_CIV4UnitInfos.xml')
    for i in T.I:
        if ux.count('BUILD_HZ_%s<' % i['key']) != 3:
            bad('BUILD_HZ_%s not on all three workers' % i['key'])
    ok('valid only on resources, techs, food, builds, workers')

    print('C4 parity (value of improvement + resource tile against the best live improvement, by cost column)')
    for r in T.R:
        i = G.imp(r['imp'])
        terr = r['terr'][0]
        c0 = G.cost_col(r['reveal'])
        line = []
        for c in range(c0, 138):
            best, bty, by = LS.best_live(terr, c)
            y = imp_yields_at(i, c)
            v = val((y[0] + r['yields'][0], y[1] + r['yields'][1], y[2] + r['yields'][2]))
            if best and not (best <= v <= best * 1.25):
                bad('%s at column %d: %d against best live %d (%s); window %d-%d'
                    % (r['key'], c, v, best, bty, best, int(best * 1.25)))
            if c in (c0, 115, 121, 125, 129, 132, 133, 134, 135, 137) and c >= c0:
                line.append('%d:%d/%d' % (c, v, best))
        print('    %-24s %-28s %s' % (r['key'], terr[8:], ' '.join(line)))

    print('C5 building caps')
    caps = {'Nanotech': (40, 10, 4), 'Transhuman': (60, 15, 5), 'Stellar': (90, 25, 5)}
    food = 0
    for b in T.B:
        r = G.res(b['res'])
        e = G.era(r['reveal'])
        fx = b['fx']
        y = fx.get('yields', (0, 0, 0))
        cm = sum(fx.get('commerce', (0, 0, 0, 0))) + y[2]
        hh = fx.get('health', 0) + fx.get('happy', 0)
        cc, pc, hc = caps[e]
        if cm > cc or y[1] > pc or hh > hc or y[0] > 10:
            bad('%s (%s): commerce %d / production %d / happy+health %d / food %d over the caps'
                % (b['key'], e, cm, y[1], hh, y[0]))
        food += y[0]
        if sum(n for _, n in fx.get('specialists', [])) > 2:
            bad('%s: more than 2 specialist slots' % b['key'])
        mods = [x for x in ('trademod', 'spacemod') if fx.get(x)]
        if len(mods) > 1 or any(fx[x] > 3 for x in mods):
            bad('%s: percent modifiers %s' % (b['key'], mods))
        if 'free' in fx:
            bad('%s: makes a resource (BI\'s theme)' % b['key'])
    ok('caps; food over the batch %d (each <= 10)' % food)

    print('C6 texts')
    for b in T.B:
        n = len(re.sub(r'\[[^\]]*\]', ' ', b['pedia']).split())
        if not 60 <= n <= 160:
            bad('%s: pedia %d words' % (b['key'], n))
        if len([x for x in re.split(r'(?<=[.!?])\s+', b['strategy']) if x.strip()]) > 2:
            bad('%s: Strategy longer than two sentences' % b['key'])
    for d in T.R + T.I + T.B:
        for k in ('name', 'pedia', 'strategy'):
            s = d.get(k, '')
            if any(ord(ch) > 127 for ch in s) or any(x in s for x in '%<>&'):
                bad('%s: %s not plain ASCII text' % (d['key'], k))
    ok('ASCII, lengths')
    print('BR CHECK: %d problems' % len(P))
    return 1 if P else 0


if __name__ == '__main__':
    sys.exit(main())
