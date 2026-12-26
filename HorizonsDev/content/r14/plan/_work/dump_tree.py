# -*- coding: utf-8 -*-
"""dump_tree.py - the installed tree (generation r12) as the weave copy in wv\\r12x\\weave sees it.
python dump_tree.py cols LO HI     per column: era, cost, techs (row:name), free rows (* = an arrow passes)
python dump_tree.py tech NAME...   prerequisites and dependents of techs whose Type or name contains NAME
python dump_tree.py hit LO HI      crossed free cells with the arrows through them
Read only; writes nothing."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, 'wv', 'r12x', 'weave')
sys.path.insert(0, W)
os.chdir(W)
import techweave as tw


def load():
    before, plan, cols, notes = tw.load_all()
    after, errors = tw.expected_after(before, plan, cols)
    return before, plan, cols, after


def main(a):
    before, plan, cols, after = load()
    vis = dict((t, x) for t, x in after.items() if tw.visible(x))
    pic = tw.Picture(after)
    hit = pic.cells_hit_by_arrows()
    if a[0] == 'cols':
        lo, hi = int(a[1]), int(a[2])
        for x in range(lo, hi + 1):
            ts = sorted((t.y, t.name) for t in vis.values() if t.x == x)
            free = ['%d%s' % (y, '*' if (x, y) in hit else '') for y in tw.ROWS if (x, y) not in pic.cells]
            print('%d [%s] %s %s | %s | free %s' % (x, cols.label(x), (cols.era_of(x) or '')[:4], cols.cost_of(x)[0],
                                                    '; '.join('%d %s' % t for t in ts), ' '.join(free)))
    elif a[0] == 'tech':
        deps = {}
        for t, x in vis.items():
            for p in x.ors:
                deps.setdefault(p, []).append((t, 'or'))
            for p in x.ands:
                deps.setdefault(p, []).append((t, 'and'))
        for key in a[1:]:
            k = key.upper().replace(' ', '_')
            for t, x in vis.items():
                if k in t or key.lower() in x.name.lower():
                    nm = lambda q: '%s(%d,%d)' % (after[q].name, after[q].x, after[q].y) if q in after else q
                    print('%s "%s" (%d,%d) %s OR[%s] AND[%s] <- %s' % (
                        t, x.name, x.x, x.y, x.era[:4], ', '.join(nm(q) for q in x.ors), ', '.join(nm(q) for q in x.ands),
                        ', '.join('%s:%s' % (nm(d), k2) for d, k2 in deps.get(t, []))))
    elif a[0] == 'hit':
        lo, hi = int(a[1]), int(a[2])
        for x in range(lo, hi + 1):
            for y in tw.ROWS:
                if (x, y) not in pic.cells and (x, y) in hit:
                    print('%d,%d: %s' % (x, y, '; '.join('%s(%d,%d)->%s(%d,%d)' % (
                        after[s].name, after[s].x, after[s].y, after[d].name, after[d].x, after[d].y) for s, d in hit[(x, y)])))


if __name__ == '__main__':
    main(sys.argv[1:])
