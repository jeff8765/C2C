#
#	FILE:	 C2C_Sol.py
#	PURPOSE: Sol-system map for the Dyson-swarm endgame redesign.
#	         Earth is a disc at the center of the map, surrounded by concentric
#	         space rings: cislunar (with the Moon), the inner solar system
#	         (Mercury, Venus, Mars, the Sun, the asteroid belt) and the outer
#	         solar system (the Jovians, Titan, the Kuiper belt). There is no
#	         interstellar terrain at all: the map itself is Sol-only.
#	         Skeleton follows C2C_Donut.py (Bob Thomas / Firaxis).
#
from CvPythonExtensions import *
import CvMapGeneratorUtil as MGU
from math import sqrt, cos, sin, pi

def getDescription():
	return "Sol: Earth disc at the center, ringed by cislunar space, the inner system (Moon/Mercury/Venus/Mars/Sun/asteroids) and the outer system (Jovians, Titan, Kuiper belt). All civilizations start on Earth; the endgame is the Dyson swarm. No interstellar terrain."

def getNumCustomMapOptions():
	return 1

def getNumHiddenCustomMapOptions():
	return 0

def getCustomMapOptionName(argsList):
	return unicode("Earth size (space gets the rest)")

def getNumCustomMapOptionValues(argsList):
	return 3

def getCustomMapOptionDescAt(argsList):
	[iOption, iSelection] = argsList
	names = {0: "Standard Earth", 1: "Large Earth", 2: "Small Earth"}
	return unicode(names[iSelection])

def getCustomMapOptionDefault(argsList):
	return 0

def isRandomCustomMapOption(argsList):
	return false

def getWrapX():
	return False

def getWrapY():
	return False

def isAdvancedMap():
	return 1

def isClimateMap():
	return 1

def isSeaLevelMap():
	return 1

def getGridSize(argsList):
	# Earth disc is ~14% of the map, so grids run larger than usual scripts.
	grid_sizes = {
		WorldSizeTypes.WORLDSIZE_DUEL:		(36, 36),
		WorldSizeTypes.WORLDSIZE_TINY:		(42, 42),
		WorldSizeTypes.WORLDSIZE_SMALL:		(48, 48),
		WorldSizeTypes.WORLDSIZE_STANDARD:	(56, 56),
		WorldSizeTypes.WORLDSIZE_LARGE:		(64, 64),
		WorldSizeTypes.WORLDSIZE_HUGE:		(72, 72),
		6:									(80, 80),
		7:									(88, 88)
	}
	if (argsList[0] == -1):
		return []
	[eWorldSize] = argsList
	return grid_sizes[eWorldSize]

def minStartingDistanceModifier():
	return -25

# ------------------------------------------------------------------ geometry

def earthRadius():
	opt = CyMap().getCustomMapOption(0)
	if opt == 1:
		return 0.48
	if opt == 2:
		return 0.36
	return 0.42

R_CIS_W = 0.18		# cislunar ring width beyond the Earth disc
R_TNO = 1.25		# beyond this, transneptunian space
OCEAN_RIM = 0.92	# innermost fraction of the Earth disc that stays land-capable
ICE_MIN_PLOTS = 1.25	# Uranus/Neptune disc radius never drops below this many plots

class SolGeometry:
	def __init__(self):
		map = CyMap()
		self.W = map.getGridWidth()
		self.H = map.getGridHeight()
		self.cx = (self.W - 1) / 2.0
		self.cy = (self.H - 1) / 2.0
		self.rx = self.W / 2.0
		self.ry = self.H / 2.0
		self.rEarth = earthRadius()
		self.rCis = self.rEarth + R_CIS_W
		# The grid is square and norm() is ~1.0 at the middle of each edge, so
		# anything placed farther out than that only exists in the four corners
		# (norm reaches ~1.40 on the diagonals). A body at dist > 1 is inside the
		# grid only if |cos(angle)| * dist and |sin(angle)| * dist both stay below
		# 1 - radius, i.e. only close to a diagonal. Uranus (was 250 deg) and
		# Neptune (was 65 deg) fell below / above the grid and never got a plot;
		# they now sit on the two free diagonals (SW and NE corners), Jupiter and
		# Saturn keep the NW and SE corners.
		rIce = max(0.034, ICE_MIN_PLOTS / self.rx)
		# bodies: (name, angle_deg, dist, radius)
		self.bodies = [
			("MOON",    50.0, self.rEarth + R_CIS_W * 0.55, 0.048),
			("SUN",    180.0, 0.86, 0.075),
			("MERCURY",168.0, 0.72, 0.028),
			("VENUS",  215.0, 0.78, 0.042),
			("MARS",    15.0, 0.88, 0.052),
			("JUPITER",135.0, 1.12, 0.055),
			("SATURN", 305.0, 1.17, 0.050),
			("URANUS", 225.0, 1.24, rIce),
			("NEPTUNE", 45.0, 1.26, rIce),
		]

	def norm(self, x, y):
		dx = (x - self.cx) / self.rx
		dy = (y - self.cy) / self.ry
		return sqrt(dx*dx + dy*dy)

	def bodyAt(self, x, y):
		"Return (name, fRel) for the body disc containing this plot, else None."
		for (name, ang, dist, rad) in self.bodies:
			a = ang * pi / 180.0
			bx = self.cx + cos(a) * dist * self.rx
			by = self.cy + sin(a) * dist * self.ry
			dx = (x - bx) / self.rx
			dy = (y - by) / self.ry
			d = sqrt(dx*dx + dy*dy)
			if d <= rad:
				return (name, d / rad)
		return None

	def zone(self, x, y):
		"EARTH | RIM | CIS | INNER | OUTER | TNO for this plot."
		d = self.norm(x, y)
		if d <= self.rEarth * OCEAN_RIM:
			return "EARTH"
		if d <= self.rEarth:
			return "RIM"
		if d <= self.rCis:
			return "CIS"
		if d <= 1.02:
			return "INNER"
		if d <= R_TNO:
			return "OUTER"
		return "TNO"

# ------------------------------------------------------------------ plots

class SolFractalWorld(MGU.FractalWorld):

	def generatePlotTypes(self, water_percent=78, shift_plot_types=False, grain_amount=3):
		# Standard fractal continents, then mask: outside the Earth disc all
		# plots are flat land (space); the disc rim is forced ocean so Earth
		# reads as a world of its own.
		plots = MGU.FractalWorld.generatePlotTypes(self, water_percent, False, grain_amount)
		geo = SolGeometry()
		for x in range(self.iNumPlotsX):
			for y in range(self.iNumPlotsY):
				i = y * self.iNumPlotsX + x
				z = geo.zone(x, y)
				if z == "EARTH":
					continue
				elif z == "RIM":
					plots[i] = PlotTypes.PLOT_OCEAN
				else:
					plots[i] = PlotTypes.PLOT_LAND
		return plots

def generatePlotTypes():
	NiTextOut("Setting Plot Types (Python Sol) ...")
	fractal_world = SolFractalWorld()
	# FractalWorld.generatePlotTypes() reads self.continentsFrac, which only
	# initFractal() creates. Without this call CyFractal.getHeight() runs on an
	# empty fractal and the DLL dereferences a NULL array. Rifts are switched
	# off because the rift code assumes an X-wrapping map.
	fractal_world.initFractal(rift_grain = -1, has_center_rift = False)
	return fractal_world.generatePlotTypes()

# ------------------------------------------------------------------ terrain

def T(name):
	return CyGlobalContext().getInfoTypeForString(name)

class SolTerrainGenerator(MGU.TerrainGenerator):

	def __init__(self):
		MGU.TerrainGenerator.__init__(self)
		self.geo = SolGeometry()
		gc = CyGlobalContext()
		self.mapRand = gc.getGame().getMapRand()
		self.tCis = T("TERRAIN_CISLUNAR_SPACE")
		self.tInner = T("TERRAIN_INNER_SOLAR_SYSTEM")
		self.tOuter = T("TERRAIN_OUTER_SOLAR_SYSTEM")
		self.tTNO = T("TERRAIN_TRANSNEPTUNIAN_SPACE")
		self.tAsteroid = T("TERRAIN_ASTEROID_SURFACE")
		self.tKBO = T("TERRAIN_KUIPER_BELT_OBJECT")
		self.tSun = T("TERRAIN_SUN")
		self.moonMix = [
			(35, T("TERRAIN_LUNAR_REGOLITH")),
			(60, T("TERRAIN_LUNAR_MARE")),
			(80, T("TERRAIN_LUNAR_HIGHLAND")),
			(92, T("TERRAIN_LUNAR_RILLE")),
			(100, T("TERRAIN_LUNAR_DOME")),
		]
		self.marsMix = [
			(30, T("TERRAIN_MARTIAN_BARREN")),
			(50, T("TERRAIN_MARTIAN_PLAINS")),
			(65, T("TERRAIN_MARTIAN_ROCKY")),
			(80, T("TERRAIN_MARTIAN_DESERT")),
			(92, T("TERRAIN_MARTIAN_DUNES")),
			(100, T("TERRAIN_MARTIAN_PERMAFROST")),
		]
		self.tMarsIce = T("TERRAIN_MARTIAN_ICE")
		self.venusMix = [
			(40, T("TERRAIN_VENUS")),
			(70, T("TERRAIN_VENUS_LOWLANDS")),
			(100, T("TERRAIN_VENUS_HIGHLANDS")),
		]
		self.tMercury = T("TERRAIN_MERCURY")
		self.jovian = {
			"JUPITER": (T("TERRAIN_JUPITER"), [T("TERRAIN_IO"), T("TERRAIN_EUROPA"), T("TERRAIN_GANYMEDE"), T("TERRAIN_CALLISTO")]),
			"SATURN":  (T("TERRAIN_SATURN"),  [T("TERRAIN_TITAN"), T("TERRAIN_ENCELADUS")]),
			"URANUS":  (T("TERRAIN_URANUS"),  [T("TERRAIN_UMBRIEL")]),
			"NEPTUNE": (T("TERRAIN_NEPTUNE"), [T("TERRAIN_TRITON")]),
		}
		# plots handed to the ice giants: name -> [(fRel, plot index)], see seatIceGiants
		self.icePlots = {"URANUS": [], "NEPTUNE": []}

	def pick(self, mix, x, y):
		roll = self.mapRand.get(100, "Sol body terrain")
		for (ceiling, terr) in mix:
			if roll < ceiling:
				return terr
		return mix[-1][1]

	def getLatitudeAtPlot(self, iX, iY):
		# Rescale the Earth disc so its center line is the equator and the
		# disc's top/bottom edges are the poles; space plots don't care.
		geo = self.geo
		lat = abs(iY - geo.cy) / (geo.rEarth * geo.ry)
		if lat > 1.0:
			lat = 1.0
		return lat

	def generateTerrainAtPlot(self, iX, iY):
		plot = self.map.plot(iX, iY)
		z = self.geo.zone(iX, iY)
		if z == "EARTH" or z == "RIM":
			if plot.isWater():
				return plot.getTerrainType()
			return MGU.TerrainGenerator.generateTerrainAtPlot(self, iX, iY)

		body = self.geo.bodyAt(iX, iY)
		if body is not None:
			(name, fRel) = body
			if name == "MOON":
				return self.pick(self.moonMix, iX, iY)
			if name == "SUN":
				return self.tSun
			if name == "MERCURY":
				return self.tMercury
			if name == "VENUS":
				return self.pick(self.venusMix, iX, iY)
			if name == "MARS":
				# polar caps at the vertical extremes of the disc
				if fRel > 0.72 and abs(iY - self.geo.cy) > abs(iX - self.geo.cx):
					return self.tMarsIce
				return self.pick(self.marsMix, iX, iY)
			if name in self.jovian:
				(tGas, moons) = self.jovian[name]
				if name in self.icePlots:
					self.icePlots[name].append((fRel, iY * self.iWidth + iX))
				# sprinkle this gas giant's moons around its rim
				if fRel > 0.62 and self.mapRand.get(100, "Sol moon") < 30:
					return moons[self.mapRand.get(len(moons), "Sol moon pick")]
				return tGas

		if z == "CIS":
			return self.tCis
		if z == "INNER":
			# asteroid belt: scattered rocks near the ring's outer edge
			d = self.geo.norm(iX, iY)
			if d > 0.94 and self.mapRand.get(100, "Sol belt") < 6:
				return self.tAsteroid
			return self.tInner
		if z == "OUTER":
			return self.tOuter
		# TNO fringe with scattered Kuiper belt objects
		if self.mapRand.get(100, "Sol KBO") < 5:
			return self.tKBO
		return self.tTNO

	def generateTerrain(self):
		terrainData = [0] * (self.iWidth * self.iHeight)
		for x in range(self.iWidth):
			for y in range(self.iHeight):
				iI = y * self.iWidth + x
				terrainData[iI] = self.generateTerrainAtPlot(x, y)
		self.seatIceGiants(terrainData)
		return terrainData

	def seatIceGiants(self, terrainData):
		# Uranus and Neptune are small and a moon is only a 30% roll per rim plot,
		# so do not leave them to the dice: the plot nearest the disc centre is
		# always the planet, the plot farthest out is always its moon (Umbriel /
		# Triton). Nothing else is touched.
		for name in self.icePlots.keys():
			plots = self.icePlots[name]
			if len(plots) == 0:
				continue
			plots.sort()
			(tGas, moons) = self.jovian[name]
			terrainData[plots[0][1]] = tGas
			if len(plots) > 1:
				terrainData[plots[-1][1]] = moons[0]

def generateTerrainTypes():
	NiTextOut("Generating Terrain (Python Sol) ...")
	terraingen = SolTerrainGenerator()
	return terraingen.generateTerrain()

# ------------------------------------------------------------------ features

class SolFeatureGenerator(MGU.FeatureGenerator):

	def __init__(self):
		MGU.FeatureGenerator.__init__(self)
		self.geo = SolGeometry()

	def addFeaturesAtPlot(self, iX, iY):
		z = self.geo.zone(iX, iY)
		if z == "EARTH" or z == "RIM":
			MGU.FeatureGenerator.addFeaturesAtPlot(self, iX, iY)
		# no features in space

	def getLatitudeAtPlot(self, iX, iY):
		geo = self.geo
		lat = abs(iY - geo.cy) / (geo.rEarth * geo.ry)
		if lat > 1.0:
			lat = 1.0
		return lat

def addFeatures():
	NiTextOut("Adding Features (Python Sol) ...")
	featuregen = SolFeatureGenerator()
	featuregen.addFeatures()
	return 0

# ------------------------------------------------------------------ starts & extras

def findStartingPlot(argsList):
	[playerID] = argsList

	def isValid(playerID, x, y):
		geo = SolGeometry()
		if geo.zone(x, y) != "EARTH":
			return False
		plot = CyMap().plot(x, y)
		if plot.isWater() or plot.isPeak():
			return False
		return True

	return MGU.findStartingPlot(playerID, isValid)

def afterGeneration():
	MGU.placeC2CBonuses()
