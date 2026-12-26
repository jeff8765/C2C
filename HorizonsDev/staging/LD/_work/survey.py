# survey civs and leaders
import collections, sys
from lxml import etree
A = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
P = etree.XMLParser(remove_comments=True)
def ln(e): return e.tag.rsplit('}',1)[-1] if isinstance(e.tag,str) else None
def ch(e,n):
    for c in e:
        if ln(c)==n: return c
def t(e,n):
    c=ch(e,n); return (c.text or '').strip() if c is not None else None
civ = etree.parse(A+r"\XML\Civilizations\CIV4CivilizationInfos.xml",P).getroot()
led = etree.parse(A+r"\XML\Civilizations\CIV4LeaderHeadInfos.xml",P).getroot()
leaders = {}
for L in led.iter():
    if ln(L)!='LeaderHeadInfo': continue
    tr = [t(x,'TraitType') for x in ch(L,'Traits')] if ch(L,'Traits') is not None else []
    leaders[t(L,'Type')] = (t(L,'Description'), tr, t(L,'ArtDefineTag'))
print('leaders', len(leaders))
civs=[]
for C in civ.iter():
    if ln(C)!='CivilizationInfo': continue
    ls = []
    if ch(C,'Leaders') is not None:
        for x in ch(C,'Leaders'):
            if ln(x)=='Leader': ls.append(t(x,'LeaderName'))
    civs.append((t(C,'Type'), t(C,'bPlayable'), t(C,'bAIPlayable'), ls))
print('civs', len(civs))
used=set()
for c in civs:
    print(c[0], 'P=%s AI=%s'%(c[1],c[2]), len(c[3]), ' '.join(x.replace('LEADER_','') for x in c[3]))
    used.update(c[3])
print('leaders not in any civ:', sorted(set(leaders)-used))
tc = collections.Counter(len(v[1]) for v in leaders.values())
print('trait counts per leader', tc)
trc = collections.Counter(x for v in leaders.values() for x in v[1])
print(trc.most_common())
