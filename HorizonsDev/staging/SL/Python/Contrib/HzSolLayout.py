## HzSolLayout.py - Horizons patch 16.1 "Sun Room" (r16-census, 2026-12-08): the ONE layout rule of the Sun room.
##
## Shared by PrivateMaps\C2C_Sol.py revision 5 (new games with the map option "Sun room") and Contrib\HzGrow.py (the
## one-time painting pass in a game whose map the engine rebuilt19 grew east by 24 columns). Design:
## HorizonsDev\content\r16\grow\LAYOUT_SUNROOM.md and decision 28 of DECISIONS_R16.md; contract INTERFACE_GROW.md
## section 3; build paper grow\layout\LAYOUT_BUILD.md.
##
## Part 1 is a VERBATIM copy of C2C_Sol.py revision 4's layout block (the lines from "# ---... layout" to the line
## before "g_geometry = {}": constants, roundToInt, ringRadii, SolGeometry), made by grow\layout\make_layout.py; the
## tests prove it equal to the installed script's text and results. Part 2 is the Sun room (a port of the designer's
## grow\_work\sunroom.py).
##
## Pure Python: imports only math, never a game module. Written in the common subset of Python 2.4 (the game's
## interpreter) and Python 3 (the offline tests): no "/" between two integers, no conditional expressions, no "with".
## DO NOT EDIT part 1 by hand: re-run make_layout.py.

from math import sqrt, cos, sin, pi, floor, hypot

# ================================================================== part 1: C2C_Sol.py revision 4, verbatim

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


# ================================================================== part 2: the Sun room (grow\LAYOUT_SUNROOM.md, decision 28)
#
# The layout square N x N of revision 4 stays as it is (Earth, orbit, cislunar space, the near-Earth band, Mars, the
# Moon, the giants and their moons). k columns are added on the EAST. The Sun, Mercury and Venus stand in the east
# room, each inside a "bubble" of inner-system space; the belt and the bands beyond it are laid by
#     D(p) = min( dEarth(p) / rx ,  R_BELT + (|p - C_b| - B_b) / rx   for every bubble b )
# with the script's own thresholds. A plot of the square at or inside the near-Earth band keeps its kind.
# A port of grow\_work\sunroom.py (the designer's runnable rule); every name and number is the designer's.

VERSION = 1
GROW = (164, 24)		# the one grown map: a 164 x 164 square (Giant) and 24 new columns (engine rebuilt19)
PLOTS_PER_CELL = 4		# CIV4TerrainSettings.xml iPlotsPerCellX
ROOM_CELLS = {0: 5, 1: 5, 2: 5, 3: 5, 4: 5, 5: 6, 6: 6, 7: 6}	# world size -> cells added east (5 up to Large, 6 from Huge)
RING_DEPTH = 2			# HzSunwardData.RING_DEPTH: a place lies within this many plots of the Sun
CLEAN_DEPTH = 3			# ring depth kept free of everything
SUN_BUBBLE = 6.5		# inner-system space beyond the Sun's rim (rings 1-4 and a little more)
BODY_BUBBLE = 5.0		# ... beyond Mercury's and Venus' rim
OLD3 = ("SUN", "MERCURY", "VENUS")
SUN_SHARE = 0.165		# Sun radius = floor(SUN_SHARE x rx) + 0.5 plots (rx = half the layout square)
SUN_DROP = 0.14			# the Sun's centre lies this share of rx south of Earth's equator row
EAST_FREE = 2			# free columns between ring 3 and the east edge
MERCURY_SHARE = 0.052	# Mercury's radius (revision 4: 0.0381) ...
MERCURY_MIN = 1.6		# ... at least this many plots
MERCURY_STEP = 8		# rows between the Sun's and Mercury's rims: ring 3, four free rows, one more
VENUS_ANGLE = 337.0		# Venus keeps the script's own rule for an inner planet, at this bearing (revision 4: 250)
VENUS_SHARE = 0.0550
VENUS_MIN = 1.8
KIND_NAMES = {0: "EARTH", 1: "RIM", 2: "ORBIT", 3: "CIS", 4: "INNER", 5: "NEA", 6: "BELT", 7: "OUTER", 8: "TNO",
	9: "OORT", 10: "BODY"}


def roomColumns(eWorldSize):
	"plots added on the east by the option 'Sun room' for a world size (an unknown size counts as Gigantic)"
	try:
		e = int(eWorldSize)
	except:
		e = 7
	return PLOTS_PER_CELL * ROOM_CELLS.get(e, 6)


def discAt(cx, cy, r):
	"(x, y) of every point with whole coordinates within r of (cx, cy), on the grid or not (sunroom's disc order)"
	R = int(floor(r))
	out = []
	for dx in range(-R, R + 1):
		for dy in range(-R, R + 1):
			if dx * dx + dy * dy <= r * r:
				out.append((cx + dx, cy + dy))
	return out


def ringsOf(lPlots, iDepth):
	"{d: {(x, y): 1}} - the points at Chebyshev distance d (1..iDepth) of the point set lPlots"
	res = {}
	prev = {}
	for p in lPlots:
		prev[p] = 1
	for d in range(1, iDepth + 1):
		cur = {}
		for p in prev.keys():
			cur[p] = 1
		for (x, y) in prev.keys():
			for dx in (-1, 0, 1):
				for dy in (-1, 0, 1):
					cur[(x + dx, y + dy)] = 1
		ring = {}
		for p in cur.keys():
			if not p in prev:
				ring[p] = 1
		res[d] = ring
		prev = cur
	return res


def gapOf(a, b):
	"free plots between the nearest points of two point lists (Chebyshev distance - 1)"
	best = 999
	for (ax, ay) in a:
		for (bx, by) in b:
			d = max(abs(ax - bx), abs(ay - by))
			if d < best:
				best = d
	return best - 1


def place(N, k, opt):
	"((sx, sy, rS), (mx, my, rM), (vx, vy, rV)): the Sun, Mercury and Venus (centre, radius in plots) by rule"
	g = SolGeometry(N, N, opt)
	rx = g.rx
	W = N + k
	rS = floor(SUN_SHARE * rx) + 0.5
	sx = W - 1 - EAST_FREE - CLEAN_DEPTH - int(floor(rS))
	sy = roundToInt(g.cy - SUN_DROP * rx)
	rM = max(MERCURY_SHARE * rx, MERCURY_MIN)
	mx = sx - 1
	my = sy - int(floor(rS)) - int(floor(rM)) - MERCURY_STEP
	# Venus: SolGeometry's rule for an inner body ("the Sun and the inner planets ride in the middle ...")
	(rEarth, rOrbit, rCis, fSun, fMoon, fEdge) = ringRadii(N, N, opt)
	fInner = rCis + BODY_PAD_PLOTS / rx
	r = max(VENUS_SHARE, VENUS_MIN / rx)
	a = VENUS_ANGLE * pi / 180.0
	c = max(abs(cos(a)), abs(sin(a)))
	rFit = (fEdge - fInner * c) / (1.0 + c)
	if r > rFit:
		r = rFit
	fNear = fInner + r
	fFar = min((fEdge - r) / c, R_BELT - r)
	if fFar < fNear:
		fFar = fNear
	fd = (fNear + fFar) / 2.0
	# ... and never touching the near-Earth asteroid band: outward by a quarter plot until one plot is free
	fNea = rCis + NEA_PLOTS / rx
	for iStep in range(24):
		vx = roundToInt(g.cx + cos(a) * fd * rx)
		vy = roundToInt(g.cy + sin(a) * fd * rx)
		bClear = True
		for (px, py) in discAt(vx, vy, r * rx):
			for ddx in (-1, 0, 1):
				for ddy in (-1, 0, 1):
					if hypot(px + ddx - g.cx, py + ddy - g.cy) / rx <= fNea:
						bClear = False
		if bClear:
			break
		fd += 0.25 / rx
	return ((sx, sy, rS), (mx, my, rM), (vx, vy, r * rx))


class Room:
	"Every plot of a map with the Sun room: the square of revision 4 (N x N) and k columns east of it."

	def __init__(self, N, k, opt):
		self.N = N
		self.k = k
		self.W = N + k
		self.H = N
		self.opt = opt
		g = SolGeometry(N, N, opt)
		self.g = g
		self.rx = g.rx
		(self.sun, self.mercury, self.venus) = place(N, k, opt)
		self.new = {"SUN": self.sun, "MERCURY": self.mercury, "VENUS": self.venus}
		self.bub = [(self.sun[0], self.sun[1], self.sun[2] + SUN_BUBBLE),
			(self.mercury[0], self.mercury[1], self.mercury[2] + BODY_BUBBLE),
			(self.venus[0], self.venus[1], self.venus[2] + BODY_BUBBLE)]
		self.fNea = g.rCis + NEA_PLOTS / g.rx
		self.oldKind = g.kind		# square indices y * N + x
		self.oldBody = {}			# square index -> body name, as revision 4 assigns the plots
		for b in g.bodyPlots.keys():
			for i in g.bodyPlots[b]:
				self.oldBody[i] = b
		# halos of the giants (the script's rule): space there is outer-system terrain
		self.halo = {}
		for (sName, bRing, lMoons, lSmall, a) in g.giants:
			lHalo = [(sName, HALO_PLOTS)]
			for m in lMoons:
				lHalo.append((m, MOON_HALO_PLOTS))
			for (sBody, fExtra) in lHalo:
				j = g.bodyIndex[sBody]
				for i in g.discPlots(g.bodyX[j], g.bodyY[j], g.bodyR[j] + fExtra):
					self.halo[(i % N, i // N)] = 1
		# the bodies: the three new discs first, the square's other bodies over them (sunroom's order)
		self.bodyXY = {}			# (x, y) -> body name; may hold points off the map (fits() reports them)
		for name in OLD3:
			(x0, y0, r) = self.new[name]
			for p in discAt(int(x0), int(y0), r):
				self.bodyXY[p] = name
		for i in self.oldBody.keys():
			b = self.oldBody[i]
			if not b in OLD3:
				self.bodyXY[(i % N, i // N)] = b
		W = self.W
		self.body = {}				# map index -> body name (on the map only)
		for (x, y) in self.bodyXY.keys():
			if 0 <= x < W and 0 <= y < self.H:
				self.body[y * W + x] = self.bodyXY[(x, y)]
		self.kind = [K_INNER] * (W * self.H)
		for y in range(self.H):
			for x in range(W):
				self.kind[y * W + x] = self._kind(x, y)
		self._rings = None

	def dE(self, x, y):
		return hypot(x - self.g.cx, y - self.g.cy) / self.rx

	def D(self, x, y):
		d = self.dE(x, y)
		for (bx, by, B) in self.bub:
			f = R_BELT + (hypot(x - bx, y - by) - B) / self.rx
			if f < d:
				d = f
		return d

	def _kind(self, x, y):
		if (x, y) in self.bodyXY:
			return K_BODY
		d = self.dE(x, y)
		if x < self.N:
			k = self.oldKind[y * self.N + x]
			if k <= K_CIS or k == K_NEA:
				return k
		elif d <= self.fNea:
			return K_NEA
		D = self.D(x, y)
		if D <= R_BELT:
			k = K_INNER
		elif D <= R_OUTER:
			k = K_BELT
		elif D <= R_TNO:
			k = K_OUTER
		elif D <= R_OORT:
			k = K_TNO
		else:
			k = K_OORT
		if (x, y) in self.halo and k >= K_INNER:
			k = K_OUTER
		return k

	def kindAt(self, x, y):
		return self.kind[y * self.W + x]

	def onMap(self, x, y):
		return 0 <= x < self.W and 0 <= y < self.H

	def bodyPoints(self, sName):
		"(x, y) of a body, on the map or not, sorted"
		out = []
		for p in self.bodyXY.keys():
			if self.bodyXY[p] == sName:
				out.append(p)
		out.sort()
		return out

	def sunPoints(self):
		return self.bodyPoints("SUN")

	def rings(self):
		"{map index: Chebyshev depth 1..CLEAN_DEPTH} around the new Sun (on the map only)"
		if self._rings is None:
			rr = ringsOf(self.sunPoints(), CLEAN_DEPTH)
			out = {}
			for d in range(1, CLEAN_DEPTH + 1):
				for (x, y) in rr[d].keys():
					if self.onMap(x, y):
						out[y * self.W + x] = d
			self._rings = out
		return self._rings

	def stripPlots(self):
		"map indices of the new columns (x >= N), row by row"
		out = []
		for y in range(self.H):
			for x in range(self.N, self.W):
				out.append(y * self.W + x)
		return out

	def changedOldDetail(self):
		"{(x, y): (old, new)} for the old plots (x < N) whose kind or body changes; 'BODY:SUN' style names"
		out = {}
		N = self.N
		for y in range(N):
			for x in range(N):
				ko = self.oldKind[y * N + x]
				bo = self.oldBody.get(y * N + x, "")
				kn = self.kind[y * self.W + x]
				bn = self.bodyXY.get((x, y), "")
				if ko != kn or bo != bn:
					so = KIND_NAMES[ko]
					if bo:
						so = so + ":" + bo
					sn = KIND_NAMES[kn]
					if bn:
						sn = sn + ":" + bn
					out[(x, y)] = (so, sn)
		return out

	def changedOld(self):
		"sorted [(x, y)] of the old plots whose kind or body changes"
		l = list(self.changedOldDetail().keys())
		l.sort()
		return l

	def moves(self):
		"{'MERCURY': (dx, dy), 'VENUS': (dx, dy)}: the translation that carries an old disc's centre to the new one's"
		out = {}
		for name in ("MERCURY", "VENUS"):
			j = self.g.bodyIndex[name]
			out[name] = (int(self.new[name][0]) - int(self.g.bodyX[j]), int(self.new[name][1]) - int(self.g.bodyY[j]))
		return out

	def paintPlan(self):
		"""[(map index, role, kind, body, source map index or -1)] in the order the painting pass writes:
		venus / venus_rim, mercury / mercury_rim (the copies, read before anything is cleared), band (the new columns
		and the old plots whose kind changes), old_disc (old Venus, old Mercury -> plain inner space), sun (the new
		Sun), old_sun (the old Sun -> plain inner space), clean (unchanged plots inside rings 1-3: feature and bonus
		only). Roles of body plots name the body; source = the old plot copied by translation."""
		W = self.W
		N = self.N
		mv = self.moves()
		changed = self.changedOldDetail()
		targets = {}
		for (x, y) in changed.keys():
			targets[y * W + x] = 1
		for i in self.stripPlots():
			targets[i] = 1
		lists = {"VENUS": [], "MERCURY": [], "band": [], "old_disc": [], "sun": [], "old_sun": [], "clean": []}
		keys = list(targets.keys())
		keys.sort()
		for i in keys:
			x = i % W
			y = i // W
			b = self.body.get(i, "")
			k = self.kind[i]
			if b == "SUN":
				lists["sun"].append((i, "sun", k, b, -1))
			elif b == "MERCURY" or b == "VENUS":
				(dx, dy) = mv[b]
				sx = x - dx
				sy = y - dy
				src = -1
				if 0 <= sx < N and 0 <= sy < N and self.oldBody.get(sy * N + sx, "") == b:
					src = sy * W + sx
				if src >= 0:
					lists[b].append((i, b.lower(), k, b, src))
				else:
					lists[b].append((i, b.lower() + "_rim", k, b, -1))
			elif b:
				# a body of the square cannot change; listed for completeness (never on any size, see the tests)
				lists["band"].append((i, "band", k, b, -1))
			else:
				ob = ""
				if x < N:
					ob = self.oldBody.get(y * N + x, "")
				if ob == "SUN":
					lists["old_sun"].append((i, "old_sun", k, "", -1))
				elif ob == "MERCURY" or ob == "VENUS":
					lists["old_disc"].append((i, "old_disc", k, "", -1))
				else:
					lists["band"].append((i, "band", k, "", -1))
		# old Venus before old Mercury among the old discs (the order the copies were made in)
		lOld = []
		for (i, role, k, b, s) in lists["old_disc"]:
			x = i % W
			y = i // W
			iOrder = 1
			if self.oldBody.get(y * N + x, "") == "VENUS":
				iOrder = 0
			lOld.append((iOrder, i, (i, role, k, b, s)))
		lOld.sort()
		lists["old_disc"] = [t[2] for t in lOld]
		rings = self.rings()
		lRing = list(rings.keys())
		lRing.sort()
		for i in lRing:
			if not i in targets:
				lists["clean"].append((i, "clean", self.kind[i], self.body.get(i, ""), -1))
		out = []
		for name in ("VENUS", "MERCURY", "band", "old_disc", "sun", "old_sun", "clean"):
			out.extend(lists[name])
		return out

	# ------------------------------------------------------------------ measures (offline checks; sunroom.measure)
	def measure(self):
		sun = self.sunPoints()
		rr = ringsOf(sun, CLEAN_DEPTH + 2)
		out = {"sun_plots": len(sun)}
		for d in (1, 2, 3):
			out["d%d" % d] = len(rr[d])
		bad = []
		for d in (1, 2, 3):
			l = list(rr[d].keys())
			l.sort()
			for p in l:
				if not self.onMap(p[0], p[1]):
					bad.append((d, p, "off the map"))
				elif self.kindAt(p[0], p[1]) != K_INNER:
					bad.append((d, p, KIND_NAMES[self.kindAt(p[0], p[1])] + " " + self.bodyXY.get(p, "")))
		out["bad"] = bad
		n = 0
		for d in (1, 2):
			for p in rr[d].keys():
				if self.onMap(p[0], p[1]) and self.kindAt(p[0], p[1]) == K_INNER:
					n += 1
		out["places"] = n
		zone = {}
		for p in sun:
			zone[p] = 1
		for d in (1, 2, 3):
			for p in rr[d].keys():
				zone[p] = 1
		out["east_free"] = self.W - 1 - max([p[0] for p in zone.keys()])
		out["south_free"] = min([p[1] for p in zone.keys()])
		sx = self.sun[0]
		sy = self.sun[1]
		for b in ("MERCURY", "VENUS", "MARS", "MOON", "SATURN", "NEPTUNE", "ENCELADUS", "TITAN", "TRITON"):
			out["gap_" + b] = gapOf(sun, self.bodyPoints(b))
		near = []
		belt = []
		for y in range(self.H):
			for x in range(self.W):
				k = self.kind[y * self.W + x]
				if k == K_CIS or k == K_NEA:
					near.append((x, y))
				elif k == K_BELT:
					belt.append((x, y))
		cand = [p for p in near if abs(p[0] - sx) < 40 and abs(p[1] - sy) < 40]
		out["gap_NEA"] = gapOf(sun, cand)
		out["gap_belt"] = gapOf(sun, [p for p in belt if abs(p[0] - sx) < 40 and abs(p[1] - sy) < 40])
		for b in ("MERCURY", "VENUS"):
			pl = self.bodyPoints(b)
			lb = b.lower()
			out[lb + "_plots"] = len(pl)
			out[lb + "_offmap"] = len([p for p in pl if not self.onMap(p[0], p[1])])
			others = []
			for p in self.bodyXY.keys():
				n = self.bodyXY[p]
				if n != b and n != "SUN" and abs(p[0] - pl[0][0]) < 30 and abs(p[1] - pl[0][1]) < 30:
					others.append(p)
			if not others:
				others = [(999, 999)]
			out[lb + "_gap_bodies"] = gapOf(pl, others)
			l = [p for p in near if abs(p[0] - pl[0][0]) < 30 and abs(p[1] - pl[0][1]) < 30]
			if not l:
				l = [(999, 999)]
			out[lb + "_gap_NEA"] = gapOf(pl, l)
			l = [p for p in belt if abs(p[0] - pl[0][0]) < 30 and abs(p[1] - pl[0][1]) < 30]
			if not l:
				l = [(999, 999)]
			out[lb + "_gap_belt"] = gapOf(pl, l)
		return out


def fits(room):
	"(measures, [reasons]) - an empty list: the room passes the design's checks (sunroom.fits)"
	M = room.measure()
	why = []
	if M["bad"]:
		why.append("ring: %d plots not clean (%s)" % (len(M["bad"]), M["bad"][0][2]))
	for (b, need) in (("MARS", 4), ("VENUS", 4), ("MERCURY", 4), ("NEA", 4), ("SATURN", 6), ("ENCELADUS", 4), ("TITAN", 4)):
		if M["gap_" + b] < need:
			why.append("%s gap %d" % (b, M["gap_" + b]))
	for b in ("mercury", "venus"):
		if M[b + "_offmap"]:
			why.append(b + " off the map")
		if M[b + "_gap_NEA"] < 1:
			why.append(b + " touches NEA")
		if M[b + "_gap_bodies"] < 3:
			why.append(b + " near a body (%d)" % M[b + "_gap_bodies"])
	return (M, why)


class RoomGeometry:
	"""What C2C_Sol.py's SolGeometry offers, for a map with the Sun room: W = N + k, H = N, and every plot list in MAP
	indices (y * W + x). Distances, radii and latitudes stay those of the square (rx = N / 2)."""

	def __init__(self, N, k, opt):
		room = Room(N, k, opt)
		g = room.g
		self.room = room
		self.W = room.W
		self.H = room.H
		W = self.W
		self.cx = g.cx
		self.cy = g.cy
		self.rx = g.rx
		self.ry = g.ry
		self.rEarth = g.rEarth
		self.rOrbit = g.rOrbit
		self.rCis = g.rCis
		self.rLand = g.rLand
		self.rStart = g.rStart

		def conv(i):
			return (i // N) * W + (i % N)

		# the bodies in the square's order; the Sun, Mercury and Venus at their new places
		self.bodyName = []
		self.bodyX = []
		self.bodyY = []
		self.bodyR = []
		self.bodyIndex = {}
		self.bodyPlots = {}
		lByName = {}
		for i in room.body.keys():
			b = room.body[i]
			if not b in lByName:
				lByName[b] = []
			lByName[b].append(i)
		for j in range(len(g.bodyName)):
			sName = g.bodyName[j]
			self.bodyIndex[sName] = j
			self.bodyName.append(sName)
			if sName in OLD3:
				(x0, y0, r) = room.new[sName]
				self.bodyX.append(float(x0))
				self.bodyY.append(float(y0))
				self.bodyR.append(r)
			else:
				self.bodyX.append(g.bodyX[j])
				self.bodyY.append(g.bodyY[j])
				self.bodyR.append(g.bodyR[j])
			l = lByName.get(sName, [])
			l.sort()
			self.bodyPlots[sName] = l
		self.giants = g.giants
		self.ringPlots = {}
		self.smallMoonPlots = {}
		for (sName, bRing, lMoons, lSmall, a) in g.giants:
			self.ringPlots[sName] = [conv(i) for i in g.ringPlots[sName]]
			self.smallMoonPlots[sName] = [conv(i) for i in g.smallMoonPlots[sName]]
		self.methanePlots = [conv(i) for i in g.methanePlots]
		self.marsIce = {}
		for i in g.marsIce.keys():
			self.marsIce[conv(i)] = 1
		self.kind = room.kind
		self.startPlots = [conv(i) for i in g.startPlots]
		self.earthPlots = []
		self.rimPlots = []
		self.kindPlots = {K_NEA: [], K_BELT: [], K_OUTER: [], K_TNO: [], K_OORT: []}
		for i in range(W * self.H):
			k = self.kind[i]
			if k == K_EARTH:
				self.earthPlots.append(i)
			elif k == K_RIM:
				self.rimPlots.append(i)
			elif k in self.kindPlots:
				self.kindPlots[k].append(i)

	def dist(self, x, y):
		"distance from the centre of Earth as a share of half the square"
		dx = (x - self.cx) / self.rx
		dy = (y - self.cy) / self.ry
		return sqrt(dx * dx + dy * dy)

	def discPoints(self, iX, iY, fRadius):
		return discAt(iX, iY, fRadius)

	def plotGap(self, lA, lB, iEnough):
		iBest = iEnough
		for (ax, ay) in lA:
			for (bx, by) in lB:
				d = max(abs(ax - bx), abs(ay - by))
				if d < iBest:
					iBest = d
		return iBest

	def discPlots(self, fX, fY, fRadius):
		"map indices of the plots within fRadius of (fX, fY)"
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

	def earthLatitude(self, iY):
		lat = abs(iY - self.cy) / (self.rEarth * self.ry)
		if lat > 1.0:
			lat = 1.0
		return lat

	def corner(self, i):
		"0..3: which quarter of the map plot i lies in (seen from Earth's centre)"
		c = 0
		if (i % self.W) > self.cx:
			c += 1
		if (i // self.W) > self.cy:
			c += 2
		return c
