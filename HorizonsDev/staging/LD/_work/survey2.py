# traits per leader with negativity, favourite civic/religion, flavors
import collections
from lxml import etree
A = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
P = etree.XMLParser(remove_comments=True)
def ln(e): return e.tag.rsplit('}',1)[-1] if isinstance(e.tag,str) else None
def ch(e,n):
    for c in e:
        if ln(c)==n: return c
def t(e,n):
    c=ch(e,n); return (c.text or '').strip() if c is not None else None
tr = etree.parse(A+r"\XML\Civilizations\CIV4TraitInfos.xml",P).getroot()
neg = {}
for T in tr.iter():
    if ln(T)!='TraitInfo': continue
    neg[t(T,'Type')] = (t(T,'bNegativeTrait'), t(T,'iLinePriority'), t(T,'bCivilizationTrait'), t(T,'PromotionLine'))
led = etree.parse(A+r"\XML\Civilizations\CIV4LeaderHeadInfos.xml",P).getroot()
civ = etree.parse(A+r"\XML\Civilizations\CIV4CivilizationInfos.xml",P).getroot()
owner={}
for C in civ.iter():
    if ln(C)!='CivilizationInfo': continue
    if ch(C,'Leaders') is not None:
        for x in ch(C,'Leaders'):
            owner[t(x,'LeaderName')]=t(C,'Type').replace('CIVILIZATION_','')
negc = collections.Counter()
for L in led.iter():
    if ln(L)!='LeaderHeadInfo': continue
    trs = [t(x,'TraitType') for x in ch(L,'Traits')] if ch(L,'Traits') is not None else []
    base = [x for x in trs if not x.endswith('1')]
    n = sum(1 for x in base if neg.get(x,('0',))[0]=='1')
    negc[n]+=1
    fl = ' '.join('%s%s'%(t(f,'FlavorType').replace('FLAVOR_','')[:4],t(f,'iFlavor')) for f in ch(L,'Flavors')) if ch(L,'Flavors') is not None else ''
    print('%-22s %-12s %-55s civ=%-28s rel=%-22s %s | war%s raze%s unit%s peace%s' % (t(L,'Type').replace('LEADER_',''), owner.get(t(L,'Type'),'?'), ' '.join(x.replace('TRAIT_','')+('*' if neg.get(x,('0',))[0]=='1' else '') for x in base), (t(L,'FavoriteCivic') or '').replace('CIVIC_',''), (t(L,'FavoriteReligion') or '').replace('RELIGION_',''), fl, t(L,'iMaxWarRand'), t(L,'iRazeCityProb'), t(L,'iBuildUnitProb'), t(L,'iBasePeaceWeight')))
print(negc)
print({k:v for k,v in neg.items() if not k.endswith('1') and v[0]=='1'})
