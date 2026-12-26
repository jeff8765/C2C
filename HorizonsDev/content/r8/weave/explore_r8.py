# -*- coding: utf-8 -*-
"""explore_r8.py - helper (Stage 2): after the placer has run with the current hand decisions, list for every tech it
could not place the OR sources that still have a geometrically clean free cell (cell free, no arrow through it, the
new arrow crosses nothing and tangles with nothing), with those cells, and the right-hand neighbours that could depend.

    python explore_r8.py [TYPE ...]
"""
from __future__ import print_function
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import place_r8 as P  # noqa: E402
import techweave as tw  # noqa: E402
import weave_conf as conf  # noqa: E402


def lo(pl, d):
    p = pl.res(d['from'])
    return (pl.xof(p) - 6) if p else 0


def main(argv):
    pl = P.Placer()
    draft = [d for d in tw.read_tsv(conf.R8_DRAFT) if not d['thread'].startswith(P.SKIP_THREADS)] + P.leaf_rows()

    def key(d):
        p = pl.res(d['from'])
        return (tw.ERAS.index(tw.PLAN_ERA.get(d['era'], d['era'])), P.OVR.get(d['type'], {}).get('prio', 50),
                pl.xof(p) if p else 0, d['type'])
    for d in sorted(draft, key=key):
        pl.place(d)
    want = set(argv[1:])
    by = dict((d['type'], d) for d in draft)
    fails = [t for t, m in pl.failures] if not want else list(want)
    for t in fails:
        d = by[t]
        era = tw.PLAN_ERA.get(d['era'], d['era'])
        src = collections.defaultdict(list)
        for x in range(1, pl.maxx + 1):
            if x in pl.gw_cols or pl.cols.era_of(x) != era:
                continue
            for y in tw.ROWS:
                if (x, y) in pl.occ or (x, y) in pl.hit:
                    continue
                for dx in range(1, tw.MAX_ARROW + 1):
                    for b in pl.colx.get(x - dx, []) + [k for k, r in pl.placed.items() if r['x'] == x - dx]:
                        if b in pl.after and (b not in pl.mand or pl.after[b].disabled):
                            continue
                        if pl.arrow_bad(b, t, pl.xof(b), pl.yof(b), x, y):
                            continue
                        src[b].append('%d,%d' % (x, y))
        print('== %s (%s, %s) from %s | also %s | to %s' % (d['name'], d['era'], d['thread'], d['from'], d['also'], d['to']))
        print('   ' + '; '.join('%s[%d]' % (pl.nm(b), pl.xof(b)) for b, c in
                                sorted(src.items(), key=lambda kv: pl.xof(kv[0])) if pl.xof(b) >= lo(pl, d)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
