# -*- coding: utf-8 -*-
"""explore_r11.py - AUTHORING helper: why a draft row finds no cell on the base tree (no round-11 tech placed).

    python explore_r11.py TECH_HZ_X [more types]   per column of the row's era(s): free clean cells, dependents, OR reach
    python explore_r11.py --dep TECH_Y            a core tech as dependent: x, mandatory, AND icons, why not
    python explore_r11.py --col X                 the cells of live column X (tech / hit by which arrow / free)
"""
from __future__ import print_function
import sys
import place_r11 as P
import techweave as tw
import weave_conf as conf
from r11_base import draft_rows, split_names


def main(argv):
    pl = P.Placer()
    rows = dict((r['type'], r) for r in draft_rows())
    pl.draft_by_type = rows
    pl.name_r11 = dict((r['type'], r['type']) for r in rows.values())
    if argv[1] == '--dep':
        for s in argv[2:]:
            a = pl.after[s]
            print(s, 'x', a.x, 'era', a.era, 'mand', s in pl.mand, 'ands', len(pl.ands_now[s]), a.ands, 'ors', a.ors,
                  'prior', s in pl.prior)
        return
    if argv[1] == '--col':
        for xs in argv[2:]:
            x = int(xs)
            print('column', x, pl.cols.label(x), pl.cols.era_of(x), pl.cols.cost_of(x))
            for y in tw.ROWS:
                print('  y%2d %s' % (y, pl.occ.get((x, y)) or ('hit ' + ' '.join('%s>%s' % sd for sd in pl.hit[(x, y)])
                                                               if (x, y) in pl.hit else 'FREE')))
        return
    for t in argv[1:]:
        d = rows[t]
        pre = [pl.res(n) for n in split_names(d['from']) + split_names(d['also'])]
        dts = [pl.res(n) for n in split_names(d['to'])]
        print('%s %s from/also %s to %s' % (t, d['era'], [(p, pl.after[p].x if p in pl.after else '?', p in pl.mand) for p in pre],
                                             [(s, pl.after[s].x if s in pl.after else '?') for s in dts]))
        era = tw.PLAN_ERA.get(d['era'], d['era'])
        for x in range(conf.CUTOFF_COL + 1, pl.maxx + 1):
            if pl.cols.era_of(x) != era or x in pl.gw_cols:
                continue
            free = [y for y in tw.ROWS if (x, y) not in pl.occ and (x, y) not in pl.hit]
            ok = [s for s in dts if s in pl.after and pl.core_dep_ok(s, x)]
            reach = [(pl.after[p].era[:3], x - pl.after[p].x) for p in pre if p in pl.after]
            print('  x%3d %-6s free %-22s deps %-50s reach %s' % (x, pl.cols.label(x), free, ok, reach))


if __name__ == '__main__':
    main(sys.argv)
