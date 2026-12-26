import os, sys
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
root = etree.parse(os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml'), etree.XMLParser(remove_comments=True)).getroot()
def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None
maxx = int(sys.argv[1]) if len(sys.argv) > 1 else 20
rows = []
for el in root.iter():
    if ln(el) != 'TechInfo':
        continue
    d = {}
    for c in el:
        n = ln(c)
        if n is None:
            continue
        if len(c):
            d[n] = [(g.text or '').strip() for g in c.iter() if ln(g) and not len(g)]
        else:
            d[n] = (c.text or '').strip()
    x = int(d.get('iGridX', '0') or 0)
    if x > maxx:
        continue
    skip = set(['Type', 'Description', 'Civilopedia', 'Help', 'Strategy', 'Advisor', 'iAIWeight', 'iAITradeModifier', 'iCost', 'iAdvancedStartCost', 'iAdvancedStartCostIncrease', 'Era', 'FirstFreeUnit', 'iGridX', 'iGridY', 'Flavors', 'Quote', 'Sound', 'SoundMP', 'Button', 'OrPreReqs', 'AndPreReqs', 'iAsset', 'iPower', 'bDisable', 'bGlobal'])
    extra = '; '.join('%s=%s' % (k, v if isinstance(v, str) else ','.join(v)) for k, v in d.items() if k not in skip and v not in ('0', '', 'NONE'))
    rows.append((x, int(d.get('iGridY', '0') or 0), d['Type'], 'OR:' + ','.join(d.get('OrPreReqs', [])), 'AND:' + ','.join(d.get('AndPreReqs', [])), d.get('bDisable', ''), extra))
rows.sort()
for r in rows:
    print('\t'.join(str(v) for v in r).replace('TECH_', ''))
