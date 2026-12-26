# Live culture sea-trade units (UNITCOMBAT_TRADE + DOMAIN_SEA, or MERCHANT_SHIP_HELP): tech, obsolete, cost, culture bonus.
import csv
import os
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
COL = {r['type']: int(r['cost_col']) for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8'), delimiter='\t')}


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else None


def kid(u, tag):
    for c in u:
        if ln(c) == tag:
            return (c.text or '').strip()
    return None


for f in [os.path.join(MOD, 'Assets', 'Modules', 'Cultures', 'Cultures_Cultural_CIV4UnitInfos.xml'),
          os.path.join(MOD, 'Assets', 'XML', 'Units', 'U_Sea_CIV4UnitInfos.xml')]:
    root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    for u in root.iter():
        if ln(u) != 'UnitInfo':
            continue
        if kid(u, 'Domain') == 'DOMAIN_SEA' and kid(u, 'Combat') == 'UNITCOMBAT_TRADE':
            t = kid(u, 'Type')
            pt, ob = kid(u, 'PrereqTech'), kid(u, 'ObsoleteTech')
            arts = [(x.text or '').strip() for x in u.iter() if ln(x) == 'EarlyArtDefineTag'][:1]
            print('%-28s %-22s c%-3s obs %-22s c%-3s cost %-5s bonus %-18s trade %s x%s art %s' % (
                t, pt, COL.get(pt), ob, COL.get(ob), kid(u, 'iCost'), kid(u, 'BonusType'), kid(u, 'iBaseTrade'),
                kid(u, 'iTradeMultiplier'), arts))
