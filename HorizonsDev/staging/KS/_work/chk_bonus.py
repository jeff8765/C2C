import live_ks as L, c2c_model as M
bon = L.load('bonus')
MARS = ['TERRAIN_MARTIAN_PLAINS','TERRAIN_MARTIAN_BARREN','TERRAIN_MARTIAN_ROCKY','TERRAIN_MARTIAN_PERMAFROST','TERRAIN_MARTIAN_DESERT','TERRAIN_MARTIAN_DUNES','TERRAIN_MARTIAN_ICE']
MOON = ['TERRAIN_LUNAR_REGOLITH','TERRAIN_LUNAR_MARE','TERRAIN_LUNAR_HIGHLAND','TERRAIN_LUNAR_RILLE','TERRAIN_LUNAR_DOME']
VENUS = ['TERRAIN_VENUS','TERRAIN_VENUS_LOWLANDS','TERRAIN_VENUS_HIGHLANDS']
def tb(e, tag):
    el = e.el(tag); out=[]
    if el is None: return out
    for c in M.kids(el):
        if M.kidtxt(c,'bTerrain','1')=='1' or M.kidtxt(c,'bFeatureTerrain','1')=='1': out.append(M.kidtxt(c,'TerrainType'))
    return out
for t, e in bon.items():
    ts = tb(e,'TerrainBooleans')
    hit = [x for x in ts if x in MARS+MOON+VENUS]
    if not hit: continue
    g = [x for x in ts if 'GREEN' in x]
    print('%-40s mars=%s moon=%s venus=%s green=%s fb=%s' % (t, [x[16:] for x in ts if x in MARS], [x[14:] for x in ts if x in MOON], len([x for x in ts if x in VENUS]), g, L.M.txt(e.el('FeatureBooleans')) is not None and e.el('FeatureBooleans') is not None))
