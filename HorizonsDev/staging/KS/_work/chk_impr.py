import live_ks as L, c2c_model as M
imps = L.load('improvement'); techs = L.load('tech')
MARS = ['TERRAIN_MARTIAN_PLAINS','TERRAIN_MARTIAN_BARREN','TERRAIN_MARTIAN_ROCKY','TERRAIN_MARTIAN_PERMAFROST','TERRAIN_MARTIAN_DESERT','TERRAIN_MARTIAN_DUNES','TERRAIN_MARTIAN_ICE']
MOON = ['TERRAIN_LUNAR_REGOLITH','TERRAIN_LUNAR_MARE','TERRAIN_LUNAR_HIGHLAND','TERRAIN_LUNAR_RILLE','TERRAIN_LUNAR_DOME']
VENUS = ['TERRAIN_VENUS','TERRAIN_VENUS_LOWLANDS','TERRAIN_VENUS_HIGHLANDS']
GREEN = ['TERRAIN_GREEN_MARS','TERRAIN_GREEN_MOON']
def mv(e, tag, child, key):
    el = e.el(tag); out=[]
    if el is None: return out
    for c in M.kids(el, child):
        if M.kidtxt(c,'bMakesValid','1')=='1': out.append(M.kidtxt(c,key))
    return out
def dead(e):
    t = e.get('PrereqTech')
    te = techs.get(t)
    return t=='TECH_DUMMY' or (te is not None and te.get('bDisable')=='1')
for t, e in imps.items():
    tv = mv(e,'TerrainMakesValids','TerrainMakesValid','TerrainType')
    fv = mv(e,'FeatureMakesValids','FeatureMakesValid','FeatureType')
    cats = e.list('MapCategoryTypes')
    body = [b for b,lst in (('MARS',MARS),('MOON',MOON),('VENUS',VENUS),('GREEN',GREEN)) if set(tv)&set(lst)]
    if not body and not set(c for c in cats) & {'MAPCATEGORY_MARTIAN','MAPCATEGORY_LUNAR','MAPCATEGORY_VENUSIAN'}: continue
    flags = [f for f in ('bRequiresFeature','bSecondaryLayer','bGraphicalOnly','bPlacesTerrain','bPlacesFeature','bRequiresFlatlands','bHillsMakesValid','bFreshWaterMakesValid','bRiverSideMakesValid','bNotOnAnyBonus') if e.get(f)=='1']
    mars_terr = [x.replace('TERRAIN_MARTIAN_','M_') for x in tv if x in MARS]
    print('%-44s %-5s dead=%d body=%s green=%s marsTerr=%s moon=%d venus=%d fmv=%s flags=%s cats=%s' % (t, (techs.get(e.get('PrereqTech')) or {}) and techs[e.get('PrereqTech')].get('iGridX'), dead(e), body, [g[8:] for g in tv if g in GREEN], len(mars_terr), len([x for x in tv if x in MOON]), len([x for x in tv if x in VENUS]), fv, flags, [c.replace('MAPCATEGORY_','') for c in cats]))
