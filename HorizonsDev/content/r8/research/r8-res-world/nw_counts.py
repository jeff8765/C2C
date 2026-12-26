# -*- coding: utf-8 -*-
"""Counts after rounds 6/7: natural wonders (FEATURE *_PLATY_*), map resources, font indices of map resources."""
import os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "r7", "bonus_probe"))
from bonus_tables import files_for, parse, txt, ASSETS

feat = collections.OrderedDict()
for p in files_for(r"CIV4FeatureInfos\.xml$"):
    root = parse(p)
    if root is None: continue
    for e in root.iter("FeatureInfo"):
        t = txt(e, "Type")
        if t not in feat: feat[t] = (os.path.relpath(p, ASSETS), e)
nw = [(t, r, e) for t, (r, e) in feat.items() if "_PLATY_" in t and txt(e, "bGraphicalOnly", "0") != "1"]
by = collections.Counter(r for t, r, e in nw)
print("features total", len(feat), "natural wonders", len(nw), dict(by))
sp = []
spaceT = ("MERCURY", "VENUS", "LUNAR", "MARTIAN", "JUPITER", "SATURN", "URANUS", "NEPTUNE", "IO", "EUROPA", "GANYMEDE", "CALLISTO", "TITAN",
          "ENCELADUS", "UMBRIEL", "TRITON", "ASTEROID", "KUIPER", "SUN", "SOLAR", "CISLUNAR", "METHANE", "TRANSNEPTUNIAN", "ORBIT")
for t, r, e in nw:
    o = e.find("TerrainBooleans")
    ts = [x.findtext("TerrainType") for x in o] if o is not None else []
    if any(any(s in (x or "") for s in spaceT) for x in ts):
        sp.append((t, ",".join(x.replace("TERRAIN_", "") for x in ts)))
print("space natural wonders:", len(sp))
for s in sp: print("   ", s)

bon = collections.OrderedDict()
for p in files_for(r"CIV4BonusInfos\.xml$"):
    root = parse(p)
    if root is None: continue
    for e in root.iter("BonusInfo"):
        t = txt(e, "Type")
        if t not in bon: bon[t] = (os.path.relpath(p, ASSETS), e)
mapb = [(t, r, e) for t, (r, e) in bon.items() if int(txt(e, "iPlacementOrder", "-1") or -1) > -1]
print("bonuses", len(bon), "map resources", len(mapb), dict(collections.Counter(r for t, r, e in mapb)))
cls = collections.Counter(txt(e, "BonusClassType") for t, r, e in mapb)
print("classes", dict(cls))
spaceb = [t for t, r, e in mapb if any(x.text and x.text.strip() != "MAPCATEGORY_EARTH" for x in (e.find("MapCategoryTypes") or []))]
print("map resources with a non-Earth map category:", len(spaceb), spaceb)
