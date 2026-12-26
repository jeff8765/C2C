# -*- coding: utf-8 -*-
"""Round 7 engine research: write candidate files for sim_bonus.py - the 29 resources named in the brief, with
plausible terrain rules, in several PLACEMENT VARIANTS, to measure how class and placement order decide whether a
new resource appears at all.  These are test inputs for the engine question, not the authors' final numbers.

    python make_candidates.py            writes cand_<variant>.json for every variant below

Variants
    A_late     existing classes (CROP / LUXURY / PRODUCTION / LIVESTOCK / SEAFOOD), iPlacementOrder as the live
               resources of the kind use (7 land plants, 6 animals, 7 minerals, 8 sea)
    B_early    existing classes, iPlacementOrder 4 for every land resource (sea stays 8)
    C_own0     land resources in a NEW class BONUSCLASS_HZ_NEW with iUniqueRange 0, order 9 (after everything)
    C_own1     the same with class iUniqueRange 1
    D_misc     land resources in the live BONUSCLASS_MISC (iUniqueRange 0), order 9
    R_recommended  as D_misc, but every resource tuned for about 5 copies on a Standard Sol map with the count
               formula of section 1 (iTilesPer = eligible plots / 3.5; sea resources const 100 like land ones)
Latitudes are on the installed scale (equator 0, pole of the Earth disc 14 on C2C_Sol).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

ALL_LAND = ["TERRAIN_ROCKY", "TERRAIN_BADLAND", "TERRAIN_JAGGED", "TERRAIN_BARREN", "TERRAIN_DESERT", "TERRAIN_SCRUB", "TERRAIN_DUNES",
            "TERRAIN_PLAINS", "TERRAIN_GRASSLAND", "TERRAIN_LUSH", "TERRAIN_TAIGA", "TERRAIN_TUNDRA", "TERRAIN_PERMAFROST"]
COASTS = ["TERRAIN_COAST", "TERRAIN_COAST_POLAR", "TERRAIN_COAST_TROPICAL"]
SEAS = ["TERRAIN_SEA", "TERRAIN_SEA_POLAR", "TERRAIN_SEA_TROPICAL"]
OCEANS = ["TERRAIN_OCEAN", "TERRAIN_OCEAN_POLAR", "TERRAIN_OCEAN_TROPICAL"]


def T(*names):
    return ["TERRAIN_" + n for n in names]


def F(*names):
    return ["FEATURE_" + n for n in names]


# name, kind, live class, terrains, features, feature terrains, flags
C = [
    # luxury plants
    ("SAFFRON", "plant", "LUXURY", T("PLAINS", "SCRUB", "ROCKY"), [], [], dict(bHills=1, bFlatlands=1, iMinLatitude=3, iMaxLatitude=8, iTilesPer=96)),
    ("PEPPER", "plant", "LUXURY", T("LUSH"), F("JUNGLE"), T("GRASSLAND", "MUDDY", "MARSH"), dict(bHills=1, bFlatlands=1, iMaxLatitude=4, iTilesPer=48)),
    ("CINNAMON", "plant", "LUXURY", T("LUSH"), F("JUNGLE", "FOREST", "FOREST_ANCIENT"), T("GRASSLAND", "MUDDY"), dict(bHills=1, bFlatlands=1, iMaxLatitude=4, iTilesPer=64)),
    ("GINSENG", "plant", "LUXURY", [], F("FOREST", "FOREST_ANCIENT"), T("GRASSLAND", "PLAINS", "TAIGA", "ROCKY", "LUSH"), dict(bHills=1, bFlatlands=1, iMinLatitude=5, iMaxLatitude=10, iTilesPer=64)),
    ("SANDALWOOD", "plant", "LUXURY", [], F("FOREST", "FOREST_ANCIENT", "SAVANNA", "JUNGLE"), T("GRASSLAND", "PLAINS", "SCRUB", "LUSH"), dict(bHills=1, bFlatlands=1, iMaxLatitude=5, iTilesPer=64)),
    ("COCHINEAL", "plant", "LUXURY", T("SCRUB"), F("CACTUS", "SAVANNA"), T("DESERT", "PLAINS", "DUNES"), dict(bHills=1, bFlatlands=1, iMaxLatitude=6, iTilesPer=32)),
    # minerals
    ("LAPIS_LAZULI", "mineral", "LUXURY", T("ROCKY", "JAGGED", "BADLAND", "BARREN", "TUNDRA"), [], [], dict(bHills=1, bPeaks=1, bFlatlands=1, iTilesPer=24)),
    ("EMERALDS", "mineral", "LUXURY", ALL_LAND, [], [], dict(bHills=1, bPeaks=1, iTilesPer=48)),
    ("OPALS", "mineral", "LUXURY", T("DESERT", "SCRUB", "BADLAND", "BARREN", "DUNES"), [], [], dict(bHills=1, bFlatlands=1, iTilesPer=32)),
    ("SALTPETER", "mineral", "PRODUCTION", T("DESERT", "DUNES", "SALT_FLATS", "BARREN", "SCRUB", "BADLAND"), [], [], dict(bHills=1, bFlatlands=1, iTilesPer=32)),
    ("GUANO", "mineral", "PRODUCTION", T("ROCKY", "BARREN", "JAGGED", "DESERT", "SCRUB", "BADLAND"), [], [], dict(bHills=1, bFlatlands=1, bBonusCoastalOnly=1, iTilesPer=12)),
    ("CINNABAR", "mineral", "PRODUCTION", ALL_LAND, [], [], dict(bHills=1, bPeaks=1, iTilesPer=64)),
    # crops
    ("SORGHUM", "plant", "CROP", T("PLAINS", "SCRUB"), F("SAVANNA", "FLOOD_PLAINS"), T("DESERT", "GRASSLAND"), dict(bFlatlands=1, iMaxLatitude=6, iTilesPer=48)),
    ("MILLET", "plant", "CROP", T("PLAINS", "SCRUB", "GRASSLAND"), F("FLOOD_PLAINS"), T("DESERT"), dict(bFlatlands=1, bHills=1, iMaxLatitude=8, iTilesPer=128)),
    ("TARO", "plant", "CROP", T("MARSH", "MUDDY", "LUSH"), F("JUNGLE", "SWAMP"), T("GRASSLAND"), dict(bFlatlands=1, iMaxLatitude=4, iTilesPer=32)),
    ("CASSAVA", "plant", "CROP", T("LUSH"), F("JUNGLE", "SAVANNA"), T("GRASSLAND", "PLAINS", "MUDDY"), dict(bFlatlands=1, bHills=1, iMaxLatitude=4, iTilesPer=64)),
    ("SOYBEANS", "plant", "CROP", T("GRASSLAND", "PLAINS", "LUSH"), [], [], dict(bFlatlands=1, iMinLatitude=3, iMaxLatitude=9, iTilesPer=128)),
    ("QUINOA", "plant", "CROP", T("ROCKY", "PLAINS", "TAIGA", "SCRUB"), [], [], dict(bHills=1, iTilesPer=32)),
    ("ORANGES", "plant", "CROP", T("LUSH"), F("FOREST", "FOREST_ANCIENT", "SAVANNA"), T("GRASSLAND", "PLAINS"), dict(bFlatlands=1, bHills=1, iMinLatitude=2, iMaxLatitude=7, iTilesPer=64)),
    ("CHILI", "plant", "CROP", T("PLAINS", "SCRUB", "GRASSLAND"), F("SAVANNA"), T("DESERT"), dict(bFlatlands=1, bHills=1, iMaxLatitude=6, iTilesPer=128)),
    # animals
    ("GOATS", "animal", "LIVESTOCK", T("ROCKY", "SCRUB", "BARREN", "BADLAND", "PLAINS"), [], [], dict(bHills=1, iTilesPer=32)),
    ("REINDEER", "animal", "LIVESTOCK", T("TUNDRA", "TAIGA", "PERMAFROST"), F("FOREST"), T("TAIGA"), dict(bHills=1, bFlatlands=1, iMinLatitude=8, iTilesPer=24)),
    ("YAK", "animal", "LIVESTOCK", T("ROCKY", "TUNDRA", "TAIGA", "JAGGED", "BARREN"), [], [], dict(bHills=1, bFlatlands=1, iMinLatitude=4, iTilesPer=32)),
    ("WATER_BUFFALO", "animal", "LIVESTOCK", T("MARSH", "MUDDY", "LUSH"), F("FLOOD_PLAINS", "SWAMP"), T("GRASSLAND", "PLAINS", "DESERT", "SCRUB"), dict(bFlatlands=1, iMaxLatitude=6, iTilesPer=32)),
    # sea (terrain at generation time is plain COAST / OCEAN; the variants are for later checks in a running game)
    ("OYSTERS", "sea", "SEAFOOD", COASTS + ["TERRAIN_LAKE_SHORE"], [], [], dict(iMinAreaSize=10, iMaxLatitude=9, iTilesPer=64, iUniqueRange=3)),
    ("COD", "sea", "SEAFOOD", COASTS + SEAS + OCEANS, [], [], dict(iMinAreaSize=10, iMinLatitude=6, iTilesPer=128, iUniqueRange=3)),
    ("TUNA", "sea", "SEAFOOD", SEAS + OCEANS, [], [], dict(iMinAreaSize=32, iMaxLatitude=8, iTilesPer=128, iUniqueRange=5)),
    ("SALMON", "sea", "SEAFOOD", COASTS + ["TERRAIN_LAKE_SHORE", "TERRAIN_LAKE"], [], [], dict(iMinAreaSize=4, iMinLatitude=7, iTilesPer=32, iUniqueRange=2)),
    ("SPONGES", "sea", "SEAFOOD", COASTS, [], [], dict(iMinAreaSize=10, iMaxLatitude=5, iTilesPer=48, iUniqueRange=3)),
]

# eligible plots on a Standard Sol map at medium sea level (median of 12 simulated maps, sim_std12_D_misc.tsv) / 3.5
ELIGIBLE = {"SAFFRON": 152, "PEPPER": 128, "CINNAMON": 234, "GINSENG": 122, "SANDALWOOD": 327, "COCHINEAL": 79, "LAPIS_LAZULI": 164,
            "EMERALDS": 368, "OPALS": 243, "SALTPETER": 307, "GUANO": 63, "CINNABAR": 368, "SORGHUM": 223, "MILLET": 1005, "TARO": 171,
            "CASSAVA": 181, "SOYBEANS": 517, "QUINOA": 59, "ORANGES": 270, "CHILI": 920, "GOATS": 54, "REINDEER": 241, "YAK": 221,
            "WATER_BUFFALO": 156, "OYSTERS": 607, "COD": 1142, "TUNA": 678, "SALMON": 455, "SPONGES": 377}
TUNED = dict((k, max(4, int(round(v / 3.5)))) for k, v in ELIGIBLE.items())

LIVE_ORDER = {"plant": 7, "mineral": 7, "animal": 6, "sea": 8}


def build(variant):
    out = []
    if variant.startswith("C_own"):
        out.append({"class": "BONUSCLASS_HZ_NEW", "iUniqueRange": int(variant[-1])})
    for name, kind, cls, terr, feat, featterr, flags in C:
        e = {"Type": "BONUS_HZ_" + name, "const": 100, "rands": [25, 25, 25, 25], "iMinAreaSize": 3,
             "terrains": terr, "features": feat, "featterrains": featterr, "mapcats": ["MAPCATEGORY_EARTH"],
             "iUniqueRange": 4, "bArea": 0}
        e.update(flags)
        if kind == "sea":
            e["cls"] = "BONUSCLASS_SEAFOOD"
            e["order"] = 8
            e["const"] = 300
            e["rands"] = [50, 50, 50, 50]
        elif variant == "A_late":
            e["cls"] = "BONUSCLASS_" + cls
            e["order"] = LIVE_ORDER[kind]
        elif variant == "B_early":
            e["cls"] = "BONUSCLASS_" + cls
            e["order"] = 4
        elif variant.startswith("C_own"):
            e["cls"] = "BONUSCLASS_HZ_NEW"
            e["order"] = 9
        elif variant in ("D_misc", "R_recommended"):
            e["cls"] = "BONUSCLASS_MISC"
            e["order"] = 9
        if variant == "R_recommended":
            if kind == "sea":
                e["order"] = 9
                e["const"] = 100
                e["rands"] = [25, 25, 25, 25]
            e["iTilesPer"] = TUNED[name]
        out.append(e)
    return out


def main():
    for v in ("A_late", "B_early", "C_own0", "C_own1", "D_misc", "R_recommended"):
        p = os.path.join(HERE, "cand_%s.json" % v)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(build(v), f, indent=1)
        print("wrote", p)


if __name__ == "__main__":
    main()
