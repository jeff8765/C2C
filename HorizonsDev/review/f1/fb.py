import pickle,os
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
T,B,BL,live=pickle.load(open(os.path.join(S,'review','f1','facts.pkl'),'rb'))
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
P=etree.XMLParser(remove_comments=True,recover=True,huge_tree=True)
def ln(e): return e.tag.rsplit('}',1)[-1] if isinstance(e.tag,str) else None
g=lambda x:T.get(x,(None,))[0]
for f in ['GreatWonders_CIV4BuildingInfos.xml','NationalWonders_CIV4BuildingInfos.xml']:
  for e in etree.parse(os.path.join(MOD,'Assets','XML','Buildings',f),P).getroot().iter():
    if ln(e)!='BuildingInfo': continue
    d={ln(c):(c.text or '').strip() for c in e if ln(c)}
    fb=d.get('FreeBuilding')
    if not fb or d['Type'] not in live: continue
    fbi=BL.get(fb,{})
    print(d['Type'][9:], 'tech',g(d.get('PrereqTech')),'obs',d.get('ObsoleteTech','-')[5:],g(d.get('ObsoleteTech')),'| free',fb[9:],'obs',fbi.get('obs','')[5:],g(fbi.get('obs')),'obsTo',fbi.get('obsto','')[9:])
