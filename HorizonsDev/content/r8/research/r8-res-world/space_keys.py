# -*- coding: utf-8 -*-
"""Which buildings / units key on which space terrain or map category (live: core + modules, first definition + merge note).
Writes bld_space.tsv, units_found.tsv and prints counts per body."""
import os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "r7", "bonus_probe"))
from bonus_tables import files_for, parse, txt, ASSETS

def lst(e, outer):
    o = e.find(outer)
    if o is None: return []
    r = []
    for c in o:
        if len(c) == 0:
            r.append((c.text or "").strip())
        else:
            # TerrainBoolean-like
            t = c.findtext("TerrainType") or c.findtext("FeatureType")
            if t: r.append(t.strip())
    return r

techs = {}
for p in files_for(r"CIV4TechInfos\.xml$"):
    root = parse(p)
    if root is None: continue
    for e in root.iter("TechInfo"):
        techs[txt(e, "Type")] = (txt(e, "Era"), txt(e, "bDisable", "0"))

blds = collections.OrderedDict()
for p in files_for(r"CIV4BuildingInfos\.xml$"):
    root = parse(p)
    if root is None: continue
    rel = os.path.relpath(p, ASSETS)
    for e in root.iter("BuildingInfo"):
        t = txt(e, "Type")
        if t in blds:
            blds[t]["merge"].append(rel)
            # merged lists: emulate simple override if present
            for k, tag in (("mapcats", "MapCategoryTypes"), ("orterr", "PrereqOrTerrain"), ("andterr", "PrereqAndTerrain")):
                v = lst(e, tag)
                if v: blds[t][k] = v
            continue
        blds[t] = dict(Type=t, file=rel, merge=[], mapcats=lst(e, "MapCategoryTypes"), orterr=lst(e, "PrereqOrTerrain"),
                       andterr=lst(e, "PrereqAndTerrain"), orfeat=lst(e, "PrereqOrFeature"), tech=txt(e, "PrereqTech"),
                       orimp=lst(e, "PrereqOrImprovement"))
rows = []
for t, b in blds.items():
    era, dis = techs.get(b["tech"], ("", "0"))
    b["era"] = era.replace("C2C_ERA_", "") + ("(DIS)" if dis == "1" else "")
    if b["tech"] == "TECH_DUMMY": b["era"] = "DUMMY"
    rows.append(b)

terr_body = {}
for t in ["TERRAIN_LUNAR_DOME", "TERRAIN_LUNAR_MARE", "TERRAIN_LUNAR_HIGHLAND", "TERRAIN_LUNAR_REGOLITH", "TERRAIN_LUNAR_RILLE", "TERRAIN_GREEN_MOON"]: terr_body[t] = "MOON"
for t in ["TERRAIN_MARTIAN_ICE", "TERRAIN_MARTIAN_PERMAFROST", "TERRAIN_MARTIAN_DESERT", "TERRAIN_MARTIAN_DUNES", "TERRAIN_MARTIAN_BARREN", "TERRAIN_MARTIAN_PLAINS", "TERRAIN_MARTIAN_ROCKY", "TERRAIN_GREEN_MARS"]: terr_body[t] = "MARS"
for t in ["TERRAIN_VENUS", "TERRAIN_VENUS_LOWLANDS", "TERRAIN_VENUS_HIGHLANDS"]: terr_body[t] = "VENUS"

out = open(os.path.join(HERE, "bld_space.tsv"), "w", encoding="utf-8", newline="\n")
out.write("Type\tfile\tera\tmapcats\torterr\tandterr\torfeat\torimp\tmerge\n")
cnt_cat = collections.Counter(); cnt_terr = collections.Counter(); per_terr = collections.defaultdict(list)
for b in rows:
    sp_terr = [x for x in b["orterr"] + b["andterr"] if x.startswith("TERRAIN_") and x not in (
        "TERRAIN_GRASSLAND",)]
    space = [x for x in b["orterr"] + b["andterr"] if "TERRAIN_" in x and x in terr_body or x in (
        "TERRAIN_MERCURY", "TERRAIN_JUPITER", "TERRAIN_IO", "TERRAIN_EUROPA", "TERRAIN_GANYMEDE", "TERRAIN_CALLISTO", "TERRAIN_SATURN", "TERRAIN_TITAN",
        "TERRAIN_ENCELADUS", "TERRAIN_URANUS", "TERRAIN_UMBRIEL", "TERRAIN_NEPTUNE", "TERRAIN_TRITON", "TERRAIN_METHANE_OCEAN", "TERRAIN_SUBSURFACE_OCEAN",
        "TERRAIN_LAVA_OCEAN", "TERRAIN_ASTEROID_SURFACE", "TERRAIN_KUIPER_BELT_OBJECT", "TERRAIN_SUN", "TERRAIN_ORBIT", "TERRAIN_CISLUNAR_SPACE",
        "TERRAIN_INNER_SOLAR_SYSTEM", "TERRAIN_OUTER_SOLAR_SYSTEM", "TERRAIN_TRANSNEPTUNIAN_SPACE")]
    nonearth_cat = [c for c in b["mapcats"] if c != "MAPCATEGORY_EARTH"]
    if not space and not nonearth_cat:
        continue
    live = b["era"] not in ("DUMMY",) and "(DIS)" not in b["era"]
    out.write("\t".join([b["Type"], b["file"], b["era"], ",".join(b["mapcats"]), ",".join(b["orterr"]), ",".join(b["andterr"]),
                         ",".join(b["orfeat"]), ",".join(b["orimp"]), ",".join(b["merge"])]) + "\n")
    if live:
        for c in b["mapcats"]: cnt_cat[c] += 1
        for x in set(b["orterr"] + b["andterr"]):
            cnt_terr[x] += 1; per_terr[x].append(b["Type"])
out.close()
print("live buildings by map category (non-Earth-only buildings listing it):")
for k, v in cnt_cat.most_common(): print("  %-32s %d" % (k, v))
print("live buildings by terrain prereq (Or/And):")
for k, v in cnt_terr.most_common(): print("  %-32s %d" % (k, v))
# buildings whose terrain list is ONLY Martian non-green terrains
print("\nMars buildings listing Martian terrains, with/without GREEN_MARS:")
for x in ("MARS", "MOON", "VENUS"):
    lst_b = [b for b in rows if any(terr_body.get(t) == x for t in b["orterr"] + b["andterr"]) and b["era"] != "DUMMY" and "(DIS)" not in b["era"]]
    green = "TERRAIN_GREEN_MARS" if x == "MARS" else "TERRAIN_GREEN_MOON"
    print(x, len(lst_b), "with green:", sum(1 for b in lst_b if green in b["orterr"] + b["andterr"]),
          "AND-terrain users:", sum(1 for b in lst_b if any(terr_body.get(t) == x for t in b["andterr"])))

# units that found cities
units = collections.OrderedDict()
for p in files_for(r"CIV4UnitInfos\.xml$"):
    root = parse(p)
    if root is None: continue
    rel = os.path.relpath(p, ASSETS)
    for e in root.iter("UnitInfo"):
        t = txt(e, "Type")
        if t in units: continue
        units[t] = (rel, e)
uo = open(os.path.join(HERE, "units_found.tsv"), "w", encoding="utf-8", newline="\n")
uo.write("Type\tfile\ttech\tera\tmapcats\tdomain\tbFound\tbuilds_terra\n")
for t, (rel, e) in units.items():
    builds = lst(e, "Builds")
    terra = [b for b in builds if "TERRAFORM" in b or "PARATERRA" in b or "PLACE_" in b]
    if txt(e, "bFound", "0") == "1" or terra:
        era, dis = techs.get(txt(e, "PrereqTech"), ("", "0"))
        uo.write("\t".join([t, rel, txt(e, "PrereqTech"), era.replace("C2C_ERA_", "") + ("(DIS)" if dis == "1" else ""), ",".join(lst(e, "MapCategoryTypes")),
                            txt(e, "Domain"), txt(e, "bFound", "0"), ",".join(terra)]) + "\n")
uo.close()
