import os, glob, csv, collections, pickle
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
A=os.path.join(MOD,'Assets')
def ln(e): return e.tag.rsplit('}',1)[-1] if isinstance(e.tag,str) else None
P=etree.XMLParser(remove_comments=True,recover=True,huge_tree=True)
def infos(f,kind):
    for e in etree.parse(f,P).getroot().iter():
        if ln(e)==kind: yield e
def ch(e,n):
    for c in e:
        if ln(c)==n: return c
def tx(e,n):
    c=ch(e,n); return (c.text or '').strip() if c is not None else ''
def lst(e,n):
    c=ch(e,n)
    if c is None: return []
    out=[]
    for k in c.iter():
        if k is c: continue
        t=(k.text or '').strip()
        if t and t[0].isupper() and '_' in t and not [x for x in k if ln(x)]: out.append(t)
    return out
T={}
for e in infos(os.path.join(A,'XML','Technologies','CIV4TechInfos.xml'),'TechInfo'):
    T[tx(e,'Type')]=(int(tx(e,'iGridX') or 0), tx(e,'Era')[8:11], tx(e,'bDisable'))
B={}
for f in ['CIV4BonusInfos.xml','Manufactured_CIV4BonusInfos.xml','GenMods_CIV4BonusInfos.xml','TradeGoods_CIV4BonusInfos.xml']:
    for e in infos(os.path.join(A,'XML','Terrain',f),'BonusInfo'):
        B.setdefault(tx(e,'Type'),(tx(e,'TechReveal'),tx(e,'TechCityTrade'),tx(e,'TechObsolete')))
rows=list(csv.DictReader(open(os.path.join(S,'survey','buildings_all.tsv'),encoding='utf-8'),delimiter='\t'))
live={r['Type']:r for r in rows if r['Buildable']=='1'}
allrows={r['Type']:r for r in rows}
BL={}
for f in sorted(set(r['SourceFile'] for r in rows)):
    for e in infos(os.path.join(MOD,f),'BuildingInfo'):
        ty=tx(e,'Type')
        if ty in BL: continue
        BL[ty]=dict(tech=tx(e,'PrereqTech'),obs=tx(e,'ObsoleteTech'),repl=lst(e,'ReplacementBuildings'),obsto=tx(e,'ObsoletesToBuilding'),
            bonus=tx(e,'Bonus'),orb=lst(e,'PrereqBonuses'),incity=lst(e,'PrereqInCityBuildings'),orbld=lst(e,'PrereqOrBuildings'),
            water=tx(e,'bWater'),river=tx(e,'bRiver'),terr=lst(e,'PrereqOrTerrain'),pop=tx(e,'iPrereqPopulation'),src=f.split(chr(92))[-1],
            maxg=tx(e,'iMaxGlobalInstances'), andtechs=lst(e,'TechTypes'),vic=lst(e,'PrereqVicinityBonuses'))
# who replaces whom (reverse)
pickle.dump((T,B,BL,live),open(os.path.join(S,'review','f1','facts.pkl'),'wb'))
def t(x): 
    v=T.get(x); return '%s(x%s%s)'%(x[5:],v[0],' DISABLED' if v and v[2]=='1' else '') if v else (x or '-')
def bdesc(b):
    d=BL.get(b)
    if not d: return b+' ??MISSING'
    s='%s[%s live=%s tech=%s obs=%s'%(b[9:],d['src'][:12],'Y' if b in live else 'N',t(d['tech']),t(d['obs']) if d['obs'] else '-')
    if d['repl']: s+=' replBy=%s'%','.join('%s@%s'%(r[9:],t(BL.get(r,{}).get('tech',''))) for r in d['repl'][:6])
    if d['obsto']: s+=' obsTo=%s'%d['obsto'][9:]
    if d['bonus'] or d['orb']: s+=' bonus=%s or=%s'%(d['bonus'],d['orb'])
    if d['incity'] or d['orbld']: s+=' needs=%s/%s'%([x[9:] for x in d['incity']],[x[9:] for x in d['orbld']])
    return s+']'
import sys
for b in sys.argv[1:]:
    bf=os.path.join(S,'staging',b,'Modules','Horizons','Horizons_%s_CIV4BuildingInfos.xml'%b)
    for e in infos(bf,'BuildingInfo'):
        ty=tx(e,'Type'); print('=====',ty,'tech',t(tx(e,'PrereqTech')),'obs',t(tx(e,'ObsoleteTech')))
        refs=set()
        for k in e.iter():
            v=(k.text or '').strip()
            if v.startswith('BUILDING_') and v!=ty: refs.add((ln(k.getparent()) if ln(k)=='BuildingType' else ln(k),v))
            if v.startswith('BONUS_'): print('   bonus %s %s: reveal=%s trade=%s obs=%s'%(ln(k.getparent()) if ln(k)!='Bonus' or True else '',v,*[t(x) for x in B.get(v,('?','?','?'))]))
            if v.startswith('TECH_') and ln(k) not in ('PrereqTech','ObsoleteTech'): print('   tech',ln(k),t(v))
        for p,v in sorted(refs): print('  ',p,bdesc(v))
