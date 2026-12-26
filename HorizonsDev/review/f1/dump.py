import sys, os, re
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
def ln(e): return e.tag.rsplit('}',1)[-1] if isinstance(e.tag,str) else None
SKIP={'Type','Description','Civilopedia','Strategy','Advisor','ArtDefineTag','MovieDefineTag','iCostSizeModifier','iCostCountModifier','iCostMaterialsModifier','iCostComplexityModifier','iHurryCostModifier','fVisibilityPriority','iAsset','iConquestProb','iMaxGlobalInstances','MapCategoryTypes','Flavors','bNukeImmune'}
for b in sys.argv[1:]:
    bf=os.path.join(S,'staging',b,'Modules','Horizons','Horizons_%s_CIV4BuildingInfos.xml'%b)
    tf=os.path.join(S,'staging',b,'XML','GameText','Modules','Horizons','Horizons_%s_CIV4GameText.xml'%b)
    txt={}
    for t in etree.parse(tf).getroot():
        if ln(t)=='TEXT':
            d={ln(c):c.text for c in t if ln(c)}
            txt[d['Tag']]=d.get('English')
    for info in etree.parse(bf).getroot().iter():
        if ln(info)!='BuildingInfo': continue
        ty=[c.text for c in info if ln(c)=='Type'][0]
        out=[]
        def w(el,p):
            for c in el:
                n=ln(c)
                if not n or (not p and n in SKIP): continue
                ks=[k for k in c if ln(k)]
                if ks:
                    if all(not [x for x in k if ln(x)] for k in ks) and len(ks)<=6:
                        out.append('%s%s: %s'%(p,n,' '.join('%s=%s'%(ln(k),(k.text or '').strip()) if not ln(k).startswith(('iCommerce','iYield')) else (k.text or '').strip() for k in ks)))
                    else:
                        w(c,p+n+'/')
                else:
                    out.append('%s%s=%s'%(p,n,(c.text or '').strip()))
        w(info,'')
        print('=====',b,ty, txt.get('TXT_KEY_'+ty))
        print('   '+'\n   '.join(out))
        print('  STRAT:',txt.get('TXT_KEY_'+ty+'_STRATEGY'))
