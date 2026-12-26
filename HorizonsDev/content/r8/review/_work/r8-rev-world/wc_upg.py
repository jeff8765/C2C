import glob, os
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
T = ('UNIT_TRADE_CARAVAN', 'UNIT_WARGALLEY', 'UNIT_SLOOP', 'UNIT_FIGURINE_POTTER', 'UNIT_HAIDA_WAR_CANOE', 'UNIT_BILOG')
def ln(e): return etree.QName(e).localname if isinstance(e.tag, str) else None
for f in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Units', '*UnitInfos.xml')) + glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*UnitInfos.xml'), recursive=True):
    try: root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    except Exception: continue
    for u in root.iter():
        if ln(u) != 'UnitInfo': continue
        d = {ln(c): c for c in u if ln(c)}
        t = (d['Type'].text or '').strip() if 'Type' in d else ''
        if t not in T: continue
        g = {}
        for k in ('PrereqTech', 'ObsoleteTech', 'BonusType', 'PrereqAndBuildings', 'PrereqOrBuildings', 'PrereqBonuses', 'TrainCondition', 'UnitUpgrades', 'TechTypes'):
            if k in d:
                g[k] = [(x.text or '').strip() for x in d[k].iter() if ln(x) and not len(x)] or (d[k].text or '').strip()
        print(t, os.path.basename(f), g)
