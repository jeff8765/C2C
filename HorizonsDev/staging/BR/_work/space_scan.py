# -*- coding: utf-8 -*-
"""BR stage 1, read-only: what of the LIVE game sits on / is buildable on space terrain.
Prints bonuses, features, improvements (with yields / techs / builds) and the units carrying those builds."""
import os, sys, collections
sys.path.insert(0, r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev/content/r7/bonus_probe")
from bonus_tables import files_for, parse, ASSETS

SPACE = ['TERRAIN_ORBIT', 'TERRAIN_CISLUNAR_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM',
         'TERRAIN_TRANSNEPTUNIAN_SPACE']
SPACEF = ['FEATURE_ASTEROIDS', 'FEATURE_PLANETARY_RING', 'FEATURE_SMALL_MOON', 'FEATURE_SEDNOID', 'FEATURE_OORT_CLOUD']


def t(e, tag, d=''):
    x = e.find(tag)
    return (x.text or '').strip() if x is not None and x.text else d


def bools(e, outer, key, flag):
    o = e.find(outer)
    if o is None:
        return []
    return [t(c, key) for c in o if t(c, flag, '0') == '1']


def ylist(e, tag):
    o = e.find(tag)
    return '/'.join((c.text or '').strip() for c in o) if o is not None else ''


def load(rx, el):
    d = collections.OrderedDict()
    for p in files_for(rx):
        r = parse(p)
        if r is None:
            continue
        for e in r.iter(el):
            ty = t(e, 'Type')
            d.setdefault(ty, []).append((os.path.relpath(p, ASSETS), e))
    return d


techs = load(r'_?CIV4TechInfos\.xml$', 'TechInfo')
TX = {}
for ty, L in techs.items():
    for _, e in L:
        if t(e, 'iGridX'):
            TX[ty] = (t(e, 'iGridX'), t(e, 'bDisable', '0'))


def tx(ty):
    return '%s(x%s%s)' % (ty, TX.get(ty, ('?', '0'))[0], ' DEAD' if TX.get(ty, ('', '0'))[1] == '1' else '') if ty else '-'


ter = load(r'_?CIV4TerrainInfos\.xml$', 'TerrainInfo')
NONEARTH = set(SPACEF)
for ty, L in ter.items():
    cs = set()
    for _, x in L:
        mc = x.find('MapCategoryTypes')
        if mc is not None:
            cs |= set((c.text or '').strip() for c in mc)
    if 'MAPCATEGORY_EARTH' not in cs:
        NONEARTH.add(ty)
print('non-earth terrains:', len(NONEARTH) - len(SPACEF))
print('== BONUSES on non-Earth terrain or space features (all entries incl. merges)')
bon = load(r'_?CIV4BonusInfos\.xml$', 'BonusInfo')
nmap = 0
for ty, L in bon.items():
    terr = set(); feat = set(); fterr = set(); order = None; cats = set()
    for f, e in L:
        terr |= set(bools(e, 'TerrainBooleans', 'TerrainType', 'bTerrain'))
        feat |= set(bools(e, 'FeatureBooleans', 'FeatureType', 'bFeature'))
        fterr |= set(bools(e, 'FeatureTerrainBooleans', 'TerrainType', 'bFeatureTerrain'))
        if t(e, 'iPlacementOrder'):
            order = t(e, 'iPlacementOrder')
        mc = e.find('MapCategoryTypes')
        if mc is not None:
            cats |= set((c.text or '').strip() for c in mc)
    if order not in (None, '-1'):
        nmap += 1
    odd = [x for x in terr | feat | fterr if x in NONEARTH]
    if odd or cats:
        e0 = L[0][1]
        print(ty, '| order', order, '| class', t(e0, 'BonusClassType'), '| terr', sorted(terr), '| feat', sorted(feat),
              '| fterr', sorted(fterr), '| cats', sorted(cats), '| reveal', tx(t(e0, 'TechReveal')), '| yields',
              ylist(e0, 'YieldChanges'), '| files', [f for f, _ in L])
print('map bonuses (order > -1):', nmap)

print('\n== FEATURES on space terrain')
fea = load(r'_?CIV4FeatureInfos\.xml$', 'FeatureInfo')
for ty, L in fea.items():
    e = L[-1][1]
    tb = set()
    for _, x in L:
        tb |= set(bools(x, 'TerrainBooleans', 'TerrainType', 'bTerrain'))
    if tb & set(SPACE):
        print(ty, sorted(tb & set(SPACE)), 'yields', ylist(e, 'YieldChanges'), 'noImp', t(e, 'bNoImprovement', '0'),
              'noBonus', t(e, 'bNoBonus', '0'), 'app', t(e, 'iAppearance'), 'art', t(e, 'ArtDefineTag'))

print('\n== IMPROVEMENTS valid on space terrain or space features')
imp = load(r'_?CIV4ImprovementInfos\.xml$', 'ImprovementInfo')
spaceimps = {}
for ty, L in imp.items():
    tm = set(); fm = set(); bstr = []
    for _, x in L:
        tm |= set(bools(x, 'TerrainMakesValids', 'TerrainType', 'bMakesValid'))
        fm |= set(bools(x, 'FeatureMakesValids', 'FeatureType', 'bMakesValid'))
        o = x.find('BonusTypeStructs')
        if o is not None:
            for c in o:
                bstr.append((t(c, 'BonusType'), t(c, 'bBonusMakesValid', '0'), t(c, 'bBonusTrade', '0'), ylist(c, 'YieldChanges')))
    hit = (tm & set(SPACE)) | (fm & set(SPACEF))
    if hit:
        e = L[0][1]
        spaceimps[ty] = 1
        print(ty, '|', [f for f, _ in L][0].split('\\')[-1], '| valid', sorted(hit), '| yields', ylist(e, 'YieldChanges'),
              '| prereqtech', tx(t(e, 'PrereqTech')), '| upgrade', t(e, 'ImprovementUpgrade'), t(e, 'iUpgradeTime'),
              '| mil', t(e, 'bMilitaryStructure', '0'), '| gfx', t(e, 'bGraphicalOnly', '0'),
              '| techyields', [(tx(t(c, 'PrereqTech')), ylist(c, 'TechYields')) for c in (e.find('TechYieldChanges') or [])],
              '| routeyields', [(t(c, 'RouteType'), ylist(c, 'RouteYields')) for c in (e.find('RouteYieldChanges') or [])],
              '| bonus', bstr, '| cats', [c.text for c in (e.find('MapCategoryTypes') or [])],
              '| tradeprov', t(e, 'bIsUniversalTradeBonusProvider', '0'), '| bOutside', t(e, 'bOutsideBorders', '0'))

print('\n== BUILDS of those improvements')
bld = load(r'_?CIV4BuildInfos\.xml$', 'BuildInfo')
b2i = {}
for ty, L in bld.items():
    e = L[-1][1]
    im = t(e, 'ImprovementType')
    if im in spaceimps:
        b2i[ty] = im
        print(ty, '->', im, '| tech', tx(t(e, 'PrereqTech')), '| time', t(e, 'iTime'), '| cost', t(e, 'iCost'),
              '| kill', t(e, 'bKill', '0'))

print('\n== UNITS carrying those builds')
un = load(r'_?CIV4UnitInfos\.xml$', 'UnitInfo')
for ty, L in un.items():
    bs = set()
    cats = set()
    for _, x in L:
        o = x.find('Builds')
        if o is not None:
            for c in o:
                bs.add((c.text or '').strip())
        mc = x.find('MapCategoryTypes')
        if mc is not None:
            cats |= set((c.text or '').strip() for c in mc)
    hit = sorted(bs & set(b2i))
    if hit:
        e = L[0][1]
        print(ty, '| tech', tx(t(e, 'PrereqTech')), '| cats', sorted(cats), '| obs', t(e, 'ObsoleteTech'),
              '| files', [f.split('\\')[-1] for f, _ in L], '| nbuilds', len(bs), '| space builds', hit)
