# -*- coding: utf-8 -*-
"""survey_r11.py - capacity of the INSTALLED tech tree (rounds 7 + 8 woven) for round 11, under the tool's rules.

    python survey_r11.py [--cells]      writes weave\\survey_r11.txt (and prints it); --cells adds the free cells

Per era from the Ancient on: live columns; for each column right of the cut-off (live 24) that is not a gateway column
and not the capstone's: free cells (odd rows 1-19 without a visible tech) and CLEAN free cells (no existing arrow passes
through them - a new tech there would be crossed: rule `crossing`).  Then every era END (the only places round 11 may
insert a column): which rows of a column inserted there no arrow would cross, how many arrows cross the boundary,
the arrows into the next era's gateway that each inserted column lengthens by one, and the cost of one, two or three
round-11 columns there (cost layers: right of the round-7 / round-8 columns of that gap).  Also every boundary INSIDE
an era: its clean rows (to show why columns go to era ends).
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

OUT = os.path.join(HERE, 'survey_r11.txt')


def main(argv):
    L = []
    w = L.append
    before = tw.load_graph()
    c8rows = tw.read_tsv(conf.R8_COLUMNS_FROZEN)
    prev = [int(r['after_old_col']) for r in c8rows]
    layers = tw.frozen_layers(c8rows)
    cols = tw.Columns(before, prev, layers)
    probs = []
    prior = wb.carried_rows(before, cols, cols, probs)
    plan = [wb.to_newtech(t, r, r['round']) for t, r in prior.items()]
    after, errs = tw.expected_after(before, plan, cols)
    assert not errs and not probs, (errs[:3], probs[:3])
    pic = tw.Picture(after)
    hit = pic.cells_hit_by_arrows()
    gw_cols = dict((after[g].x, g) for g in tw.GATEWAY_TYPES if g in after)
    cap_x = after[tw.CAPSTONE].x
    er = tw.era_ranges(after)
    eras = [e for e in tw.ERAS if e in er and tw.ERAS.index(e) >= tw.ERAS.index('ANCIENT')]
    lab = lambda e: tw.ERA_LABEL.get(e, e)
    cut = conf.CUTOFF_COL
    w('survey_r11 - the installed tree (%d enabled techs incl. 316 of rounds 7 + 8), %d live columns, cut-off live %d'
      % (sum(1 for a in after.values() if not a.disabled), cols.max_new(), cut))
    w('')
    w('A. free cells per era (columns > %d, without gateway columns and the capstone column %d)' % (cut, cap_x))
    w('era          live cols  usable cols  free cells  clean free  best columns (clean free cells)')
    tot_free = tot_clean = 0
    per_era = collections.OrderedDict()
    for e in eras:
        lo, hi = er[e]
        usable = [x for x in range(max(lo, cut + 1), hi + 1) if x not in gw_cols and x != cap_x]
        free = dict((x, [y for y in tw.ROWS if (x, y) not in pic.cells]) for x in usable)
        clean = dict((x, [y for y in free[x] if (x, y) not in hit]) for x in usable)
        nf, nc = sum(len(v) for v in free.values()), sum(len(v) for v in clean.values())
        tot_free += nf
        tot_clean += nc
        per_era[e] = (lo, hi, nf, nc)
        best = sorted(((len(clean[x]), x) for x in usable if clean[x]), reverse=True)[:6]
        w('%-12s %4d-%-4d %8d %11d %11d   %s' % (lab(e), lo, hi, len(usable), nf, nc,
                                                ' '.join('%d(%d)' % (x, n) for n, x in best)))
        if '--cells' in argv:
            for x in usable:
                if free[x]:
                    w('      x=%-4d [%-5s] free %s' % (x, cols.label(x), ' '.join('%d%s' % (y, '' if y in clean[x] else '*')
                                                                            for y in free[x])))
    w('%-12s %20s %11d %11d' % ('total', '', tot_free, tot_clean))
    w('')
    # era ends
    w('B. era ends (old column a = the era\'s last old column; round 11\'s columns stand right of the earlier rounds\' there)')
    w('era end         after old  live x of 1st new  earlier cols there  clean rows of a new column  arrows crossing  '
      'arrows into the next gateway (length now)  cost 1 / 2 / 3 new columns (left .. right side)')
    ends = []
    for a in range(1, cols.max_old_enabled):
        if cols.old_era.get(a) != cols.old_era.get(a + 1) and cols.old_era.get(a) in eras:
            ends.append(a)
    # the boundary right of the last column of gap a (earlier rounds' columns included)
    for a in ends:
        e = cols.old_era[a]
        nprev = cols.frozen.get(a, 0)
        bx = cols.new_x(a) + nprev                  # last live column left of the boundary
        c2 = tw.Columns(before, sorted(prev + [a]), layers)
        probs2 = []
        prior2 = wb.carried_rows(before, cols, c2, probs2)
        plan2 = [wb.to_newtech(t, r, r['round']) for t, r in prior2.items()]
        after2, e2 = tw.expected_after(before, plan2, c2)
        pic2 = tw.Picture(after2)
        hit2 = pic2.cells_hit_by_arrows()
        nx = bx + 1
        clean_rows = [y for y in tw.ROWS if (nx, y) not in hit2 and (nx, y) not in pic2.cells]
        crossing = [(s, d) for s, d in pic.arrows if after[s].x <= bx < after[d].x]
        nxt = tw.ERAS[tw.ERAS.index(e) + 1]
        g = tw.GATEWAY.get(nxt)
        into = []
        if g and g in after:
            for p in after[g].ors:              # the arrows (OR); AND prerequisites are icons, not arrows
                if after[p].x <= bx:
                    into.append('%s %d' % (p.replace('TECH_', '').lower(), after[g].x - after[p].x))
        if crossing:
            into.append('longest crossing %d' % max(after[d].x - after[s].x for s, d in crossing))
        costs = []
        for m in (1, 2, 3):
            c3 = tw.Columns(before, sorted(prev + [a] * m), layers)
            costs.append('/'.join(str(c3.cost_of(x)[0]) for aa, k, mm, x in c3.ins if aa == a and k > nprev))
        w('%-14s %9d %18d %19d   %-27s %15d  %-42s  %s  (%d .. %d)' % (
            lab(e), a, nx, nprev, ' '.join(map(str, clean_rows)) or '-', len(crossing),
            ', '.join(into) or '-', '  '.join(costs), cols.cost_of(bx)[0], cols.cost_of(bx + 1)[0]))
    w('')
    # interior boundaries right of the cut-off
    w('C. boundaries INSIDE an era right of the cut-off: clean rows a column inserted there would have (rule `column` '
      'forbids them for round 11 anyway)')
    hist = collections.Counter()
    some = []
    for x in range(cut + 1, cols.max_new()):
        oldx = cols.old_by_new.get(x)
        if oldx is None or oldx in ends or cols.old_era.get(oldx) != cols.old_era.get(oldx + 1):
            continue
        # rows an inserted column would see crossed: the generic survey's method (one hypothetical column)
        c2 = tw.Columns(before, sorted(prev + [oldx]), layers)
        probs2 = []
        prior2 = wb.carried_rows(before, cols, c2, probs2)
        plan2 = [wb.to_newtech(t, r, r['round']) for t, r in prior2.items()]
        after2, e2 = tw.expected_after(before, plan2, c2)
        pic2 = tw.Picture(after2)
        hit2 = pic2.cells_hit_by_arrows()
        nx = c2.new_x(oldx) + c2.frozen.get(oldx, 0) + 1
        clean = [y for y in tw.ROWS if (nx, y) not in hit2]
        hist[len(clean)] += 1
        if clean:
            some.append('%d(old %d, %s): %s' % (x, oldx, lab(cols.old_era[oldx]), ' '.join(map(str, clean))))
    w('interior boundaries by number of clean rows: %s' % ', '.join('%d rows: %d' % (k, v) for k, v in sorted(hist.items())))
    for s in some[:30]:
        w('   ' + s)
    w('')
    w('D. cost: an existing column keeps its iCost (old column cost; about +5 percent a column, +20-30 at gateways); an '
      'inserted column after old a costs left * (right/left) ** (k / (f + 1)) for the k-th of f columns of its layer, '
      'left = the last earlier column of the gap (or old a), right = old a + 1 (Columns.cost_of)')
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(L) + '\n')
    print('\n'.join(L))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
