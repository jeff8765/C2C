import os,sys,re
from collections import defaultdict
sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\survey")
import c2c_model as M
m=M.build()
techs=m.techs
def dead(e):
    t=e.get('PrereqTech')
    if t=='TECH_DUMMY': return 'TECH_DUMMY'
    te=techs.get(t) if t else None
    if te is not None and te.get('bDisable')=='1': return 'bDisable'
    return ''
def lst(e,tag,child=None):
    el=e.el(tag)
    if el is None: return []
    out=[]
    for c in M.kids(el):
        t=M.kid(c,'TerrainType') 
        out.append(M.txt(t) if t is not None else M.txt(c))
    return out
SOL=re.compile('MARTIAN|GREEN|LUNAR|VENUS|MERCURY|JUPITER|SATURN|URANUS|NEPTUNE|IO$|EUROPA|GANYMEDE|CALLISTO|TITAN|ENCELADUS|UMBRIEL|TRITON|KUIPER|ASTEROID|SUN$|OCEAN|SOLAR|CISLUNAR|ORBIT')
cnt=defaultdict(list)
out=open('bld_terrain.tsv','w')
for b,e in m.buildings.items():
    d=dead(e)
    for tag in ('PrereqOrTerrain','PrereqAndTerrain'):
        for t in lst(e,tag):
            if t and SOL.search(t):
                cnt[(tag,t)].append(b+('['+d+']' if d else ''))
                out.write('%s\t%s\t%s\t%s\t%s\n'%(b,tag,t,d,os.path.basename(e.defined_in)))
for k in sorted(cnt): 
    live=[x for x in cnt[k] if '[' not in x]
    print(k[0],k[1],'live',len(live),'dead',len(cnt[k])-len(live), ' '.join(live[:6]))
print('--- terraform-named buildings')
for b,e in m.buildings.items():
    if re.search('TERRAFORM|GREEN_MARS|GREEN_MOON|_EFFECT_TERRA',b):
        print(b, e.get('PrereqTech'), dead(e), os.path.basename(e.defined_in), 'MC=',','.join(e.list('MapCategoryTypes')), 'PrereqBld=', ','.join(x for x in e.list('PrereqInCityBuildings'))[:80])
