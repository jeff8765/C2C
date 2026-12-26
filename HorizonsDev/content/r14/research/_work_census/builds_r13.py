"""Map-changing builds of the pack (round 12 Earthworks) + their units. Read only."""
import sys
sys.argv = [sys.argv[0], 'cen']
import census_r13 as C
for t, e in C.D['build'].items():
    keys = ('PlotTypeChange', 'iRiverChannel', 'TerrainChange', 'FeatureChange')
    vals = dict((k, C.g(e, k)) for k in keys)
    if not ('HZ' in t or vals['PlotTypeChange'] or vals['iRiverChannel']):
        continue
    if not any(v and v not in ('NONE', '0', '-1') for v in vals.values()):
        continue
    pre = C.g(e, 'PrereqTech')
    print('%s\t%s\tcol %s\t%s\t%s\ttime %s\t%s' % (t, C.eng(C.g(e, 'Description')), C.T.get(pre, {}).get('col', ''), pre,
          ' '.join('%s=%s' % (k, v) for k, v in vals.items() if v and v not in ('NONE', '0', '-1')), C.g(e, 'iTime'), C.src(e)))
builders = {}
for t, e in C.D['unit'].items():
    for b in C.lst(e, 'Builds'):
        if b.startswith('BUILD_HZ_') and C.src(e) == 'pack':
            builders.setdefault(t, []).append(b)
for u, bs in builders.items():
    e = C.D['unit'][u]
    print('UNIT', u, C.eng(C.g(e, 'Description')), C.g(e, 'Domain'), C.techcol([C.g(e, 'PrereqTech')]), len(bs))
