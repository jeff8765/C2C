# -*- coding: utf-8 -*-
"""freeze_selftest.py - negative tests of the round-7 freeze and of the round-8 rules added to the weave tool.

    python freeze_selftest.py        (profile r8; reads content\\r8\\TECH_PLAN_R8.tsv, writes nothing)

Every test changes an IN-MEMORY copy of the plan and asks the tool's own functions whether they notice.
"""
from __future__ import print_function
import collections
import os
import sys

os.environ['HZ_WEAVE_PROFILE'] = 'r8'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import techweave as tw  # noqa: E402

results = []


def ok(cond, what, detail=''):
    results.append(cond)
    print('%s  %s%s' % ('ok  ' if cond else 'FAIL', what, ('  [' + detail + ']') if detail and not cond else ''))


def fresh():
    return tw.load_plan()


def main():
    before = tw.load_graph()
    base = fresh()
    ok(not tw.frozen_violations(base), 'baseline: the plan\'s %d round-7 rows equal r7_frozen\\TECH_PLAN_R7.tsv' % len(base))

    p = fresh()
    p[5].x += 3
    ok(not tw.frozen_violations(p), 'x_new of a round-7 row may change (columns inserted to its left)')

    for field, change in (('and', lambda n: n.ands.append('TECH_AGRICULTURE')),
                          ('or', lambda n: n.ors.__setitem__(0, 'TECH_AGRICULTURE')),
                          ('required_by', lambda n: n.req.append(('TECH_WRITING', 'c', None))),
                          ('cost', lambda n: setattr(n, 'cost', n.cost + 1)),
                          ('cost_col', lambda n: setattr(n, 'cost_col', n.cost_col + 1)),
                          ('y', lambda n: setattr(n, 'y', n.y + 2)),
                          ('name', lambda n: setattr(n, 'name', n.name + ' II')),
                          ('note', lambda n: setattr(n, 'note', n.note + '.'))):
        p = fresh()
        change(p[10])
        v = tw.frozen_violations(p)
        ok(any(('%s is' % field) in x for x in v), 'a changed %s of a round-7 row is a violation' % field, '; '.join(v[:2]))

    p = fresh()
    gone = p.pop(20).type
    v = tw.frozen_violations(p)
    ok(any(gone in x and 'missing' in x for x in v), 'a round-7 Type missing from the plan is a violation')

    p = fresh()
    p[30].round = 8
    v = tw.frozen_violations(p)
    ok(any('round-7 Type' in x for x in v), 'a round-7 Type marked round 8 is a violation')

    p = fresh()
    p[40].type = p[40].type + '_X'
    v = tw.frozen_violations(p)
    ok(any('missing' in x for x in v) and any('no such Type' in x for x in v), 'a renamed round-7 Type is a violation')

    # the cost rule of an inserted column that shares its gap with a round-7 column
    inserted, notes = tw.load_columns()
    fr = tw.load_columns.frozen
    c7 = tw.Columns(before, inserted, fr)
    a = 25
    x7 = [x for aa, k, m, x in c7.ins if aa == a][0]
    cost7 = c7.cost_of(x7)[0]
    c8 = tw.Columns(before, inserted + [a], fr)
    xs = [x for aa, k, m, x in c8.ins if aa == a]
    cost_r7, cost_r8 = c8.cost_of(xs[0])[0], c8.cost_of(xs[1])[0]
    right = c8.cost_of(xs[1] + 1)[0]
    ok(cost_r7 == cost7 and cost7 < cost_r8 < right,
       'a round-8 column after old %d keeps round 7\'s "%d+" at %d and gets %d (< %d, the next old column)'
       % (a, a, cost7, cost_r8, right), '%s %s %s %s' % (cost7, cost_r7, cost_r8, right))
    c8u = tw.Columns(before, inserted + [a])           # without the freeze: round 7's rule would re-price round 7
    ok(c8u.cost_of(xs[0])[0] != cost7, 'without the freeze round 7\'s column would be re-priced (%d -> %d): the freeze is '
       'needed' % (cost7, c8u.cost_of(xs[0])[0]))

    # form n: a round-8 tech that requires a round-7 tech needs no entry in the frozen round-7 row
    plan = fresh()
    cols = tw.Columns(before, inserted, fr)
    r7t = plan[0]
    n = tw.NewTech()
    n.thread, n.type, n.name, n.era, n.gera = 'XX', 'TECH_HZ_SELFTEST_R8', 'Selftest Eight', r7t.era, r7t.gera
    n.x, n.y, n.cost, n.cost_col = r7t.x + 1, 1, r7t.cost, r7t.cost_col
    n.ors, n.ands, n.req, n.note, n.round = [r7t.type], [], [], '', 8
    after, errs = tw.expected_after(before, plan + [n], cols)
    ok(not [e for e in errs if 'TECH_HZ_SELFTEST_R8' in e], 'a round-8 tech may require a round-7 tech without a form-n entry '
       'in the round-7 row', '; '.join(errs[:2]))
    plan = fresh()
    n2 = [m for m in plan if plan[0].type not in m.ors + m.ands and m.type != plan[0].type][0]
    n2.ands = n2.ands + [plan[0].type]
    after, errs = tw.expected_after(before, plan, cols)
    ok(any('required_by' in e for e in errs), 'a round-7 tech that gains a round-7 prerequisite still needs its form-n '
       'entry (the old rule holds inside round 7)')

    print('freeze_selftest: %d of %d passed' % (sum(results), len(results)))
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(main())
