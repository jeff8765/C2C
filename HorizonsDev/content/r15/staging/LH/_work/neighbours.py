# -*- coding: ascii -*-
"""Read-only: live buildings on technologies of live columns LO..HI, with kind, cost, map categories, effects and
wonder_rebalance value per 1,000 hammers.   python neighbours.py LO HI [filter]"""
import glob, os, sys, re
import xml.etree.ElementTree as ET
sys.dont_write_bytecode = True
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
sys.path.insert(0, os.path.join(MOD, 'HorizonsDev', 'tools'))
import wonder_rebalance as WR  # noqa

lo, hi = int(sys.argv[1]), int(sys.argv[2])
flt = sys.argv[3] if len(sys.argv) > 3 else ''
col, era, dis = {}, {}, set()
for p in glob.glob(os.path.join(MOD, 'Assets', '**', '*TechInfos*.xml'), recursive=True):
    if not p.endswith('.xml'):
        continue
    for t in ET.parse(p).getroot().iter():
        if WR.local(t.tag) == 'TechInfo':
            k = WR.kids(t)
            ty = WR.text(k.get('Type'))
            if not ty:
                continue
            if k.get('iGridX') is not None:
                col[ty] = int(WR.text(k.get('iGridX')) or 0)
            if WR.text(k.get('Era')):
                era[ty] = WR.text(k.get('Era'))
            if WR.text(k.get('bDisable')) == '1':
                dis.add(ty)
tech_era, entries = WR.load_game()
SKIP = ('Type', 'Description', 'Civilopedia', 'Strategy', 'Advisor', 'ArtDefineTag', 'MovieDefineTag', 'Flavors',
        'fVisibilityPriority', 'iAsset', 'ConstructSound', 'iCostSizeModifier', 'iCostCountModifier',
        'iCostMaterialsModifier', 'iCostComplexityModifier', 'iConquestProb', 'PrereqTech', 'iCost', 'Help',
        'MapCategoryTypes', 'iHurryCostModifier', 'bNeverCapture', 'bNukeImmune', 'iMaxGlobalInstances',
        'iMaxPlayerInstances', 'HotKey', 'BuildingClassType', 'iOrderPriority')


def flat(e):
    if len(e) == 0:
        return WR.text(e)
    vals = [flat(c) for c in e]
    return '[' + ','.join(vals) + ']'


rows = []
for t, ents in entries.items():
    (rel, k), tech = WR.effective(ents)
    if tech not in col or tech in dis:
        continue
    c = col[tech]
    if not lo <= c <= hi:
        continue
    cost = WR.num(k, 'iCost')
    if cost <= 0:
        continue
    kind = 'WW' if WR.text(k.get('iMaxGlobalInstances')) == '1' else ('NW' if WR.text(k.get('iMaxPlayerInstances')) == '1' else 'REG')
    cats = [WR.text(x).replace('MAPCATEGORY_', '')[:4] for x in (k.get('MapCategoryTypes') if k.get('MapCategoryTypes') is not None else [])]
    e = WR.era_index(era.get(tech, ''))
    v = WR.value(k, e) if e >= 0 else 0
    v = sum(v[1].values()) if isinstance(v, tuple) else v
    eff = ' '.join('%s=%s' % (n, re.sub(r'\s+', '', flat(x))) for n, x in k.items() if n not in SKIP)
    line = '%3d %-3s %-45s %-32s %6d %5.1f %-10s %s' % (c, kind, t[9:], tech[5:], cost, v * 1000.0 / cost, '/'.join(cats), eff[:400])
    if flt and flt not in line:
        continue
    rows.append((c, kind, line))
for r in sorted(rows):
    print(r[2])
