# Land on Earth per size and sea level (emulator output), checks, starts, bodies.
import re, sys
lines = open(sys.argv[1]).read().splitlines()
NAMES = ['Duel', 'Tiny', 'Small', 'Standard', 'Large', 'Huge', 'Giant', 'Gigantic']
SEA = ['Very Low', 'Low', 'Medium', 'High']
CIVS = {0: 2, 1: 4, 2: 6, 3: 8, 4: 10, 5: 12, 6: 14, 7: 16}
BODIES = ['SUN', 'MOON', 'MERCURY', 'VENUS', 'MARS', 'JUPITER', 'SATURN', 'URANUS', 'NEPTUNE', 'IO', 'EUROPA',
          'GANYMEDE', 'CALLISTO', 'TITAN', 'ENCELADUS', 'UMBRIEL', 'TRITON']
blocks, cur = [], None
for l in lines:
    if l.startswith('RUN '):
        cur = {'run': l, 'd': {}}
        blocks.append(cur)
    elif cur is not None:
        m = re.match(r'^([A-Za-z_.]+)=(\S+)$', l)
        if m:
            cur['d'][m.group(1)] = m.group(2)
res, probs = {}, []
for b in blocks:
    m = re.search(r'size=(\d+) option=(\d+) seed=\d+ climate=\d+ sealevel=(\d+)', b['run'])
    s, o, sl = int(m.group(1)), int(m.group(2)), int(m.group(3))
    d = b['d']
    starts = [x for x in d.get('starts.plots', '').split(',') if x]
    miss = [x for x in BODIES if int(d.get('body.' + x, 0)) <= 0] + \
        [k for k in ('kind.BELT', 'kind.TNO', 'kind.OORT', 'kind.NEA', 'kind.OUTER', 'kind.RIM') if int(d.get(k, 0)) <= 0]
    bad = [k for k, v in d.items() if k.startswith('check.') and v != '0']
    if miss or bad or len(starts) != CIVS[s] or 'EXCEPTION' in b['run']:
        probs.append('%s option %d sea %s: missing %s, checks %s, starts %d of %d' % (NAMES[s], o, SEA[sl], miss, bad, len(starts), CIVS[s]))
    res[(s, o, sl)] = (int(d['earth.disc']), int(d['earth.landFinal']), int(d['earth.landShareFinalPermille']),
                       int(d['earth.hills']), int(d['earth.peaks']), d.get('earth.landAreas'))
print('Standard Earth: land plots on Earth (share of the disc; hills / peaks) per sea level')
print('| size | disc | Very Low | Low | Medium | High |')
print('|---|---|---|---|---|---|')
rows = [(s, 0) for s in range(8)] + [(7, 1)]
for s, o in rows:
    cells = []
    for sl in range(4):
        disc, land, pm, hills, peaks, areas = res[(s, o, sl)]
        cells.append('%s (%.1f%%; %d / %d)' % (format(land, ','), pm / 10.0, hills, peaks))
    print('| %s%s | %s | %s |' % (NAMES[s], ' Large Earth' if o == 1 else '', format(res[(s, o, 0)][0], ','), ' | '.join(cells)))
print('runs: %d; problems: %d' % (len(blocks), len(probs)))
for p in probs:
    print('  ' + p)
