# -*- coding: ascii -*-
"""Read-only helper for batch CZ: print live XML entries by Type (comments blanked first).

    python look_cz.py BUILDING_ZOO BUILDING_NATIONAL_ZOO ...      full entries
    python look_cz.py --grep REGEX                                 Types whose entry text matches REGEX
    python look_cz.py --who TAGVALUE                               entries that mention TAGVALUE (Type list)
"""
import os, re, sys, glob, io

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
FILES = (glob.glob(os.path.join(MOD, 'Assets', 'XML', '**', '*.xml'), recursive=True) +
         glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*.xml'), recursive=True))
ENTRY = re.compile(r'<(BuildingInfo|UnitInfo|BonusInfo|TechInfo|ImprovementInfo|SpawnInfo|PromotionInfo|CivicInfo|ProjectInfo|SpecialistInfo|BuildInfo|FeatureInfo|TerrainInfo)>(.*?)</\1>', re.S)
TYPE = re.compile(r'<Type>([^<]+)</Type>')


def blank(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


def entries():
    for f in FILES:
        if 'GameText' in f or 'Schema' in f:
            continue
        try:
            s = io.open(f, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        s = blank(s)
        for m in ENTRY.finditer(s):
            t = TYPE.search(m.group(2))
            if t:
                yield t.group(1), f, m.group(0)


def main():
    a = sys.argv[1:]
    if a and a[0] == '--grep':
        rx = re.compile(a[1], re.I)
        for t, f, e in entries():
            if rx.search(e):
                print(t, os.path.relpath(f, MOD))
        return
    if a and a[0] == '--who':
        for t, f, e in entries():
            if a[1] in e:
                print(t, os.path.relpath(f, MOD))
        return
    want = set(a)
    for t, f, e in entries():
        if t in want:
            print('=====', t, os.path.relpath(f, MOD))
            print(re.sub(r'\n\s*\n', '\n', e))


main()
