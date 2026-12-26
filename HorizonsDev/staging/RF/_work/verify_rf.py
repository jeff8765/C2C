# -*- coding: ascii -*-
"""Checker for batch RF (round 11, thread "the Forum"): the rules of the batch that the general validator cannot know.

    python verify_ry.py          last line: VERIFY RF: ERRORS n  WARNINGS m

1  quotas (ROUND11_GUIDE 4.1 + the task): ordinary >= T + 1, one building on EVERY technology, World Wonders =
   round(T / 2) and at most one per technology, the capstone BUILDING_HZ_CAPSTONE_FORUM on a middle technology, 0-2
   units (the task: at most 2), at least TWO space buildings, all on the last two technologies
2  prices = house rule at the plan's cost_col (provisional while the plan lacks the technology; units: median_unit)
3  every text key present and non-empty; word windows (PRIMER 5); Strategy without digits; tech quote <= 220 chars
4  World Wonders >= the core median value of their era per 1,000 hammers (tools/wonder_rebalance.py value()); the
   capstone >= 1.5 x its own iCost x the era's WW median (capstone rule, PRIMER 4.2)
5  space buildings: the round-9 caps by hand (ROUND9_GUIDE 5, ordinary building of its era)
6  units: every tag that differs from the clone is printed (and must be in the allowed edit list)
7  sources: every building and unit name appears in notes_RF.md section "Sources"; every tech has a quote source
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_rf as G                                                     # noqa: E402

sys.path.insert(0, os.path.join(G.HZ, 'tools'))
import wonder_rebalance as WR                                         # noqa: E402

ERR, WARN = [], []


def err(m):
    ERR.append(m)
    print('  ERROR ' + m)


def warn(m):
    WARN.append(m)
    print('  WARN  ' + m)


def local(t):
    return t.rsplit('}', 1)[-1]


def parse(rel):
    return ET.parse(os.path.join(G.RF, rel)).getroot()


ERA_MEDIAN = {}
for ln_ in io.open(os.path.join(G.HZ, 'content', 'balance', 'era_targets.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = ln_.split('\t')
    ERA_MEDIAN[p[0]] = float(p[2])


def main():
    techs = G.our_techs()
    T = len(techs)
    bxml = parse('Modules/Horizons/Horizons_RF_CIV4BuildingInfos.xml')
    B = {}
    for b in bxml.iter():
        if local(b.tag) == 'BuildingInfo':
            k = WR.kids(b)
            B[WR.text(k['Type'])] = k
    spec = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)

    print('1 quotas')
    reg = [e for e in G.SPEC if e['kind'] == 'REG']
    ww = [e for e in G.SPEC if e['kind'] == 'WW']
    nw = [e for e in G.SPEC if e['kind'] == 'NW']
    if len(reg) < T + 1:
        err('ordinary buildings %d < T + 1 = %d' % (len(reg), T + 1))
    for t in techs:
        if not any(e['tech'] == t for e in G.SPEC):
            err('no building on %s' % t)
    if len(ww) != int(round(T / 2.0 + 1e-9)) and len(ww) != round(T / 2.0):
        err('World Wonders %d != round(T / 2) = %d' % (len(ww), round(T / 2.0)))
    for t in techs:
        n = sum(1 for e in ww if e['tech'] == t)
        if n > 1:
            err('%d World Wonders on %s' % (n, t))
    cap = [e for e in nw if e.get('capstone')]
    if len(cap) != 1 or cap[0]['key'] != 'HZ_CAPSTONE_FORUM':
        err('capstone missing or misnamed')
    else:
        i = techs.index(cap[0]['tech'])
        if not (1 <= i <= T - 2):
            err('capstone on an edge technology (%s)' % cap[0]['tech'])
    last2 = techs[-2:]
    space = [e for e in G.SPEC if G.is_space(e)]
    if len(space) < 2 or any(e['tech'] not in last2 for e in space):
        err('space buildings: %d, not all on the last two technologies (guide 4.1: at least two)' % len(space))
    if not (0 <= len(G.UNITS) <= 2):
        err('units %d (the task: at most 2)' % len(G.UNITS))
    print('   T=%d: ordinary %d (space %d), WW %d, NW %d, units %d' % (T, len(reg), len(space), len(ww), len(nw), len(G.UNITS)))

    print('2 prices')
    for t, k in B.items():
        e = spec[t]
        want = G.cost(e)
        got = int(WR.text(k['iCost']))
        if got != want:
            err('%s iCost %d != rule %d' % (t, got, want))
        if G.is_space(e):
            if WR.text(k['iHurryCostModifier']) != '10000':
                err('%s space building without iHurryCostModifier 10000' % t)
        elif WR.text(k['iHurryCostModifier']) != '100':
            err('%s iHurryCostModifier' % t)
    for t in G.PROVISIONAL:
        warn('PROVISIONAL cost_col for %s (the plan has no row yet)' % t)

    print('3 texts')
    txt = {}
    for t in parse('XML/GameText/Modules/Horizons/Horizons_RF_CIV4GameText.xml'):
        tag = eng = None
        for c in t:
            if local(c.tag) == 'Tag':
                tag = c.text
            elif local(c.tag) == 'English':
                eng = c.text
        txt[tag] = eng or ''
    need = []
    for t in techs:
        need += ['TXT_KEY_' + t + s for s in ('', '_PEDIA', '_QUOTE', '_STRATEGY')]
    for t in B:
        need += ['TXT_KEY_' + t + s for s in ('', '_PEDIA', '_STRATEGY')]
    for r in G.UNITS:
        need += ['TXT_KEY_' + r['t'] + s for s in ('', '_PEDIA', '_HELP')]
    for k in need:
        if not txt.get(k, '').strip():
            err('missing text %s' % k)

    def words(k):
        return len(txt.get(k, '').split())
    for t in techs:
        n = words('TXT_KEY_%s_PEDIA' % t)
        if not 120 <= n <= 200:
            err('%s pedia %d words (120-200)' % (t, n))
        q = txt.get('TXT_KEY_%s_QUOTE' % t, '')
        if len(q) > 220 or not re.match(r'^".+" - \S', q):
            err('%s quote shape / length %d' % (t, len(q)))
        if re.search(r'\d', txt.get('TXT_KEY_%s_STRATEGY' % t, '')):
            err('%s tech strategy has digits' % t)
    for t, e in spec.items():
        n = words('TXT_KEY_%s_PEDIA' % t)
        lo, hi = (60, 110) if G.is_space(e) else (90, 160)
        if not lo <= n <= hi:
            err('%s pedia %d words (%d-%d)' % (t, n, lo, hi))
        s = txt.get('TXT_KEY_%s_STRATEGY' % t, '')
        if re.search(r'\d', s):
            err('%s strategy has digits' % t)
        if len([x for x in re.split(r'[.!?](\s|$)', s) if x and x.strip()]) > 2:
            warn('%s strategy longer than two sentences' % t)
    for r in G.UNITS:
        n = words('TXT_KEY_%s_PEDIA' % r['t'])
        if not 80 <= n <= 160:
            err('%s pedia %d words' % (r['t'], n))

    print('4 wonder values (per 1,000 hammers, era median from content/balance/era_targets.tsv)')
    for t, k in B.items():
        e = spec[t]
        if e['kind'] == 'REG':
            continue
        era = G.era_key((G.PLAN_RF.get(e['tech']) or G.DRAFT_ALL[e['tech']])['era']) if e['tech'] in G.DRAFT_ALL else G.R['techs'][e['tech']]['era']
        ei = WR.ERAS.index(era)
        v, parts = WR.value(k, ei)
        c = int(WR.text(k['iCost']))
        per = v / c * 1000.0
        med = ERA_MEDIAN[era]
        if e['kind'] == 'WW':
            ok = med <= per <= med * 1.6     # review r11-rev-t1: the review brief's ceiling of about 1.6 x
            print('   %-36s %-22s value %7.1f  per 1000 %6.2f  median %5.2f  %s' % (t, era[8:], v, per, med, 'ok' if ok else 'LOW'))
            if not ok:
                err('%s outside 1-1.6 x the era median (%.2f against %.2f)' % (t, per, med))
        else:
            # integration r11: DECISIONS_R11 23 - investment = own iCost + stated count x each prerequisite's iCost
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'review'))
            import caprule_r11 as CR
            target = CR.target(CR.investment(t), med)
            ok = CR.ok(v, target)      # within 5 percent
            if k.get('bForceNoPrereqScaling') is None:
                err('%s capstone without bForceNoPrereqScaling (round 8, DECISIONS_R11 13)' % t)
            print('   %-36s capstone value %.1f  target 1.5 x iCost x median = %.1f  %s' % (t, v, target, 'ok' if ok else 'LOW'))
            if not ok:
                err('%s capstone not at 1.5 x rule (%.1f vs %.1f, -3 / +5 percent)' % (t, v, target))

    print('5 space caps (ROUND9_GUIDE 5, ordinary building of the era of its technology)')
    for t, k in B.items():
        e = spec[t]
        if not G.is_space(e):
            continue
        cats = [WR.text(x) for x in k['MapCategoryTypes']]
        if cats != G.SPACE:
            err('%s map categories %s' % (t, cats))
        com = sum(WR.ints_of(k.get('CommerceChanges')))
        y = WR.ints_of(k.get('YieldChanges')) + [0, 0, 0]
        hh = WR.num(k, 'iHappiness') + WR.num(k, 'iHealth')
        slots = sum(int(x.text) for x in (k.get('SpecialistCounts') or []).iter() if local(x.tag) == 'iSpecialistCount') \
            if k.get('SpecialistCounts') is not None else 0
        pct = [x for x in ('YieldModifiers', 'CommerceModifiers') if k.get(x) is not None]
        mm = WR.num(k, 'iMaintenanceModifier')
        perpop = [x for x in ('YieldPerPopChanges', 'CommercePerPopChanges', 'iHealthPercentPerPopulation',
                              'iHappinessPercentPerPopulation') if k.get(x) is not None]
        era = (G.PLAN_RF.get(e['tech']) or G.DRAFT_ALL[e['tech']])['era'].upper()
        capc, capp, caph = {'NANOTECH': (40, 10, 4), 'TRANSHUMAN': (60, 15, 5), 'STELLAR': (90, 25, 5)}[era]
        bad = []
        if com > capc:
            bad.append('commerce %d > %d' % (com, capc))
        if y[0]:
            bad.append('food %d' % y[0])
        if y[1] > capp:
            bad.append('production %d > %d' % (y[1], capp))
        if hh > caph:
            bad.append('happy+health %d > %d' % (hh, caph))
        if slots > 2:
            bad.append('slots %d > 2' % slots)
        if pct:
            bad.append('percent modifier %s' % pct)
        if mm and mm != -5:
            bad.append('maintenance %d' % mm)
        if k.get('iPrereqPopulation') is not None:
            bad.append('continuous iPrereqPopulation (use ConstructCondition)')
        for x in perpop:
            bad.append('per-citizen %s' % x)
        for src in (k.get('PropertyManipulators') or []):
            for a in src.iter():
                if local(a.tag) == 'iAmountPerTurn' and not 10 <= abs(int(a.text)) <= 35:
                    bad.append('property source %s outside 10-35' % a.text)
        print('   %-36s commerce %2d production %2d happy+health %d slots %d maint %3d  %s' %
              (t, com, y[1], hh, slots, mm, 'ok' if not bad else 'FAIL ' + '; '.join(bad)))
        for m in bad:
            err('%s %s' % (t, m))
        if not e.get('cap'):
            err('%s: no cap note in the table' % t)

    print('6 units: tags that differ from the clone')
    allowed = {'Type', 'Description', 'Civilopedia', 'Help', 'PrereqTech', 'UnitUpgrades', 'iCost', 'Capture',
               'Buildings', 'UnitMeshGroups'}
    from lxml import etree
    live = G.load_live('UnitInfo', set(r['src'] for r in G.UNITS)) if G.UNITS else {}
    uf = os.path.join(G.RF, 'Modules', 'Horizons', 'Horizons_RF_CIV4UnitInfos.xml')
    if G.UNITS or os.path.isfile(uf):      # review: the Pamphleteer was dropped (DECISIONS_R11 10)
        ux = etree.parse(uf).getroot()
        mine = dict((G.child(u, 'Type').text, u) for u in ux.iter() if G.ln(u) == 'UnitInfo')
    else:
        mine = {}
    for r in G.UNITS:
        src = G.strip_ns(G.full_entry(live[r['src']]))
        u = mine[r['t']]

        def flat(el):
            out = {}
            for c in el:
                if G.ln(c):
                    lines = []
                    G.ser(c, 0, lines)
                    out[G.ln(c)] = '\n'.join(lines)
            return out
        a, b = flat(src), flat(u)
        diff = sorted(t for t in set(a) | set(b) if a.get(t) != b.get(t))
        print('   %-20s clone of %-20s differs in: %s' % (r['t'], r['src'], ', '.join(diff)))
        for t in diff:
            if t not in allowed:
                err('%s: unexpected difference in <%s>' % (r['t'], t))

    print('7 sources')
    notes = io.open(os.path.join(G.RF, 'notes_RF.md'), encoding='utf-8').read()
    i = notes.find('## Sources')
    if i < 0:
        err('notes_RF.md has no "## Sources" section')
    else:
        src = notes[i:]
        for e in G.SPEC:
            if e['name'] not in src:
                err('no source line for %s' % e['name'])
        for r in G.UNITS:
            if r['name'] not in src:
                err('no source line for %s' % r['name'])
        for t in techs:
            if G.tech_name(t) not in src:
                err('no source line for the technology %s' % G.tech_name(t))
    for t in techs:
        if not G.TECHS[t][3].strip():
            err('%s has no quote source' % t)
    if not os.path.isfile(os.path.join(HERE, 'factcheck_RF.md')):
        err('_work/factcheck_RF.md missing')

    print('VERIFY RF: ERRORS %d  WARNINGS %d' % (len(ERR), len(WARN)))
    return 1 if ERR else 0


if __name__ == '__main__':
    sys.exit(main())
