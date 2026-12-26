# Dual-interpreter driver: this file runs UNCHANGED under the game's embedded Python 2.4 (python24.dll, no
# standard library needed - only the builtin modules sys/math) and under Python 3.  It exec's a C2C_Sol-style map
# script against minimal stubs, generates plot types + terrain for every world size and writes a plain-text
# result file.  Running it under both interpreters and comparing the two result files byte for byte proves
#   (a) the script really compiles and runs under Python 2.4, and
#   (b) the Python 3 harness numbers are what Python 2.4 computes (no int-division / rounding divergence).
# Parameters come from globals set by the host (SCRIPT, OUT, TERRAINS, SCALE, EXTRAS) or from sys.argv.
import sys
import math

if 'SCRIPT' not in globals():
	SCRIPT = sys.argv[1]
	OUT = sys.argv[2]
	TERRAINS = sys.argv[3]
	SCALE = int(sys.argv[4])
	EXTRAS = int(sys.argv[5])

ModuleType = type(sys)

TERRAIN_NAMES = []
TERRAIN_WATER = {}
f = open(TERRAINS, 'r')
for line in f.read().split('\n'):
	line = line.strip()
	if line:
		parts = line.split(' ')
		TERRAIN_NAMES.append(parts[0])
		TERRAIN_WATER[parts[0]] = (parts[1] == '1')
f.close()
TERRAIN_INDEX = {}
for i in range(len(TERRAIN_NAMES)):
	TERRAIN_INDEX[TERRAIN_NAMES[i]] = i


class World:
	pass

WORLD = World()
WORLD.W = 0
WORLD.H = 0
WORLD.option = 0
WORLD.worldSize = 0
WORLD.seed = 0
WORLD.plotTypes = []
WORLD.terrain = []
WORLD.rand = None
WORLD.unknown = []
WORLD.featureCalls = 0
WORLD.validStarts = 0
WORLD.script = None
WORLD.fractalInitialised = 0


class PlotTypes:
	PLOT_PEAK = 0
	PLOT_HILLS = 1
	PLOT_LAND = 2
	PLOT_OCEAN = 3
	NUM_PLOT_TYPES = 4


class WorldSizeTypes:
	NO_WORLDSIZE = -1
	WORLDSIZE_DUEL = 0
	WORLDSIZE_TINY = 1
	WORLDSIZE_SMALL = 2
	WORLDSIZE_STANDARD = 3
	WORLDSIZE_LARGE = 4
	WORLDSIZE_HUGE = 5


class TerrainTypes:
	NO_TERRAIN = -1


class FeatureTypes:
	NO_FEATURE = -1


class MapRand:
	"linear congruential generator - identical integer arithmetic in Python 2.4 and 3"
	def __init__(self, seed):
		self.state = seed & 0x7fffffff
		self.calls = 0

	def get(self, n, msg=""):
		self.calls += 1
		self.state = (self.state * 1103515245 + 12345) & 0x7fffffff
		return (self.state >> 8) % n


class PlotStub:
	def __init__(self, x, y):
		self.x = x
		self.y = y

	def isWater(self):
		return WORLD.plotTypes[self.y * WORLD.W + self.x] == PlotTypes.PLOT_OCEAN

	def isPeak(self):
		return WORLD.plotTypes[self.y * WORLD.W + self.x] == PlotTypes.PLOT_PEAK

	def isHills(self):
		return WORLD.plotTypes[self.y * WORLD.W + self.x] == PlotTypes.PLOT_HILLS

	def getTerrainType(self):
		return WORLD.terrain[self.y * WORLD.W + self.x]

	def getX(self):
		return self.x

	def getY(self):
		return self.y


class CyMap:
	def getGridWidth(self):
		return WORLD.W

	def getGridHeight(self):
		return WORLD.H

	def getCustomMapOption(self, i):
		return WORLD.option

	def getWorldSize(self):
		return WORLD.worldSize

	def plot(self, x, y):
		return PlotStub(x, y)

	def sPlot(self, x, y):
		return PlotStub(x, y)

	def plotNum(self, x, y):
		return y * WORLD.W + x

	def numPlots(self):
		return WORLD.W * WORLD.H

	def isWrapX(self):
		return WORLD.script.getWrapX()

	def isWrapY(self):
		return WORLD.script.getWrapY()


class CyGame:
	def getMapRand(self):
		return WORLD.rand


class CyGlobalContext:
	def getInfoTypeForString(self, name):
		if name in TERRAIN_INDEX:
			return TERRAIN_INDEX[name]
		WORLD.unknown.append(name)
		return -1

	def getGame(self):
		return CyGame()

	def getMap(self):
		return CyMap()


def NiTextOut(msg):
	pass


def plotHash(x, y, seed):
	h = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
	h = (h * 1103515245 + 12345) & 0x7fffffff
	return h >> 4


class FractalWorld:
	def __init__(self, fracXExp=-1, fracYExp=-1):
		self.map = CyMap()
		self.iNumPlotsX = WORLD.W
		self.iNumPlotsY = WORLD.H
		self.mapRand = WORLD.rand
		self.plotTypes = [PlotTypes.PLOT_OCEAN] * (WORLD.W * WORLD.H)
		self.fractalInitialised = 0

	def initFractal(self, continent_grain=2, rift_grain=2, has_center_rift=True, invert_heights=False, polar=False):
		# the real method creates self.continentsFrac; the real generatePlotTypes() crashes without it
		self.fractalInitialised = 1

	def generatePlotTypes(self, water_percent=78, shift_plot_types=True, grain_amount=3):
		WORLD.fractalInitialised = self.fractalInitialised
		W = self.iNumPlotsX
		for x in range(W):
			for y in range(self.iNumPlotsY):
				h = plotHash(x // 3, y // 3, WORLD.seed)
				if h % 100 < water_percent:
					self.plotTypes[y * W + x] = PlotTypes.PLOT_OCEAN
				else:
					r = plotHash(x, y, WORLD.seed + 7) % 100
					if r < 6:
						self.plotTypes[y * W + x] = PlotTypes.PLOT_PEAK
					elif r < 25:
						self.plotTypes[y * W + x] = PlotTypes.PLOT_HILLS
					else:
						self.plotTypes[y * W + x] = PlotTypes.PLOT_LAND
		return self.plotTypes


class TerrainGenerator:
	def __init__(self, iDesertPercent=20, iPlainsPercent=15, iMarshPercent=10, fIceLatitude=0.7, fTundraLatitude=0.6,
			fGrassLatitude=0.1, fDesertBottomLatitude=0.2, fDesertTopLatitude=0.5, fracXExp=-1, fracYExp=-1, grain_amount=4):
		self.GC = CyGlobalContext()
		self.map = CyMap()
		self.iWidth = WORLD.W
		self.iHeight = WORLD.H
		self.mapRand = WORLD.rand
		self.terrainIce = TERRAIN_INDEX["TERRAIN_ICE"]
		self.terrainTundra = TERRAIN_INDEX["TERRAIN_TUNDRA"]
		self.terrainTaiga = TERRAIN_INDEX["TERRAIN_TAIGA"]
		self.terrainRockyCold = TERRAIN_INDEX["TERRAIN_JAGGED"]
		self.terrainGrass = TERRAIN_INDEX["TERRAIN_GRASSLAND"]
		self.terrainPlains = TERRAIN_INDEX["TERRAIN_PLAINS"]
		self.terrainDesert = TERRAIN_INDEX["TERRAIN_DESERT"]

	def getLatitudeAtPlot(self, iX, iY):
		return abs((self.iHeight / 2) - iY) / float(self.iHeight / 2)

	def generateTerrainAtPlot(self, iX, iY):
		lat = self.getLatitudeAtPlot(iX, iY)
		plot = self.map.plot(iX, iY)
		if plot.isWater():
			return plot.getTerrainType()
		if lat >= 0.7:
			return self.terrainIce
		if lat >= 0.6:
			if 8 > self.mapRand.get(100, "TundraRocky"):
				return self.terrainRockyCold
			return self.terrainTundra
		if lat >= 0.55:
			if 8 > self.mapRand.get(100, "TaigaRocky"):
				return self.terrainRockyCold
			return self.terrainTaiga
		if lat >= 0.35:
			return self.terrainGrass
		if lat >= 0.2:
			return self.terrainPlains
		return self.terrainDesert

	def generateTerrain(self):
		terrainData = [0] * (self.iWidth * self.iHeight)
		for x in range(self.iWidth):
			for y in range(self.iHeight):
				terrainData[y * self.iWidth + x] = self.generateTerrainAtPlot(x, y)
		return terrainData


class FeatureGenerator:
	def __init__(self, iJunglePercent=80, iForestPercent=60, jungle_grain=5, forest_grain=6, fracXExp=-1, fracYExp=-1):
		self.map = CyMap()
		self.iGridW = WORLD.W
		self.iGridH = WORLD.H
		self.mapRand = WORLD.rand

	def addFeatures(self):
		for iX in range(self.iGridW):
			for iY in range(self.iGridH):
				self.addFeaturesAtPlot(iX, iY)

	def getLatitudeAtPlot(self, iX, iY):
		return abs((self.iGridH / 2) - iY) / float(self.iGridH / 2)

	def addFeaturesAtPlot(self, iX, iY):
		WORLD.featureCalls += 1


def findStartingPlot(playerID, validFn=None):
	n = 0
	first = -1
	for iX in range(WORLD.W):
		for iY in range(WORLD.H):
			if validFn is not None and not validFn(playerID, iX, iY):
				continue
			if first < 0:
				first = iY * WORLD.W + iX
			n += 1
	WORLD.validStarts = n
	return first


def placeC2CBonuses():
	pass


ext = ModuleType("CvPythonExtensions")
ext.PlotTypes = PlotTypes
ext.WorldSizeTypes = WorldSizeTypes
ext.TerrainTypes = TerrainTypes
ext.FeatureTypes = FeatureTypes
ext.CyMap = CyMap
ext.CyGlobalContext = CyGlobalContext
ext.CyGame = CyGame
ext.NiTextOut = NiTextOut
ext.true = True
ext.false = False
sys.modules["CvPythonExtensions"] = ext

mgu = ModuleType("CvMapGeneratorUtil")
mgu.FractalWorld = FractalWorld
mgu.TerrainGenerator = TerrainGenerator
mgu.FeatureGenerator = FeatureGenerator
mgu.findStartingPlot = findStartingPlot
mgu.placeC2CBonuses = placeC2CBonuses
sys.modules["CvMapGeneratorUtil"] = mgu

out = open(OUT, 'w')
out.write("script-under-test: %s\n" % SCRIPT.replace('\\', '/').split('/')[-1])
out.write("scale=%d extras=%d\n" % (SCALE, EXTRAS))

try:
	fsrc = open(SCRIPT, 'r')
	src = fsrc.read()
	fsrc.close()
	code = compile(src, SCRIPT, 'exec')
	mod = ModuleType("sol_under_test")
	if sys.version_info[0] >= 3:
		mod.__dict__['unicode'] = str
	exec(code, mod.__dict__)
	WORLD.script = mod
	out.write("compiled and executed module body: OK\n")

	# the small callbacks
	out.write("desc_len=%d options=%d hidden=%d optname=%s nvals=%d default=%d random=%s wrap=%s,%s adv=%d climate=%d sea=%d mindist=%d\n" % (
		len(mod.getDescription()), mod.getNumCustomMapOptions(), mod.getNumHiddenCustomMapOptions(), str(mod.getCustomMapOptionName([0])),
		mod.getNumCustomMapOptionValues([0]), mod.getCustomMapOptionDefault([0]), str(mod.isRandomCustomMapOption([0])),
		str(mod.getWrapX()), str(mod.getWrapY()), mod.isAdvancedMap(), mod.isClimateMap(), mod.isSeaLevelMap(), mod.minStartingDistanceModifier()))
	out.write("option names: %s | %s | %s\n" % (str(mod.getCustomMapOptionDescAt([0, 0])), str(mod.getCustomMapOptionDescAt([0, 1])), str(mod.getCustomMapOptionDescAt([0, 2]))))
	out.write("getGridSize([-1]) -> %s\n" % str(mod.getGridSize([-1])))

	for option in (0, 1, 2):
		for size in range(8):
			WORLD.option = option
			WORLD.worldSize = size
			WORLD.seed = 1000 + size * 10 + option
			cells = mod.getGridSize([size])
			WORLD.W = cells[0] * SCALE
			WORLD.H = cells[1] * SCALE
			W = WORLD.W
			H = WORLD.H
			WORLD.rand = MapRand(WORLD.seed)
			WORLD.unknown = []
			WORLD.plotTypes = [PlotTypes.PLOT_OCEAN] * (W * H)
			WORLD.terrain = [-1] * (W * H)
			pts = mod.generatePlotTypes()
			WORLD.plotTypes = pts
			tCoast = TERRAIN_INDEX["TERRAIN_COAST"]
			tOcean = TERRAIN_INDEX["TERRAIN_OCEAN"]
			for y in range(H):
				for x in range(W):
					i = y * W + x
					if pts[i] == PlotTypes.PLOT_OCEAN:
						adj = 0
						for dy in (-1, 0, 1):
							yy = y + dy
							if yy < 0 or yy >= H:
								continue
							for dx in (-1, 0, 1):
								xx = x + dx
								if xx < 0 or xx >= W:
									continue
								if pts[yy * W + xx] != PlotTypes.PLOT_OCEAN:
									adj = 1
						if adj:
							WORLD.terrain[i] = tCoast
						else:
							WORLD.terrain[i] = tOcean
			terr = mod.generateTerrainTypes()
			WORLD.terrain = terr
			counts = {}
			for t in terr:
				counts[t] = counts.get(t, 0) + 1
			keys = list(counts.keys())
			keys.sort()
			out.write("MAP option=%d size=%d grid=%dx%d seed=%d randcalls=%d unknown=%d initFractalCalled=%d\n" % (option, size, W, H, WORLD.seed, WORLD.rand.calls, len(WORLD.unknown), WORLD.fractalInitialised))
			ptc = [0, 0, 0, 0]
			for p in pts:
				ptc[p] += 1
			out.write("  plottypes peak=%d hills=%d land=%d ocean=%d\n" % (ptc[0], ptc[1], ptc[2], ptc[3]))
			for k in keys:
				if k >= 42 or k < 0:
					if k >= 0:
						out.write("  %s %d\n" % (TERRAIN_NAMES[k], counts[k]))
					else:
						out.write("  INVALID(-1) %d\n" % counts[k])
			# order-sensitive checksum over the whole terrain array (and the full array for the smallest maps)
			chk = 0
			for i in range(len(terr)):
				chk = (chk * 31 + terr[i] + 7) & 0x7fffffff
			out.write("  terrain-checksum %d\n" % chk)
			if W * H <= 2400:
				out.write("  terrain " + " ".join([str(t) for t in terr]) + "\n")
			if EXTRAS and (SCALE == 1 or size == 0):
				WORLD.featureCalls = 0
				mod.addFeatures()
				start = mod.findStartingPlot([0])
				mod.afterGeneration()
				out.write("  featureCalls=%d validStarts=%d firstStart=%d\n" % (WORLD.featureCalls, WORLD.validStarts, start))
	out.write("ALL DONE\n")
except Exception:
	ei = sys.exc_info()
	tb = ei[2]
	lines = []
	while tb is not None:
		lines.append("%s:%d" % (tb.tb_frame.f_code.co_filename.replace('\\', '/').split('/')[-1], tb.tb_lineno))
		tb = tb.tb_next
	out.write("EXCEPTION %s: %s\n  at %s\n" % (str(ei[0]), str(ei[1]), " > ".join(lines)))
out.write("interpreter %d.%d.%d\n" % (sys.version_info[0], sys.version_info[1], sys.version_info[2]))
out.close()
