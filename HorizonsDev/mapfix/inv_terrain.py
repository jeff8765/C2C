# Task 3a: terrain inventory (space / non-Earth terrains) from both terrain files.
import os
import re
import sys
import json
from common import MOD, P2K, XMLT, SOL, parse, child_text, infos

FILES = [
    ("P2K", os.path.join(P2K, "P2K_CIV4TerrainInfos.xml")),
    ("CORE", os.path.join(XMLT, "CIV4TerrainInfos.xml")),
]

sol_src = open(SOL, 'r').read()
placed_names = set(re.findall(r'T\("([A-Z0-9_]+)"\)', sol_src))

rows = []
all_tags = set()
for (label, path) in FILES:
    root = parse(path)
    for ti in infos(root, "TerrainInfo"):
        for c in ti:
            all_tags.add(c.tag)
        typ = child_text(ti, "Type")
        cats = [c.text.strip() for c in ti.iter("MapCategoryType")]
        ys = [int(y.text.strip()) for y in ti.iter("iYield")]
        d = {
            "file": label,
            "type": typ,
            "cats": cats,
            "yields": ys,
            "bFound": child_text(ti, "bFound", "0"),
            "bFoundCoast": child_text(ti, "bFoundCoast", "0"),
            "bFoundFreshWater": child_text(ti, "bFoundFreshWater", "0"),
            "bWater": child_text(ti, "bWater", "0"),
            "bImpassable": child_text(ti, "bImpassable", "0"),
            "iMovement": child_text(ti, "iMovement", ""),
            "placed": typ in placed_names,
        }
        d["foundable"] = (d["bFound"] == "1" or d["bFoundCoast"] == "1" or d["bFoundFreshWater"] == "1")
        rows.append(d)

print("ALL child tags seen in TerrainInfo:", sorted(all_tags))
print("Total terrains: P2K=%d CORE=%d" % (sum(1 for r in rows if r["file"] == "P2K"), sum(1 for r in rows if r["file"] == "CORE")))

# category histogram
hist = {}
for r in rows:
    key = (r["file"], tuple(r["cats"]))
    hist[key] = hist.get(key, 0) + 1
print("\nMapCategory combos:")
for k in sorted(hist):
    print("  ", k, hist[k])

def is_space(r):
    return "MAPCATEGORY_EARTH" not in r["cats"]

print("\nNON-EARTH TERRAINS (no MAPCATEGORY_EARTH):")
fmt = "%-5s %-32s F=%s FC=%s FFW=%s W=%s Imp=%s mv=%-2s Y=%-9s placed=%-5s cats=%s"
for r in rows:
    if is_space(r):
        print(fmt % (r["file"], r["type"], r["bFound"], r["bFoundCoast"], r["bFoundFreshWater"], r["bWater"], r["bImpassable"], r["iMovement"],
                     "/".join(str(v) for v in r["yields"]), r["placed"], ",".join(c.replace("MAPCATEGORY_", "") for c in r["cats"])))

print("\nEARTH terrains that the map script references by name (should be none):",
      [r["type"] for r in rows if not is_space(r) and r["placed"]])
defined = set(r["type"] for r in rows)
print("Names referenced via T(...) in C2C_Sol.py but NOT defined in either terrain file:", sorted(placed_names - defined))
print("Names referenced via T(...):", len(placed_names))

# Keyword search for bodies the task asks about
kw = ["URANUS", "NEPTUNE", "TITANIA", "OBERON", "MIRANDA", "ARIEL", "UMBRIEL", "TRITON", "NEREID", "PROTEUS",
      "SATURN", "TITAN", "ENCELADUS", "RHEA", "IAPETUS", "DIONE", "TETHYS", "MIMAS", "HYPERION",
      "PLUTO", "CHARON", "CERES", "VESTA", "PALLAS", "ERIS", "KUIPER", "OORT", "ASTEROID", "COMET",
      "JUPITER", "IO", "EUROPA", "GANYMEDE", "CALLISTO", "MERCURY", "VENUS", "SUN", "PHOBOS", "DEIMOS", "MARS", "MARTIAN", "LUNAR", "MOON"]
print("\nKeyword -> terrain types defined:")
for k in kw:
    hits = [r["type"] for r in rows if re.search(r'(^|_)%s(_|$)' % k, r["type"])]
    print("  %-10s %s" % (k, hits))

json.dump(rows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "terrain_rows.json"), "w"), indent=1)
