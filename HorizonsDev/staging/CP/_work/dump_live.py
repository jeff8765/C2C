# -*- coding: utf-8 -*-
"""Read-only helper of batch CP: dump every live building compactly (one line each) to a scratch file, so that
the envelope of live content near the thread's columns can be read with grep.

    python dump_live.py <out.tsv>
Columns: type, name, tech, tech column (hz_refs), class, cost, effects (compact).
"""
import io, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M

R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
SKIP = set('Type Description Civilopedia Strategy Advisor ArtDefineTag MovieDefineTag Flavors fVisibilityPriority iAsset '
           'ConstructSound iCostSizeModifier iCostCountModifier iCostMaterialsModifier iCostComplexityModifier Help '
           'bGraphicalOnly iAIWeight PrereqTech iCost'.split())


def comp(el):
    kids = [c for c in el if isinstance(c.tag, str)]
    if not kids:
        return (el.text or '').strip()
    return '{' + ' '.join(('%s=%s' % (M.ln(c), comp(c))) if len([k for k in c if isinstance(k.tag, str)]) or M.ln(c) not in (
        'iYield', 'iCommerce', 'BuildingType', 'MapCategoryType', 'TerrainType', 'BonusType') else comp(c) for c in kids) + '}'


m = M.build()
out = []
for t, e in m.buildings.items():
    name = (M.english(m, e.get('Description')) or '')
    tech = ''
    if 'PrereqTech' in e.tags:
        tech = (e.tags['PrereqTech'].text or '').strip()
    col = R['techs'].get(tech, {}).get('gx', '')
    cls = R['buildings'].get(t, {}).get('cls', '')
    cost = (e.tags['iCost'].text or '').strip() if 'iCost' in e.tags else ''
    parts = []
    for k, v in e.tags.items():
        if k in SKIP:
            continue
        s = comp(v)
        for p in ('MAPCATEGORY_', 'BUILDING_', 'TECH_', 'SPECIALIST_', 'TERRAIN_', 'BONUS_', 'PROPERTY_'):
            s = s.replace(p, '')
        parts.append('%s=%s' % (k, s))
    out.append('\t'.join((t, name, tech, str(col), cls, cost, '; '.join(parts))))
io.open(sys.argv[1], 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('%d buildings' % len(out))
