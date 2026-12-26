# -*- coding: ascii -*-
"""Read-only: one-line effect summary of live entries (for the envelope checks of batch CZ).

    python eff_cz.py BUILDING_A BUILDING_B ...
"""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location('look', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'look_cz.py'))

SKIP = set(['Type', 'Description', 'Civilopedia', 'Strategy', 'Advisor', 'ArtDefineTag', 'MovieDefineTag', 'fVisibilityPriority',
            'ConstructSound', 'iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier',
            'bCenterInCity', 'iAsset', 'Flavors', 'MapCategoryTypes', 'EnabledCivilizationTypes', 'Help'])


def summary(e):
    out = []
    body = re.sub(r'^<BuildingInfo>|</BuildingInfo>$', '', e.strip())
    # top-level children
    depth = 0
    i = 0
    for m in re.finditer(r'<(/?)([A-Za-z0-9_]+)([^>]*)>', body):
        pass
    for m in re.finditer(r'\n\t\t\t<([A-Za-z0-9_]+)>(.*?)</\1>', body, re.S):
        tag, val = m.group(1), m.group(2)
        if tag in SKIP:
            continue
        if '<' in val:
            inner = re.findall(r'<([A-Za-z0-9_]+)>([^<]+)</\1>', val)
            vals = [v for t, v in inner]
            val = ','.join(vals)
            if tag in ('CommerceChanges', 'YieldChanges', 'YieldModifiers', 'CommerceModifiers'):
                val = '/'.join(vals)
        out.append('%s=%s' % (tag, val[:140]))
    return '; '.join(out)


exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'look_cz.py')).read().split('def main')[0])
want = set(sys.argv[1:])
for t, f, e in entries():
    if t in want:
        print('== %s [%s]\n   %s' % (t, os.path.basename(f), summary(e)))
