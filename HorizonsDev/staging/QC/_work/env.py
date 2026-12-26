# Envelope helper: live buildings of a class within a tech-column window that carry given top-level tags.
#   python env.py WW 19 31 iHappiness CommerceChanges        (class WW / NW / REG / ALL)
#   python env.py ALL 0 200 @BUILDING_MUSEUM                  (dump one entry, like showb)
import sys, os, re
sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\survey")
import c2c_model as M


def comp(el):
    kids = [c for c in el if isinstance(c.tag, str)]
    if not kids:
        return (el.text or '').strip()
    return '{' + ' '.join(comp(c) if not [k for k in c if isinstance(k.tag, str)] and M.ln(c) in (
        'iYield', 'iCommerce', 'BuildingType', 'MapCategoryType', 'TerrainType', 'BonusType', 'Bonus', 'iCommercePercent')
        else '%s=%s' % (M.ln(c), comp(c)) for c in kids) + '}'


m = M.build()
techs = {}
for t, e in m.techs.items():
    techs[t] = (int(e.get('iGridX') or 0), e.get('bDisable') == '1')
cls_f, lo, hi = sys.argv[1].upper(), int(sys.argv[2]), int(sys.argv[3])
tags = sys.argv[4:]
rows = []
for t, e in m.buildings.items():
    if any(a.startswith('@') for a in tags):
        if not any(a[1:] == t for a in tags):
            continue
    pt = e.get('PrereqTech')
    x, dis = techs.get(pt, (-1, False))
    if dis or e.get('iCost') is None:
        continue
    cls = 'WW' if e.get('iMaxGlobalInstances') == '1' else ('NW' if e.get('iMaxPlayerInstances') == '1' else 'REG')
    if cls_f != 'ALL' and cls != cls_f:
        continue
    if not (lo <= x <= hi):
        continue
    cats = e.list('MapCategoryTypes')
    if cats and 'MAPCATEGORY_EARTH' not in cats:
        continue
    got = []
    for tg in tags:
        if tg.startswith('@'):
            got = ['%s=%s' % (k, comp(v)) for k, v in e.tags.items() if k not in ('Type', 'Description', 'Civilopedia', 'Strategy', 'Help', 'ArtDefineTag', 'MovieDefineTag', 'Flavors')]
            break
        if tg in e.tags:
            got.append('%s=%s' % (tg, comp(e.tags[tg])))
    if got and (len(got) == len(tags) or any(a.startswith('@') for a in tags) or '-any' in sys.argv):
        name = M.english(m, e.get('Description')) or ''
        rows.append((x, cls, t, name, e.get('iCost'), e.get('ObsoleteTech') or '', '; '.join(got)))
rows.sort()
for r in rows:
    s = '%3d %-3s %-40s %-32s c=%-6s obs=%-26s %s' % r
    print(s.replace('BUILDING_', '').replace('MAPCATEGORY_', '').replace('TECH_', ''))
print(len(rows), 'rows')
