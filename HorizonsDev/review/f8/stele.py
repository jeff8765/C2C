import csv,os
exec(open('stats.py').read().replace('\nmain()\n','\n'))
rows={r['Type']:r for r in csv.DictReader(open(os.path.join(S,'survey','buildings_all.tsv'),encoding='utf-8'),delimiter='\t')}
want=['BUILDING_STELE','BUILDING_FUNERARY_SERVICES','BUILDING_HIGH_TECH_CULTURAL_ENRICHMENT']
f=os.path.join(MOD,'Assets','XML','Buildings','Regular_CIV4BuildingInfos.xml')
for i in parse(f).iter():
    if ln(i)!='BuildingInfo': continue
    d={ln(c):c for c in kids(i)}
    t=(d['Type'].text or '').strip()
    if t in want:
        g=lambda k:(d[k].text or '').strip() if k in d else None
        print(t,rows[t]['Buildable'],g('PrereqTech'),rows[t]['EffGridX'],'obs',g('ObsoleteTech'),'->',g('ObsoletesToBuilding'),'repl',[c.text for c in d['ReplacementBuildings']] if 'ReplacementBuildings' in d else [],'prereqbon',[c.text for c in d['PrereqBonuses']] if 'PrereqBonuses' in d else [], 'inc',[c.text for c in d['PrereqInCityBuildings']] if 'PrereqInCityBuildings' in d else [], [c.text for c in d['PrereqOrBuildings']] if 'PrereqOrBuildings' in d else [])
# any live GlobalBuildingExtraCommerces targeting Monument/Stele?
