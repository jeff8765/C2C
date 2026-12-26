import sys,os,re
from lxml import etree
S=r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
SKIPT={'Description','Civilopedia','Strategy','ArtDefineTag','MovieDefineTag','MapCategoryTypes','Advisor','iCostSizeModifier','iCostCountModifier','iCostMaterialsModifier','iCostComplexityModifier','iHurryCostModifier','fVisibilityPriority','iAsset','Flavors','iConquestProb','iMaxGlobalInstances','bNukeImmune','CommerceChangeDoubleTimes'}
def ln(e): return e.tag.rsplit('}',1)[-1] if isinstance(e.tag,str) else None
def flat(e,ind=''):
    ks=[c for c in e if ln(c)]
    if not ks: return (e.text or '').strip()
    return '{'+', '.join(ln(c)+':'+flat(c) for c in ks)+'}'
for b in sys.argv[1:]:
    tx={}
    gt=etree.parse(os.path.join(S,'staging',b,'XML','GameText','Modules','Horizons','Horizons_%s_CIV4GameText.xml'%b)).getroot()
    for t in gt.iter():
        if ln(t)=='TEXT':
            d={ln(c):(c.text or '') for c in t if ln(c)}
            tx[d['Tag']]=d.get('English')
    r=etree.parse(os.path.join(S,'staging',b,'Modules','Horizons','Horizons_%s_CIV4BuildingInfos.xml'%b),etree.XMLParser(remove_comments=True)).getroot()
    for info in r.iter():
        if ln(info)!='BuildingInfo': continue
        ty=[c.text for c in info if ln(c)=='Type'][0]
        print('=====',ty)
        for c in info:
            n=ln(c)
            if not n or n in SKIPT or n=='Type': continue
            print('  ',n,'=',flat(c))
        print('  STRAT:',tx.get('TXT_KEY_'+ty+'_STRATEGY'))
