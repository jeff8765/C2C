# -*- coding: utf-8 -*-
"""explore_pools.py ERA [ERA...] - AUTHORING helper: per era, the techs an arrow into the era's round-11 columns can come
from (mandatory, within MAX_ARROW_R11 of the first round-11 column) and the core techs that can take a round-11
prerequisite (mandatory, not gateway / religion / frozen, < 4 AND icons) in the 16 columns after the era's last column,
plus the era's free clean cells.  Output: _pool_<ERA>.txt"""
from __future__ import print_function
import os
import sys
import place_r11 as P
import techweave as tw
import weave_conf as conf
from r11_base import RELIGIONS


def main(argv):
    pl = P.Placer()
    for era_l in argv[1:]:
        era = tw.PLAN_ERA.get(era_l, era_l)
        xs = [x for x in range(conf.CUTOFF_COL + 1, pl.maxx + 1) if pl.cols.era_of(x) == era]
        newx = [x for x in xs if x in pl.r11cols]
        last = max(xs)
        first_new = min(newx) if newx else last
        L = ['era %s columns %d-%d, round-11 columns %s' % (era_l, min(xs), last, newx)]
        L.append('free clean cells: ' + ' '.join('%d:%s' % (x, ','.join(str(y) for y in tw.ROWS if (x, y) not in pl.occ and (x, y) not in pl.hit))
                                                  for x in xs if x not in pl.gw_cols and any((x, y) not in pl.occ and (x, y) not in pl.hit for y in tw.ROWS)))
        L.append('-- sources (x y name type) within %d of x=%d' % (conf.MAX_ARROW_R11, first_new))
        for x in range(max(conf.CUTOFF_COL - 4, first_new - conf.MAX_ARROW_R11), last + 1):
            for t in sorted(pl.colx.get(x, []), key=lambda t: pl.after[t].y):
                if t in pl.mand:
                    a = pl.after[t]
                    L.append('  %3d %2d %-34s %s%s' % (x, a.y, a.name, t, ' (r%d)' % pl.prior[t]['round'] if t in pl.prior else ''))
        L.append('-- dependents (x name type ands) in %d-%d' % (last + 1, last + 18))
        for x in range(last + 1, last + 19):
            for t in sorted(pl.colx.get(x, []), key=lambda t: pl.after[t].y):
                a = pl.after[t]
                if t in pl.mand and t not in pl.prior and t not in tw.GATEWAY_TYPES and t not in RELIGIONS:
                    L.append('  %3d %-34s %-36s ands %d' % (x, a.name, t, len(pl.ands_now[t])))
        with open(os.path.join(P.HERE, '_pool_%s.txt' % era_l), 'w', encoding='utf-8') as f:
            f.write('\n'.join(L) + '\n')
        print(era_l, len(L), 'lines')


if __name__ == '__main__':
    main(sys.argv)
