# -*- coding: ascii -*-
"""READ-ONLY: count the plots of Mars, the Moon and Venus on a C2C_Sol map by running the map script's own geometry
(SolGeometry, which depends only on grid size and the Earth-size option) under Python 3 with stub modules.

    python count_bodies.py            -> table on stdout and _work/body_counts.tsv

Terrain shares are the script's exact quotas (quota(mix, n)); only which plot gets which terrain is random.
"""
import io, os, sys, types, re

MAP = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\PrivateMaps\C2C_Sol.py"
HERE = os.path.dirname(os.path.abspath(__file__))

# stubs for the game's modules
cpe = types.ModuleType('CvPythonExtensions')
class _WS(object):
    WORLDSIZE_DUEL, WORLDSIZE_TINY, WORLDSIZE_SMALL, WORLDSIZE_STANDARD, WORLDSIZE_LARGE, WORLDSIZE_HUGE = range(6)
cpe.WorldSizeTypes = _WS
sys.modules['CvPythonExtensions'] = cpe
mgu = types.ModuleType('CvMapGeneratorUtil')
class _Any(object):
    def __init__(self, *a, **k):
        pass
mgu.FractalWorld = _Any
mgu.TerrainGenerator = _Any
mgu.FeatureGenerator = _Any
sys.modules['CvMapGeneratorUtil'] = mgu

src = io.open(MAP, encoding='latin-1').read()
src = src.replace('from CvPythonExtensions import *', 'from CvPythonExtensions import WorldSizeTypes')
ns = {'__name__': 'c2c_sol_emul'}
code = compile(src, MAP, 'exec')
exec(code, ns)

SIZES = [('DUEL', 22), ('TINY', 25), ('SMALL', 28), ('STANDARD', 31), ('LARGE', 35), ('HUGE', 38), ('GIANT', 41),
         ('GIGANTIC', 44)]
MOON_MIX = ns['MOON_MIX']
VENUS_MIX = ns['VENUS_MIX']
MARS_MIX = ns['MARS_MIX']
quota = ns['quota']


def counts(mix, n):
    names = quota(mix, n)
    out = {}
    for t in names:
        out[t] = out.get(t, 0) + 1
    return out


def main():
    rows = []
    for name, cells in SIZES:
        W = cells * 4
        for opt in (0, 1, 2):
            g = ns['SolGeometry'](W, W, opt)
            mars = g.bodyPlots['MARS']
            ice = [i for i in mars if i in g.marsIce]
            moon = g.bodyPlots['MOON']
            venus = g.bodyPlots['VENUS']
            mars_rest = len(mars) - len(ice)
            craters = max(ns['MIN_CRATERS'], (len(moon) * ns['CRATER_PERCENT']) // 100)
            row = dict(size=name, grid='%dx%d' % (W, W), option=opt,
                       mars_r='%.2f' % g.bodyR[g.bodyIndex['MARS']], mars=len(mars), mars_ice=len(ice),
                       mars_land=mars_rest,
                       moon_r='%.2f' % g.bodyR[g.bodyIndex['MOON']], moon=len(moon), moon_craters_max=craters,
                       venus_r='%.2f' % g.bodyR[g.bodyIndex['VENUS']], venus=len(venus))
            mc = counts(MARS_MIX, mars_rest)
            lc = counts(MOON_MIX, len(moon))
            vc = counts(VENUS_MIX, len(venus))
            row['mars_mix'] = ' '.join('%s=%d' % (k.replace('TERRAIN_MARTIAN_', ''), v) for k, v in sorted(mc.items()))
            row['moon_mix'] = ' '.join('%s=%d' % (k.replace('TERRAIN_LUNAR_', ''), v) for k, v in sorted(lc.items()))
            row['venus_mix'] = ' '.join('%s=%d' % (k.replace('TERRAIN_', ''), v) for k, v in sorted(vc.items()))
            rows.append(row)
    keys = ['size', 'grid', 'option', 'mars_r', 'mars', 'mars_ice', 'mars_land', 'mars_mix', 'moon_r', 'moon',
            'moon_craters_max', 'moon_mix', 'venus_r', 'venus', 'venus_mix']
    out = ['\t'.join(keys)] + ['\t'.join(str(r[k]) for k in keys) for r in rows]
    io.open(os.path.join(HERE, 'body_counts.tsv'), 'w', encoding='ascii', newline='\n').write('\n'.join(out) + '\n')
    for r in rows:
        if r['option'] == 0:
            print('%-9s %-8s Mars %3d (ice %2d, land %3d) Moon %3d (craters <= %d) Venus %3d | %s | %s'
                  % (r['size'], r['grid'], r['mars'], r['mars_ice'], r['mars_land'], r['moon'], r['moon_craters_max'],
                     r['venus'], r['mars_mix'], r['moon_mix']))


if __name__ == '__main__':
    main()
