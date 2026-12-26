# -*- coding: ascii -*-
"""Batch BM's own rules (ROUND9_GUIDE 4, 5, 6.2, 7) - run after gen_bm.py.

    python verify_bm.py

Reads the generator's table (import) AND the written XML / text / art files, and checks: slot plan (every BM slot
filled once, moves legal), quotas (33, 5 National Wonders, one per era at least), costs, map categories, the caps of
guide 5 per era, experience (<= 3 per building, <= 8 buildings), Preparedness (<= 6 buildings, sizes 2 / 5 / 10),
forbidden tags (food, per-citizen, free things), text rules (ASCII, no percent sign, word bands, strategy length),
text keys and art rows. Last line: "BM CHECK: n errors".
"""
import collections
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_bm as G  # noqa: E402

BM = G.BM
errors = []
notes = []


def err(msg):
    errors.append(msg)


# guide 5: per era caps of ONE ordinary building (National Wonder: twice the flat values)
CAPS = {'Nanotech': dict(com=40, prod=10, hh=4, spec=2),
        'Transhuman': dict(com=60, prod=15, hh=5, spec=2),
        'Stellar': dict(com=90, prod=25, hh=5, spec=2)}
FORBIDDEN = ['YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
             'iHealthPercentPerPopulation', 'iPrereqPopulation', 'iGlobalPopulationChange', 'FreeTechs', 'iFreeTechs',
             'FreeUnits', 'FreeUnitClass', 'iGoldenAgeTurns', 'iFreeTechs', 'iWorkableRadius', 'iTradeRoutes',
             'VictoryThresholds', 'iFoodKept', 'iPopulationChange']
FLAVORS = ['MILITARY', 'RELIGION', 'PRODUCTION', 'GOLD', 'SCIENCE', 'CULTURE', 'GROWTH', 'ESPIONAGE']
ECON_MODS = ['CommerceModifiers', 'YieldModifiers', 'iMilitaryProductionModifier', 'iGreatPeopleRateModifier',
             'iSpaceProductionModifier', 'iTradeRouteModifier', 'iMaintenanceModifier']


def words(s):
    return len(s.split())


def main():
    slots = G.SLOTS
    # ---------------------------------------------------------------- slot plan
    mine = collections.Counter()
    for t, s in slots.items():
        for b in s['slots']:
            if b == 'BM':
                mine[t] += 1
    used = collections.Counter(e['slot'] for e in G.SPEC)
    if sum(mine.values()) != 33:
        err('the slot plan gives BM %d slots, the guide 33' % sum(mine.values()))
    for t in set(mine) | set(used):
        if mine[t] != used[t]:
            err('slot %s: plan %d, buildings %d' % (t, mine[t], used[t]))
    if len(G.MOVES) > 6:
        err('%d slot moves, at most 6' % len(G.MOVES))
    for f, t in G.MOVES.items():
        if f not in mine:
            err('move from %s: not a BM slot' % f)
            continue
        if t not in slots:
            err('move to %s: not a late technology of the slot plan' % t)
            continue
        if slots[f]['era'] != slots[t]['era']:
            err('move %s -> %s changes era' % (f, t))
        if abs(slots[f]['cost_col'] - slots[t]['cost_col']) > 3:
            err('move %s -> %s: more than three cost columns' % (f, t))
        if f not in G.MOVE_REASONS:
            err('move %s has no reason' % f)
    for e in G.SPEC:
        if e['tech'] != G.MOVES.get(e['slot'], e['slot']):
            err('%s: tech %s does not follow its slot %s' % (e['key'], e['tech'], e['slot']))

    # ---------------------------------------------------------------- quotas
    kinds = collections.Counter(e['kind'] for e in G.SPEC)
    if len(G.SPEC) != 33:
        err('%d buildings, 33 slots' % len(G.SPEC))
    if kinds['NW'] != 5:
        err('%d National Wonders, guide 5' % kinds['NW'])
    if set(kinds) - {'REG', 'NW'}:
        err('unexpected kinds %s' % (set(kinds) - {'REG', 'NW'}))
    nw_eras = collections.Counter(G.era(e) for e in G.SPEC if e['kind'] == 'NW')
    for era in CAPS:
        if not nw_eras[era]:
            err('no National Wonder in the %s era' % era)
    keys = [e['key'] for e in G.SPEC]
    if len(set(keys)) != len(keys):
        err('duplicate keys')
    names = [e['name'] for e in G.SPEC]
    if len(set(n.lower() for n in names)) != len(names):
        err('duplicate display names')

    # ---------------------------------------------------------------- numbers
    xp_n = 0
    prep_n = 0
    by_key = dict((e['key'], e) for e in G.SPEC)
    for e in G.SPEC:
        k, fx, era = e['key'], e['fx'], G.era(e)
        m = 2 if e['kind'] == 'NW' else 1
        cap = CAPS[era]
        if e['cats'] != G.ORBITAL:
            err('%s: categories %s' % (k, e['cats']))
        com = sum(fx.get(x, 0) for x in ('gold', 'research', 'culture', 'esp'))
        if com > cap['com'] * m:
            err('%s: commerce %d > %d' % (k, com, cap['com'] * m))
        if fx.get('prod', 0) > cap['prod'] * m:
            err('%s: production %d > %d' % (k, fx['prod'], cap['prod'] * m))
        hh = fx.get('happy', 0) + fx.get('health', 0)
        if hh > cap['hh'] * m:
            err('%s: happiness + health %d > %d' % (k, hh, cap['hh'] * m))
        sp = sum(n for _, n in fx.get('spec', []))
        if sp > cap['spec'] * m:
            err('%s: specialist slots %d > %d' % (k, sp, cap['spec'] * m))
        mods = []
        if fx.get('cmod'):
            mods += [v for v in fx['cmod'] if v]
        if fx.get('milprod'):
            mods.append(fx['milprod'])
        if fx.get('ucprod'):
            mods += [n for _, n in fx['ucprod']]
        lim = 8 if e['kind'] == 'NW' else 3
        if len(mods) > 1 or any(abs(v) > lim for v in mods):
            err('%s: percent modifiers %s (one, at most %d)' % (k, mods, lim))
        if fx.get('nuke') and not (-25 <= fx['nuke'] < 0):
            err('%s: nuke modifier %d outside the live range -15..-50 scaled down' % (k, fx['nuke']))
        for p in ('crime', 'disease'):
            if fx.get(p) and not (-35 <= fx[p] <= -10):
                err('%s: %s source %d outside -10..-35' % (k, p, fx[p]))
        if fx.get('flam') and not (-30 <= fx['flam'] <= -5):
            err('%s: flammability %d outside -5..-30' % (k, fx['flam']))
        # decisions 13 and 15 (review 2026-11-15): city defence halved over the batch - per building at most 13
        # (ordinary) / 25 (National Wonder), batch sums checked below
        if fx.get('defense', 0) > (13 if m == 1 else 25) or fx.get('bombard', 0) > (13 if m == 1 else 25):
            err('%s: defence %d / bombard %d above the halved caps (13, NW 25; decisions 13 and 15)' % (
                k, fx.get('defense', 0), fx.get('bombard', 0)))
        if fx.get('xp'):
            xp_n += 1
            if sum(n for _, n in fx['xp']) > 3:
                err('%s: experience %s > 3' % (k, fx['xp']))
        if fx.get('prep'):
            prep_n += 1
            if fx['prep'] not in (2, 5, 10):
                err('%s: Preparedness %d not 2 / 5 / 10' % (k, fx['prep']))
            if fx['prep'] == 10 and e['kind'] != 'NW':
                notes.append('%s: large Preparedness on an ordinary building' % k)
        if fx.get('research'):
            notes.append('%s: research %d (not a BM output)' % (k, fx['research']))
        if G.cost_of(e) != G.COSTS[G.SLOTS[e['tech']]['cost_col']][e['kind']]:
            err('%s: cost' % k)
        for tag, val in e['gates']:
            if val.startswith('BUILDING_HZ_') and val[len('BUILDING_'):] in by_key:
                p = by_key[val[len('BUILDING_'):]]
                if G.SLOTS[p['tech']]['x'] > G.SLOTS[e['tech']]['x']:
                    err('%s: needs %s which unlocks later' % (k, val))
            elif val.startswith('BUILDING_HZ_'):
                notes.append('%s: needs %s (not in this batch - must be live)' % (k, val))
    if xp_n > 8:
        err('%d buildings with experience, at most 8' % xp_n)
    if prep_n > 6:
        err('%d buildings with Preparedness, at most 6' % prep_n)

    # ---------------------------------------------------------------- texts (table)
    for e in G.SPEC:
        k = e['key']
        for fld in ('name', 'pedia', 'strategy', 'icon', 'summary') + (('splash',) if e['kind'] == 'NW' else ()):
            s = e.get(fld) or ''
            if not s:
                err('%s: empty %s' % (k, fld))
            try:
                s.encode('ascii')
            except UnicodeEncodeError:
                err('%s: non-ASCII in %s' % (k, fld))
            for bad in ('%', '<', '>', '&'):
                if bad in s and fld in ('name', 'pedia', 'strategy'):
                    err('%s: "%s" in %s' % (k, bad, fld))
        w = words(e['pedia'])
        lo, hi = (90, 160) if e['real'] else (60, 110)
        if not lo <= w <= hi:
            err('%s: pedia %d words, band %d-%d' % (k, w, lo, hi))
        if e['real'] and not e['src']:
            err('%s: history claimed but no source' % k)
        sent = len([x for x in re.split(r'[.!?](?:\s|$)', e['strategy'].strip()) if x.strip()])
        if sent > 2:
            err('%s: strategy %d sentences (one or two)' % (k, sent))
        for f, _ in e['flav']:
            if f not in FLAVORS:
                err('%s: flavour %s' % (k, f))
        if re.search(r'\d', e['strategy']):
            notes.append('%s: digits in the strategy text' % k)

    # ---------------------------------------------------------------- written files
    bx = os.path.join(BM, 'Modules', 'Horizons', 'Horizons_BM_CIV4BuildingInfos.xml')
    tx = os.path.join(BM, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BM_CIV4GameText.xml')
    raw = io.open(bx, encoding='ascii').read()
    root = ET.fromstring(raw.encode('ascii'))
    ns = ''
    if root.tag.startswith('{'):
        ns = root.tag[:root.tag.index('}') + 1]
    infos = root.findall('.//%sBuildingInfo' % ns)
    if len(infos) != len(G.SPEC):
        err('XML holds %d BuildingInfo, table %d' % (len(infos), len(G.SPEC)))
    types = []
    for bi in infos:
        t = bi.find(ns + 'Type').text
        types.append(t)
        tags = set(x.tag[len(ns):] for x in bi.iter())
        for f in FORBIDDEN:
            if f in tags:
                err('%s: forbidden tag %s' % (t, f))
        y = bi.find(ns + 'YieldChanges')
        if y is not None:
            vals = [int(v.text) for v in y]
            if vals and vals[0] != 0:
                err('%s: food in YieldChanges' % t)
        if bi.find(ns + 'iHurryCostModifier').text != '10000':
            err('%s: iHurryCostModifier' % t)
        nw = bi.find(ns + 'iMaxPlayerInstances') is not None
        if nw:
            if bi.find(ns + 'bNeverCapture') is None or bi.find(ns + 'iCostCountModifier').text != '0' or \
                    bi.find(ns + 'iCostMaterialsModifier').text != '0' or bi.find(ns + 'MovieDefineTag') is None:
                err('%s: National Wonder shape' % t)
        else:
            if bi.find(ns + 'iConquestProb').text != '66':
                err('%s: iConquestProb' % t)
            for r in ('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'):
                if bi.find(ns + r).text != '1':
                    err('%s: %s' % (t, r))
        for need in ('Strategy', 'Flavors', 'Advisor', 'ArtDefineTag', 'PrereqTech', 'iCost'):
            if bi.find(ns + need) is None:
                err('%s: no %s' % (t, need))
        pm = bi.findall(ns + 'PropertyManipulators')
        if len(pm) > 1:
            err('%s: two PropertyManipulators blocks' % t)
    troot = ET.fromstring(io.open(tx, encoding='ascii').read().encode('ascii'))
    tns = troot.tag[:troot.tag.index('}') + 1] if troot.tag.startswith('{') else ''
    tkeys = collections.Counter(x.find(tns + 'Tag').text for x in troot.findall(tns + 'TEXT'))
    for t in types:
        for suf in ('', '_PEDIA', '_STRATEGY'):
            if tkeys['TXT_KEY_' + t + suf] != 1:
                err('text key TXT_KEY_%s%s: %d' % (t, suf, tkeys['TXT_KEY_' + t + suf]))
    if sum(tkeys.values()) != 3 * len(types):
        err('%d text entries for %d buildings' % (sum(tkeys.values()), len(types)))
    art = [ln.split('\t') for ln in io.open(os.path.join(BM, 'art_BM.tsv'), encoding='ascii').read().splitlines()]
    if art[0] != ['id', 'kind', 'subject', 'brief']:
        err('art header %s' % art[0])
    rows = collections.Counter((r[0], r[1]) for r in art[1:])
    for e in G.SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        if rows[(i, 'icon')] != 1:
            err('art: icon %s' % i)
        if e['kind'] == 'NW' and rows[(i, 'splash')] != 1:
            err('art: splash %s' % i)

    # ---------------------------------------------------------------- report
    by_era = collections.Counter((G.era(e), e['kind']) for e in G.SPEC)
    print('BM: %d buildings - ' % len(G.SPEC) + ', '.join(
        '%s %d REG + %d NW' % (era, by_era[(era, 'REG')], by_era[(era, 'NW')]) for era in CAPS))
    print('experience on %d buildings, Preparedness on %d, slot moves %d' % (xp_n, prep_n, len(G.MOVES)))
    tot = collections.Counter()
    for e in G.SPEC:
        for x in ('defense', 'bombard', 'gold', 'esp', 'culture', 'prod', 'happy', 'health', 'crime', 'disease',
                  'flam', 'espdef'):
            tot[x] += e['fx'].get(x, 0)
    print('sums over the batch: ' + ', '.join('%s %d' % (x, tot[x]) for x in sorted(tot)))
    # decision 15: the staged sums (+365 defence, +145 bombard) cut to about half
    if tot['defense'] > 185 or tot['bombard'] > 75:
        err('batch defence %d / bombard %d above half of the staged 365 / 145 (decision 15)' % (
            tot['defense'], tot['bombard']))
    for n in notes:
        print('NOTE: ' + n)
    for x in errors:
        print('ERROR: ' + x)
    print('BM CHECK: %d errors' % len(errors))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
