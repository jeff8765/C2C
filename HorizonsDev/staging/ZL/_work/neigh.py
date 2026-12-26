# -*- coding: ascii -*-
"""Print the live ordinary neighbours of every plan tech of F4 / F5 (showb.py's compact dump).
    python neigh.py F4|F5 [max per tech]   -> _work/neigh_<F>.txt"""
import sys, os, io, json
sys.dont_write_bytecode = True
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M
SKIP = set('Type Description Civilopedia Strategy Advisor ArtDefineTag MovieDefineTag Flavors fVisibilityPriority iAsset '
           'ConstructSound iCostSizeModifier iCostCountModifier iCostMaterialsModifier iCostComplexityModifier Help '
           'bGraphicalOnly iAIWeight MapCategoryTypes iHurryCostModifier iConquestProb'.split())


def comp(el):
    kids = [c for c in el if isinstance(c.tag, str)]
    if not kids:
        return (el.text or '').strip()
    return '{' + ' '.join('%s=%s' % (M.ln(c), comp(c)) if len([k for k in c if isinstance(k.tag, str)]) or M.ln(c) not in (
        'iYield', 'iCommerce', 'BuildingType', 'MapCategoryType', 'TerrainType', 'BonusType') else comp(c) for c in kids) + '}'


F = sys.argv[1]
MAXN = int(sys.argv[2]) if len(sys.argv) > 2 else 4
rows = [l.split('\t') for l in io.open(os.path.join(HZ, 'content', 'r14', 'plan', 'infill_r14.tsv'), encoding='utf-8').read().splitlines()[1:]]
techs = []
for r in rows:
    if r[0] == F and r[1] not in techs:
        techs.append(r[1])
R = json.load(open(os.path.join(HZ, 'content', 'r14', 'tools', 'hz_refs_r14.json'), encoding='utf-8'))
m = M.build()
out = []
for t in techs:
    out.append('=== %s (%s)' % (t, R['techs'].get(t, {}).get('desc')))
    n = 0
    for bt, b in R['buildings'].items():
        if b.get('tech') == t and b.get('live') and b.get('cls') not in ('WW', 'NW') and bt in m.buildings:
            e = m.buildings[bt]
            parts = []
            for k, v in e.tags.items():
                if k in SKIP:
                    continue
                s = comp(v)
                for p in ('MAPCATEGORY_', 'BUILDING_', 'TECH_', 'SPECIALIST_', 'TERRAIN_', 'BONUS_', 'PROPERTY_'):
                    s = s.replace(p, '')
                parts.append('%s=%s' % (k, s))
            out.append('## %s | %s | %s\n   %s' % (bt, b.get('name'), b.get('cls'), '; '.join(parts)))
            n += 1
            if n >= MAXN:
                break
    if n == 0:
        out.append('   (no live ordinary building)')
io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'neigh_%s.txt' % F), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('written', len(techs), 'techs')
