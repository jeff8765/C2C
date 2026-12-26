# -*- coding: utf-8 -*-
"""Space settler units: how they found cities (bFound vs Actions/MissionType), map categories, tech."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "r7", "bonus_probe"))
from bonus_tables import files_for, parse, txt, ASSETS
seen = set()
for p in files_for(r"CIV4UnitInfos\.xml$"):
    root = parse(p)
    if root is None: continue
    for e in root.iter("UnitInfo"):
        t = txt(e, "Type")
        if t in seen: continue
        seen.add(t)
        acts = e.find("Actions")
        missions = []
        if acts is not None:
            for a in acts:
                missions.append(txt(a, "MissionType") + ("/py" if a.find(".//Python") is not None or "Python" in "".join(x.tag for x in a.iter()) else ""))
        dai = txt(e, "DefaultUnitAI")
        if txt(e, "bFound", "0") == "1" or dai == "UNITAI_SETTLE" or any("PLANET_LAND" in m or "FOUND" in m for m in missions):
            mc = e.find("MapCategoryTypes")
            mcs = ",".join((c.text or "").strip().replace("MAPCATEGORY_", "") for c in mc) if mc is not None else ""
            print("%-28s %-34s found=%s ai=%s tech=%s cats=%s missions=%s" % (t, os.path.basename(p), txt(e, "bFound", "0"), dai, txt(e, "PrereqTech"), mcs, ",".join(missions)))
