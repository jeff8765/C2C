import os,re,collections
exec(open('ev_check.py').read().split("trig = parse")[0])
MODX=os.path.join(MOD,'Assets','XML','Events')
ct=parse(os.path.join(MODX,'CIV4EventTriggerInfos.xml')); ce=parse(os.path.join(MODX,'CIV4EventInfos.xml'))
CE={t(e,'Type'):e for e in ce.iter() if ln(e)=='EventInfo'}
ERA=['C2C_ERA_PREHISTORIC','C2C_ERA_ANCIENT','C2C_ERA_CLASSICAL','C2C_ERA_MEDIEVAL','C2C_ERA_RENAISSANCE','C2C_ERA_INDUSTRIAL','C2C_ERA_ATOMIC','C2C_ERA_INFORMATION','C2C_ERA_NANOTECH','C2C_ERA_TRANSHUMAN','C2C_ERA_GALACTIC']
TECH={}
for x in parse(os.path.join(MOD,'Assets','XML','Technologies','CIV4TechInfos.xml')).iter():
    if ln(x)=='TechInfo': TECH[t(x,'Type')]=t(x,'Era')
import csv
rows=list(csv.DictReader(open(os.path.join(S,'survey','buildings_all.tsv'),encoding='utf-8'),delimiter='\t'))
B={r['Type']:'C2C_ERA_'+r['EffEra'] for r in rows if r['EffEra']}
res=collections.defaultdict(list); cul=collections.defaultdict(list)
for tr in ct.iter():
    if ln(tr)!='EventTriggerInfo': continue
    eras=[TECH.get(x) for x in alltext(tr,'PrereqTech')]+[B.get(b) for b in alltext(tr,'Building')]
    eras=[e for e in eras if e in ERA]
    era=max(eras,key=ERA.index) if eras else 'NONE'
    for c in alltext(tr,'Event'):
        e=CE.get(c)
        if e is None: continue
        g=int(t(e,'iGold','0') or 0); rg=int(t(e,'iRandomGold','0') or 0)
        if g or rg: res[era].append((g,rg,c))
        cu=int(t(e,'iCulture','0') or 0)
        if cu: cul[era].append((cu,c))
for era in ['NONE']+ERA:
    v=res.get(era,[])
    if v:
        pos=sorted(g+r for g,r,c in v if g+r>0); neg=sorted(g+r for g,r,c in v if g+r<0)
        print(era,'n=',len(v),'gains',pos[-5:],'costs',neg[:5])
    if cul.get(era): print('   culture',sorted(cul[era])[-4:])
