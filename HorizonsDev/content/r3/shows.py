# -*- coding: utf-8 -*-
"""Compact effect dump of STAGED info files (one line per entry), for reviewing a batch at a glance.

    python content\\r3\\shows.py <staged xml file> [type fragment ...]
"""
import io, re, sys
from lxml import etree

SKIP = set('Description Civilopedia Strategy Advisor ArtDefineTag MovieDefineTag Flavors fVisibilityPriority ConstructSound '
           'iCostSizeModifier iCostCountModifier iCostMaterialsModifier iCostComplexityModifier Help Button HotKey bAltDown bShiftDown '
           'bCtrlDown iHotKeyPriority UnitMeshGroups FormationType Capture'.split())
LEAF_LIST = ('iYield', 'iCommerce', 'BuildingType', 'MapCategoryType', 'TerrainType', 'BonusType', 'iYieldChange', 'SubCombatType')
SHORT = ('MAPCATEGORY_', 'BUILDING_', 'TECH_', 'SPECIALIST_', 'TERRAIN_', 'BONUS_', 'PROPERTY_', 'UNITCOMBAT_', 'IMPROVEMENT_', 'FEATURE_',
         'PROPERTYSOURCE_', 'GOM_', 'ATTRIBUTE_', 'UNITAI_', 'UNIT_')


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def comp(el):
    ks = [c for c in el if ln(c)]
    if not ks:
        t = (el.text or '').strip()
        if len(t) > 60:
            t = re.sub(r'\s+', ' ', t)[:60] + '...'
        return t
    out = []
    for c in ks:
        inner = [k for k in c if ln(k)]
        if not inner and ln(c) in LEAF_LIST:
            out.append(comp(c))
        else:
            out.append('%s=%s' % (ln(c), comp(c)))
    return '{' + ' '.join(out) + '}'


root = etree.parse(sys.argv[1], etree.XMLParser(remove_comments=True)).getroot()
want = [a.upper() for a in sys.argv[2:]]
n = 0
for e in root.iter():
    k = ln(e)
    if not k or not k.endswith('Info') or k.endswith('Infos'):
        continue
    tn = [c for c in e if ln(c) == 'Type']
    if not tn:
        continue
    t = (tn[0].text or '').strip()
    if want and not any(w in t for w in want):
        continue
    parts = []
    for c in e:
        nm = ln(c)
        if nm is None or nm in SKIP or nm == 'Type':
            continue
        s = comp(c)
        for p in SHORT:
            s = s.replace(p, '')
        parts.append('%s=%s' % (nm, s))
    n += 1
    print('## %s\n   %s\n' % (t, '; '.join(parts)))
print('%d entries' % n)
