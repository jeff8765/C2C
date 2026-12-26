# The size table from the emulator output: per world size the grid, the Earth disc (kind EARTH + RIM) per option,
# the normal C2C map, default civs, Earth plots per civ; every body present, starts = players, every check 0.
import re, sys
lines = open(sys.argv[1]).read().splitlines()
NAMES = ['Duel', 'Tiny', 'Small', 'Standard', 'Large', 'Huge', 'Giant', 'Gigantic']
NORMAL = {0: (12, 8), 1: (18, 12), 2: (21, 14), 3: (24, 16), 4: (27, 18), 5: (30, 20), 6: (33, 22), 7: (36, 24)}
CIVS = {0: 2, 1: 4, 2: 6, 3: 8, 4: 10, 5: 12, 6: 14, 7: 16}
BODIES = ['SUN', 'MOON', 'MERCURY', 'VENUS', 'MARS', 'JUPITER', 'SATURN', 'URANUS', 'NEPTUNE', 'IO', 'EUROPA',
          'GANYMEDE', 'CALLISTO', 'TITAN', 'ENCELADUS', 'UMBRIEL', 'TRITON']
blocks, cur = [], None
for l in lines:
    if l.startswith('RUN '):
        cur = {'run': l, 'lines': []}
        blocks.append(cur)
    elif cur is not None:
        cur['lines'].append(l)
res = {}
problems = []
for b in blocks:
    m = re.search(r'size=(\d+) option=(\d+)', b['run'])
    s, o = int(m.group(1)), int(m.group(2))
    d = {}
    for l in b['lines']:
        mm = re.match(r'^([a-zA-Z.]+[A-Z_]*)=(\S+)$', l)
        if mm:
            d[mm.group(1)] = mm.group(2)
    W, H = int(d['W']), int(d['H'])
    earth = int(d.get('kind.EARTH', 0)) + int(d.get('kind.RIM', 0))
    land = int(d.get('kind.EARTH', 0))
    starts = [x for x in d.get('starts.plots', '').split(',') if x]
    miss = [x for x in BODIES if int(d.get('body.' + x, 0)) <= 0]
    for k in ('kind.BELT', 'kind.TNO', 'kind.OORT', 'kind.NEA', 'kind.OUTER'):
        if int(d.get(k, 0)) <= 0:
            miss.append(k)
    bad = [k for k, v in d.items() if k.startswith('check.') and v != '0']
    if miss or bad or len(starts) != CIVS[s]:
        problems.append('%s option %d: missing %s, checks %s, starts %d of %d' % (NAMES[s], o, miss, bad, len(starts), CIVS[s]))
    res[(s, o)] = (W, H, earth, land, len(starts), d.get('starts.minStepDistance'))
print('| size | grid (cells) | plots | Earth disc: Standard / Large / Small Earth | normal C2C map | civs | Earth disc per civ (Standard) | land-capable per civ | starts min. step |')
print('|---|---|---|---|---|---|---|---|---|')
for s in range(8):
    W, H, e0, l0, n0, st = res[(s, 0)]
    e1 = res[(s, 1)][2]
    e2 = res[(s, 2)][2]
    nw, nh = NORMAL[s]
    print('| %s | %d | %d x %d = %s | %s / %s / %s | %d x %d = %s | %d | %s | %s | %s |' % (
        NAMES[s], W // 4, W, H, format(W * H, ','), format(e0, ','), format(e1, ','), format(e2, ','), nw * 4, nh * 4,
        format(nw * nh * 16, ','), CIVS[s], format(e0 // CIVS[s], ','), format(l0 // CIVS[s], ','), st))
print('problems: %d' % len(problems))
for p in problems:
    print('  ' + p)
