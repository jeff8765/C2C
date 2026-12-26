import csv,os
exec(open('stats.py').read().replace('\nmain()\n','\n'))
rows=list(csv.DictReader(open(os.path.join(S,'survey','buildings_all.tsv'),encoding='utf-8'),delimiter='\t'))
live={r['Type']:r for r in rows}
want=['BUILDING_BUTCHERY','BUILDING_BAKERY','BUILDING_TAVERN','BUILDING_APIARY','BUILDING_IRRIGATION_CANALS','BUILDING_STORYTELLER']
found={}
for f in sorted(set(r['SourceFile'] for r in rows)):
    for info in parse(os.path.join(MOD,f)).iter():
        if ln(info)!='BuildingInfo': continue
        d={ln(c):c for c in kids(info)}
        ty=(d['Type'].text or '').strip() if 'Type' in d else None
        if ty in want and ty not in found:
            rb=[(c.text or '').strip() for c in d['ReplacementBuildings']] if 'ReplacementBuildings' in d else []
            found[ty]=(rb,(d['ObsoleteTech'].text if 'ObsoleteTech' in d else None))
for t in want:
    rb,ob=found.get(t,([],None))
    print(t, live[t]['EffGridX'], 'obs',ob, '->', [(b, live.get(b,{}).get('EffGridX'), live.get(b,{}).get('Buildable')) for b in rb])
