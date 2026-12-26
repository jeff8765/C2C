import os,glob,collections,csv
exec(open(r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad\review\stats.py").read().replace('\nmain()\n','\n'))
T=techs()
SPACE={'MAPCATEGORY_CISLUNAR','MAPCATEGORY_LUNAR','MAPCATEGORY_MARTIAN','MAPCATEGORY_VENUSIAN','MAPCATEGORY_JOVIAN','MAPCATEGORY_TITANIC','MAPCATEGORY_SOLAR_SYSTEM'}
rows = list(csv.DictReader(open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t'))
live = {r['Type']: r for r in rows if r['Buildable'] == '1'}
files=[os.path.join(MOD,'Assets','Modules','Pepper2000','P2K_CIV4BuildingInfos.xml')]+sorted(glob.glob(os.path.join(MOD,'Assets','Modules','FutureBuildings','FutureBuildings*_CIV4BuildingInfos.xml')))
dist=collections.defaultdict(list)
costs=collections.defaultdict(list)
special={}
WANT=['UMBRIEL_COLONY','TRITON_COLONY','SPACE_COLONY_DEEP_SPACE','FB5_HELIUM_THREE_SCOOP','FB5_CLOUD_DECK_HABITAT','FB5_NITROGEN_GEYSER_STATION']
for f in files:
    for info in parse(f).iter():
        if ln(info)!='BuildingInfo': continue
        d={ln(c):(c.text or '').strip() for c in kids(info)}
        ty=d.get('Type')
        if ty and ty[9:] in WANT and ty not in special:
            special[ty]=etree.tostring(info).decode()
        if ty not in live: continue
        mc=set(x.text.strip() for x in info.iter() if ln(x)=='MapCategoryType')
        if not (mc & SPACE) or 'MAPCATEGORY_EARTH' in mc: continue
        era,gx=T.get(d.get('PrereqTech'),(None,0))
        cls='WW' if d.get('iMaxGlobalInstances')=='1' else ('NW' if d.get('iMaxPlayerInstances')=='1' else 'REG')
        src='FB' if 'FutureBuildings' in f else 'P2K'
        costs[(cls,era,src)].append((gx,int(d.get('iCost') or 0),ty[9:], d.get('iCostSizeModifier'),d.get('iCostCountModifier'),d.get('iCostMaterialsModifier'),d.get('iCostComplexityModifier'),d.get('iConquestProb'),d.get('bNeverCapture'),d.get('iAsset')))
        for k,v in leaves(info):
            dist[(cls,era,k)].append((v,ty[9:]))
open('space_special.txt','w').write('\n\n'.join(special.values()))
with open('space_costs.txt','w') as fh:
    for k in sorted(costs, key=str):
        fh.write('== %s n=%d\n'%(str(k),len(costs[k])))
        for r in sorted(costs[k])[:60]: fh.write('   %s\n'%(r,))
# compare IG
B=os.path.join(S,'staging','IG','Modules','Horizons','Horizons_IG_CIV4BuildingInfos.xml')
out=[]
for info in parse(B).iter():
    if ln(info)!='BuildingInfo': continue
    d={ln(c):(c.text or '').strip() for c in kids(info)}
    era,gx=T.get(d.get('PrereqTech'),(None,0))
    cls='WW' if d.get('iMaxGlobalInstances')=='1' else ('NW' if d.get('iMaxPlayerInstances')=='1' else 'REG')
    out.append('== %s %s %s x%d cost=%s'%(d['Type'][12:],cls,era,gx,d.get('iCost')))
    for k,v in leaves(info):
        vals=sorted(dist.get((cls,era,k),[]),key=lambda t:abs(t[0]))
        n=len(vals)
        if n:
            a=[abs(x[0]) for x in vals]
            s='n=%d med=%g p90=%g max=%g (%s)'%(n,a[n//2],a[int(.9*(n-1))],a[-1],vals[-1][1])
            fl='HIGH' if abs(v)>2*a[int(.9*(n-1))] and n>=3 else ''
        else:
            allv=[]
            for e in ERA_ORDER:
                allv+= [(e[8:11],x,t) for x,t in dist.get((cls,e,k),[])]
            s='NOPREC same era; other eras: '+', '.join('%s:%g(%s)'%a for a in allv[:8])
            fl='NOPREC'
        out.append('  %-6s %-60s %7g  %s'%(fl,k,v,s))
open('ig_vs_space.txt','w').write('\n'.join(out))
