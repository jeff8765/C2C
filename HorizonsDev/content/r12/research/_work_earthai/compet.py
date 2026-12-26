exec(open('census.py').read().split("rows = []")[0])
place=set()
for b,e in builds.items():
    if e.get('TerrainChange') or e.get('FeatureChange'):
        place.add(e.get('ImprovementType'))
def gx(t):
    e=techs.get(t) if t else None
    try: return int(e.get('iGridX'))
    except: return 0
def comp(terrain, maxgx):
    out=[]
    for i,e in imps.items():
        if i in place or e.get('bMilitaryStructure')=='1': continue
        if tech_desc(e.get('PrereqTech'))[3]: continue
        if gx(e.get('PrereqTech'))>maxgx: continue
        if e.get('bWaterImprovement')=='1' or e.get('bPeakImprovement')=='1': continue
        tv=makes_valid(e,'TerrainMakesValids','TerrainMakesValid','TerrainType')
        if terrain in tv and e.get('bRequiresFeature')!='1' and e.get('bRequiresRiverSide')!='1':
            out.append(i)
    return out
for t,g in [('TERRAIN_LUSH',161),('TERRAIN_GRASSLAND',161),('TERRAIN_PLAINS',161),('TERRAIN_MUDDY',161),('TERRAIN_MARSH',161),('TERRAIN_TUNDRA',161),('TERRAIN_PERMAFROST',161),('TERRAIN_ICE',161),('TERRAIN_DESERT',161),('TERRAIN_BADLAND',161),('TERRAIN_DUNES',161),('TERRAIN_SALT_FLATS',161),('TERRAIN_BARREN',161),('TERRAIN_JAGGED',161),('TERRAIN_SCRUB',161),('TERRAIN_TAIGA',161),('TERRAIN_ROCKY',161),
            ('TERRAIN_MARTIAN_ICE',169),('TERRAIN_MARTIAN_PERMAFROST',169),('TERRAIN_MARTIAN_DESERT',169),('TERRAIN_MARTIAN_DUNES',169),('TERRAIN_MARTIAN_BARREN',169),('TERRAIN_MARTIAN_PLAINS',169),('TERRAIN_MARTIAN_ROCKY',169),
            ('TERRAIN_LUNAR_REGOLITH',171),('TERRAIN_LUNAR_MARE',171),('TERRAIN_GREEN_MARS',176)]:
    c=comp(t,g)
    print(t, g, len(c), ' '.join(x.replace('IMPROVEMENT_','') for x in c[:9]))
