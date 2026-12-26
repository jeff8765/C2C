import csv,os,collections
exec(open('stats.py').read().replace('\nmain()\n','\n'))
rows=list(csv.DictReader(open(os.path.join(S,'survey','buildings_all.tsv'),encoding='utf-8'),delimiter='\t'))
live={r['Type']:r for r in rows if r['Buildable']=='1'}
keys=['iGlobalHappiness','iGlobalMaintenanceModifier','iWorkerSpeedModifier','iGlobalGreatPeopleRateModifier','GlobalBuildingProductionModifiers','iGlobalTradeRoutes','GlobalCommerceModifiers','iGlobalHealth','CommerceModifiers','iFreeTechs','FreeSpecialistCounts','YieldModifiers','GlobalBuildingExtraCommerces']
hits=collections.defaultdict(list); seen=set(); costs=collections.defaultdict(list); cb=collections.defaultdict(list)
for f in sorted(set(r['SourceFile'] for r in live.values())):
    for info in parse(os.path.join(MOD,f)).iter():
        if ln(info)!='BuildingInfo': continue
        ty=[c.text for c in kids(info) if ln(c)=='Type'][0]
        if ty not in live or ty in seen: continue
        seen.add(ty); r=live[ty]
        cls=r['Class']
        if cls not in ('NW','WW'): continue
        for k,v in leaves(info):
            top=k.split('/')[0].split('[')[0]
            if top in keys: hits[(top,cls)].append((int(r['EffGridX'] or 0),v,ty[9:40],k[len(top):]))
        if cls=='NW':
            d={ln(c):(c.text or '').strip() for c in kids(info)}
            costs[r['EffEra']].append((int(r['EffGridX'] or 0),int(r['iCost'] or 0),ty[9:35],d.get('iCostSizeModifier'),d.get('iCostCountModifier'),d.get('iCostMaterialsModifier'),d.get('iCostComplexityModifier'),d.get('bNeverCapture'),d.get('iConquestProb'),d.get('iHurryCostModifier'),d.get('iAsset'),d.get('iPrereqPopulation')))
for k in keys:
    for cls in ('NW','WW'):
        h=sorted(hits[(k,cls)])
        print(k,cls,len(h),'; '.join('x%d %g %s%s'%x for x in h))
for e in ['PREHISTORIC','ANCIENT','CLASSICAL','RENAISSANCE','INDUSTRIAL','ATOMIC','INFORMATION']:
    c=sorted(costs[e]); print('NW',e,len(c)); 
    for x in c[:12]: print('   ',x)
