# civstub.py - a small emulator of the Civ IV / C2C engine as seen from a map script.
#
# Written in the common subset of Python 2.4 and Python 3 and exec'd by a host (run_py24.ps1 for the
# game's own python24.dll, run_py3.py for Python 3) that provides, as globals:
#     STUBDATA   dict made from stubdata.py  (terrains, features, bonuses ... of the installed mod's XML)
#     APIDATA    dict made from apidata.py   (what the DLL source of the installed build exposes to Python)
#
# What is emulated is ported from the DLL source of the installed build (c2c_src/at_2024_09):
#   CvRandom::get, CvFractal (fracInit / getHeight / getHeightFromPercent), CvMapGenerator::setPlotTypes /
#   generateTerrain / addRivers / doRiver / getRiverValueAtPlot / addLakes, CvPlot::setPlotType /
#   setTerrainType / setFeatureType / canHaveFeature / setNOfRiver / setWOfRiver / updateRiverCrossing /
#   isCoastal / isFreshWater / getLatitude / getInlandCorner / hasCoastAtSECorner, CvMap::calculateAreas
#   (8-connected flood fill, like the EXE's area finder), CvArea::isLake, CvPlayer::startingPlotRange,
#   CyMap::sPlot (ONE static CyPlot that every call re-points).
# What is NOT emulated: graphics, yields, plot groups, units, cities, bonuses (addBonuses), goody huts,
#   start normalisation, and CvPlayerAI::AI_foundValue (replaced by a simple stand-in, see found_value()).
#
# The stub classes are strict on purpose:
#   * a method exists only if the DLL source binds it for that class, with the same number of arguments
#     (checked against APIDATA when this file loads);
#   * enum-typed parameters must be given the enum, int parameters an int;
#   * CyRandom.get refuses numbers that do not fit the DLL's uint16;
#   * a CyPlot for a plot outside the grid raises on use; CyFractal raises when used before fracInit.
import sys
import math

try:
	INT_TYPES = (int, long)
except NameError:
	INT_TYPES = (int,)

class StubError(Exception):
	pass

class World(object):
	pass

G = World()
G.script = None

TERRAINS = STUBDATA["TERRAINS"]
FEATURES = STUBDATA["FEATURES"]
BONUSES = STUBDATA["BONUSES"]
IMPROVEMENTS = STUBDATA["IMPROVEMENTS"]
WORLDS = STUBDATA["WORLDS"]
CLIMATES = STUBDATA["CLIMATES"]
SEALEVELS = STUBDATA["SEALEVELS"]
DEFINES = STUBDATA["DEFINES"]
PLOTS_PER_CELL = STUBDATA["PLOTS_PER_CELL"]
API = APIDATA["API"]
ENUMS = APIDATA["ENUMS"]

NUM_CITY_PLOTS = 37		# C2C: city radius 3 (assumption, only used to report the DLL's start range)

TERRAIN_INDEX = {}
for _i in range(len(TERRAINS)):
	TERRAIN_INDEX[TERRAINS[_i][0]] = _i
FEATURE_INDEX = {}
for _i in range(len(FEATURES)):
	FEATURE_INDEX[FEATURES[_i][0]] = _i
BONUS_INDEX = {}
for _i in range(len(BONUSES)):
	BONUS_INDEX[BONUSES[_i][0]] = _i
IMPROVEMENT_INDEX = {}
for _i in range(len(IMPROVEMENTS)):
	IMPROVEMENT_INDEX[IMPROVEMENTS[_i]] = _i
INFO_TYPES = {}
for _d in (TERRAIN_INDEX, FEATURE_INDEX, BONUS_INDEX, IMPROVEMENT_INDEX):
	for _k in _d.keys():
		INFO_TYPES[_k] = _d[_k]
for _i in range(len(WORLDS)):
	INFO_TYPES[WORLDS[_i][0]] = _i
for _i in range(len(CLIMATES)):
	INFO_TYPES[CLIMATES[_i][0]] = _i
for _i in range(len(SEALEVELS)):
	INFO_TYPES[SEALEVELS[_i][0]] = _i

TERRAIN_WATER = []
for _t in TERRAINS:
	TERRAIN_WATER.append(_t[1] != 0)
FEATURE_TERRAINS = []
for _f in FEATURES:
	_d = {}
	for _n in _f[4]:
		if _n in TERRAIN_INDEX:
			_d[TERRAIN_INDEX[_n]] = 1
	FEATURE_TERRAINS.append(_d)

def define_int(sName):
	v = DEFINES.get(sName)
	if v is None:
		G.unknownDefines.append(sName)
		return 0
	if isinstance(v, INT_TYPES):
		return v
	return INFO_TYPES.get(v, -1)

# ------------------------------------------------------------------ enums

def make_enum(sName, members):
	cls = type(sName, (int,), {})
	for k in members.keys():
		setattr(cls, k, cls(members[k]))
	return cls

ENUM_CLASSES = {}
for _k in ENUMS.keys():
	ENUM_CLASSES[_k] = make_enum(_k, ENUMS[_k])
PlotTypes = ENUM_CLASSES["PlotTypes"]
CardinalDirectionTypes = ENUM_CLASSES["CardinalDirectionTypes"]
ClimateZoneTypes = ENUM_CLASSES["ClimateZoneTypes"]
GameOptionTypes = ENUM_CLASSES["GameOptionTypes"]
# world sizes beyond HUGE have no enum member in the DLL binding; the DLL hands the script plain ints

PLOT_PEAK = 0
PLOT_HILLS = 1
PLOT_LAND = 2
PLOT_OCEAN = 3
NUM_PLOT_TYPES = 4
PLOT_ENUM = (PlotTypes.PLOT_PEAK, PlotTypes.PLOT_HILLS, PlotTypes.PLOT_LAND, PlotTypes.PLOT_OCEAN)

DIR_DX = (0, 1, 1, 1, 0, -1, -1, -1)		# DirectionTypes N NE E SE S SW W NW
DIR_DY = (1, 1, 0, -1, -1, -1, 0, 1)
(D_N, D_NE, D_E, D_SE, D_S, D_SW, D_W, D_NW) = range(8)
CARD_TO_DIR = (D_N, D_E, D_S, D_W)			# CardinalDirectionTypes N E S W
(C_N, C_E, C_S, C_W) = range(4)

def need_int(v, sWhat):
	if not isinstance(v, INT_TYPES):
		raise StubError("%s: an int is required, got %r" % (sWhat, v))

def need_enum(v, cls, sWhat):
	if not isinstance(v, cls):
		raise StubError("%s: a %s is required (boost.python does not convert a plain int), got %r" % (sWhat, cls.__name__, v))

def need_bool(v, sWhat):
	if not isinstance(v, INT_TYPES):
		raise StubError("%s: a bool is required, got %r" % (sWhat, v))

def cdiv(a, b):
	"C++ integer division (truncates towards zero)"
	q = abs(a) // abs(b)
	if (a < 0) != (b < 0):
		q = -q
	return q

# ------------------------------------------------------------------ CvRandom

class CvRandom(object):
	def __init__(self, seed):
		self.seed = seed & 0xFFFFFFFF
		self.calls = 0
	def get(self, n):
		self.seed = (1103515245 * self.seed + 12345) & 0xFFFFFFFF
		self.calls += 1
		return int((((self.seed >> 16) & 0xFFFF) * n) >> 16)

def shuffle_array(n, rng):
	a = list(range(n))
	for i in range(n):
		j = rng.get(n - i) + i
		if i != j:
			t = a[i]
			a[i] = a[j]
			a[j] = t
	return a

class CyRandom(object):
	_API = "CyRandom"
	def __init__(self, rng):
		self._rng = rng
	def get(self, usNum, pszLog=None):
		need_int(usNum, "CyRandom.get")
		if usNum < 0 or usNum > 65535:
			raise StubError("CyRandom.get(%d): does not fit the DLL's uint16 argument" % usNum)
		if pszLog is not None and not isinstance(pszLog, str):
			raise StubError("CyRandom.get: log text must be a str")
		if usNum == 0:
			G.randZero += 1
		G.randLog[pszLog] = G.randLog.get(pszLog, 0) + 1
		return self._rng.get(usNum)

# ------------------------------------------------------------------ CvFractal

class FracVals(object):
	FRAC_WRAP_X = 1
	FRAC_WRAP_Y = 2
	FRAC_PERCENT = 4
	FRAC_POLAR = 8
	FRAC_CENTER_RIFT = 16
	FRAC_INVERT_HEIGHTS = 32
	DEFAULT_FRAC_X_EXP = 7
	DEFAULT_FRAC_Y_EXP = 6

class CyFractal(object):
	"EXE-side wrapper of the DLL's CvFractal (unchanged BtS API); the fractal itself is a port of CvFractal.cpp"
	FracVals = FracVals

	def __init__(self):
		self._frac = None		# CvFractal::reset(): m_aaiFrac = NULL
		G.fractalsMade += 1

	def fracInit(self, iNewXs, iNewYs, iGrain, random, iFlags, iFracXExp=-1, iFracYExp=-1):
		for v in (iNewXs, iNewYs, iGrain, iFlags, iFracXExp, iFracYExp):
			need_int(v, "CyFractal.fracInit")
		if not isinstance(random, CyRandom):
			raise StubError("CyFractal.fracInit: random must be a CyRandom")
		rng = random._rng
		if iFracXExp < 0:
			iFracXExp = 7
		if iFracYExp < 0:
			iFracYExp = 6
		if iFracXExp > 8 or iFracYExp > 8:
			raise StubError("CyFractal.fracInit: exponent above 8 (CvFractal.h: 'should be 8 or less')")
		FX = 1 << iFracXExp
		FY = 1 << iFracYExp
		frac = []
		for x in range(FX + 1):
			frac.append([0] * (FY + 1))
		self._xs = iNewXs
		self._ys = iNewYs
		self._flags = iFlags
		self._FX = FX
		self._FY = FY
		self._xinc = (FX * 1000) // iNewXs
		self._yinc = (FY * 1000) // iNewYs
		iMinExp = min(iFracXExp, iFracYExp)
		iSmooth = max(0, min(iMinExp, iMinExp - iGrain))
		bWrapX = (iFlags & 1) != 0
		bWrapY = (iFlags & 2) != 0
		bPolar = (iFlags & 8) != 0
		if (iFlags & 16) != 0:
			raise StubError("CyFractal: FRAC_CENTER_RIFT is not emulated")
		iPass = iSmooth
		while iPass >= 0:
			iScreen = 0
			for iI in range(iPass + 1):
				iScreen |= (1 << iI)
			if bWrapY:
				for x in range(FX + 1):
					frac[x][FY] = frac[x][0]
			elif bPolar:
				for x in range(FX + 1):
					frac[x][0] = 0
					frac[x][FY] = 0
			if bWrapX:
				for y in range(FY + 1):
					frac[FX][y] = frac[0][y]
			elif bPolar:
				for y in range(FY + 1):
					frac[0][y] = 0
					frac[FX][y] = 0
			nx = (FX >> iPass)
			if not bWrapX:
				nx += 1
			ny = (FY >> iPass)
			if not bWrapY:
				ny += 1
			iRange = 1 << (8 - iSmooth + iPass)
			iHalf = 1 << (7 - iSmooth + iPass)
			for iX in range(nx):
				xx = iX << iPass
				for iY in range(ny):
					yy = iY << iPass
					if iPass == iSmooth:
						frac[xx][yy] = rng.get(256)
					else:
						if xx & iScreen:
							if yy & iScreen:
								s = frac[(iX - 1) << iPass][(iY - 1) << iPass]
								s += frac[(iX + 1) << iPass][(iY - 1) << iPass]
								s += frac[(iX - 1) << iPass][(iY + 1) << iPass]
								s += frac[(iX + 1) << iPass][(iY + 1) << iPass]
								s >>= 2
							else:
								s = frac[(iX - 1) << iPass][yy] + frac[(iX + 1) << iPass][yy]
								s >>= 1
						else:
							if yy & iScreen:
								s = frac[xx][(iY - 1) << iPass] + frac[xx][(iY + 1) << iPass]
								s >>= 1
							else:
								continue
						s += rng.get(iRange)
						s -= iHalf
						if s < 0:
							s = 0
						elif s > 255:
							s = 255
						frac[xx][yy] = s
			iPass -= 1
		if (iFlags & 32) != 0:
			for x in range(FX):
				for y in range(FY):
					frac[x][y] = 255 - frac[x][y]
		self._frac = frac
		# cumulative histogram of the FX x FY block that getHeightFromPercent scans
		hist = [0] * 257
		for x in range(FX):
			col = frac[x]
			for y in range(FY):
				hist[col[y] + 1] += 1
		for v in range(1, 257):
			hist[v] += hist[v - 1]
		self._below = hist		# _below[e] = number of values < e
		G.fractalsInit += 1

	def fracInitRifts(self, *args):
		raise StubError("CyFractal.fracInitRifts is not emulated (assumes a map that wraps in X)")

	def getHeight(self, iX, iY):
		need_int(iX, "CyFractal.getHeight")
		need_int(iY, "CyFractal.getHeight")
		if self._frac is None:
			raise StubError("CyFractal.getHeight before fracInit: the DLL dereferences a NULL array here (access violation)")
		if iX < 0 or iY < 0 or iX >= self._xs or iY >= self._ys:
			raise StubError("CyFractal.getHeight(%d, %d) outside the map" % (iX, iY))
		frac = self._frac
		iLowX = (self._xinc * iX) // 1000
		if iLowX > self._FX - 1:
			iLowX = self._FX - 1
		iLowY = (self._yinc * iY) // 1000
		if iLowY > self._FY - 1:
			iLowY = self._FY - 1
		iErrX = self._xinc * iX - iLowX * 1000
		iErrY = self._yinc * iY - iLowY * 1000
		s = (1000 - iErrX) * (1000 - iErrY) * frac[iLowX][iLowY]
		s += iErrX * (1000 - iErrY) * frac[iLowX + 1][iLowY]
		s += (1000 - iErrX) * iErrY * frac[iLowX][iLowY + 1]
		s += iErrX * iErrY * frac[iLowX + 1][iLowY + 1]
		s = cdiv(s, 1000000)
		if s < 0:
			s = 0
		elif s > 255:
			s = 255
		if self._flags & 4:
			return (s * 100) >> 8
		return s

	def getHeightFromPercent(self, iPercent):
		need_int(iPercent, "CyFractal.getHeightFromPercent")
		if self._frac is None:
			raise StubError("CyFractal.getHeightFromPercent before fracInit (the DLL returns a meaningless 254)")
		iLower = 0
		iUpper = 255
		iPercent = max(0, min(100, iPercent))
		iEstimate = 255 * iPercent // 100
		n = self._FX * self._FY
		while iEstimate != iLower:
			iSum = self._below[iEstimate]
			if (100 * iSum // self._FX // self._FY) > iPercent:
				iUpper = iEstimate
			else:
				iLower = iEstimate
			iEstimate = (iUpper + iLower) // 2
		return iEstimate

# ------------------------------------------------------------------ world

def new_world(iW, iH, iWorldSize, iClimate, iSeaLevel, lOptions, bWrapX, bWrapY, iTop, iBottom, iSeed, iPlayers):
	n = iW * iH
	G.W = iW
	G.H = iH
	G.numPlots = n
	G.worldSize = iWorldSize
	G.climate = iClimate
	G.seaLevel = iSeaLevel
	G.options = lOptions
	G.wrapX = bWrapX
	G.wrapY = bWrapY
	G.top = max(-90, min(90, iTop))
	G.bottom = max(-90, min(90, iBottom))
	G.numPlayers = iPlayers
	G.mapRng = CvRandom(iSeed)
	G.sorenRng = CvRandom(iSeed * 31 + 7)
	G.mapRand = CyRandom(G.mapRng)
	G.plotType = [PLOT_OCEAN] * n
	G.terrain = [-1] * n
	G.feature = [-1] * n
	G.variety = [0] * n
	G.bonus = [-1] * n
	G.improvement = [-1] * n
	G.nOf = [False] * n
	G.wOf = [False] * n
	G.riverWE = [-1] * n
	G.riverNS = [-1] * n
	G.riverID = [-1] * n
	G.cross = [0] * n
	G.starting = [False] * n
	G.climateZone = [-1] * iH
	G.landPlots = 0
	G.nextRiverID = 0
	G.riverEdges = 0
	G.areasDirty = True
	G.areaId = None
	G.areas = None
	G.staticPlot = -1
	G.startPlots = {}
	G.foundMode = "model"
	G.foundDirty = {}
	G.scriptData = {}		# revision 4 harness: plot script data
	G.rangeCache = None
	# bookkeeping for the reports
	G.randLog = {}
	G.randZero = 0
	G.unknownTypes = []
	G.unknownDefines = []
	G.waterFlips = 0
	G.varietyTrouble = 0
	G.fractalsMade = 0
	G.fractalsInit = 0
	G.modifierCalls = 0
	G.naturalWonderCalls = 0
	G.textOut = []
	G.apiCalls = {}
	nb = []
	for i in range(n):
		x = i % iW
		y = i // iW
		l = []
		for d in range(8):
			xx = x + DIR_DX[d]
			yy = y + DIR_DY[d]
			if xx < 0 or yy < 0 or xx >= iW or yy >= iH:
				l.append(-1)
			else:
				l.append(yy * iW + xx)
		nb.append(tuple(l))
	G.nb = nb

def recalc_areas():
	n = G.numPlots
	area = [-1] * n
	areas = []
	pt = G.plotType
	nb = G.nb
	for i in range(n):
		if area[i] != -1:
			continue
		bWater = pt[i] == PLOT_OCEAN
		aid = len(areas)
		stack = [i]
		area[i] = aid
		count = 0
		edges = 0
		while stack:
			j = stack.pop()
			count += 1
			if G.nOf[j]:
				edges += 1
			if G.wOf[j]:
				edges += 1
			for k in nb[j]:
				if k >= 0 and area[k] == -1 and (pt[k] == PLOT_OCEAN) == bWater:
					area[k] = aid
					stack.append(k)
		areas.append([bWater, count, edges])
	G.areaId = area
	G.areas = areas
	G.areasDirty = False

def area_of(i):
	if G.areasDirty:
		recalc_areas()
	return G.areas[G.areaId[i]]

def is_water(i):
	return G.plotType[i] == PLOT_OCEAN

def is_adjacent_to_land(i):
	for k in G.nb[i]:
		if k >= 0 and G.plotType[k] != PLOT_OCEAN:
			return True
	return False

def is_coastal(i, iMinWaterSize):
	if G.plotType[i] == PLOT_OCEAN:
		if area_of(i)[1] < iMinWaterSize:
			return False
		return is_adjacent_to_land(i)
	for k in G.nb[i]:
		if k >= 0 and G.plotType[k] == PLOT_OCEAN:
			if iMinWaterSize <= 0 or area_of(k)[1] >= iMinWaterSize:
				return True
	return False

def is_lake(i):
	a = area_of(i)
	return a[0] and a[1] < WORLDS[G.worldSize][3]

def is_river(i):
	return G.cross[i] != 0

def is_impassable(i):
	if G.plotType[i] == PLOT_PEAK:
		return True
	t = G.terrain[i]
	if t >= 0 and TERRAINS[t][3]:
		return True
	f = G.feature[i]
	if f >= 0 and "bImpassable" in FEATURES[f][3]:
		return True
	return False

def is_fresh_water(i):
	t = G.terrain[i]
	if t >= 0 and TERRAINS[t][5]:
		return True
	if G.plotType[i] == PLOT_OCEAN:
		return False
	if G.cross[i] != 0:
		return True
	if is_impassable(i):
		return False
	f = G.feature[i]
	if f >= 0 and "bAddsFreshWater" in FEATURES[f][3]:
		return True
	x = i % G.W
	y = i // G.W
	for dx in (-1, 0, 1):
		for dy in (-1, 0, 1):
			xx = x + dx
			yy = y + dy
			if xx < 0 or yy < 0 or xx >= G.W or yy >= G.H:
				continue
			k = yy * G.W + xx
			if G.plotType[k] == PLOT_OCEAN and G.terrain[k] >= 0 and TERRAINS[G.terrain[k]][5]:
				return True
	return False

def latitude_minutes(i):
	x = i % G.W
	y = i // G.W
	if G.wrapX:
		idx = y
		cnt = G.H
		bWrap = G.wrapY
	elif not G.wrapY:
		idx = y
		cnt = G.H
		bWrap = False
	else:
		idx = x
		cnt = G.W
		bWrap = False
	if not bWrap:
		cnt -= 1
	return cdiv(idx * (G.top - G.bottom) * 60, cnt) + G.bottom * 60

def latitude(i):
	return abs(cdiv(latitude_minutes(i), 60))

# ------------------------------------------------------------------ rivers

def update_river_crossing(i):
	if i < 0:
		return
	nb = G.nb[i]
	mask = 0
	bWater = G.plotType[i] == PLOT_OCEAN
	for d in range(8):
		p = nb[d]
		bValid = False
		if (p < 0 or G.plotType[p] != PLOT_OCEAN) and not bWater:
			corner = -1
			if d == D_N:
				if p >= 0:
					bValid = G.nOf[p]
			elif d == D_NE:
				corner = nb[D_N]
			elif d == D_E:
				bValid = G.wOf[i]
			elif d == D_SE:
				corner = i
			elif d == D_S:
				bValid = G.nOf[i]
			elif d == D_SW:
				corner = nb[D_W]
			elif d == D_W:
				if p >= 0:
					bValid = G.wOf[p]
			else:
				corner = nb[D_NW]
			if corner >= 0:
				cnb = G.nb[corner]
				ne = cnb[D_E]
				se = cnb[D_SE]
				sw = cnb[D_S]
				nw = corner
				if sw >= 0 and se >= 0 and ne >= 0:
					wOf = G.wOf
					nOf = G.nOf
					pt = G.plotType
					if wOf[sw] and wOf[nw]:
						bValid = True
					elif nOf[ne] and nOf[nw]:
						bValid = True
					elif d == D_NE or d == D_SW:
						if nOf[ne] and (wOf[nw] or pt[nw] == PLOT_OCEAN):
							bValid = True
						elif (nOf[ne] or pt[se] == PLOT_OCEAN) and wOf[nw]:
							bValid = True
						elif wOf[sw] and (nOf[nw] or pt[nw] == PLOT_OCEAN):
							bValid = True
						elif (wOf[sw] or pt[se] == PLOT_OCEAN) and nOf[nw]:
							bValid = True
					else:
						if nOf[nw] and (wOf[nw] or pt[ne] == PLOT_OCEAN):
							bValid = True
						elif (nOf[nw] or pt[sw] == PLOT_OCEAN) and wOf[nw]:
							bValid = True
						elif nOf[ne] and (wOf[sw] or pt[sw] == PLOT_OCEAN):
							bValid = True
						elif (nOf[ne] or pt[ne] == PLOT_OCEAN) and wOf[sw]:
							bValid = True
		if bValid:
			mask |= (1 << d)
	G.cross[i] = mask

def set_n_of_river(i, bNew, eDir):
	if G.nOf[i] != bNew or eDir != G.riverWE[i]:
		if G.nOf[i] != bNew:
			G.nOf[i] = bNew
			if bNew:
				G.riverEdges += 1
			else:
				G.riverEdges -= 1
			update_river_crossing(i)
			for k in G.nb[i]:
				update_river_crossing(k)
			if not G.areasDirty:
				if bNew:
					G.areas[G.areaId[i]][2] += 1
				else:
					G.areas[G.areaId[i]][2] -= 1
		G.riverWE[i] = eDir

def set_w_of_river(i, bNew, eDir):
	if G.wOf[i] != bNew or eDir != G.riverNS[i]:
		if G.wOf[i] != bNew:
			G.wOf[i] = bNew
			if bNew:
				G.riverEdges += 1
			else:
				G.riverEdges -= 1
			update_river_crossing(i)
			for k in G.nb[i]:
				update_river_crossing(k)
			if not G.areasDirty:
				if bNew:
					G.areas[G.areaId[i]][2] += 1
				else:
					G.areas[G.areaId[i]][2] -= 1
		G.riverNS[i] = eDir

def has_coast_at_se(i):
	if G.plotType[i] == PLOT_OCEAN:
		return True
	nb = G.nb[i]
	for d in (D_E, D_SE, D_S):
		k = nb[d]
		if k >= 0 and G.plotType[k] == PLOT_OCEAN:
			return True
	return False

def get_inland_corner(i):
	sh = shuffle_array(4, G.mapRng)
	nb = G.nb[i]
	for v in sh:
		if v == 0:
			p = i
		elif v == 1:
			p = nb[D_N]
		elif v == 2:
			p = nb[D_NW]
		else:
			p = nb[D_W]
		if p >= 0 and not has_coast_at_se(p):
			return p
	return -1

def river_value(i):
	s = (NUM_PLOT_TYPES - G.plotType[i]) * 20
	for k in G.nb[i]:
		if k >= 0:
			s += NUM_PLOT_TYPES - G.plotType[k]
		else:
			s += NUM_PLOT_TYPES * 10
	r = CvRandom(((i % G.W) * 43251267 + (i // G.W) * 8273903) & 0xFFFFFFFF)
	return s + r.get(10)

def find_water(i, iRange, bFresh):
	x = i % G.W
	y = i // G.W
	for dx in range(-iRange, iRange + 1):
		xx = x + dx
		if xx < 0 or xx >= G.W:
			continue
		for dy in range(-iRange, iRange + 1):
			yy = y + dy
			if yy < 0 or yy >= G.H:
				continue
			k = yy * G.W + xx
			if bFresh:
				if is_fresh_water(k):
					return True
			elif G.plotType[k] == PLOT_OCEAN:
				return True
	return False

def do_river(start, last, orig, rid):
	"CvMapGenerator::doRiver, with the tail recursion turned into a loop"
	while True:
		if rid == -1:
			rid = G.nextRiverID
			G.nextRiverID += 1
		other = G.riverID[start]
		if other != -1 and other != rid:
			return
		nb = G.nb[start]
		if last == C_N:
			rp = start
			adj = nb[D_E]
			if adj < 0 or G.wOf[rp] or is_water(rp) or is_water(adj):
				return
			G.riverID[start] = rid
			set_w_of_river(rp, True, last)
			rp = nb[D_N]
		elif last == C_E:
			rp = nb[D_E]
			if rp < 0:
				return
			adj = G.nb[rp][D_S]
			if adj < 0 or G.nOf[rp] or is_water(rp) or is_water(adj):
				return
			G.riverID[start] = rid
			set_n_of_river(rp, True, last)
		elif last == C_S:
			rp = nb[D_S]
			if rp < 0:
				return
			adj = G.nb[rp][D_E]
			if adj < 0 or G.wOf[rp] or is_water(rp) or is_water(adj):
				return
			G.riverID[start] = rid
			set_w_of_river(rp, True, last)
		elif last == C_W:
			rp = start
			adj = nb[D_S]
			if adj < 0 or G.nOf[rp] or is_water(rp) or is_water(adj):
				return
			G.riverID[start] = rid
			set_n_of_river(rp, True, last)
			rp = nb[D_W]
		else:
			rp = start
		if rp < 0:
			return
		if has_coast_at_se(rp):
			return
		best = -1
		bestVal = 0x7FFFFFFF
		rnb = G.nb[rp]
		for d in range(4):
			opp = (d + 2) % 4
			if opp != orig and opp != last:
				adj = rnb[CARD_TO_DIR[d]]
				if adj >= 0:
					v = river_value(adj)
					if v < bestVal:
						bestVal = v
						best = d
		if best == -1:
			return
		if orig == -1:
			orig = best
		start = rp
		last = best

def default_add_rivers():
	"CvMapGenerator::addRivers (what the DLL does when the map script has no addRivers)"
	iPPRE = max(1, define_int("PLOTS_PER_RIVER_EDGE"))
	iSrc = define_int("RIVER_SOURCE_MIN_RIVER_RANGE")
	iSea = define_int("RIVER_SOURCE_MIN_SEAWATER_RANGE")
	if G.areasDirty:
		recalc_areas()
	for iPass in range(4):
		for i in range(G.numPlots):
			pt = G.plotType[i]
			if pt == PLOT_OCEAN:
				continue
			bGo = False
			if iPass == 0:
				bGo = pt == PLOT_HILLS or pt == PLOT_PEAK
			elif iPass == 1:
				bGo = (not is_coastal(i, -1)) and G.mapRng.get(8) == 0
			elif iPass == 2:
				if pt == PLOT_HILLS or pt == PLOT_PEAK:
					a = G.areas[G.areaId[i]]
					bGo = a[2] < 1 + a[1] // iPPRE
			else:
				a = G.areas[G.areaId[i]]
				bGo = a[2] < 1 + a[1] // iPPRE
			if bGo:
				if not find_water(i, iSrc, True) and not find_water(i, iSea, False):
					p = get_inland_corner(i)
					if p >= 0:
						do_river(p, -1, -1, -1)

def default_add_lakes():
	"CvMapGenerator::addLakes (what the DLL does when the map script has no addLakes)"
	iRand = define_int("LAKE_PLOT_RAND")
	for i in range(G.numPlots):
		if G.plotType[i] != PLOT_OCEAN and not is_coastal(i, -1) and not is_river(i):
			if G.mapRng.get(iRand) == 0:
				set_plot_type(i, PLOT_OCEAN, True, True)

# ------------------------------------------------------------------ plot setters

def erase_plot(i):
	G.bonus[i] = -1
	G.improvement[i] = -1
	G.feature[i] = -1
	G.variety[i] = 0
	set_n_of_river(i, False, -1)
	set_w_of_river(i, False, -1)
	G.riverID[i] = -1

def distance_to_land_or_coast(i, iMax):
	# 1 = next to land, 2 = next to a plot that is next to land, else 3
	if is_adjacent_to_land(i):
		return 1
	for k in G.nb[i]:
		if k >= 0 and G.plotType[k] == PLOT_OCEAN and is_adjacent_to_land(k):
			return 2
	return iMax

def set_plot_type(i, eNew, bRecalculate, bRebuildGraphics):
	eOld = G.plotType[i]
	if eOld == eNew:
		return
	bWasWater = eOld == PLOT_OCEAN
	bIsWater = eNew == PLOT_OCEAN
	if bWasWater or bIsWater:
		erase_plot(i)
	G.plotType[i] = eNew
	t = G.terrain[i]
	if t == -1 or TERRAIN_WATER[t] != bIsWater:
		if not bIsWater:
			set_terrain_type(i, define_int("LAND_TERRAIN"), bRecalculate, bRebuildGraphics)
		else:
			iDist = distance_to_land_or_coast(i, 3)
			zone = G.climateZone[i // G.W]
			sKey = ("WATER_TERRAIN_COAST", "WATER_TERRAIN_SEA", "WATER_TERRAIN_OCEAN")[iDist - 1]
			if zone == 2:
				sKey += "_POLAR"
			elif zone == 0:
				sKey += "_TROPICAL"
			set_terrain_type(i, define_int(sKey), False, False)
	if bWasWater or bIsWater:
		if bRecalculate and bIsWater:
			k = G.nb[i][D_N]
			if k >= 0 and G.plotType[k] != PLOT_OCEAN and G.nOf[k]:
				set_n_of_river(k, False, -1)
			k = G.nb[i][D_W]
			if k >= 0 and G.plotType[k] != PLOT_OCEAN and G.wOf[k]:
				set_w_of_river(k, False, -1)
		if G.riverEdges > 0:
			for k in G.nb[i]:
				update_river_crossing(k)
			update_river_crossing(i)
		if bIsWater:
			G.landPlots -= 1
		else:
			G.landPlots += 1
		G.areasDirty = True		# the DLL either patches the areas or recalculates them; same result

def set_terrain_type(i, eNew, bRecalculate, bRebuildGraphics):
	eOld = G.terrain[i]
	if eOld != eNew:
		G.terrain[i] = eNew
		if eNew != -1:
			if TERRAIN_WATER[eNew] != (G.plotType[i] == PLOT_OCEAN):
				G.waterFlips += 1
				if G.plotType[i] == PLOT_OCEAN:
					set_plot_type(i, PLOT_LAND, bRecalculate, bRebuildGraphics)
				else:
					set_plot_type(i, PLOT_OCEAN, bRecalculate, bRebuildGraphics)

def can_have_feature(i, f):
	if f == -1:
		return True
	if f < 0 or f >= len(FEATURES):
		raise StubError("canHaveFeature(%r): no such feature" % f)
	t = G.terrain[i]
	if t < 0:
		raise StubError("canHaveFeature on a plot without terrain")
	if G.feature[i] != -1 or G.improvement[i] != -1 or G.plotType[i] == PLOT_PEAK:
		return False
	flags = FEATURES[f][3]
	if not t in FEATURE_TERRAINS[f]:
		return False
	if "bNoBonus" in flags and G.bonus[i] != -1:
		return False
	if "bRequiresFlatlands" in flags and G.plotType[i] == PLOT_HILLS:
		return False
	if "bNoCoast" in flags and is_coastal(i, -1):
		return False
	if "bCoastalOnly" in flags and not is_coastal(i, -1):
		return False
	if "bNoRiver" in flags and is_river(i):
		return False
	if "bRequiresRiver" in flags and not is_river(i):
		return False
	if "bNoAdjacent" in flags:
		for k in G.nb[i]:
			if k >= 0 and G.feature[k] == f:
				return False
	return True

def set_feature_type(i, eNew, iVariety):
	if eNew != -1:
		if eNew < 0 or eNew >= len(FEATURES):
			raise StubError("setFeatureType(%r): no such feature" % eNew)
		n = FEATURES[eNew][2]
		if n < 1:
			G.varietyTrouble += 1		# no art varieties: the DLL would index an empty vector
		if iVariety == -1:
			iVariety = cdiv(n * cdiv(latitude(i) * 9, 8), 90)
		if iVariety < 0:
			iVariety = 0
		if iVariety > n - 1:
			iVariety = n - 1
	else:
		iVariety = 0
	G.feature[i] = eNew
	G.variety[i] = iVariety

# ------------------------------------------------------------------ starting plots (stand-in for the AI)

def starting_plot_range():
	iRange = 10 + max(1, max(G.W - 1, G.H - 1))
	iRange *= define_int("STARTING_DISTANCE_PERCENT") * G.landPlots
	iRange //= 100 * NUM_CITY_PLOTS * WORLDS[G.worldSize][4] * G.numPlayers
	if G.areasDirty:
		recalc_areas()
	iRange += min((len(G.areas) + 1) // 2, G.numPlayers)
	G.rawRange = iRange
	if G.script is not None and hasattr(G.script, "minStartingDistanceModifier"):
		m = G.script.minStartingDistanceModifier()
		G.modifierCalls += 1
		if not isinstance(m, INT_TYPES):
			raise StubError("minStartingDistanceModifier() must return an int, got %r" % (m,))
		G.lastModifier = m
		iRange *= max(0, m + 100)
		iRange //= 100
	return max(iRange, define_int("MIN_CIV_STARTING_DISTANCE"))

def found_value(i, ePlayer):
	# Stand-in for CvPlayerAI::AI_foundValue(x, y, -1, bStartingLoc = true). Keeps what matters to a map
	# script: zero for water, peaks, terrain a city cannot stand on and plots that are not Earth (the DLL
	# refuses those for a starting location), and the DLL's own closeness penalty between capitals
	# (which calls startingPlotRange() - and through it the script's minStartingDistanceModifier() - for
	# every plot it evaluates).
	if G.foundMode == "zero":
		return 0
	pt = G.plotType[i]
	if pt == PLOT_OCEAN or pt == PLOT_PEAK:
		return 0
	t = TERRAINS[G.terrain[i]]
	if not t[2] or not "MAPCATEGORY_EARTH" in t[4]:
		return 0
	x = i % G.W
	y = i // G.W
	iValue = 100
	for dx in range(-2, 3):
		for dy in range(-2, 3):
			if abs(dx) == 2 and abs(dy) == 2:
				continue
			xx = x + dx
			yy = y + dy
			if xx < 0 or yy < 0 or xx >= G.W or yy >= G.H:
				continue
			k = yy * G.W + xx
			if G.plotType[k] == PLOT_LAND or G.plotType[k] == PLOT_HILLS:
				iValue += 10
			elif G.plotType[k] == PLOT_OCEAN:
				iValue += 4
	if is_fresh_water(i):
		iValue += 40
	iValue += (i * 7919) % 13
	iRange = starting_plot_range()
	iMin = 0x7FFFFFFF
	for p in G.startPlots.keys():
		if p == ePlayer:
			continue
		j = G.startPlots[p]
		d = max(abs(x - j % G.W), abs(y - j // G.W))
		f = max(1, 1000 * d // iRange)
		if f < iMin:
			iMin = f
		if f < 1000:
			iValue = iValue * (2000 + f) // 3000
	if iMin > 1000:
		iMin = min(1500, iMin)
		iValue = iValue * (1000 + iMin) // 2000
	elif iMin < 1000:
		iValue = iValue * iMin // 1000
		iValue = iValue * iMin // 1000
	return iValue

# ------------------------------------------------------------------ Python-visible classes

class CyPlot(object):
	_API = "CyPlot"
	def __init__(self, i, bStatic=False):
		self._i = i
		self._static = bStatic
	def _idx(self):
		if self._static:
			i = G.staticPlot
		else:
			i = self._i
		if i < 0:
			raise StubError("CyPlot method called on a plot outside the grid (NULL plot)")
		return i
	def getX(self):
		return self._idx() % G.W
	def getY(self):
		return self._idx() // G.W
	def getLatitude(self):
		return latitude(self._idx())
	def getPlotType(self):
		return PLOT_ENUM[G.plotType[self._idx()]]
	def isWater(self):
		return G.plotType[self._idx()] == PLOT_OCEAN
	def isFlatlands(self):
		return G.plotType[self._idx()] == PLOT_LAND
	def isHills(self):
		return G.plotType[self._idx()] == PLOT_HILLS
	def isPeak(self):
		i = self._idx()
		if G.plotType[i] == PLOT_PEAK:
			return True
		f = G.feature[i]
		return f >= 0 and "bCountsAsPeak" in FEATURES[f][3]
	def isImpassable(self):
		return is_impassable(self._idx())
	def isCoastal(self):
		return is_coastal(self._idx(), WORLDS[G.worldSize][3])
	def isLake(self):
		return is_lake(self._idx())
	def isFreshWater(self):
		return is_fresh_water(self._idx())
	def isRiver(self):
		return is_river(self._idx())
	def isRiverSide(self):
		m = G.cross[self._idx()]
		return (m & ((1 << D_N) | (1 << D_E) | (1 << D_S) | (1 << D_W))) != 0
	def getArea(self):
		i = self._idx()
		area_of(i)
		return G.areaId[i]
	def setPlotType(self, eNewValue, bRecalculate, bRebuildGraphics):
		need_enum(eNewValue, PlotTypes, "CyPlot.setPlotType")
		need_bool(bRecalculate, "CyPlot.setPlotType")
		need_bool(bRebuildGraphics, "CyPlot.setPlotType")
		set_plot_type(self._idx(), int(eNewValue), bRecalculate, bRebuildGraphics)
	def getTerrainType(self):
		return G.terrain[self._idx()]
	def setTerrainType(self, eNewValue, bRecalculate, bRebuildGraphics):
		need_int(eNewValue, "CyPlot.setTerrainType")
		need_bool(bRecalculate, "CyPlot.setTerrainType")
		need_bool(bRebuildGraphics, "CyPlot.setTerrainType")
		if eNewValue < -1 or eNewValue >= len(TERRAINS):
			raise StubError("setTerrainType(%r): no such terrain" % (eNewValue,))
		set_terrain_type(self._idx(), int(eNewValue), bRecalculate, bRebuildGraphics)
	def getFeatureType(self):
		return G.feature[self._idx()]
	def getFeatureVariety(self):
		return G.variety[self._idx()]
	def getScriptData(self):
		return G.scriptData.get(self._idx(), "")
	def setScriptData(self, szNewValue):
		if not isinstance(szNewValue, str):
			raise StubError("CyPlot.setScriptData needs a str, got %r" % (type(szNewValue),))
		if szNewValue.find(chr(0)) >= 0:
			raise StubError("CyPlot.setScriptData: a NUL byte ends the string in the DLL (CvString)")
		if szNewValue == "":
			if self._idx() in G.scriptData:
				del G.scriptData[self._idx()]		# getScriptData of an emptied plot reads "" - the same as never set
			return
		G.scriptData[self._idx()] = szNewValue
	def canHaveFeature(self, eFeature):
		need_int(eFeature, "CyPlot.canHaveFeature")
		return can_have_feature(self._idx(), int(eFeature))
	def setFeatureType(self, eNewValue, iVariety):
		need_int(eNewValue, "CyPlot.setFeatureType")
		need_int(iVariety, "CyPlot.setFeatureType")
		set_feature_type(self._idx(), int(eNewValue), iVariety)
	def getBonusType(self, eTeam):
		need_int(eTeam, "CyPlot.getBonusType")
		return G.bonus[self._idx()]
	def setBonusType(self, eNewValue):
		need_int(eNewValue, "CyPlot.setBonusType")
		G.bonus[self._idx()] = int(eNewValue)
	def getImprovementType(self):
		return G.improvement[self._idx()]
	def setImprovementType(self, eNewValue):
		need_int(eNewValue, "CyPlot.setImprovementType")
		G.improvement[self._idx()] = int(eNewValue)
	def isNOfRiver(self):
		return G.nOf[self._idx()]
	def setNOfRiver(self, bNewValue, eRiverDir):
		need_bool(bNewValue, "CyPlot.setNOfRiver")
		need_enum(eRiverDir, CardinalDirectionTypes, "CyPlot.setNOfRiver")
		set_n_of_river(self._idx(), bool(bNewValue), int(eRiverDir))
	def isWOfRiver(self):
		return G.wOf[self._idx()]
	def setWOfRiver(self, bNewValue, eRiverDir):
		need_bool(bNewValue, "CyPlot.setWOfRiver")
		need_enum(eRiverDir, CardinalDirectionTypes, "CyPlot.setWOfRiver")
		set_w_of_river(self._idx(), bool(bNewValue), int(eRiverDir))
	def getRiverID(self):
		return G.riverID[self._idx()]
	def setRiverID(self, iNewValue):
		need_int(iNewValue, "CyPlot.setRiverID")
		G.riverID[self._idx()] = iNewValue
	def isStartingPlot(self):
		return G.starting[self._idx()]
	def setStartingPlot(self, bNewValue):
		G.starting[self._idx()] = bool(bNewValue)
	def getFoundValue(self, eIndex):
		need_int(eIndex, "CyPlot.getFoundValue")
		if not eIndex in G.foundDirty:
			return 0		# m_aiFoundValue == NULL until AI_updateFoundValues() has run
		return found_value(self._idx(), int(eIndex))

class CyArea(object):
	_API = "CyArea"
	def __init__(self, a):
		self._a = a
	def isWater(self):
		return self._a[0]
	def getNumTiles(self):
		return self._a[1]
	def isLake(self):
		return self._a[0] and self._a[1] < WORLDS[G.worldSize][3]

class CyMap(object):
	_API = "CyMap"
	def getGridWidth(self):
		return G.W
	def getGridHeight(self):
		return G.H
	def numPlots(self):
		return G.numPlots
	def plotNum(self, iX, iY):
		need_int(iX, "CyMap.plotNum")
		need_int(iY, "CyMap.plotNum")
		return iY * G.W + iX
	def plotX(self, iIndex):
		return iIndex % G.W
	def plotY(self, iIndex):
		return iIndex // G.W
	def isPlot(self, iX, iY):
		return iX >= 0 and iY >= 0 and iX < G.W and iY < G.H
	def getLandPlots(self):
		return G.landPlots
	def getTopLatitude(self):
		return G.top
	def getBottomLatitude(self):
		return G.bottom
	def isWrapX(self):
		return G.wrapX
	def isWrapY(self):
		return G.wrapY
	def getMapFractalFlags(self):
		f = 0
		if G.wrapX:
			f |= 1
		if G.wrapY:
			f |= 2
		return f
	def getWorldSize(self):
		return G.worldSize
	def getClimate(self):
		return G.climate
	def getSeaLevel(self):
		return G.seaLevel
	def getNumCustomMapOptions(self):
		return len(G.options)
	def getCustomMapOption(self, iOption):
		need_int(iOption, "CyMap.getCustomMapOption")
		if iOption < 0 or iOption >= len(G.options):
			return -1
		return G.options[iOption]
	def _index(self, iX, iY):
		if iX < 0 or iY < 0 or iX >= G.W or iY >= G.H:
			return -1
		return iY * G.W + iX
	def plot(self, iX, iY):
		need_int(iX, "CyMap.plot")
		need_int(iY, "CyMap.plot")
		i = self._index(iX, iY)
		if i < 0:
			return None
		return CyPlot(i)
	def sPlot(self, iX, iY):
		# CyMap::sPlot: "static CyPlot p; p.setPlot(m_pMap->plot(iX, iY)); return &p;" - every wrapper
		# handed out by sPlot() refers to the same C++ object, i.e. to the plot of the LATEST sPlot() call
		need_int(iX, "CyMap.sPlot")
		need_int(iY, "CyMap.sPlot")
		G.staticPlot = self._index(iX, iY)
		return CyPlot(-1, True)
	def plotByIndex(self, iIndex):
		need_int(iIndex, "CyMap.plotByIndex")
		if iIndex < 0 or iIndex >= G.numPlots:
			return CyPlot(-1)
		return CyPlot(iIndex)
	def sPlotByIndex(self, iIndex):
		need_int(iIndex, "CyMap.sPlotByIndex")
		if iIndex < 0 or iIndex >= G.numPlots:
			return None
		G.staticPlot = iIndex
		return CyPlot(-1, True)
	def plots(self):
		l = []
		for i in range(G.numPlots):
			l.append(CyPlot(i))
		return l
	def getNumAreas(self):
		if G.areasDirty:
			recalc_areas()
		return len(G.areas)
	def recalculateAreas(self):
		recalc_areas()
	def setClimateZone(self, y, eClimate):
		need_int(y, "CyMap.setClimateZone")
		need_enum(eClimate, ClimateZoneTypes, "CyMap.setClimateZone")
		if y < 0 or y >= G.H:
			raise StubError("setClimateZone(%d): no such row" % y)
		G.climateZone[y] = int(eClimate)
	def getNextRiverID(self):
		return G.nextRiverID

class CyGame(object):
	_API = "CyGame"
	def getMapRand(self):
		return G.mapRand
	def getSorenRandNum(self, iNum, pszLog):
		need_int(iNum, "CyGame.getSorenRandNum")
		return G.sorenRng.get(iNum)
	def isOption(self, eIndex):
		need_enum(eIndex, GameOptionTypes, "CyGame.isOption")
		return False
	def countCivPlayersEverAlive(self):
		return G.numPlayers
	def countCivPlayersAlive(self):
		return G.numPlayers

class CyPlayer(object):
	_API = "CyPlayer"
	def __init__(self, i):
		self._p = i
	def AI_updateFoundValues(self, bStartingLoc):
		need_bool(bStartingLoc, "CyPlayer.AI_updateFoundValues")
		G.foundDirty[self._p] = 1
	def startingPlotRange(self):
		return starting_plot_range()
	def isAlive(self):
		return self._p < G.numPlayers
	def getStartingPlot(self):
		if self._p in G.startPlots:
			return CyPlot(G.startPlots[self._p])
		return None

class CvInfoBase(object):
	_API = "CvInfoBase"
	def __init__(self, row):
		self._row = row
	def getType(self):
		return self._row[0]

class CvTerrainInfo(CvInfoBase):
	_API = "CvTerrainInfo"
	def isFound(self):
		return bool(self._row[2])
	def isImpassable(self):
		return bool(self._row[3])

class CvFeatureInfo(CvInfoBase):
	_API = "CvFeatureInfo"
	def getAppearanceProbability(self):
		return self._row[1]
	def getNumVarieties(self):
		return self._row[2]
	def isTerrain(self, i):
		need_int(i, "CvFeatureInfo.isTerrain")
		return int(i) in FEATURE_TERRAINS[FEATURE_INDEX[self._row[0]]]

class CvBonusInfo(CvInfoBase):
	_API = "CvBonusInfo"
	def getMinLatitude(self):
		return self._row[1]
	def getMaxLatitude(self):
		return self._row[2]

class CvImprovementInfo(CvInfoBase):
	_API = "CvImprovementInfo"

class CvWorldInfo(CvInfoBase):
	_API = "CvWorldInfo"
	def getTerrainGrainChange(self):
		return self._row[1]
	def getFeatureGrainChange(self):
		return self._row[2]
	def getTargetNumCities(self):
		return self._row[4]
	def getOceanMinAreaSize(self):
		return self._row[3]

class CvClimateInfo(CvInfoBase):
	_API = "CvClimateInfo"
	def getDesertPercentChange(self):
		return self._row[1]
	def getJungleLatitude(self):
		return self._row[2]
	def getHillRange(self):
		return self._row[3]
	def getPeakPercent(self):
		return self._row[4]
	def getSnowLatitudeChange(self):
		return self._row[5]
	def getTundraLatitudeChange(self):
		return self._row[6]
	def getRandIceLatitude(self):
		return self._row[7]

class CvSeaLevelInfo(CvInfoBase):
	_API = "CvSeaLevelInfo"
	def getSeaLevelChange(self):
		return self._row[1]

def info_at(lRows, cls, i, sWhat):
	need_int(i, sWhat)
	if i < 0 or i >= len(lRows):
		raise StubError("%s(%r): index out of range" % (sWhat, i))
	return cls(lRows[i])

MAP_BONUSES = []
for _i in range(len(BONUSES)):
	if BONUSES[_i][3] >= 0:
		MAP_BONUSES.append(_i)

class CyGlobalContext(object):
	_API = "CyGlobalContext"
	def getGame(self):
		return CyGame()
	def getMap(self):
		return CyMap()
	def getPlayer(self, idx):
		need_int(idx, "CyGlobalContext.getPlayer")
		return CyPlayer(int(idx))
	def getMAX_PC_PLAYERS(self):
		return 40
	def getInfoTypeForString(self, szType, bHideAssert=False):
		if not isinstance(szType, str):
			raise StubError("getInfoTypeForString: a str is required")
		v = INFO_TYPES.get(szType, -1)
		if v < 0:
			G.unknownTypes.append(szType)
		return v
	def getDefineINT(self, szName):
		if not isinstance(szName, str):
			raise StubError("getDefineINT: a str is required")
		return define_int(szName)
	def getNumTerrainInfos(self):
		return len(TERRAINS)
	def getTerrainInfo(self, i):
		return info_at(TERRAINS, CvTerrainInfo, i, "getTerrainInfo")
	def getNumFeatureInfos(self):
		return len(FEATURES)
	def getFeatureInfo(self, i):
		return info_at(FEATURES, CvFeatureInfo, i, "getFeatureInfo")
	def getNumBonusInfos(self):
		return len(BONUSES)
	def getBonusInfo(self, i):
		return info_at(BONUSES, CvBonusInfo, i, "getBonusInfo")
	def getNumMapBonuses(self):
		return len(MAP_BONUSES)
	def getMapBonus(self, i):
		return MAP_BONUSES[i]
	def getImprovementInfo(self, i):
		need_int(i, "getImprovementInfo")
		return CvImprovementInfo((IMPROVEMENTS[i],))
	def getWorldInfo(self, i):
		return info_at(WORLDS, CvWorldInfo, i, "getWorldInfo")
	def getClimateInfo(self, i):
		return info_at(CLIMATES, CvClimateInfo, i, "getClimateInfo")
	def getSeaLevelInfo(self, i):
		return info_at(SEALEVELS, CvSeaLevelInfo, i, "getSeaLevelInfo")
	def getTERRAIN_DESERT(self):
		return TERRAIN_INDEX["TERRAIN_DESERT"]
	def getFEATURE_JUNGLE(self):
		return FEATURE_INDEX["FEATURE_JUNGLE"]
	def getFEATURE_FOREST(self):
		return FEATURE_INDEX["FEATURE_FOREST"]

def NiTextOut(sText):
	if not isinstance(sText, str):
		raise StubError("NiTextOut: a str is required")
	G.textOut.append(sText)

# ------------------------------------------------------------------ the stub may only offer what the DLL binds

def func_of(f):
	return getattr(f, "__code__", None) or f.func_code

def defaults_of(f):
	d = getattr(f, "__defaults__", None)
	if d is None:
		d = getattr(f, "func_defaults", None)
	return d or ()

API_CHECKED = []
API_UNVERIFIED = []

def check_stub_against_dll_source():
	for cls in (CyPlot, CyMap, CyGame, CyPlayer, CyArea, CyRandom, CyGlobalContext, CvInfoBase, CvTerrainInfo, CvFeatureInfo,
			CvBonusInfo, CvImprovementInfo, CvWorldInfo, CvClimateInfo, CvSeaLevelInfo):
		table = API.get(cls._API)
		if table is None:
			raise StubError("no class %s in the DLL binding table" % cls._API)
		names = list(cls.__dict__.keys())
		names.sort()
		for name in names:
			if name[0] == "_":
				continue
			f = cls.__dict__[name]
			if not name in table:
				raise StubError("stub offers %s.%s but the DLL source does not bind it" % (cls._API, name))
			code = func_of(f)
			nmax = code.co_argcount - 1
			nmin = nmax - len(defaults_of(f))
			want = table[name][0]
			if want is None:
				API_UNVERIFIED.append("%s.%s" % (cls._API, name))
				continue
			if isinstance(want, tuple):
				if (nmin, nmax) != tuple(want):
					raise StubError("stub %s.%s takes %d..%d arguments, the DLL binding %r" % (cls._API, name, nmin, nmax, want))
			elif nmin != want or nmax != want:
				raise StubError("stub %s.%s takes %d..%d arguments, the DLL binding %d" % (cls._API, name, nmin, nmax, want))
			API_CHECKED.append("%s.%s" % (cls._API, name))

check_stub_against_dll_source()

# ------------------------------------------------------------------ modules the map script imports

ModuleType = type(sys)

def make_extensions_module():
	m = ModuleType("CvPythonExtensions")
	for k in ENUM_CLASSES.keys():
		setattr(m, k, ENUM_CLASSES[k])
	m.CyMap = CyMap
	m.CyGame = CyGame
	m.CyGlobalContext = CyGlobalContext
	m.CyFractal = CyFractal
	m.NiTextOut = NiTextOut
	m.true = True
	m.false = False
	return m

class NaturalWondersStub(object):
	def placeNaturalWonders(self):
		G.naturalWonderCalls += 1

def make_natural_wonders_module():
	m = ModuleType("NaturalWonders")
	m.NaturalWonders = NaturalWondersStub
	return m

def install_modules(fLoad, sMguPath):
	"fLoad(path, dict) executes a source file in dict (the host knows how for its Python version)"
	sys.modules["CvPythonExtensions"] = make_extensions_module()
	sys.modules["NaturalWonders"] = make_natural_wonders_module()
	mgu = ModuleType("CvMapGeneratorUtil")
	fLoad(sMguPath, mgu.__dict__)
	sys.modules["CvMapGeneratorUtil"] = mgu
	return mgu

def load_script(fLoad, sPath):
	m = ModuleType("C2C_Sol_under_test")
	fLoad(sPath, m.__dict__)
	return m

# ------------------------------------------------------------------ the engine's map generation sequence

def call_override(script, sName):
	return hasattr(script, sName)

def generate_map(script, iWorldSize, iOption, iSeed, iClimate, iSeaLevel, iPlayers, hook):
	"CvMap::reset + CvMapGenerator::generateRandomMap + addGameElements, as far as a map script can tell"
	G.script = None
	cells = script.getGridSize([iWorldSize])
	iW = cells[0] * PLOTS_PER_CELL[0]
	iH = cells[1] * PLOTS_PER_CELL[1]
	# CvMap::reset: latitudes are taken from the script only if it has BOTH functions; the same for wrap
	iTop = 0
	iBottom = 0
	if isinstance(iOption, (list, tuple)):
		lOptions = list(iOption)		# revision 4 harness: several custom map options
	else:
		lOptions = [iOption]
	new_world(iW, iH, iWorldSize, iClimate, iSeaLevel, lOptions, True, False, 0, 0, iSeed, iPlayers)
	G.script = script
	if call_override(script, "getTopLatitude") and call_override(script, "getBottomLatitude"):
		iTop = script.getTopLatitude()
		iBottom = script.getBottomLatitude()
		if not isinstance(iTop, INT_TYPES) or not isinstance(iBottom, INT_TYPES):
			raise StubError("getTopLatitude/getBottomLatitude must return ints")
	G.top = max(-90, min(90, iTop))
	G.bottom = max(-90, min(90, iBottom))
	if call_override(script, "getWrapX") and call_override(script, "getWrapY"):
		G.wrapX = bool(script.getWrapX())
		G.wrapY = bool(script.getWrapY())

	# generatePlotTypes -> CvMapGenerator::setPlotTypes
	plots = script.generatePlotTypes()
	if len(plots) != G.numPlots:
		raise StubError("generatePlotTypes returned %d entries for %d plots" % (len(plots), G.numPlots))
	for i in range(G.numPlots):
		v = plots[i]
		need_int(v, "generatePlotTypes result")
		if v < 0 or v > 3:
			raise StubError("generatePlotTypes: bad plot type %r" % (v,))
		set_plot_type(i, int(v), False, False)
	recalc_areas()
	iCoast = define_int("WATER_TERRAIN_COAST")
	iOcean = define_int("WATER_TERRAIN_OCEAN")
	for i in range(G.numPlots):
		if G.plotType[i] == PLOT_OCEAN:
			if is_adjacent_to_land(i):
				set_terrain_type(i, iCoast, False, False)
			else:
				set_terrain_type(i, iOcean, False, False)
	G.waterFlips = 0
	hook("plots")

	# generateTerrainTypes -> CvMapGenerator::generateTerrain
	terrain = script.generateTerrainTypes()
	if len(terrain) != G.numPlots:
		raise StubError("generateTerrainTypes returned %d entries for %d plots" % (len(terrain), G.numPlots))
	for i in range(G.numPlots):
		v = terrain[i]
		need_int(v, "generateTerrainTypes result")
		if v < 0 or v >= len(TERRAINS):
			raise StubError("generateTerrainTypes: plot %d gets terrain %r (NO_TERRAIN or unknown)" % (i, v))
		set_terrain_type(i, int(v), False, False)
	if G.areasDirty:
		recalc_areas()
	hook("terrain")

	# addGameElements
	if call_override(script, "addRivers"):
		script.addRivers()
	else:
		default_add_rivers()
	hook("rivers")
	if call_override(script, "addLakes"):
		script.addLakes()
	else:
		default_add_lakes()
	hook("lakes")
	if call_override(script, "addFeatures"):
		script.addFeatures()
	hook("features")
	# addBonuses, addGoodies: DLL defaults, not emulated
	if call_override(script, "afterGeneration"):
		script.afterGeneration()
	hook("after")

def assign_starts(script, iPlayers, sMode):
	"CvGame::assignStartingPlots as far as the script is concerned: one findStartingPlot call per player"
	G.foundMode = sMode
	out = []
	for p in range(iPlayers):
		iPlot = script.findStartingPlot([p])
		need_int(iPlot, "findStartingPlot result")
		if iPlot < 0 or iPlot >= G.numPlots:
			out.append(-1)		# CvPlayer::findStartingPlot falls back to the DLL's own search
			continue
		G.starting[iPlot] = True
		G.startPlots[p] = iPlot
		out.append(iPlot)
	return out
