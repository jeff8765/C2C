# -*- coding: ascii -*-
"""Read-only lookups: TechCityTrade of bonuses, existence of terrain / feature / building / unit types.
    python -B lookup.py BONUS_FLINT TERRAIN_MARSH FEATURE_FOREST BUILDING_STORAGE_PIT ...
"""
import glob, sys
import xml.etree.ElementTree as ET

MOD = 'C:/Users/jeffr/Downloads/Caveman2Cosmos/Assets'
want = set(sys.argv[1:])
found = {}
for f in glob.glob(MOD + '/**/*.xml', recursive=True):
    fl = f.replace('\\', '/')
    if '/GameText/' in fl or 'ArtDefines' in fl or '/Scenarios/' in fl:
        continue
    try:
        r = ET.parse(f).getroot()
    except Exception:
        continue
    for t in r.iter():
        if t.tag.split('}')[-1] != 'Type' or t.text not in want:
            continue
        found.setdefault(t.text, []).append(f.split('Assets')[-1])
for f in glob.glob(MOD + '/**/*BonusInfos*.xml', recursive=True):
    try:
        r = ET.parse(f).getroot()
    except Exception:
        continue
    for b in r.iter():
        if b.tag.split('}')[-1] != 'BonusInfo':
            continue
        d = {c.tag.split('}')[-1]: c.text for c in b}
        if d.get('Type') in want:
            print(d.get('Type'), 'TechCityTrade', d.get('TechCityTrade'), 'TechReveal', d.get('TechReveal'),
                  f.split('Assets')[-1])
for w in sorted(want):
    print(w, 'FOUND' if w in found else 'MISSING', (found.get(w) or [''])[0])
