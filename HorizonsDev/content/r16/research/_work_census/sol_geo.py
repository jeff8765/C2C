"""Offline emulation of C2C_Sol.py v4 geometry (SolGeometry, lines 105-550 exec'd verbatim). Read only.
For every world size: Sun plots, ring at distance 1 / 2 / 3 (Chebyshev, from the disc), kinds in the ring,
distances to Mercury / Venus / cislunar / edge; Mercury plots; belt; picture of Giant."""
import math
import json
import sys
from collections import Counter

SRC = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\PrivateMaps\C2C_Sol.py"
W = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r16\research\_work_census"
lines = open(SRC, encoding='latin-1').read().split('\n')
start = next(i for i, l in enumerate(lines) if l.startswith('# ------------------------------------------------------------------ layout'))
end = next(i for i, l in enumerate(lines) if l.startswith('g_geometry = {}'))
code = '\n'.join(lines[start:end])
ns = {'sqrt': math.sqrt, 'cos': math.cos, 'sin': math.sin, 'pi': math.pi, 'floor': math.floor}
exec(code, ns)
SolGeometry = ns['SolGeometry']
KN = {0: 'EARTH', 1: 'RIM', 2: 'ORBIT', 3: 'CIS', 4: 'INNER', 5: 'NEA', 6: 'BELT', 7: 'OUTER', 8: 'TNO', 9: 'OORT', 10: 'BODY'}
SIZES = [('DUEL', 22), ('TINY', 25), ('SMALL', 28), ('STANDARD', 31), ('LARGE', 35), ('HUGE', 38), ('GIANT', 41), ('GIGANTIC', 44)]
OPT = int(sys.argv[1]) if len(sys.argv) > 1 else 0

res = {}
for name, cells in SIZES:
    n = cells * 4
    g = SolGeometry(n, n, OPT)
    body_of = {}
    for b, lst in g.bodyPlots.items():
        for i in lst:
            body_of[i] = b
    sun = set(g.bodyPlots['SUN'])
    sunxy = [(i % n, i // n) for i in sun]

    def dsun(x, y):
        return min(max(abs(x - a), abs(y - b)) for a, b in sunxy)

    rings = {1: [], 2: [], 3: []}
    for y in range(n):
        for x in range(n):
            i = y * n + x
            if i in sun:
                continue
            d = dsun(x, y)
            if d <= 3:
                rings[d].append(i)

    def what(i):
        k = g.kind[i]
        if k == 10:
            return body_of.get(i, 'BODY?')
        return KN[k]

    j = g.bodyIndex['SUN']
    sx, sy, sr = g.bodyX[j], g.bodyY[j], g.bodyR[j]

    def nearest(bname):
        lst = g.bodyPlots.get(bname, [])
        if not lst:
            return None
        return min(dsun(i % n, i // n) for i in lst)

    def nearest_kind(k):
        best = None
        for i in range(n * n):
            if g.kind[i] == k:
                d = dsun(i % n, i // n)
                if best is None or d < best:
                    best = d
        return best

    edge = min(min(x, y, n - 1 - x, n - 1 - y) for x, y in sunxy)
    mj = g.bodyIndex['MERCURY']
    merc = g.bodyPlots['MERCURY']
    vj = g.bodyIndex['VENUS']
    row = {
        'grid': n, 'sun_centre': (sx, sy), 'sun_radius_plots': round(sr, 3), 'sun_plots': len(sun),
        'ring1': len(rings[1]), 'ring2': len(rings[2]), 'ring3': len(rings[3]),
        'ring1_kinds': dict(Counter(what(i) for i in rings[1])),
        'ring2_kinds': dict(Counter(what(i) for i in rings[2])),
        'ring3_kinds': dict(Counter(what(i) for i in rings[3])),
        'sun_to_edge': edge,
        'sun_to_mercury': nearest('MERCURY'), 'sun_to_venus': nearest('VENUS'), 'sun_to_mars': nearest('MARS'),
        'sun_to_cis': nearest_kind(3), 'sun_to_belt': nearest_kind(6), 'sun_to_earth_land': nearest_kind(0),
        'mercury_centre': (g.bodyX[mj], g.bodyY[mj]), 'mercury_r': round(g.bodyR[mj], 3), 'mercury_plots': len(merc),
        'venus_plots': len(g.bodyPlots['VENUS']), 'mars_plots': len(g.bodyPlots['MARS']), 'moon_plots': len(g.bodyPlots['MOON']),
        'belt_plots': len(g.kindPlots[6]), 'nea_plots': len(g.kindPlots[5]),
        'asteroid_surface_rocks': max(6, (len(g.kindPlots[6]) * 15) // 1000),
        'belt_asteroid_features': max(8, (len(g.kindPlots[6]) * 16) // 100),
        'nea_asteroid_features': max(4, (len(g.kindPlots[5]) * 5) // 100),
        'inner_plots': sum(1 for k in g.kind if k == 4),
    }
    # Mercury's distance to ring plots, and how many Mercury plots are within d<=2 of the Sun disc
    row['mercury_plots_by_sun_distance'] = dict(Counter(dsun(i % n, i // n) for i in merc))
    res[name] = row
    if name == 'GIANT':
        json.dump({'n': n, 'kind': g.kind, 'body_of': {str(k): v for k, v in body_of.items()}}, open(W + r'\giant_geo_opt%d.json' % OPT, 'w'))

json.dump(res, open(W + r'\sol_sizes_opt%d.json' % OPT, 'w'), indent=1)
for k, v in res.items():
    print(k, v['grid'], 'sun', v['sun_plots'], 'r', v['sun_radius_plots'], 'ring1/2/3', v['ring1'], v['ring2'], v['ring3'],
          'edge', v['sun_to_edge'], 'merc', v['sun_to_mercury'], 'ven', v['sun_to_venus'], 'cis', v['sun_to_cis'],
          'belt', v['sun_to_belt'], 'Mplots', v['mercury_plots'])
    print('   r1', v['ring1_kinds'], 'r2', v['ring2_kinds'])
