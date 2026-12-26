# Census of live culture bonuses: which carry TechReveal / TechCityTrade (comments removed by the parser).
import collections
import os
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
P = os.path.join(MOD, 'Assets', 'Modules', 'Cultures', 'Cultures_CIV4BonusInfos.xml')
parser = etree.XMLParser(remove_comments=True)
root = etree.parse(P, parser).getroot()


def ln(e):
    return etree.QName(e).localname


rows = []
for b in root.iter():
    if not isinstance(b.tag, str) or ln(b) != 'BonusInfo':
        continue
    d = {}
    for c in b:
        if isinstance(c.tag, str):
            d[ln(c)] = (c.text or '').strip()
    rows.append(d)
print('entries', len(rows))
tagsets = collections.Counter(tuple(sorted(d.keys())) for d in rows)
for k, v in tagsets.most_common():
    print(v, k)
rev = collections.Counter(d.get('TechReveal') for d in rows)
print('TechReveal values:', rev.most_common(10))
trade = collections.Counter(d.get('TechCityTrade') for d in rows)
print('TechCityTrade values:', trade.most_common(10))
with_tr = [d['Type'] for d in rows if 'TechReveal' in d]
print('with TechReveal (first 30):', with_tr[:30])
print('without (first 30):', [d['Type'] for d in rows if 'TechReveal' not in d][:30])
