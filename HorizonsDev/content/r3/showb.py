# -*- coding: utf-8 -*-
# usage: python showb.py TYPE_OR_NAME_SUBSTRING ...   -> compact stat dump of matching live buildings
import sys, os, io, re, pickle
sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\survey")
import c2c_model as M
from lxml import etree
SKIP = set('Type Description Civilopedia Strategy Advisor ArtDefineTag MovieDefineTag Flavors fVisibilityPriority iAsset ConstructSound iCostSizeModifier iCostCountModifier iCostMaterialsModifier iCostComplexityModifier Help bGraphicalOnly iAIWeight'.split())
def comp(el):
    kids=[c for c in el if isinstance(c.tag,str)]
    if not kids:
        return (el.text or '').strip()
    return '{'+' '.join('%s=%s'%(M.ln(c),comp(c)) if len([k for k in c if isinstance(k.tag,str)]) or M.ln(c) not in ('iYield','iCommerce','BuildingType','MapCategoryType','TerrainType','BonusType') else comp(c) for c in kids)+'}'
m = M.build()
pats=[a.upper() for a in sys.argv[1:]]
for t,e in m.buildings.items():
    name=(M.english(m,e.get('Description')) or '')
    if any(p==t or p in t or p in name.upper() for p in pats):
        out=[]
        for k,v in e.tags.items():
            if k in SKIP: continue
            s=comp(v)
            s=s.replace('MAPCATEGORY_','').replace('BUILDING_','').replace('TECH_','').replace('SPECIALIST_','').replace('TERRAIN_','').replace('BONUS_','').replace('PROPERTY_','')
            out.append('%s=%s'%(k,s))
        print('## %s | %s\n   %s\n'%(t,name,'; '.join(out)))
