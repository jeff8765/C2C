# Look for map-generation hook names / defines inside the INSTALLED CvGameCoreDLL.dll (read-only byte search).
import os, sys
from common import MOD
p = os.path.join(MOD, "Assets", "CvGameCoreDLL.dll")
data = open(p, "rb").read()
print("DLL size", len(data))
for s in [b"addRivers", b"addLakes", b"addBonuses", b"addBonusType", b"addGoodies", b"addFeatures", b"afterGeneration", b"beforeGeneration",
          b"generatePlotTypes", b"generateTerrainTypes", b"getGridSize", b"getTopLatitude", b"getBottomLatitude", b"getWrapX", b"getWrapY",
          b"LAKE_PLOT_RAND", b"RIVER_SOURCE_MIN_RIVER_RANGE", b"RIVER_RAND_ON_MORE_RIVERS", b"PLOTS_PER_RIVER_EDGE_DIVISOR",
          b"findStartingPlot", b"assignStartingPlots", b"normalizeAddRiver", b"canPlaceBonusAt", b"getRiverStartCardinalDirection",
          b"isBonusIgnoreLatitude", b"minStartingDistanceModifier", b"WATER_TERRAIN_COAST", b"LAND_TERRAIN", b"getPlotsPerCellX",
          b"MAPCATEGORY_EARTH", b"PrereqOrTerrain", b"isValidTerrainForBuildings", b"bExtraterresial", b"startingPlotRange", b"normalizeStartingPlotLocations"]:
    n = data.count(s)
    print("%-36s %d" % (s.decode(), n))
