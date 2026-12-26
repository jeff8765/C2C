import os,re
from lxml import etree
S=r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
B=os.path.join(S,'staging','IG','Modules','Horizons','Horizons_IG_CIV4BuildingInfos.xml')
T=os.path.join(S,'staging','IG','XML','GameText','Modules','Horizons','Horizons_IG_CIV4GameText.xml')
P=etree.XMLParser(remove_comments=True)
ln=lambda e:e.tag.rsplit('}',1)[-1] if isinstance(e.tag,str) else None
txt={}
for t in etree.parse(T,P).getroot():
    d={ln(c):c.text for c in t if ln(c)}
    txt[d.get('Tag')]=d.get('English')
BOIL={'Type','Description','Civilopedia','Strategy','ArtDefineTag','iCostSizeModifier','iCostCountModifier','iCostMaterialsModifier','iCostComplexityModifier','fVisibilityPriority','MovieDefineTag'}
def flat(e,pre=''):
    out=[]
    ks=[c for c in e if ln(c)]
    if not ks: return [pre+'='+(e.text or '').strip()]
    vals=[(c.text or '').strip() for c in ks if not [x for x in c if ln(x)]]
    if all(not [x for x in c if ln(x)] for c in ks) and len(set(ln(c) for c in ks))==1:
        return [pre+'='+','.join(vals)]
    for c in ks: out+=flat(c,pre+'/'+ln(c) if pre else ln(c))
    return out
for info in etree.parse(B,P).getroot().iter():
    if ln(info)!='BuildingInfo': continue
    ty=info.find('{*}Type').text if info.find('{*}Type') is not None else [c.text for c in info if ln(c)=='Type'][0]
    print('=====',ty, '|', txt.get('TXT_KEY_'+ty))
    for c in info:
        if not ln(c) or ln(c) in BOIL: continue
        for l in flat(c,ln(c)): print('  ',l)
    print('  STRAT:',txt.get('TXT_KEY_'+ty+'_STRATEGY'))
