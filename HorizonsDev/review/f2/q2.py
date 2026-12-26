import os, csv, re
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
def ln(e): return e.tag.rsplit('}',1)[-1] if isinstance(e.tag,str) else None
rows = {r['Type']: r for r in csv.DictReader(open(os.path.join(S,'survey','buildings_all.tsv'),encoding='utf-8'),delimiter='\t')}
live = {k:r for k,r in rows.items() if r['Buildable']=='1'}
for t in ['BUILDING_MILITARY_INDUSTRIAL_COMPLEX','BUILDING_PHOTOGRAPHY_STUDIO','BUILDING_HYPERMARKET','BUILDING_TELEPORT_BOOTH','BUILDING_MANUFACTURING_DISTRICT','BUILDING_WATER_TREATMENT_PLANT']:
    r=rows.get(t,{}); print(t, r.get('Class'), r.get('Buildable'), r.get('EffTech'), r.get('EffGridX'), 'obs', r.get('ObsoleteTech'))
want={'BONUS_BRASS_WARES','BONUS_GOLD_WARES','BONUS_SILVER_WARES','BONUS_GLASSWARE','BONUS_SILVER_INGOTS'}
prov={b:[] for b in want}; flam=[]; wpol=[]; milp=[]; bym=[]; tcc=[]
seen=set()
for f in sorted(set(r['SourceFile'] for r in live.values())):
    root=etree.parse(os.path.join(MOD,f), etree.XMLParser(remove_comments=True,recover=True,huge_tree=True)).getroot()
    for info in root.iter():
        if ln(info)!='BuildingInfo': continue
        ty=[c.text for c in info if ln(c)=='Type']
        if not ty or ty[0] not in live or ty[0] in seen: continue
        ty=ty[0]; seen.add(ty); r=live[ty]; tag='%s(%s x%s-%s %s)'%(ty[9:],r['Class'],r['EffGridX'],r['ObsoleteTech'][5:],r['EffEra'][:3])
        for c in info:
            n=ln(c)
            if n in ('FreeBonus',) and (c.text or '').strip() in want: prov[c.text.strip()].append(tag)
            if n=='ExtraFreeBonuses':
                for b in c.iter():
                    if ln(b)=='BonusType' and b.text.strip() in want: prov[b.text.strip()].append(tag)
            if n=='Properties':
                for p in c:
                    d={ln(x):(x.text or '').strip() for x in p if ln(x)}
                    if d.get('PropertyType')=='PROPERTY_FLAMMABILITY' and r['EffEra'] in ('INDUSTRIAL','ATOMIC','RENAISSANCE'): flam.append((tag,d.get('iPropertyValue')))
            if n=='PropertyManipulators':
                for p in c:
                    d={ln(x):(x.text or '').strip() for x in p if ln(x)}
                    if d.get('PropertyType')=='PROPERTY_WATER_POLLUTION' and r['EffEra'] in ('INDUSTRIAL','ATOMIC','RENAISSANCE','INFORMATION'): wpol.append((tag,d.get('iAmountPerTurn')))
            if n=='iMilitaryProductionModifier': milp.append((tag,c.text))
            if n=='BonusYieldModifiers' and r['Class']!='REG': bym.append((tag,re.sub(r'\s+',' ',etree.tostring(c).decode())[:200]))
for b,l in prov.items(): print('PROVIDES',b,len(l),l[:30])
print('FLAM',flam[:60])
print('WPOL',wpol)
print('MILPROD',milp)
print('BYM',bym)
