"""What-if for Realistic Culture Spread on a save copy: tiles per city under softer cost rules.  Read only.

    python -I sim.py <save copy>
Uses the model of save_culture.py (dump2.py), which reproduces the save's ownership.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'save_culture.py')).read()
src = src[:src.index("owners = {}")]
exec(compile(src, 'dump2-head', 'exec'))

base_td = terrain_distance   # noqa: F821


def raw_td(p):
    """terrain value before the no-route doubling / resource halving, and whether a resource is there"""
    td, notes = base_td(p)
    pre = None
    for n in notes:
        if n.startswith('no route: '):
            pre = int(n.split(': ')[1].split(' -> ')[0])
    return td, pre


VARIANTS = {
    'now': dict(),
    'half': dict(half=True),                       # every terrain cost and river cost halved (rounded down)
    'halfup': dict(half=True, up=True),            # the same, rounded up
    'noroute': dict(nodouble=True),                # only the doubling for tiles without a route / resource removed
    'half+ring': dict(half=True, ring=True),       # halved + all 8 neighbours with the city discount
}


def distances2(cx, cy, level, v):
    dist = {(cx, cy): 0}
    rng = [(cx + dx, cy + dy) for dx in range(-level, level + 1) for dy in range(-level, level + 1)]
    cost = {}
    for k in rng:
        p = P(*k)   # noqa: F821
        if p is None:
            continue
        td, pre = raw_td(p)
        if v.get('nodouble') and pre is not None:
            td = pre
        cost[k] = td
    changed = True
    loops = 0
    while changed and loops < 100:
        changed = False
        loops += 1
        for (x, y) in rng:
            if (x, y) == (cx, cy) or (x, y) not in cost:
                continue
            p = P(x, y)   # noqa: F821
            best = None
            steps = list(DIRS.items())   # noqa: F821
            for (dx, dy), d in steps:
                nd = dist.get((x + dx, y + dy))
                if nd is None or (nd == 0 and (x + dx, y + dy) != (cx, cy)):
                    continue
                mod = cost[(x, y)]
                river = crossing(p, d)   # noqa: F821
                if nd == 0:
                    mod += river * 2
                    if v.get('half'):
                        mod = (mod + 1) // 2 if v.get('up') else mod // 2
                    mod //= 3
                else:
                    mod += river * 6
                    if v.get('half'):
                        mod = (mod + 1) // 2 if v.get('up') else mod // 2
                val = nd + 1 + max(0, mod)
                if best is None or val < best:
                    best = val
            if v.get('ring') and max(abs(x - cx), abs(y - cy)) == 1 and abs(x - cx) == 1 and abs(y - cy) == 1:
                mod = cost[(x, y)]
                if v.get('half'):
                    mod //= 2
                val = 1 + mod // 3
                if best is None or val < best:
                    best = val
            if best is not None and dist.get((x, y)) != best:
                dist[(x, y)] = best
                changed = True
    return dist


names = list(VARIANTS)
MAXL = 12
table = {}
for c in cities:   # noqa: F821
    x, y = c['m_iX'], c['m_iY']
    for n in names:
        table[(c['m_iID'], c['m_eOwner'], n)] = distances2(x, y, MAXL + 2, VARIANTS[n])

print('own cities at their current level: tiles (land tiles)')
print('%-16s %5s ' % ('city', 'level') + ' '.join('%12s' % n for n in names))
for c in cities:   # noqa: F821
    if c['m_eOwner'] != 0:
        continue
    row = []
    for n in names:
        d = table[(c['m_iID'], 0, n)]
        lv = c['m_eCultureLevel']
        t = [k for k, val in d.items() if 0 < val <= lv]
        row.append('%5d (%2d)  ' % (len(t), sum(1 for k in t if not is_water(P(*k)))))   # noqa: F821
    print('%-16s %5d ' % (c['name'][18:34], c['m_eCultureLevel']) + ' '.join('%12s' % r for r in row))

print()
print('whole world, all 24 cities at their current levels: tiles in reach')
print('  ' + '  '.join('%s %d' % (n, sum(sum(1 for val in table[(c['m_iID'], c['m_eOwner'], n)].values() if 0 < val <= c['m_eCultureLevel']) for c in cities)) for n in names))   # noqa: F821

print()
print('average tiles per city by culture level (all 24 city sites; no clipping by neighbours)')
print('%-6s ' % 'level' + ' '.join('%10s' % n for n in names) + '   first ring complete (cities of 24): ' + ' / '.join(names))
for lv in range(1, MAXL + 1):
    row = []
    ring = []
    for n in names:
        tot = 0
        full = 0
        for c in cities:   # noqa: F821
            d = table[(c['m_iID'], c['m_eOwner'], n)]
            tot += sum(1 for val in d.values() if 0 < val <= lv)
            x, y = c['m_iX'], c['m_iY']
            if all(d.get((x + dx, y + dy), 99) <= lv for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)):
                full += 1
        row.append('%10.1f' % (tot / float(len(cities))))   # noqa: F821
        ring.append('%2d' % full)
    print('%-6d ' % lv + ' '.join(row) + '   ' + ' / '.join(ring))

print()
for nm, key in (('WASHINGTON', None), ('PHILADELPHIA', None)):
    for c in cities:   # noqa: F821
        if c['m_eOwner'] == 0 and nm in c['name']:
            x, y = c['m_iX'], c['m_iY']
            print('%s (level %d): distance of the 8 neighbours, rows N to S, W to E' % (nm, c['m_eCultureLevel']))
            for n in names:
                d = table[(c['m_iID'], 0, n)]
                print('  %-10s ' % n + ' | '.join(' '.join('%2s' % ('C' if (dx, dy) == (0, 0) else d.get((x + dx, y + dy), '-')) for dx in (-1, 0, 1)) for dy in (1, 0, -1)))
