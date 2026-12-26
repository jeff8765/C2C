exec(open('census.py').read().split("rows = []")[0])
for i,e in imps.items():
    tv=makes_valid(e,'TerrainMakesValids','TerrainMakesValid','TerrainType')
    if any('GREEN_' in t for t in tv):
        print(i, tech_desc(e.get('PrereqTech'))[:3], 'y='+yields(e.el('YieldChanges')), 'up='+(e.get('ImprovementUpgrade') or ''), 'T='+','.join(t.replace('TERRAIN_','') for t in tv)[:70], os.path.basename(e.defined_in))
