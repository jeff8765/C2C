import os, csv, glob, sys, re
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
def ln(e): return e.tag.rsplit('}',1)[-1] if isinstance(e.tag,str) else None
def parse(p): return etree.parse(p, etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)).getroot()
rows = {r['Type']: r for r in csv.DictReader(open(os.path.join(S,'survey','buildings_all.tsv'),encoding='utf-8'),delimiter='\t')}
# techs
T={}
for f in [os.path.join(MOD,'Assets','XML','Technologies','CIV4TechInfos.xml')]+glob.glob(os.path.join(MOD,'Assets','Modules','**','*TechInfos*.xml'),recursive=True):
    for t in parse(f).iter():
        if ln(t)=='TechInfo':
            d={ln(c):(c.text or '').strip() for c in t if ln(c)}
            if d.get('Type'): T[d['Type']]=(d.get('iGridX'), d.get('Era'), d.get('bDisable'))
# bonuses
B={}
for f in glob.glob(os.path.join(MOD,'Assets','XML','Terrain','*BonusInfos*.xml'))+glob.glob(os.path.join(MOD,'Assets','XML','Buildings','*BonusInfos*.xml'))+(glob.glob(os.path.join(MOD,'Assets','Modules','**','*BonusInfos*.xml'),recursive=True) if len(sys.argv)>1 and sys.argv[1] else []):
    for t in parse(f).iter():
        if ln(t)=='BonusInfo':
            d={ln(c):(c.text or '').strip() for c in t if ln(c)}
            if d.get('Type') and d['Type'] not in B: B[d['Type']]=(d.get('TechCityTrade'), d.get('TechReveal'), d.get('TechObsolete'))
want_b = sys.argv[1].split(',') if len(sys.argv)>1 else []
want_t = sys.argv[2].split(',') if len(sys.argv)>2 else []
want_x = sys.argv[3].split(',') if len(sys.argv)>3 else []
for b in want_b:
    tc=B.get(b,('?','?','?'))
    print('BONUS',b,'trade',tc[0],T.get(tc[0],('?',))[0],'obs',tc[2])
for t in want_t:
    print('TECH',t,T.get(t))
# building xml dump
srcs = {}
for ty in want_x:
    r = rows.get(ty)
    if not r: print('BLD',ty,'NOT IN TSV'); continue
    print('BLD',ty,r['Class'],'buildable',r['Buildable'],'tech',r['EffTech'],r['EffGridX'],'obs',r['ObsoleteTech'],T.get(r['ObsoleteTech'],('',))[0],'src',r['SourceFile'][-40:])
    srcs.setdefault(r['SourceFile'],[]).append(ty)
KEEP=('Prereq','Replacement','ObsoletesTo','bWater','bRiver','iMinAreaSize','Bonus','bPower','bProvides','iHappinessPercent','iHealthPercent','YieldChanges','RiverPlot','CommerceChanges','iPower','bPrereqPower','FreeBuilding','iLineOfSight','YieldModifiers','iHealth','iHappiness','bAutoBuild','iTradeRoutes','iCoastalTradeRoutes')
for f,tys in srcs.items():
    for info in parse(os.path.join(MOD,f)).iter():
        if ln(info)!='BuildingInfo': continue
        ty=[c.text for c in info if ln(c)=='Type']
        if not ty or ty[0] not in tys: continue
        out=[]
        for c in info:
            n=ln(c)
            if n and n.startswith(KEEP):
                s=etree.tostring(c).decode()
                s=re.sub(r'\s+',' ',re.sub(r' xmlns="[^"]*"','',s))
                out.append(s[:300])
        print('   ',ty[0],' | '.join(out))
