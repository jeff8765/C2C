# -*- coding: utf-8 -*-
"""report_r11.py - writes weave\\plan_by_thread_r11.tsv (for the authors) and weave\\_report_data.txt (numbers for
TECH_WEAVE_REPORT_R11.md) from the built plan, columns.tsv, deviations_r11.tsv and the draft.  Read only otherwise."""
from __future__ import print_function
import collections
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import techweave as tw  # noqa: E402
import weave_conf as conf  # noqa: E402

ERAS = ['ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION', 'NANOTECH',
        'TRANSHUMAN', 'STELLAR']


def main():
    plan = tw.read_tsv(conf.PLAN)
    draft = dict((r['type'], r) for r in tw.read_tsv(conf.R11_DRAFT))
    dev = dict((r['type'], r) for r in tw.read_tsv(conf.DEVIATIONS_R11))
    names = dict((r['type'], r['name']) for r in plan)
    before = tw.load_graph()
    for t, b in before.items():
        names.setdefault(t, b.name)
    r11 = [r for r in plan if r['round'] == '11']
    L = []

    def nm(s):
        return names.get(s, s)
    out = []
    for r in sorted(r11, key=lambda r: (r['thread'], int(r['x_new']), int(r['y']))):
        req = tw.parse_req(r['required_by'])
        out.append({'thread': r['thread'], 'type': r['type'], 'name': r['name'], 'era': r['era'], 'x_new': r['x_new'],
                    'y': r['y'], 'cost': r['cost'], 'cost_col': r['cost_col'], 'or_prerequisite': nm(r['or']),
                    'and_prerequisites': '; '.join(nm(a) for a in r['and'].split()),
                    'required_by': '; '.join('%s%s' % (nm(s), '' if f == 'c' else ' (%s)' % f) for s, f, p in req),
                    'draft_era': draft[r['type']]['era'], 'why': dev.get(r['type'], {}).get('why', '')})
    tw.write_tsv(os.path.join(HERE, 'plan_by_thread_r11.tsv'),
                 ['thread', 'type', 'name', 'era', 'x_new', 'y', 'cost', 'cost_col', 'or_prerequisite',
                  'and_prerequisites', 'required_by', 'draft_era', 'why'], out)
    # totals
    must = [r for r in draft.values() if r['priority'] == 'must']
    placed = set(r['type'] for r in r11)
    L.append('placed %d: must %d of %d, spare %d' % (len(r11), sum(1 for r in must if r['type'] in placed), len(must),
                                                     sum(1 for t in placed if draft[t]['priority'] != 'must')))
    L.append('dropped: ' + ', '.join('%s (%s %s %s)' % (r['name'], r['batch'], r['era'], r['scout_rank'])
                                     for r in must if r['type'] not in placed))
    th = collections.defaultdict(collections.Counter)
    for r in r11:
        th[r['thread']][r['era']] += 1
    L.append('thread x era: ' + ' '.join(e[:3] for e in ERAS))
    for t in sorted(th):
        c = th[t]
        L.append('%s %s | n=%d eras=%d' % (t, ' '.join('%3d' % c[e] for e in ERAS), sum(c.values()),
                                           sum(1 for e in ERAS if c[e])))
    pe = collections.Counter(r['era'] for r in r11)
    L.append('per era: ' + ' '.join('%s %d' % (e[:3], pe[e]) for e in ERAS))
    moves = [(r['name'], draft[r['type']]['era'][:3], r['era'][:3]) for r in r11 if r['era'] != draft[r['type']]['era']]
    L.append('era moves %d: %s' % (len(moves), '; '.join('%s %s>%s' % m for m in moves)))
    # columns
    cols = tw.read_tsv(conf.COLUMNS)
    L.append('columns (round 11): ' + '; '.join('%s+ x%s %s n=%s cost %s cc %s' % (c['after_old_col'], c['x_new'],
             c['era'][:3], c['n_techs'], c['cost'], c['cost_col']) for c in cols if c.get('round') == '11'))
    # old -> new map at era boundaries (live today -> after)
    b0 = tw.r8_columns(before)
    nc = tw.Columns(before, [int(c['after_old_col']) for c in cols], tw.frozen_layers(cols))
    eb = []
    for old in range(1, nc.max_old_enabled + 1):
        if old > 1 and nc.old_era.get(old) != nc.old_era.get(old - 1):
            eb.append('%s: live %d->%d' % (nc.old_era[old][:3], b0.new_x(old), nc.new_x(old)))
    L.append('era starts: ' + '; '.join(eb) + '; last enabled column %d -> %d' % (b0.max_new(), nc.max_new()))
    # gained prerequisites
    g = collections.Counter()
    for r in r11:
        for s, f, p in tw.parse_req(r['required_by']):
            if f in ('a', 'b', 'c'):
                g[s] += 1
    ge = collections.Counter()
    for s, n in g.items():
        ge[before[s].era] += 1
    L.append('existing techs gaining a prerequisite: %d (%s); with two: %s' % (
        len(g), ' '.join('%s %d' % (e[:3], ge[tw.PLAN_ERA.get(e, e)]) for e in ERAS),
        ', '.join(nm(s) for s, n in sorted(g.items()) if n >= 2)))
    nodep = [r['name'] for r in r11 if not [1 for s, f, p in tw.parse_req(r['required_by']) if f in 'abc']]
    L.append('round-11 techs without a direct existing dependent: %d %s' % (len(nodep), nodep[:20]))
    kinds = collections.Counter()
    for r in r11:
        w = dev.get(r['type'], {}).get('why', '')
        if 'LAYOUT arrow' in w:
            kinds['layout'] += 1
        if 'which builds on' in w or 'instead of the frozen' in w:
            kinds['fallback_dep'] += 1
    L.append('layout arrows %d, fallback dependents %d' % (kinds['layout'], kinds['fallback_dep']))
    L.append('layout-sourced: ' + '; '.join('%s<-%s' % (r['name'], nm(r['or'])) for r in r11
                                             if 'LAYOUT arrow' in dev.get(r['type'], {}).get('why', '')))
    # arrows
    xs = dict((r['type'], int(r['x_new'])) for r in plan)
    lens = sorted(((xs[r['type']] - (xs.get(r['or']) or nc.new_x_of(before[r['or']])), r['name'], nm(r['or']))
                   for r in r11), reverse=True)
    L.append('longest arrows: ' + '; '.join('%d %s<-%s' % l for l in lens[:6]))
    with open(os.path.join(HERE, '_report_data.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')
    print('wrote plan_by_thread_r11.tsv (%d rows) and _report_data.txt' % len(out))


if __name__ == '__main__':
    main()
