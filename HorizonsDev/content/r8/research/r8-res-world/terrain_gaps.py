# -*- coding: utf-8 -*-
"""For each terrain kind: which buildable, non-military, non-placeholder improvements are valid on it by TERRAIN (not by bonus),
per era. Hills / peaks / fresh water / river flags are listed separately. Output terrain_gaps.tsv + printout."""
import os, csv, collections
HERE = os.path.dirname(os.path.abspath(__file__))
imps = list(csv.DictReader(open(os.path.join(HERE, "improvements.tsv"), encoding="utf-8"), delimiter="\t"))
builds = list(csv.DictReader(open(os.path.join(HERE, "builds.tsv"), encoding="utf-8"), delimiter="\t"))
built = set(b["imp"] for b in builds if b["imp"])
up = set(i["upgrade"] for i in imps if i["upgrade"])
ERAS = ["PREHISTORIC", "ANCIENT", "CLASSICAL", "MEDIEVAL", "RENAISSANCE", "INDUSTRIAL", "ATOMIC", "INFORMATION", "NANOTECH", "TRANSHUMAN", "GALACTIC"]
groups = collections.OrderedDict([
    ("sea", ["COAST", "COAST_POLAR", "COAST_TROPICAL", "SEA", "OCEAN", "LAKE", "LAKE_SHORE", "@WATER"]),
    ("grass/plains/lush", ["GRASSLAND", "PLAINS", "LUSH", "SCRUB", "MUDDY"]),
    ("desert/dunes/salt", ["DESERT", "DUNES", "SALT_FLATS", "BARREN"]),
    ("tundra/taiga/permafrost/ice", ["TUNDRA", "TAIGA", "PERMAFROST", "ICE"]),
    ("rocky/badland/jagged", ["ROCKY", "BADLAND", "JAGGED"]),
    ("marsh", ["MARSH"]),
    ("hills", ["@HILLS"]),
    ("peak", ["@PEAK", "PEAK"]),
    ("Moon", ["LUNAR_REGOLITH", "LUNAR_MARE", "LUNAR_HIGHLAND", "LUNAR_DOME", "LUNAR_RILLE", "GREEN_MOON"]),
    ("Mars", ["MARTIAN_PLAINS", "MARTIAN_BARREN", "MARTIAN_ROCKY", "MARTIAN_ICE", "MARTIAN_DESERT", "MARTIAN_DUNES", "MARTIAN_PERMAFROST", "GREEN_MARS"]),
    ("Venus", ["VENUS", "VENUS_LOWLANDS", "VENUS_HIGHLANDS"]),
    ("Mercury", ["MERCURY"]),
    ("Galilean+Titan+ice moons", ["IO", "EUROPA", "GANYMEDE", "CALLISTO", "TITAN", "ENCELADUS", "UMBRIEL", "TRITON"]),
    ("giant planets", ["JUPITER", "SATURN", "URANUS", "NEPTUNE"]),
    ("orbit/cislunar", ["ORBIT", "CISLUNAR_SPACE"]),
    ("inner/outer/TNO space", ["INNER_SOLAR_SYSTEM", "OUTER_SOLAR_SYSTEM", "TRANSNEPTUNIAN_SPACE"]),
    ("asteroid/KBO", ["ASTEROID_SURFACE", "KUIPER_BELT_OBJECT", "#ASTEROIDS"]),
])
res = collections.OrderedDict()
for g, keys in groups.items():
    per = collections.defaultdict(list)
    for i in imps:
        if i["bMilitary"] == "1" or i["bGraphical"] == "1": continue
        if i["Type"] not in built and i["Type"] not in up: continue
        era = i["era"].replace("(DISABLED)", "")
        if "DISABLED" in i["era"]: continue
        ts = set(x.replace("TERRAIN_", "") for x in i["terrains"].split(",") if x)
        fs = set(x.replace("FEATURE_", "") for x in i["features"].split(",") if x)
        ok = False
        for k in keys:
            if k == "@WATER" and i["bWater"] == "1": ok = True
            elif k == "@HILLS" and i["bHills"] == "1": ok = True
            elif k == "@PEAK" and i["bPeak"] == "1": ok = True
            elif k.startswith("#") and k[1:] in fs: ok = True
            elif k in ts: ok = True
        if ok:
            per[era].append(i["Type"].replace("IMPROVEMENT_", "").lower())
    res[g] = per
with open(os.path.join(HERE, "terrain_gaps.tsv"), "w", encoding="utf-8", newline="\n") as f:
    f.write("group\t" + "\t".join(ERAS) + "\n")
    for g, per in res.items():
        f.write(g + "\t" + "\t".join(",".join(per.get(e, [])) for e in ERAS) + "\n")
for g, per in res.items():
    print(g)
    for e in ERAS:
        if per.get(e): print("   %-12s %s" % (e, ", ".join(per[e])))
