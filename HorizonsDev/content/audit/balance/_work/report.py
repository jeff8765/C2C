# -*- coding: utf-8 -*-
"""Writes the summary tables that BALANCE_AUDIT.md quotes (called by audit_values.py; not run alone):
    _work/report_numbers.md     every table and count of the report, regenerated each run
    fix_proposal.tsv            the proposed rule per building of ours (RAISE / CUT / MERGE / RETIRE / FIX-NEGATIVE)
    value_by_tag.tsv            value per XML tag: our content vs core (join key for ai_tag_coverage.tsv)
"""
import collections
import io
import os

import audit_values as A

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
CLASSES = ('ordinary', 'national wonder', 'world wonder')
FLAGS = ('FOR-SHOW', 'DOMINATED', 'NET-NEGATIVE', 'NEAR-DUPLICATE', 'OVERPOWERED', 'UNMODELLED', 'SHORT-LIVED',
         'OBSOLETE-ON-ARRIVAL')
SANITY = ['BUILDING_ROCK_GATHERER', 'BUILDING_HZ_OLDUVAI_GORGE', 'BUILDING_GRANARY', 'BUILDING_FORGE', 'BUILDING_MARKET',
          'BUILDING_LIBRARY', 'BUILDING_UNIVERSITY', 'BUILDING_FACTORY', 'BUILDING_HOSPITAL', 'BUILDING_POLICE_STATION',
          'BUILDING_PYRAMIDS', 'BUILDING_THE_GREAT_LIBRARY']


def median(xs):
    xs = sorted(xs)
    if not xs:
        return None
    n = len(xs)
    return xs[n // 2] if n % 2 else 0.5 * (xs[n // 2 - 1] + xs[n // 2])


def fmt(x, d=1):
    return '-' if x is None else ('%.*f' % (d, x))


def group_key(r):
    if r['origin'] == 'FutureBuildings':
        return 'FutureBuildings'
    if r['origin'].startswith('Horizons'):
        return 'Horizons r%s' % r['origin'].split('-')[1][1:]
    return 'core'


def table(head, rows):
    out = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    for r in rows:
        out.append('| ' + ' | '.join(str(x) for x in r) + ' |')
    return '\n'.join(out)


def flag_row(label, rs):
    n = len(rs)
    c = collections.Counter(f for r in rs for f in r['flags'])
    pct = [r['pct'] for r in rs if r.get('pct') is not None]
    return [label, n, fmt(median(pct), 0)] + ['%d (%d%%)' % (c[f], round(100.0 * c[f] / n)) if n else '-' for f in FLAGS]


def sensitivity(rows, s):
    """FOR-SHOW share of ours / core when every property part is multiplied by s (peers recomputed)"""
    def v_of(r):
        return r['v'] - (1 - s) * sum(v for k, v in r['parts'].items() if k in A.PROP_TAGS)
    base = collections.defaultdict(set)
    for r in rows:
        if r['origin'] == 'core' and not r['xr'] and '_CULTURE_' not in r['type'] and r['cls'] in CLASSES \
                and r['per1000'] is not None and A.on_house_rule(r):
            base[(r['cls'], r['e'])].add((round(1000.0 * v_of(r) / r['icost'], 2), r['icost']))
    base = {k: sorted(x[0] for x in v) for k, v in base.items()}
    res = {}
    for grp in ('ours', 'core'):
        rs = [r for r in rows if r['cls'] in CLASSES and r['per1000'] is not None and
              ((r['origin'] != 'core') == (grp == 'ours'))]
        n = 0
        for r in rs:
            vals, span = A.peer_list(base, r['cls'], r['e'])
            v = v_of(r)
            if (1000.0 * v / r['icost'] < A.q(vals, 0.25) or v <= 0.05 * A.U[r['e']]) and not r['unmod']:
                n += 1
        res[grp] = (n, len(rs))
    return res


def proposals(rows):
    """one rule per building of ours (first that applies)"""
    out = []
    dup_groups = []
    seen = set()
    for r in rows:
        if r['origin'] == 'core' or r['cls'] not in CLASSES or r.get('pct') is None:
            continue
        f = set(r['flags'])
        target = None
        if 'NEAR-DUPLICATE' in f and r['type'] not in seen:
            grp = [r['type']] + [x for x in r.get('dups', [])]
            seen.update(grp)
            dup_groups.append(sorted(grp))
        if 'UNMODELLED' in f and 'FOR-SHOW' not in f and 'OVERPOWERED' not in f and 'NET-NEGATIVE' not in f:
            continue
        if 'FOR-SHOW' in f and 'DOMINATED' in f:
            rule = 'RETIRE-OR-MERGE'
            note = 'weak and an earlier, cheaper building (%s) already gives every one of its benefits' % r.get('dominated_by')
        elif 'NET-NEGATIVE' in f:
            rule = 'FIX-NEGATIVE'
            neg = sorted([(k, v) for k, v in r['parts'].items() if v < 0], key=lambda kv: kv[1])[:2]
            note = 'costs more than it gives; largest drains: ' + ', '.join('%s %.1f' % kv for kv in neg)
            target = r['p50']
        elif 'FOR-SHOW' in f:
            rule = 'RAISE'
            note = 'below the 25th percentile of its core peers: raise its own effects to the core era median'
            target = r['p50']
        elif 'OVERPOWERED' in f:
            rule = 'CUT'
            note = 'above the 95th percentile of its core peers: cut to the core 75th percentile (or accept as a showpiece)'
            target = None
        elif 'NEAR-DUPLICATE' in f:
            rule = 'MERGE'
            note = 'same effect profile within 10 %% as %s' % ','.join(r.get('dups', [])[:3])
        else:
            continue
        tgt = target
        if rule == 'CUT':
            vals, span = A.peer_list(PEERS, r['cls'], r['e'])
            tgt = A.q(vals, 0.75)
        gap = (tgt * r['icost'] / 1000.0 - r['v']) if tgt is not None else None
        out.append(dict(r=r, rule=rule, note=note, target=tgt, gap=gap))
    return out, dup_groups


PEERS = None


def main(g, rows, base):
    global PEERS
    PEERS = base
    L = []
    w = L.append
    ours = [r for r in rows if r['origin'] != 'core']
    ours_b = [r for r in ours if r['cls'] in CLASSES]
    core_b = [r for r in rows if r['origin'] == 'core' and r['cls'] in CLASSES and '_CULTURE_' not in r['type']]
    w('# Numbers of the balance audit (generated by _work/audit_values.py - do not edit)\n')
    cls_c = collections.Counter((group_key(r) if r['origin'] == 'core' else ('ours'), r['cls']) for r in rows)
    w('## Census by class\n')
    w(table(['class', 'core', 'ours (FutureBuildings + Horizons)'],
            [[c, cls_c[('core', c)], cls_c[('ours', c)]] for c in CLASSES + ('team project', 'marker-trophy-unbuildable')]))
    w('\nCulture-unit buildings (core, `_CULTURE_`): %d, kept out of every baseline.\n'
      % sum(1 for r in rows if '_CULTURE_' in r['type']))
    up = collections.Counter()
    for r in rows:
        if r['cls'] in CLASSES and r['upkeep'] > 0:
            up['core' if r['origin'] == 'core' else 'ours'] += 1
    w('Buildings with gold upkeep (negative CommerceChanges gold): core %d, ours %d.\n' % (up['core'], up['ours']))
    why = collections.Counter()
    for r in ours_b:
        if 'UNMODELLED' in r['flags']:
            for x in r['unmod']:
                why[x.split(' of ')[0].split(' needed')[0].split(':')[0] if not x.startswith(('prerequisite', 'supplies'))
                    else x.split(' ')[0]] += 1
    w('UNMODELLED reasons among our flagged buildings (a building can have several): ' +
      ', '.join('%s %d' % kv for kv in why.most_common(25)) + '\n')
    w('## Sanity check\n')
    by = {r['type']: r for r in rows}
    srows = []
    for t in SANITY:
        r = by.get(t)
        if r is None:
            continue
        srows.append([t.replace('BUILDING_', ''), r['origin'], r['cls'], A.ERA_SHORT[r['e']], r['icost'], fmt(r['v']),
                      fmt(r['per1000']), fmt(r.get('pct'), 0), ','.join(r['flags']) or '-', 'XR' if r['xr'] else '',
                      '; '.join('%s %.1f' % kv for kv in sorted(r['parts'].items(), key=lambda kv: -abs(kv[1]))[:3])])
    w(table(['building', 'origin', 'class', 'era', 'iCost', 'value/turn', 'per 1000', 'pct', 'flags', 'XR', 'main parts'],
            srows))
    w('\n## Core baseline (value per 1,000 iCost; core peers on the house cost rule, XR-rewritten and culture-unit buildings excluded, clones once)\n')
    brows = []
    for cls in CLASSES:
        for e in range(13):
            vals = base.get((cls, e), [])
            if vals:
                brows.append([cls, A.ERA_SHORT[e], len(vals), fmt(A.q(vals, .25)), fmt(A.q(vals, .5)), fmt(A.q(vals, .75)),
                              fmt(A.q(vals, .95))])
    w(table(['class', 'era', 'n', 'p25', 'median', 'p75', 'p95'], brows))
    head = ['group', 'n', 'median pct'] + list(FLAGS)
    w('\n## Flags by content group\n')
    grs = collections.defaultdict(list)
    for r in rows:
        if r['cls'] in CLASSES and '_CULTURE_' not in r['type']:
            grs[group_key(r)].append(r)
    order = ['core', 'FutureBuildings'] + sorted(k for k in grs if k.startswith('Horizons'))
    w(table(head, [flag_row(k, grs[k]) for k in order] + [flag_row('ALL OURS', ours_b)]))
    w('\n## Where buildings fall among their core peers (quartiles of value per 1000)\n')
    qrows = []
    for k in order + ['ALL OURS']:
        rs = ours_b if k == 'ALL OURS' else grs[k]
        ps = [r['pct'] for r in rs if r.get('pct') is not None and '_CULTURE_' not in r['type']]
        n = float(len(ps)) or 1.0
        qrows.append([k, len(ps)] + ['%.0f%%' % (100.0 * sum(1 for p in ps if lo <= p < hi) / n)
                                     for lo, hi in ((0, 25), (25, 50), (50, 75), (75, 101))])
    w(table(['group', 'n', 'below core p25', 'p25-median', 'median-p75', 'above p75'], qrows))
    w('\n## Flags of our content by class\n')
    w(table(head, [flag_row(c, [r for r in ours_b if r['cls'] == c]) for c in CLASSES] +
            [flag_row('core ' + c, [r for r in core_b if r['cls'] == c]) for c in CLASSES]))
    w('\n## Flags of our content by era\n')
    w(table(head, [flag_row(A.ERA_SHORT[e], [r for r in ours_b if r['e'] == e]) for e in range(13)
                   if any(r['e'] == e for r in ours_b)]))
    w('\n## Batches with the most FOR-SHOW buildings (ours, at least 5 buildings)\n')
    bb = collections.defaultdict(list)
    for r in ours_b:
        bb[r['origin']].append(r)
    worst = sorted([k for k in bb if len(bb[k]) >= 5],
                   key=lambda k: -sum(1 for r in bb[k] if 'FOR-SHOW' in r['flags']) / float(len(bb[k])))[:20]
    w(table(head, [flag_row(k, bb[k]) for k in worst]))
    w('\n## Worst offenders: FOR-SHOW of ours, lowest value per 1000 relative to the peer median\n')
    fs = [r for r in ours_b if 'FOR-SHOW' in r['flags']]
    fs.sort(key=lambda r: (r['per1000'] / r['p50']) if r['p50'] and r['p50'] > 0 else r['per1000'])
    w(table(['type', 'name', 'origin', 'class', 'era', 'iCost', 'value/turn', 'per 1000', 'peer median', 'flags', 'main parts'],
            [[r['type'], r['name'], r['origin'], r['cls'], A.ERA_SHORT[r['e']], r['icost'], fmt(r['v']), fmt(r['per1000']),
              fmt(r['p50']), ','.join(r['flags']),
              '; '.join('%s %.1f' % kv for kv in sorted(r['parts'].items(), key=lambda kv: -abs(kv[1]))[:3])]
             for r in fs[:40]]))
    w('\n## OVERPOWERED of ours (above the core 95th percentile)\n')
    op = sorted([r for r in ours_b if 'OVERPOWERED' in r['flags']], key=lambda r: -r['per1000'] / max(r['p95'], 0.01))
    w(table(['type', 'name', 'origin', 'class', 'era', 'iCost', 'value/turn', 'per 1000', 'peer p95', 'main parts'],
            [[r['type'], r['name'], r['origin'], r['cls'], A.ERA_SHORT[r['e']], r['icost'], fmt(r['v']), fmt(r['per1000']),
              fmt(r['p95']), '; '.join('%s %.1f' % kv for kv in sorted(r['parts'].items(), key=lambda kv: -abs(kv[1]))[:3])]
             for r in op]))
    w('\n## NET-NEGATIVE of ours\n')
    nn = sorted([r for r in ours_b if 'NET-NEGATIVE' in r['flags']], key=lambda r: r['v'])
    w(table(['type', 'name', 'origin', 'class', 'era', 'iCost', 'value/turn', 'upkeep', 'main parts'],
            [[r['type'], r['name'], r['origin'], r['cls'], A.ERA_SHORT[r['e']], r['icost'], fmt(r['v']), r['upkeep'],
              '; '.join('%s %.1f' % kv for kv in sorted(r['parts'].items(), key=lambda kv: -abs(kv[1]))[:3])] for r in nn]))
    # patterns: the single-part profiles of FOR-SHOW buildings
    w('\n## Patterns among FOR-SHOW buildings of ours (by the parts that carry their value)\n')
    pat = collections.defaultdict(list)
    for r in fs:
        prof = tuple(sorted(k for k, v in r['parts'].items() if abs(v) >= 0.15 * max(abs(x) for x in r['parts'].values())))
        pat[prof].append(r)
    prow = []
    for prof, rs in sorted(pat.items(), key=lambda kv: -len(kv[1]))[:20]:
        rounds = collections.Counter(group_key(r) for r in rs)
        prow.append([' + '.join(prof) or '(nothing)', len(rs), ', '.join('%s %d' % kv for kv in rounds.most_common(4)),
                     fmt(median([r['icost'] for r in rs]), 0), fmt(median([r['v'] for r in rs])),
                     fmt(median([r['per1000'] for r in rs])), fmt(median([r['p50'] for r in rs]))])
    w(table(['parts that carry the value', 'n', 'where', 'median iCost', 'median value/turn', 'median per 1000',
             'median peer median'], prow))
    # dominators
    w('\n## Who dominates (DOMINATED buildings of ours, by the dominating building\'s kind)\n')
    dk = collections.Counter()
    for r in ours_b:
        if 'DOMINATED' in r['flags']:
            o = by.get(r.get('dominated_by'))
            if o is None:
                continue
            dk['ours' if o['origin'] != 'core' else ('core rewritten by XR' if o['xr'] else 'core')] += 1
    w(table(['dominated by', 'n'], [[k, v] for k, v in dk.most_common()]))
    top_dom = collections.Counter(r.get('dominated_by') for r in ours_b if 'DOMINATED' in r['flags'])
    w('\nMost frequent dominators: ' + ', '.join('%s %d' % kv for kv in top_dom.most_common(12)) + '\n')
    w('\nExamples (ours dominated, the dominating building available at the same or an earlier column, no more '
      'requirements, cost <=, every benefit >=):\n')
    ex = sorted([r for r in ours_b if 'DOMINATED' in r['flags']], key=lambda r: -r['icost'])
    exrows = []
    for r in ex[::max(1, len(ex) // 15)][:15]:
        o = by[r['dominated_by']]
        exrows.append([r['type'], r['origin'], A.ERA_SHORT[r['e']], r['x'], r['icost'], fmt(r['v']), o['type'],
                       o['origin'], o['x'], o['icost'], fmt(o['v'])])
    w(table(['ours', 'origin', 'era', 'col', 'iCost', 'value', 'dominated by', 'origin', 'col', 'iCost', 'value'], exrows))
    # sensitivity
    w('\n## Sensitivity: FOR-SHOW (not UNMODELLED) share when property values are scaled\n')
    srows = []
    for s in (0.0, 0.5, 1.0, 2.0):
        res = sensitivity(rows, s)
        srows.append(['x%.1f' % s] + ['%d of %d (%.0f%%)' % (n, t, 100.0 * n / t) for n, t in (res['ours'], res['core'])])
    w(table(['property weight', 'ours', 'core'], srows))
    share_p = sum(sum(v for k, v in r['parts'].items() if k in A.PROP_TAGS and v > 0) for r in ours_b)
    share_t = sum(sum(v for k, v in r['parts'].items() if v > 0) for r in ours_b)
    w('\nProperties carry %.0f %% of the positive value of our buildings.\n' % (100.0 * share_p / max(share_t, 1e-9)))
    # proposals
    props, dup_groups = proposals(rows)
    c = collections.Counter(p['rule'] for p in props)
    w('\n## Proposed rules (first rule that applies per building of ours)\n')
    rrows = []
    for rule in ('RAISE', 'FIX-NEGATIVE', 'RETIRE-OR-MERGE', 'CUT', 'MERGE'):
        ps = [p for p in props if p['rule'] == rule]
        cls = collections.Counter(p['r']['cls'] for p in ps)
        gaps = [p['gap'] for p in ps if p['gap'] is not None]
        rrows.append([rule, len(ps), ', '.join('%s %d' % kv for kv in cls.most_common()),
                      fmt(sum(gaps), 0) if gaps else '-'])
    w(table(['rule', 'buildings', 'by class', 'sum of value change per turn (era units)'], rrows))
    cut_ex = [p['gap'] for p in props if p['rule'] == 'CUT' and p['gap'] is not None
              and not any(('-%s' % b) in p['r']['origin'] for b in ('OH', 'OW'))]
    w('\nCUT without the round-3 megacity cores and orbital wonders (batches OH / OW, valued at 300 citizens): %d '
      'buildings, %.0f value per turn.\n' % (len(cut_ex), sum(cut_ex)))
    w('\nNEAR-DUPLICATE groups: %d (%d buildings). Largest: %s\n' % (
        len(dup_groups), sum(len(x) for x in dup_groups),
        '; '.join('[' + ', '.join(x[:4]) + (' ...' if len(x) > 4 else '') + ']' for x in
                  sorted(dup_groups, key=len, reverse=True)[:6])))
    # preview of the join with the ai agent's table (the coordinator owns the real join)
    cov = os.path.join(OUT, '..', 'ai', 'ai_tag_coverage.tsv')
    if os.path.isfile(cov):
        st = {}
        for line in io.open(cov, encoding='utf-8').read().splitlines()[1:]:
            p = line.split('\t')
            if len(p) > 1:
                st[p[0]] = p[1]
        agg = collections.defaultdict(lambda: [0.0, 0.0])
        for r in rows:
            if r['cls'] not in CLASSES or '_CULTURE_' in r['type']:
                continue
            for k, v in r['parts'].items():
                if v > 0:
                    agg[st.get(k, 'not in the table')][0 if r['origin'] != 'core' else 1] += v
        to = sum(a[0] for a in agg.values()) or 1.0
        tc = sum(a[1] for a in agg.values()) or 1.0
        w('\n## Preview: positive modelled value by the AI status of its tag (ai/ai_tag_coverage.tsv as read now)\n')
        w(table(['AI status of the tag', 'share of our value', 'share of core value'],
                [[k, '%.1f%%' % (100.0 * a[0] / to), '%.1f%%' % (100.0 * a[1] / tc)]
                 for k, a in sorted(agg.items(), key=lambda kv: -kv[1][0])]))
        miss = collections.Counter()
        for r in ours_b:
            for k, v in r['parts'].items():
                if v > 0 and st.get(k) in ('IGNORED', 'PARTIAL', None):
                    miss[(k, st.get(k, 'not in the table'))] += v
        w('\nLargest value of ours in tags the AI ignores or only partly scores: ' +
          ', '.join('%s (%s) %.0f' % (k[0], k[1], v) for k, v in miss.most_common(10)) + '\n')
    io.open(os.path.join(HERE, 'report_numbers.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
    pl = ['type\tname\torigin\tclass\tera\ticost\tvalue_per_turn\tvalue_per_1000h\trule\ttarget_per_1000h\tvalue_change_per_turn\tnote']
    for p in sorted(props, key=lambda p: (p['rule'], p['r']['origin'], p['r']['type'])):
        r = p['r']
        pl.append('\t'.join([r['type'], r['name'], r['origin'], r['cls'], A.ERA_SHORT[r['e']], str(r['icost']), fmt(r['v'], 2),
                             fmt(r['per1000'], 2), p['rule'], fmt(p['target'], 2), fmt(p['gap'], 2), p['note']]))
    io.open(os.path.join(OUT, 'fix_proposal.tsv'), 'w', encoding='utf-8', newline='\n').write('\n'.join(pl) + '\n')
    # value by tag
    tags = collections.defaultdict(lambda: [0, 0.0, 0, 0.0])
    for r in rows:
        if r['cls'] not in CLASSES or '_CULTURE_' in r['type']:
            continue
        o = r['origin'] != 'core'
        for k, v in r['parts'].items():
            t = tags[k]
            if o:
                t[0] += 1
                t[1] += v
            else:
                t[2] += 1
                t[3] += v
    tot_o = sum(max(t[1], 0) for t in tags.values())
    tot_c = sum(max(t[3], 0) for t in tags.values())
    tl = ['tag\tours_n\tours_value_sum\tours_share_pct\tcore_n\tcore_value_sum\tcore_share_pct']
    for k, t in sorted(tags.items(), key=lambda kv: -abs(kv[1][1])):
        tl.append('%s\t%d\t%.1f\t%.2f\t%d\t%.1f\t%.2f' % (k, t[0], t[1], 100.0 * t[1] / tot_o, t[2], t[3], 100.0 * t[3] / tot_c))
    io.open(os.path.join(OUT, 'value_by_tag.tsv'), 'w', encoding='utf-8', newline='\n').write('\n'.join(tl) + '\n')
    print('report numbers written: %d proposals, %d near-duplicate groups' % (len(props), len(dup_groups)))
