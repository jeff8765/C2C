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
# column 30); C = Ice Age, Gentle; D = Ice Age, Still.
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


class Unit(object):
	def __init__(self, owner, domain, i, animal=False):
		self.owner = owner
		self.domain = domain
		self.i = i
		self.animal = animal
		self.cargo = []
		self.transport = None
		self.dead = False
		GID[0] += 1
		self.gid = GID[0]
		WD.units.setdefault(i, []).append(self)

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

	def _move(self, i):
		WD.units[self.i].remove(self)
		self.i = i
		WD.units.setdefault(i, []).append(self)

	def setXY(self, x, y, bGroup, bUpdate, bShow):
		if len([v for v in (bGroup, bUpdate, bShow) if v is True or v is False]) != 3:
			err("setXY flags not bools")
		i = y * W + x
		if (WD.pt[i] == 3) != (self.domain == 0) and i not in WD.city:
			err("setXY to a plot of the wrong domain: unit domain %d plot %d" % (self.domain, i))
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
		WD.city[i] = self

	def getOwner(self):
		return self.owner

	def getID(self):
		return self.cid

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
		# hzMoveUnitsOff: a unit that cannot stay goes to an adjacent plot of its domain, else dies
		for u in list(WD.units.get(i, [])):
			if u.transport is not None:
				continue
			if (u.domain == 0) != (WD.pt[i] == 3):
				dest = -1
				for k in nbrs(i, DIRS):
					if k >= 0 and (WD.pt[k] == 3) == (u.domain == 0):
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


class CyMap(object):
	def getGridWidth(self):
		return W

	def getGridHeight(self):
		return H

	def isWrapX(self):
		return False

	def isWrapY(self):
		return False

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


class Player(object):
	def __init__(self, i, human):
		self.i = i
		self.human = human
		self.cs = []

	def isAlive(self):
		return self.i < 2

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
		return 4

	def getTeam(self, i):
		return WD.teams[i]

	def getPlayer(self, i):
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
			"WidgetTypes", "FontTypes", "CyGlobalContext", "CyTranslator", "CyInterface", "CyEngine"):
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

	def setLabel(self, *a):
		self.calls.append(("label", a[0]))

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

# ------------------------------------------------------------------ one run


def run(tag, ice, answer, startCol, speed=100, turns=1200, stories=None, pace=6):
	global WD
	t0 = clock()
	if ice:
		WD = World(CASE["pt"], CASE["ter"], CASE["feat"], CASE["strings"])
	else:
		WD = World(BASE[0], BASE[1], BASE[2], {})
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
	for k in CASE["strings"].keys():
		v = R.unpackPlot(CASE["strings"][k])
		if v is not None and v[6] > 0 and WD.pt[k] != 3:
			shelf.append(k)
	shelf.sort()
	landChanged = []
	for k in CASE["strings"].keys():
		v = R.unpackPlot(CASE["strings"][k])
		if v is not None and v[0] != 3 and WD.pt[k] != 3 and WD.pt[k] != 0:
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
			if WD.pt[i] in (1, 2) and i not in shelfSet and TN[WD.ter[i]] != "TERRAIN_HZ_SHELF":
				ns = len([j for j in nbrs(i, DIRS) if j in shelfSet])
				if ns >= 3:
					beside.append(i)
		ctx0 = None
		lakeSide = -1
		if True:
			# a salt flat that the green dial turns into a lake at T3: a city on a land plot beside it
			tmp = loadSource(DT + "/Python/Contrib/HzDeepTimeData.py", "HzDeepTimeData")
			grid = {"W": W, "H": H, "wrapX": 0, "wrapY": 0, "pt": list(BASE[0]), "ter": list(BASE[1]), "feat": list(BASE[2]),
				"river": list(CASE["river"])}
			grid["zone"] = R.earthZone(grid, TN)
			stored = {}
			for k in CASE["strings"].keys():
				v = R.unpackPlot(CASE["strings"][k])
				if v is not None:
					stored[k] = v
			ctx0 = R.prepare(grid, TN, FN, None, None, CASE["oceanMin"], R.unpackHeader(CASE["strings"][0]), stored, None)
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
	free = [i for i in range(N) if WD.pt[i] in (1, 2) and i not in CASE["strings"] and i not in nearCity
		and TN[WD.ter[i]] in ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_TUNDRA", "TERRAIN_DESERT")]
	netPlots = [free[len(free) // 7], free[len(free) // 2], free[(6 * len(free)) // 7]]
	for i in netPlots:
		WD.ter[i] = SHELF
	# decision 27: a stored shelf plot that the start normaliser made grassland - never drowns, left alone
	conv = -1
	if ice:
		for k in sorted(CASE["strings"].keys()):
			v = R.unpackPlot(CASE["strings"][k])
			if v is not None and v[6] > 0 and WD.pt[k] in (1, 2) and WD.ter[k] == SHELF and k not in nearCity \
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
		check(tag + ": strings moved into the record and cleared", len(WD.script) == 0 and len(rec["base"]) == len(CASE["strings"]) - 1,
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
	for t in range(1, turns):
		WD.turn = t
		recNow = WD.store.get(("Horizons", "deeptime"))
		Pn = recNow and recNow.get("pulse")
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
					storyHits.append((t, trig[k], mod.hzDeepTimeIs(stories[trig[k]][0]), list(rec["seen"])))
		for i in cityPlots.keys():
			if (WD.pt[i], WD.ter[i], WD.feat[i]) != cityPlots[i]:
				cityTouched += 1
		unitCheck()
		if WD.stale:
			err("areas stale at the end of turn %d" % t)
		if overlayN < 0 and rec["q"] and rec["pulse"] is None and t > 3:
			overlayN = mod.overlay(True)
			mod.overlay(False)
		p = rec["pulse"]
		ended = [x for x in mod.pulseLog if x[0] == t and x[7]]
		if ended:
			prevPulse = ended[-1][1]
			ends[prevPulse] = t
			S = mod._world(rec, tuple(rec["map"]))
			bad = explainedMismatch(mod, rec, S, "%s after %s (turn %d)" % (tag, prevPulse, t), cityPlots)
			check("%s: map = the rules' state after %s, except city / held / foreign plots" % (tag, prevPulse), not bad, bad[:5])
			if prevPulse == "T3" and razedAt > 0:
				# the razed city's doorstep rejoined at the next pulse: it matches the rules' state now
				ri = special["raze"]
				stuck = [j for j in nbrs(ri, DIRS) if j >= 0 and WD.pt[j] != R.target(mod._ctx, S, j)[0]
					and not [k for k in nbrs(j, DIRS) if k in WD.city]]
				check(tag + ": a razed city's doorstep rejoins at the next pulse", not stuck, stuck)
				info("%s: city razed at turn %d (after T2)" % (tag, razedAt))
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
		if t % 37 == 0:
			if t == 37:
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
		check(tag + ": ICE_AGE marker in every city", len([c for p in WD.players for c in p.cs if c.b.get(3)]) == len(picks))
		shipOk = [u for u in units if u.domain == 0 and not u.dead and WD.feat[u.i] >= 0 and FN[WD.feat[u.i]] == "FEATURE_ICE"]
		check(tag + ": no ship left on sea ice", not shipOk)
		if stack:
			moved = [x for x in WD.setxy if x[0] in stack]
			check(tag + ": a stack moved off sea ice - every member moved itself, to one plot, in one group (bench A2 Q3)",
				len(moved) == 3 and not [x for x in moved if not x[2]] and len(dict([(u.i, 1) for u in stack])) == 1
				and len(dict([(u.gid, 1) for u in stack])) == 1,
				[(u.i, u.gid) for u in stack])
		else:
			info("%s: no sea-ice plot for the stack" % tag)
	check(tag + ": the calendar ran out (queue empty, no pulse)", lastQ > 0, "ended turn %d" % lastQ)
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
check("A: SEEN_T3 marker in every city", len([c for p in WD.players for c in p.cs if c.b.get(6)]) == len(L["picks"]))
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
info("A: story hits %s" % [(h[0], h[1][16:]) for h in hits][:12])
info("A: %d messages; first %s" % (len(WD.messages), WD.messages[:3]))

# ------------------------------------------------------------------ B: a running game (Holocene map, column 30)
ERR[:] = []
mod, D, rec, ids, ends, hits, overlayN, worked, L = run("B", False, 0, 30, stories="data")
if D.STORIES:
	storyChecks("B (the authors' tables)", hits, D.STORIES)
check("B: no stub error", not ERR, ERR[:6])
moved = [i for i in worked if plotVal(i) != (BASE[0][i], BASE[1][i])]
check("B: worked land holds through Act II (decision 8)", not moved, moved[:5])
check("B: Act II changed the land", sumOf(mod.pulseLog, 3) > 0, sumOf(mod.pulseLog, 3))
check("B: no Act I state in a game that did not begin in an Ice Age", not [h for h in rec["hist"] if h[1][0] == "T"])
check("B: the Book leaves out the states marked past at activation", len(HIST.facts[0](0)) == len(ids) - 6 - 2, len(HIST.facts[0](0)))
check("B: no logged failure in the module", not mod._errors, mod._errors)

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
mod, D, rec, ids, ends, hits, overlayN, worked, L = run("C", True, 1, 0, pace=30, turns=3200)
actII = [x for x in mod.pulseLog if x[1][0] != "T"]
check("C: Gentle - no map change in Act II", not actII, actII[:3])
pass
check("C: Gentle - Act II states still begin (forecasts, stories, Book)", "L8" in rec["seen"])
check("C: no stub error", not ERR, ERR[:6])

# ------------------------------------------------------------------ D: Ice Age, Still
ERR[:] = []
mod, D, rec, ids, ends, hits, overlayN, worked, L = run("D", True, 2, 0, pace=30, turns=3200)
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
