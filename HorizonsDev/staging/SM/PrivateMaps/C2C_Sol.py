#
#	FILE:	 C2C_Sol.py
#	PURPOSE: Sol-system map for the Dyson-swarm endgame redesign (revision 4).
#
#	         A square map without wrap. Earth is a fractal disc in the centre,
#	         closed by an ocean rim. Around it, going outwards: a thin ring of
#	         orbit, cislunar space with the Moon, the inner system (Sun, Mercury,
#	         Venus, Mars, near-Earth asteroids, the asteroid belt) and - where
#	         the square reaches further out than that, towards its corners - the
#	         outer system: one giant planet per corner with its moons, ring and
#	         small moons, and behind it the trans-Neptunian fringe (Kuiper belt
#	         objects, sednoids, Oort cloud). There is no interstellar terrain.
#	         Space is flat land, as on the hand-built C2C space maps; rivers and
#	         lakes exist on Earth only. All civilizations start on Earth.
#
#	         Skeleton follows C2C_Donut.py (Bob Thomas / Firaxis).
#	         Python 2.4 (the interpreter embedded in Civilization IV).
#
#	         Revision 4 (Horizons round 13, Deep Time): map option "World age". Ice Age (the default) lays the
#	         glacial maximum over the finished Holocene Earth at the end of afterGeneration (iceAgePass, rules in
#	         Python\Contrib\HzDeepTimeRules.py) and keeps every changed plot's Holocene value in its plot script
#	         data ("HzDT1:"), so that Contrib\HzDeepTime.py can thaw the world in stages. Holocene, a missing
#	         TERRAIN_HZ_SHELF or a missing rules module: the revision 3 map, unchanged.
#
#	         Revision 5 (Horizons patch 16.1 "Sun Room"): map option "Sun room" (the third option; On is the default).
#	         On: the grid gets 5 cells (up to Large) or 6 cells (from Huge) of extra columns on the EAST; the square of
#	         revision 4 stays as it is, and the Sun (larger), Mercury and Venus stand in the new room, each in a bubble
#	         of inner-system space with the bands of the outer system around it. The rule is Contrib\HzSolLayout.py,
#	         shared with Contrib\HzGrow.py (which lays the same room into a game the engine grew). Off, a game set up
#	         before revision 5 (fewer than 3 stored options) or a missing HzSolLayout: the revision 4 map, unchanged.
#
from CvPythonExtensions import *
import CvMapGeneratorUtil as MGU
from math import sqrt, cos, sin, pi, floor
import sys

def getDescription():
	return "Sol: Earth disc at the center, ringed by orbit, cislunar space (the Moon), the inner system (Sun, Mercury, Venus, Mars, asteroid belt) and, in the four corners, the outer system (Jupiter, Saturn, Uranus, Neptune with their moons; Kuiper belt and Oort cloud beyond). All civilizations start on Earth; the endgame is the Dyson swarm. No interstellar terrain. The largest Sol map (Gigantic) is 176 x 176 plots: the game cannot show the old 216 x 216 one. Sea levels on this map run one step lower than their names: more land on a small Earth. Option Sun room (on by default): extra columns on the east hold a larger Sun with Mercury and Venus beside it."

def getNumCustomMapOptions():
	return 3		# revision 5: "Sun room" is the THIRD option (engine rebuilt19 grows only games that store fewer than 3)

def getNumHiddenCustomMapOptions():
	return 0

def getCustomMapOptionName(argsList):
	[iOption] = argsList
	if iOption == 2:
		return unicode("Sun room")
	if iOption == 1:
		return unicode("World age")
	return unicode("Earth size (space gets the rest)")

def getNumCustomMapOptionValues(argsList):
	[iOption] = argsList
	if iOption == 1 or iOption == 2:
		return 2
	return 3

def getCustomMapOptionDescAt(argsList):
	[iOption, iSelection] = argsList
	if iOption == 2:
		names = {0: "On (a larger Sun with Mercury and Venus in new columns on the east)", 1: "Off (the square map)"}
	elif iOption == 1:
		names = {0: "Ice Age (the world thaws as history advances)", 1: "Holocene (today's Earth)"}
	else:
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
	# In cells of 4x4 plots. 2026-11-17 ladder: Gigantic = 44 cells = 176 x 176 plots, the largest - the old
	# 54 cells (216 x 216) kill the exe right after map creation (a fixed-size buffer in the exe,
	# Civ4BeyondSword.exe+0x7a370) and 50 cells (200 x 200) start at 3.0 GB of the 4 GB address space. Duel
	# keeps 22 cells (88 x 88), the least that leaves the Sun, the Moon and the planets their full size; the
	# sizes between step evenly (3 or 4 cells). The old rule (the Earth disc of a "Standard Earth" map as large
	# as a normal C2C map of the same world size) now holds for Duel only; from Tiny upward the disc has about
	# 0.6 of a normal map's plots for the same number of civilizations (HorizonsDev/mapfix/v2/CHANGES.md).
	grid_sizes = {
		WorldSizeTypes.WORLDSIZE_DUEL:		(22, 22),
		WorldSizeTypes.WORLDSIZE_TINY:		(25, 25),
		WorldSizeTypes.WORLDSIZE_SMALL:		(28, 28),
		WorldSizeTypes.WORLDSIZE_STANDARD:	(31, 31),
		WorldSizeTypes.WORLDSIZE_LARGE:		(35, 35),
		WorldSizeTypes.WORLDSIZE_HUGE:		(38, 38),
		6:									(41, 41),
		7:									(44, 44)
	}
	if (argsList[0] == -1):
		return []
	[eWorldSize] = argsList
	if eWorldSize in grid_sizes:
		return sunRoomGrid(eWorldSize, grid_sizes[eWorldSize])
	return sunRoomGrid(eWorldSize, (44, 44))		# an unknown size: Gigantic's grid, the largest

# ------------------------------------------------------------------ revision 5: the Sun room (Horizons patch 16.1)

def sunRoomWanted():
	"Option 'Sun room' = On (0). A game set up before revision 5 stores fewer than 3 options: Off."
	try:
		map = CyMap()
		if map.getNumCustomMapOptions() < 3:
			return False
		return int(map.getCustomMapOption(2)) == 0
	except:
		return False

def sunRoomLayout():
	"The shared rule (Contrib\\HzSolLayout.py) or None: without it every map is revision 4's."
	try:
		import HzSolLayout
		if HzSolLayout.VERSION >= 1 and hasattr(HzSolLayout, "RoomGeometry"):
			return HzSolLayout
	except:
		pass
	return None

def sunRoomGrid(eWorldSize, cells):
	"(cells + room, cells) with the Sun room, else cells as revision 4 returns them"
	L = sunRoomLayout()
	if L is None or not sunRoomWanted():
		return cells
	return (cells[0] + L.roomColumns(eWorldSize) // L.PLOTS_PER_CELL, cells[1])

# ------------------------------------------------------------------ layout

# Distances and radii are shares of half the grid width unless they say "plots".
# The map is laid out from the outside in: the inner system is as wide as the
# Sun needs, cislunar space as wide as the Moon needs, and Earth gets the rest.
EDGE_PAD_PLOTS = 1.75	# free plots between the Sun or an inner planet and the edge of the map ...
BODY_PAD_PLOTS = 1.75	# ... and between it and cislunar space
CIS_PAD_PLOTS = 1.75	# cislunar space left on either side of the Moon
ORBIT_SHARE = 0.02		# ring of orbit terrain between the ocean rim and cislunar space ...
ORBIT_PLOTS = 1.5		# ... at least this thick
RIM_SHARE = 0.08		# outer part of the Earth disc that is always ocean ...
RIM_PLOTS = 2.5			# ... and never thinner than this
START_MARGIN_PLOTS = 6.0	# capitals keep this far inside the ocean rim
MOON_ANGLE = 50.0
MOON_RADIUS = 0.0638
MOON_MIN_PLOTS = 1.6
SUN_ANGLE = 200.0
SUN_RADIUS = 0.0853
SUN_MIN_PLOTS = 2.6
# custom map option 0 -> (Earth radius factor, Sun and Moon radius factor)
#   Standard Earth: Earth gets what the rings leave.
#   Large Earth: the Sun and the Moon give up 15% of their radius and Earth takes the room.
#   Small Earth: Earth gives 8% of its radius to the inner system.
EARTH_OPTIONS = {0: (1.0, 1.0), 1: (1.0, 0.85), 2: (0.92, 1.0)}
NEA_PLOTS = 2.5			# band right outside cislunar space that holds the near-Earth asteroids
R_BELT = 0.975			# the asteroid belt lies between this and R_OUTER
R_OUTER = 1.02			# beyond: outer system (the corners of the map and the edges leading to them)
R_TNO = 1.22			# beyond: trans-Neptunian space
R_OORT = 1.335			# beyond: Oort cloud

# Inner planets (the Sun is placed the same way): (name, angle in degrees, radius, minimum radius in plots)
INNER_BODIES = (
	("MERCURY", 172.0, 0.0381, 1.2),
	("VENUS",   250.0, 0.0550, 1.8),
	("MARS",     15.0, 0.0672, 2.3),
)

# Giant planets, one per corner: (name, angle, distance, radius, minimum radius in plots, ringed,
# bearings of its small moons)
GIANTS = (
	("JUPITER", 135.0, 1.17, 0.0762, 2.6, False, (0.0, 180.0, 40.0, 320.0)),
	("SATURN",  315.0, 1.17, 0.0660, 2.3, True,  (180.0, 0.0, 250.0)),
	("URANUS",  225.0, 1.17, 0.0550, 1.8, True,  (0.0, 180.0, 270.0)),
	("NEPTUNE",  45.0, 1.17, 0.0550, 1.8, False, (0.0, 180.0)),
)

# Moons: (name, planet, bearing, radius, minimum radius in plots).
# Bearings are degrees seen from the planet: 0 = towards the map centre, 90 and 270 = along the
# corner (at right angles to the diagonal), 180 = towards the corner. A moon sits on its bearing
# as close to the planet as leaves a free plot between them (and between it and the planet's ring).
MOONS = (
	("IO",        "JUPITER",  70.0, 0.0203, 1.0),
	("EUROPA",    "JUPITER", 290.0, 0.0203, 1.0),
	("GANYMEDE",  "JUPITER", 110.0, 0.0310, 1.5),
	("CALLISTO",  "JUPITER", 250.0, 0.0310, 1.5),
	("TITAN",     "SATURN",   90.0, 0.0436, 2.25),
	("ENCELADUS", "SATURN",  315.0, 0.0203, 1.0),
	("UMBRIEL",   "URANUS",   90.0, 0.0310, 1.5),
	("TRITON",    "NEPTUNE", 270.0, 0.0310, 1.5),
)
MOON_GAP_PLOTS = 1.5	# the least a moon keeps from its planet's rim; grows until the plots are clear
CORNER_PAD_PLOTS = 1.75	# free plots between a giant, its ring or its moons and the edge of the map
SQRT2 = 1.4142135623730951
RING_PLOTS = 1.45		# room a planetary ring takes outside the planet's rim
HALO_PLOTS = 3.6		# around a giant, and
MOON_HALO_PLOTS = 1.6	# around its moons, space is always outer-system terrain
MARS_CAP = 0.40			# radius of Mars' polar caps as a share of the planet's radius
METHANE_SEAS = ((-1, 0), (1, 0), (0, 2), (0, -2))	# offsets from Titan's centre, used when fully inside Titan
MAX_METHANE = 3

# what a plot is (generatePlotTypes, generateTerrainTypes and addFeatures all go by this)
K_EARTH = 0		# land-capable part of the Earth disc
K_RIM = 1		# ocean rim of the Earth disc
K_ORBIT = 2
K_CIS = 3
K_INNER = 4
K_NEA = 5		# inner system, right outside cislunar space
K_BELT = 6		# inner system, asteroid belt
K_OUTER = 7
K_TNO = 8
K_OORT = 9
K_BODY = 10		# part of a body disc

def roundToInt(f):
	return int(floor(f + 0.5))

def ringRadii(iW, iH, iOption):
	"(rEarth, rOrbit, rCis, Sun radius, Moon radius, edge) as shares of half the grid"
	rx = iW / 2.0
	(fEarthFactor, fBodyFactor) = EARTH_OPTIONS.get(iOption, EARTH_OPTIONS[0])
	fSun = fBodyFactor * max(SUN_RADIUS, SUN_MIN_PLOTS / rx)
	fMoon = fBodyFactor * max(MOON_RADIUS, MOON_MIN_PLOTS / rx)
	fOrbit = max(ORBIT_SHARE, ORBIT_PLOTS / rx)
	fCis = 2.0 * fMoon + 2.0 * CIS_PAD_PLOTS / rx
	fEdge = (min(iW, iH) / 2.0 - 0.5 - EDGE_PAD_PLOTS) / rx
	rEarth = (fEdge - 2.0 * fSun - BODY_PAD_PLOTS / rx - fCis - fOrbit) * fEarthFactor
	rOrbit = rEarth + fOrbit
	return (rEarth, rOrbit, rOrbit + fCis, fSun, fMoon, fEdge)

class SolGeometry:
	"Where everything is. Depends only on the grid size and the Earth-size option."

	def __init__(self, iW, iH, iOption):
		self.W = iW
		self.H = iH
		self.cx = (iW - 1) / 2.0
		self.cy = (iH - 1) / 2.0
		self.rx = iW / 2.0
		self.ry = iH / 2.0
		rx = self.rx
		(self.rEarth, self.rOrbit, self.rCis, fSun, fMoon, fEdge) = ringRadii(iW, iH, iOption)
		self.rLand = self.rEarth - max(RIM_SHARE * self.rEarth, RIM_PLOTS / rx)
		self.rStart = self.rLand - START_MARGIN_PLOTS / rx

		self.bodyName = []
		self.bodyX = []
		self.bodyY = []
		self.bodyR = []
		self.bodyIndex = {}
		self.giants = []		# (name, ringed, [moon names], small-moon bearings, outward angle)

		# the Moon rides in the middle of the cislunar ring, on the plot that centres it best
		a = MOON_ANGLE * pi / 180.0
		fMid = (self.rOrbit + self.rCis) / 2.0
		fX = self.cx + cos(a) * fMid * rx
		fY = self.cy + sin(a) * fMid * self.ry
		best = None
		for x in range(int(floor(fX)) - 1, int(floor(fX)) + 3):
			for y in range(int(floor(fY)) - 1, int(floor(fY)) + 3):
				key = (abs(self.dist(x, y) - fMid), (x - fX) * (x - fX) + (y - fY) * (y - fY), x, y)
				if best is None or key < best:
					best = key
		self.addDisc("MOON", best[2], best[3], fMoon * rx)

		# the Sun and the inner planets ride in the middle of what is left between
		# cislunar space and the asteroid belt; a disc that would not fit shrinks instead
		fInner = self.rCis + BODY_PAD_PLOTS / rx
		lInner = [("SUN", SUN_ANGLE, fSun)]
		for (sName, fAngle, fRadius, fMinPlots) in INNER_BODIES:
			lInner.append((sName, fAngle, max(fRadius, fMinPlots / rx)))
		for (sName, fAngle, r) in lInner:
			a = fAngle * pi / 180.0
			c = max(abs(cos(a)), abs(sin(a)))
			rFit = (fEdge - fInner * c) / (1.0 + c)
			if r > rFit:
				r = rFit
			fNear = fInner + r
			fFar = min((fEdge - r) / c, R_BELT - r)
			if fFar < fNear:
				fFar = fNear
			self.addBody(sName, fAngle, (fNear + fFar) / 2.0, r * rx)

		# giants on the diagonals; a planet and what lies beside it along the corner
		# (ring, moons at bearing 90 or 270) are centred on the diagonal together
		for (sName, fAngle, fDist, fRadius, fMinPlots, bRing, lSmall) in GIANTS:
			a = fAngle * pi / 180.0
			ux = cos(a)
			uy = sin(a)
			R = max(fRadius * rx, fMinPlots)
			fRing = 0.0
			if bRing:
				fRing = RING_PLOTS
			fLeft = fRing
			fRight = fRing
			iClear = 2
			if bRing:
				iClear = 3
			lMoons = []
			for (sMoon, sPlanet, fBearing, fMoonRadius, fMoonMin) in MOONS:
				if sPlanet != sName:
					continue
				rMoon = max(fMoonRadius * rx, fMoonMin)
				lMoons.append((sMoon, fBearing, rMoon))
				if fBearing == 90.0:
					fRight = max(fRight, fRing + MOON_GAP_PLOTS + 2.0 * rMoon)
				elif fBearing == 270.0:
					fLeft = max(fLeft, fRing + MOON_GAP_PLOTS + 2.0 * rMoon)
			fShift = (fLeft - fRight) / 2.0
			# as far out as the nominal distance, but no further than keeps the planet, its ring and
			# its moons clear of the two edges of the corner
			fNeed = abs(fShift) + (R + fRing + CORNER_PAD_PLOTS) * SQRT2
			for (sMoon, fBearing, rMoon) in lMoons:
				b = fBearing * pi / 180.0
				fReach = R + fRing + MOON_GAP_PLOTS + rMoon + 0.5
				fNeed = max(fNeed, abs(fShift + fReach * sin(b)) - fReach * cos(b) + (rMoon + CORNER_PAD_PLOTS) * SQRT2)
			fOut = min(fDist * rx, sqrt(self.cx * self.cx + self.cy * self.cy) - fNeed)
			# the unit vector along the corner (bearing 90) is the inward vector turned a quarter left
			self.addDisc(sName, self.cx + fOut * ux + fShift * uy, self.cy + fOut * uy - fShift * ux, R)
			j = self.bodyIndex[sName]
			lPlanet = self.discPoints(self.bodyX[j], self.bodyY[j], R)
			lPlaced = []
			lNames = []
			for (sMoon, fBearing, rMoon) in lMoons:
				b = fBearing * pi / 180.0
				dx = -ux * cos(b) + uy * sin(b)
				dy = -ux * sin(b) - uy * cos(b)
				fReach = R + MOON_GAP_PLOTS + rMoon
				for iStep in range(40):
					mx = roundToInt(self.bodyX[j] + fReach * dx)
					my = roundToInt(self.bodyY[j] + fReach * dy)
					lMoon = self.discPoints(mx, my, rMoon)
					bClear = self.plotGap(lMoon, lPlanet, iClear) >= iClear
					for lOther in lPlaced:
						if self.plotGap(lMoon, lOther, 2) < 2:
							bClear = False
					if bClear:
						break
					fReach += 0.25
				self.addDisc(sMoon, mx, my, rMoon)
				lPlaced.append(lMoon)
				lNames.append(sMoon)
			self.giants.append((sName, bRing, lNames, lSmall, a))

		self.classify()

	def addBody(self, sName, fAngle, fDist, fRadiusPlots):
		a = fAngle * pi / 180.0
		self.addDisc(sName, self.cx + cos(a) * fDist * self.rx, self.cy + sin(a) * fDist * self.ry, fRadiusPlots)

	def dist(self, x, y):
		"distance from the centre of the map as a share of half the grid"
		dx = (x - self.cx) / self.rx
		dy = (y - self.cy) / self.ry
		return sqrt(dx * dx + dy * dy)

	def discPoints(self, iX, iY, fRadius):
		"(x, y) of all points with whole coordinates within fRadius of (iX, iY), on the grid or not"
		out = []
		r = int(floor(fRadius))
		fR2 = fRadius * fRadius
		for dx in range(-r, r + 1):
			for dy in range(-r, r + 1):
				if dx * dx + dy * dy <= fR2:
					out.append((iX + dx, iY + dy))
		return out

	def plotGap(self, lA, lB, iEnough):
		"how many steps (diagonals count as one) lie between the nearest points of lA and lB; stops counting at iEnough"
		iBest = iEnough
		for (ax, ay) in lA:
			for (bx, by) in lB:
				d = max(abs(ax - bx), abs(ay - by))
				if d < iBest:
					iBest = d
		return iBest

	def addDisc(self, sName, fX, fY, fRadiusPlots):
		"a body: all plots within fRadiusPlots of the plot nearest to (fX, fY)"
		self.bodyIndex[sName] = len(self.bodyName)
		self.bodyName.append(sName)
		self.bodyX.append(float(roundToInt(fX)))
		self.bodyY.append(float(roundToInt(fY)))
		self.bodyR.append(fRadiusPlots)

	def earthLatitude(self, iY):
		"0.0 on Earth's equator, 1.0 at the top and bottom of the Earth disc (and beyond)."
		lat = abs(iY - self.cy) / (self.rEarth * self.ry)
		if lat > 1.0:
			lat = 1.0
		return lat

	def discPlots(self, fX, fY, fRadius):
		"indices of the grid plots within fRadius of (fX, fY)"
		out = []
		x0 = max(0, int(floor(fX - fRadius)))
		x1 = min(self.W - 1, int(floor(fX + fRadius)) + 1)
		y0 = max(0, int(floor(fY - fRadius)))
		y1 = min(self.H - 1, int(floor(fY + fRadius)) + 1)
		fR2 = fRadius * fRadius
		for y in range(y0, y1 + 1):
			for x in range(x0, x1 + 1):
				if (x - fX) * (x - fX) + (y - fY) * (y - fY) <= fR2:
					out.append(y * self.W + x)
		return out

	def classify(self):
		iW = self.W
		iH = self.H
		rx = self.rx
		fNea = self.rCis + NEA_PLOTS / rx
		kind = [K_INNER] * (iW * iH)
		self.startPlots = []
		for y in range(iH):
			dy = (y - self.cy) / self.ry
			dy2 = dy * dy
			iRow = y * iW
			for x in range(iW):
				dx = (x - self.cx) / rx
				d = sqrt(dx * dx + dy2)
				if d <= self.rLand:
					k = K_EARTH
					if d <= self.rStart:
						self.startPlots.append(iRow + x)
				elif d <= self.rEarth:
					k = K_RIM
				elif d <= self.rOrbit:
					k = K_ORBIT
				elif d <= self.rCis:
					k = K_CIS
				elif d <= fNea:
					k = K_NEA
				elif d <= R_BELT:
					k = K_INNER
				elif d <= R_OUTER:
					k = K_BELT
				elif d <= R_TNO:
					k = K_OUTER
				elif d <= R_OORT:
					k = K_TNO
				else:
					k = K_OORT
				kind[iRow + x] = k

		# around a giant and its moons space is outer-system terrain whatever the distance
		for (sName, bRing, lMoons, lSmall, a) in self.giants:
			lHalo = [(sName, HALO_PLOTS)]
			for sMoon in lMoons:
				lHalo.append((sMoon, MOON_HALO_PLOTS))
			for (sBody, fExtra) in lHalo:
				j = self.bodyIndex[sBody]
				for i in self.discPlots(self.bodyX[j], self.bodyY[j], self.bodyR[j] + fExtra):
					if kind[i] >= K_INNER:
						kind[i] = K_OUTER

		# the bodies; a plot belongs to the first disc that covers it, and no disc
		# ever takes a plot from Earth, its rim or the orbit ring
		self.bodyPlots = {}
		for j in range(len(self.bodyName)):
			lPlots = []
			for i in self.discPlots(self.bodyX[j], self.bodyY[j], self.bodyR[j]):
				if kind[i] > K_ORBIT and kind[i] != K_BODY:
					kind[i] = K_BODY
					lPlots.append(i)
			self.bodyPlots[self.bodyName[j]] = lPlots

		# the plots that touch a giant: seats for its small moons, the rest is its ring (if it has one)
		self.ringPlots = {}
		self.smallMoonPlots = {}
		for (sName, bRing, lMoons, lSmall, a) in self.giants:
			j = self.bodyIndex[sName]
			lTouch = []
			seen = {}
			for i in self.bodyPlots[sName]:
				x = i % iW
				y = i // iW
				for dx in (-1, 0, 1):
					for dy in (-1, 0, 1):
						xx = x + dx
						yy = y + dy
						if xx < 0 or yy < 0 or xx >= iW or yy >= iH:
							continue
						k = yy * iW + xx
						if kind[k] == K_OUTER and not k in seen:
							seen[k] = 1
							lTouch.append(k)
			lTouch.sort()
			lSeats = []
			for fBearing in lSmall:
				b = fBearing * pi / 180.0
				tx = self.bodyX[j] + (self.bodyR[j] + 1.0) * (-cos(a) * cos(b) + sin(a) * sin(b))
				ty = self.bodyY[j] + (self.bodyR[j] + 1.0) * (-cos(a) * sin(b) - sin(a) * cos(b))
				iBest = -1
				fBest = 0.0
				for k in lTouch:
					if k in lSeats:
						continue
					f = (k % iW - tx) * (k % iW - tx) + (k // iW - ty) * (k // iW - ty)
					if iBest < 0 or f < fBest:
						iBest = k
						fBest = f
				if iBest >= 0:
					lSeats.append(iBest)
			self.smallMoonPlots[sName] = lSeats
			lRing = []
			if bRing:
				for k in lTouch:
					if not k in lSeats:
						lRing.append(k)
			self.ringPlots[sName] = lRing

		# Titan's methane seas: plots with all eight neighbours on Titan, never side by side
		self.methanePlots = []
		if "TITAN" in self.bodyIndex:
			j = self.bodyIndex["TITAN"]
			tx = int(self.bodyX[j])
			ty = int(self.bodyY[j])
			titan = {}
			for i in self.bodyPlots["TITAN"]:
				titan[i] = 1
			for (ox, oy) in METHANE_SEAS:
				if len(self.methanePlots) >= MAX_METHANE:
					break
				bInside = True
				for ddx in (-1, 0, 1):
					for ddy in (-1, 0, 1):
						if not ((ty + oy + ddy) * iW + tx + ox + ddx) in titan:
							bInside = False
				if bInside:
					self.methanePlots.append((ty + oy) * iW + tx + ox)

		# Mars: a polar cap around its northernmost and around its southernmost point
		self.marsIce = {}
		if "MARS" in self.bodyIndex:
			j = self.bodyIndex["MARS"]
			bx = self.bodyX[j]
			by = self.bodyY[j]
			R = self.bodyR[j]
			fCap2 = (MARS_CAP * R) * (MARS_CAP * R)
			north = None
			south = None
			for i in self.bodyPlots["MARS"]:
				x = i % iW
				y = i // iW
				fNorth = (x - bx) * (x - bx) + (y - by - R) * (y - by - R)
				fSouth = (x - bx) * (x - bx) + (y - by + R) * (y - by + R)
				if fNorth <= fCap2 or fSouth <= fCap2:
					self.marsIce[i] = 1
				if north is None or (fNorth, i) < north:
					north = (fNorth, i)
				if south is None or (fSouth, i) < south:
					south = (fSouth, i)
			if north is not None:
				self.marsIce[north[1]] = 1
				self.marsIce[south[1]] = 1

		self.kind = kind
		self.earthPlots = []
		self.rimPlots = []
		self.kindPlots = {K_NEA: [], K_BELT: [], K_OUTER: [], K_TNO: [], K_OORT: []}
		for i in range(iW * iH):
			k = kind[i]
			if k == K_EARTH:
				self.earthPlots.append(i)
			elif k == K_RIM:
				self.rimPlots.append(i)
			elif k in self.kindPlots:
				self.kindPlots[k].append(i)

	def corner(self, i):
		"0..3: which quarter of the map plot i lies in"
		c = 0
		if (i % self.W) > self.cx:
			c += 1
		if (i // self.W) > self.cy:
			c += 2
		return c

g_geometry = {}		# (width, height, Earth-size option) -> SolGeometry
g_iEarthLand = -1	# land plots on Earth as generated (for minStartingDistanceModifier)
g_iStartModifier = None
g_bMeasuring = False	# set while minStartingDistanceModifier asks the DLL for its unmodified range

def getGeometry():
	map = CyMap()
	key = (map.getGridWidth(), map.getGridHeight(), int(map.getCustomMapOption(0)))
	if not key in g_geometry:
		g_geometry.clear()
		L = None
		if key[0] > key[1]:
			L = sunRoomLayout()		# revision 5: only a map with the Sun room is wider than high
		if L is not None:
			g_geometry[key] = L.RoomGeometry(key[1], key[0] - key[1], key[2])
		else:
			g_geometry[key] = SolGeometry(key[0], key[1], key[2])
	return g_geometry[key]

def randInt(rand, n, sLog):
	"0 <= result < n from the map RNG (CyRandom.get takes at most 65535)"
	if n <= 65535:
		return rand.get(n, sLog)
	return (rand.get(65535, sLog) * 65535 + rand.get(65535, sLog)) % n

def pickSome(lItems, iCount, rand, sLog):
	"iCount items of lItems in random order (map RNG; fewer if the list is shorter)"
	l = lItems[:]
	n = len(l)
	if iCount > n:
		iCount = n
	for k in range(iCount):
		j = k + randInt(rand, n - k, sLog)
		item = l[j]
		l[j] = l[k]
		l[k] = item
	return l[:iCount]

def quota(mix, n):
	"n names in the proportions of mix ((percent, name), ...); every name gets a plot if n allows"
	counts = []
	order = []
	total = 0
	for j in range(len(mix)):
		c = (n * mix[j][0]) // 100
		counts.append(c)
		order.append((-((n * mix[j][0]) % 100), j))
		total += c
	order.sort()
	k = 0
	while total < n:
		counts[order[k % len(order)][1]] += 1
		total += 1
		k += 1
	if n >= len(mix):
		for j in range(len(mix)):
			if counts[j] == 0:
				iBig = 0
				for m in range(len(mix)):
					if counts[m] > counts[iBig]:
						iBig = m
				counts[iBig] -= 1
				counts[j] = 1
	out = []
	for j in range(len(mix)):
		out.extend([mix[j][1]] * counts[j])
	return out

# ------------------------------------------------------------------ latitude

RESCALED_POLE = 14	# latitude of the poles in the "Rescaled Latitude Limits" XML that goes with the C2C space maps

def poleLatitude():
	# The DLL compares plot latitudes with the limits in the bonus, building and
	# spawn XML. Stock C2C writes those limits in degrees (pole = 90). The
	# "Rescaled Latitude Limits" XML recommended for the space maps squeezes
	# them so that the pole is at about 14. Tell the two apart by the largest
	# limit found on any bonus.
	gc = CyGlobalContext()
	iHighest = 0
	for i in range(gc.getNumBonusInfos()):
		info = gc.getBonusInfo(i)
		iMax = info.getMaxLatitude()
		if iMax < 90 and iMax > iHighest:
			iHighest = iMax
		iMin = info.getMinLatitude()
		if iMin > iHighest:
			iHighest = iMin
	if iHighest > 0 and iHighest <= 20:
		return RESCALED_POLE
	return 90

def edgeLatitude():
	# Latitude of the top row of the grid. Earth's poles are the top and bottom
	# of the Earth disc, so the edge of the grid lies further "north" than the
	# pole. The DLL accepts nothing beyond 90, which with stock XML leaves Earth
	# short of the pole (never wrong, only milder).
	map = CyMap()
	iW = map.getGridWidth()
	iH = map.getGridHeight()
	if iW < 16 or iH < 16:
		return 90
	iN = min(iW, iH)		# revision 5: the layout square (the Sun room adds columns only)
	fEarth = ringRadii(iN, iN, int(map.getCustomMapOption(0)))[0]
	if fEarth < 0.1:
		return 90
	iEdge = int(poleLatitude() / fEarth + 0.5)
	if iEdge > 90:
		iEdge = 90
	return iEdge

def getTopLatitude():
	return edgeLatitude()

def getBottomLatitude():
	return -edgeLatitude()

# ------------------------------------------------------------------ plots

FRAC_EXP = 7			# the grid is square, so the source fractals are too (default is 7 by 6)
CONTINENT_GRAIN = 3
HILLS_GRAIN = 4
# Land as a share of the whole Earth disc (rim included) at medium sea level, minus the sea level's change (very low
# -14, low -7, medium 0, high +7). 2026-11-17 (the user: "lower all the sea levels a tier to allow for more land
# plots"): 40 instead of 33, so every setting gives what the next lower one gave - high 33, medium 40, low 47, very
# low 54 percent; the upper clamp was 50 and is 60, so very low really reaches 54. The ocean rim is not part of the
# land-capable zone, so Earth stays closed by ocean at any share.
LAND_PERCENT = 40
MIN_LAND_PERCENT = 20
MAX_LAND_PERCENT = 60
MIN_START_PLOTS = 96	# flat or hilly land plots guaranteed inside the start zone
TAPER_START = 0.85		# beyond this share of the land-capable radius the ground sinks towards the ocean rim ...
COAST_TAPER = 40		# ... by up to this much (heights run from 0 to 255), so that the rim cuts fewer continents off

class SolFractalWorld(MGU.FractalWorld):

	def __init__(self):
		MGU.FractalWorld.__init__(self, FRAC_EXP, FRAC_EXP)

	def generatePlotTypes(self):
		# Earth is a fractal world like any other, but the sea level is set inside
		# the disc: exactly the highest plots of the land-capable zone become land,
		# so the land share does not depend on which part of the fractal the disc
		# happens to cover. Everything else is flat land (space); the rim of the
		# disc and Titan's seas are water.
		global g_iEarthLand, g_iStartModifier
		geo = getGeometry()
		iW = self.iNumPlotsX
		iH = self.iNumPlotsY
		# no rifts (the rift code assumes a map that wraps in X)
		self.initFractal(continent_grain = CONTINENT_GRAIN, rift_grain = -1, has_center_rift = False)
		self.hillsFrac.fracInit(iW, iH, HILLS_GRAIN, self.mapRand, self.iFlags, self.fracXExp, self.fracYExp)
		self.peaksFrac.fracInit(iW, iH, HILLS_GRAIN + 1, self.mapRand, self.iFlags, self.fracXExp, self.fracYExp)
		iHillsBottom1 = self.hillsFrac.getHeightFromPercent(max((self.hillGroupOneBase - self.hillGroupOneRange), 0))
		iHillsTop1 = self.hillsFrac.getHeightFromPercent(min((self.hillGroupOneBase + self.hillGroupOneRange), 100))
		iHillsBottom2 = self.hillsFrac.getHeightFromPercent(max((self.hillGroupTwoBase - self.hillGroupTwoRange), 0))
		iHillsTop2 = self.hillsFrac.getHeightFromPercent(min((self.hillGroupTwoBase + self.hillGroupTwoRange), 100))
		iPeakThreshold = self.peaksFrac.getHeightFromPercent(self.peakPercent)

		plots = [PlotTypes.PLOT_LAND] * (iW * iH)
		for i in geo.rimPlots:
			plots[i] = PlotTypes.PLOT_OCEAN
		for i in geo.methanePlots:
			plots[i] = PlotTypes.PLOT_OCEAN

		ranked = []
		fTaperFrom = TAPER_START * geo.rLand
		fTaperSpan = geo.rLand - fTaperFrom
		for i in geo.earthPlots:
			x = i % iW
			y = i // iW
			iHeight = self.continentsFrac.getHeight(x, y)
			d = geo.dist(x, y)
			if d > fTaperFrom:
				f = (d - fTaperFrom) / fTaperSpan
				iHeight -= int(COAST_TAPER * f * f)
			ranked.append((iHeight, self.hillsFrac.getHeight(x, y), i))
		ranked.sort()
		ranked.reverse()
		iLandPercent = LAND_PERCENT - self.seaLevelChange
		iLandPercent = max(MIN_LAND_PERCENT, min(MAX_LAND_PERCENT, iLandPercent))
		iLand = ((len(geo.earthPlots) + len(geo.rimPlots)) * iLandPercent) // 100
		if iLand > len(ranked):
			iLand = len(ranked)
		n = 0
		for (iHeight, iHillVal, i) in ranked:
			if n >= iLand:
				plots[i] = PlotTypes.PLOT_OCEAN
				continue
			n += 1
			if ((iHillVal >= iHillsBottom1 and iHillVal <= iHillsTop1) or (iHillVal >= iHillsBottom2 and iHillVal <= iHillsTop2)):
				if self.peaksFrac.getHeight(i % iW, i // iW) <= iPeakThreshold:
					plots[i] = PlotTypes.PLOT_PEAK
				else:
					plots[i] = PlotTypes.PLOT_HILLS

		# capitals need flat or hilly land well inside the disc; there is always
		# plenty, but make that a guarantee instead of a likelihood
		start = {}
		for i in geo.startPlots:
			start[i] = 1
		iOpen = 0
		for i in geo.startPlots:
			if plots[i] == PlotTypes.PLOT_LAND or plots[i] == PlotTypes.PLOT_HILLS:
				iOpen += 1
		for (iHeight, iHillVal, i) in ranked:
			if iOpen >= MIN_START_PLOTS:
				break
			if i in start and plots[i] != PlotTypes.PLOT_LAND and plots[i] != PlotTypes.PLOT_HILLS:
				plots[i] = PlotTypes.PLOT_LAND
				iOpen += 1

		g_iEarthLand = 0
		for i in geo.earthPlots:
			if plots[i] != PlotTypes.PLOT_OCEAN:
				g_iEarthLand += 1
		g_iStartModifier = None
		return plots

def generatePlotTypes():
	global g_dtShelf, g_dtHoloArea, g_dtStartFallbacks, g_dtRing
	g_dtShelf = {}		# revision 4: a new map has no shelf until its own glacial pass
	g_dtHoloArea = {}
	g_dtRing = {}
	g_dtStartFallbacks = 0
	NiTextOut("Setting Plot Types (Python Sol) ...")
	fractal_world = SolFractalWorld()
	return fractal_world.generatePlotTypes()

# ------------------------------------------------------------------ terrain

TERRAIN_GRAIN = 5

MOON_MIX = (
	(35, "TERRAIN_LUNAR_REGOLITH"),
	(25, "TERRAIN_LUNAR_MARE"),
	(20, "TERRAIN_LUNAR_HIGHLAND"),
	(12, "TERRAIN_LUNAR_RILLE"),
	(8, "TERRAIN_LUNAR_DOME"),
)
VENUS_MIX = (
	(40, "TERRAIN_VENUS"),
	(30, "TERRAIN_VENUS_LOWLANDS"),
	(30, "TERRAIN_VENUS_HIGHLANDS"),
)
# outside the polar caps; desert and dunes (like the ice of the caps, no city can stand on them) are kept rare
MARS_MIX = (
	(32, "TERRAIN_MARTIAN_PLAINS"),
	(28, "TERRAIN_MARTIAN_BARREN"),
	(14, "TERRAIN_MARTIAN_ROCKY"),
	(14, "TERRAIN_MARTIAN_PERMAFROST"),
	(7, "TERRAIN_MARTIAN_DESERT"),
	(5, "TERRAIN_MARTIAN_DUNES"),
)
SINGLE_TERRAIN = {
	"SUN": "TERRAIN_SUN", "MERCURY": "TERRAIN_MERCURY",
	"JUPITER": "TERRAIN_JUPITER", "SATURN": "TERRAIN_SATURN", "URANUS": "TERRAIN_URANUS", "NEPTUNE": "TERRAIN_NEPTUNE",
	"IO": "TERRAIN_IO", "EUROPA": "TERRAIN_EUROPA", "GANYMEDE": "TERRAIN_GANYMEDE", "CALLISTO": "TERRAIN_CALLISTO",
	"TITAN": "TERRAIN_TITAN", "ENCELADUS": "TERRAIN_ENCELADUS", "UMBRIEL": "TERRAIN_UMBRIEL", "TRITON": "TERRAIN_TRITON",
}
BACKGROUND = {
	K_ORBIT: "TERRAIN_ORBIT", K_CIS: "TERRAIN_CISLUNAR_SPACE",
	K_INNER: "TERRAIN_INNER_SOLAR_SYSTEM", K_NEA: "TERRAIN_INNER_SOLAR_SYSTEM", K_BELT: "TERRAIN_INNER_SOLAR_SYSTEM",
	K_OUTER: "TERRAIN_OUTER_SOLAR_SYSTEM",
	K_TNO: "TERRAIN_TRANSNEPTUNIAN_SPACE", K_OORT: "TERRAIN_TRANSNEPTUNIAN_SPACE",
}
ASTEROID_SURFACE_PERMILLE = 15	# of the belt plots; these are rocks a city can stand on
MIN_ASTEROID_SURFACE = 6
KBO_PAIR_PERCENT = 3			# of the trans-Neptunian plots; Kuiper belt objects come as pairs of plots
MIN_KBO_PAIRS = 1				# per corner

class SolTerrainGenerator(MGU.TerrainGenerator):

	def __init__(self):
		MGU.TerrainGenerator.__init__(self, fracXExp=FRAC_EXP, fracYExp=FRAC_EXP, grain_amount=TERRAIN_GRAIN)
		self.geo = getGeometry()

	def getLatitudeAtPlot(self, iX, iY):
		# The Earth disc's centre line is the equator, its top and bottom are the
		# poles; space plots don't care.
		return self.geo.earthLatitude(iY)

	def terrain(self, sName, iFallback):
		t = self.GC.getInfoTypeForString(sName)
		if t < 0:
			return iFallback
		return t

	def specialTerrain(self):
		"plot index -> terrain for everything that is not Earth and not plain space"
		geo = self.geo
		iW = self.iWidth
		special = {}
		tInner = self.terrain("TERRAIN_INNER_SOLAR_SYSTEM", 0)
		tOuter = self.terrain("TERRAIN_OUTER_SOLAR_SYSTEM", tInner)
		tCis = self.terrain("TERRAIN_CISLUNAR_SPACE", tInner)

		for j in range(len(geo.bodyName)):
			sName = geo.bodyName[j]
			lPlots = geo.bodyPlots[sName]
			# a body whose terrain is missing from the XML dissolves into the space around it
			iHome = tOuter
			if sName == "MOON":
				iHome = tCis
				mix = MOON_MIX
			elif sName == "VENUS":
				iHome = tInner
				mix = VENUS_MIX
			elif sName == "MARS":
				iHome = tInner
				mix = MARS_MIX
				tIce = self.terrain("TERRAIN_MARTIAN_ICE", self.terrain("TERRAIN_MARTIAN_PERMAFROST", iHome))
				lRest = []
				for i in lPlots:
					if i in geo.marsIce:
						special[i] = tIce
					else:
						lRest.append(i)
				lPlots = lRest
			else:
				if sName == "SUN" or sName == "MERCURY":
					iHome = tInner
				t = self.terrain(SINGLE_TERRAIN[sName], iHome)
				for i in lPlots:
					special[i] = t
				continue
			# a mix: exact shares, the map RNG only decides which plot gets what
			lNames = quota(mix, len(lPlots))
			lOrder = pickSome(lPlots, len(lPlots), self.mapRand, "Sol body terrain")
			for k in range(len(lOrder)):
				special[lOrder[k]] = self.terrain(lNames[k], iHome)

		tMethane = self.terrain("TERRAIN_METHANE_OCEAN", -1)
		if tMethane >= 0:
			for i in geo.methanePlots:
				special[i] = tMethane

		# asteroid belt: a few rocks big enough to build on
		tRock = self.terrain("TERRAIN_ASTEROID_SURFACE", -1)
		lBelt = geo.kindPlots[K_BELT]
		if tRock >= 0 and len(lBelt) > 0:
			iRocks = max(MIN_ASTEROID_SURFACE, (len(lBelt) * ASTEROID_SURFACE_PERMILLE) // 1000)
			for i in pickSome(lBelt, iRocks, self.mapRand, "Sol asteroid surface"):
				special[i] = tRock

		# Kuiper belt objects: pairs of plots in trans-Neptunian space, a share in every corner
		tKBO = self.terrain("TERRAIN_KUIPER_BELT_OBJECT", -1)
		if tKBO >= 0:
			lCorners = [[], [], [], []]
			for i in geo.kindPlots[K_TNO]:
				lCorners[geo.corner(i)].append(i)
			for lTNO in lCorners:
				if len(lTNO) == 0:
					continue
				iPairs = max(MIN_KBO_PAIRS, (len(lTNO) * KBO_PAIR_PERCENT) // 100)
				for i in pickSome(lTNO, iPairs, self.mapRand, "Sol Kuiper belt"):
					special[i] = tKBO
					if (i % iW) + 1 < iW and geo.kind[i + 1] == K_TNO:
						special[i + 1] = tKBO
		return special

	def generateTerrain(self):
		geo = self.geo
		iW = self.iWidth
		iNumPlots = iW * self.iHeight
		special = self.specialTerrain()
		background = {}
		for k in BACKGROUND.keys():
			background[k] = self.terrain(BACKGROUND[k], self.terrain("TERRAIN_INNER_SOLAR_SYSTEM", 0))
		# an install without orbit terrain gets cislunar space there
		background[K_ORBIT] = self.terrain("TERRAIN_ORBIT", background[K_CIS])
		terrainData = [0] * iNumPlots
		for i in range(iNumPlots):
			k = geo.kind[i]
			if k == K_EARTH or k == K_RIM:
				terrainData[i] = MGU.TerrainGenerator.generateTerrainAtPlot(self, i % iW, i // iW)
			elif i in special:
				terrainData[i] = special[i]
			elif k == K_BODY:
				terrainData[i] = background[K_OUTER]
			else:
				terrainData[i] = background[k]
		return terrainData

def generateTerrainTypes():
	NiTextOut("Generating Terrain (Python Sol) ...")
	terraingen = SolTerrainGenerator()
	return terraingen.generateTerrain()

# ------------------------------------------------------------------ rivers and lakes

def addLakes():
	# Runs right after the DLL's river pass. addRivers is deliberately left to
	# the DLL so that Earth gets the same rivers as on any other map, but the
	# DLL treats all land alike and has just drawn rivers across space as well.
	# So: take every river edge that is not on Earth away again (the three
	# calls CvPlot::erase itself uses), then make lakes on Earth only, by the
	# DLL's own rule (CvMapGenerator::addLakes).
	# Mind that every CyMap.sPlot() call returns the same object, re-pointed.
	NiTextOut("Adding Lakes (Python Sol) ...")
	geo = getGeometry()
	gc = CyGlobalContext()
	map = gc.getMap()
	iW = geo.W
	eNone = CardinalDirectionTypes.NO_CARDINALDIRECTION
	for i in range(iW * geo.H):
		if geo.kind[i] == K_EARTH:
			continue
		pPlot = map.sPlot(i % iW, i // iW)
		if pPlot.isNOfRiver():
			pPlot.setNOfRiver(False, eNone)
		if pPlot.isWOfRiver():
			pPlot.setWOfRiver(False, eNone)
		if pPlot.getRiverID() != -1:
			pPlot.setRiverID(-1)

	iLakeRand = gc.getDefineINT("LAKE_PLOT_RAND")
	if iLakeRand < 1:
		iLakeRand = 160
	mapRand = gc.getGame().getMapRand()
	for i in geo.earthPlots:
		x = i % iW
		y = i // iW
		pPlot = map.plot(x, y)
		if pPlot.isWater() or pPlot.isRiver():
			continue
		bCoast = False
		for dx in (-1, 0, 1):
			for dy in (-1, 0, 1):
				if (dx != 0 or dy != 0) and map.sPlot(x + dx, y + dy).isWater():
					bCoast = True
		if bCoast:
			continue
		if randInt(mapRand, iLakeRand, "Sol addLakes") == 0:
			pPlot.setPlotType(PlotTypes.PLOT_OCEAN, True, True)

# ------------------------------------------------------------------ features

FEATURE_GRAIN = 6		# jungle grain; forests one finer (MGU defaults are 5 and 6 on a 7 by 6 fractal)
SPACE_VARIETY = 0		# art variety of the space features, as on the hand-built maps
CRATER_PERCENT = 6		# of the Moon's plots
MIN_CRATERS = 3
NEA_PERCENT = 5			# near-Earth asteroids, of their band
MIN_NEA = 4
BELT_PERCENT = 16		# asteroids, of the belt plots
MIN_BELT = 8
OUTER_ASTEROID_PERCENT = 1	# stray asteroids, of the outer-system plots
MIN_OUTER_ASTEROIDS = 4
TNO_ASTEROID_PERCENT = 5
MIN_TNO_ASTEROIDS = 4
SEDNOID_PERCENT = 2		# per corner, never fewer than one

class SolFeatureGenerator(MGU.FeatureGenerator):

	def __init__(self):
		MGU.FeatureGenerator.__init__(self, jungle_grain=FEATURE_GRAIN, forest_grain=FEATURE_GRAIN + 1, fracXExp=FRAC_EXP, fracYExp=FRAC_EXP)
		self.geo = getGeometry()

	def addFeaturesAtPlot(self, iX, iY):
		# the normal feature rules apply on Earth and nowhere else
		k = self.geo.kind[iY * self.iGridW + iX]
		if k == K_EARTH or k == K_RIM:
			MGU.FeatureGenerator.addFeaturesAtPlot(self, iX, iY)

	def getLatitudeAtPlot(self, iX, iY):
		return self.geo.earthLatitude(iY)

	def feature(self, sName):
		return self.GC.getInfoTypeForString(sName)

	def scatter(self, lPlots, iFeature, iCount, sLog):
		"Put iFeature on up to iCount plots of lPlots, in random order, wherever the DLL's own rules allow it."
		if iFeature < 0 or iCount <= 0:
			return 0
		iW = self.iGridW
		l = lPlots[:]
		n = len(l)
		iDone = 0
		k = 0
		while k < n and iDone < iCount:
			j = k + randInt(self.mapRand, n - k, sLog)
			i = l[j]
			l[j] = l[k]
			l[k] = i
			k += 1
			pPlot = self.map.sPlot(i % iW, i // iW)
			if pPlot.canHaveFeature(iFeature):
				pPlot.setFeatureType(iFeature, SPACE_VARIETY)
				iDone += 1
		return iDone

	def addSpaceFeatures(self):
		# The space features of the mod never appear by themselves (no appearance
		# chance in the XML) and several buildings need them in a city's vicinity.
		# Amounts are fixed shares with a floor; the map RNG only picks the plots.
		geo = self.geo
		iAsteroids = self.feature("FEATURE_ASTEROIDS")
		iRing = self.feature("FEATURE_PLANETARY_RING")
		iSmallMoon = self.feature("FEATURE_SMALL_MOON")
		iOort = self.feature("FEATURE_OORT_CLOUD")
		iSednoid = self.feature("FEATURE_SEDNOID")

		# Luna: a few craters, the three sizes in turn
		lMoon = geo.bodyPlots.get("MOON", [])
		iCraters = max(MIN_CRATERS, (len(lMoon) * CRATER_PERCENT) // 100)
		lSizes = ("FEATURE_CRATER_SMALL", "FEATURE_CRATER_MEDIUM", "FEATURE_CRATER_SMALL", "FEATURE_CRATER_LARGE")
		for k in range(iCraters):
			self.scatter(lMoon, self.feature(lSizes[k % len(lSizes)]), 1, "Sol crater")

		# rings and small moons have fixed places: the plots that touch the planet
		for (sName, bRing, lMoons, lSmall, a) in geo.giants:
			lSeats = geo.smallMoonPlots[sName]
			self.scatter(lSeats, iSmallMoon, len(lSeats), "Sol small moon")
			lRing = geo.ringPlots[sName]
			self.scatter(lRing, iRing, len(lRing), "Sol ring")

		# asteroids: near Earth, the belt, a few strays further out
		lNea = geo.kindPlots[K_NEA]
		self.scatter(lNea, iAsteroids, max(MIN_NEA, (len(lNea) * NEA_PERCENT) // 100), "Sol near-Earth asteroid")
		lBelt = geo.kindPlots[K_BELT]
		self.scatter(lBelt, iAsteroids, max(MIN_BELT, (len(lBelt) * BELT_PERCENT) // 100), "Sol asteroid belt")
		lOuter = geo.kindPlots[K_OUTER]
		self.scatter(lOuter, iAsteroids, max(MIN_OUTER_ASTEROIDS, (len(lOuter) * OUTER_ASTEROID_PERCENT) // 100), "Sol outer asteroid")
		lTNO = geo.kindPlots[K_TNO]
		self.scatter(lTNO, iAsteroids, max(MIN_TNO_ASTEROIDS, (len(lTNO) * TNO_ASTEROID_PERCENT) // 100), "Sol trans-Neptunian asteroid")

		# the fringe: sednoids in every corner, the Oort cloud on the outermost plots
		lCorners = [[], [], [], []]
		for i in lTNO:
			lCorners[geo.corner(i)].append(i)
		for lCorner in lCorners:
			self.scatter(lCorner, iSednoid, max(1, (len(lCorner) * SEDNOID_PERCENT) // 100), "Sol sednoid")
		lOort = geo.kindPlots[K_OORT]
		self.scatter(lOort, iOort, len(lOort), "Sol Oort cloud")

def addFeatures():
	NiTextOut("Adding Features (Python Sol) ...")
	featuregen = SolFeatureGenerator()
	featuregen.addFeatures()
	featuregen.addSpaceFeatures()
	return 0

# ------------------------------------------------------------------ starts & extras

def minStartingDistanceModifier():
	# The DLL sizes the distance it wants between capitals by all land plots and
	# by the full width of the map (CvPlayer::startingPlotRange):
	#     range = a part that grows with map width x land plots + one plot per civilization
	# Here most "land" is space, so the first part is scaled back to what Earth
	# alone would give. The DLL asks for this modifier for every plot it
	# evaluates, hence the cache.
	global g_iStartModifier, g_bMeasuring
	if g_bMeasuring:
		return 0
	if g_iStartModifier is None:
		geo = getGeometry()
		gc = CyGlobalContext()
		map = gc.getMap()
		iW = geo.W
		iEarthLand = g_iEarthLand
		if iEarthLand < 0:
			iEarthLand = 0
			for i in geo.earthPlots:
				if not map.sPlot(i % iW, i // iW).isWater():
					iEarthLand += 1
		iAllLand = map.getLandPlots()
		g_iStartModifier = 0
		if iEarthLand >= 1 and iAllLand >= iEarthLand:
			fEarthSpan = 2.0 * geo.rLand * geo.rx
			fMapSpan = max(geo.W, geo.H) - 1.0
			fShare = ((10.0 + fEarthSpan) * iEarthLand) / ((10.0 + fMapSpan) * iAllLand)
			# the DLL's own figure without a modifier (it asks back here; g_bMeasuring answers 0)
			iRange = 0
			g_bMeasuring = True
			try:
				try:
					iRange = gc.getPlayer(0).startingPlotRange()
				except:
					iRange = 0
			finally:
				g_bMeasuring = False
			iPerCiv = min((map.getNumAreas() + 1) // 2, gc.getGame().countCivPlayersAlive())
			if iRange > iPerCiv and iPerCiv >= 0:
				g_iStartModifier = int(100.0 * ((iRange - iPerCiv) * fShare + iPerCiv) / iRange + 0.5) - 100
			else:
				g_iStartModifier = int(100.0 * fShare) - 100
	return g_iStartModifier

POLAR_START_TERRAINS = ("TERRAIN_ICE", "TERRAIN_PERMAFROST")	# never a capital while anything else is open
MIN_GOOD_NEIGHBOURS = 5		# ... nor a plot with fewer non-polar, non-peak land plots among its 8 neighbours

MAX_SHELF_NEIGHBOURS = 3	# revision 4: an Ice Age capital is never on the shelf nor beside more shelf than this
MIN_START_AREA = 40		# round 13 decision 21: ... and its Holocene land area has at least this many plots
MIN_WARM_RING = 12		# round 13 (after decision 29): ... and this many of the 24 plots of rings 1-2 are warm land at T0
MIN_WARM_RING_LOW = 8		# (not water, peak, ice, permafrost, tundra, jagged or Shelf Plain); the first fallback step
WARM_RING_COLD = ("TERRAIN_ICE", "TERRAIN_PERMAFROST", "TERRAIN_TUNDRA", "TERRAIN_JAGGED", "TERRAIN_HZ_SHELF")
				# (revision 3's smallest start area on the proof maps was 8 plots, so the decision's floor of 40 holds)

def goodStartPlot(map, x, y, lPolar):
	"Not polar itself, and at least MIN_GOOD_NEIGHBOURS non-polar, non-peak land plots around it."
	pPlot = map.plot(x, y)
	if pPlot.getTerrainType() in lPolar:
		return False
	if len(g_dtShelf) > 0:
		# the shelf drowns as the world thaws (Ice Age maps only; g_dtShelf is empty on a Holocene map)
		iW = map.getGridWidth()
		if (y * iW + x) in g_dtShelf:
			return False
		iShelf = 0
		for dx in (-1, 0, 1):
			for dy in (-1, 0, 1):
				if (dx != 0 or dy != 0) and ((y + dy) * iW + x + dx) in g_dtShelf:
					iShelf += 1
		if iShelf > MAX_SHELF_NEIGHBOURS:
			return False
		if g_dtHoloArea.get(y * iW + x, 0) < MIN_START_AREA:
			return False	# decision 21: the land that stays after the thaw must be a real land area
	iGood = 0
	for dx in (-1, 0, 1):
		for dy in (-1, 0, 1):
			if dx == 0 and dy == 0:
				continue
			if x + dx < 0 or y + dy < 0 or x + dx >= map.getGridWidth() or y + dy >= map.getGridHeight():
				continue	# (CyPlot has no isNone in this DLL; the start zone lies well inside the map anyway)
			pN = map.plot(x + dx, y + dy)
			if pN.isWater() or pN.isPeak() or pN.getTerrainType() in lPolar:
				continue
			if ((y + dy) * map.getGridWidth() + x + dx) in g_dtShelf:
				continue	# decision 21: the shelf counts as water (empty on a Holocene map)
			iGood += 1
	return iGood >= MIN_GOOD_NEIGHBOURS

def findStartingPlot(argsList):
	# Capitals go on flat or hilly land of the start zone: Earth, a few plots
	# inside the ocean rim, so that nothing the DLL does around a capital can
	# reach space. One pass over the DLL's found values; if those are all zero
	# the plot farthest from the capitals already placed is taken, so this
	# always returns a plot and never loops.
	# 2026-11-17: both passes first look only at GOOD plots (not ice or permafrost, at least five non-polar,
	# non-peak land neighbours): on a crowded Earth the DLL's found value of a polar plot can be the best one left
	# (two capitals on ice in a 16-civ Gigantic game). Only when no good plot is open, every open plot counts.
	global g_dtStartFallbacks
	[playerID] = argsList
	geo = getGeometry()
	gc = CyGlobalContext()
	map = gc.getMap()
	iW = geo.W
	lPolar = []
	for sTerrain in POLAR_START_TERRAINS:
		iTerrain = gc.getInfoTypeForString(sTerrain)
		if iTerrain >= 0:
			lPolar.append(iTerrain)
	gc.getPlayer(playerID).AI_updateFoundValues(True)
	lOpen = []
	lTaken = []
	for i in geo.startPlots:
		pPlot = map.sPlot(i % iW, i // iW)
		if pPlot.isStartingPlot():
			lTaken.append(i)
			continue
		if pPlot.isWater() or pPlot.isPeak():
			continue
		lOpen.append((i, pPlot.getFoundValue(playerID)))
	if len(lOpen) == 0:
		# cannot happen on a map this script made; leave it to the DLL
		return -1
	lGood = [(i, v) for (i, v) in lOpen if goodStartPlot(map, i % iW, i // iW, lPolar)]
	if len(lGood) == 0 and len(g_dtShelf) > 0:
		# Ice Age map with no fully good plot left: still never shelf and never a small Holocene land area
		g_dtStartFallbacks += 1
		lGood = [(i, v) for (i, v) in lOpen if not i in g_dtShelf and g_dtHoloArea.get(i, 0) >= MIN_START_AREA]
	if len(lGood) > 0 and len(g_dtShelf) > 0:
		# Ice Age map: enough warm land around the capital at T0 (MIN_WARM_RING of the 24 plots of rings 1 and 2),
		# else MIN_WARM_RING_LOW, else the plots with the most (each step down counted as a fallback)
		lRing = [(i, v, g_dtRing.get(i, 0)) for (i, v) in lGood]
		lWarm = [(i, v) for (i, v, c) in lRing if c >= MIN_WARM_RING]
		if len(lWarm) == 0:
			g_dtStartFallbacks += 1
			lWarm = [(i, v) for (i, v, c) in lRing if c >= MIN_WARM_RING_LOW]
		if len(lWarm) == 0:
			g_dtStartFallbacks += 1
			iMost = max([c for (i, v, c) in lRing])
			lWarm = [(i, v) for (i, v, c) in lRing if c == iMost]
		lGood = lWarm
	if len(lGood) == 0:
		lGood = lOpen
	iBestValue = 0
	iBestPlot = -1
	for (i, iValue) in lGood:
		if iValue > iBestValue:
			iBestValue = iValue
			iBestPlot = i
	if iBestPlot >= 0:
		return iBestPlot
	fBest = -1.0
	for (i, iValue) in lGood:
		x = i % iW
		y = i // iW
		fNearest = 4.0 * geo.rx * geo.rx - ((x - geo.cx) * (x - geo.cx) + (y - geo.cy) * (y - geo.cy))
		for j in lTaken:
			f = (x - j % iW) * (x - j % iW) + (y - j // iW) * (y - j // iW)
			if f < fNearest:
				fNearest = f
		if fNearest > fBest:
			fBest = fNearest
			iBestPlot = i
	return iBestPlot

def fixEarthClimate():
	# MGU.placeC2CBonuses sorts the map rows into climate zones and turns Earth's
	# water into its tropical and polar variants by the DLL's latitude, in
	# degrees. Redo both with the latitude the Earth terrain was made with
	# (disc edge = pole), so that the seas match the land next to them whatever
	# latitude scale the installed XML uses.
	geo = getGeometry()
	gc = CyGlobalContext()
	map = gc.getMap()
	iW = geo.W
	lZone = []
	for y in range(geo.H):
		fLat = 90.0 * geo.earthLatitude(y)
		if fLat > 66.5:
			lZone.append(1)
			map.setClimateZone(y, ClimateZoneTypes.CLIMATE_ZONE_POLAR)
		elif fLat < 23.5:
			lZone.append(2)
			map.setClimateZone(y, ClimateZoneTypes.CLIMATE_ZONE_TROPICAL)
		else:
			lZone.append(0)
			map.setClimateZone(y, ClimateZoneTypes.CLIMATE_ZONE_TEMPERATE)
	variant = {}
	for sBase in ("TERRAIN_COAST", "TERRAIN_SEA", "TERRAIN_OCEAN"):
		family = (gc.getInfoTypeForString(sBase), gc.getInfoTypeForString(sBase + "_POLAR"), gc.getInfoTypeForString(sBase + "_TROPICAL"))
		if family[0] >= 0 and family[1] >= 0 and family[2] >= 0:
			for t in family:
				variant[t] = family
	for i in geo.earthPlots + geo.rimPlots:
		y = i // iW
		pPlot = map.sPlot(i % iW, y)
		if not pPlot.isWater() or pPlot.isLake():
			continue
		iTerrain = pPlot.getTerrainType()
		if not iTerrain in variant:
			continue
		iFeature = pPlot.getFeatureType()
		if iFeature >= 0 and gc.getFeatureInfo(iFeature).getType().find("FEATURE_PLATY_") > -1:
			continue	# a natural wonder keeps the water it was placed on
		iWanted = variant[iTerrain][lZone[y]]
		if iWanted != iTerrain:
			pPlot.setTerrainType(iWanted, False, False)


# ------------------------------------------------------------------ revision 4: the Ice Age (Horizons round 13)

g_dtShelf = {}		# plot index -> 1 for every dry shelf plot the glacial pass made (empty on a Holocene map)
g_dtHoloArea = {}	# Earth land plot -> plots in its Holocene land area (8-connected, as CvArea); Ice Age maps only
g_dtRing = {}		# start-zone plot -> warm land plots among its 24 ring 1-2 plots at T0; Ice Age maps only
g_dtStartFallbacks = 0	# findStartingPlot calls on an Ice Age map that found no fully good plot (for the proofs)
g_dtSummary = None	# (changed plots, stored strings) of the last pass, for the proofs

def iceAgeWanted():
	"Option 'World age' = Ice Age (0). A game set up before revision 4 reports -1 here: Holocene."
	map = CyMap()
	if map.getNumCustomMapOptions() < 2:
		return False
	return int(map.getCustomMapOption(1)) == 0

def iceAgePass():
	# The glacial maximum (round 13, decisions 6 / 7 / 10, state T0) laid over the finished Holocene Earth.
	# Every plot the state changes keeps its Holocene value in its plot script data (HzDT1:...), written before
	# the change; plot 0 (a corner of space) keeps the header HzDT1H:... that Contrib\HzDeepTime.py needs to
	# rebuild every later state from those strings alone. Rules: Contrib\HzDeepTimeRules.py (also used in game).
	# Nothing happens - the revision 3 map stands - unless all of these hold: option Ice Age, TERRAIN_HZ_SHELF in
	# the game (batch DT installed), the rules module importable and its result computed without an error.
	global g_dtShelf, g_dtSummary, g_dtHoloArea, g_dtRing
	g_dtShelf = {}
	g_dtHoloArea = {}
	g_dtRing = {}
	g_dtSummary = None
	if not iceAgeWanted():
		return 0
	gc = CyGlobalContext()
	map = gc.getMap()
	lTerrain = []
	for t in range(gc.getNumTerrainInfos()):
		lTerrain.append(gc.getTerrainInfo(t).getType())
	if not "TERRAIN_HZ_SHELF" in lTerrain:
		return 0
	try:
		import HzDeepTimeRules
		R = HzDeepTimeRules
		NiTextOut("Ice Age (Python Sol) ...")
		geo = getGeometry()
		iW = map.getGridWidth()
		n = iW * map.getGridHeight()
		lFeature = []
		for f in range(gc.getNumFeatureInfos()):
			lFeature.append(gc.getFeatureInfo(f).getType())
		featOk = {}
		for f in range(len(lFeature)):
			info = gc.getFeatureInfo(f)
			d = {}
			for t in range(len(lTerrain)):
				if info.isTerrain(t):
					d[t] = 1
			featOk[f] = d
		pt = []
		ter = []
		feat = []
		for i in range(n):
			pPlot = map.sPlotByIndex(i)
			pt.append(int(pPlot.getPlotType()))
			ter.append(int(pPlot.getTerrainType()))
			feat.append(int(pPlot.getFeatureType()))
		zone = [0] * n
		river = [0] * n
		for i in geo.rimPlots:
			zone[i] = 1
		for i in geo.earthPlots:
			zone[i] = 2
			if map.sPlotByIndex(i).isRiverSide():
				river[i] = 1
		grid = {"W": iW, "H": map.getGridHeight(), "wrapX": 0, "wrapY": 0, "pt": pt, "ter": ter, "feat": feat,
			"zone": zone, "river": river}
		iOceanMin = gc.getWorldInfo(map.getWorldSize()).getOceanMinAreaSize()
		(sId, iCold, iSea, iGreen, iColumn) = R.STATES[0]
		ctx = R.prepare(grid, lTerrain, lFeature, featOk, None, iOceanMin)
		S = R.state(ctx, iCold, iSea, iGreen)
		lChanges = R.diff(ctx, {}, S)
		sHeader = R.packHeader(ctx)
		lRows = R.polarRows(ctx, iCold)
	except:
		return 0
	if zone[0] != 0 or len(lChanges) == 0:
		return 0
	ePlot = {0: PlotTypes.PLOT_PEAK, 1: PlotTypes.PLOT_HILLS, 2: PlotTypes.PLOT_LAND, 3: PlotTypes.PLOT_OCEAN}
	lStored = list(S.keys())
	lStored.sort()
	dSaved = {}		# plot -> (variety, bonus, improvement, river id) as the Holocene map had them
	dShelf = {}
	dArea = {}
	dRing = {}
	# All or nothing (code review DT note 11): any exception from here on undoes every change and every string,
	# so the map is the revision 3 Holocene map again.
	try:
		# 0. decision 21: the Holocene land areas (pt is the map before the pass), for the start rule
		lLand = {}
		for i in geo.earthPlots:
			if pt[i] != 3:
				lLand[i] = 1
		for i in geo.earthPlots:
			if not i in lLand or i in dArea:
				continue
			lComp = [i]
			dSeen = {i: 1}
			k = 0
			while k < len(lComp):
				j = lComp[k]
				for dx in (-1, 0, 1):
					for dy in (-1, 0, 1):
						m = j + dy * iW + dx
						if (dx != 0 or dy != 0) and m in lLand and not m in dSeen:
							dSeen[m] = 1
							lComp.append(m)
				k += 1
			for j in lComp:
				dArea[j] = len(lComp)
		# 0b. warm land around every start-zone plot on the T0 map (the capital rule after decision 29)
		dCold = {}
		for t in range(len(lTerrain)):
			if lTerrain[t] in WARM_RING_COLD:
				dCold[t] = 1
		pT = list(pt)
		tT = list(ter)
		for i in lStored:
			pT[i] = S[i][0]
			tT[i] = S[i][1]
		dEarth = {}
		for i in geo.earthPlots:
			dEarth[i] = 1
		for i in geo.startPlots:
			c = 0
			for dy in (-2, -1, 0, 1, 2):
				for dx in (-2, -1, 0, 1, 2):
					j = i + dy * iW + dx
					if (dx != 0 or dy != 0) and j in dEarth and (pT[j] == 1 or pT[j] == 2) and not tT[j] in dCold and R.shelfKey(ctx, j) == 0:
						c += 1
			dRing[i] = c
		# 1. the Holocene value of every plot that changes, before anything changes
		for i in lStored:
			pPlot = map.sPlotByIndex(i)
			dSaved[i] = (pPlot.getFeatureVariety(), pPlot.getBonusType(-1), pPlot.getImprovementType(), pPlot.getRiverID())
			pPlot.setScriptData(R.packPlot(pt[i], ter[i], feat[i], dSaved[i][0], dSaved[i][1], dSaved[i][2],
				R.shelfKey(ctx, i)))
		map.sPlotByIndex(0).setScriptData(sHeader)
		# 2. the changes in the rules' order: terrain and features, then plot types, then water terrains
		for (iPhase, iKey, i, iPt, iTer, iFeat, sKind) in lChanges:
			pPlot = map.sPlotByIndex(i)
			if iPt != pt[i]:
				pPlot.setFeatureType(-1, 0)
				pPlot.setBonusType(-1)
				pPlot.setImprovementType(-1)
				pPlot.setPlotType(ePlot[iPt], False, False)
				pPlot.setTerrainType(iTer, False, False)
				if iFeat >= 0:
					pPlot.setFeatureType(iFeat, 0)
				if iPt != 3 and R.shelfKey(ctx, i) > 0:
					dShelf[i] = 1
				continue
			if iFeat != feat[i] and feat[i] >= 0:
				pPlot.setFeatureType(-1, 0)
			if iTer != ter[i]:
				pPlot.setTerrainType(iTer, False, False)
			if iFeat != feat[i] and iFeat >= 0:
				pPlot.setFeatureType(iFeat, 0)
		# 3. the rows of the glacial polar seas
		for y in lRows:
			map.setClimateZone(y, ClimateZoneTypes.CLIMATE_ZONE_POLAR)
		map.recalculateAreas()
	except:
		iceAgeUndo(map, geo, lStored, dSaved, pt, ter, feat, ePlot, lRows)
		return 0
	g_dtShelf = dShelf
	g_dtHoloArea = dArea
	g_dtRing = dRing
	g_dtSummary = (len(lChanges), len(lStored))
	return len(lChanges)

def iceAgeUndo(map, geo, lStored, dSaved, pt, ter, feat, ePlot, lRows):
	"Puts every plot the Ice Age pass may have touched back to its Holocene value and removes every HzDT1 string."
	try:
		for i in lStored:
			pPlot = map.sPlotByIndex(i)
			if i in dSaved:
				(iVariety, iBonus, iImprovement, iRiverID) = dSaved[i]
			else:	# the pass failed before it reached this plot: it is unchanged
				(iVariety, iBonus, iImprovement, iRiverID) = (pPlot.getFeatureVariety(), pPlot.getBonusType(-1),
					pPlot.getImprovementType(), pPlot.getRiverID())
			if int(pPlot.getPlotType()) != pt[i]:
				pPlot.setFeatureType(-1, 0)
				pPlot.setPlotType(ePlot[pt[i]], False, False)
			if pPlot.getTerrainType() != ter[i]:
				pPlot.setTerrainType(ter[i], False, False)
			if pPlot.getFeatureType() != feat[i] or (feat[i] >= 0 and pPlot.getFeatureVariety() != iVariety):
				pPlot.setFeatureType(-1, 0)
				if feat[i] >= 0:
					pPlot.setFeatureType(feat[i], iVariety)
			if pPlot.getBonusType(-1) != iBonus:
				pPlot.setBonusType(iBonus)
			if pPlot.getImprovementType() != iImprovement:
				pPlot.setImprovementType(iImprovement)
			if pPlot.getRiverID() != iRiverID:
				pPlot.setRiverID(iRiverID)	# a plot made water loses its river id (a pluvial lake plot)
			if pPlot.getScriptData() != "":
				pPlot.setScriptData("")
		if map.sPlotByIndex(0).getScriptData() != "":
			map.sPlotByIndex(0).setScriptData("")
		for y in lRows:	# fixEarthClimate's rule for the row
			fLat = 90.0 * geo.earthLatitude(y)
			if fLat > 66.5:
				map.setClimateZone(y, ClimateZoneTypes.CLIMATE_ZONE_POLAR)
			elif fLat < 23.5:
				map.setClimateZone(y, ClimateZoneTypes.CLIMATE_ZONE_TROPICAL)
			else:
				map.setClimateZone(y, ClimateZoneTypes.CLIMATE_ZONE_TEMPERATE)
		map.recalculateAreas()
		sys.stdout.write("C2C_Sol: the Ice Age pass failed and was undone - this is the Holocene map\n")
	except:
		sys.stdout.write("C2C_Sol: the Ice Age pass failed and could NOT be undone completely\n")

def afterGeneration():
	# Revision 3: the Horizons Earth natural wonders (Contrib\HzAtlas.py) are placed after fixEarthClimate, on the
	# final water terrains (inside placeC2CBonuses all of Earth's water is still tropical). Without HzAtlas, or if it
	# fails, this is revision 2 exactly.
	try:
		import HzAtlas
		HzAtlas.deferEarthWonders()
	except:
		pass
	MGU.placeC2CBonuses()
	fixEarthClimate()
	try:
		import HzAtlas
		HzAtlas.placeDeferredEarth()
	except:
		pass
	iceAgePass()		# revision 4: only with the option Ice Age and batch DT installed
