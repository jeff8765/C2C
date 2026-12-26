# -*- coding: utf-8 -*-
"""BR: read-only model of the LIVE space tile improvements (used by gen_br.py's notes and by verify_br.py).

ladders()  -> {improvement: dict(terr=set, feat=set, tech=..., base=(f,p,c), rungs=[(tech, (f,p,c))], has_build=bool,
                                 mil=bool, gfx=bool)}
cost_col(tech) -> cost column (SLOTS_R9 / TECH_DEPTH_R9 for late techs; earlier techs -> 0, i.e. known before Nanotech)
yields_at(imp, c) -> (f,p,c) the improvement gives with every tech of cost column <= c (None if its tech is later)
best_live(terrain, c) -> (value, improvement, yields) the best non-military, buildable live improvement valid on a plain
                          plot of that terrain at column c (AI value 10 F + 8 P + 6 C, OT notes / CvCityAI.cpp)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
sys.path.insert(0, os.path.join(HZ, 'content', 'r7', 'bonus_probe'))
import hz_r9  # noqa: E402
from bonus_tables import files_for, parse  # noqa: E402

SPACE = ['TERRAIN_ORBIT', 'TERRAIN_CISLUNAR_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM',
         'TERRAIN_TRANSNEPTUNIAN_SPACE']
_cache = {}


def _t(e, tag, d=''):
    x = e.find(tag)
    return (x.text or '').strip() if x is not None and x.text else d


def _y(e):
    out = [0, 0, 0]
    if e is None:
        return tuple(out)
    for i, c in enumerate(list(e)[:3]):
        try:
            out[i] = int((c.text or '0').strip())
        except ValueError:
            pass
    return tuple(out)


def cost_cols():
    if 'cc' not in _cache:
        cc = {}
        for t, r in hz_r9.load_slots().items():
            cc[t] = int(r['cost_col'])
        for r in hz_r9.read_tsv(hz_r9.TECH_DEPTH) or []:
            cc.setdefault(r['type'], int(r['cost_col']))
        _cache['cc'] = cc
    return _cache['cc']


def cost_col(tech):
    return cost_cols().get(tech, 0)


def ladders():
    if 'lad' in _cache:
        return _cache['lad']
    imps = {}
    for p in files_for(r'_?CIV4ImprovementInfos\.xml$'):
        r = parse(p)
        if r is None:
            continue
        for e in r.iter('ImprovementInfo'):
            ty = _t(e, 'Type')
            d = imps.setdefault(ty, dict(terr=set(), feat=set(), tech='', base=(0, 0, 0), rungs=[], mil=False, gfx=False))
            for c in (e.find('TerrainMakesValids') or []):
                if _t(c, 'bMakesValid') == '1':
                    d['terr'].add(_t(c, 'TerrainType'))
            for c in (e.find('FeatureMakesValids') or []):
                if _t(c, 'bMakesValid') == '1':
                    d['feat'].add(_t(c, 'FeatureType'))
            if _t(e, 'PrereqTech'):
                d['tech'] = _t(e, 'PrereqTech')
            if e.find('YieldChanges') is not None:
                d['base'] = _y(e.find('YieldChanges'))
            tyc = e.find('TechYieldChanges')
            if tyc is not None:
                d['rungs'] = [(_t(c, 'PrereqTech'), _y(c.find('TechYields'))) for c in tyc]
            if _t(e, 'bMilitaryStructure') == '1':
                d['mil'] = True
            if _t(e, 'bGraphicalOnly') == '1':
                d['gfx'] = True
    builds = {}
    for p in files_for(r'_?CIV4BuildInfos\.xml$'):
        r = parse(p)
        if r is None:
            continue
        for e in r.iter('BuildInfo'):
            im = _t(e, 'ImprovementType')
            if im:
                builds.setdefault(im, []).append((_t(e, 'PrereqTech'), int(_t(e, 'iTime', '0') or 0)))
    out = {}
    for ty, d in imps.items():
        if not (d['terr'] & set(SPACE)):
            continue
        d['builds'] = builds.get(ty, [])
        out[ty] = d
    _cache['lad'] = out
    return out


def yields_at(d, c):
    if cost_col(d['tech']) > c:
        return None
    f, p, m = d['base']
    for tech, (a, b, x) in d['rungs']:
        if cost_col(tech) <= c:
            f, p, m = f + a, p + b, m + x
    return (f, p, m)


def value(y):
    return 10 * y[0] + 8 * y[1] + 6 * y[2]


def best_live(terrain, c):
    best = (0, None, (0, 0, 0))
    for ty, d in ladders().items():
        if terrain not in d['terr'] or d['mil'] or d['gfx']:
            continue
        if not d['builds'] and not any(ty2 for ty2, d2 in ladders().items() if False):
            # an improvement without a build still stands where it grew (space station LV2 / LV3 have builds)
            pass
        y = yields_at(d, c)
        if y is None:
            continue
        v = value(y)
        if v > best[0]:
            best = (v, ty, y)
    return best


if __name__ == '__main__':
    cols = list(range(99, 138))
    for t in SPACE:
        print(t)
        last = None
        for c in cols:
            v, ty, y = best_live(t, c)
            if (v, ty) != last:
                print('  col %3d: %4d %s %s' % (c, v, ty, y))
                last = (v, ty)
