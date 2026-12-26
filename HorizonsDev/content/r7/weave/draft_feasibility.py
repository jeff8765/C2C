# -*- coding: utf-8 -*-
"""How many arrows of the DRAFT could be drawn on the live tree as drafted?

For each draft tech: the free cells of its era that lie right of its `from` / `also` techs and left of
its `to` techs (existing techs only; new techs named there are ignored), at most 3 columns right of
`from`.  A cell is CLEAN when no existing arrow passes through it, the arrow from `from` passes
through no occupied cell and its vertical run does not lie on top of the vertical run of an arrow
with another source.  Competition between new techs for the same cell is NOT counted, so the numbers
are an upper bound of what the draft allows without inserted columns.

    python draft_feasibility.py           summary
    python draft_feasibility.py -v        one line per tech
"""
import sys
import collections
import techweave as tw


def main():
    verbose = '-v' in sys.argv
    g = tw.load_graph()
    draft = tw.read_tsv(tw.DRAFT)
    by_name = dict((t.name.lower(), t) for t in g.values())
    pic = tw.Picture(g)
    hit = pic.cells_hit_by_arrows()
    vs = []
    for s, d in pic.arrows:
        a, b = g[s], g[d]
        for kind, x, y, w, h in pic.geo.arrow(a.x, a.y, b.x, b.y):
            if kind == 'v':
                vs.append((x, y, y + h, s))
    rng = tw.era_ranges(g)
    gw_cols = set(g[t].x for t in tw.GATEWAY_TYPES)
    all_cells = set((t.x, t.y) for t in g.values() if t.x > 0)
    res = collections.Counter()
    lines = []
    for d in draft:
        era = tw.PLAN_ERA.get(d['era'], d['era'])
        lo, hi = rng[era]
        frm = by_name.get(d['from'].strip().lower())
        left = [by_name[n.strip().lower()] for n in (d['from'] + ';' + d['also']).split(';') if n.strip().lower() in by_name]
        right = [by_name[n.strip().lower()] for n in d['to'].split(';') if n.strip().lower() in by_name]
        xmin = max([t.x for t in left] + [lo - 1]) + 1
        xmax = min([t.x for t in right] + [hi + 1]) - 1
        if frm is None:
            res['from is a new tech (not judged)'] += 1
            lines.append((d['name'], 'from is new'))
            continue
        window = [x for x in range(xmin, xmax + 1) if lo <= x <= hi and x not in gw_cols]
        free = [(x, y) for x in window for y in tw.ROWS if (x, y) not in all_cells]
        near = [c for c in free if c[0] - frm.x <= tw.MAX_ARROW]
        clean = []
        for (x, y) in near:
            if (x, y) in hit:
                continue
            if any(c in pic.cells for c in pic.arrow_cells(frm.x, frm.y, x, y)):
                continue
            tangle = False
            for kind, vx, vy, vw, vh in pic.geo.arrow(frm.x, frm.y, x, y):
                if kind == 'v':
                    for (x2, a2, b2, s2) in vs:
                        if x2 == vx and s2 != frm.type and min(vy + vh, b2) - max(vy, a2) > tw.ARROW_SIZE:
                            tangle = True
            if not tangle:
                clean.append((x, y))
        if not window:
            k = 'no column between the anchors'
        elif not free:
            k = 'no free cell in the window'
        elif not near:
            k = 'free cells only more than 3 columns right of `from`'
        elif not clean:
            k = 'free cells within reach, but every arrow would cross a cell, lie under an arrow or tangle'
        elif not [c for c in clean if abs(c[1] - frm.y) <= 6]:
            k = 'clean cells only 4 or more rows away from `from`'
        elif not [c for c in clean if abs(c[1] - frm.y) <= 4]:
            k = 'a clean cell 3 rows away from `from`'
        else:
            k = 'a clean cell within 2 rows of `from`'
        res[k] += 1
        lines.append((d['name'], '%s  window %s-%s  free %d  near %d  clean %s' % (k, xmin, xmax, len(free), len(near), clean[:4])))
    print('draft arrows on the live tree (no inserted columns, no competition between new techs):')
    for k, v in res.most_common():
        print('  %3d  %s' % (v, k))
    if verbose:
        for name, s in lines:
            print('  %-30s %s' % (name, s))


if __name__ == '__main__':
    main()
