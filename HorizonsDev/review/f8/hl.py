import os, glob, json, csv, re
from lxml import etree
S=r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD=r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R=json.load(open(os.path.join(S,'tools','hz_refs.json'),encoding='utf-8'))
T=R['techs']
def ln(e): return e.tag.rsplit('}',1)[-1] if isinstance(e.tag,str) else None
def P(p): return etree.parse(p,etree.XMLParser(remove_comments=True,recover=True,huge_tree=True)).getroot()
def tx(t):
    if not t: return None
    d=T.get(t); return (d['x'], d['enabled']) if d else ('?','?')
# staged
staged={}
for f in glob.glob(os.path.join(S,'staging','*','Modules','Horizons','*_CIV4BuildingInfos.xml')):
    b=f.split(os.sep)[-4]
    for i in P(f).iter():
        if ln(i)=='BuildingInfo':
            staged[i.findtext('{*}Type') or [c.text for c in i if ln(c)=='Type'][0]]=(b,i)
rows={r['Type']:r for r in csv.DictReader(open(os.path.join(S,'survey','buildings_all.tsv'),encoding='utf-8'),delimiter='\t')}
# live element lookup for members
need=set()
_,_=None,None
hl=[(t,e) for t,(b,e) in staged.items() if b=='HL']
for t,e in hl:
    for pb in e.iter():
        if ln(pb)=='PrereqBuilding':
            need.add([c.text for c in pb if ln(c)=='BuildingType'][0])
live={}
for t in need:
    if t in rows and t not in staged:
        f=os.path.join(MOD,rows[t]['SourceFile'])
        for i in P(f).iter():
            if ln(i)=='BuildingInfo' and [c.text for c in i if ln(c)=='Type'][0]==t:
                live[t]=i;break
def g(e,tag):
    for c in e:
        if ln(c)==tag: return (c.text or '').strip()
def lst(e,tag):
    for c in e:
        if ln(c)==tag: return [(x.text or '').strip() for x in c if ln(x)]
    return []
for t,e in hl:
    nt=g(e,'PrereqTech')
    print('==',t,nt,tx(nt),'cost',g(e,'iCost'),'pop',g(e,'iPrereqPopulation'),'obs',g(e,'ObsoleteTech'),'maxP',g(e,'iMaxPlayerInstances'),'maxG',g(e,'iMaxGlobalInstances'),'neverCap',g(e,'bNeverCapture'))
    mx=0; obsx=[]
    for pb in e.iter():
        if ln(pb)!='PrereqBuilding': continue
        m=[c.text for c in pb if ln(c)=='BuildingType'][0]; n=[c.text for c in pb if ln(c)=='iNumBuildingNeeded'][0]
        src='STAGED '+staged[m][0] if m in staged else ('LIVE' if m in live else 'MISSING')
        me=staged[m][1] if m in staged else live.get(m)
        if me is None: print('   ',m,'MISSING'); continue
        cls='WW' if g(me,'iMaxGlobalInstances')=='1' else ('NW' if g(me,'iMaxPlayerInstances')=='1' else 'REG')
        mt=g(me,'PrereqTech'); mo=g(me,'ObsoleteTech')
        extra=[g(me,'PrereqTech')]+lst(me,'TechTypes')
        xs=[tx(z)[0] for z in extra if z]
        mx=max([mx]+[x for x in xs if isinstance(x,int)])
        if mo: obsx.append((tx(mo)[0],m))
        rel=[k+'='+g(me,k) for k in ('PrereqReligion','ReligionType','StateReligion','PrereqCorporation','PrereqCivic','PrereqGameOption','bNeedStateReligionInCity','PrereqVicinityBonus') if g(me,k)]
        print('    %-44s n=%s %-10s %s tech=%s x%s obs=%s %s buildable=%s repl=%s %s'%(m,n,src,cls,mt,xs,mo,tx(mo),rows.get(m,{}).get('Buildable','staged'),lst(me,'ReplacementBuildings'),rel))
    nx=tx(nt)[0]
    print('   NW tech x%s, last member x%s %s; member obsoletes: %s'%(nx,mx,'OK' if nx>=mx else 'NW BEFORE MEMBER', sorted(obsx)))
