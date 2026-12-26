# Python 3.  Reads the INSTALLED mod's XML (read-only) and writes stubdata.py: plain literals that the
# engine emulator (civstub.py) loads under both Python 2.4.1 and Python 3.
#
#   python gen_stubdata.py            -> stubdata.py           (this install: "Rescaled Latitude Limits" XML)
#   python gen_stubdata.py upstream   -> stubdata_upstream.py  (same, but bonus latitudes from stock C2C XML)
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from common import MOD, parse, child_text, infos  # noqa: E402

ASSETS = os.path.join(MOD, "Assets")
UPSTREAM_BONUS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "c2c_src", "upstream_xml", "CIV4BonusInfos.xml")


def itext(el, name, default=0):
    t = child_text(el, name)
    if t is None or t == "":
        return default
    return int(t)


def ftext(el, name, default=0.0):
    t = child_text(el, name)
    if t is None or t == "":
        return default
    return float(t)


def terrains():
    out = []
    seen = {}
    for path in (os.path.join(ASSETS, "XML", "Terrain", "CIV4TerrainInfos.xml"),
                 os.path.join(ASSETS, "Modules", "Pepper2000", "P2K_CIV4TerrainInfos.xml")):
        for ti in infos(parse(path), "TerrainInfo"):
            name = child_text(ti, "Type")
            cats = tuple(c.text.strip() for c in ti.iter("MapCategoryType") if c.text)
            row = (name, itext(ti, "iDistanceToLand"), itext(ti, "bFound"), itext(ti, "bImpassable"), cats,
                   itext(ti, "bFreshWaterTerrain"))
            if name in seen:
                continue
            seen[name] = 1
            out.append(row)
    return out


def art_varieties():
    counts = {}
    for path in (os.path.join(ASSETS, "XML", "Art", "CIV4ArtDefines_Feature.xml"),
                 os.path.join(ASSETS, "Modules", "Pepper2000", "P2K_CIV4ArtDefines_Feature.xml"),
                 os.path.join(ASSETS, "Modules", "Bad_Karma", "War_Of_The_Worlds", "AlienPlants_CIV4ArtDefines_Feature.xml")):
        for fa in infos(parse(path), "FeatureArtInfo"):
            counts.setdefault(child_text(fa, "Type"), len(list(fa.iter("FeatureVariety"))))
    return counts


def features():
    art = art_varieties()
    out = []
    seen = {}
    flags = ("bNoCoast", "bNoRiver", "bNoAdjacent", "bRequiresFlatlands", "bRequiresRiver", "bCoastalOnly",
             "bAddsFreshWater", "bNoCity", "bNoImprovement", "bNoBonus", "bCountsAsPeak", "bImpassable")
    for path in (os.path.join(ASSETS, "XML", "Terrain", "CIV4FeatureInfos.xml"),
                 os.path.join(ASSETS, "Modules", "Pepper2000", "P2K_CIV4FeatureInfos.xml"),
                 os.path.join(ASSETS, "Modules", "Bad_Karma", "War_Of_The_Worlds", "AlienPlants_CIV4FeatureInfos.xml")):
        for fi in infos(parse(path), "FeatureInfo"):
            name = child_text(fi, "Type")
            if name in seen:
                continue
            seen[name] = 1
            terr = []
            for tb in fi.iter("TerrainBoolean"):
                if itext(tb, "bTerrain"):
                    terr.append(child_text(tb, "TerrainType"))
            fl = {}
            for f in flags:
                if itext(fi, f):
                    fl[f] = 1
            out.append((name, itext(fi, "iAppearance"), art.get(child_text(fi, "ArtDefineTag"), 0), fl, tuple(terr)))
    return out


def bonuses(upstream):
    out = []
    seen = {}
    paths = [os.path.join(ASSETS, "XML", "Terrain", "CIV4BonusInfos.xml"),
             os.path.join(ASSETS, "Modules", "Pepper2000", "P2K_CIV4BonusInfos.xml")]
    if upstream:
        paths[0] = UPSTREAM_BONUS
    for path in paths:
        for bi in infos(parse(path), "BonusInfo"):
            name = child_text(bi, "Type")
            if name in seen:
                continue
            seen[name] = 1
            out.append((name, itext(bi, "iMinLatitude", -90), itext(bi, "iMaxLatitude", 90), itext(bi, "iPlacementOrder", -1)))
    return out


def improvements():
    out = []
    for ii in infos(parse(os.path.join(ASSETS, "XML", "Terrain", "CIV4ImprovementInfos.xml")), "ImprovementInfo"):
        out.append(child_text(ii, "Type"))
    return out


def worlds():
    out = []
    for wi in infos(parse(os.path.join(ASSETS, "XML", "GameInfo", "CIV4WorldInfo.xml")), "WorldInfo"):
        out.append((child_text(wi, "Type"), itext(wi, "iTerrainGrainChange"), itext(wi, "iFeatureGrainChange"),
                    itext(wi, "iOceanMinAreaSize"), itext(wi, "iTargetNumCities"), itext(wi, "iDefaultPlayers"),
                    itext(wi, "iGridWidth"), itext(wi, "iGridHeight")))
    return out


def climates():
    out = []
    for ci in infos(parse(os.path.join(ASSETS, "XML", "GameInfo", "CIV4ClimateInfo.xml")), "ClimateInfo"):
        out.append((child_text(ci, "Type"), itext(ci, "iDesertPercentChange"), itext(ci, "iJungleLatitude"),
                    itext(ci, "iHillRange"), itext(ci, "iPeakPercent"), ftext(ci, "fSnowLatitudeChange"),
                    ftext(ci, "fTundraLatitudeChange"), ftext(ci, "fRandIceLatitude")))
    return out


def sealevels():
    out = []
    for si in infos(parse(os.path.join(ASSETS, "XML", "GameInfo", "CIV4SeaLevelInfo.xml")), "SeaLevelInfo"):
        out.append((child_text(si, "Type"), itext(si, "iSeaLevelChange")))
    return out


def defines():
    wanted = ("LAKE_PLOT_RAND", "PLOTS_PER_RIVER_EDGE", "RIVER_SOURCE_MIN_RIVER_RANGE", "RIVER_SOURCE_MIN_SEAWATER_RANGE",
              "LAND_TERRAIN", "WATER_TERRAIN_COAST", "WATER_TERRAIN_SEA", "WATER_TERRAIN_OCEAN",
              "WATER_TERRAIN_COAST_POLAR", "WATER_TERRAIN_SEA_POLAR", "WATER_TERRAIN_OCEAN_POLAR",
              "WATER_TERRAIN_COAST_TROPICAL", "WATER_TERRAIN_SEA_TROPICAL", "WATER_TERRAIN_OCEAN_TROPICAL",
              "STARTING_DISTANCE_PERCENT", "MIN_CIV_STARTING_DISTANCE", "MAX_CITY_RADIUS", "NUM_CITY_PLOTS")
    out = {}
    root = parse(os.path.join(ASSETS, "XML", "GlobalDefines.xml"))
    for d in root.iter("Define"):
        name = child_text(d, "DefineName")
        if name in wanted and name not in out:
            v = child_text(d, "iDefineIntVal")
            if v is not None:
                out[name] = int(v)
            else:
                out[name] = child_text(d, "DefineTextVal")
    return out


def plots_per_cell():
    root = parse(os.path.join(ASSETS, "XML", "Terrain", "CIV4TerrainSettings.xml"))
    for el in root.iter():
        if el.tag == "iPlotsPerCellX":
            x = int(el.text)
        if el.tag == "iPlotsPerCellY":
            y = int(el.text)
    return (x, y)


def main():
    upstream = len(sys.argv) > 1 and sys.argv[1] == "upstream"
    name = upstream and "stubdata_upstream.py" or "stubdata.py"
    lines = ["# GENERATED by gen_stubdata.py from the installed mod's XML - do not edit.",
             "# bonus latitude limits: %s" % (upstream and "STOCK C2C (c2c_src/upstream_xml/CIV4BonusInfos.xml)" or "as installed")]

    def emit(var, rows):
        lines.append("%s = [" % var)
        for r in rows:
            lines.append("\t%r," % (r,))
        lines.append("]")

    emit("TERRAINS", terrains())
    emit("FEATURES", features())
    emit("BONUSES", bonuses(upstream))
    emit("IMPROVEMENTS", improvements())
    emit("WORLDS", worlds())
    emit("CLIMATES", climates())
    emit("SEALEVELS", sealevels())
    lines.append("DEFINES = %r" % (defines(),))
    lines.append("PLOTS_PER_CELL = %r" % (plots_per_cell(),))
    text = "\n".join(lines) + "\n"
    assert re.match(r"^[\x00-\x7f]*$", text), "non-ASCII in stub data"
    with open(os.path.join(HERE, name), "w", newline="\n") as f:
        f.write(text)
    print("wrote", name, len(text), "bytes")


if __name__ == "__main__":
    main()
