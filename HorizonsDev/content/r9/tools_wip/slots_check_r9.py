# -*- coding: utf-8 -*-
"""The whole round 9 at a glance, over every staged round-9 batch (HZ\\staging\\BS ... BQ; missing ones are skipped).

    python slots_check_r9.py                  print the report (about 30 s: the live model builds on import)
    python slots_check_r9.py --out FILE       also write it to FILE (e.g. HZ\\content\\r9\\SLOTS_CHECK_R9.md)
    python slots_check_r9.py --staging DIR    another staging root (proofs)

Sections:
  1. per batch: slots owed / buildings staged / slot moves / National Wonders per era / World Wonders
  2. per technology: slots owed and filled, by batch (only rows with a difference, then totals)
  3. counts by era and class of everything staged
  4. "what can an Earth city / a cislunar city / a deep-space city (open space) build, per era, after round 9":
     the live counts of research\\coordinator\\orbmodel_r9.py (its engine rules: map categories, terrain / feature /
     vicinity gates, in-city prerequisites to a fixed point) plus the staged buildings, judged by the same rules
     (BR's staged resources are added to the vicinity model)
  5. the summed flat effects of every staged building a cislunar megacity can hold (input to the deciding test of
     guide 5, R9-E15: by review)
Read-only for the game and for HZ\\tools; orbmodel_r9 is imported read-only.
"""
import collections
import glob
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if '--staging' in argv:
        os.environ['HZ_STAGING'] = os.path.abspath(argv[argv.index('--staging') + 1])
    import hz_r9
    sys.path.insert(0, os.path.join(hz_r9.R9, 'research', 'coordinator'))
    import orbmodel_r9 as O
    BN = O.BN
    M = O.M
    slots = hz_r9.load_slots()
    depth = hz_r9.load_depth()
    out = []

    def p(s=''):
        out.append(s)

    # ---------------------------------------------------------------- read the staged batches
    staged = collections.OrderedDict()       # batch -> recs
    for b in hz_r9.R9_BATCHES:
        d = os.path.join(hz_r9.STAGING, b, 'Modules')
        if not os.path.isdir(d):
            continue
        files = sorted(f for f in glob.glob(os.path.join(d, '**', '*.xml'), recursive=True)
                       if not os.path.basename(f).lower().startswith('zdepend'))
        recs = collections.OrderedDict()
        BN.scan(files, lambda path, b=b: 'staged:' + b, recs, True)
        staged[b] = recs
    p('# Round 9 - the whole round (slots_check_r9.py)')
    p('')
    p('Staged batches: %s (of %s)' % (' '.join(staged) or 'none', ' '.join(hz_r9.R9_BATCHES)))
    p('')

    def tech_era(t):
        if t in slots:
            return slots[t]['era']
        if t in depth:
            return depth[t].get('era', '')
        if t in O.techs:
            return O.ERA_NAME.get(O.techs[t]['era'], '')
        return ''

    def cc(t):
        if t in slots:
            return slots[t]['cost_col']
        if t in depth:
            return hz_r9._int(depth[t].get('cost_col'))
        return None

    blds = collections.OrderedDict()        # Type -> (batch, rec)
    for b, recs in staged.items():
        for (k, t), r in recs.items():
            if k == 'building':
                blds[t] = (b, r)

    # ---------------------------------------------------------------- 1. per batch
    p('## 1. Per batch')
    p('')
    p('| batch | kind | owed | staged | moves | NW N/T/S | WW | REG |')
    p('|---|---|---|---|---|---|---|---|')
    per_tech = collections.defaultdict(collections.Counter)      # tech -> batch -> n staged
    for b, (kind, title, size, era) in hz_r9.BATCHES.items():
        mine = [(t, r) for t, (bb, r) in blds.items() if bb == b]
        cls = collections.Counter()
        nw_era = collections.Counter()
        have = collections.Counter()
        for t, r in mine:
            c = 'WW' if O.T(r, 'iMaxGlobalInstances') == '1' else ('NW' if O.T(r, 'iMaxPlayerInstances') == '1' else 'REG')
            cls[c] += 1
            pt = O.T(r, 'PrereqTech')
            have[pt] += 1
            per_tech[pt][b] += 1
            if c == 'NW':
                nw_era[tech_era(pt)] += 1
        owed = hz_r9.slots_of(b, slots) if kind == 'slots' else collections.Counter()
        moves = '-'
        if kind == 'slots' and b in staged:
            sur = sum(max(0, have[t] - owed[t]) for t in set(have) | set(owed))
            moves = str(sur)
        p('| %s %s | %s | %s | %s | %s | %s | %d | %d |' % (
            b, title, kind, sum(owed.values()) if kind == 'slots' else size, len(mine) if b in staged else '-',
            moves, '/'.join(str(nw_era[e]) for e in hz_r9.ERAS), cls['WW'], cls['REG']))
    p('')
    p('"moves" = buildings standing on a technology beyond the batch\'s slots there (each must be a legal slot move, '
      'validate_r9.py R9-L1 judges them).')
    p('')

    # ---------------------------------------------------------------- 2. per technology
    p('## 2. Per technology: slots owed and filled (rows with a difference)')
    p('')
    p('| technology | era | cost_col | owed | staged | difference |')
    p('|---|---|---|---|---|---|')
    tot_owed = tot_have = 0
    n_diff = 0
    for t, s in slots.items():
        owed = collections.Counter(s['slots'])
        have = collections.Counter(dict((b, n) for b, n in per_tech.get(t, {}).items()
                                        if hz_r9.BATCHES[b][0] == 'slots'))
        tot_owed += sum(owed.values())
        tot_have += sum(have.values())
        diff = []
        for b in sorted(set(owed) | set(have)):
            if b not in staged and owed[b]:
                continue        # batch not staged yet: not a difference
            if owed[b] != have[b]:
                diff.append('%s %+d' % (b, have[b] - owed[b]))
        if diff:
            n_diff += 1
            p('| %s %s | %s | %s | %s | %s | %s |' % (t, s['name'], s['era'], s['cost_col'],
                                                    ' '.join('%s%s' % (b, ('x%d' % n) if n > 1 else '')
                                                             for b, n in sorted(owed.items())) or '-',
                                                    ' '.join('%s%s' % (b, ('x%d' % n) if n > 1 else '')
                                                             for b, n in sorted(have.items())) or '-',
                                                    ', '.join(diff)))
    others = [(t, n) for t, c in per_tech.items() for b, n in c.items()
              if t not in slots and hz_r9.BATCHES[b][0] == 'slots']
    for t, n in others:
        p('| %s (no slot row) | %s | %s | - | %d | not a slot technology |' % (t, tech_era(t), cc(t), n))
    p('')
    p('Slots in the plan: %d; slot-batch buildings staged: %d; technologies with a difference: %d.'
      % (tot_owed, tot_have, n_diff))
    p('')
    wt = collections.defaultdict(list)
    for t, (b, r) in blds.items():
        if hz_r9.BATCHES[b][0] == 'wonders':
            wt[O.T(r, 'PrereqTech')].append(b)
    dup = [(t, l) for t, l in wt.items() if len(l) > 1]
    p('World Wonders staged: %d on %d technologies%s.' % (sum(len(l) for l in wt.values()), len(wt),
                                                         ('; more than one on %s' % ', '.join(
                                                             '%s (%s)' % (t, ' '.join(l)) for t, l in dup)) if dup else ''))
    p('')

    # ---------------------------------------------------------------- 3. by era and class
    p('## 3. Staged buildings by era and class')
    p('')
    p('| era | REG | NW | WW | total |')
    p('|---|---|---|---|---|')
    ec = collections.defaultdict(collections.Counter)
    for t, (b, r) in blds.items():
        c = 'WW' if O.T(r, 'iMaxGlobalInstances') == '1' else ('NW' if O.T(r, 'iMaxPlayerInstances') == '1' else 'REG')
        ec[tech_era(O.T(r, 'PrereqTech')) or '(not late)'][c] += 1
    for e in hz_r9.ERAS + ['(not late)']:
        if e in ec:
            p('| %s | %d | %d | %d | %d |' % (e, ec[e]['REG'], ec[e]['NW'], ec[e]['WW'], sum(ec[e].values())))
    allc = tuple(sum(ec[e][c] for e in ec) for c in ('REG', 'NW', 'WW'))
    p('| all | %d | %d | %d | %d |' % (allc + (sum(allc),)))
    p('')

    # ---------------------------------------------------------------- 4. what a city can build
    live_can = dict((c, set(O.can[c])) for c in ('earth', 'cislunar', 'deep_open'))
    # the staged buildings and resources join the model (same fields as orbmodel_r9's info)
    for b, recs in staged.items():
        for (k, t), r in recs.items():
            if k == 'bonus':
                O.bonus_terr[t] = set(O.flagged(r, 'TerrainBooleans', 'TerrainType', 'bTerrain')) | \
                    set(O.flagged(r, 'FeatureTerrainBooleans', 'TerrainType', 'bTerrain'))
                O.bonus_cats[t] = set(O.leafs(r, 'MapCategoryTypes'))
    new = set()
    for t, (b, r) in blds.items():
        if t in O.info:
            continue                # a Type that is live already: the validator reports it
        pt = O.T(r, 'PrereqTech')
        pt = '' if pt in ('NONE',) else pt
        ands = O.leafs(r, 'TechTypes')
        alltech = [x for x in [pt] + ands if x]
        dead = any((x not in O.techs) or O.techs[x]['dead'] for x in alltech)
        ei = max([O.eras.index(O.techs[x]['era']) for x in alltech if x in O.techs and O.techs[x]['era'] in O.eras] or [-1])
        try:
            cost = int(O.T(r, 'iCost', '0') or 0)
        except ValueError:
            cost = 0
        vic = []
        for tg in ('VicinityBonus', 'RawVicinityBonus'):
            v = O.T(r, tg)
            if v and v != 'NONE':
                vic.append([v])
        for tg in ('PrereqVicinityBonuses', 'PrereqRawVicinityBonuses'):
            lv = O.leafs(r, tg)
            if lv:
                vic.append(lv)
        O.info[t] = dict(
            r=r, tech=pt, era=ei, dead=dead, cost=cost,
            cls='WW' if O.T(r, 'iMaxGlobalInstances') == '1' else ('NW' if O.T(r, 'iMaxPlayerInstances') == '1' else 'REG'),
            auto=O.T(r, 'bAutoBuild') == '1', cats=set(O.leafs(r, 'MapCategoryTypes')),
            or_terr=O.flagged(r, 'PrereqOrTerrain', 'TerrainType', 'bPrereqTerrain'),
            and_terr=O.flagged(r, 'PrereqAndTerrain', 'TerrainType', 'bPrereqTerrain'),
            or_feat=O.flagged(r, 'PrereqOrFeature', 'FeatureType', 'bPrereqFeature'),
            or_imp=O.leafs(r, 'PrereqOrImprovement'),
            water=O.T(r, 'bWater') == '1', river=O.T(r, 'bRiver') == '1', fresh=O.T(r, 'bFreshWater') == '1',
            and_b=O.leafs(r, 'PrereqInCityBuildings'), or_b=O.leafs(r, 'PrereqOrBuildings'), vic=vic, obsolete='',
            src='HZ r9 ' + b, religion=False, corp=False)
        new.add(t)
    after = dict((c, O.city_set(c)) for c in ('earth', 'cislunar', 'deep_open'))
    names = {'earth': 'Earth city', 'cislunar': 'cislunar orbital city', 'deep_open': 'deep-space city (open space)'}
    p('## 4. What a city can build, per era, after round 9 (player-built buildings unlocked in the era)')
    p('')
    p('| era | ' + ' | '.join('%s: live / +r9 / after' % names[c] for c in after) + ' |')
    p('|---|' + '---|' * len(after))
    late_eras = ['C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN', 'C2C_ERA_GALACTIC']
    tot = dict((c, [0, 0, 0]) for c in after)
    for et in late_eras:
        ei = O.eras.index(et)
        cells = []
        for c in after:
            lv = sum(1 for t in live_can[c] if O.info[t]['era'] == ei and O.buildable(t))
            nw_ = sum(1 for t in after[c] if t in new and O.info[t]['era'] == ei and O.buildable(t))
            cells.append('%d / +%d / %d' % (lv, nw_, lv + nw_))
            tot[c][0] += lv
            tot[c][1] += nw_
        p('| %s | %s |' % (O.ERA_NAME[et], ' | '.join(cells)))
    p('| all three | %s |' % ' | '.join('%d / +%d / %d' % (v[0], v[1], v[0] + v[1]) for v in tot.values()))
    p('')
    p('Of the three eras, National / World Wonders (live -> after):')
    for c in after:
        def cnt(sset, cls):
            return sum(1 for t in sset if O.info[t]['era'] >= O.eras.index('C2C_ERA_NANOTECH') and O.buildable(t)
                       and O.info[t]['cls'] == cls)
        p('* %s: NW %d -> %d, WW %d -> %d' % (names[c], cnt(live_can[c], 'NW'), cnt(after[c], 'NW'),
                                               cnt(live_can[c], 'WW'), cnt(after[c], 'WW')))
    deep_any = O.city_set('deep_any')      # a deep-space city with some body in reach (upper bound)
    lost = sorted(t for t in new if t not in after['cislunar'] and t not in after['deep_open'] and t not in deep_any
                  and O.buildable(t))
    p('')
    p('Staged buildings that NO orbital city can build by these rules (cislunar, open space, or a deep-space city with any body in reach): %d%s' % (
        len(lost), (' - ' + ', '.join(lost[:20]) + (' ...' if len(lost) > 20 else '')) if lost else ''))
    p('')

    # ---------------------------------------------------------------- 5. summed effects against the live yardstick
    # the same sums as research\coordinator\live_sums_r9.py (CommerceChanges, YieldChanges, CommerceModifiers,
    # YieldModifiers, per-citizen x100, iHappiness, iHealth, iDefense), for the live late buildings of the city and for
    # the staged round-9 buildings it can hold; guide 5 "the test that decides"
    CK = ['gold', 'research', 'culture', 'espionage']
    YK = ['food', 'production', 'commerce']
    late = [O.eras.index(e) for e in ('C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN', 'C2C_ERA_GALACTIC')]

    def vals(r, tag, leaf):
        e = r.tags.get(tag)
        if e is None:
            return []
        res = []
        for c in e:
            if isinstance(c.tag, str) and M.ln(c) == leaf:
                try:
                    res.append(int((c.text or '0').strip() or 0))
                except ValueError:
                    res.append(0)
        return res

    def sums_of(types):
        sm = collections.Counter()
        for t in types:
            r = O.info[t]['r']
            for k, v in zip(CK, vals(r, 'CommerceChanges', 'iCommerce')):
                sm[k] += v
            for k, v in zip(YK, vals(r, 'YieldChanges', 'iYield')):
                sm[k] += v
            for k, v in zip(CK, vals(r, 'CommerceModifiers', 'iCommerce')):
                sm[k + ' percent'] += v
            for k, v in zip(YK, vals(r, 'YieldModifiers', 'iYield')):
                sm[k + ' percent'] += v
            for k, v in zip(CK, vals(r, 'CommercePerPopChanges', 'iCommerce')):
                sm[k + ' per citizen x100'] += v
            for k, v in zip(YK, vals(r, 'YieldPerPopChanges', 'iYield')):
                sm[k + ' per citizen x100'] += v
            for tag, k in (('iHappiness', 'happiness'), ('iHealth', 'health'), ('iDefense', 'defense')):
                try:
                    sm[k] += int(O.T(r, tag, '0') or 0)
                except ValueError:
                    pass
        return sm
    p('## 5. The deciding test (guide 5): staged round 9 against the live late buildings of the same city')
    p('')
    p('Live = player-built buildings of Nanotech-Stellar the city can hold today (as live_sums_r9.py, all classes); '
      'r9 = the staged round-9 buildings it can hold. Budget (guide 5): research, gold, production at most half of '
      'live; culture, happiness, health about as much as live; food: at most 15 citizens on the ceiling. A value at '
      '340 citizens adds the per-citizen hundredths x 3.4.')
    p('')
    for city in ('cislunar', 'deep_open'):
        live_t = [t for t in O.live if O.info[t]['era'] in late and t in live_can[city]]
        new_t = [t for t in new if t in after[city] and O.buildable(t) and O.info[t]['era'] in late]
        L, N = sums_of(live_t), sums_of(new_t)
        p('### %s (live %d buildings, round 9 %d)' % (names[city], len(live_t), len(new_t)))
        p('')
        p('| effect | live | r9 | r9 / live | at 340 citizens: live / r9 | budget |')
        p('|---|---|---|---|---|---|')
        budget = {'research': 'half', 'gold': 'half', 'production': 'half', 'culture': 'about equal',
                  'happiness': 'about equal', 'health': 'about equal', 'food': '15 citizens'}
        for k in ['research', 'gold', 'production', 'culture', 'espionage', 'commerce', 'food', 'happiness', 'health',
                  'defense']:
            lv, nv = L[k], N[k]
            lpp, npp = L[k + ' per citizen x100'], N[k + ' per citizen x100']
            l340, n340 = lv + lpp * 340 // 100, nv + npp * 340 // 100
            if not (lv or nv or lpp or npp):
                continue
            ratio = ('%.2f' % (float(n340) / l340)) if l340 else '-'
            flag = ''
            if budget.get(k) == 'half' and l340 and n340 > 0.5 * l340:
                flag = ' OVER'
            p('| %s | %+d | %+d | %s | %+d / %+d | %s%s |' % (k, lv, nv, ratio, l340, n340, budget.get(k, '-'), flag))
        for k in ['research', 'gold', 'culture', 'espionage', 'production', 'commerce', 'food']:
            lv, nv = L[k + ' percent'], N[k + ' percent']
            if lv or nv:
                p('| %s percent | %+d | %+d | %s | | |' % (k, lv, nv, ('%.2f' % (float(nv) / lv)) if lv else '-'))
        p('')
    p('Food: every food of round 9 is judged by validate_r9.py R9-E8; the ceiling (+15 citizens at most) is by review '
      'in the game test.')
    p('')
    text = '\n'.join(out) + '\n'
    print(text)
    if '--out' in argv:
        fp = argv[argv.index('--out') + 1]
        io.open(fp, 'w', encoding='utf-8', newline='\n').write(text)
        print('wrote %s' % fp)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
