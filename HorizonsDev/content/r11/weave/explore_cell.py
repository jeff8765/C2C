# -*- coding: utf-8 -*-
"""Exploration helper for the author of the weave (works on the CURRENT plan).

  python explore_cell.py from "Tech Name" [...]   clean cells an arrow from that tech could reach
  python explore_cell.py grid X1 X2               the grid after the current plan, new coordinates
  python explore_cell.py tech "Tech Name" [...]   prerequisites and dependents after the current plan
"""
import sys
import collections
import techweave as tw


def load():
    before, plan, cols, notes = tw.load_all()
    after, errors = tw.expected_after(before, plan, cols)
    for e in errors:
        print('ERROR', e)
    return before, plan, cols, after


def find(after, name):
    k = name.strip().lower()
    for t, tech in after.items():
        if tech.name.lower() == k or t.lower() == k:
            return tech
    raise SystemExit('no tech named %r' % name)


def verticals(pic):
    vs = []
    for s, d in pic.arrows:
        a, b = pic.g[s], pic.g[d]
        for kind, x, y, w, h in pic.geo.arrow(a.x, a.y, b.x, b.y):
            if kind == 'v':
                vs.append((x, y, y + h, s, d))
    return vs


def cmd_from(names):
    before, plan, cols, after = load()
    pic = tw.Picture(after)
    hit = pic.cells_hit_by_arrows()
    vs = verticals(pic)
    deps = tw.dependents_of(after)
    era_rng = tw.era_ranges(after)
    for name in names:
        p = find(after, name)
        print('=== arrows from %s (%d,%d) [slot %s] %s' % (p.name, p.x, p.y, cols.label(p.x), p.era))
        print('    children: ' + '; '.join('%s(%d,%d)/%s' % (after[d].name, after[d].x, after[d].y, k) for d, k in deps.get(p.type, [])))
        for dx in (1, 2, 3):
            x = p.x + dx
            era = cols.era_of(x)
            out = []
            for y in tw.ROWS:
                if (x, y) in pic.cells:
                    continue
                flags = []
                if (x, y) in hit:
                    flags.append('under:' + ','.join('%s>%s' % (after[s].name, after[d].name) for s, d in hit[(x, y)]))
                through = [c for c in pic.arrow_cells(p.x, p.y, x, y) if c in pic.cells]
                if through:
                    flags.append('crosses:' + ','.join(after[pic.cells[c]].name for c in through))
                for kind, vx, vy, vw, vh in pic.geo.arrow(p.x, p.y, x, y):
                    if kind != 'v':
                        continue
                    for (x2, a2, b2, s2, d2) in vs:
                        if x2 == vx and s2 != p.type and min(vy + vh, b2) - max(vy, a2) > tw.ARROW_SIZE:
                            flags.append('tangle:%s>%s' % (after[s2].name, after[d2].name))
                out.append('%2d %s' % (y, ('OK' if not flags else ' '.join(flags))))
            gw = x in set(after[g].x for g in tw.GATEWAY_TYPES)
            print('  +%d  x=%d [slot %s] %s%s' % (dx, x, cols.label(x), era, '  GATEWAY COLUMN' if gw else ''))
            for o in out:
                print('        row ' + o)


def cmd_grid(args):
    before, plan, cols, after = load()
    x0, x1 = int(args[0]), int(args[1])
    w = int(args[2]) if len(args) > 2 else 16
    grid = {}
    for t in after.values():
        if not t.disabled and t.x > 0:
            grid[(t.x, t.y)] = t
    print('     ' + ''.join(('%d[%s]' % (x, cols.label(x))).ljust(w + 1) for x in range(x0, x1 + 1)))
    for y in tw.ROWS:
        line = '%2d | ' % y
        for x in range(x0, x1 + 1):
            t = grid.get((x, y))
            line += ((('*' if t.new else '') + t.name)[:w] if t else '.').ljust(w + 1)
        print(line)


def cmd_tech(names):
    before, plan, cols, after = load()
    deps = tw.dependents_of(after)
    for name in names:
        t = find(after, name)
        print('%s %s (%d,%d) slot %s %s cost %s' % (t.type, t.name, t.x, t.y, cols.label(t.x), t.era, t.cost))
        print('   OR : ' + '; '.join('%s(%d,%d)' % (after[p].name, after[p].x, after[p].y) for p in t.ors))
        print('   AND: ' + '; '.join('%s(%d,%d)' % (after[p].name, after[p].x, after[p].y) for p in t.ands))
        print('   required by: ' + '; '.join('%s(%d,%d)/%s' % (after[d].name, after[d].x, after[d].y, k) for d, k in deps.get(t.type, [])))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'from':
        cmd_from(sys.argv[2:])
    elif cmd == 'grid':
        cmd_grid(sys.argv[2:])
    elif cmd == 'tech':
        cmd_tech(sys.argv[2:])
