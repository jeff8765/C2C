# -*- coding: utf-8 -*-
"""selftest_r11.py - single-fault tests of round 11's new rules in `techweave.py check` (and that the old rules still
act on round-11 rows).  Works in memory only: reads the frozen plan and the core snapshot, writes nothing but its log
weave\\selftest_r11_last.txt.

    python selftest_r11.py          prints one line per test and "SELFTEST R11: n of n pass"; exit 1 on any failure

Each NEGATIVE test starts from a plan that passes `check` (the 316 frozen rows, plus - where the test needs one - a
round-11 tech found by search that passes every rule), injects ONE fault, and passes when the expected rule reports
it.  Where the fault unavoidably trips an old rule as well (a column with too few techs, a dependent left of its
prerequisite), the test is DIFFERENTIAL: the same plan is checked with the new rule switched off, and the violations
the rule adds must be exactly the expected ones.
"""
from __future__ import print_function
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ['HZ_WEAVE_PROFILE'] = 'r11'
import techweave as tw          # noqa: E402
import weave_conf as conf       # noqa: E402
import weave_build as wb        # noqa: E402

LOG = os.path.join(HERE, 'selftest_r11_last.txt')
lines = []
results = []
BEFORE = tw.load_graph()
C8ROWS = tw.read_tsv(conf.R8_COLUMNS_FROZEN)
COLS_PREV = [int(r['after_old_col']) for r in C8ROWS]
LAYERS = tw.frozen_layers(C8ROWS)
COLS8 = tw.Columns(BEFORE, COLS_PREV, LAYERS)


def say(s=''):
    lines.append(s)
    print(s)


def make(extra_cols=(), r11=()):
    """-> (plan, cols): the carried rows of rounds 7 + 8 (x_new for the layout with extra_cols) + round-11 rows.
    r11: list of dicts {type, x or slot, y, ors, ands, req, era?}; cost / cost_col from the column rule."""
    cols = tw.Columns(BEFORE, sorted(COLS_PREV + list(extra_cols)), LAYERS)
    probs = []
    prior = wb.carried_rows(BEFORE, COLS8, cols, probs)
    assert not probs, probs
    plan = [wb.to_newtech(t, r, r['round']) for t, r in prior.items()]
    for n, r in zip(plan, prior.values()):
        n.leaf = r['leaf']
    for d in r11:
        n = tw.NewTech()
        n.thread, n.type, n.name = 'RW', d['type'], d.get('name', d['type'].title())
        x = d['x']
        n.x, n.y = x, d['y']
        era = d.get('era') or tw.ERA_LABEL.get(cols.era_of(x), cols.era_of(x))
        n.era = era
        n.gera = tw.PLAN_ERA.get(era, era)
        n.cost, n.cost_col = d.get('cost') or cols.cost_of(x)[0], d.get('cost_col') or cols.cost_of(x)[1]
        n.ors, n.ands, n.req, n.note = list(d['ors']), list(d.get('ands', [])), list(d.get('req', [])), ''
        n.round, n.leaf = conf.CURRENT_ROUND, False
        plan.append(n)
    return plan, cols


def violations(plan, cols, geometry=True):
    after, errors = tw.expected_after(BEFORE, plan, cols)
    rep = tw.Report()
    for e in errors:
        rep.bad('apply', e)
    tw.check_all(BEFORE, after, plan, cols, rep, quiet_geometry=not geometry)
    return rep.violations


def kinds(vs):
    return sorted(set(v.split(']', 1)[0][1:] for v in vs))


def record(name, ok, detail):
    results.append(ok)
    say('%s  %-64s %s' % ('PASS' if ok else 'FAIL', name, detail[:150]))


# ---------------------------------------------------------------------------------------------- fixtures
def installed_after():
    plan, cols = make()
    after, _ = tw.expected_after(BEFORE, plan, cols)
    return plan, cols, after


def find_valid(x_range, source_pred=None, tries=40, label=''):
    """A round-11 tech (dict for make()) in a free, arrow-free cell of an existing column in x_range, its arrow from the
    tech left of it in the same row, required (form c) by a core tech 1-3 columns right of it; passes every rule."""
    plan, cols, after = installed_after()
    pic = tw.Picture(after)
    hit = pic.cells_hit_by_arrows()
    idx = dict((t, i) for i, t in enumerate(after))
    nec = tw.necessary_sets(after, idx)
    cap = nec[tw.CAPSTONE]
    mand = lambda t: (cap >> idx[t]) & 1
    bycell = dict(((a.x, a.y), t) for t, a in after.items() if tw.visible(a))
    gw_cols = set(after[g].x for g in tw.GATEWAY_TYPES if g in after)
    n = 0
    for x in x_range:
        if cols.is_inserted(x) or x in gw_cols or x - 1 in gw_cols:
            continue
        for y in tw.ROWS:
            if (x, y) in bycell or (x, y) in hit:
                continue
            src = bycell.get((x - 1, y))
            if not src or after[src].disabled or not mand(src) or (source_pred and not source_pred(src)):
                continue
            if tw.ERA_LABEL.get(after[src].era, after[src].era) != tw.ERA_LABEL.get(cols.era_of(x), cols.era_of(x)):
                continue
            for dx in (1, 2, 3):
                for yy in tw.ROWS:
                    d = bycell.get((x + dx, yy))
                    if not d or after[d].new or d in tw.GATEWAY_TYPES or not mand(d) or len(after[d].ands) >= tw.MAX_AND:
                        continue
                    if src in after[d].prereqs():
                        continue
                    cand = {'type': 'TECH_HZ_SELFTEST_%s' % label.upper(), 'x': x, 'y': y, 'ors': [src],
                            'req': [(d, 'c', None)]}
                    p2, c2 = make(r11=[cand])
                    n += 1
                    if not violations(p2, c2):
                        return cand
                    if n >= tries:
                        return None
    return None


def main():
    say('selftest_r11 - round 11 rules of techweave.py check (cut-off column %d)' % conf.CUTOFF_COL)
    plan0, cols0 = make()
    v0 = violations(plan0, cols0)
    record('P0 the carried plan alone (= round 8) passes', not v0, '%d violations' % len(v0))

    # ---- fixtures
    V = find_valid(range(40, 100), label='v')
    record('P1 a valid round-11 tech in column > %d passes every rule' % conf.CUTOFF_COL, V is not None,
           'x=%s y=%s OR %s, required by %s' % ((V['x'], V['y'], V['ors'], V['req']) if V else ('-',) * 4))
    r8types = set(n.type for n in plan0 if n.round == 8)
    V8 = find_valid(range(30, 160), source_pred=lambda t: t in r8types, label='v8')
    record('P2 a round-11 tech whose arrow comes from a ROUND-8 tech passes (declared on the round-11 side only)',
           V8 is not None, 'x=%s y=%s OR %s' % ((V8['x'], V8['y'], V8['ors']) if V8 else ('-',) * 3))
    keep = conf.CUTOFF_COL
    conf.CUTOFF_COL = 0
    V24 = find_valid(range(19, keep + 1), label='v24')
    conf.CUTOFF_COL = keep

    # ---- S1: a round-11 tech at column <= cut-off (a fixture that passes every OTHER rule)
    if V24:
        p, c = make(r11=[V24])
        vs = violations(p, c)
        conf.CUTOFF_COL = 0
        voff = violations(p, c)
        conf.CUTOFF_COL = keep
        # its dependent stands at <= 24 as well, so rule 3 (a new prerequisite there) speaks too - both are `cutoff`
        ok = voff == [] and kinds(vs) == ['cutoff'] and any('stands in column %d' % V24['x'] in v for v in vs)
        record('S1 round-11 tech at column %d (<= %d) -> cutoff' % (V24['x'], keep), ok,
               '%d cutoff lines: %s' % (len(vs), vs[0] if vs else 'no violation'))
    else:
        record('S1 round-11 tech at column <= %d -> cutoff' % keep, False, 'no fixture found in columns 19-24')

    # ---- S2: a round-11 column inserted at the Prehistoric end (after old 18 -> live 19 <= 24)
    p, c = make(extra_cols=[18])
    vs = set(violations(p, c))
    conf.CUTOFF_COL = 0
    voff = set(violations(p, c))
    conf.CUTOFF_COL = keep
    added = sorted(vs - voff)
    ok = added and all(v.startswith('[cutoff]') for v in added) and any('no column at or before' in v for v in added) \
        and not (voff - vs)
    record('S2 round-11 column after old 18 (live 19) -> cutoff (columns 1-24 keep numbers)', bool(ok),
           '%d cutoff lines, e.g. %s' % (len(added), [v for v in added if 'no column' in v][:1]))

    # ---- S3: a core tech at column <= 24 gains a round-11 prerequisite (also an order fault: differential)
    if V:
        after = installed_after()[2]
        d24 = [t for t, a in after.items() if not a.disabled and not a.new and 19 <= a.x <= keep
               and t not in tw.GATEWAY_TYPES][0]
        bad = dict(V, req=list(V['req']) + [(d24, 'c', None)])
        p, c = make(r11=[bad])
        vs = set(violations(p, c))
        conf.CUTOFF_COL = 0
        voff = set(violations(p, c))
        conf.CUTOFF_COL = keep
        added = sorted(vs - voff)
        ok = len(added) == 1 and added[0].startswith('[cutoff] %s (column' % d24) and 'gains' in added[0]
        record('S3 core tech %s (column %d) gains a prerequisite -> cutoff' % (d24, after[d24].x), ok,
               added[0] if added else 'nothing added')
    else:
        record('S3 core tech at column <= 24 gains a prerequisite -> cutoff', False, 'no fixture')

    # ---- S4: a round-11 column inside an era (after old 27, Ancient interior)
    p, c = make(extra_cols=[27])
    vs = set(violations(p, c))
    conf.R11_COLUMNS_AT_ERA_ENDS = False
    voff = set(violations(p, c))
    conf.R11_COLUMNS_AT_ERA_ENDS = True
    added = sorted(vs - voff)
    ok = len(added) == 1 and added[0].startswith('[column] round-11 column') and 'inside the ANCIENT era' in added[0]
    record('S4 round-11 column after old 27 (inside the Ancient) -> column', ok, added[0] if added else 'nothing added')

    # ---- S5-S7: the freeze of round 8
    def mutate(fn):
        p, c = make()
        fn(p)
        return violations(p, c, geometry=False)
    r8a = [n for n in plan0 if n.round == 8][0].type
    vs = mutate(lambda p: [n for n in p if n.type == r8a][0].ands.append('TECH_LANGUAGE'))
    record('S5 a round-8 row gains an AND -> frozen', any(v.startswith('[frozen] %s (round 8, frozen): and' % r8a) for v in vs),
           [v for v in vs if v.startswith('[frozen]')][:1].__str__())
    vs = mutate(lambda p: setattr([n for n in p if n.type == r8a][0], 'round', 11))
    record('S6 a round-8 row relabelled round 11 -> frozen', any('is a round-8 Type but its row says round 11' in v for v in vs),
           [v for v in vs if v.startswith('[frozen]')][:1].__str__())
    vs = mutate(lambda p: p.remove([n for n in p if n.type == r8a][0]))
    record('S7 a round-8 row missing -> frozen', any('the round-8 Type %s is missing' % r8a in v for v in vs),
           [v for v in vs if v.startswith('[frozen]')][:1].__str__())
    r7a = [n for n in plan0 if n.round == 7][0].type
    vs = mutate(lambda p: setattr([n for n in p if n.type == r7a][0], 'cost', 1))
    record('S7b a round-7 row with another cost -> frozen (round 7 freeze still in force)',
           any(v.startswith('[frozen] %s (round 7, frozen): cost' % r7a) for v in vs),
           [v for v in vs if v.startswith('[frozen]')][:1].__str__())
    p, c = make(extra_cols=[31])
    fr = tw.frozen_violations(p)
    moved = sum(1 for n, r in zip(p, tw.frozen_rows(conf.R8_PLAN_FROZEN).values()) if str(n.x) != r['x_new'])
    record('P3 x_new of frozen rows may change (a round-11 column after old 31 moves %d rows)' % moved, not fr and moved > 0,
           '%d freeze violations' % len(fr))

    # ---- S8 / S9: round-11 required_by against frozen techs
    if V:
        r8col = [n for n in plan0 if n.round == 8 and n.x > V['x'] + 1 and not n.leaf][0]
        bad = dict(V, req=list(V['req']) + [(r8col.type, 'c', None)])
        p, c = make(r11=[bad])
        vs = violations(p, c, geometry=False)
        record('S8 round-11 required_by names the round-8 tech %s -> frozen' % r8col.type,
               any(v.startswith('[frozen] TECH_HZ_SELFTEST_V: required_by names the round-8 tech') for v in vs),
               [v for v in vs if v.startswith('[frozen]')][:1].__str__())
        # a core tech right of V whose AND list holds a round-8 tech
        after = installed_after()[2]
        tgt = None
        for t, a in after.items():
            if a.new or a.disabled or a.x <= V['x']:
                continue
            r8and = [q for q in a.ands if q in r8types]
            if r8and:
                tgt = (t, r8and[0])
                break
        if tgt:
            bad = dict(V, req=[(tgt[0], 'b', tgt[1])])
            p, c = make(r11=[bad])
            vs = violations(p, c, geometry=False)
            record('S9 round-11 form b takes round-8 %s out of %s -> frozen' % (tgt[1], tgt[0]),
                   any("would take the earlier round's tech %s out of %s" % (tgt[1], tgt[0]) in v for v in vs),
                   [v for v in vs if "would take" in v][:1].__str__())
        else:
            record('S9 round-11 form b takes a round-8 tech out of a core list -> frozen', False, 'no core tech with a round-8 AND')

        # ---- old rules still act on round-11 rows
        def old(name, d, kind, extra_cols=()):
            p, c = make(extra_cols=extra_cols, r11=[d])
            vs = violations(p, c)
            record(name, kind in kinds(vs), str([v for v in vs if v.startswith('[%s]' % kind)][:1]))
        old('O1 two OR prerequisites -> or', dict(V, ors=V['ors'] + ['TECH_LANGUAGE']), 'or')
        far = [t for t, a in after.items() if not a.disabled and not a.new and V['x'] - a.x > conf.MAX_ARROW_R11
               and V['x'] - a.x < 20]
        if far:
            old('O2 arrow longer than %d columns -> arrow' % conf.MAX_ARROW_R11, dict(V, ors=[far[0]]), 'arrow')
        old('O3 required by nothing -> required', dict(V, req=[]), 'required')
        old('O4 wrong cost -> cost', dict(V, cost=7), 'cost')
        occ = [(a.x, a.y) for t, a in after.items() if a.x == V['x'] and tw.visible(a)][0]
        old('O5 an occupied cell -> cell', dict(V, y=occ[1]), 'cell')
        old('O6 row 4 (even) -> cell', dict(V, y=4), 'cell')

    # ---- cost layers: a round-11 column after old 31, right of round 8's '31+'
    c = tw.Columns(BEFORE, sorted(COLS_PREV + [31]), LAYERS)
    x8 = [x for a, k, m, x in c.ins if a == 31 and k == 1][0]
    x11 = [x for a, k, m, x in c.ins if a == 31 and k == 2][0]
    c8, c11, right = c.cost_of(x8)[0], c.cost_of(x11)[0], c.old_cost[32]
    record('P4 cost layers: round 8\'s 31+ keeps %d, round 11\'s 31+2 = %d lies between it and old 32 (%d)' % (c8, c11, right),
           c8 == COLS8.cost_of([x for a, k, m, x in COLS8.ins if a == 31][0])[0] and c8 < c11 < right
           and c.round_of(31, 1) == 8 and c.round_of(31, 2) == 11, 'rounds %s / %s' % (c.round_of(31, 1), c.round_of(31, 2)))
    c = tw.Columns(BEFORE, sorted(COLS_PREV + [70, 70]), LAYERS)
    r8c = [c.cost_of(x)[0] for a, k, m, x in c.ins if a == 70 and k <= 4]
    o8c = [COLS8.cost_of(x)[0] for a, k, m, x in COLS8.ins if a == 70]
    n11 = [c.cost_of(x)[0] for a, k, m, x in c.ins if a == 70 and k > 4]
    record('P5 two round-11 columns after old 70 (round 8 has four there): round 8 keeps %s, round 11 gets %s' % (o8c, n11),
           r8c == o8c and o8c[-1] < n11[0] < n11[1] < c.old_cost[71], '')

    n_ok = sum(1 for r in results if r)
    say('')
    say('SELFTEST R11: %d of %d pass' % (n_ok, len(results)))
    with open(LOG, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
    return 0 if n_ok == len(results) else 1


if __name__ == '__main__':
    sys.exit(main())
