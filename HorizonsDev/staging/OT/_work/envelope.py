# -*- coding: utf-8 -*-
"""Envelope probe: live orbital buildings (CISLUNAR / SOLAR_SYSTEM) that carry a given tag; prints Type, tech and the tag's values."""
import os, sys, glob, json, io
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
files = glob.glob(os.path.join(MOD, 'Assets', 'Modules', 'Pepper2000', '*_CIV4BuildingInfos.xml')) + \
    glob.glob(os.path.join(MOD, 'Assets', 'Modules', 'FutureBuildings', '*_CIV4BuildingInfos.xml')) + \
    glob.glob(os.path.join(MOD, 'Assets', 'Modules', 'Horizons', '*_CIV4BuildingInfos.xml')) + \
    glob.glob(os.path.join(HZ, 'staging', 'OH', 'Modules', 'Horizons', '*_CIV4BuildingInfos.xml'))
want = sys.argv[1:]


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


rows = []
for f in files:
    root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    for b in root.iter():
        if ln(b) != 'BuildingInfo':
            continue
        d = dict((ln(c), c) for c in b if ln(c))
        cats = [c.text for c in d['MapCategoryTypes']] if 'MapCategoryTypes' in d else []
        if not ('MAPCATEGORY_CISLUNAR' in cats or 'MAPCATEGORY_SOLAR_SYSTEM' in cats):
            continue
        tech = (d['PrereqTech'].text if 'PrereqTech' in d else '') or ''
        t = R['techs'].get(tech)
        if t is None or not t['enabled']:
            continue
        for w in want:
            if w in d:
                vals = ' '.join((x.text or '').strip() for x in d[w].iter() if not len(x))
                ww = 'WW' if 'iMaxGlobalInstances' in d else ('NW' if 'iMaxPlayerInstances' in d else '')
                rows.append((t['x'], d['Type'].text[9:], w, vals, ww, os.path.basename(f)[:14]))
rows.sort()
for r in rows:
    print('x%d %-44s %s=%s %s [%s]' % r)
print(len(rows), 'rows')
