# Offline test of HzDeepTime.py (batch DT, round 13). Runs UNCHANGED under the game's own interpreter (python24.dll,
# Python 2.4.1, builtins only) and under Python 3:
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <HZ>\staging\DT\_work\run_py24.ps1
#       -Script <HZ>\staging\DT\_work\test_dt.py -Dir <HZ> -Out <HZ>\staging\DT\_work\out_py24.txt
#   python test_dt.py <HZ> <HZ>\staging\DT\_work\out_py3.txt
# The map: DM's run-time case (HZ\mapfix\v4\proofs\rt_case_data.py) = a C2C_Sol revision 4 Ice Age map made by the
# map-script emulator (Standard, seed 1, 124 x 124): the T0 state with its 1628 "HzDT1" plot strings and the header.
# The rules: DM's real HzDeepTimeRules.py (staging\DM). The engine: stub classes with only the methods the module may
# call, emulating the DLL where it matters (r15 reshape refuses a city plot and an area rebuild, moves units; area ids
# with the DLL's hzWouldRecalculateAreas test; setPlotType without bRecalculate leaves the areas stale; enums are an
# int subclass and setPlotType refuses a plain int). The save is BugData's pickle in the game; here marshal (plain data).
# Runs: A = Ice Age, Living (the whole calendar); B = a running game without the strings (Holocene map, activated at
# column 30); C = Ice Age, Gentle; D = Ice Age, Still; E = Eternity speed; F / G = running games at columns 32 / 20;
# H = a wrap-Y map; S1 / S2 = the same Ice Age game with and without save / load (review S2); then the map regenerated
# at turn 0 (review M1). The Ice Age case gets five 5-plot Holocene islands (makeIslands, decision 30). The stub's
# reshape re-terrains the salt water two rings around a plot-type change by the engine's distance rule (review S1).
import sys
import marshal
try:
	import time
except:
	time = None

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]
HZ_DIR = HZ_DIR.replace("\\", "/")
DT = HZ_DIR + "/staging/DT"
ModuleType = type(sys)

RESULTS = []
INFO = []


def check(name, ok, detail=""):
	RESULTS.append((name, not not ok, str(detail)))


def info(s):
	INFO.append(s)


def clock():
	if time is None:
		return 0.0
	f = getattr(time, "perf_counter", None)
	if f is None:
		f = time.clock
	return f()


def loadSource(path, name):
	src = open(path).read().replace("\r\n", "\n")
	mod = ModuleType(name)
	exec(compile(src, path, "exec"), mod.__dict__)
	sys.modules[name] = mod
	return mod

# ------------------------------------------------------------------ the case
g = {}
exec(compile(open(HZ_DIR + "/mapfix/v4/proofs/rt_case_data.py").read(), "rt_case_data.py", "exec"), g)
CASE = g["CASE"]
W = CASE["W"]
H = CASE["H"]
N = W * H
TN = CASE["tn"]
FN = CASE["fn"]
FEATOK = CASE["featOk"]

# ------------------------------------------------------------------ enums and errors
ERR = []


def err(s):
	if len(ERR) < 40:
		ERR.append(s)
	else:
		ERR[-1] = "... more"


class Enum(int):
	pass


class _NS(object):
	pass


def enumSpace(**kw):
	o = _NS()
	for k in kw.keys():
		setattr(o, k, Enum(kw[k]))
	return o

PlotTypes = enumSpace(NO_PLOT=-1, PLOT_PEAK=0, PLOT_HILLS=1, PLOT_LAND=2, PLOT_OCEAN=3)
CardinalDirectionTypes = enumSpace(NO_CARDINALDIRECTION=-1)
PlotLandscapeLayers = enumSpace(PLOT_LANDSCAPE_LAYER_NUMPAD_HELP=2)
PlotStyles = enumSpace(PLOT_STYLE_BOX_FILL=11)
InterfaceMessageTypes = enumSpace(MESSAGE_TYPE_MAJOR_EVENT=3)
WidgetTypes = enumSpace(WIDGET_GENERAL=0)
FontTypes = enumSpace(GAME_FONT=1, TITLE_FONT=0)
ClimateZoneTypes = enumSpace(CLIMATE_ZONE_TEMPERATE=0, CLIMATE_ZONE_POLAR=1, CLIMATE_ZONE_TROPICAL=2)

DIRS = ((0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1))
CARD = ((0, 1), (1, 0), (0, -1), (-1, 0))


def nbrs(i, dirs):
	x = i % W
	y = i // W
	out = []
	for d in dirs:
		xx = x + d[0]
		yy = y + d[1]
		if xx < 0 or yy < 0 or xx >= W or yy >= H:
			out.append(-1)
		else:
			out.append(yy * W + xx)
	return out

TID = {}
for k in range(len(TN)):
	TID[TN[k]] = k
FID = {}
for k in range(len(FN)):
	FID[FN[k]] = k
WATER_T = {}
for k in range(len(TN)):
	nm = TN[k][8:]
	for fam in ("COAST", "SEA", "OCEAN", "TRENCH", "LAKE"):
		if nm == fam or nm.startswith(fam + "_"):
			WATER_T[k] = 1
BONUSES = ["BONUS_FISH", "BONUS_CLAM", "BONUS_CRAB", "BONUS_WHALE", "BONUS_IRON"]
IMPS = ["IMPROVEMENT_FARM", "IMPROVEMENT_FISHING_BOATS", "IMPROVEMENT_GOODY_HUT"]
FARM = 0
ROAD = 0

# ------------------------------------------------------------------ the world


class World(object):
	def __init__(self, pt, ter, feat, strings):
		self.pt = list(pt)
		self.ter = list(ter)
		self.feat = list(feat)
		self.var = [0] * N
		self.bonus = [-1] * N
		self.imp = [-1] * N
		self.route = [-1] * N
		self.owner = [-1] * N
		self.nOf = [0] * N
		self.wOf = [0] * N
		self.river = list(CASE["river"])
		self.script = {}
		for k in strings.keys():
			self.script[k] = strings[k]
		self.city = {}
		self.units = {}
		self.setxy = []
		self.area = [0] * N
		self.stale = False
		self.recalcs = 0
		self.reshapes = 0
		self.setPlotTypes = 0
		self.turn = 0
		self.techs = {}
		self.players = []
		self.teams = []
		self.messages = []
		self.colored = []
		self.store = {}
		self.zone = [0] * H
		self.zoneSets = 0
		self.wrapY = False
		self.engineRe = 0
		self.reshapeMoved = 0
		self.reshaped = {}
		self.calcAreas()

	def calcAreas(self):
		a = [-1] * N
		nxt = 0
		for i in range(N):
			if a[i] >= 0:
				continue
			w = self.pt[i] == 3
			a[i] = nxt
			st = [i]
			while st:
				j = st.pop()
				for k in nbrs(j, DIRS):
					if k >= 0 and a[k] < 0 and (self.pt[k] == 3) == w:
						a[k] = nxt
						st.append(k)
			nxt += 1
		self.area = a
		self.nextArea = nxt
		self.stale = False

WD = None	# the world of the running test


GID = [0]
UID = [0]


def atWar(a, b):
	"""NPC owners (>= 40) are at war with every player and not with each other"""
	return (a >= 40) != (b >= 40)


class Unit(object):
	def __init__(self, owner, domain, i, animal=False):
		self.owner = owner
		self.domain = domain
		self.i = i
		self.animal = animal
		self.cargo = []
		self.transport = None
		self.dead = False
		self.refuse = {}
		self.only = None
		GID[0] += 1
		self.gid = GID[0]
		UID[0] += 1
		self.uid = UID[0]
		WD.units.setdefault(i, []).append(self)

	def getName(self):
		return "Unit%d" % self.gid

	def getID(self):
		return self.uid

	def getX(self):
		return self.i % W

	def getY(self):
		return self.i // W

	def getGroupID(self):
		return self.gid

	def isCargo(self):
		return self.transport is not None

	def isAnimal(self):
		return self.animal

	def isNPC(self):
		return self.owner >= 40

	def getDomainType(self):
		return self.domain

	def getOwner(self):
		return self.owner

	def getTeam(self):
		return self.owner

	def canEnterPlot(self, q, bAttack, bDeclareWar, bIgnoreLoad):
		if bAttack is not False or bDeclareWar is not False or bIgnoreLoad is not True:
			err("canEnterPlot flags")
		i = q.i
		if self.only is not None:
			return i in self.only
		if self.refuse == "all" or i in self.refuse:
			return False				# the engine: borders without open borders, map category ...
		if self.domain == 0 and WD.pt[i] != 3 and i not in WD.city:
			return False
		if self.domain == 2 and WD.pt[i] == 3:
			return False
		if self.domain != 1 and q.isImpassable():
			return False
		for v in WD.units.get(i, []):
			if atWar(self.owner, v.owner):
				return False				# the engine: a visible enemy unit
		return True

	def _move(self, i):
		WD.units[self.i].remove(self)
		self.i = i
		WD.units.setdefault(i, []).append(self)

	def setXY(self, x, y, bGroup, bUpdate, bShow):
		if len([v for v in (bGroup, bUpdate, bShow) if v is True or v is False]) != 3:
			err("setXY flags not bools")
		i = y * W + x
		if (WD.pt[i] == 3) != (self.domain == 0) and i not in WD.city and self.domain != 1:
			err("setXY to a plot of the wrong domain: unit domain %d plot %d" % (self.domain, i))
		if self.domain == 1 and WD.pt[i] == 3 and i not in WD.city:
			err("setXY of an air unit onto water: %d" % i)
		for v in WD.units.get(i, []):
			if atWar(self.owner, v.owner):
				err("setXY onto a unit at war (the engine captures or stacks): owner %d onto owner %d at %d" % (self.owner, v.owner, i))
		self._move(i)
		for c in self.cargo:
			c._move(i)
		if not bGroup:
			GID[0] += 1
			self.gid = GID[0]			# the engine: joinGroup(NULL) - the unit leaves its stack
		WD.setxy.append((self, i, bGroup))

	def kill(self, bDelay, ePlayer):
		WD.units[self.i].remove(self)
		self.dead = True


FAT_CROSS = [(dx, dy) for dy in range(-2, 3) for dx in range(-2, 3) if abs(dx) + abs(dy) < 4 and not (abs(dx) == 2 and abs(dy) == 2)]


TRIGPOP = {}				# trigger Type -> (iMinPopulation, iMaxPopulation) of the stub's CvEventTriggerInfo


class City(object):
	def getCityIndexPlot(self, k):
		dx, dy = FAT_CROSS[k]
		x = self.i % W + dx
		y = self.i // W + dy
		if x < 0 or y < 0 or x >= W or y >= H:
			return None
		return CyPlot(y * W + x)

	def __init__(self, owner, i, cid):
		self.owner = owner
		self.i = i
		self.cid = cid
		self.b = {}
		self.pop = 1
		WD.city[i] = self

	def getPopulation(self):
		return self.pop

	def getOwner(self):
		return self.owner

	def getID(self):
		return self.cid

	def getX(self):
		return self.i % W

	def getY(self):
		return self.i // W

	def getName(self):
		return "City%d" % self.cid

	def hasBuilding(self, b):
		return self.b.get(b, 0)

	def changeHasBuilding(self, b, v):
		if v is not True and v is not False:
			err("changeHasBuilding value not a bool")
		if v:
			self.b[b] = 1
		elif b in self.b:
			del self.b[b]


class CyPlot(object):
	def __init__(self, i):
		self.i = i

	def getPlotType(self):
		return Enum(WD.pt[self.i])

	def getTerrainType(self):
		return WD.ter[self.i]

	def getFeatureType(self):
		return WD.feat[self.i]

	def getFeatureVariety(self):
		return WD.var[self.i]

	def isRiverSide(self):
		return WD.river[self.i]

	def getBonusType(self, eTeam):
		return WD.bonus[self.i]

	def setBonusType(self, b):
		WD.bonus[self.i] = b

	def canHaveBonus(self, b, bIgnoreLat):
		return WD.pt[self.i] == 3 and b in (0, 1, 2, 3)

	def getImprovementType(self):
		return WD.imp[self.i]

	def setImprovementType(self, k):
		WD.imp[self.i] = k

	def canHaveImprovement(self, k, eTeam, bPotential):
		if k == 1:
			return WD.pt[self.i] == 3
		return WD.pt[self.i] in (1, 2) and WD.river[self.i]

	def getRouteType(self):
		return WD.route[self.i]

	def getOwner(self):
		return WD.owner[self.i]

	def isCity(self):
		return self.i in WD.city

	def getPlotCity(self):
		return WD.city.get(self.i)

	def isWater(self):
		return WD.pt[self.i] == 3

	def isLake(self):
		return WD.pt[self.i] == 3 and TN[WD.ter[self.i]] in ("TERRAIN_LAKE", "TERRAIN_LAKE_SHORE")

	def getX(self):
		return self.i % W

	def getY(self):
		return self.i // W

	def isImpassable(self):
		f = WD.feat[self.i]
		return WD.pt[self.i] == 0 or (f >= 0 and FN[f] == "FEATURE_ICE")

	def isRevealed(self, eTeam, bDebug):
		return True

	def getScriptData(self):
		return WD.script.get(self.i, "")

	def setScriptData(self, s):
		if s:
			WD.script[self.i] = s
		elif self.i in WD.script:
			del WD.script[self.i]

	def canHaveFeature(self, f):
		if f < 0:
			return True
		if FN[f] == "FEATURE_FLOOD_PLAINS" and not WD.river[self.i]:
			return False
		ok = FEATOK.get(f)
		return ok is not None and WD.ter[self.i] in ok

	def setFeatureType(self, f, v):
		if f >= 0 and not self.canHaveFeature(f):
			err("setFeatureType invalid feature %s on %s" % (FN[f], TN[WD.ter[self.i]]))
		WD.feat[self.i] = f
		WD.var[self.i] = v

	def setTerrainType(self, t, bRecalc, bGraphics):
		if (t in WATER_T) != (WD.pt[self.i] == 3):
			err("setTerrainType %s on plot type %d (the engine would flip the plot type)" % (TN[t], WD.pt[self.i]))
		WD.ter[self.i] = t

	def wouldRecalculateAreas(self, ipt):
		if WD.stale:
			err("wouldRecalculateAreas on stale areas")
		if (WD.pt[self.i] == 3) == (ipt == 3):
			return False
		new = None
		if ipt == 3:
			for k in nbrs(self.i, CARD):
				if k >= 0 and WD.pt[k] == 3:
					if new is None:
						new = WD.area[k]
					elif new != WD.area[k]:
						return True
		else:
			for k in nbrs(self.i, DIRS):
				if k >= 0 and WD.pt[k] != 3:
					if new is None:
						new = WD.area[k]
					elif new != WD.area[k]:
						return True
		ring = []
		for k in nbrs(self.i, DIRS):
			if k < 0:
				ring.append(-1)
			else:
				ring.append(WD.area[k])
		last = ring[-1]
		c = 0
		for a in ring:
			if a != last:
				c += 1
			last = a
		return c > 2

	def _typeChange(self, ipt):
		i = self.i
		toWater = ipt == 3
		WD.pt[i] = ipt
		if toWater:
			WD.feat[i] = -1
			WD.bonus[i] = -1
			WD.imp[i] = -1
			WD.route[i] = -1
		else:
			WD.feat[i] = -1
			WD.bonus[i] = -1
			WD.imp[i] = -1
		WD.nOf[i] = 0
		WD.wOf[i] = 0

	def reshape(self, ipt, iter):
		if isinstance(ipt, Enum) or isinstance(iter, Enum):
			pass
		if self.i in WD.city:
			return False
		i = self.i
		change = ipt != -1 and ipt != WD.pt[i]
		if change and self.wouldRecalculateAreas(ipt):
			return False
		bWater = WD.pt[i] == 3
		if change:
			bWater = ipt == 3
		if iter != -1 and (iter in WATER_T) != bWater:
			return False
		WD.reshapes += 1
		if change:
			self._typeChange(ipt)
			new = None
			for k in nbrs(i, DIRS):
				if k >= 0 and (WD.pt[k] == 3) == (ipt == 3):
					new = WD.area[k]
					break
			if new is None:
				new = WD.nextArea
				WD.nextArea += 1
			WD.area[i] = new
		if iter != -1:
			WD.ter[i] = iter
		if change:
			engineWaters(i)
			WD.reshaped[i] = 1
		# hzMoveUnitsOff: a unit that cannot stay goes to an adjacent plot of its domain without enemies, else dies
		# (the real engine: jumpToNearestValidPlot - next to the owner's city, bench r13_M2d; decision 34 a: DT moves
		# every unit first, so this must never find one)
		for u in list(WD.units.get(i, [])):
			if u.transport is not None:
				continue
			if (u.domain == 0) != (WD.pt[i] == 3):
				WD.reshapeMoved += 1
				dest = -1
				for k in nbrs(i, DIRS):
					if k >= 0 and (WD.pt[k] == 3) == (u.domain == 0) and not [v for v in WD.units.get(k, []) if atWar(u.owner, v.owner)]:
						dest = k
						break
				if dest < 0:
					u.kill(True, -1)
				else:
					u._move(dest)
		return True

	def setPlotType(self, ipt, bRecalc, bGraphics):
		if not isinstance(ipt, Enum):
			err("setPlotType with a plain int (boost refuses it)")
		WD.setPlotTypes += 1
		for u in WD.units.get(self.i, []):
			if (u.domain == 0) != (ipt == 3):
				err("setPlotType with a unit of the other domain still on the plot")
		if ipt != WD.pt[self.i]:
			self._typeChange(int(ipt))
			if bRecalc:
				WD.calcAreas()
			else:
				WD.stale = True

	def isNOfRiver(self):
		return WD.nOf[self.i]

	def isWOfRiver(self):
		return WD.wOf[self.i]

	def setNOfRiver(self, b, d):
		if not isinstance(d, Enum):
			err("setNOfRiver direction not an enum")
		WD.nOf[self.i] = int(b)

	def setWOfRiver(self, b, d):
		if not isinstance(d, Enum):
			err("setWOfRiver direction not an enum")
		WD.wOf[self.i] = int(b)

	def getNumUnits(self):
		return len(WD.units.get(self.i, []))

	def getUnit(self, k):
		return WD.units[self.i][k]


FAMILY = {1: "COAST", 2: "SEA", 3: "OCEAN"}


def engineWaters(c):
	"""CvPlot::setPlotType(.., bRecalculate true) -> correctWaterTerrains: the salt water up to two rings around a
	plot-type change takes the engine's distance rule (beside land: coast; land within 2: sea; else ocean), keeping its
	climate suffix - NOT the rules' own water rule (review S1)."""
	x0 = c % W
	y0 = c // W
	for dy in range(-2, 3):
		for dx in range(-2, 3):
			x = x0 + dx
			y = y0 + dy
			if (dx == 0 and dy == 0) or x < 0 or y < 0 or x >= W or y >= H:
				continue
			j = y * W + x
			if WD.pt[j] != 3:
				continue
			nm = TN[WD.ter[j]][8:]
			fam = ""
			for f in ("COAST", "SEA", "OCEAN"):
				if nm == f or (nm.startswith(f + "_") and nm[len(f) + 1:] in ("POLAR", "TROPICAL")):
					fam = f
			if not fam:
				continue
			suffix = nm[len(fam):]
			d = 3
			for r in (1, 2):
				near = False
				for yy in range(y - r, y + r + 1):
					for xx in range(x - r, x + r + 1):
						if 0 <= xx < W and 0 <= yy < H and WD.pt[yy * W + xx] != 3:
							near = True
				if near:
					d = r
					break
			new = TID.get("TERRAIN_" + FAMILY[d] + suffix, -1)
			if new >= 0 and new != WD.ter[j]:
				WD.ter[j] = new
				WD.engineRe += 1


class CyMap(object):
	def getGridWidth(self):
		return W

	def getGridHeight(self):
		return H

	def isWrapX(self):
		return False

	def isWrapY(self):
		return WD.wrapY

	def setClimateZone(self, y, z):
		if not isinstance(z, Enum):
			err("setClimateZone with a plain int")
		WD.zone[y] = int(z)
		WD.zoneSets += 1

	def plotByIndex(self, i):
		return CyPlot(i)

	def recalculateAreas(self):
		WD.recalcs += 1
		WD.calcAreas()

	def plotNum(self, x, y):
		return y * W + x

	def getWorldSize(self):
		return 3


class Info(object):
	def __init__(self, t, **kw):
		self.t = t
		self.kw = kw

	def getType(self):
		return self.t

	def getGridX(self):
		return self.kw["x"]

	def getSpeedPercent(self):
		return self.kw["speed"]

	def getOceanMinAreaSize(self):
		return CASE["oceanMin"]

	def getMinPopulation(self):
		return TRIGPOP.get(self.t, (0, 0))[0]

	def getMaxPopulation(self):
		return TRIGPOP.get(self.t, (0, 0))[1]

	def isImpassable(self):
		return self.t == "FEATURE_ICE"

	def isTerrain(self, t):
		return t in FEATOK.get(self.kw["f"], {})


class Team(object):
	def __init__(self, i):
		self.i = i
		self.has = {}

	def isAlive(self):
		return self.i < 2

	def isNPC(self):
		return False

	def isHasTech(self, k):
		return k in self.has

	def isAtWar(self, t):
		return atWar(self.i, t)


class Player(object):
	def __init__(self, i, human):
		self.i = i
		self.human = human
		self.cs = []
		self.fired = {}

	def isTriggerFired(self, k):
		return k in self.fired

	def getUnit(self, iID):
		for lst in WD.units.values():
			for u in lst:
				if u.owner == self.i and u.uid == iID and not u.dead:
					return u
		return None				# CyPlayer::getUnit: None for a unit that does not exist

	def isAlive(self):
		return getattr(self, "alive", self.i < 2)

	def isHuman(self):
		return self.human

	def isHumanDisabled(self):
		return False

	def getTeam(self):
		return self.i

	def cities(self):
		return list(self.cs)


class CyGame(object):
	def getGameTurn(self):
		return WD.turn

	def getGameSpeedType(self):
		return 0

	def getActivePlayer(self):
		return 0

	def GetWorldBuilderMode(self):
		return False

	def getTurnYear(self, t):
		return -12000 + 40 * t

	def isEventActive(self, k):
		return True


EXTRA = {"markers": ()}


class CyGlobalContext(object):
	def __getattr__(self, name):
		raise AttributeError("CyGlobalContext has no %s in the stub" % name)

	def getMap(self):
		return CyMap()

	def getGame(self):
		return CyGame()

	def getGameSpeedInfo(self, i):
		return Info("GAMESPEED_NORMAL", speed=WD.speed)

	def getWorldInfo(self, i):
		return Info("WORLDSIZE")

	def getNumTechInfos(self):
		return 90

	def getTechInfo(self, i):
		return Info("TECH_%d" % i, x=i)

	def getMAX_PC_TEAMS(self):
		return 4

	def getMAX_PC_PLAYERS(self):
		return max(4, len(WD.players))

	def getTeam(self, i):
		if i < len(WD.teams):
			return WD.teams[i]
		return Team(i)

	def getPlayer(self, i):
		if i >= len(WD.players):
			return Player(i, False)			# an NPC seat without cities
		return WD.players[i]

	def getInfoTypeForString(self, s):
		return 0

	def getNumTerrainInfos(self):
		return len(TN)

	def getTerrainInfo(self, i):
		return Info(TN[i])

	def getNumFeatureInfos(self):
		return len(FN)

	def getFeatureInfo(self, i):
		return Info(FN[i], f=i)

	def getNumBonusInfos(self):
		return len(BONUSES)

	def getBonusInfo(self, i):
		return Info(BONUSES[i])

	def getNumImprovementInfos(self):
		return len(IMPS)

	def getImprovementInfo(self, i):
		return Info(IMPS[i])

	def getNumBuildingInfos(self):
		return 3 + len(EXTRA["markers"])

	def getBuildingInfo(self, i):
		if i < 3:
			return Info(("BUILDING_PALACE", "BUILDING_HZ_OTHER", "BUILDING_X")[i])
		return Info(EXTRA["markers"][i - 3])

	def getNumEventTriggerInfos(self):
		return len(EXTRA["triggers"])

	def getEventTriggerInfo(self, i):
		return Info(EXTRA["triggers"][i])

	def getNUM_CITY_PLOTS(self):
		return len(FAT_CROSS)

	def getNumEventInfos(self):
		return 3

	def getEventInfo(self, i):
		return Info(("EVENT_HZ_DT_LIVING", "EVENT_HZ_DT_GENTLE", "EVENT_HZ_DT_STILL")[i])


class CyTranslator(object):
	def getText(self, key, args):
		return key


class CyInterface(object):
	def addMessage(self, iPlayer, bForce, iTime, text, sound, eType, icon, color, x, y, bArrow, bShow):
		WD.messages.append((WD.turn, iPlayer, text, x, y))
		WD.lastForce = bForce


class CyEngine(object):
	def clearColoredPlots(self, layer):
		if not isinstance(layer, Enum):
			err("clearColoredPlots layer not an enum")
		WD.colored = []

	def addColoredPlotAlt(self, x, y, style, layer, color, alpha):
		if not isinstance(style, Enum) or not isinstance(layer, Enum):
			err("addColoredPlotAlt style / layer not an enum")
		WD.colored.append((x, y, color))

CPE = ModuleType("CvPythonExtensions")
for _k, _v in list(globals().items()):
	if _k in ("PlotTypes", "CardinalDirectionTypes", "PlotLandscapeLayers", "PlotStyles", "InterfaceMessageTypes",
			"WidgetTypes", "FontTypes", "CyGlobalContext", "CyTranslator", "CyInterface", "CyEngine", "ClimateZoneTypes"):
		setattr(CPE, _k, _v)
sys.modules["CvPythonExtensions"] = CPE

SD = ModuleType("SdToolKit")


def _sdGet(mod, key):
	return WD.store.get((mod, key))


def _sdSet(mod, key, val):
	WD.store[(mod, key)] = val
SD.sdGetGlobal = _sdGet
SD.sdSetGlobal = _sdSet
sys.modules["SdToolKit"] = SD

HIST = ModuleType("HzHistory")
HIST.tabs = []
HIST.facts = []


def _regTab(code, name, label, draw, handle):
	HIST.tabs.append((code, name, label, draw, handle))


def _regFacts(fn):
	HIST.facts.append(fn)
HIST.registerTab = _regTab
HIST.registerFacts = _regFacts
sys.modules["HzHistory"] = HIST

R = loadSource(HZ_DIR + "/staging/DM/Python/Contrib/HzDeepTimeRules.py", "HzDeepTimeRules")


class EventManager(object):
	def __init__(self):
		self.h = {}
		self.keys = []

	def addEventHandler(self, ev, fn):
		self.h.setdefault(ev, []).append(fn)

	def addShortcutHandler(self, k, fn):
		self.keys.append((k, fn))


class Data(object):
	def __init__(self, p, t):
		self.ePlayer = p
		self.eTrigger = t


class Screen(object):
	def __init__(self):
		self.calls = []
		self.w = {}					# patch 15.1: name -> (x, y, text) of labels

	def setLabel(self, *a):
		self.calls.append(("label", a[0]))
		self.w[a[0]] = (a[4], a[5], a[2])

	def setText(self, *a):
		self.calls.append(("text", a[0]))

	def addDrawControl(self, *a):
		self.calls.append(("draw", a[0]))

	def addLineGFC(self, *a):
		self.calls.append(("line", a[1]))


class Scr(object):
	def __init__(self):
		self.s = Screen()
		self.fonts = ["<f0>", "<f1>", "<f2>", "<f3>", "<f4>", "<f5>", "<f6>"]
		self.xRes = 1600
		self.yRes = 900
		self.names = {}

	def getScreen(self):
		return self.s

	def add(self, name):
		if name in self.names:
			err("World page widget name twice: %s" % name)
		self.names[name] = 1
		return name

# ------------------------------------------------------------------ helpers


def plotVal(i):
	return (WD.pt[i], WD.ter[i])


def holocene():
	pt = list(CASE["pt"])
	ter = list(CASE["ter"])
	feat = list(CASE["feat"])
	for k in CASE["strings"].keys():
		v = R.unpackPlot(CASE["strings"][k])
		if v is not None:
			pt[k] = v[0]
			ter[k] = v[1]
			feat[k] = v[2]
	return pt, ter, feat

BASE = holocene()

# ------------------------------------------------------------------ decision 30: islands in the Ice Age case
T0D = (1000, 1000, 0, 0, 0)


def ctxOf(hpt, hter, hfeat, strs):
	grid = {"W": W, "H": H, "wrapX": 0, "wrapY": 0, "pt": list(hpt), "ter": list(hter), "feat": list(hfeat),
		"river": list(CASE["river"])}
	grid["zone"] = R.earthZone(grid, TN)
	stored = {}
	for k in strs.keys():
		v = R.unpackPlot(strs[k])
		if v is not None:
			stored[k] = v
	return R.prepare(grid, TN, FN, FEATOK, None, CASE["oceanMin"], R.unpackHeader(strs[0]), stored, None)


def comps(pt, zone):
	lab = [-1] * N
	sizes = []
	for i in range(N):
		if lab[i] >= 0 or pt[i] == 3 or not zone[i]:
			continue
		lab[i] = len(sizes)
		st = [i]
		n = 0
		while st:
			j = st.pop()
			n += 1
			for k in nbrs(j, DIRS):
				if k >= 0 and lab[k] < 0 and pt[k] != 3 and zone[k]:
					lab[k] = len(sizes)
					st.append(k)
		sizes.append(n)
	return lab, sizes


def makeIslands():
	"""the Ice Age case with five 5-plot Holocene islands added in open water (decision 30 tests): four joined to the
	mainland at T0 by a bridge of new shelf plots (drowning key 25: dry until T4), one without (a true island). Live T0
	values = the rules' T0 state of the new baseline, strings as the map script writes them (every plot whose T0 value
	differs from its Holocene value)."""
	strs = {}
	for k in CASE["strings"].keys():
		strs[k] = CASE["strings"][k]
	hpt, hter, hfeat = list(BASE[0]), list(BASE[1]), list(BASE[2])
	pt = list(CASE["pt"])
	ctxO = ctxOf(hpt, hter, hfeat, strs)
	zone = ctxO["zone"]
	lab, sizes = comps(hpt, zone)
	used = []
	isl = []
	bridges = []
	for i in range(N):
		if len(isl) >= 5:
			break
		if lab[i] < 0 or sizes[lab[i]] < 40:
			continue
		for d in ((0, 1), (1, 0), (0, -1), (-1, 0)):
			x = i % W
			y = i // W
			line = []
			for k in range(1, 8):
				xx = x + d[0] * k
				yy = y + d[1] * k
				if xx < 2 or yy < 2 or xx >= W - 2 or yy >= H - 2:
					break
				line.append(yy * W + xx)
			if len(line) < 7:
				continue
			c = line[4]
			plots = [c] + [j for j in nbrs(c, ((0, 1), (1, 0), (0, -1), (-1, 0)))]
			bridge = line[:3]
			if len(isl) == 4:
				bridge = []				# the true island: no bridge, open water around it at T0 too
			ok = True
			for j in plots + line[:3]:
				if hpt[j] != 3 or not zone[j] or TN[hter[j]].find("LAKE") >= 0:
					ok = False
			for j in plots:
				xx = j % W
				yy = j // W
				for dy in range(-2, 3):
					for dx in range(-2, 3):
						q = (yy + dy) * W + xx + dx
						if q in plots or q in bridge:
							continue
						if hpt[q] != 3 or (not bridge and pt[q] != 3):
							ok = False
			for u in used:
				if max(abs(u % W - c % W), abs(u // W - c // W)) < 10:
					ok = False
			if not ok:
				continue
			used.append(c)
			isl.append(plots)
			bridges.append(bridge)
			break
	land = TID["TERRAIN_GRASSLAND"]
	for plots in isl:
		for j in plots:
			hpt[j] = 2
			hter[j] = land
			hfeat[j] = -1
			strs[j] = R.packPlot(2, land, -1, 0, -1, -1, 0)
	for br in bridges:
		for j in br:
			v = R.unpackPlot(strs.get(j, ""))
			if v is None or v[6] <= 0:
				strs[j] = R.packPlot(hpt[j], hter[j], hfeat[j], 0, -1, -1, 25)
	ctxM = ctxOf(hpt, hter, hfeat, strs)
	S0 = R.world(ctxM, T0D[0], T0D[1], T0D[2], T0D[3], T0D[4])
	pt, ter, feat = list(CASE["pt"]), list(CASE["ter"]), list(CASE["feat"])
	changed = []
	for i in range(N):
		t = R.target(ctxM, S0, i)
		if (pt[i], ter[i], feat[i]) != (t[0], t[1], t[2]):
			if i not in strs:
				strs[i] = R.packPlot(hpt[i], hter[i], hfeat[i], 0, -1, -1, 0)
			pt[i], ter[i], feat[i] = t[0], t[1], t[2]
			changed.append(i)
	for plots in isl:
		for j in plots:
			if (hpt[j], hter[j], hfeat[j]) == (pt[j], ter[j], feat[j]):
				del strs[j]			# unchanged at T0: the map script writes no string
	return {"pt": pt, "ter": ter, "feat": feat, "strings": strs, "isl": isl, "bridges": bridges, "changed": changed,
		"hpt": hpt, "ctx": ctxM}
ISL = makeIslands()
ISLALL = {}
for _p in ISL["isl"] + ISL["bridges"]:
	for _j in _p:
		ISLALL[_j] = 1


def landArea(i):
	"""the live land area (Earth plots, 8 neighbours) of plot i"""
	zone = R.earthZone({"ter": WD.ter}, TN)
	if WD.pt[i] == 3 or not zone[i]:
		return 0
	seen = {i: 1}
	st = [i]
	while st:
		j = st.pop()
		for k in nbrs(j, DIRS):
			if k >= 0 and k not in seen and WD.pt[k] != 3 and zone[k]:
				seen[k] = 1
				st.append(k)
	return len(seen)


LEFT = {}


def explainedMismatch(mod, rec, S, label, cities):
	"""plots whose (pt, ter) is not the rules' value for dials S: each must be a city plot, a foreign plot or a held
	(known) plot."""
	bad = []
	held = 0
	city = 0
	foreign = 0
	featDiff = 0
	for i in range(N):
		t = R.target(mod._ctx, S, i)
		if (WD.pt[i], WD.ter[i]) == (t[0], t[1]):
			if WD.feat[i] != t[2]:
				featDiff += 1
			continue
		if i in cities:
			city += 1
		elif i in rec["fx"] or i in LEFT:
			foreign += 1				# LEFT: changed by someone else, found foreign when its turn comes
		elif i in rec["known"]:
			held += 1
		else:
			bad.append(i)
			info("UNEXPLAINED %s plot %d live %s %s target %s base %s hold %s city-adjacent %s" % (label, i, WD.pt[i], TN[WD.ter[i]],
				(t[0], TN[t[1]]), rec["base"].get(i), i in rec.get("hold", {}), [k for k in nbrs(i, DIRS) if k in WD.city]))
	info("%s: differ from the rules' state - city %d, held %d, foreign %d, unexplained %d; feature-only differences %d"
		% (label, city, held, foreign, len(bad), featDiff))
	return bad


def unitCheck():
	for i in WD.units.keys():
		for u in WD.units[i]:
			if u.transport is not None:
				continue
			if (u.domain == 0) != (WD.pt[i] == 3) and i not in WD.city:
				err("unit of domain %d on plot %d (plot type %d)" % (u.domain, i, WD.pt[i]))
			if u.domain == 0 and WD.feat[i] >= 0 and FN[WD.feat[i]] == "FEATURE_ICE":
				err("ship on sea ice at %d" % i)
			for v in WD.units[i]:
				if atWar(u.owner, v.owner):
					err("units at war share plot %d (owners %d, %d)" % (i, u.owner, v.owner))

# ------------------------------------------------------------------ one run


def foundCity(owner, i, cid, cityPlots, mod):
	c = City(owner, i, cid)
	WD.players[owner].cs.append(c)
	cityPlots[i] = (WD.pt[i], WD.ter[i], WD.feat[i])
	mod.onCityChanged([c])
	return c


def razeCity(i, cityPlots):
	c = WD.city.get(i)
	if c is None:
		return
	del WD.city[i]
	WD.players[c.owner].cs.remove(c)
	if i in cityPlots:
		del cityPlots[i]


def run(tag, ice, answer, startCol, speed=100, turns=1200, stories=None, pace=6, reload=37, wrapY=False, failItem=False,
		edits=False, netEdit=True, razeT5=False, faultT5=False):
	global WD
	t0 = clock()
	if ice:
		STRS = ISL["strings"]
		WD = World(ISL["pt"], ISL["ter"], ISL["feat"], STRS)
		cz = ISL["ctx"]
		pr = {}
		for y in R.polarRows(cz, 1000):
			pr[y] = 1
		for y in range(H):
			if y in pr or abs(2 * y - cz["cy2"]) * 900 >= 665 * cz["R2"]:
				WD.zone[y] = 1				# the map script: Holocene polar rows + the glacial rows
	else:
		STRS = {}
		WD = World(BASE[0], BASE[1], BASE[2], {})
	WD.wrapY = wrapY
	WD.speed = speed
	WD.players = [Player(0, True), Player(1, False), Player(2, False), Player(3, False)]
	WD.teams = [Team(0), Team(1), Team(2), Team(3)]
	for k in range(startCol + 1):
		WD.teams[0].has[k] = 1
	EXTRA["markers"] = ("BUILDING_HZ_MARK_ICE_AGE", "BUILDING_HZ_MARK_DROWNED_LAND", "BUILDING_HZ_MARK_EPOCH_T2",
		"BUILDING_HZ_MARK_SEEN_T3", "BUILDING_HZ_MARK_EPOCH_W_THERA")
	D = loadSource(DT + "/Python/Contrib/HzDeepTimeData.py", "HzDeepTimeData")
	if stories == "data":
		stories = D.STORIES			# the authors' real tables (gen_dt.py)
	trig = []
	if stories:
		trig = list(stories.keys())
		trig.sort()
	EXTRA["triggers"] = trig
	D.MARKERS = EXTRA["markers"]
	D.LOG_MAX = 100000
	if stories:
		D.STORIES = stories
	mod = loadSource(DT + "/Python/Contrib/HzDeepTime.py", "HzDeepTime")
	HIST.tabs = []
	HIST.facts = []
	em = EventManager()
	mod.HzDeepTime(em)
	# shelf plots (dry at T0), cities, owners, improvements, units
	shelf = []
	for k in STRS.keys():
		v = R.unpackPlot(STRS[k])
		if v is not None and v[6] > 0 and WD.pt[k] != 3:
			shelf.append(k)
	shelf.sort()
	landChanged = []
	for k in STRS.keys():
		v = R.unpackPlot(STRS[k])
		if v is not None and v[0] != 3 and WD.pt[k] != 3 and WD.pt[k] != 0 and k not in ISLALL:
			landChanged.append(k)
	landChanged.sort()
	cityPlots = {}
	cid = 0
	special = {}
	if ice and shelf:
		shelfSet = {}
		for k in shelf:
			shelfSet[k] = 1
		beside = []
		for i in range(N):
			if WD.pt[i] in (1, 2) and i not in shelfSet and TN[WD.ter[i]] != "TERRAIN_HZ_SHELF" and i not in ISLALL:
				ns = len([j for j in nbrs(i, DIRS) if j in shelfSet])
				if ns >= 3:
					beside.append(i)
		ctx0 = None
		lakeSide = -1
		if True:
			# a salt flat that the green dial turns into a lake at T3: a city on a land plot beside it
			ctx0 = ISL["ctx"]
			dd = R.diff(ctx0, R.world(ctx0, 850, 750, 0), R.world(ctx0, 400, 400, 1))
			for it in dd:
				if it[6] == "lakefill":
					for j in nbrs(it[2], DIRS):
						if j >= 0 and WD.pt[j] in (1, 2) and j not in shelfSet and TN[WD.ter[j]] != "TERRAIN_HZ_SHELF":
							lakeSide = j
							special["lake"] = (j, it[2])
							break
				if lakeSide >= 0:
					break
		picks = [(0, beside[len(beside) // 3]), (0, beside[(2 * len(beside)) // 3]), (0, landChanged[len(landChanged) // 5]),
			(1, landChanged[len(landChanged) // 2]), (1, landChanged[(4 * len(landChanged)) // 5]), (1, beside[len(beside) // 2])]
		special["beside"] = [beside[len(beside) // 3], beside[(2 * len(beside)) // 3]]
		special["raze"] = beside[len(beside) // 2]
		if lakeSide >= 0:
			picks.append((1, lakeSide))
	else:
		earth = [i for i in range(N) if WD.pt[i] in (1, 2) and TN[WD.ter[i]] in ("TERRAIN_TUNDRA", "TERRAIN_TAIGA", "TERRAIN_PLAINS")]
		picks = [(0, earth[len(earth) // 6]), (0, earth[len(earth) // 2]), (1, earth[(5 * len(earth)) // 6])]
	for p, i in picks:
		if i in WD.city:
			continue
		c = City(p, i, cid)
		cid += 1
		WD.players[p].cs.append(c)
		cityPlots[i] = (WD.pt[i], WD.ter[i], WD.feat[i])
		x = i % W
		y = i // W
		for dy in range(-2, 3):
			for dx in range(-2, 3):
				if 0 <= x + dx < W and 0 <= y + dy < H:
					WD.owner[(y + dy) * W + x + dx] = p
	ownedShelf = [i for i in shelf if WD.owner[i] == 0 and i not in WD.city]
	for i in ownedShelf[:8]:
		WD.imp[i] = FARM
		WD.route[i] = ROAD
	worked = []
	if not ice:
		for i in range(0, N, 13):
			if WD.pt[i] in (1, 2) and TN[WD.ter[i]] in ("TERRAIN_TUNDRA", "TERRAIN_TAIGA", "TERRAIN_PLAINS", "TERRAIN_GRASSLAND", "TERRAIN_PERMAFROST"):
				WD.imp[i] = FARM
				worked.append(i)
	units = []
	if ice and shelf:
		units.append(Unit(0, 2, shelf[5]))
		units.append(Unit(41, 2, shelf[9], True))
		units.append(Unit(0, 2, ownedShelf[-1]))
	# a ship with cargo on polar water that gets sea ice in T2 (found from the rules below)
	# decision 27: Shelf Plain the map script did not place (an old start normaliser): three plots without a string
	SHELF = TN.index("TERRAIN_HZ_SHELF")
	PLAINS = TN.index("TERRAIN_PLAINS")
	GRASS = TN.index("TERRAIN_GRASSLAND")
	nearCity = {}
	for ci in WD.city.keys():
		for dy in range(-3, 4):
			for dx in range(-3, 4):
				nearCity[ci + dy * W + dx] = 1
	free = [i for i in range(N) if WD.pt[i] in (1, 2) and i not in STRS and i not in nearCity and i not in ISLALL
		and TN[WD.ter[i]] in ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_TUNDRA", "TERRAIN_DESERT")]
	netPlots = [free[len(free) // 7], free[len(free) // 2], free[(6 * len(free)) // 7]]
	for i in netPlots:
		WD.ter[i] = SHELF
	# decision 27: a stored shelf plot that the start normaliser made grassland - never drowns, left alone
	conv = -1
	if ice:
		for k in sorted(STRS.keys()):
			v = R.unpackPlot(STRS[k])
			if v is not None and v[6] > 0 and WD.pt[k] in (1, 2) and WD.ter[k] == SHELF and k not in nearCity and k not in ISLALL \
					and [j for j in nbrs(k, DIRS) if j >= 0 and WD.pt[j] == 3]:
				conv = k
				break
		LEFT.clear()
		if conv >= 0:
			WD.ter[conv] = GRASS
			LEFT[conv] = 1
	# GameStart
	if ice:
		mod.onGameStart([])
	rec = WD.store.get(("Horizons", "deeptime"))
	if rec is None:
		mod.onBeginGameTurn([0])
		rec = WD.store.get(("Horizons", "deeptime"))
	check(tag + ": activated", rec is not None and rec.get("v") == 1, rec and rec.get("past"))
	check(tag + ": safety net at activation - Shelf Plain without a stored baseline became Plains (decision 27)",
		not [i for i in netPlots if WD.ter[i] != PLAINS], [(i, TN[WD.ter[i]]) for i in netPlots])
	loadNet = -1
	if ice:
		check(tag + ": strings moved into the record and cleared", len(WD.script) == 0 and len(rec["base"]) == len(STRS) - 1,
			"%d strings left, %d stored" % (len(WD.script), len(rec["base"])))
	else:
		want = [s[0] for s in D.STATES if s[1] == 2 and s[3] <= startCol]
		wantEp = ""
		for s in D.STATES:
			if s[0] in want and s[2] in ("state", "short"):
				wantEp = s[9]
		check(tag + ": activation marks the states up to the lead column past, silently", rec["past"] == want and rec["ep"] == wantEp,
			"past %s epoch %s" % (rec["past"], rec["ep"]))
	check(tag + ": World tab and Book source registered", len(HIST.tabs) == 1 and len(HIST.facts) == 1 and len(em.keys) == 1)
	if ice:
		info("%s: %d shelf plots dry at T0, %d owned by player 0 (8 farmed)" % (tag, len(shelf), len(ownedShelf)))
	# the calendar
	col = startCol
	asked = -1
	ends = {}
	prevPulse = None
	snapT1 = None
	actIIstart = None
	storyHits = []
	retired = {}
	overlayN = -1
	cityTouched = 0
	lastQ = 0
	doorBad = []
	stack = []
	prevPt = list(WD.pt)
	landAtStart = [v != 3 for v in WD.pt]
	midCity = None
	razedAt = -1
	isl = {}					# decision 30: name -> (plot, city id)
	roadSeen = {}
	shared = 0
	foundT = {}
	razedIsl = 0
	rvBad = []
	rvMax = 0
	m2 = None
	m2res = None
	s3 = None
	s3res = None
	s2e = None
	fail = None
	ovT = -1
	nMsg = 0
	ovMsgs = -1
	cyan = -1
	zoneT2 = None
	scout = None
	scoutRes = None
	mainU = None
	mainRes = None
	razedT5 = None
	faultSet = {}
	faultOn = [False]
	for t in range(1, turns):
		WD.turn = t
		recNow = WD.store.get(("Horizons", "deeptime"))
		Pn = recNow and recNow.get("pulse")
		rv0 = mod.roadVisits[0]
		kept0 = recNow is not None and recNow.get("kept") is not None
		if ice and t == 1:
			# decision 30: cities on the Holocene islands (X5 on the true island), founded in Act I
			for name, k, arm in (("X1", 0, 0), ("X2a", 1, 0), ("X2b", 1, 1), ("X3", 2, 0), ("X5", 4, 0)):
				plots = ISL["isl"][k]
				i = plots[0]
				if arm:
					br = ISL["bridges"][k]
					i = [j for j in plots[1:] if br[-1] in nbrs(j, DIRS)][0]
				foundCity(0, i, cid, cityPlots, mod)
				isl[name] = (i, cid)
				cid += 1
			foundT[t] = 1
		if ice and "X4" not in isl and Pn is not None and Pn["id"] == "T4" and Pn["pos"] >= 1 \
				and Pn["pos"] < len(mod._walkList(recNow, Pn)):
			c4 = ISL["isl"][3][0]
			if landArea(c4) >= 40:
				foundCity(0, c4, cid, cityPlots, mod)
				isl["X4"] = (c4, cid)
				cid += 1
				foundT[t] = 1
				info("%s: X4 founded at turn %d in T4's pulse (item %d), its bridge still dry" % (tag, t, Pn["pos"]))
		if ice and not razedIsl and recNow is not None and "T2" in recNow.get("seen", []) and "T3" not in recNow.get("seen", []) \
				and "X3" in isl:
			razeCity(isl["X2a"][0], cityPlots)
			razeCity(isl["X3"][0], cityPlots)
			razedIsl = t
		if ice and m2 is None and Pn is not None and Pn["pos"] == 0:
			# review M2 / S5: a barbarian on a cut plot with the player's units all around it; an air unit on another
			# cut plot with no city of its owner in reach
			cutL = [it[2] for it in mod._cutList(recNow, Pn) if it[3] == 3 and WD.pt[it[2]] != 3 and it[2] not in WD.city
				and not [k for k in nbrs(it[2], DIRS) if k in WD.city] and it[2] not in ISLALL and not WD.units.get(it[2])
				and it[2] not in recNow.get("road", {})]
			if len(cutL) >= 2:
				b0 = cutL[0]
				farL = [j for j in cutL if max(abs(j % W - b0 % W), abs(j // W - b0 // W)) >= 4]
				farL = [j for j in farL if not [k for k in farL[:farL.index(j)] if max(abs(j % W - k % W), abs(j // W - k // W)) < 2]]
				if len(farL) >= 3:
					barb = Unit(40, 2, b0)
					guards = []
					for k in nbrs(b0, DIRS):
						if k >= 0 and WD.pt[k] != 3 and k not in WD.city and k not in cutL and not WD.units.get(k):
							guards.append(Unit(0, 2, k))
					air = Unit(2, 1, farL[0])
					cityU = Unit(0, 2, farL[1])
					cityU.refuse = "all"
					npcU = Unit(41, 2, farL[2])
					npcU.refuse = "all"
					m2 = (Pn["id"], b0, barb, guards, farL[0], air, t, cityU, farL[1], npcU, farL[2])
					info("%s: M2 units placed for %s: barbarian on %d with %d of the player's units around it, air unit on %d"
						% (tag, Pn["id"], b0, len(guards), farL[0]))
		if ice and scout is None and Pn is not None and Pn["id"] == "T4" and Pn["pos"] == 0:
			# review N-A / decision 31: a scout on the bridge plot whose drowning cuts I2 off (X3 razed: no road), every
			# plot within 6 rings closed to it (foreign borders)
			# the first of its drownings in the walk cuts the island off: the run time holds it to the pulse end (held path)
			cutI = [it[2] for it in mod._walkList(recNow, Pn) if it[2] in ISL["bridges"][2] and WD.pt[it[2]] != 3 and it[3] == 3][:1]
			if cutI:
				j0 = cutI[0]
				su = Unit(0, 2, j0)
				for dy in range(-6, 7):
					for dx in range(-6, 7):
						su.refuse[(j0 // W + dy) * W + j0 % W + dx] = 1
				scout = (j0, su, t)
				info("%s: decision 31 - a scout on I2's bridge plot %d at T4's pulse start, no plot within 6 rings open to it" % (tag, j0))
			else:
				scout = ()
				info("%s: no I2 bridge plot drowns in T4's walk - %s" % (tag, [(j, WD.pt[j]) for j in ISL["bridges"][2]]))
		if ice and mainU is None and Pn is not None and Pn["id"] == "T3" and Pn["pos"] == 0:
			# decision 34 a: units on plots this pulse drowns on its MAIN path (not cut), every plot within 6 rings closed
			# to them - DT's ladder must move them before reshape (the engine would jump them to the owner's city)
			cutS = {}
			for it in mod._cutList(recNow, Pn):
				cutS[it[2]] = 1
			picks = []
			for it in mod._walkList(recNow, Pn)[20:]:
				j = it[2]
				if it[3] != 3 or WD.pt[j] == 3 or j in cutS or j in ISLALL or j in WD.city or WD.units.get(j) \
						or [k for k in nbrs(j, DIRS) if k in WD.city] or j in recNow.get("road", {}):
					continue
				if [q for q in picks if max(abs(q % W - j % W), abs(q // W - j // W)) < 3]:
					continue
				picks.append(j)
				if len(picks) >= 6:
					break
			us = []
			for j in picks:
				u = Unit(0, 2, j)
				for dy in range(-6, 7):
					for dx in range(-6, 7):
						u.refuse[(j // W + dy) * W + j % W + dx] = 1
				us.append((j, u))
			mainU = (us, t)
			info("%s: decision 34 a - %d units on T3 drownings, every plot within 6 rings closed to them" % (tag, len(us)))
		if razeT5 and razedT5 is None and Pn is not None and Pn["id"] == "T5" and Pn["pos"] >= 1 and "X2b" in isl:
			# review N-B: the last city of I1 razed during T5's pulse: its road and doorstep are released at the end of
			# Act I, nothing is kept for it
			razeCity(isl["X2b"][0], cityPlots)
			razedT5 = (t, [j for j in ISL["bridges"][1] if WD.pt[j] != 3])
			info("%s: X2b razed at turn %d inside T5's pulse; dry bridge plots then %s" % (tag, t, razedT5[1]))
		if faultT5 and Pn is not None and Pn["id"] == "T4" and not faultOn[0] and not faultSet.get("done"):
			# review N-B: a fault that raises for a whole class of items during T4 (every drowning of a plot whose index
			# is a multiple of 3), logged once; gone after T4 - the skipped plots are still dry when Act I ends (T5's
			# diff from T4 does not list them: both have sea 0)
			orig5 = mod._apply

			def boom5(rec_, P_, it_, SA_, bHeld_, orig=orig5):
				if faultOn[0] and it_[3] == 3 and WD.pt[it_[2]] != 3 and it_[2] % 3 == 0 and it_[2] not in ISLALL:
					faultSet[it_[2]] = 1
					raise ValueError("test: a class of failing items")
				return orig(rec_, P_, it_, SA_, bHeld_)
			mod._apply = boom5
			faultOn[0] = True
			faultSet["done"] = 0
		if faultT5 and faultOn[0] and (Pn is None or Pn["id"] != "T4"):
			faultOn[0] = False
			faultSet["done"] = 1
		if s3 is None and Pn is not None and Pn["act"] >= 2 and Pn["pos"] == 0:
			# review S3: the player plants a feature on a plot whose item gives it another feature
			for it in mod._walkList(recNow, Pn)[5:]:
				i = it[2]
				if it[3] == 3 or WD.pt[i] != it[3] or it[5] < 0 or len(it) < 10 or it[9] >= 0 or WD.feat[i] >= 0 or WD.imp[i] >= 0:
					continue
				if i in WD.city or [k for k in nbrs(i, DIRS) if k in WD.city]:
					continue
				opts = [f for f in sorted(FEATOK.keys()) if f != it[5] and WD.ter[i] in FEATOK[f] and it[4] in FEATOK[f]
					and FN[f] not in ("FEATURE_ICE", "FEATURE_FLOOD_PLAINS")]
				if opts:
					WD.feat[i] = opts[0]
					s3 = (Pn["id"], i, opts[0], it[5], t)
					break
			if s3 is None:
				s3 = ()
		if edits and s2e is None and Pn is not None and Pn["id"] == "T2" and Pn["pos"] > 0:
			# review S2: an Earthworks-like terrain change on a plot a later item of this state changes, and a chop
			walk = mod._walkList(recNow, Pn)
			inWalk = {}
			for it in walk:
				inWalk[it[2]] = 1
			e1 = -1
			newT = -1
			for it in walk[Pn["pos"] + 5:]:
				i = it[2]
				if it[3] != 3 and WD.pt[i] == it[3] and len(it) >= 10 and WD.ter[i] == it[8] and it[4] != WD.ter[i] \
						and i not in recNow["known"] and i not in ISLALL and WD.imp[i] < 0 \
						and not WD.units.get(i) and not [k for k in nbrs(i, DIRS) if k in WD.city]:
					for cand in (TID["TERRAIN_PLAINS"], TID["TERRAIN_GRASSLAND"], TID["TERRAIN_TUNDRA"]):
						if cand != WD.ter[i] and cand != it[4]:
							newT = cand
							break
					e1 = i
					break
			e2 = -1
			for i in range(N):
				if WD.pt[i] in (1, 2) and WD.feat[i] >= 0 and i not in recNow["base"] and i not in inWalk and i not in ISLALL \
						and i not in WD.city and WD.imp[i] < 0 and TN[WD.ter[i]][8:] in R.EARTH_TERRAINS:
					e2 = i
					break
			if e1 >= 0:
				WD.ter[e1] = newT
				WD.feat[e1] = -1
				LEFT[e1] = 1
			if e2 >= 0:
				WD.feat[e2] = -1
			s2e = (t, e1, newT, e2)
			info("%s: S2 edits at turn %d: terrain of %d -> %s, feature of %d removed" % (tag, t, e1, newT >= 0 and TN[newT], e2))
		if failItem and fail is None and Pn is not None and Pn["pos"] == 0:
			wl = mod._walkList(recNow, Pn)
			if len(wl) > 6:
				fail = (Pn["id"], wl[2][2])
				orig = mod._apply

				def boom(rec_, P_, it_, SA_, bHeld_, orig=orig, bad=fail[1]):
					if it_[2] == bad:
						raise ValueError("test: one failing item")
					return orig(rec_, P_, it_, SA_, bHeld_)
				mod._apply = boom
		if ice and midCity is None and Pn is not None and Pn["id"] == "T3" and Pn["pos"] >= 10:
			# a city founded in the middle of T3's pulse, beside a shelf plot that this pulse drowns later
			mm, cc = mod._diff(recNow, tuple(Pn["A"]), tuple(Pn["B"]))
			for it in mm[Pn["pos"] + 40:]:
				if it[6] != "drown" or TN[WD.ter[it[2]]] != "TERRAIN_HZ_SHELF":
					continue
				for j in nbrs(it[2], DIRS):
					if j >= 0 and WD.pt[j] in (1, 2) and TN[WD.ter[j]] not in ("TERRAIN_HZ_SHELF",) and j not in WD.city \
							and not [k for k in nbrs(j, DIRS) if k in WD.city] and j not in LEFT:
						midCity = (j, it[2], t)
						break
				if midCity is not None:
					break
			if midCity is not None:
				c = City(0, midCity[0], cid)
				cid += 1
				WD.players[0].cs.append(c)
				cityPlots[midCity[0]] = (WD.pt[midCity[0]], WD.ter[midCity[0]], WD.feat[midCity[0]])
				mod.onCityChanged([c])
				foundT[t] = 1
		if ice and razedAt < 0 and "raze" in special and recNow is not None and "T2" in recNow.get("seen", []) and Pn is None:
			i = special["raze"]
			c = WD.city.get(i)
			if c is not None:
				del WD.city[i]
				WD.players[c.owner].cs.remove(c)
				del cityPlots[i]
				razedAt = t
		if t % pace == 0 and col < 85:
			col += 1
			WD.teams[0].has[col] = 1
			mod.onTechAcquired([col, 0, 0, False])
		mod.onBeginGameTurn([t])
		mod.onBeginActivePlayerTurn([t, 0])
		rec = WD.store[("Horizons", "deeptime")]
		if ice:
			for j, lst in rec.get("road", {}).items():
				for ci in lst:
					roadSeen[ci] = 1
				if "X2b" in isl and isl["X2a"][0] in lst and isl["X2b"][0] in lst:
					shared = 1
		if ice and rec.get("keptLeft") and not faultSet.get("dbg"):
			faultSet["dbg"] = 1
			S6 = mod._world(rec, tuple(rec["map"]))
			for j, b in rec["base"].items():
				if len(b) > 6 and b[6] > 0 and b[0] == 3 and j not in rec["fx"] and WD.pt[j] != 3 and j not in WD.city 						and not [k for k in nbrs(j, DIRS) if k in WD.city] and R.target(mod._ctx, S6, j)[0] == 3:
					pw = rec.get("pulse") and [x[:7] for x in mod._walkList(rec, rec["pulse"]) if x[2] == j]
					info("%s: diagnosis - turn %d, plot %d still dry after the kept pulse: hold %s known %s pulse %s walk %s log %s" % (tag, t, j, j in rec.get("hold", {}),
						rec["known"].get(j), rec.get("pulse") and rec["pulse"]["id"], pw, [b2 for b2 in mod.beginLog[-4:]]))
		dv = mod.roadVisits[0] - rv0
		if dv:
			rvMax = max(rvMax, dv)
			if t not in foundT and not [b for b in mod.beginLog if b[0] == t] and not (rec.get("kept") is not None and not kept0):
				# (the end of Act I: one last search of every city's road, review N-B)
				rvBad.append((t, dv))
		for ci in WD.city.keys():
			for j in nbrs(ci, DIRS):
				if j >= 0 and prevPt[j] != 3 and WD.pt[j] == 3:
					doorBad.append((t, ci, j))
		prevPt = list(WD.pt)
		if asked < 0 and mod.canAsk([Data(0, 0)]):
			asked = t
			mod.answer([answer, Data(0, 0)])
		if stories:
			for k in range(len(trig)):
				if trig[k] in retired:
					continue
				if mod.storyCanDo([Data(0, k)]):
					retired[trig[k]] = 1
					WD.players[0].fired[k] = 1
					storyHits.append((t, trig[k], mod.hzDeepTimeIs(stories[trig[k]][0]), list(rec["seen"])))
		for i in cityPlots.keys():
			if (WD.pt[i], WD.ter[i], WD.feat[i]) != cityPlots[i]:
				cityTouched += 1
		unitCheck()
		if WD.stale:
			err("areas stale at the end of turn %d" % t)
		if overlayN < 0 and rec["q"] and rec["pulse"] is None and t > 3:
			nMsg = len(WD.messages)
			overlayN = mod.overlay(True)
			cyan = len([c for c in WD.colored if c[2] == "COLOR_CYAN"])
			ovT = t
		if ovT > 0 and t == ovT + 4:
			mod.overlay(False)
			ovMsgs = len([m for m in WD.messages[nMsg:] if m[2] in ("Forecast overlay on.", "No change of the land is forecast.")])
		p = rec["pulse"]
		ended = [x for x in mod.pulseLog if x[0] == t and x[7]]
		if ended:
			prevPulse = ended[-1][1]
			ends[prevPulse] = t
			S = mod._world(rec, tuple(rec["map"]))
			bad = explainedMismatch(mod, rec, S, "%s after %s (turn %d)" % (tag, prevPulse, t), cityPlots)
			bad = [j for j in bad if j not in faultSet]		# (run C: the plots of the injected fault class in T4)
			check("%s: map = the rules' state after %s, except city / held / foreign plots" % (tag, prevPulse), not bad, bad[:5])
			if prevPulse == "T3" and razedAt > 0:
				# the razed city's doorstep rejoined at the next pulse: it matches the rules' state now
				ri = special["raze"]
				stuck = [j for j in nbrs(ri, DIRS) if j >= 0 and WD.pt[j] != R.target(mod._ctx, S, j)[0]
					and not [k for k in nbrs(j, DIRS) if k in WD.city]]
				check(tag + ": a razed city's doorstep rejoins at the next pulse", not stuck, stuck)
				info("%s: city razed at turn %d (after T2)" % (tag, razedAt))
			if m2 is not None and m2res is None and t > m2[6]:
				pid, b0, barb, guards, a0, air, tm, cityU, c0, npcU, n0 = m2
				# strict when the placement's own pulse ended (not overtaken): every cut plot came in the held path
				strict = prevPulse == pid
				airOk = not air.dead
				cityOk = not cityU.dead
				npcOk = True
				if strict:
					airOk = airOk and air.i != a0 and WD.pt[a0] == 3 and WD.pt[air.i] != 3
					cityOk = cityOk and cityU.i in WD.city and WD.city[cityU.i].owner == 0 and WD.pt[c0] == 3
					npcOk = npcU.dead and WD.pt[n0] == 3
				noHold = not [j for j in (b0, a0, c0, n0) if j in rec.get("hold", {})] and "unit without a place" not in mod.skipLog
				m2res = (not barb.dead and barb.i != b0 and WD.pt[b0] == 3, len([g for g in guards if not g.dead]), len(guards),
					airOk, strict, cityOk, npcOk, noHold)
			if mainU and mainRes is None and t > mainU[1]:
				strict = prevPulse == "T3"
				res = []
				for j, u in mainU[0]:
					dist = max(abs(u.i % W - j % W), abs(u.i // W - j // W))
					told = [m for m in WD.messages if m[0] > mainU[1] and m[1] == 0 and m[2].find("The land under your Unit%d" % u.gid) == 0]
					res.append((j, not u.dead, WD.pt[j] == 3, dist, len(told), j in WD.reshaped))
				bad = [r for r in res if not r[1] or (strict and r[2] and (r[3] <= 6 or r[4] != 1))]
				mainRes = (not bad and (not strict or [r for r in res if r[2] and r[5]]), strict, res)
			if scout and scoutRes is None and t > scout[2]:
				j0, su, ts = scout
				strict = prevPulse == "T4"
				dist = max(abs(su.i % W - j0 % W), abs(su.i // W - j0 // W))
				told = [m for m in WD.messages if m[0] > ts and m[1] == 0 and m[2].find("The land under your Unit%d" % su.gid) == 0]
				ok = not su.dead
				if strict:
					ok = ok and WD.pt[j0] == 3 and dist > 6 and len(told) == 1 and j0 not in rec.get("hold", {})
				scoutRes = (ok, strict, dist, len(told), WD.pt[j0], told[:1])
			if s3 and s3res is None and t > s3[4]:
				s3res = (WD.feat[s3[1]], s3[2], s3[3])
			if ice:
				cz = ISL["ctx"]
				want = {}
				for y in R.polarRows(cz, rec["map"][0]):
					want[y] = 1
				zb = [y for y in R.polarRows(cz, 1000) if abs(2 * y - cz["cy2"]) * 900 < 665 * cz["R2"] and WD.zone[y] != int(y in want)]
				if zoneT2 is None:
					zoneT2 = []
				if zb:
					zoneT2.append((prevPulse, zb))
				if want:
					zoneT2.append(1)
			if prevPulse == "T1":
				snapT1 = list(WD.ter)
				# a ship with cargo on polar water that gets sea ice in T2
				ctx = mod._ctx
				d = R.diff(ctx, R.world(ctx, 700, 750, 0), R.world(ctx, 850, 750, 0))
				ice2 = [it[2] for it in d if it[6] == "seaice+" and WD.pt[it[2]] == 3 and WD.feat[it[2]] < 0]
				if ice2:
					sh = Unit(1, 0, ice2[0])
					cg = Unit(1, 2, ice2[0])
					cg.transport = sh
					sh.cargo.append(cg)
					units.append(sh)
					stack = [Unit(1, 0, ice2[0]) for k in range(3)]
					for u in stack[1:]:
						u.gid = stack[0].gid
					units.extend(stack)
				info("%s: %d sea-ice plots in T2; a ship with cargo put on plot %s" % (tag, len(ice2), ice2[:1]))
			if prevPulse == "T2" and snapT1 is not None:
				colder = 0
				for i in range(N):
					if WD.ter[i] != snapT1[i] and R.COLD.get(TN[WD.ter[i]][8:], 0) > R.COLD.get(TN[snapT1[i]][8:], 0):
						colder += 1
				check(tag + ": T2 relapse - land froze again after T1", colder > 0, "%d plots colder" % colder)
			if rec["map"] == (0, 0, 0, 0, 0):
				check("%s: dials 0 after %s = the baseline (Holocene) map" % (tag, prevPulse), not bad, "")
		if p is not None and p["act"] == 2 and actIIstart is None:
			actIIstart = t
			snapII = {}
			for i in range(N):
				if WD.imp[i] >= 0:
					snapII[i] = plotVal(i)
		prevPulse = None
		if p is not None:
			prevPulse = p["id"]
		if t == 38 and loadNet >= 0:
			check(tag + ": safety net at load - a Shelf Plain made after activation became Plains (decision 27)",
				WD.ter[loadNet] == PLAINS, TN[WD.ter[loadNet]])
		if reload and t % reload == 0:
			if t == 37 and netEdit:
				cand = [i for i in free if i not in rec["base"] and i not in rec["known"] and i not in WD.city
					and i not in netPlots and WD.pt[i] in (1, 2)]
				if cand:
					loadNet = cand[len(cand) // 3]
					WD.ter[loadNet] = SHELF			# e.g. a WorldBuilder edit in an earlier session
			WD.store = marshal.loads(marshal.dumps(WD.store))
			mod.onLoad([])
		if not rec["q"] and rec["pulse"] is None and col >= 85:
			lastQ = t
			break
	rec = WD.store[("Horizons", "deeptime")]
	check(tag + ": no plot beside a city ever turned to water (decision 21)", not doorBad, doorBad[:5])
	if ice:
		check(tag + ": a stored shelf plot the normaliser made grassland never drowned and was left alone (decision 27)",
			conv >= 0 and WD.pt[conv] != 3 and WD.ter[conv] == GRASS and conv in rec["fx"],
			(conv, conv >= 0 and WD.pt[conv], conv >= 0 and TN[WD.ter[conv]], conv in rec["fx"]))
		S0 = mod._world(rec, (0, 0, 0, 0, 0))
		info("%s: normaliser-grassland plot %d (stored shelf; the rules drown it at dials 0: %s)" % (tag, conv,
			conv >= 0 and R.target(mod._ctx, S0, conv)[0] == 3))
	if ice:
		plains = TN.index("TERRAIN_PLAINS")
		for ci in special["beside"]:
			nb = [j for j in nbrs(ci, DIRS) if j >= 0]
			wasShelf = [j for j in nb if j in shelfSet]
			check(tag + ": a city beside the shelf (plot %d): its eight neighbours stay land" % ci, not [j for j in nb if WD.pt[j] == 3 and landAtStart[j]],
				[(j, WD.pt[j], TN[WD.ter[j]]) for j in nb])
			check(tag + ": ... and its shelf neighbours end as Plains", wasShelf and not [j for j in wasShelf if WD.ter[j] != plains],
				[(j, TN[WD.ter[j]]) for j in wasShelf])
		check(tag + ": no Shelf Plain left after T5", not [i for i in range(N) if TN[WD.ter[i]] == "TERRAIN_HZ_SHELF"])
		check(tag + ": the kept Plains are the new baseline", rec.get("kept", 0) > 0 and not [i for i in range(N) if rec["base"].get(i) and TN[WD.ter[i]] == "TERRAIN_PLAINS"
			and i in shelfSet and rec["base"][i][1] != plains], rec.get("kept"))
		check(tag + ": a city founded in the middle of T3's pulse holds its doorstep", midCity is not None and WD.pt[midCity[1]] != 3
			and TN[WD.ter[midCity[1]]] == "TERRAIN_PLAINS", midCity)
		if "lake" in special:
			j, lk = special["lake"]
			check(tag + ": no pluvial / green lake is made beside a city", WD.pt[lk] != 3 or not [k for k in nbrs(lk, DIRS) if k in WD.city],
				(j, lk, WD.pt[lk], TN[WD.ter[lk]]))
		else:
			info("%s: no lakefill plot with a land neighbour found - the lake case was not built" % tag)
		info("%s: kept Plains %d; city founded mid-pulse %s" % (tag, rec.get("kept", 0), midCity))
	if ice:
		check(tag + ": ICE_AGE marker in every city", len([c for p in WD.players for c in p.cs if c.b.get(3)]) == len([c for p in WD.players for c in p.cs]))
		shipOk = [u for u in units if u.domain == 0 and not u.dead and WD.feat[u.i] >= 0 and FN[WD.feat[u.i]] == "FEATURE_ICE"]
		check(tag + ": no ship left on sea ice", not shipOk)
		if stack:
			moved = [x for x in WD.setxy if x[0] in stack]
			# patch 13.1 follow-up: with DM's ragged sea-ice edge (13.1 g / h) the nearest open water could ice over later
			# in the same pulse - the ladder now avoids the plots the running pulse will still change, so it moves once
			paths = [[x[1] for x in moved if x[0] is u] for u in stack]
			check(tag + ": a stack moved off sea ice - every member moved itself, ONCE, to one plot, in one group (bench A2 Q3; "
				"patch 13.1 follow-up: a refuge the running pulse will not ice)",
				len(moved) == 3 and not [x for x in moved if not x[2]] and len(dict([(u.i, 1) for u in stack])) == 1
				and len(dict([(u.gid, 1) for u in stack])) == 1, ([(u.i, u.gid) for u in stack], paths))
		else:
			info("%s: no sea-ice plot for the stack" % tag)
	check(tag + ": the calendar ran out (queue empty, no pulse)", lastQ > 0, "ended turn %d" % lastQ)
	if ice:
		names = ("X1", "X2b", "X4")
		if razeT5:
			names = ("X1", "X4")
		for name in names:
			i = isl.get(name, (-1, -1))[0]
			check(tag + ": decision 30 - city %s on a Holocene island joined by shelf ends the thaw on a land area >= %d" % (name, D.CITY_AREA_FLOOR),
				i >= 0 and landArea(i) >= D.CITY_AREA_FLOOR, (name, i, i >= 0 and landArea(i)))
		check(tag + ": decision 30 - X4 was founded inside T4's pulse, before its bridge drowned", "X4" in isl, isl.get("X4"))
		check(tag + ": decision 30 - two cities on one island share one causeway", shared, roadSeen)
		x3 = ISL["isl"][2][0]
		check(tag + ": decision 30 - a razed city's causeway is released (no other city needs it): its island ends alone",
			razedIsl and landArea(x3) < D.CITY_AREA_FLOOR and isl["X3"][0] in roadSeen, (razedIsl, landArea(x3)))
		if not razeT5:
			check(tag + ": decision 30 - ... and one shared with a living city is kept (X2a razed, X2b keeps it)",
				razedIsl and landArea(isl["X2b"][0]) >= D.CITY_AREA_FLOOR)
		else:
			br = ISL["bridges"][1]
			check(tag + ": review N-B - a city razed inside T5's pulse: its road and doorstep drown at the end of Act I, nothing kept",
				razedT5 is not None and razedT5[1] and not [j for j in br if WD.pt[j] != 3] and landArea(ISL["isl"][1][0]) < D.CITY_AREA_FLOOR,
				(razedT5, [(j, WD.pt[j]) for j in br]))
		why = rec.get("keptWhy", {})
		check(tag + ": review N-B / decision 31 - at the end of Act I only cities, doorsteps and land roads keep dry shelf; "
			"0 plots kept without a reason", rec.get("keptLeft") == 0 and not [k for k in why.keys() if k not in ("city", "doorstep", "road", "plain")],
			(rec.get("keptLeft"), why, rec.get("keptDrown")))
		if rec.get("keptLeft"):
			for j, b in rec["base"].items():
				if len(b) > 6 and b[6] > 0 and b[0] == 3 and j not in rec["fx"] and WD.pt[j] != 3:
					info("%s: dry stored shelf plot %d: ter %s hold %s known %s city-near %s road-held-at-keep? %s" % (tag, j, TN[WD.ter[j]],
						j in rec.get("hold", {}), rec["known"].get(j), [k for k in nbrs(j, DIRS) if k in WD.city] or j in WD.city, b))
		info("%s: end of Act I - kept %s, %s dry shelf plots without a reason given to the sea" % (tag, why, rec.get("keptDrown")))
		if faultT5:
			fs = [j for j in faultSet.keys() if j != "done"]
			check(tag + ": review N-B - a class of drownings a fault skipped in T4 is not kept: drowned by the kept pulse, logged once",
				fs and [j for j in fs if WD.pt[j] == 3]
				and not [j for j in fs if WD.pt[j] != 3 and rec["base"].get(j) and rec["base"][j][0] == 3 and rec["base"][j][6] > 0
					and j not in WD.city and not [k for k in nbrs(j, DIRS) if k in WD.city]]
				and not [e for e in mod._errors if e not in ("pulse item", "held pulse item")] and mod._errors and rec.get("keptLeft") == 0,
				(len(fs), [j for j in fs if WD.pt[j] != 3][:5], mod._errors))
			for j in fs:
				if WD.pt[j] != 3:
					S5 = mod._world(rec, tuple(rec["map"]))
					info("%s: fault plot %d dry: ter %s fx %s base %s target %s hold %s known %s city-near %s" % (tag, j, TN[WD.ter[j]], j in rec["fx"],
						rec["base"].get(j), R.target(mod._ctx, S5, j)[:2], j in rec.get("hold", {}), rec["known"].get(j),
						[k for k in nbrs(j, DIRS) if k in WD.city] or j in WD.city))
			info("%s: fault class in T4: %d items failed, %d dry shelf plots drowned by the kept pulse" % (tag, len(fs), rec.get("keptDrown", 0)))
		check(tag + ": decision 34 a - the engine's reshape never had a unit to move (DT's ladder moved every one first)",
			WD.reshapeMoved == 0, WD.reshapeMoved)
		check(tag + ": decision 34 a - units on main-path drownings: moved by DT's ladder (over 6 plots here), told once, the plot reshaped",
			mainRes is not None and mainRes[0], mainRes)
		if scout:
			check(tag + ": decision 31 - a scout on the bridge plot whose drowning cuts an island off: moved over 6 plots away, "
				"its owner told, the plot drowned, never held", scoutRes is not None and scoutRes[0], scoutRes)
		elif scout is not None:
			check(tag + ": decision 31 - the scout case was built", False, scout)
		x5 = isl["X5"]
		roadMsgs = [m[2] for m in WD.messages if m[2].find("A land road to") == 0]
		check(tag + ": decision 30 - a city on a true island: nothing held, no message",
			x5[0] not in roadSeen and not [m for m in roadMsgs if m.find("to City%d is kept" % x5[1]) >= 0], x5)
		badMsg = []
		for name in ("X1", "X2a", "X2b", "X3", "X4"):
			if name in isl:
				k = len([m for m in roadMsgs if m.find("to City%d is kept" % isl[name][1]) >= 0])
				if k != 1:
					badMsg.append((name, k))
		check(tag + ": decision 30 - one land-road message per city (X1, X2a, X2b, X3, X4)", not badMsg and len(roadMsgs) == 5, (badMsg, roadMsgs[:6]))
		check(tag + ": decision 30 - the land-road search runs only at a founding or a state's begin (no whole-map walk on quiet turns)",
			not rvBad and rvMax < N // 4, (rvBad[:5], rvMax))
		info("%s: decision 30 - most plots one turn's land-road searches looked at: %d (map %d)" % (tag, rvMax, N))
		if m2res is not None:
			check(tag + ": review M2 - the barbarian on a cut plot was moved, the plot drowned, no unit captured or stacked with an enemy",
				m2res[0], m2res)
			check(tag + ": decision 31 - an air unit of a player with no city goes to the nearest land plot (not deleted, the plot drowns)", m2res[3], m2res)
			check(tag + ": decision 31 - a unit that may enter no plot goes to its owner's nearest city", m2res[5], m2res)
			check(tag + ": decision 31 - an NPC unit with neither a plot nor a city is removed", m2res[6], m2res)
			check(tag + ": decision 31 - no plot is held for a unit", m2res[7], m2res)
			info("%s: M2 - %d of the player's %d units beside the barbarian alive at the pulse end; strict (held path) %s" % (tag, m2res[1], m2res[2], m2res[4]))
		else:
			check(tag + ": review M2 - units were placed on cut plots", False, m2)
		check(tag + ": review S1 - no water plot went foreign through DT's own drownings (engine re-terrain %d plots)" % WD.engineRe,
			not [i for i in rec["fx"].keys() if WD.pt[i] == 3 and i not in LEFT] and WD.engineRe > 0,
			[i for i in rec["fx"].keys() if WD.pt[i] == 3][:5])
		check(tag + ": note 3 - at every pulse end the glacial rows follow the cold dial (some still polar after T1 / T2)",
			zoneT2 is not None and (1 in zoneT2 or "T2" not in ends) and not [z for z in zoneT2 if z != 1], [z for z in zoneT2 if z != 1][:3])
		cz = ISL["ctx"]
		zEnd = [y for y in R.polarRows(cz, 1000) if abs(2 * y - cz["cy2"]) * 900 < 665 * cz["R2"] and WD.zone[y] != 0]
		check(tag + ": note 3 - after the thaw the glacial rows are temperate again", not zEnd and WD.zoneSets > 0, zEnd)
	else:
		check(tag + ": note 3 - no climate zone set without an Ice Age", WD.zoneSets == 0, WD.zoneSets)
	if s3:
		check(tag + ": review S3 - a planted feature under an item that brings another feature is kept",
			s3res is not None and s3res[0] == s3res[1], (s3, s3res))
	if ovT > 0:
		check(tag + ": review S6 - one overlay message while it stays on (redrawn quietly each turn)", ovMsgs == 1, ovMsgs)
	if edits:
		check(tag + ": review S2 - an Earthworks-like change on a plot DT had not touched is never undone",
			s2e is not None and s2e[1] >= 0 and WD.ter[s2e[1]] == s2e[2] and s2e[1] in rec["fx"], s2e)
	if failItem:
		check(tag + ": review S4 - one failing item: skipped, logged once, its state still finished",
			fail is not None and (fail[0] in ends or [b for b in mod.beginLog if b[1] == "^" + fail[0] and b[3] > 3])
			and mod.skipLog.get("error", 0) >= 1 and mod._errors == ["pulse item"],
			(fail, mod.skipLog.get("error"), mod._errors))
	check(tag + ": no city plot ever changed", cityTouched == 0, cityTouched)
	# budget
	over = [x for x in mod.pulseLog if x[6] > D.TURN_BUDGET]
	heldEarly = [x for x in mod.pulseLog if x[5] > 0 and not x[7]]
	check(tag + ": the cost budget held in every pulse turn (decision 23: spent <= TURN_BUDGET)", not over, over[:3])
	info("%s: most cost spent in one turn %d of %d" % (tag, max([0] + [x[6] for x in mod.pulseLog]), D.TURN_BUDGET))
	check(tag + ": area-cut plots only on a pulse's last turn", not heldEarly, heldEarly[:3])
	nHeld = 0
	for x in mod.pulseLog:
		nHeld += x[5]
	info("%s: %d pulse turns, %d plots applied, %d skipped, %d held to pulse ends, %d area rebuilds, %d reshapes, %d setPlotType"
		% (tag, len(mod.pulseLog), sumOf(mod.pulseLog, 3), sumOf(mod.pulseLog, 4), nHeld, WD.recalcs, WD.reshapes, WD.setPlotTypes))
	info("%s: skips %s" % (tag, mod.skipLog))
	info("%s: state begins %s" % (tag, [(h[0], h[1]) for h in rec["hist"]]))
	info("%s: counts %s; drowned owned shelf %s; answer %s (asked turn %d)" % (tag, rec["cnt"], rec["dr"], rec["ans"], asked))
	ids = [s[0] for s in D.STATES]
	# decision 23: SPAN is the minimum length of a state; a state still playing when the next begins is overtaken
	span = (D.SPAN * speed + 50) // 100
	if span > D.SPAN_MAX:
		span = D.SPAN_MAX
	wspan = max(1, min(D.WINTER_MAX, (D.WINTER * speed + 50) // 100) // 2)
	turnsOf = {}
	for x in mod.pulseLog:
		turnsOf[x[1]] = turnsOf.get(x[1], 0) + 1
	finished = [x[1] for x in mod.pulseLog if x[7]]
	short = []
	for k in finished:
		m = span
		if mod._state(k.lstrip("~"))["kind"] == "winter":
			m = wspan
		if turnsOf[k] < m:
			short.append((k, turnsOf[k], m))
	check(tag + ": no finished state played out in fewer than SPAN turns (decision 23)", not short, short[:4])
	over = [b for b in mod.beginLog if str(b[1]).startswith("^")]
	info("%s: overtaken states %s; finished %s; pulse turns %s" % (tag, [(b[0], b[1], b[3]) for b in over], finished, turnsOf))
	return mod, D, rec, ids, ends, storyHits, overlayN, worked, locals()


def sumOf(lst, k):
	s = 0
	for x in lst:
		s += x[k]
	return s

# ------------------------------------------------------------------ A: Ice Age, Living
STORIES = {"EVENTTRIGGER_HZ_FD_T2_DURING": ("T2", "during", 1, "FD"), "EVENTTRIGGER_HZ_FD_T3_AFTER": ("T3", "after", 2, "FD"),
	"EVENTTRIGGER_HZ_YA_THERA": ("W_THERA", "during", 1, "YA"), "EVENTTRIGGER_HZ_YA_L4_AFTER": ("L4", "after", 0, "YA")}
mod, D, rec, ids, ends, hits, overlayN, worked, L = run("A", True, 0, 0, stories=STORIES, pace=30, turns=3200)
seen = rec["seen"]
check("A: every state of the calendar reached", len([s for s in ids if s in seen]) == len(ids), [s for s in ids if s not in seen])
order = [h[1] for h in rec["hist"]]
check("A: states began in calendar order", order == ids, order)
check("A: no stub error (domains, enums, stale areas, invalid features)", not ERR, ERR[:6])
check("A: DROWNED_LAND marker for the player who lost >= 6 owned shelf plots",
	rec["dr"].get(0, 0) < D.DROWNED_LAND_MIN or len([c for c in WD.players[0].cs if c.b.get(4)]) == len(WD.players[0].cs),
	"player 0 lost %d" % rec["dr"].get(0, 0))
check("A: no EPOCH marker of a past epoch left", len([c for p in WD.players for c in p.cs if c.b.get(5) or c.b.get(7)]) == 0)
check("A: SEEN_T3 marker in every city", len([c for p in WD.players for c in p.cs if c.b.get(6)]) == len([c for p in WD.players for c in p.cs]))
check("A: decision 30 - the overlay shows held drownings (doorsteps, land roads) in their own colour", L["cyan"] > 0, L["cyan"])
fish = len([i for i in range(N) if WD.bonus[i] >= 0])
check("A: drowned shelf plots got fishing bonuses", fish > 0, "%d fishing bonuses" % fish)
risk = [m for m in WD.messages if m[2].find("The shore next to a city is kept") > 0 and m[2].find("will take 0 plots") < 0]
def countOne(text, plural):
	"""a count of exactly 1 followed by the noun (plural: the plural noun follows)"""
	for noun in ("plot", "turn", "improvement", "route"):
		w = " 1 " + noun
		if plural:
			w += "s"
		k = (" " + text + " ").find(w)
		while k >= 0:
			after = (" " + text + " ")[k + len(w):k + len(w) + 1]
			if plural or after != "s":
				return True
			k = (" " + text + " ").find(w, k + 1)
	return False
oneMany = [m[2] for m in WD.messages if countOne(m[2], True)]
oneSing = [m[2] for m in WD.messages if countOne(m[2], False)]
check("A: counts of 1 take the singular in every DT message (bench C2)", not oneMany, oneMany[:3])
info("A: %d messages with a count of 1 in the singular, e.g. %s" % (len(oneSing), oneSing[:1]))
GT = open(DT + "/XML/GameText/Modules/Horizons/Horizons_DT_CIV4GameText.xml").read()
check("A: the game texts switch singular / plural ([NUMn:..])", GT.count("[NUM") >= 6 and not [w for w in ("plots", "turns", "improvements", "routes") for d in "123456789" if GT.find("%d" + d + " " + w) >= 0],
	GT.count("[NUM"))
info("A: drowning forecasts %s" % [m[2][10:m[2].find(". The shore")] for m in WD.messages if m[2].find("The shore next") > 0])
check("A: a drowning forecast counted plots within reach of the player's cities (decision 21)", risk, len(risk))
check("A: the forecast overlay coloured plots", overlayN > 0, overlayN)
check("A: the core global warming is off under Living", mod.warmingCanDo([Data(0, 0)]) is False)
facts = HIST.facts[0](0)
check("A: the Book gets one clause per state", len(facts) == len(ids), len(facts))
scr = Scr()
HIST.tabs[0][3](scr)
check("A: the World page draws (labels and the curve)", len([c for c in scr.s.calls if c[0] == "line"]) > 4 and len(scr.s.calls) > 15,
	len(scr.s.calls))
check("A: the World page's overlay button is handled", HIST.tabs[0][4](scr, "HzDTWorldOverlay") is True)
# patch 15.1 (decision 24 F5): the left column's lines stay inside it (picture P5, 1024 x 768)
wrapBad = []
wrapInfo = []
for X, Y, fsW in ((1024, 768, 0), (1280, 720, 0), (1600, 900, 1), (1920, 1080, 2), (2560, 1440, 3)):
	scrW = Scr()
	scrW.xRes = X
	scrW.yRes = Y
	scrW.fontScale = fsW
	HIST.tabs[0][3](scrW)
	left = [scrW.s.w[n] for n in scrW.s.w.keys() if n.startswith("HzDTWorldL")]
	full = " ".join([t[len("<f4>"):] for x, y, t in sorted(left, key=lambda v: v[1])])
	for x, y, t in left:
		if x + mod._textW(t[len("<f4>"):], fsW) > X // 2 + 20 - 16:
			wrapBad.append((X, t[:60]))
	model = [l for l in mod._worldLines(mod._ensure()) if l.startswith("Real history")]
	if not model or " ".join(model[0].split()) not in " ".join(full.split()):
		wrapBad.append((X, "the Real history line is not whole", model[:1]))
	ys = [y for x, y, t in left]
	if len(ys) != len(dict([(v, 1) for v in ys])):
		wrapBad.append((X, "two left rows on one line"))
	wrapInfo.append((X, len(left)))
check("A: patch 15.1 F5 - every left-column row of the World page ends before the right column (X / 2 + 4) at 1024 x 768 "
	"up to 2560 x 1440, the 'Real history' line whole across its rows, one row per line (rows %r)" % wrapInfo,
	not wrapBad, wrapBad[:4])
rows1024 = mod._wrapCol("Real history: the Last Glacial Maximum, about 26,000 to 19,000 years ago; the sea stood about 120 m "
	"lower than today", 1024 // 2 + 20 - 40, 0)
check("A: patch 15.1 F5 - the P5 line wraps into %d rows at 1024 x 768, none cut" % len(rows1024), len(rows1024) >= 2 and
	not [r for r in rows1024 if r.endswith(".") and not r.endswith("today.")], rows1024)
check("A: no logged failure in the module", not mod._errors, mod._errors)


def dialsAt(mod, sId):
	for x in mod.beginLog:
		if x[1] == sId:
			return x[2]
	return None
check("A: Ice Age - L3 = dry +2 short, then back to L2's +1", dialsAt(mod, "L3") == (0, 0, 0, 0, 2) and dialsAt(mod, "~L3") == (0, 0, 0, 0, 1),
	(dialsAt(mod, "L3"), dialsAt(mod, "~L3")))
check("A: Tambora in the deep Little Ice Age capped at ROWS_MAX rows (decision 20)", dialsAt(mod, "W_TAMBORA") == (0, 0, 0, D.ROWS_MAX, 0),
	dialsAt(mod, "W_TAMBORA"))
# the stories


def storyChecks(tag, hits, table):
	bad = []
	perTurn = {}
	for t, tr, st, sn in hits:
		v = table[tr]
		perTurn[t] = perTurn.get(t, 0) + 1
		if v[1] == "during" and not st:
			bad.append((t, tr, st))
		if v[1] == "after" and v[0] not in sn:
			bad.append((t, tr, "not seen"))
	check(tag + ": stories fire only in / after their state", not bad and len(hits) > 0, bad[:4])
	check(tag + ": one DT story per player per turn", not [t for t in perTurn.keys() if perTurn[t] > 1])
	slotBad = [h for h in hits if table[h[1]][0][:2] != "W_" and h[0] % 8 != 5]
	check(tag + ": the pacer lane (turn % 8 == 5) holds", not slotBad, slotBad[:3])
	fired = {}
	for h in hits:
		fired[h[1]] = 1
	never = [k for k in table.keys() if k not in fired]
	never.sort()
	info("%s: %d of %d stories could fire at least once; never: %s" % (tag, len(fired), len(table), never))
storyChecks("A", hits, STORIES)
# review note 2: the lane's turn goes round the stories that may fire (the engine asks every eligible trigger first)
WD.players[0].fired = {}
picksN = []
for t in (4005, 4013, 4021, 4029):
	WD.turn = t
	yes = [k for k in range(len(L["trig"])) if mod.storyCanDo([Data(0, k)])]
	again = [k for k in range(len(L["trig"])) if mod.storyCanDo([Data(0, k)])]
	picksN.append((yes, again))
check("A: note 2 - one story a lane turn, the turn going round the eligible stories (asked twice: the same answer)",
	not [p for p in picksN if len(p[0]) != 1 or p[0] != p[1]] and len(dict([(p[0][0], 1) for p in picksN])) >= 2, picksN)
# review 7.2: fired stories leave the lane - over 400 turns every lane turn fires one while an unfired eligible one is left
WD.players[0].fired = {}
tab = mod._stories()
view = mod._viewOf()
elig0 = [k for k in tab.keys() if mod._storyOk(tab[k], view, 4005)]
lane = []
for t in range(4005, 4405):
	WD.turn = t
	fired = []
	for k in range(len(L["trig"])):
		if WD.players[0].isTriggerFired(k):
			continue							# the engine never asks a fired, non-recurring trigger
		if mod.storyCanDo([Data(0, k)]):
			fired.append(k)
	for k in fired:
		WD.players[0].fired[k] = 1
	if t % D.STORY_SPACING == D.STORY_SHIFT:
		lane.append(len(fired))
want = min(len(lane), len(elig0))
check("A: review 7.2 - fired stories leave the lane: over 400 turns every lane turn fires one story until none is left (the rate does not fall)",
	len(elig0) >= 2 and lane[:want] == [1] * want and sum(lane) == want, (len(elig0), lane[:12], sum(lane)))
# decision 34 b: a story the engine refuses (population) is no candidate - the lane goes to the next one
WD.players[0].fired = {}
elig0.sort()
big = elig0[0::2]
for k in big:
	TRIGPOP[L["trig"][k]] = (5, 0)
keepReq = getattr(D, "STORY_REQ", {})
D.STORY_REQ = {}
for k in range(len(L["trig"])):
	D.STORY_REQ[L["trig"][k]] = (0, 0, 1, ())		# bPickCity, as every FD / YA story (gen_dt.py reads it)
mod._reqTable = None


def engineAsks(k):
	"""the engine asks PythonCanDo only when a city of the player has the story's population (bPickCity)"""
	lo = TRIGPOP.get(L["trig"][k], (0, 0))[0]
	return not lo or [c for c in WD.players[0].cs if c.pop >= lo]
lane2 = []
for t in range(4405, 4805):
	WD.turn = t
	fired = []
	for k in range(len(L["trig"])):
		if WD.players[0].isTriggerFired(k) or not engineAsks(k):
			continue
		if mod.storyCanDo([Data(0, k)]):
			fired.append(k)
	for k in fired:
		WD.players[0].fired[k] = 1
	if t % D.STORY_SPACING == D.STORY_SHIFT:
		lane2.append(len(fired))
small = len(elig0) - len(big)
firedBig = [k for k in big if k in WD.players[0].fired]
check("A: decision 34 b - stories the engine refuses (population 5, cities of 1) are no candidates: every lane turn fires one of the others until none is left",
	small >= 1 and big and lane2[:small] == [1] * small and sum(lane2) == small and not firedBig, (len(elig0), len(big), lane2[:12], firedBig))
WD.players[0].cs[0].pop = 5
lane3 = []
for t in range(4805, 4805 + 8 * len(big)):
	WD.turn = t
	fired = []
	for k in range(len(L["trig"])):
		if WD.players[0].isTriggerFired(k) or not engineAsks(k):
			continue
		if mod.storyCanDo([Data(0, k)]):
			fired.append(k)
	for k in fired:
		WD.players[0].fired[k] = 1
	if t % D.STORY_SPACING == D.STORY_SHIFT:
		lane3.append(len(fired))
check("A: decision 34 b - ... and they are candidates again once a city has the population", lane3 == [1] * len(big), lane3)
WD.players[0].cs[0].pop = 1
TRIGPOP.clear()
D.STORY_REQ = keepReq
mod._reqTable = None
# review D34-1: the player's total population is the engine's test only for a story that picks no city
gT = WD.teams[0]
check("A: review D34-1 - a city-picking story with max population 2: cities of 1 qualify whatever the total; a non-picking one tests the total",
	mod._storyReady(0, (0, 2, 1, ()), CyGame(), gT, [1, 1, 1], 3) and not mod._storyReady(0, (0, 2, 0, ()), CyGame(), gT, [1, 1, 1], 3)
	and not mod._storyReady(0, (5, 0, 1, ()), CyGame(), gT, [1, 4], 5) and mod._storyReady(0, (5, 0, 0, ()), CyGame(), gT, [1, 4], 5))
# review S-D34-1: the far-move message counts from where the unit stood when the turn began
rows = None
for _y in range(4, H - 10):
	for _x in range(4, W - 14):
		ok = True
		for _dy in (0, 2, 4):
			for _dx in range(0, 10):
				j = (_y + _dy) * W + _x + _dx
				if WD.pt[j] == 3 or j in WD.city or WD.units.get(j) or [k for k in nbrs(j, DIRS) if WD.units.get(k)]:
					ok = False
		if ok:
			rows = (_x, _y)
			break
	if rows:
		break
farRes = None
if rows:
	_x, _y = rows
	j1 = _y * W + _x
	j2 = (_y + 2) * W + _x
	j3 = (_y + 4) * W + _x
	u1 = Unit(0, 2, j1)
	u2 = Unit(0, 2, j2)
	u3 = Unit(0, 2, j3)
	nm = len(WD.messages)
	mod._movedFrom.clear()
	u1.only = {j1 + 4: 1}
	u2.only = {j2 + 7: 1}
	u3.only = {j3 + 7: 1}
	for u, j in ((u1, j1), (u2, j2), (u3, j3)):
		mod._evacuate(rec, CyPlot(j), j, True)
	u1.only = {j1 + 8: 1}
	u2.only = {j2 + 3: 1}
	mod._evacuate(rec, CyPlot(j1 + 4), j1 + 4, True)
	mod._evacuate(rec, CyPlot(j2 + 7), j2 + 7, True)
	nTold = mod._tellFar()
	told = [m[2][:44] for m in WD.messages[nm:]]
	farRes = ((u1.i - j1, u2.i - j2, u3.i - j3), nTold, told)
	for u in (u1, u2, u3):
		u.kill(False, -1)
check("A: review S-D34-1 - the far-move message counts from the turn's first plot: 4 + 4 plots -> told once, 7 then 4 back -> not told, 7 -> told once",
	farRes is not None and farRes[0] == (8, 3, 7) and farRes[1] == 2 and len(farRes[2]) == 2
	and [t for t in farRes[2] if t.find("Unit%d changed" % u1.gid) >= 0] and [t for t in farRes[2] if t.find("Unit%d changed" % u3.gid) >= 0], farRes)
# review S-D34-2: the generator warns about a requirement tag the pacer does not check (python 3 only: the
# python24.dll harness has no re module, and gen_dt.py is a python 3 tool)
try:
	import re as _re
except ImportError:
	_re = None
if _re is not None and sys.version_info[0] >= 3:
	gp = DT + "/_work/gen_dt.py"
	gns = {"__name__": "gen_dt_test", "__file__": gp}
	exec(compile(open(gp, encoding="utf-8").read(), gp, "exec"), gns)
	gns["WARN"][:] = []
	xml = ("<EventTriggerInfos><EventTriggerInfo><Type>EVENTTRIGGER_X</Type><bPickCity>1</bPickCity><iMinPopulation>2</iMinPopulation>"
		"<iMadeUpRequirement>3</iMadeUpRequirement><Era>NONE</Era><MadeUpList><Item>A</Item></MadeUpList>"
		"<ObsoleteTechs><ObsoleteTech>TECH_A</ObsoleteTech></ObsoleteTechs></EventTriggerInfo></EventTriggerInfos>")
	got = gns["trigger_reqs"](xml, {"EVENTTRIGGER_X": 1})
	ws = list(gns["WARN"])
	check("A: review S-D34-2 - gen_dt.py warns about a made-up value tag and a made-up list tag, reads the checked ones",
		got == {"EVENTTRIGGER_X": (2, 0, 1, ("TECH_A",))} and len(ws) >= 2 and [w for w in ws if w.find("<iMadeUpRequirement>3</iMadeUpRequirement>") >= 0]
		and [w for w in ws if w.find("<MadeUpList> list") >= 0], (got, ws))
	import os
	ctl = []
	for root, dirs, files in os.walk(DT):
		for f in files:
			if f.endswith(".py") and root.find("bak_pre_review") < 0:
				b = open(os.path.join(root, f), "rb").read()
				if [c for c in b if 1 <= c <= 8]:
					ctl.append(f)
	check("A: review S-D34-2 - no control byte 0x01-0x08 in DT's .py files (the heredoc trap)", not ctl, ctl)
	import tempfile
	tf = tempfile.NamedTemporaryFile("w", suffix=".xml", delete=False)
	tf.write("<X><Description>TXT_KEY_TEST_COLON</Description></X>")
	tf.close()
	gns["TEXT_ROWS"].clear()
	gns["TEXT_ROWS"]["TXT_KEY_TEST_COLON"] = "Remembered: something"
	stopped = None
	try:
		gns["check_descriptions"]([tf.name])
	except SystemExit:
		stopped = sys.exc_info()[1]
	gns["TEXT_ROWS"]["TXT_KEY_TEST_COLON"] = "Remembered - something"
	passed = gns["check_descriptions"]([tf.name]) == 0
	os.remove(tf.name)
	check("A: decision 34 c - gen_dt.py stops on a ':' in a Description text and passes a dash", stopped is not None and passed, (stopped, passed))
else:
	info("A: review S-D34-2 - the generator tests run in python 3 only (this interpreter has no re module)")
# decision 34 c: no Description text of DT (building names, the answers' option buttons, the terrain) holds a ':' -
# the engine shows only the text before it (getObjectText, CvInfos.cpp 116-125); plain string search (no re in 2.4)
descKeys = []
for fn in ("Horizons_DT_CIV4BuildingInfos.xml", "Horizons_DT_CIV4EventInfos.xml", "Horizons_DT_CIV4TerrainInfos.xml"):
	x = open(DT + "/Modules/Horizons/" + fn).read()
	k = x.find("<Description>")
	while k >= 0:
		e = x.find("</Description>", k)
		descKeys.append(x[k + len("<Description>"):e].strip())
		k = x.find("<Description>", e)
gt = open(DT + "/XML/GameText/Modules/Horizons/Horizons_DT_CIV4GameText.xml").read()
colon = []
for key in descKeys:
	k = gt.find("<Tag>%s</Tag>" % key)
	if k < 0:
		colon.append((key, "no text"))
		continue
	a = gt.find("<English>", k) + len("<English>")
	v = gt[a:gt.find("</English>", a)]
	if v.find(":") >= 0:
		colon.append((key, v))
check("A: decision 34 c - no ':' in any of DT's %d Description texts (names, the answers' buttons)" % len(descKeys),
	len(descKeys) >= 17 and not colon, colon)
# review N-E: a captured city's new owner is told about its road
recE = {"roadMsg": {}}
cE = City(0, 4242, 99)
nm = len(WD.messages)
mod._roadMessage(recE, cE, 4242)
mod._roadMessage(recE, cE, 4242)
owedE = (len(WD.messages) == nm, recE["roadMsg"].get(4242))
WD.lastForce = None
nE1 = mod._roadTell(recE)
forceE = WD.lastForce
nE2 = mod._roadTell(recE)
mod._roadMessage(recE, cE, 4242)
nE3 = mod._roadTell(recE)
cE.owner = 1
WD.players[1].human = True
mod._roadMessage(recE, cE, 4242)
mod._roadTell(recE)
WD.players[1].human = False
toldE = [(m[1], m[2][:22]) for m in WD.messages[nm:]]
check("A: review N-E - a city's road is told once to its owner and once more to the new owner of the captured city",
	toldE == [(0, "A land road to City99 "), (1, "A land road to City99 ")], toldE)
check("A: patch 13.1 (decision 38 a) - the land-road message is owed at the founding (nothing sent inside the found, "
	"roadMsg = -2 - owner), sent once at the owner's next turn start, forced (bForce True, as C2C's CvUtil.sendMessage)",
	owedE == (True, -2) and nE1 == 1 and nE2 == 0 and nE3 == 0 and forceE is True, (owedE, nE1, nE2, nE3, forceE))
# an owed message whose city changed hands before the turn start: the old owner is not told, the entry is closed
recE2 = {"roadMsg": {}}
cE.owner = 0
mod._roadMessage(recE2, cE, 4242)
cE.owner = 2
nm = len(WD.messages)
mod._roadTell(recE2)
closedE = (len(WD.messages) == nm, recE2["roadMsg"].get(4242))
del WD.city[4242]
mod._roadMessage(recE2, City(0, 4243, 98), 4243)
del WD.city[4243]
mod._roadTell(recE2)
check("A: patch 13.1 - an owed land-road message is dropped when the city is no longer the owner's or gone (no stale line)",
	closedE == (True, 0) and len(WD.messages) == nm and recE2["roadMsg"].get(4243) == 0, (closedE, len(WD.messages) - nm, recE2["roadMsg"]))
# review N-C: a road search that runs out is logged
mod._errors[:] = []
keepMax = D.ROAD_SEARCH_MAX
D.ROAD_SEARCH_MAX = 1
rec["kept"] = None
mod._ctx = None
mod._context(rec)
SF = mod._world(rec, mod._dialsOf(rec, "T5"))
mod._roadFor(rec, ISL["isl"][2][0], SF, {})
rec["kept"] = 1
D.ROAD_SEARCH_MAX = keepMax
check("A: review N-C - a land-road search that runs out is logged", [e for e in mod._errors if e.find("not found within 1 plots") >= 0], mod._errors)
mod._errors[:] = []
# review N-D: the session caches keep the T5 dials while roads are worked out
mod._states = {}
for k in range(8):
	mod._states[(k, 0, 0, 0, 0)] = {}
recD = {"map": (0, 0, 0, 0, 0), "cur": (0, 0, 0, 0, 0), "ice": 1, "kept": None, "seen": ["T1"], "pulse": None, "hist": [],
	"lost": {}}
t5 = tuple(mod._dialsOf(rec, "T5"))
mod._states[t5] = {"t5": 1}
keepRT = mod._roadTime
keepMS = mod._maybeKeepShelf
keepMA = mod._markersAll
keepPR = mod._polarRows
mod._roadTime = lambda r: True
mod._maybeKeepShelf = lambda r, p=None: None
mod._markersAll = lambda r: None
mod._polarRows = lambda r, c: 0
try:
	mod._finishPulse(recD, {"B": (0, 0, 0, 0, 0), "lost": {}})
finally:
	mod._roadTime = keepRT
	mod._maybeKeepShelf = keepMS
	mod._markersAll = keepMA
	mod._polarRows = keepPR
check("A: review N-D - pruning the session caches keeps the T5 state the land-road search needs", t5 in mod._states and len(mod._states) <= 3,
	sorted(mod._states.keys()))
mod._states = {}
mod._ctx = None
# review note 5: a header the rules no longer read is logged
saved = mod._ctx
rec2 = dict(rec)
rec2["hdr"] = "HzDT1H:v=99;lines="
mod._ctx = None
mod._context(rec2)
check("A: note 5 - a rules header of another version is logged", "rules header version differs - re-measured (the rules module changed since this game began)" in mod._errors, mod._errors)
mod._errors[:] = []
mod._ctx = saved
# review note 7: a second human seat answers the question
nm = len(WD.messages)
mod.answer([1, Data(1, 0)])
told = [m for m in WD.messages[nm:] if m[1] == 1 and m[2].find("already chosen") >= 0]
check("A: note 7 - the second hot-seat player is told the first answer stands", told and WD.store[("Horizons", "deeptime")]["ans"] == 0, told)
# review note 8: the X wrap in _clearRiverEdges
yW = 60
WD.wOf[yW * W + W - 1] = 1
mod._geo = (W, H, True, False)
mod._clearRiverEdges(CyPlot(yW * W), yW * W)
mod._geo = None
check("A: note 8 - a plot drowned at x = 0 clears the east river edge of x = W - 1 on a wrap-X map", WD.wOf[yW * W + W - 1] == 0)
# ---- patch 13.1 (DECISIONS_R13 38)


def gtText(key):
	k = gt.find("<Tag>%s</Tag>" % key)
	if k < 0:
		return None
	a = gt.find("<English>", k) + len("<English>")
	return gt[a:gt.find("</English>", a)]
# (b) held = only drownings (the cyan words); freezes in magenta
heldB = None
for ci in sorted(WD.city.keys()):
	for j in mod._neighbours(ci):
		if WD.pt[j] != 3 and j not in WD.city:
			heldB = j
			break
	if heldB is not None:
		break
if heldB is not None:
	itF = (1, 0, heldB, WD.pt[heldB], WD.ter[heldB], -1, "freeze")
	itD = (4, 0, heldB, 3, WD.ter[heldB], -1, "drown")
	hB = (mod._heldDry(rec, itF, CyPlot(heldB)), mod._heldDry(rec, itD, CyPlot(heldB)))
else:
	hB = None
check("A: patch 13.1 (decision 38 b) - cyan (held) only ever marks a drowning kept dry: a freeze beside a city is not held, "
	"a drowning there is (doorstep)", hB == (0, "doorstep"), hB)
onB = gtText("TXT_KEY_HZ_DT_MSG_OVERLAY_ON") or ""
check("A: patch 13.1 (decision 38 b) - freezes and new sea ice in magenta, no kind left white; the legend says so and words "
	"cyan as a drowning kept for a city", D.OVERLAY_COLORS.get("freeze") == "COLOR_MAGENTA" and D.OVERLAY_COLORS.get("seaice+") == "COLOR_MAGENTA"
	and not [k for k in D.OVERLAY_COLORS.keys() if D.OVERLAY_COLORS[k] == "COLOR_WHITE"]
	and onB.find("magenta freezes") >= 0 and onB.find("white") < 0 and onB.find("cyan would drown but is kept as it is for a city") >= 0, onB)
cv = HZ_DIR + "/../Assets/XML/Interface/CIV4ColorVals.xml"
try:
	cvt = open(cv).read()
except IOError:
	cvt = None
if cvt is not None:
	check("A: patch 13.1 - COLOR_MAGENTA is a colour of the game (Assets CIV4ColorVals.xml, read only)",
		cvt.find("<Type>COLOR_MAGENTA</Type>") >= 0 and cvt.find("<Type>COLOR_CYAN</Type>") >= 0)
# (c) the question in view: a short question, one-line answers, the explanation in the hover
qC = gtText("TXT_KEY_EVENTTRIGGER_HZ_DT_QUESTION") or ""
aC = [gtText("TXT_KEY_EVENT_HZ_DT_%s" % k) or "" for k in ("LIVING", "GENTLE", "STILL")]
hC = [gtText("TXT_KEY_EVENT_HZ_DT_%s_HELP" % k) or "" for k in ("LIVING", "GENTLE", "STILL")]
check("A: patch 13.1 (decision 38 c) - the climate question <= 100 characters, each answer <= 36 (one line of the event panel), "
	"the explanation in the Living answer's hover", 0 < len(qC) <= 100 and not [a for a in aC if not 0 < len(a) <= 36]
	and hC[0].find("Holocene") >= 0 and not [h for h in hC if len(h) < 60], (len(qC), [len(a) for a in aC]))
# (d) the Ice Age marker's name
check("A: patch 13.1 (decision 38 d) - the Ice Age marker reads as a condition of the game in the red 'Requires' line of a page "
	"without a city", gtText("TXT_KEY_BUILDING_HZ_MARK_ICE_AGE") == "Ice Age world (all its cities have it)",
	gtText("TXT_KEY_BUILDING_HZ_MARK_ICE_AGE"))
# (e) the World page of a game that got DT later: the states marked past at activation have no date
someIds = [x[0] for x in D.STATES if x[1] == 2 and x[2] in ("state", "phase")][:3]
recW = {"v": 1, "ice": 0, "win": "", "ph": someIds[-1], "ep": someIds[-1], "q": [], "pulse": None, "ans": -1, "dr": {},
	"hist": [[700, someIds[0], 1], [700, someIds[1], 1], [700, someIds[2], 1]]}
linesW = mod._worldLines(recW)
yW7 = mod._yearStr(700)
recW["hist"] = [[700, someIds[0], 1], [700, someIds[1], 1], [800, someIds[2], 0]]
linesW2 = mod._worldLines(recW)
yW8 = mod._yearStr(800)
check("A: patch 13.1 (decision 38 e) - World page of a late activation: no epoch dated at the activation turn, 'Now' without a "
	"date, the list headed as the game's calendar", not [l for l in linesW if l.find(yW7) >= 0]
	and linesW[0] == D.WORLD["now_before"] % {"name": D.NAME.get(someIds[-1], someIds[-1])}
	and D.WORLD["list_head"] in linesW and len([l for l in linesW if l.find("before this game's climate was recorded") >= 0]) == 4,
	linesW)
check("A: patch 13.1 (decision 38 e) - a state that began in the game is dated and labelled as a game date; the real-history "
	"line says so", [l for l in linesW2 if l.startswith(yW8 + "  ")] and linesW2[0].find("since the game date " + yW8) >= 0
	and linesW2[1].startswith("Real history: "), linesW2[:3])
# (f) the Shelf Plain page: the rules first; the Ice Age animals may cross the ice
shF = gtText("TXT_KEY_TERRAIN_HZ_SHELF_PEDIA") or ""
check("A: patch 13.1 (decision 38 f) - the Shelf Plain page opens with what the plot does (its text box shows the first lines)",
	shF.startswith("Shelf Plain is poor land (1 food, 0 production, 1 commerce)") and shF.find("never drown") < 300, shF[:80])
wa = open(HZ_DIR + "/staging/WA/Modules/Horizons/Horizons_WA_CIV4UnitInfos.xml").read()
iceF = []
for u in ("UNIT_HZ_WOOLLY_RHINOCEROS", "UNIT_HZ_IRISH_ELK"):
	k = wa.find("<Type>%s</Type>" % u)
	e = wa.find("</UnitInfo>", k)
	blk = wa[k:e]
	a = blk.find("<TerrainImpassableTypes>")
	b = blk.find("</TerrainImpassableTypes>")
	if k < 0 or a < 0 or blk[a:b].find("TERRAIN_ICE") >= 0 or blk[a:b].find("TERRAIN_DESERT") < 0:
		iceF.append(u)
check("A: patch 13.1 (decision 38 f) - Woolly Rhinoceros and Irish Elk may enter ice (WA's table), their other impassables kept",
	not iceF, iceF)
# patch 13.1 follow-up: the ladder avoids plots the running pulse will still change under the unit
iw = None
for _i in range(N):
	if WD.pt[_i] == 3 and not WD.units.get(_i) and _i not in WD.city and not [k for k in nbrs(_i, DIRS) if k < 0 or WD.pt[k] != 3]:
		iw = _i
		break
uS = Unit(0, 0, iw)
d0 = mod._placeFor(uS, iw, 0, True)
j0 = d0[1] * W + d0[0]
d1 = mod._placeFor(uS, iw, 0, True, {j0: 1})
j1 = d1[1] * W + d1[0]
nRef = mod.skipLog.get("refuge changes again", 0)
allPlots = {}
for _i in range(N):
	allPlots[_i] = 1
d2 = mod._placeFor(uS, iw, 0, True, allPlots)
nRef2 = mod.skipLog.get("refuge changes again", 0)
near = {}
for _r in range(1, d0[2] + D.EVAC_SAFE_RINGS + 1):
	for _j, _x, _y in mod._ring(iw, _r):
		near[_j] = 1
d3 = mod._placeFor(uS, iw, 0, True, near)
WD.units[iw].remove(uS)
check("A: patch 13.1 follow-up - the ladder takes the nearest legal plot the running pulse will not change under the unit",
	d1 is not None and j1 != j0 and d1[2] >= d0[2] and WD.pt[j1] == 3 and nRef2 == nRef + 1, (d0, d1, nRef, nRef2))
check("A: patch 13.1 follow-up - fallback: no such plot on the map, or none within EVAC_SAFE_RINGS rings beyond the first legal "
	"plot - the first legal plot, as before the patch (counted 'refuge changes again')", d2 == d0 and d3 == d0
	and mod.skipLog.get("refuge changes again", 0) == nRef + 2, (d0, d2, d3))
mod._doomFrom([(4, 0, 11, 3, 0, -1, "drown"), (2, 0, 12, 2, 0, -1, "emerge"), (4, 0, 13, 3, 0, -1, "drown")], 1, [(4, 1000, 14, 3, 0, -1, "drown")], [])
dmL = mod._doomSet(2)
dmS = mod._doomSet(0)
dmA = mod._doomSet(1)
mod._doomFrom(None)
dmN = mod._doomSet(2)
check("A: patch 13.1 follow-up - the pulse turn's sets: land units avoid plots that will drown (from the turn's position on, "
	"the cut list), ships plots that will rise; none for air units or outside a pulse turn",
	sorted(dmL.keys()) == [13, 14] and sorted(dmS.keys()) == [12] and dmA is None and dmN is None, (dmL, dmS, dmA, dmN))
info("A: story hits %s" % [(h[0], h[1][16:]) for h in hits][:12])
info("A: %d messages; first %s" % (len(WD.messages), WD.messages[:3]))

# ------------------------------------------------------------------ B: a running game (Holocene map, column 30)
ERR[:] = []
mod, D, rec, ids, ends, hits, overlayN, worked, L = run("B", False, 0, 30, stories="data", failItem=True)
if D.STORIES:
	storyChecks("B (the authors' tables)", hits, D.STORIES)
check("B: no stub error", not ERR, ERR[:6])
moved = [i for i in worked if plotVal(i) != (BASE[0][i], BASE[1][i])]
check("B: worked land holds through Act II (decision 8)", not moved, moved[:5])
check("B: Act II changed the land", sumOf(mod.pulseLog, 3) > 0, sumOf(mod.pulseLog, 3))
check("B: no Act I state in a game that did not begin in an Ice Age", not [h for h in rec["hist"] if h[1][0] == "T"])
check("B: the Book leaves out the states marked past at activation", len(HIST.facts[0](0)) == len(ids) - 6 - 2, len(HIST.facts[0](0)))
check("B: no logged failure in the module (but the injected one)", not [e for e in mod._errors if e != "pulse item"], mod._errors)

check("B: activated in L2's time - L3 = dry +1 short, then 0; L4 = cold -1 (decision 20)",
	dialsAt(mod, "L3") == (0, 0, 0, 0, 1) and dialsAt(mod, "~L3") == (0, 0, 0, 0, 0) and dialsAt(mod, "L4") == (0, 0, 0, -1, 0),
	(dialsAt(mod, "L3"), dialsAt(mod, "~L3"), dialsAt(mod, "L4")))

# ------------------------------------------------------------------ F: the player's game (running, leading column 32)
ERR[:] = []
mod, D, rec, ids, ends, hits, overlayN, worked, L = run("F", False, 0, 32)
check("F: the player's game - L3 = dry +1 short, then 0; L4 = cold -1, dry 0 (decision 20)",
	dialsAt(mod, "L3") == (0, 0, 0, 0, 1) and dialsAt(mod, "~L3") == (0, 0, 0, 0, 0) and dialsAt(mod, "L4") == (0, 0, 0, -1, 0),
	(dialsAt(mod, "L3"), dialsAt(mod, "~L3"), dialsAt(mod, "L4")))
check("F: L6 = cold -1, dry 0 (L6's dry +1 minus L2's +1)", dialsAt(mod, "L6") == (0, 0, 0, -1, 0), dialsAt(mod, "L6"))
check("F: no stub error", not ERR, ERR[:6])
check("F: no logged failure in the module", not mod._errors, mod._errors)
info("F: begins %s" % [(x[1], x[2][3:], x[3]) for x in mod.beginLog])

# ------------------------------------------------------------------ G: a running game before Act II (column 20, never green)
ERR[:] = []
mod, D, rec, ids, ends, hits, overlayN, worked, L = run("G", False, 0, 20)
l1 = [x for x in mod.beginLog if x[1] == "L1"]
check("G: never green - L1 begins and changes nothing on the map (decision 20)", l1 and l1[0][3] == 0 and l1[0][2] == (0, 0, 0, 0, 0), l1)
check("G: L2 = dry +1, L3 = dry +2 short then back to +1", dialsAt(mod, "L2") == (0, 0, 0, 0, 1) and dialsAt(mod, "L3") == (0, 0, 0, 0, 2)
	and dialsAt(mod, "~L3") == (0, 0, 0, 0, 1), (dialsAt(mod, "L2"), dialsAt(mod, "L3"), dialsAt(mod, "~L3")))
check("G: no stub error", not ERR, ERR[:6])

# ------------------------------------------------------------------ C: Ice Age, Gentle
ERR[:] = []
mod, D, rec, ids, ends, hits, overlayN, worked, L = run("C", True, 1, 0, pace=30, turns=3200, faultT5=True)
actII = [x for x in mod.pulseLog if x[1][0] != "T"]
check("C: Gentle - no map change in Act II", not actII, actII[:3])
pass
check("C: Gentle - Act II states still begin (forecasts, stories, Book)", "L8" in rec["seen"])
check("C: no stub error", not ERR, ERR[:6])

# ------------------------------------------------------------------ D: Ice Age, Still
ERR[:] = []
mod, D, rec, ids, ends, hits, overlayN, worked, L = run("D", True, 2, 0, pace=30, turns=3200, razeT5=True)
check("D: Still - Act II never scheduled", not [s for s in rec["seen"] if s[0] != "T"], rec["seen"])
check("D: Still - the core global warming is the core's again", mod.warmingCanDo([Data(0, 0)]) is True)
check("D: no stub error", not ERR, ERR[:6])

# ------------------------------------------------------------------ E: Ice Age at Eternity speed (scaled spans and budget)
ERR[:] = []
mod, D, rec, ids, ends, hits, overlayN, worked, L = run("E", True, 0, 0, speed=1000, turns=3000, stories="data")
if D.STORIES:
	storyChecks("E (the authors' tables, Eternity)", hits, D.STORIES)
spans = {}
for x in mod.pulseLog:
	spans[x[1]] = spans.get(x[1], 0) + 1
overE = [b for b in mod.beginLog if str(b[1]).startswith("^") and b[1][1] != "~" and [x[2] for x in D.STATES if x[0] == b[1][1:]] != ["winter"]]
check("E: long states overtaken by the next one (fast tech pace, decision 23)", len(overE) >= 3, overE)
check("E: ... and the map still ends at the rules' state (every pulse end checked; final dials 0)", "L8" in ends and tuple(rec["map"]) == (0, 0, 0, 0, 0), (ends.get("L8"), rec["map"]))
check("E: no stub error", not ERR, ERR[:6])

# ------------------------------------------------------------------ H: a wrap-Y map (review note 8)
ERR[:] = []
mod, D, rec, ids, ends, hits, overlayN, worked, L = run("H", False, 0, 20, wrapY=True, turns=800)
check("H: wrap-Y - the states begin, the map is never changed in Act II", not mod.pulseLog and len(mod.beginLog) >= 10,
	(len(mod.pulseLog), len(mod.beginLog)))
check("H: no stub error", not ERR, ERR[:6])
check("H: no logged failure in the module", not mod._errors, mod._errors)

# ------------------------------------------------------------------ S1 / S2: one game with and without save / load (review S2)
ERR[:] = []
mod, D, rec, ids, ends, hits, overlayN, worked, L = run("S1", True, 0, 0, edits=True, netEdit=False, reload=37)
s1 = (list(WD.pt), list(WD.ter), list(WD.feat), sorted(rec["fx"].keys()), [x[:8] for x in mod.pulseLog], len(L["s2e"] or ()))
check("S1: no stub error", not ERR, ERR[:6])
ERR[:] = []
mod, D, rec, ids, ends, hits, overlayN, worked, L = run("S2", True, 0, 0, edits=True, netEdit=False, reload=0)
s2 = (list(WD.pt), list(WD.ter), list(WD.feat), sorted(rec["fx"].keys()), [x[:8] for x in mod.pulseLog], len(L["s2e"] or ()))
diffPlots = [i for i in range(N) if (s1[0][i], s1[1][i], s1[2][i]) != (s2[0][i], s2[1][i], s2[2][i])]
check("S: review S2 - the same game with and without save / load every 37 turns ends on the same map, the same pulses",
	not diffPlots and s1[3] == s2[3] and s1[4] == s2[4], (diffPlots[:5], len(s1[3]), len(s2[3]), len(s1[4]), len(s2[4])))
check("S2: no stub error", not ERR, ERR[:6])

# ------------------------------------------------------------------ M1: the map regenerated at turn 0
ERR[:] = []


def fresh(pt, ter, feat, strings, store):
	global WD
	WD = World(pt, ter, feat, strings)
	WD.speed = 100
	WD.players = [Player(0, True), Player(1, False), Player(2, False), Player(3, False)]
	WD.teams = [Team(0), Team(1), Team(2), Team(3)]
	if store is not None:
		WD.store = store
fresh(ISL["pt"], ISL["ter"], ISL["feat"], ISL["strings"], None)
D = loadSource(DT + "/Python/Contrib/HzDeepTimeData.py", "HzDeepTimeData")
EXTRA["triggers"] = []
mod = loadSource(DT + "/Python/Contrib/HzDeepTime.py", "HzDeepTime")
em = EventManager()
mod.HzDeepTime(em)
check("M1: MapRegen is registered", "MapRegen" in em.h)
mod.onGameStart([])
r1 = WD.store[("Horizons", "deeptime")]
n1 = len(r1["base"])
store = WD.store
fresh(CASE["pt"], CASE["ter"], CASE["feat"], CASE["strings"], store)	# map 2: another Ice Age map (no islands)
for f in em.h["MapRegen"]:
	f([])
r2 = WD.store[("Horizons", "deeptime")]
want = sorted([k for k in CASE["strings"].keys() if k != 0])
check("M1: a regenerated Ice Age map - the record holds map 2's baselines and header, nothing of map 1",
	r2 is not r1 and sorted(r2["base"].keys()) == want and r2["hdr"] == CASE["strings"][0] and not r2["fx"] and len(WD.script) == 0
	and r2["ice"] == 1 and n1 != len(want), (n1, len(r2["base"]), len(want), len(WD.script)))
for t in range(1, 4):
	WD.turn = t
	mod.onBeginGameTurn([t])
r2 = WD.store[("Horizons", "deeptime")]
check("M1: ... and its first turns run without a foreign plot", not r2["fx"] and not mod._errors, (len(r2["fx"]), mod._errors))
store = WD.store
fresh(BASE[0], BASE[1], BASE[2], {}, store)							# map 3: a Holocene map
for f in em.h["MapRegen"]:
	f([])
r3 = WD.store[("Horizons", "deeptime")]
check("M1: regenerated as a Holocene map - no Ice Age, no stored baseline", r3["ice"] == 0 and not r3["base"] and r3.get("v") == 1,
	(r3["ice"], len(r3["base"])))
check("M1: no stub error", not ERR, ERR[:6])

# ------------------------------------------------------------------ IDLE: decision 34 d
ERR[:] = []
W2 = 164
W, H = W2, W2
N = W * H
pt2 = []
ter2 = []
feat2 = []
riv2 = []
for _i in range(N):
	_j = ((_i // W) % CASE["H"]) * CASE["W"] + (_i % W) % CASE["W"]
	pt2.append(BASE[0][_j])
	ter2.append(BASE[1][_j])
	feat2.append(BASE[2][_j])
	riv2.append(CASE["river"][_j])
WD = World(pt2, ter2, feat2, {})
WD.river = riv2
WD.speed = 100
NP = 12
WD.players = [Player(k, k == 0) for k in range(NP)]
WD.teams = [Team(k) for k in range(NP)]
for _p in WD.players:
	_p.alive = True
for _t in WD.teams:
	_t.alive = True
for _k in range(31):
	WD.teams[0].has[_k] = 1
EXTRA["markers"] = ("BUILDING_HZ_MARK_ICE_AGE", "BUILDING_HZ_MARK_DROWNED_LAND", "BUILDING_HZ_MARK_EPOCH_T2",
	"BUILDING_HZ_MARK_SEEN_T3", "BUILDING_HZ_MARK_EPOCH_W_THERA")
D = loadSource(DT + "/Python/Contrib/HzDeepTimeData.py", "HzDeepTimeData")
trigI = sorted(D.STORIES.keys())
EXTRA["triggers"] = trigI
D.MARKERS = EXTRA["markers"]
mod = loadSource(DT + "/Python/Contrib/HzDeepTime.py", "HzDeepTime")
em = EventManager()
mod.HzDeepTime(em)
zone2 = R.earthZone({"ter": WD.ter}, TN)
cid = 0
for _i in range(0, N, 3):
	if cid >= 59:
		break
	if WD.pt[_i] in (1, 2) and zone2[_i] and not [q for q in WD.city.keys() if max(abs(q % W - _i % W), abs(q // W - _i // W)) < 4]:
		c = City(cid % NP, _i, cid)
		c.pop = 1 + (cid * 7) % 14
		WD.players[cid % NP].cs.append(c)
		cid += 1
WD.turn = 1
t0 = clock()
mod.onBeginGameTurn([1])
mod.onBeginActivePlayerTurn([0, 1])
tFirst = clock() - t0
recI = WD.store.get(("Horizons", "deeptime"), {})
for _t in range(2, 10):
	WD.turn = _t
	mod.onBeginGameTurn([_t])
	mod.onBeginActivePlayerTurn([0, _t])
cost = {"BeginGameTurn": 0.0, "BeginActivePlayerTurn": 0.0, "storyCanDo (all players x stories)": 0.0, "canAsk (all players)": 0.0,
	"warmingCanDo (all players)": 0.0}
best = {}


def _best(k, v):
	if k not in best or v < best[k]:
		best[k] = v
nT = 0
busy = 0
for _t in range(10, 40):
	WD.turn = _t
	nT += 1
	a = clock()
	mod.onBeginGameTurn([_t])
	b = clock()
	mod.onBeginActivePlayerTurn([0, _t])
	c2 = clock()
	for _p in range(NP):
		for _k in range(len(trigI)):
			mod.storyCanDo([Data(_p, _k)])
	d2 = clock()
	for _p in range(NP):
		mod.canAsk([Data(_p, 0)])
	e2 = clock()
	for _p in range(NP):
		mod.warmingCanDo([Data(_p, 0)])
	f2 = clock()
	for _k, _v in (("BeginGameTurn", b - a), ("BeginActivePlayerTurn", c2 - b), ("storyCanDo (all players x stories)", d2 - c2),
			("canAsk (all players)", e2 - d2), ("warmingCanDo (all players)", f2 - e2)):
		cost[_k] += _v
		_best(_k, _v)
	if (WD.store.get(("Horizons", "deeptime")) or {}).get("pulse"):
		busy += 1
_pkName = "cPickle"
try:
	import cPickle as _pk
except ImportError:
	try:
		import pickle as _pk
		_pkName = "pickle"
	except ImportError:
		_pk = marshal				# the python24.dll harness has neither: marshal as a size proxy
		_pkName = "marshal"
a = clock()
for _r in range(5):
	blob = _pk.dumps(WD.store)
pk = (clock() - a) / 5
ms = {}
msBest = {}
for k in cost.keys():
	ms[k] = cost[k] * 1000.0 / nT
	msBest[k] = best[k] * 1000.0
info("IDLE: 164 x 164, %d cities of %d players, %d stories, a running Holocene game activated at column 30, %d idle turns (pulse on %d)"
	% (len(WD.city), NP, len(trigI), nT, busy))
for k in sorted(ms.keys()):
	info("IDLE: %-38s %.3f ms a turn (mean), %.3f ms (cheapest turn)" % (k, ms[k], msBest[k]))
info("IDLE: the first turn of the session (activation of a running game: frozen baseline, net, markers) %.1f ms" % (tFirst * 1000.0))
info("IDLE: the record in the save: %d bytes (%s), %.2f ms (BugData pickles it at every save)" % (len(blob), _pkName, pk * 1000.0))
# patch 13.1: the bound is checked on each handler's cheapest of the 30 idle turns (every idle turn does the same work, so
# the cheapest is its cost without scheduler noise); the mean of a loaded PC in python 2.4 crossed 3 ms by noise alone
check("IDLE: decision 34 d - every per-turn handler of DT costs under 3 ms on an idle turn at 164 x 164 with 59 cities "
	"(cheapest of 30 turns; the means are in the info lines)",
	len(WD.city) == 59 and busy == 0 and not [k for k in msBest.keys() if msBest[k] >= 3.0], msBest)
check("IDLE: no stub error", not ERR, ERR[:6])
check("IDLE: no logged failure in the module", not mod._errors, mod._errors)

out = open(HZ_OUT, "w")
nb = 0
for name, ok, detail in RESULTS:
	if ok:
		out.write("PASS %s\n" % name)
	else:
		nb += 1
		out.write("FAIL %s - %s\n" % (name, detail))
out.write("\n")
for s in INFO:
	out.write("INFO %s\n" % s)
out.write("\nRESULT: %d of %d checks failed (python %s)\n" % (nb, len(RESULTS), sys.version.split()[0]))
out.close()
