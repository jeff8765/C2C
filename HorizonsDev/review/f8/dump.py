import os,re
from lxml import etree
S=r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
def ln(e): return e.tag.rsplit('}',1)[-1] if isinstance(e.tag,str) else None
x=etree.parse(os.path.join(S,'staging','HL','Modules','Horizons','Horizons_HL_CIV4BuildingInfos.xml')).getroot()
t=etree.parse(os.path.join(S,'staging','HL','XML','GameText','Modules','Horizons','Horizons_HL_CIV4GameText.xml')).getroot()
TX={}
for e in t.iter():
    if ln(e)=='TEXT':
        TX[e.find('{*}Tag').text]=e.find('{*}English').text
SKIP={'Type','iMaxPlayerInstances','MapCategoryTypes','Description','Civilopedia','Strategy','PrereqAmountBuildings','ArtDefineTag','MovieDefineTag','Flavors','fVisibilityPriority','bNeverCapture','iHurryCostModifier','CommerceChangeDoubleTimes'}
def flat(e,p=''):
    out=[]
    ks=[c for c in e if ln(c)]
    if not ks: return [p+'='+(e.text or '').strip()]
    vals=[(c.text or '').strip() for c in ks if not [d for d in c if ln(d)]]
    if all(not [d for d in c if ln(d)] for c in ks) and len(set(ln(c) for c in ks))==1 and ln(ks[0]) in ('iCommerce','iYield'):
        return [p+'=['+','.join(vals)+']']
    for c in ks: out+=flat(c,p+'/'+ln(c) if p else ln(c))
    return out
for b in x.iter():
    if ln(b)!='BuildingInfo': continue
    ty=b.find('{*}Type').text
    print('==',ty, TX.get('TXT_KEY_'+ty))
    for c in b:
        if ln(c) and ln(c) not in SKIP: print('   ', '; '.join(flat(c,ln(c))))
    print('  STRAT:',TX.get('TXT_KEY_'+ty+'_STRATEGY'))
    p=TX.get('TXT_KEY_'+ty+'_PEDIA'); print('  PEDIA(%d words):'%len(p.split()),p)
