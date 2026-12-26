# -*- coding: ascii -*-
"""Read-only helper: one compact summary per live building (effects only).   python brief_ca.py TYPE [TYPE ...]"""
import re, sys
import xml.etree.ElementTree as ET
from look_ca import entries

SKIP = {'Type', 'Description', 'Civilopedia', 'Strategy', 'Advisor', 'ArtDefineTag', 'MovieDefineTag', 'ConstructSound',
        'fVisibilityPriority', 'iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
        'iCostComplexityModifier', 'Flavors', 'iAsset', 'iConquestProb', 'MapCategoryTypes', 'Button', 'HotKey',
        'iHurryCostModifier', 'bNukeImmune', 'Help'}


def flat(e):
    kids = list(e)
    if not kids:
        return (e.text or '').strip()
    return '[' + ' '.join('%s=%s' % (k.tag, flat(k)) if list(k) or k.tag not in ('iCommerce', 'iYield', 'BuildingType', 'Bonus', 'MapCategoryType') else flat(k) for k in kids) + ']'


want = set(sys.argv[1:])
for t, body, f in entries('BuildingInfo', r'BuildingInfos\.xml$'):
    if t not in want:
        continue
    try:
        root = ET.fromstring('<x>' + body + '</x>')
    except ET.ParseError as ex:
        print(t, 'PARSE', ex)
        continue
    parts = []
    for e in root:
        if e.tag in SKIP:
            continue
        parts.append('%s=%s' % (e.tag, flat(e)))
    print('== %s  ' % t + '; '.join(parts))
    print()
