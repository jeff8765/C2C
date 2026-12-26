# -*- coding: utf-8 -*-
"""_rep_explore.py - repair pass helper (2026-11-15): on the CURRENT plan, where could ONE round-8 tech move with a
given arrow source, everything else staying where it is?

    python _rep_explore.py SUFFIX [--era ERA] [--src "Name;Name"] [--keep "Name;Name"]

SUFFIX   the Type without TECH_HZ_ (e.g. NEUROLOGY)
--era    the era to look in (default: the tech's era now)
--src    arrow sources to try (display names); default: every mandatory visible tech up to MAX_ARROW_R8 columns left
--keep   extra AND prerequisites the moved tech will need (the old arrow source, draft prerequisites ...): the cell
         must lie right of them
A cell is listed when: the era's column, no gateway column, the cell is free and no other arrow passes through it
(the tech's own old cell and arrows are ignored), the new arrow spans 1..MAX_ARROW_R8, crosses no cell and tangles
with no vertical run, every prerequisite (current ANDs + --keep) lies left and every dependent right, and each arrow
OUT of the tech (techs whose OR it is) stays within its limit, clean and untangled.
"""
from __future__ import print_function
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('HZ_WEAVE_PROFILE', 'r8')
import techweave as tw  # noqa: E402


def main(argv):
    args = argv[1:]
    opt = {}
    pos = []
    i = 0
    while i < len(args):
        if args[i].startswith('--'):
            opt[args[i][2:]] = args[i + 1]
            i += 2
        else:
            pos.append(args[i])
            i += 1
    before, plan, cols, notes = tw.load_all()
    after, errs = tw.expected_after(before, plan, cols)
    assert not errs, errs[:3]
    byname = dict((a.name.strip().lower(), t) for t, a in after.items())
    T = 'TECH_HZ_' + pos[0]
    me = after[T]
    r8 = set(n.type for n in plan if getattr(n, 'round', 7) >= 8 and not n.leaf)
    leaves = set(n.type for n in plan if n.leaf)
    idx = dict((t, i) for i, t in enumerate(after))
    nec = tw.necessary_sets(after, idx)
    cap = nec[tw.CAPSTONE]
    mand = set(t for t in after if (cap >> idx[t]) & 1)
    deps = tw.dependents_of(after).get(T, [])
    if 'deps' in opt:      # override: the dependents the moved tech will have (display names; 'and' links)
        deps = [(byname[k.strip().lower()], 'and') for k in opt['deps'].split(';') if k.strip()]
    era = tw.PLAN_ERA.get(opt.get('era', ''), opt.get('era', '')) or me.era
    keep = [byname[k.strip().lower()] for k in opt.get('keep', '').split(';') if k.strip()]
    pre = (set() if opt.get('noands') else set(me.ands)) | set(keep)
    print('%s %s at %d,%d [%s] %s; OR %s; AND %s; keep %s' % (T, me.name, me.x, me.y, cols.label(me.x), me.era,
          ', '.join('%s(%d)' % (after[o].name, after[o].x) for o in me.ors),
          ', '.join('%s(%d)' % (after[a].name, after[a].x) for a in me.ands),
          ', '.join('%s(%d)' % (after[a].name, after[a].x) for a in keep)))
    print('   dependents: ' + ', '.join('%s(%d)/%s' % (after[d].name, after[d].x, k) for d, k in deps))
    pic = tw.Picture(after)
    cells = dict((xy, t) for xy, t in pic.cells.items() if t != T)
    hit = {}
    vs = []
    for s, d in pic.arrows:
        if T in (s, d):
            continue
        a, b = after[s], after[d]
        for xy in pic.arrow_cells(a.x, a.y, b.x, b.y):
            hit.setdefault(xy, []).append((s, d))
        for kind, x, y, w, h in pic.geo.arrow(a.x, a.y, b.x, b.y):
            if kind == 'v':
                vs.append((x, min(y, y + h), max(y, y + h), s, d))
    gw_cols = set(after[g].x for g in tw.GATEWAY_TYPES)
    outs = [d for d, k in deps if T in after[d].ors]
    lo = max([after[p].x for p in pre] or [0])
    hi = min([after[d].x for d, k in deps] or [10 ** 6])

    def bad(s, d, x1, y1, x0, y0):
        for xy in pic.arrow_cells(x1, y1, x0, y0):
            if xy in cells:
                return 'crosses ' + after[cells[xy]].name
        for kind, x, y, w, h in pic.geo.arrow(x1, y1, x0, y0):
            if kind != 'v':
                continue
            a, b = min(y, y + h), max(y, y + h)
            for (x2, a2, b2, s2, d2) in vs:
                if x2 == x and s2 != s and d2 != d and min(b, b2) - max(a, a2) > tw.ARROW_SIZE:
                    return 'tangle %s>%s' % (after[s2].name, after[d2].name)
        return None

    free = []
    for x in range(1, cols.max_any() + 1):
        if x in gw_cols or cols.era_of(x) != era or x <= lo or x >= hi:
            continue
        for y in tw.ROWS:
            if (x, y) in cells or (x, y) in hit:
                continue
            ok = True
            for d in outs:
                lim = tw.MAX_ARROW_R8 if d in r8 else tw.MAX_ARROW
                if not (1 <= after[d].x - x <= lim) or bad(T, d, x, y, after[d].x, after[d].y):
                    ok = False
            if ok:
                free.append((x, y))
    print('   free cells (prereqs left of %d, dependents right of %d): %s' % (lo, hi, ' '.join(
        '%d,%d[%s]' % (x, y, cols.label(x)) for x, y in free)))
    if 'src' in opt:
        srcs = [byname[k.strip().lower()] for k in opt['src'].split(';') if k.strip()]
    else:
        srcs = sorted(set(t for t, a in after.items() if not a.disabled and a.x > 0 and t in mand | r8 and t != T and t not in leaves
                          and any(1 <= x - a.x <= tw.MAX_ARROW_R8 for x, y in free)), key=lambda t: after[t].x)
    for s in srcs:
        a = after[s]
        okc = []
        for x, y in free:
            if not (1 <= x - a.x <= tw.MAX_ARROW_R8) or x <= a.x:
                continue
            why = bad(s, T, a.x, a.y, x, y)
            if not why:
                okc.append('%d,%d' % (x, y))
        flag = '' if s in mand or s in r8 else ' (OPTIONAL)'
        if okc or 'src' in opt:
            print('   %-30s x%-3d %-11s%s: %s' % (a.name, a.x, a.era[:11], flag, ' '.join(okc) or '-'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
