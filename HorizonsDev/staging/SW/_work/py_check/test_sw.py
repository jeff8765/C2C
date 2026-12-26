# Tests of batch SW (round 16): HzSunward.py + HzSunwardData.py against a STRICT fake engine. Runs inside the game's
# own interpreter (python24.dll, Python 2.4.1, no standard library), the game NOT started:
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <SW>\_work\py_check\run_py24.ps1
#       -Script <SW>\_work\py_check\test_sw.py -Dir <SW> -Out <SW>\_work\py_check\out_py24.txt
# The fake classes have ONLY the methods the module may call, with the engine's argument counts (a wrong call raises,
# the module logs it, and the tests check the module's error list). Engine calls are counted. The module under test is
# staging\SW\Python\Contrib\HzSunward.py with the REAL staged HzSunwardData.py and the REAL generated GameText file
# (every key the module asks for must be there). Model: content\r15\staging\LV\_work\py_check\test_lv.py.
import sys

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]

SW = HZ_DIR
PY = SW + '/Python/Contrib'
RESULTS = []
ModuleType = type(sys)


def check(name, ok, detail=""):
	RESULTS.append((name, bool(ok), str(detail)))


def read(path):
	f = open(path, 'rb')
	data = f.read()
	f.close()
	return data.replace('\r\n', '\n')


class Sink:
	def __init__(self):
		self.lines = []

	def write(self, s):
		self.lines.append(s)

ERR = Sink()
OUT = Sink()
sys.stderr = ERR
sys.stdout = OUT

# ------------------------------------------------------------------ call counting
CALLS = [0]
RAISE = {}


def counted(cls):
	for name in list(cls.__dict__.keys()):
		fn = cls.__dict__[name]
		if name.startswith('_') or not callable(fn):
			continue

		def make(fn, name):
			def w(*a):
				CALLS[0] = CALLS[0] + 1
				if name in RAISE:
					raise RAISE[name]("fake failure in " + name)
				return fn(*a)
			return w
		setattr(cls, name, make(fn, name))
	return cls


def load(name, path):
	m = ModuleType(name)
	m.__file__ = path
	sys.modules[name] = m
	exec(compile(read(path), path, "exec"), m.__dict__)
	return m


class Enum:
	pass

ext = ModuleType("CvPythonExtensions")
sys.modules["CvPythonExtensions"] = ext
D = load("HzSunwardData", PY + "/HzSunwardData.py")
CONST = {}
for _k in dir(D):
	if _k.isupper():
		CONST[_k] = getattr(D, _k)


# r20 (2026-12-13): the round-16 sections below test the rules as they were installed (rivals with gold alone, caps
# 15 / 45, no Coordinator stand-in); section R20 at the end restores the staged values and tests the new rules.
R20CONST = {}
for _k, _v in (("AI_PERIOD", 6), ("AI_GOLD_PERCENT", 10), ("AI_MAX_SHARE", 15), ("AI_TOTAL_SHARE", 45),
		("AI_BUY_MULT", 1), ("AI_MASS", 0), ("AI_COORD", 0)):
	R20CONST[_k] = CONST[_k]
	CONST[_k] = _v
	setattr(D, _k, _v)


def restoreConst():
	for k, v in CONST.items():
		setattr(D, k, v)

TEXTKEYS = {}
for part in read(SW + '/XML/GameText/Modules/Horizons/Horizons_SW_CIV4GameText.xml').split('<Tag>')[1:]:
	TEXTKEYS[part.split('</Tag>')[0]] = 1
BADKEYS = []

# ------------------------------------------------------------------ infos


class Info:
	def __init__(self, sType):
		self.t = sType

	def getType(self):
		return self.t

	def getProductionCost(self):		# r20: the Coordinator stand-in reads the Coordinator's iCost
		return 80000

	def getPrereqAndTech(self):			# r20: ... and its technology
		return W.coordTech


class SpeedInfo:
	def __init__(self, pct):
		self.pct = pct

	def getSpeedPercent(self):
		return self.pct


class CivInfo:
	def __init__(self, sType):
		self.t = sType

	def getType(self):
		return self.t

SPEEDS = [('ULTRAFAST', 25), ('BLITZ', 50), ('NORMAL', 100), ('LONG', 200), ('EPIC', 300), ('MARATHON', 400),
	('SNAIL', 600), ('EONS', 800), ('ETERNITY', 1000)]
BUILDINGS = [D.B_KEYSTONE, D.B_FIRST_FIELD, D.B_FEED]
for _k in range(1, 6):
	BUILDINGS.append(D.B_STAGE % _k)
for _pat, _bits in ((D.B_BEAM_R, D.BITS_R), (D.B_BEAM_I, D.BITS_I), (D.B_BEAM_M, D.BITS_M)):
	for _b in _bits:
		BUILDINGS.append(_pat % _b)
BUILDINGS += [D.COORDINATOR, "BUILDING_OTHER"]
FEATURES = ["FEATURE_FOREIGN"]
_fk = D.FEATURES.keys()
_fk.sort()
for _k in _fk:
	FEATURES.append(D.FEATURES[_k])
TERRAINS = ["TERRAIN_SPACE", D.TERRAIN_SUN, D.TERRAIN_RING, D.QUARRY_TERRAINS[0], D.QUARRY_TERRAINS[1]]
BUILDS = ["BUILD_OTHER", D.BUILD_FIELD, D.BUILD_QUARRY]
UNITS = ["UNIT_OTHER", D.UNIT_COHORT]
TECHS = [D.TECH_MERCURY, D.TECH_ORCHESTRATION, "TECH_OTHER"]
TRIGGERS = ["EVENTTRIGGER_HZ_SW_PULSE"]
_tk = D.STORIES.keys()
_tk.sort()
TRIGGERS += _tk + ["EVENTTRIGGER_HZ_SW_NOT_A_RULE"]
CIVS = ["CIVILIZATION_A", "CIVILIZATION_B", "CIVILIZATION_C", "CIVILIZATION_D", "CIVILIZATION_E", "CIVILIZATION_F",
	"CIVILIZATION_G", "CIVILIZATION_H", "CIVILIZATION_X"]


def B(t):
	return BUILDINGS.index(t)


def F(k):
	return FEATURES.index(D.FEATURES[k])

T_SPACE = 0
T_SUN = 1
T_RING = 2
T_MERC = 3
T_AST = 4
FOREIGN = 0
B_FIELD = 1
B_QUARRY = 2
U_COHORT = 1
TECH_MD = 0
TECH_SO = 1

# ------------------------------------------------------------------ the fake world


class World:
	pass

W = World()


class Plot:
	def __init__(self, i):
		self.i = i

	def getX(self):
		return self.i % W.w

	def getY(self):
		return self.i // W.w

	def isCity(self):
		return self.i in W.cityAt

	def getTerrainType(self):
		return W.ter[self.i]

	def getFeatureType(self):
		return W.feat[self.i]

	def getFeatureVariety(self):
		return W.var[self.i]

	def setFeatureType(self, f, v):
		W.writes.append((W.turn, self.i, f, v))
		W.feat[self.i] = f
		W.var[self.i] = v

	def getImprovementType(self):
		return W.imp[self.i]

	def getOwner(self):
		return W.own[self.i]
counted(Plot)


class Map:
	def numPlots(self):
		return W.w * W.h

	def plotByIndex(self, i):
		if i < 0 or i >= W.w * W.h:
			raise IndexError("plot %d" % i)
		return Plot(i)

	def plot(self, x, y):
		return Plot(y * W.w + x)

	def getGridWidth(self):
		return W.w

	def getGridHeight(self):
		return W.h

	def isWrapX(self):
		return W.wrap

	def isWrapY(self):
		return False
counted(Map)
MAP = Map()


class City:
	def __init__(self, owner, cid, idx):
		self.owner = owner
		self.id = cid
		self.idx = idx
		self.b = {}

	def getID(self):
		return self.id

	def hasBuilding(self, i):
		return int(i in self.b)

	def canConstruct(self, i, bContinue, bTestVisible, bIgnoreCost):	# r20 (CvPythonCityLoader.cpp 25)
		return W.canBuild.get((self.owner, self.id, i), False)

	def changeHasBuilding(self, i, bNew):
		if not isinstance(bNew, bool):
			raise TypeError("changeHasBuilding wants a bool")
		W.bcalls.append((self.owner, self.id, i, bNew))
		if bNew:
			self.b[i] = 1
		elif i in self.b:
			del self.b[i]
counted(City)


class Unit:
	def __init__(self, iOwner, idx, iUnit=U_COHORT):
		self.owner = iOwner
		self.idx = idx
		self.u = iUnit

	def getOwner(self):
		return self.owner

	def plot(self):
		return Plot(self.idx)

	def getUnitType(self):
		return self.u
counted(Unit)


class Player:
	def __init__(self, iID, iTeam, iCiv, bHuman=False):
		self.id = iID
		self.team = iTeam
		self.civ = iCiv
		self.human = bHuman
		self.humanDisabled = False
		self.alive = True
		self.npc = False
		self.minor = False
		self.cityList = []
		self.capital = None
		self.gold = 0

	def isAlive(self):
		return self.alive

	def isNPC(self):
		return self.npc

	def isMinorCiv(self):
		return self.minor

	def isHuman(self):
		return self.human

	def isHumanDisabled(self):
		return self.humanDisabled

	def getTeam(self):
		return self.team

	def getCivilizationType(self):
		return self.civ

	def getCapitalCity(self):
		return self.capital

	def getCity(self, cid):
		for c in self.cityList:
			if c.id == cid:
				return c
		return None

	def cities(self):
		return list(self.cityList)

	def getBuildingCount(self, i):
		n = 0
		for c in self.cityList:
			if i in c.b:
				n += 1
		return n

	def getGold(self):
		return long(self.gold)				# the engine gives an int64

	def changeGold(self, n):
		self.gold = self.gold + n

	def getCivilizationAdjective(self, iForm):
		return u"Adj_" + CIVS[self.civ]

	def getCivilizationShortDescription(self, iForm):	# CvPythonPlayerLoader.cpp 48, CyPlayer.h 69
		return u"Short_" + CIVS[self.civ]

	def setAutomatedCanBuild(self, iBuild, bNew):
		if not isinstance(bNew, bool):
			raise TypeError("setAutomatedCanBuild wants a bool")
		W.auto.append((self.id, iBuild, bNew))
counted(Player)


class Team:
	def __init__(self, iID):
		self.id = iID
		self.techs = {}
		self.met = {}

	def isHasTech(self, i):
		return i in self.techs

	def isHasMet(self, i):
		if i < 0:
			raise IndexError("team %d" % i)
		return i == self.id or i in self.met

	def getBuildingCount(self, i):
		n = 0
		for p in W.players:
			if p.team == self.id and p.alive:
				n += p.getBuildingCount(i)
		return n

	def getLeaderID(self):
		for p in W.players:
			if p.team == self.id and p.alive:
				return p.id
		return -1
counted(Team)


class Game:
	def getGameTurn(self):
		return W.turn

	def getGameSpeedType(self):
		return W.speed

	def isNetworkMultiPlayer(self):
		return W.network

	def addReplayMessage(self, eType, iPlayer, szText, iX, iY, iColor):
		W.replay.append((iPlayer, szText))

	def isOption(self, i):
		return i in W.options

	def isVictoryValid(self, i):		# r20 (CyGameInterface.cpp 203)
		return W.victoryValid
counted(Game)


class GCClass:
	def getMAX_PC_PLAYERS(self):
		return 8

	def getPlayer(self, i):
		if i < 0 or i >= 8:
			raise IndexError("player %d" % i)
		return W.players[i]

	def getTeam(self, i):
		if i < 0:
			raise IndexError("team %d" % i)
		return W.teams[i]

	def getGame(self):
		return W.game

	def getMap(self):
		return MAP

	def getNumBuildingInfos(self):
		return len(W.buildings)

	def getBuildingInfo(self, i):
		return Info(W.buildings[i])

	def getNumUnitInfos(self):
		return len(UNITS)

	def getUnitInfo(self, i):
		return Info(UNITS[i])

	def getNumTechInfos(self):
		return len(TECHS)

	def getTechInfo(self, i):
		return Info(TECHS[i])

	def getNumEventTriggerInfos(self):
		return len(TRIGGERS)

	def getEventTriggerInfo(self, i):
		return Info(TRIGGERS[i])

	def getNumFeatureInfos(self):
		return len(W.features)

	def getFeatureInfo(self, i):
		return Info(W.features[i])

	def getNumTerrainInfos(self):
		return len(TERRAINS)

	def getTerrainInfo(self, i):
		return Info(TERRAINS[i])

	def getNumBuildInfos(self):
		return len(BUILDS)

	def getBuildInfo(self, i):
		return Info(BUILDS[i])

	def getNumVictoryInfos(self):		# r20 (CvPythonGlobalContextLoader.cpp 260)
		return 2

	def getVictoryInfo(self, i):
		return Info(["VICTORY_OTHER", "VICTORY_DYSON_SWARM"][i])

	def getGameSpeedInfo(self, i):
		return SpeedInfo(SPEEDS[i][1])

	def getCivilizationInfo(self, i):
		return CivInfo(CIVS[i])

	def getInfoTypeForString(self, s):
		if s != "COLOR_HIGHLIGHT_TEXT":
			raise ValueError("getInfoTypeForString(%s): the module must use its own name tables" % s)
		return 7
counted(GCClass)
GCOBJ = GCClass()


class Interface:
	def addMessage(self, iPlayer, bForce, iLen, szText, szSound, eType, szIcon, iColor, iX, iY, bA, bB):
		W.msgs.append((iPlayer, szText))
counted(Interface)
IFACE = Interface()


class Translator:
	def getText(self, key, args):
		if key not in TEXTKEYS:
			BADKEYS.append(key)
		out = key
		for a in args:
			out = out + u"|" + unicode(a)
		return out
counted(Translator)


class MsgControl:
	def sendModNetMessage(self, a, b, c, d, e):
		W.net.append((a, b, c, d, e))
counted(MsgControl)

ext.CyGlobalContext = lambda: GCOBJ
ext.CyInterface = lambda: IFACE
ext.CyTranslator = lambda: Translator()
ext.CyMessageControl = lambda: MsgControl()
ext.InterfaceMessageTypes = Enum()
ext.InterfaceMessageTypes.MESSAGE_TYPE_MAJOR_EVENT = 3
ext.ReplayMessageTypes = Enum()
ext.ReplayMessageTypes.REPLAY_MESSAGE_MAJOR_EVENT = 2
ext.GameOptionTypes = Enum()
ext.GameOptionTypes.GAMEOPTION_NO_EVENTS = 5

STORE = {}
sdtk = ModuleType("SdToolKit")


def _sdGet(mod, var):
	return STORE.get((mod, var))


def _sdSet(mod, var, val):
	STORE[(mod, var)] = val
sdtk.sdGetGlobal = _sdGet
sdtk.sdSetGlobal = _sdSet
sys.modules["SdToolKit"] = sdtk
tb = ModuleType("traceback")
tb.print_exc = lambda: None
sys.modules["traceback"] = tb

# ------------------------------------------------------------------ the other rounds' modules (fakes)
ORIG_CALLS = []


def makeVoyages():
	m = ModuleType("HzVoyages")

	def _load():
		r = STORE.get(("Horizons", "voyages"))
		if r is None:
			r = {}
		return True, r

	def _store(r):
		STORE[("Horizons", "voyages")] = r
	m._load = _load
	m._store = _store
	sys.modules["HzVoyages"] = m
	return m


def makeWorldwrightData(cap=250):
	m = ModuleType("HzWorldwrightData")
	m.STAGES = (
		{"id": "M1", "bonus": [(50, [('ww', 'BUILDING_HZ_MARTIAN_POLAR_MIRROR')]), (25, [('project', 'P')])]},
		{"id": "M2", "bonus": [(50, [('building', 'BUILDING_MARTIAN_ECOPOIESIS_REACTOR')])]},
		{"id": "M3", "bonus": [(50, [('building', 'BUILDING_MARTIAN_BIOTIC_SEA')])]},
		{"id": "L1", "bonus": []},
		{"id": "V1", "bonus": [(50, [('building', 'BUILDING_HZ_VENUS_SHADE_DIRECTORATE')])]},
		{"id": "V2", "bonus": []},
		{"id": "V3", "bonus": []},
	)
	m.SOL = {'cap': cap, 'features': 40, 'terrains': 15, 'keep': 3000}
	sys.modules["HzWorldwrightData"] = m
	return m


def makeCrescendo():
	m = ModuleType("HzCrescendo")

	def swarmEpilogue(argsList):
		ORIG_CALLS.append(argsList[0].ePlayer)
		return "orig"
	m.swarmEpilogue = swarmEpilogue
	m.ORIGINAL = swarmEpilogue
	sys.modules["HzCrescendo"] = m
	return m


def makeCrescendoData():
	m = ModuleType("HzCrescendoData")
	m.EXTRA_DESTINIES = (("SWARM", "VICTORY_DYSON_SWARM", ((1, "BUILDING_DYSON_SWARM_COORDINATOR", "finale"),)),)
	sys.modules["HzCrescendoData"] = m
	return m

FACTS = []
TABS = []
hh = ModuleType("HzHistory")
hh.FACT_SOURCES = FACTS
hh.registerFacts = lambda fn: FACTS.append(fn)
hh.registerTab = lambda *a: TABS.append(a)
sys.modules["HzHistory"] = hh
sys.modules["HzSunwardScreen"] = None			# batch SU not installed: "import HzSunwardScreen" fails

# ------------------------------------------------------------------ the map: a 109-plot Sun at (20, 20), 104 places
CX = 20
CY = 20


def idx(x, y):
	return y * W.w + x


def paintSun(cx, cy, r2):
	out = []
	for x in range(cx - 7, cx + 8):
		for y in range(cy - 7, cy + 8):
			if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r2:
				W.ter[idx(x, y)] = T_SUN
				out.append(idx(x, y))
	return out


def expectedRing(sun):
	s = {}
	for i in sun:
		s[i] = 1
	out = {}
	for i in sun:
		x = i % W.w
		y = i // W.w
		for dx in range(-2, 3):
			for dy in range(-2, 3):
				j = idx(x + dx, y + dy)
				if j not in s and W.ter[j] == T_RING:
					out[j] = 1
	k = out.keys()
	k.sort()
	return k


def reset(nPlayers=3, speed=2, humans=(0,), sun=True, w=40, h=40):
	W.w = w
	W.h = h
	W.wrap = False
	n = w * h
	W.ter = [T_SPACE] * n
	W.feat = [-1] * n
	W.var = [0] * n
	W.imp = [-1] * n
	W.own = [-1] * n
	W.cityAt = {}
	W.sun = []
	if sun:
		for x in range(CX - 9, CX + 10):
			for y in range(CY - 9, CY + 10):
				W.ter[idx(x, y)] = T_RING
		W.sun = paintSun(CX, CY, 34)
	for x in range(3, 6):
		for y in range(30, 32):
			W.ter[idx(x, y)] = T_MERC
	W.ter[idx(35, 5)] = T_AST
	W.ter[idx(36, 5)] = T_AST
	W.turn = 0
	W.speed = speed
	W.network = False
	W.buildings = list(BUILDINGS)
	W.features = list(FEATURES)
	W.players = []
	W.teams = []
	W.writes = []
	W.bcalls = []
	W.msgs = []
	W.replay = []
	W.net = []
	W.auto = []
	W.options = {}
	W.coordTech = -1
	W.canBuild = {}
	W.victoryValid = True
	W.game = Game()
	for i in range(8):
		W.teams.append(Team(i))
		p = Player(i, i, i, i in humans)
		p.alive = i < nPlayers
		W.players.append(p)
		if p.alive:
			addCity(i, 2 + 4 * i, 2, True)
	STORE.clear()
	del BADKEYS[:]
	del ORIG_CALLS[:]
	makeVoyages()
	makeWorldwrightData()
	makeCrescendo()
	makeCrescendoData()


def addCity(iPlayer, x, y, capital=False):
	p = W.players[iPlayer]
	c = City(iPlayer, 100 * iPlayer + len(p.cityList), idx(x, y))
	p.cityList.append(c)
	W.cityAt[idx(x, y)] = c
	W.own[idx(x, y)] = iPlayer
	if capital or p.capital is None:
		p.capital = c
	return c


def giveSO(teams=None):
	for t in range(8):
		if teams is None or t in teams:
			W.teams[t].techs[TECH_SO] = 1
			W.teams[t].techs[TECH_MD] = 1


class TD:
	def __init__(self, iPlayer, iTrigger=0):
		self.ePlayer = iPlayer
		self.eTrigger = iTrigger


HS = None


def fresh():
	global HS
	HS = load("HzSunward", PY + "/HzSunward.py")
	HS.resetCaches()
	del HS._errors[:]
	HS._ORIG[0] = None
	return HS


def run(t, players=None):
	W.turn = t
	for i in range(8):
		if players is not None and i not in players:
			continue
		if W.players[i].alive:
			HS.pulse((TD(i),))


def rec():
	return STORE.get(("Horizons", "sunward"))


def errs():
	return list(HS._errors)


def writesOn(t):
	n = 0
	for x in W.writes:
		if x[0] == t:
			n += 1
	return n


def msgsOf(iPlayer, key):
	out = []
	for p, t in W.msgs:
		if p == iPlayer and t.startswith(key):
			out.append(t)
	return out


def berths():
	out = []
	for i in rec()["ring"]:
		if W.feat[i] == F("BERTH"):
			out.append(i)
	return out


def standard(nPlayers=3, humans=(0,), speed=2):
	"""A game whose Sun is found and whose berths are laid out (turn 4). The fixture lifts the map-write budget while it
	seeds (16 a turn would need seven turns); the real budget is tested in S1 and L1-L3."""
	fresh()
	reset(nPlayers=nPlayers, humans=humans, speed=speed)
	giveSO()
	keep = D.FEATURES_PER_TURN
	D.FEATURES_PER_TURN = 1000
	try:
		for t in range(1, 5):
			run(t)
	finally:
		D.FEATURES_PER_TURN = keep


def lay(iPlayer, i, t=None):
	"""A Cohort of iPlayer finishes the build on plot i: the engine put FILMS_NEW, then the event."""
	if t is not None:
		W.turn = t
	W.feat[i] = F("NEW")
	HS.onUnitBuildImprovement((Unit(iPlayer, i), B_FIELD, True))


def pieces(cityObj):
	return cityObj.b.keys()


def decode(cityObj, key):
	pat = {"R": (D.B_BEAM_R, D.BITS_R), "I": (D.B_BEAM_I, D.BITS_I), "M": (D.B_BEAM_M, D.BITS_M)}[key]
	v = 0
	for bit in pat[1]:
		if B(pat[0] % bit) in cityObj.b:
			v = v + bit
	return v

SRC = read(PY + "/HzSunward.py")

# ================================================================== F. finding the Sun
fresh()
reset()
giveSO()
D.SCAN_PER_TURN = 500
run(1)
s1 = rec()["scan"]
run(2)
run(3)
run(4)
r = rec()
D.SCAN_PER_TURN = CONST["SCAN_PER_TURN"]
check("F1 the Sun found in chunks of SCAN_PER_TURN (500: 4 turns on 1,600 plots): 109 Sun plots, centre (20, 20), the "
	"104 ring plots of distance 1-2 with the ring terrain (outer ring terrain ignored), scan -1",
	s1 == 500 and r["scan"] == -1 and len(r["sun"]) == 109 and r["c"] == [CX, CY] and r["ring"] == expectedRing(W.sun)
	and len(r["ring"]) == 104 and not errs(), (s1, r["scan"], len(r["sun"]), r["c"], len(r["ring"]), errs()))
check("F1b quarry plots remembered for the audit (6 Mercury + 2 asteroid surface)", len(r["qp"]) == 8, r["qp"])

for bFirst in (True, False):
	fresh()
	reset()
	giveSO()
	if bFirst:
		W.ter[idx(1, 1)] = T_SUN				# a stray Sun plot BEFORE the real one in plot order
		W.ter[idx(2, 1)] = T_SUN
	else:
		for x in (36, 37):
			for y in (36, 37):
				W.ter[idx(x, y)] = T_SUN		# a small detached disc after it
	run(1)
	r = rec()
	check("F2 a detached Sun (%s) is ignored: the largest disc is the Sun (109 plots, centre kept)" % (
		(bFirst and "stray plots first in plot order") or "small disc after it"),
		len(r["sun"]) == 109 and r["c"] == [CX, CY] and len(r["ring"]) == 104, (len(r["sun"]), r["c"]))

fresh()
reset(sun=False, humans=(0,))
giveSO()
run(1)
run(2)
r = rec()
check("F3 a map with no Sun: dormant (scan -2), no map write, no error", r["scan"] == -2 and not W.writes and not errs(),
	(r["scan"], W.writes, errs()))
c1 = W.players[1].capital
addCity(1, 30, 30).b[B(D.COORDINATOR)] = 1			# player 1 (an AI) finishes the Coordinator after activation
run(3)
check("F3b dormant map: a team that owns the Coordinator gets the Keystone (the victory is the Coordinator alone again, "
	"as before round 16)", B(D.B_KEYSTONE) in c1.b and rec()["p"][1].get("ks") == 3, (c1.b.keys(), errs()))

fresh()
reset()
giveSO()
ring = expectedRing(W.sun)
for i in ring[7:]:
	W.feat[i] = FOREIGN
run(1)
check("F4 fewer than MIN_PLACES places (7 free ring plots): dormant, no write", rec()["scan"] == -2 and not W.writes,
	rec()["scan"])

# ================================================================== S. seeding, rule 11
fresh()
reset()
giveSO()
ring = expectedRing(W.sun)
pCityPlot = ring[50]
cx0 = pCityPlot % W.w
cy0 = pCityPlot // W.w
cityRing = addCity(0, cx0, cy0)
near = {}
for dx in (-1, 0, 1):
	for dy in (-1, 0, 1):
		near[idx(cx0 + dx, cy0 + dy)] = 1
iImp = ring[3]
W.imp[iImp] = 5
iFor = ring[90]
W.feat[iFor] = FOREIGN
for t in range(1, 12):
	run(t)
b = berths()
want = []
for i in ring:
	if i in near or i == iImp or i == iFor:
		continue
	want.append(i)
per = [writesOn(t) for t in range(1, 12)]
touched = [x for x in W.writes if x[1] in near]
check("S1 seeding: berths on every ring plot except the improved one, the featured one, the city plot and the eight "
	"around it (%d berths); at most 12 writes a turn (patch 16.1) %s; never a write near the city" % (len(b), per),
	b == want and max(per) <= D.FEATURES_PER_TURN == 12 and not touched and rec()["sd"] == 1 and
	rec()["n"] == len(want) and not errs(), (len(b), len(want), per, touched, errs()))
check("S2 one berth message to each player who knows Swarm Orchestration",
	len(msgsOf(0, "TXT_KEY_HZ_SW_BERTHS")) == 1 and len(msgsOf(1, "TXT_KEY_HZ_SW_BERTHS")) == 1)

# ================================================================== R. the one map write
check("R1 _setLook is the only caller of the feature write: 'setFeatureType' occurs exactly once in HzSunward.py",
	SRC.count("setFeatureType") == 1 and SRC.count("p.setFeatureType(iFeature, iVariety)") == 1, SRC.count("setFeatureType"))
nW = len(W.writes)
pNear = HS._plot(idx(cx0 + 1, cy0))
pFar = HS._plot(ring[0])
okNear = HS._setLook(pNear, F("A"), 0)
okCity = HS._setLook(HS._plot(pCityPlot), F("A"), 0)
check("R2 _setLook refuses a city plot and a plot beside a city (nothing written)", okNear is False and okCity is False
	and len(W.writes) == nW)
W.wrap = True
HS._geo = None
cw = addCity(1, 0, 10)
pw = HS._plot(idx(W.w - 1, 11))
okWrap = HS._free(pw)
W.wrap = False
HS._geo = None
del W.cityAt[idx(0, 10)]
W.players[1].cityList.remove(cw)
check("R3 rule 11 is wrap-aware: on a map wrapping east-west the plot across the edge from a city is not free",
	okWrap is False)

# ================================================================== X7. no stage while the berths are being seeded
import marshal


def seedingGame(nFields):
	"""Turns 1-3 at the real budget (seeding under way), then nFields fields laid on the berths seeded so far."""
	fresh()
	reset()
	giveSO()
	for t in range(1, 4):
		run(t)
	seeded = berths()
	for i in seeded[:nFields]:
		lay(0, i, 3)
	return seeded


def reloadRec():
	STORE[("Horizons", "sunward")] = marshal.loads(marshal.dumps(rec()))	# a save written and loaded
	HS.resetCaches()


def seedOn(t0):
	"""Turns from t0 until the seeding is finished; the turn it finished."""
	t = t0
	while not rec()["sd"] and t < 30:
		run(t)
		t += 1
	return t - 1

seeded = seedingGame(20)
nSeeded = len(seeded)
r = rec()
st0 = r["st"]
news0 = len(msgsOf(0, "TXT_KEY_HZ_SW_STAGE_NEWS"))
newLook = [W.feat[i] == F("NEW") for i in seeded[:20]]
check("X7a (FIXLIST X7) 20 fields laid on %d places seeded so far, seeding not finished: no stage, no stage news, the "
	"fields keep FILMS_NEW (the code before the fix gave stage %d)" % (nSeeded, HS.stageFor(20, nSeeded)),
	r["sd"] == 0 and len(r["f"]) == 20 and st0 == 0 and news0 == 0 and HS.stageFor(20, nSeeded) >= 3 and
	False not in newLook and r["p"][0]["ff"] == 3 and not errs(), (r["sd"], len(r["f"]), st0, news0, newLook, errs()))
reloadRec()
tDone = seedOn(4)
r = rec()
stDone = r["st"]
for t in range(tDone + 1, tDone + 4):
	run(t)
looked = [W.feat[i] == F("B") for i in seeded[:20]]
check("X7b a reload during the seeding: the seeding resumes and ends on turn %d; on that turn the stage the fields reach "
	"on the FINAL count (20 of %d = stage %d) comes, with one stage news; the fields then take its look" % (tDone,
	r["n"], HS.stageFor(20, r["n"])), r["sd"] == 1 and stDone == HS.stageFor(20, r["n"]) == 2 and
	len(msgsOf(0, "TXT_KEY_HZ_SW_STAGE_NEWS")) == 1 and r["n"] == len(r["ring"]) and False not in looked and not errs(),
	(r["sd"], stDone, r["n"], msgsOf(0, "TXT_KEY_HZ_SW_STAGE_NEWS"), looked, errs()))
seedingGame(20)
rec()["st"] = 4									# as the code before the fix saved it (bench W9: 48 fields on 60 places)
reloadRec()
run(4)
stMid = rec()["st"]
seedOn(5)
r = rec()
check("X7c a stage reached before a reload is never lost: stage 4 saved during the seeding stays 4 through the rest of "
	"the seeding and after it (the fields reach only %d on the final count)" % HS.stageFor(20, r["n"]),
	stMid == 4 and r["sd"] == 1 and r["st"] == 4 and not errs(), (stMid, r["sd"], r["st"], errs()))
fresh()
reset()
W.players[1].capital.b[B(D.COORDINATOR)] = 1
giveSO()
run(1)
r = rec()
check("X7d the Keystone rule for an old Coordinator works during the seeding: at activation (seeding not finished, stage "
	"0) the holder gets the Keystone and one KEYSTONE_OLD line", r["sd"] == 0 and r["st"] == 0 and r["old"] == [1] and
	B(D.B_KEYSTONE) in W.players[1].capital.b and len(msgsOf(1, "TXT_KEY_HZ_SW_KEYSTONE_OLD")) == 1,
	(r["sd"], r["st"], r["old"], W.players[1].capital.b.keys()))
seedOn(2)
check("X7e ... and it is not given again, nor told again, when the seeding ends", rec()["sd"] == 1 and
	len(msgsOf(1, "TXT_KEY_HZ_SW_KEYSTONE_OLD")) == 1 and rec()["key"] in (-1, 1) and not errs(),
	(rec()["key"], msgsOf(1, "TXT_KEY_HZ_SW_KEYSTONE")))

# ================================================================== B. bearings
got = []
for dx, dy in ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)):
	got.append(HS.bearing(dx, dy))
check("B1 the eight neighbours of the centre give the varieties 0-7 once each (E, NE, N, NW, W, SW, S, SE = 0..7)",
	got == [0, 1, 2, 3, 4, 5, 6, 7], got)
got2 = [HS.bearing(5, 2), HS.bearing(12, 5), HS.bearing(-3, -7), HS.bearing(2, -5), HS.bearing(0, 0)]
check("B2 bearings off the axes: (5,2) 21.8 deg -> 0, (12,5) 22.6 deg -> 1, (-3,-7) 246.8 deg -> 5 (247.5 is the edge),"
	" (2,-5) 291.8 deg -> 6 (292.5 is the edge), centre -> 0", got2 == [0, 1, 5, 6, 0], got2)

# ================================================================== E. the field event
standard()
r = rec()
iE = idx(CX + 7, CY)				# due east of the Sun, distance 1 from its edge (x 26 is Sun: 6*6 = 36 > 34? no)
if iE not in r["ring"]:
	iE = [i for i in r["ring"] if (i // W.w) == CY and (i % W.w) > CX][0]
cap0 = W.players[0].capital
W.turn = 5
c0 = CALLS[0]
HS.onUnitBuildImprovement((Unit(0, iE), 0, True))
HS.onUnitBuildImprovement((Unit(0, iE), B_FIELD, False))
HS.onUnitBuildImprovement((Unit(0, iE), B_QUARRY, False))
check("E1 another build and an unfinished step of ours cost no engine call at all", CALLS[0] == c0, CALLS[0] - c0)
lay(0, iE, 5)
r = rec()
check("E2 a finished field: ledger entry [0, 5], stage 1 at once, the plot shows FILMS_A with its bearing (east = 0), the "
	"First Field and Stage 1 markers in the capital", r["f"].get(iE) == [0, 5] and r["st"] == 1 and
	W.feat[iE] == F("A") and W.var[iE] == 0 and B(D.B_FIRST_FIELD) in cap0.b and B(D.B_STAGE % 1) in cap0.b
	and r["p"][0]["ff"] == 5 and not errs(), (r["f"].get(iE), r["st"], W.feat[iE], W.var[iE], cap0.b.keys(), errs()))
check("E3 the stage news reaches every player who knows Swarm Orchestration",
	len(msgsOf(0, "TXT_KEY_HZ_SW_STAGE_NEWS")) == 1 and len(msgsOf(2, "TXT_KEY_HZ_SW_STAGE_NEWS")) == 1)
nW = len(W.writes)
HS.onUnitBuildImprovement((Unit(0, iE), B_FIELD, True))
check("E4 a second event on the same plot changes nothing", len(rec()["f"]) == 1 and len(W.writes) == nW)
iX = [i for i in rec()["ring"] if W.feat[i] == F("BERTH")][0]
HS.onUnitBuildImprovement((Unit(0, iX), B_FIELD, True))
check("E5 an event on a plot that does not show FILMS_NEW is ignored", iX not in rec()["f"])
run(5)
check("E6 the beam follows at the owner's pulse: 1 field at stage 1 = 1 point on research (marker R_B1)",
	decode(cap0, "R") == 1 and rec()["p"][0]["mk"] == [1, 0, 0], (rec()["p"][0]["mk"], decode(cap0, "R")))

# ================================================================== G. stages
check("G1 thresholds at 104 places 1/16/42/73/94 and at 72 places 1/11/29/51/65",
	HS.thresholds(104) == [1, 16, 42, 73, 94] and HS.thresholds(72) == [1, 11, 29, 51, 65],
	(HS.thresholds(104), HS.thresholds(72)))
ok = True
for n in (104, 72):
	th = HS.thresholds(n)
	for k in range(1, 6):
		if HS.stageFor(th[k - 1], n) != k or HS.stageFor(th[k - 1] - 1, n) != k - 1:
			ok = False
check("G2 stageFor: each threshold reaches its stage, one field less does not (104 and 72 places)", ok)
standard()
r = rec()
ring = r["ring"]
for k in range(16):
	lay(0, ring[k], 5)
st16 = rec()["st"]
# a city is founded on a berth (the engine clears the berth) - the count of places falls at the next audit
iC = [i for i in ring[60:] if W.feat[i] == F("BERTH")][0]
W.feat[iC] = -1
addCity(1, iC % W.w, iC // W.w)
run(10)
check("G3 16 fields of 104 = Arcs; a city founded on a berth lowers the count of places (103) at the audit, the stage "
	"never goes back", st16 == 2 and rec()["n"] == 103 and rec()["st"] == 2 and W.feat[iC] == -1,
	(st16, rec()["n"], rec()["st"]))

# ================================================================== A. the audit
r = rec()
iLost = ring[0]
W.feat[iLost] = -1								# the picture of a field lost (WorldBuilder, a removed module)
iStray = [i for i in ring[30:] if W.feat[i] == F("BERTH")][0]
W.feat[iStray] = F("NEW")						# a field feature without an entry
W.own[iStray] = 2
q1 = idx(3, 30)
q2 = idx(4, 30)
W.feat[q1] = F("CUT_A")
W.own[q1] = 1
W.feat[q2] = F("CUT_B")							# no owner: left alone
r["q"][idx(5, 30)] = [0, 3]						# a quarry whose feature is gone
run(20)
r = rec()
check("A1 a field whose picture was lost gets its stage look back", W.feat[iLost] == F("B"), W.feat[iLost])
check("A2 a field feature without an entry is entered for the plot's owner", r["f"].get(iStray) == [2, 20],
	r["f"].get(iStray))
check("A3 quarries: an entry without its feature is dropped, a cut feature on an owned plot is entered, on an unowned "
	"plot left alone", idx(5, 30) not in r["q"] and r["q"].get(q1) == [1, 20] and q2 not in r["q"], r["q"])

# ================================================================== L. the look queue
standard()
r = rec()
ring = r["ring"]
for i in ring:
	r["f"][i] = [0, 3]
	W.feat[i] = F("A")
r["st"] = 1
r["lk"] = 1
for t in range(5, 25):
	run(t)
per = [writesOn(t) for t in range(5, 25)]
check("L1 104 fields at once: stage 5; the looks change 12 a turn at most (patch 16.1) and are complete after 18 turns "
	"(104 fields + 109 Sun plots = 213 = 17 x 12 + 9): %s" % per, rec()["st"] == 5 and max(per) <= 12 and
	sum(per) == 213 and per[:19] == [12] * 17 + [9, 0] and
	rec()["lk"] == 5 and W.feat[ring[0]] == F("C") and W.feat[W.sun[0]] == F("VEIL_B") and
	W.var[W.sun[0]] == W.sun[0] % 3, (per, rec()["lk"]))
# resume after a reload in the middle
standard()
r = rec()
for i in ring:
	r["f"][i] = [0, 3]
	W.feat[i] = F("A")
r["st"] = 1
r["lk"] = 1
run(5)
run(6)
copy = marshal.loads(marshal.dumps(rec()))
STORE[("Horizons", "sunward")] = copy			# a save written and loaded: a new record object, the session memory gone
HS.resetCaches()
for t in range(7, 25):
	run(t)
per = [writesOn(t) for t in range(5, 25)]
dup = {}
twice = 0
for x in W.writes:
	if x[0] < 5:
		continue
	k = (x[1], x[2])
	if k in dup:
		twice += 1
	dup[k] = 1
check("L2 a reload half-way (two turns done): the queue resumes and completes; no plot gets the same look twice "
	"(writes %s)" % per, rec()["lk"] == 5 and sum(per) == 213 and twice == 0 and max(per) <= 12, (per, twice))
# stage 4 -> 5: the veil darkens over seven turns
standard()
r = rec()
for i in ring[:73]:
	r["f"][i] = [0, 3]
	W.feat[i] = F("C")
for i in W.sun:
	W.feat[i] = F("VEIL_A")
r["st"] = 4
r["lk"] = 4
run(5)
for i in ring[73:94]:
	r["f"][i] = [0, 5]
	W.feat[i] = F("C")
for t in range(6, 18):
	run(t)
per = [writesOn(t) for t in range(6, 18)]
check("L3 The Veil -> The Swarm Entire (94 of 104): the 109 Sun plots darken in ten turns, 12 a turn (%s)" % per,
	rec()["st"] == 5 and per[:10] == [12] * 9 + [1] and per[10] == 0 and rec()["lk"] == 5, per)

# ================================================================== M. mass and the feedstock gate
check("M1 quarry stage by age at Normal: 0/14 -> 1, 15/44 -> 2, 45 -> 3; at Snail 89 -> 1, 90 -> 2, 270 -> 3",
	[HS.quarryStage(a, 100) for a in (0, 14, 15, 44, 45)] == [1, 1, 2, 2, 3] and
	[HS.quarryStage(a, 600) for a in (89, 90, 270)] == [1, 2, 3])
standard()
r = rec()
pr0 = r["p"][0]
r["q"][idx(3, 30)] = [0, 4]
r["q"][idx(4, 30)] = [0, -100]
r["q"][idx(5, 30)] = [1, -100]				# an AI's quarry: no mass for anybody
W.feat[idx(3, 30)] = F("CUT_A")
W.feat[idx(4, 30)] = F("CUT_C")
W.feat[idx(5, 30)] = F("CUT_C")
run(5)
m5 = rec()["p"][0]["m"]
run(19)
m19 = rec()["p"][0]["m"]
check("M2 income at Normal: a new quarry 1 + a hollowed one 3 = 4 a turn (turn 5: 4); at turn 19 the new one is deep "
	"(2 + 3 = 5): 4 + 5 = 9; an AI accrues no mass", m5 == 4 and m19 == 9 and rec()["p"][1]["m"] == 0,
	(m5, m19, rec()["p"][1]["m"]))
check("M3 the feed marker came with mass 12 (one Cohort at Normal) and an open berth: on at turn 19 (mass 9: off)",
	rec()["p"][0]["fd"] == 0 and B(D.B_FEED) not in W.players[0].capital.b, rec()["p"][0]["fd"])
for t in range(20, 60):
	run(t)
pr0 = rec()["p"][0]
check("M4 the stock stops at the cap (12 Cohorts x 12 = 144 at Normal); the feed marker is on",
	pr0["m"] == 144 and pr0["fd"] == 1 and B(D.B_FEED) in W.players[0].capital.b, (pr0["m"], pr0["fd"]))
pr0["m"] = 20
HS.onUnitBuilt((W.players[0].capital, Unit(0, 0)))
a = rec()["p"][0]["m"]
fdA = rec()["p"][0]["fd"]
HS.onUnitBuilt((W.players[0].capital, Unit(0, 0)))
b2 = rec()["p"][0]["m"]
HS.onUnitBuilt((W.players[0].capital, Unit(0, 0, 0)))
check("M5 a Cohort built costs 12 (20 -> 8, the feed marker goes at once); a second one finished the same turn "
	"overdraws by one (-4); another unit costs nothing", a == 8 and fdA == 0 and b2 == -4 and
	rec()["p"][0]["m"] == -4 and B(D.B_FEED) not in W.players[0].capital.b, (a, fdA, b2))
r = rec()
r["p"][0]["m"] = 500
r["n"] = len(r["f"])								# no berth open
HS._feed(r, r["p"][0], 0, W.players[0], 100)
check("M6 no berth open: the feed marker stays off whatever the mass", r["p"][0]["fd"] == 0)
ok = True
detail = []
standard()
r = rec()
pr0 = r["p"][0]
for s in range(9):
	W.speed = s
	pct = SPEEDS[s][1]
	cost = HS.massCost(pct)
	pr0["m"] = cost - 1
	HS._feed(r, pr0, 0, W.players[0], pct)
	off = pr0["fd"]
	pr0["m"] = cost
	HS._feed(r, pr0, 0, W.players[0], pct)
	on = pr0["fd"]
	pr0["m"] = 0
	HS._feed(r, pr0, 0, W.players[0], pct)
	detail.append((SPEEDS[s][0], cost, off, on))
	if off != 0 or on != 1 or cost != max(1, 12 * pct // 100) or HS.massCap(pct) != 12 * cost:
		ok = False
check("M7 the gate at all nine speeds: cost = 12 x speed / 100 (Ultrafast 3 ... Snail 72, Eternity 120), the marker is "
	"off one short of it and on at it: %s" % detail, ok, detail)

# ================================================================== D. the beam
ok = True
dials = []
for a in range(9):
	for b in range(9 - a):
		for c in range(9 - a - b):
			dials.append([a, b, c, 8 - a - b - c])
bad = []
for P in range(256):
	for d in dials:
		sh = HS.beamShares(P, d)
		if sh[0] + sh[1] + sh[2] + sh[3] != P:
			bad.append((P, d, sh))
		for k in range(4):
			if d[k] == 0 and sh[k] != 0:
				bad.append((P, d, sh))
check("D1 every P 0-255 and every dial of sum 8 (%d dials): the shares sum to P, a use at 0 gets nothing" % len(dials),
	not bad and len(dials) == 165, bad[:3])
standard()
r = rec()
ring = r["ring"]
for k in range(60):
	lay(0, ring[k], 5)
pr0 = rec()["p"][0]
pr0["d"] = [3, 3, 1, 1]
cap0 = W.players[0].capital
run(5)
P, sh, mk, S = HS.beamOf(rec(), pr0, 60)
check("D2 60 fields at stage 3 (Rings, 125 percent) = 75 points; dial 3/3/1/1 -> shares %s (28/28/9/9, the 1 left over "
	"to the first use with d > 0, spec 119); the capital's markers decode to R %d, I %d, M %d" % (sh, decode(cap0, "R"),
	decode(cap0, "I"), decode(cap0, "M")),
	P == 75 and sh == [29, 28, 9, 9] and mk == [29, 7, 1] and [decode(cap0, "R"), decode(cap0, "I"),
	decode(cap0, "M")] == mk and pr0["mk"] == mk, (P, sh, mk))
del W.bcalls[:]
old = list(pr0["mk"])
pr0["d"] = [8, 0, 0, 0]
run(6)
new = rec()["p"][0]["mk"]
want = 0
for g in range(3):
	x = old[g] ^ new[g]
	while x:
		want += x & 1
		x = x >> 1
check("D3 only the differing bits are swapped (%s -> %s: %d calls)" % (old, new, len(W.bcalls)),
	len(W.bcalls) == want and new == [75, 0, 0], (old, new, W.bcalls))
c2 = addCity(0, 10, 2)
W.players[0].capital = c2
run(7)
mine = [b for b in cap0.b.keys() if b != B("BUILDING_OTHER")]
check("D4 the capital moves: every marker leaves the old city and is set in the new one (First Field, Stages 1-3, "
	"research bits)", not mine and B(D.B_FIRST_FIELD) in c2.b and B(D.B_STAGE % 3) in c2.b and decode(c2, "R") == 75
	and rec()["p"][0]["cap"] == c2.id, (cap0.b.keys(), c2.b.keys()))
c3 = addCity(0, 14, 2)
c3.b[B(D.B_FIRST_FIELD)] = 1					# a copy elsewhere (WorldBuilder): the check every AUDIT_EVERY turns removes it
c2.b.clear()								# and gives back the lost ones
run(10)
check("D5 the periodic check (turn 10 for player 0): lost markers given back, a copy elsewhere removed",
	B(D.B_FIRST_FIELD) in c2.b and B(D.B_FIRST_FIELD) not in c3.b and decode(c2, "R") == 75, (c2.b.keys(), c3.b.keys()))
W.players[0].capital = None
run(11)
check("D6 a player without a capital: nothing set, no error", not errs(), errs())

# ================================================================== N. the dial
standard()
pr0 = rec()["p"][0]
steps = []
for use, step in ((2, 1), (1, 1), (0, -1), (1, -1), (0, 1), (3, -1), (2, 1)):
	ok1 = HS.setDial(0, use, step)
	steps.append((ok1, list(rec()["p"][0]["d"])))
check("N1 dial: +sails, +industry, -research, -industry, +research (takes from the first of the largest others), "
	"-mirrors at 0 refused, +sails: %s" % steps, [x[1] for x in steps] == [[7, 0, 1, 0], [6, 1, 1, 0], [5, 2, 1, 0],
	[6, 1, 1, 0], [7, 0, 1, 0], [7, 0, 1, 0], [6, 0, 2, 0]] and steps[5][0] is False and rec()["p"][0]["chg"] == 6,
	steps)
W.network = True
HS.requestDial(0, 1, 1)
d1 = list(rec()["p"][0]["d"])
HS.onModNetMessage((D.SW_NET_ID, 0, 1, 1, 0))
HS.onModNetMessage((999, 0, 1, 1, 0))
check("N2 a network game: the click sends a mod net message (id %d) and changes nothing by itself; the message applies "
	"it on every machine; other ids are ignored" % D.SW_NET_ID, W.net == [(D.SW_NET_ID, 0, 1, 1, 0)] and
	d1 == [6, 0, 2, 0] and rec()["p"][0]["d"] == [5, 1, 2, 0], (W.net, d1, rec()["p"][0]["d"]))

# ================================================================== SA. laser sails (round 15)
standard()
r = rec()
ring = r["ring"]
for k in range(60):
	r["f"][ring[k]] = [0, 4]
	W.feat[ring[k]] = F("C")
r["st"] = 3
r["lk"] = 3
r["p"][0]["d"] = [0, 0, 8, 0]
civ0 = CIVS[0]
STORE[("Horizons", "voyages")] = {"v": 1, "p": {0: {"civ": civ0, "ships": {
	"A": {"L": 4, "T": 20, "D": 2, "st": 0},
	"B": {"L": 4, "T": 4, "D": 2, "st": 0},
	"C": {"L": 0, "T": 3, "D": 2, "st": 1},
	"O": {"L": 0, "T": 30, "D": 2, "st": 0, "o": 2}}}}}
trace = []
past = []
for t in range(5, 22):
	e = STORE[("Horizons", "voyages")]["p"][0]["ships"]
	before = {}
	for k in ("A", "B"):
		before[k] = e[k]["L"] + e[k]["T"]
	run(t)
	e = STORE[("Horizons", "voyages")]["p"][0]["ships"]
	trace.append((e["A"]["T"], e["B"]["T"]))
	for k in ("A", "B"):
		now = e[k]["L"] + e[k]["T"]
		if now != before[k] and (before[k] <= t or now <= t):		# moved after its arrival, or moved into the past
			past.append((t, k, before[k], now))
e = STORE[("Horizons", "voyages")]["p"][0]["ships"]
check("SA1 the sail beam (75 points, credit capped at 60 percent a turn = a turn off every 5 turns in 3) shortens flights "
	"in flight: A (launched 4, T 20) arrives turn 17 instead of 24 (7 off); B (T 4) one off, then its arrival is next "
	"turn; arrived C and orphan O untouched; 'off' counts them: %s" % trace, e["A"]["T"] == 13 and e["A"]["sw"] == 7 and
	e["B"]["T"] == 3 and e["B"]["sw"] == 1 and e["C"]["T"] == 3 and e["O"]["T"] == 30 and "sw" not in e["C"] and
	"sw" not in e["O"] and rec()["p"][0]["off"] == 8, (trace, e, rec()["p"][0]["off"]))
check("SA2 never an arrival in the past: a flight is only shortened while L + T > turn + 1, never after it arrived "
	"(checked every turn)", not past, past)
D.SAIL_PCT = 100
D.SAIL_CAP = 10000
STORE[("Horizons", "voyages")]["p"][0]["ships"]["E"] = {"L": 21, "T": 20, "D": 2, "st": 0}
run(22)
restoreConst()
e = STORE[("Horizons", "voyages")]["p"][0]["ships"]["E"]
check("SA1b the 40 percent limit: with unlimited credit a flight of 20 turns loses 8 in one turn and no more",
	e["T"] == 12 and e["sw"] == 8 and e["sc"] == 100, e)
sys.modules["HzVoyages"] = None
fresh()
for t in range(12, 14):
	run(t)
check("SA3 round 15 absent: no sails, no error, the hook state says so", not errs() and HS.HOOKS["sails"] is False,
	(errs(), HS.HOOKS))

# ================================================================== MI. mirrors (round 12)
fresh()
reset()
HS._hook()
check("MI0 (review) before round 16 runs in the game (no record): round 12's cap stays 250 and the destiny report keeps "
	"round 8's single station; the inert rows may be in", sys.modules["HzWorldwrightData"].SOL["cap"] == 250 and
	sys.modules["HzCrescendoData"].EXTRA_DESTINIES == D.DESTINIES_R8 and not errs(),
	(sys.modules["HzWorldwrightData"].SOL, errs()))
standard()
WW = sys.modules["HzWorldwrightData"]
m1 = WW.STAGES[0]["bonus"]
idM1 = id(m1)
for k in range(3):
	HS._hook()
rows = {}
for s in WW.STAGES:
	rows[s["id"]] = [x for x in s["bonus"] if x[1][0][1].startswith("BUILDING_HZ_SW_BEAM_M_B")]
check("MI1 _hook three times: M1 M2 V1 V2 each get the five mirror rows ONCE (5/10/20/40/80 percent), M3 L1 V3 none; the "
	"list object is the same (round 12's cache keeps it); cap 250 -> 400",
	[len(rows[k]) for k in ("M1", "M2", "V1", "V2", "M3", "L1", "V3")] == [5, 5, 5, 5, 0, 0, 0] and
	id(WW.STAGES[0]["bonus"]) == idM1 and rows["M1"][4] == (80, [("building", "BUILDING_HZ_SW_BEAM_M_B16")]) and
	WW.SOL["cap"] == 400 and HS.HOOKS["mirrors"] and not errs(), (rows, WW.SOL))
makeWorldwrightData(cap=500)
HS._mods.clear()
HS._hook()
check("MI2 a higher cap is never lowered (500 stays)", sys.modules["HzWorldwrightData"].SOL["cap"] == 500)
makeWorldwrightData()
HS._mods.clear()
HS._hook()
capOn = sys.modules["HzWorldwrightData"].SOL["cap"]
dOn = sys.modules["HzCrescendoData"].EXTRA_DESTINIES == D.DESTINIES_R16
saveRec = STORE.pop(("Horizons", "sunward"))			# another game (without round 16 activity) is loaded
HS._hook()
check("MI4 (review) another game loaded in the same session: the cap goes back to the file's 250 and the destiny report "
	"to round 8's station", capOn == 400 and dOn and sys.modules["HzWorldwrightData"].SOL["cap"] == 250 and
	sys.modules["HzCrescendoData"].EXTRA_DESTINIES == D.DESTINIES_R8 and
	getattr(sys.modules["HzWorldwrightData"], "_hzSunwardCap", None) is None,
	(capOn, dOn, sys.modules["HzWorldwrightData"].SOL))
STORE[("Horizons", "sunward")] = saveRec
sys.modules["HzWorldwrightData"] = None
HS._mods.clear()
HS._hook()
check("MI3 round 12 absent: the mirror hook is off, no error", HS.HOOKS["mirrors"] is False and not errs(), errs())

# ================================================================== K. the Keystone, the Epilogue, the destinies


def keyGame(spec, humans=(0, 1), nPlayers=3):
	"""spec = [(owner, fields)] laid straight into the ledger; the world step of the next turn awards."""
	standard(nPlayers=nPlayers, humans=humans)
	r = rec()
	ring = r["ring"]
	k = 0
	t = 3
	for iOwner, n in spec:
		for j in range(n):
			r["f"][ring[k]] = [iOwner, t]
			W.feat[ring[k]] = F("C")
			k += 1
		if iOwner >= 0 and iOwner in r["p"]:
			r["p"][iOwner]["ff"] = t
		t += 1
	run(5)
	return rec()

r = keyGame([(0, 30), (1, 20), (-1, 44)])		# r20: the stage filler was AI 2 (a candidate now): unowned
check("K1 stage 5 (94 of 104): the human leader with 30 fields (>= 25 percent = 26) gets the Keystone in its capital; "
	"no module line to it (X8: batch SF's story tells it); the other human, who has not met it, hears one line of an "
	"unknown power", r["key"] == 0 and B(D.B_KEYSTONE) in W.players[0].capital.b and
	len(msgsOf(0, "TXT_KEY_HZ_SW_KEYSTONE")) == 0 and
	msgsOf(1, "TXT_KEY_HZ_SW_KEYSTONE") == [u"TXT_KEY_HZ_SW_KEYSTONE_UNKNOWN"],
	(r["key"], r["st"], msgsOf(0, "TXT_KEY_HZ_SW_KEYSTONE"), msgsOf(1, "TXT_KEY_HZ_SW_KEYSTONE")))
for t in range(6, 12):
	run(t)
check("K1b X8: six more pulses write no Keystone line again (the award runs once: key is set)",
	len(msgsOf(0, "TXT_KEY_HZ_SW_KEYSTONE")) == 0 and len(msgsOf(1, "TXT_KEY_HZ_SW_KEYSTONE")) == 1 and
	rec()["key"] == 0 and not errs(), (msgsOf(0, "TXT_KEY_HZ_SW_KEYSTONE"), msgsOf(1, "TXT_KEY_HZ_SW_KEYSTONE")))
fresh()
reset(humans=(0, 1))
W.teams[1].met = {0: 1}
giveSO()
for t in range(1, 5):
	D.FEATURES_PER_TURN = 1000
	run(t)
D.FEATURES_PER_TURN = 12
r = rec()
for k in range(94):
	r["f"][r["ring"][k]] = [0, 3]
	W.feat[r["ring"][k]] = F("C")
r["p"][0]["ff"] = 3
run(5)
check("K1c X6: a human who met the holder reads its short description with a singular verb (\"Rome holds ...\")",
	rec()["key"] == 0 and msgsOf(1, "TXT_KEY_HZ_SW_KEYSTONE") == [u"TXT_KEY_HZ_SW_KEYSTONE_OTHER|Short_" + CIVS[0]],
	msgsOf(1, "TXT_KEY_HZ_SW_KEYSTONE"))
r = keyGame([(0, 25), (1, 25), (-1, 44)])		# r20: as K1
k1 = r["key"]
ring = r["ring"]
for j in range(94, 104):
	r["f"][ring[j]] = [-1, 5]
	W.feat[ring[j]] = F("C")
run(6)
check("K2 nobody at 25 percent with berths open: it waits; when no berth is open the leader gets it (tie 25 / 25: the "
	"earlier first field = player 0)", k1 == -1 and rec()["key"] == 0, (k1, rec()["key"]))
r = keyGame([(2, 94)], humans=(0,))
check("K3 (r20: was 'never an AI') an AI with 94 fields and no human field gets the Keystone in its capital",
	r["key"] == 2 and r["st"] == 5 and B(D.B_KEYSTONE) in W.players[2].capital.b, r["key"])
fresh()
reset()
W.players[1].capital.b[B(D.COORDINATOR)] = 1
giveSO()
run(1)
check("K4 a team that held the Coordinator before round 16 ran gets the Keystone at activation (rec old = [1])",
	rec()["old"] == [1] and B(D.B_KEYSTONE) in W.players[1].capital.b and
	len(msgsOf(1, "TXT_KEY_HZ_SW_KEYSTONE_OLD")) == 1, (rec()["old"], W.players[1].capital.b.keys()))
HC = sys.modules["HzCrescendo"]
check("K5 the Epilogue hook is in; round 8's own function kept", HC.swarmEpilogue is HS._epilogue and
	HS._ORIG[0] is HC.ORIGINAL)
a0 = HC.swarmEpilogue((TD(0),))
a1 = HC.swarmEpilogue((TD(1),))
RAISE["getTeam"] = RuntimeError
a2 = HC.swarmEpilogue((TD(0),))
del RAISE["getTeam"]
check("K6 the Epilogue: False without the Keystone (player 0), round 8's answer with it (player 1) and on an error",
	a0 is False and a1 == "orig" and a2 == "orig", (a0, a1, a2))
HS._hook()
HS._hook()
oldCopy = HS._epilogue
fresh()							# a Python reload: a new copy of the module, round 8 still holds the old copy's function
HS._hook()
check("K7 never hooked twice, never our own as the original: after two more hooks and a reload the original is round 8's "
	"function and the bound one the new copy's", HC.swarmEpilogue is HS._epilogue and HS._ORIG[0] is HC.ORIGINAL and
	HC.swarmEpilogue is not oldCopy, (HS._ORIG[0], HC.swarmEpilogue))
HD = sys.modules["HzCrescendoData"]
check("K8 the destiny report has three stations (First Collector Field, Swarm Keystone, Coordinator)",
	HD.EXTRA_DESTINIES == D.DESTINIES_R16 and HS.HOOKS["destiny"])
HD.EXTRA_DESTINIES = (("OTHER", "VICTORY_X", ()),)
HS._hook()
check("K9 a destiny table someone else changed is left alone", HD.EXTRA_DESTINIES == (("OTHER", "VICTORY_X", ()),))
for nm in ("HzCrescendo", "HzCrescendoData", "HzWorldwrightData", "HzVoyages"):
	sys.modules[nm] = None
fresh()
HS._hook()
check("K10 rounds 8, 12 and 15 all absent: every hook off, no error", HS.HOOKS == {"sails": False, "mirrors": False,
	"epilogue": False, "destiny": False} and not errs(), (HS.HOOKS, errs()))
r = keyGame([(1, 30), (0, 28), (-1, 36)])		# r20: as K1
k0 = r["key"]
W.players[1].alive = False
run(6)
check("K11 the Keystone's holder destroyed: the leader among the living players gets it", k0 == 1 and rec()["key"] == 0,
	(k0, rec()["key"]))

# ================================================================== AI. rivals
standard(nPlayers=5, humans=(0,))
for i in (1, 2, 3):
	W.players[i].gold = 10 ** 6
W.players[4].gold = 100							# too poor
r = rec()
ownB = [i for i in r["ring"] if W.feat[i] == F("BERTH")][40]
W.own[ownB] = 1
for t in range(5, 16):
	run(t)
n15 = len(rec()["f"])
run(16)
f16 = [(e[0]) for e in rec()["f"].values()]
own1 = rec()["f"].get(ownB)
for t in range(17, 22):
	run(t)
n21 = len(rec()["f"])
run(22)
n22 = len(rec()["f"])
check("AI1 lag 15 turns (tk 1 -> first field turn 16), then every 6 turns; 600 gold each; a poor AI buys nothing; AI 1 "
	"takes its own plot first", n15 == 0 and sorted(f16) == [1, 2, 3] and own1 == [1, 16] and n21 == 3 and n22 == 6 and
	W.players[1].gold == 10 ** 6 - 1200 and W.players[4].gold == 100, (n15, f16, own1, n21, n22, W.players[1].gold))
check("AI2 a rival field shows the stage look at once and the humans who met the AI hear of it",
	W.feat[ownB] == F("A") and len(msgsOf(0, "TXT_KEY_HZ_SW_RIVAL_FIELD")) == 0, W.feat[ownB])
W.teams[0].met = {1: 1}
for t in range(23, 29):
	run(t)
check("AI3 after meeting AI 1 the human hears of its next field, by AI 1's short description (X6: \"Rome has "
	"unfurled ...\")", msgsOf(0, "TXT_KEY_HZ_SW_RIVAL_FIELD") == [u"TXT_KEY_HZ_SW_RIVAL_FIELD|Short_" +
	CIVS[W.players[1].civ]], msgsOf(0, "TXT_KEY_HZ_SW_RIVAL_FIELD"))
D.AI_PERIOD = 1
D.AI_LAG = 0
humanF = {}
r = rec()
for k in r["ring"][:5]:
	if k not in r["f"]:
		r["f"][k] = [0, 20]
		W.feat[k] = F("C")
for k, e in rec()["f"].items():
	if e[0] == 0:
		humanF[k] = list(e)
W.players[4].gold = 10 ** 6
for t in range(30, 80):
	run(t)
by = {}
for e in rec()["f"].values():
	by[e[0]] = by.get(e[0], 0) + 1
aiAll = by.get(1, 0) + by.get(2, 0) + by.get(3, 0) + by.get(4, 0)
untouched = 1
for k, e in humanF.items():
	if rec()["f"].get(k) != e:
		untouched = 0
restoreConst()
check("AI4 (tightened by the review) the caps hold after the purchase: each AI at most 15 fields (15 percent of 104 = "
	"15.6), all AIs together exactly 46 (45 percent = 46.8); human fields untouched: %s" % by,
	max([by.get(i, 0) for i in (1, 2, 3, 4)]) <= 15 and aiAll == 46 and untouched, by)
standard(nPlayers=3, humans=(0,))
D.AI_ENABLED = 0
W.players[1].gold = 10 ** 6
for t in range(5, 40):
	run(t)
n0 = len(rec()["f"])
restoreConst()
standard(nPlayers=3, humans=(0,))
del W.teams[2].techs[TECH_SO]
W.players[2].gold = 10 ** 6
r = rec()
r["p"][2]["tk"] = -1
for t in range(5, 40):
	run(t)
mine2 = [e for e in rec()["f"].values() if e[0] == 2]
check("AI5 AI_ENABLED 0: no AI field; an AI without Swarm Orchestration buys none and keeps its gold",
	n0 == 0 and not mine2 and W.players[2].gold == 10 ** 6, (n0, mine2))

# ================================================================== DO. a destroyed owner
standard(nPlayers=3, humans=(0,))
r = rec()
ring = r["ring"]
for k in range(10):
	lay(1, ring[k], 5)
W.players[1].alive = False
for k in range(10, 16):
	lay(0, ring[k], 6)
run(6)
check("DO1 a destroyed owner's 10 fields stay and count for the stage (16 = Arcs) and for nobody's beam",
	rec()["st"] == 2 and len([e for e in rec()["f"].values() if e[0] == 1]) == 10 and not errs(), rec()["st"])
W.players[1].alive = True
W.players[1].civ = 8							# the slot is taken by another civilization
run(7)
check("DO2 a slot reused by another civilization: a fresh part, the old civilization's fields belong to nobody (-1)",
	rec()["p"][1]["civ"] == CIVS[8] and len([e for e in rec()["f"].values() if e[0] == -1]) == 10 and
	rec()["p"][1]["ff"] == -1, (rec()["p"][1], errs()))

# ================================================================== REC. the record
standard()
r = rec()
lay(0, r["ring"][0], 5)
saved = marshal.dumps(rec())
back = marshal.loads(saved)
check("REC1 the record is plain data: written and read back unchanged (marshal round trip), valid", back == rec() and
	HS._valid(back), "")
STORE[("Horizons", "sunward")] = {"v": 1, "f": "garbage"}
run(6)
r = rec()
check("REC2 a damaged record: set aside under 'bad', a fresh one made and the field rebuilt from the map at the first "
	"audit (owner = the plot's owner, here nobody)", r.get("bad") == {"v": 1, "f": "garbage"} and r["t0"] == 6 and
	r["scan"] == -1 and errs() != [], (r.get("bad"), r["t0"], r["scan"]))
run(7)
run(8)
run(9)
r = rec()
check("REC3 ... and rebuilt: the field feature is in the ledger again, the berths count again (104 places)",
	len(r["f"]) == 1 and r["n"] == 104, (r["f"], r["n"]))
fresh()
reset()
run(1)
check("REC4 no record and nobody at the technology yet: the first pulse makes it (t0 1) and starts the search",
	rec()["t0"] == 1 and rec()["scan"] == -1 and rec()["seed"] == 0, rec())

# ================================================================== ST. story rules and the Book
standard(nPlayers=3, humans=(0, 1))
W.teams[0].met = {1: 1}
r = rec()
ring = r["ring"]


def story(sTrig, iPlayer):
	return HS.storyCanDo((TD(iPlayer, TRIGGERS.index(sTrig)),))
s0 = [story("EVENTTRIGGER_HZ_SW_BERTHS", 0), story("EVENTTRIGGER_HZ_SW_TENTH_FIELD", 0),
	story("EVENTTRIGGER_HZ_SW_RIVAL", 0), story("EVENTTRIGGER_HZ_SW_FIRST_CUT", 0)]
for k in range(10):
	lay(0, ring[k], 5)
for k in range(10, 31):
	lay(1, ring[k], 5)
r["q"][idx(3, 30)] = [0, 5 - 15]
s1 = [story("EVENTTRIGGER_HZ_SW_TENTH_FIELD", 0), story("EVENTTRIGGER_HZ_SW_RIVAL", 0),
	story("EVENTTRIGGER_HZ_SW_RIVAL", 2), story("EVENTTRIGGER_HZ_SW_CROWDED", 0), story("EVENTTRIGGER_HZ_SW_CROWDED", 1),
	story("EVENTTRIGGER_HZ_SW_FIRST_CUT", 0), story("EVENTTRIGGER_HZ_SW_MASS_DRIVER", 0),
	story("EVENTTRIGGER_HZ_SW_HOLLOW", 0)]
HS.setDial(0, 2, 1)
s2 = [story("EVENTTRIGGER_HZ_SW_DIAL", 0), story("EVENTTRIGGER_HZ_SW_SAILS", 0), story("EVENTTRIGGER_HZ_SW_MIRRORS", 0)]
STORE[("Horizons", "worldwright")] = {"sol": {"st": {"M2": [1, 0, 100, 0, -1, -1]}}}
s3 = [story("EVENTTRIGGER_HZ_SW_MIRRORS", 0), story("EVENTTRIGGER_HZ_SW_SHADE", 0),
	story("EVENTTRIGGER_HZ_SW_NOT_A_RULE", 0)]
check("ST1 story rules: berths seeded; tenth field; rival (met, both hold fields) - not for a player without fields; "
	"crowded (others >= 1/5: 21 of 104 for player 0, not 10 for player 1); quarries by stage (opened 15 turns ago = deep); "
	"dial (changed, 8+ points); sails (none yet); mirrors / shade from round 12's record; an unknown trigger False",
	s0 == [True, False, False, False] and s1 == [True, True, False, True, False, True, True, False] and
	s2 == [True, False, False] and s3 == [True, False, False], (s0, s1, s2, s3))
s4 = [story(t, 0) for t in ("EVENTTRIGGER_HZ_SW_GLITTER", "EVENTTRIGGER_HZ_SW_ARCS", "EVENTTRIGGER_HZ_SW_RINGS",
	"EVENTTRIGGER_HZ_SW_VEIL", "EVENTTRIGGER_HZ_SW_ENTIRE")]
check("ST1b decision 11.2: a stage story only while its stage is the current one (stage 2 = Arcs): %s" % s4,
	s4 == [False, True, False, False, False], s4)
facts = HS.swarmFacts(0)
check("ST2 Book facts of player 0: the first field (turn 5), 10 fields (turn 5), the stages it saw (Glitter, Arcs)",
	facts == [(5, D.BOOK_FIRST_FIELD), (5, D.BOOK_FIELDS % {"n": 10}), (5, D.BOOK_STAGE % {"name": "Glitter"}),
	(5, D.BOOK_STAGE % {"name": "Arcs"})], facts)


class EM:
	def __init__(self):
		self.h = []

	def addEventHandler(self, ev, fn):
		self.h.append(ev)
em = EM()
del FACTS[:]
del TABS[:]
HS.HzSunward(em)
check("ST3 the BUG class: six handlers (buildingBuilt added by the review), the Book source registered once, no tab without batch SU",
	em.h == ["unitBuildImprovement", "unitBuilt", "OnLoad", "GameStart", "ModNetMessage", "buildingBuilt"] and
	FACTS == [HS.swarmFacts]
	and TABS == [], (em.h, FACTS, TABS))
sm = ModuleType("HzSunwardScreen")
sm.draw = lambda scr: None
sm.handle = lambda scr, name: False
sys.modules["HzSunwardScreen"] = sm
old = HS.swarmFacts
fresh()
HS.HzSunward(em)
sys.modules["HzSunwardScreen"] = None
check("ST4 after a reload: the old copy's Book source is replaced (one source), the Swarm tab registered as code 4 when "
	"SU is there", FACTS == [HS.swarmFacts] and old not in FACTS and len(TABS) == 1 and TABS[0][0] == 4 and
	TABS[0][1] == "HzSwarmTab", (FACTS, TABS))
gm0 = rec()["p"][0]["m"]
HS.giveMassCallback((7, TD(0)))
check("ST5 the story gift of mass (hzSunwardGiveMass): one field's worth (12 at Normal)", rec()["p"][0]["m"] == gm0 + 12,
	(gm0, rec()["p"][0]["m"]))

# ================================================================== API, cost
s = HS.summary(0)
sun, places = HS.chart()
ow = HS.owners(0)
pi0 = HS.playerInfo(0)
check("API1 the tab's read-only API: summary (stage 2, 104 places, 31 fields, thresholds), chart (109 Sun dots, 104 "
	"places), owners (player 1 first with 21, rel 'met'), playerInfo", s["stage"] == 2 and s["n"] == 104 and
	s["fields"] == 31 and len(sun) == 109 and len(places) == 104 and ow[0]["owner"] == 1 and ow[0]["rel"] == "met" and
	ow[1]["rel"] == "own" and pi0["fields"] == 10 and pi0["dial"] == [7, 0, 1, 0], (s, ow, pi0))
fc = HS.forecast()
check("API2 forecast: 31 fields laid in the last 20 turns, 11 more needed for Rings -> (3, 8 turns)", fc == (3, 8), fc)
standard(nPlayers=8, humans=(0,))
r = rec()
ring = r["ring"]
for k in range(80):
	r["f"][ring[k]] = [k % 8, 4]
	W.feat[ring[k]] = F("C")
r["st"] = 4
r["lk"] = 4
for i in W.sun:
	W.feat[i] = F("VEIL_A")
for t in range(5, 8):
	run(t)
c0 = CALLS[0]
run(8)
c1 = CALLS[0] - c0
check("COST1 a steady game turn of 8 players with 80 fields (no stage change, no audit, no keep turn for most): %d engine "
	"calls" % c1, c1 < 400 and not errs(), (c1, errs()))
s = HS.STATS
check("COST2 STATS are kept (pulse calls, world steps)", s["pulse"][0] > 0 and s["world"][0] > 0, s)
check("COST3 report() gives the bench its lines", len(HS.report()) >= 3, HS.report())

# ================================================================== W. removal (the CvRandomEventInterface block)
standard()
r = rec()
lay(0, r["ring"][0], 5)
saved = repr(rec())
blk = read(SW + '/_work/blocks_SW.md').split('```python\n')[1].split('```')[0]
ns = {}
sys.modules["HzSunward"] = None					# the module removed: "import HzSunward" fails
makeCrescendo()									# the game restarted: round 8's function is the file's own again
exec(compile(blk, "CvRandomEventInterface block", "exec"), ns)
w1 = ns["hzSunwardPulse"]((TD(0),))
w2 = ns["hzSunwardStory"]((TD(0, 1),))
ns["hzSunwardGiveMass"]((1, TD(0)))
check("W1 removal: the wrappers answer False without the module (each logged once), the record stays unread, round 8's "
	"Epilogue is the file's own", w1 is False and w2 is False and repr(rec()) == saved and
	ns["_hzSunwardFailed"] == ["hzSunwardPulse", "hzSunwardStory", "hzSunwardGiveMass"] and
	sys.modules["HzCrescendo"].swarmEpilogue is sys.modules["HzCrescendo"].ORIGINAL)
fresh()
ns = {}
exec(compile(blk, "CvRandomEventInterface block", "exec"), ns)
W.turn = 30
w3 = ns["hzSunwardPulse"]((TD(0),))
check("W2 installed again on turn 30: the record is found (t0 unchanged, the field kept), the pulse runs",
	w3 is False and rec()["t0"] == 1 and len(rec()["f"]) == 1 and rec()["wt"] == 30, (rec()["t0"], rec()["wt"]))
sys.modules["SdToolKit"] = None
fresh()
W.turn = 31
w4 = HS.pulse((TD(0),))
sys.modules["SdToolKit"] = sdtk
check("W3 without SdToolKit: the pulse returns False and notes it once", w4 is False and len(errs()) >= 1, errs())
check("W4 pulse with a broken argument: False", HS.pulse((None,)) is False)
check("W5 init.xml block names the module", '<events module="HzSunward"/>' in read(SW + '/_work/blocks_SW.md'))
gtx = read(SW + '/XML/GameText/Modules/Horizons/Horizons_SW_CIV4GameText.xml')
check("W6 X6 / X8 texts: the rival and Keystone lines take the short description with a singular verb, no line reads "
	"'The %s1', the holder's own Keystone line is gone (key and code)",
	'<English>%s1 has unfurled a collector field at the Sun.</English>' in gtx and
	'<English>%s1 holds the leading share' in gtx and 'The %s1' not in gtx and 'KEYSTONE_OWN' not in gtx and
	'KEYSTONE_OWN' not in SRC and 'getCivilizationAdjective(0),))' not in SRC)

# ================================================================== RV. the review's own checks (r16-rev-py)
# --- R2: automation of a human seat's work units (rule 11)
standard(nPlayers=3, humans=(0,))
a1 = list(W.auto)
r = rec()
check("RV1 R2: the first pulse of a human seat switches both builds OFF for its automated workers (quarry, field); the "
	"AI seats are not touched", sorted(a1) == [(0, B_FIELD, False), (0, B_QUARRY, False)] and
	len(r.get("aut", [])) == 2, (a1, r.get("aut")))
del W.auto[:]
for t in range(5, 12):
	run(t)
check("RV2 R2: recorded first, never asked again - a later choice of the player in the automation settings is left "
	"alone (no call in 7 more turns)", W.auto == [] and len(rec()["aut"]) == 2, W.auto)
fresh()
reset(nPlayers=3, humans=())
W.players[1].humanDisabled = True				# the player's seat under AI autoplay
giveSO()
run(1)
check("RV3 R2: a human seat under AI autoplay (isHumanDisabled) counts as human: its switches go off too",
	sorted(W.auto) == [(1, B_FIELD, False), (1, B_QUARRY, False)], W.auto)
del W.auto[:]
W.players[1].civ = 8							# the slot taken by another civilization
run(2)
check("RV4 R2: a slot reused by another civilization is asked again (its own key in the record)",
	sorted(W.auto) == [(1, B_FIELD, False), (1, B_QUARRY, False)] and len(rec()["aut"]) == 4, (W.auto, rec()["aut"]))

# --- rivals: the caps after the purchase, no walk when nothing is open
standard(nPlayers=3, humans=(0,))
D.AI_PERIOD = 1
D.AI_LAG = 0
D.AI_TOTAL_SHARE = 100
W.players[1].gold = 10 ** 6
for t in range(5, 60):
	run(t)
n1 = len([e for e in rec()["f"].values() if e[0] == 1])
restoreConst()
check("RV5 one AI alone with unlimited gold stops at 15 fields of 104 (15 percent = 15.6: a 16th would exceed it)",
	n1 == 15, n1)
standard(nPlayers=3, humans=(0,))
r = rec()
for i in r["ring"]:
	if i not in r["f"]:
		r["f"][i] = [0, 4]
		W.feat[i] = F("C")
W.players[1].gold = 10 ** 6
pr1 = r["p"][1]
pr1["tk"] = 0
pr1["ai"] = -1000
W.turn = 50
c0 = CALLS[0]
got = HS._rival(r, pr1, 1, W.players[1], 1, 50, 100)
c1 = CALLS[0] - c0
check("RV6 no berth open: the rival step returns at once (%d engine calls, no walk over the 104 ring plots)" % c1,
	got is False and c1 < 10, c1)

# --- the Sun search survives an engine failure half-way through a chunk
fresh()
reset()
giveSO()
D.SCAN_PER_TURN = 500
run(1)
run(2)
_realPlotByIndex = Map.plotByIndex
_cnt = [0]


def _failing(self, i):
	_cnt[0] = _cnt[0] + 1
	if _cnt[0] == 250:
		raise RuntimeError("engine failure half-way")		# plot 1249: after the six Mercury plots of chunk 1000-1499
	return _realPlotByIndex(self, i)
Map.plotByIndex = _failing
run(3)
Map.plotByIndex = _realPlotByIndex
for t in range(4, 9):
	run(t)
restoreConst()
r = rec()
sunU = {}
for i in r["sun"]:
	sunU[i] = 1
qpU = {}
for i in r["qp"]:
	qpU[i] = 1
check("RV7 an engine failure in the middle of a scan chunk: the chunk is read again, no Sun or quarry plot is counted "
	"twice (109 Sun plots, 8 quarry plots), the Sun found", r["scan"] == -1 and len(r["sun"]) == 109 and
	len(sunU) == 109 and len(r["qp"]) == len(qpU) == 8, (r["scan"], len(r["sun"]), len(r["qp"])))

# --- the Keystone is never taken from its holder
r = keyGame([(0, 30), (1, 20), (-1, 44)])		# r20: the stage filler was AI 2 (a candidate now): unowned
cap0 = W.players[0].capital
STORE[("Horizons", "sunward")] = {"v": 1, "f": "garbage"}		# the record damaged
for t in range(6, 31):
	run(t)
r = rec()
check("RV8 a damaged record is rebuilt: the Keystone already standing in player 0's capital is adopted (ks), never "
	"removed by the periodic check", B(D.B_KEYSTONE) in cap0.b and "ks" in r["p"][0] and r.get("bad") is not None,
	(cap0.b.keys(), r["p"].get(0)))
c2 = addCity(0, 2, 12)
W.players[0].capital = c2
r["p"][0].pop("ks", None)						# as if the part had never named it
run(31)
check("RV9 the capital moves while the part does not name the Keystone: it is adopted and moved to the new capital, "
	"not dropped", B(D.B_KEYSTONE) in c2.b and B(D.B_KEYSTONE) not in cap0.b and "ks" in rec()["p"][0],
	(c2.b.keys(), cap0.b.keys()))

# --- rule 11, tried to break: cities beside berths, Sun plots, fields and quarries; a whole game to stage 5
standard(nPlayers=4, humans=(0, 1))
r = rec()
ring = r["ring"]
cityPlots = []
for k in (3, 20, 47, 77, 101):
	i = ring[k]
	W.feat[i] = -1
	c = addCity(k % 2, i % W.w, i // W.w)
	cityPlots.append(i)
cityPlots.append(idx(4, 31))						# a city on Mercury beside quarries
addCity(0, 4, 31)
forbid = {}
for i in cityPlots:
	x = i % W.w
	y = i // W.w
	for dx in (-1, 0, 1):
		for dy in (-1, 0, 1):
			forbid[idx(x + dx, y + dy)] = 1
for i in (idx(3, 30), idx(4, 30), idx(5, 30), idx(3, 31), idx(5, 31)):
	W.feat[i] = F("CUT_A")
	r["q"][i] = [0, 1]
del W.writes[:]
t = 5
for k in range(len(ring)):
	if ring[k] in r["f"] or W.cityAt.get(ring[k]):
		continue
	lay(k % 2, ring[k], t)							# the engine's build put FILMS_NEW (also beside a city)
	if k % 9 == 0:
		t = t + 1
		run(t)
for t2 in range(t + 1, t + 70):
	run(t2)
bad = [w for w in W.writes if w[1] in forbid]
check("RV10 rule 11 under attack: five cities on the ring (beside the Sun, berths and fields) and one beside five "
	"quarries, every place laid, 70 turns to The Swarm Entire with veils and deep quarries: %d writes, none on a city "
	"plot or its eight neighbours" % len(W.writes), rec()["st"] == 5 and len(W.writes) > 100 and not bad and not errs(),
	(rec()["st"], bad[:5], errs()))

# --- GAMEOPTION_NO_EVENTS: the Coordinator carries the Keystone (no trigger ever runs in such a game)
fresh()
reset(nPlayers=3, humans=(0,))
W.options[5] = 1
HS.onLoad(())
cK = W.players[0].capital
cK.b[B(D.COORDINATOR)] = 1
c0 = CALLS[0]
HS.onBuildingBuilt((cK, B("BUILDING_OTHER")))
cOther = CALLS[0] - c0
HS.onBuildingBuilt((cK, B(D.COORDINATOR)))
check("RV11 no events: the Coordinator built -> the Keystone in the same city at once, one message to the human; any other "
	"building costs no engine call", B(D.B_KEYSTONE) in cK.b and len(msgsOf(0, "TXT_KEY_HZ_SW_KEYSTONE_ALONE")) == 1 and
	cOther == 0 and rec() is None, (cK.b.keys(), cOther))
W.players[2].capital.b[B(D.COORDINATOR)] = 1
HS.onBuildingBuilt((W.players[2].capital, B(D.COORDINATOR)))
HS.onBuildingBuilt((cK, B(D.COORDINATOR)))
check("RV12 no events: an AI team gets it the same way (the victory is the Coordinator alone again, as on a map without "
	"a Sun); a second Coordinator of the same team sets no second Keystone",
	B(D.B_KEYSTONE) in W.players[2].capital.b and len(msgsOf(0, "TXT_KEY_HZ_SW_KEYSTONE_ALONE")) == 1 and
	W.players[0].getBuildingCount(B(D.B_KEYSTONE)) == 1, W.players[2].capital.b.keys())
del cK.b[B(D.B_KEYSTONE)]						# lost (as with a captured city that held it)
HS.onLoad(())
check("RV13 no events: after a load a team holding the Coordinator without the Keystone gets it back",
	B(D.B_KEYSTONE) in cK.b, cK.b.keys())
fresh()
reset(nPlayers=3, humans=(0,))
HS.onLoad(())
cK = W.players[0].capital
cK.b[B(D.COORDINATOR)] = 1
HS.onBuildingBuilt((cK, B(D.COORDINATOR)))
check("RV14 with events on, building the Coordinator sets nothing (the pulse and the Keystone rule decide)",
	B(D.B_KEYSTONE) not in cK.b and not W.msgs, cK.b.keys())
fresh()
reset(sun=False)
giveSO()
run(1)
W.players[0].capital.b[B(D.COORDINATOR)] = 1		# built after the round's activation
for t in range(2, 4):
	run(t)
check("RV15 a map without a Sun: the human holding the Coordinator is TOLD why it carries the Keystone",
	len(msgsOf(0, "TXT_KEY_HZ_SW_KEYSTONE_ALONE")) == 1 and B(D.B_KEYSTONE) in W.players[0].capital.b, W.msgs)
check("RV16 every text key the review's paths asked for is in the batch's GameText", not BADKEYS, BADKEYS)

# --- the pulse never stops a turn: every engine call failing in turn
standard(nPlayers=3, humans=(0,))
lay(0, rec()["ring"][0], 5)
names = ["getCapitalCity", "getBuildingCount", "isHasTech", "getFeatureType", "setFeatureType", "changeHasBuilding",
	"getGold", "plotByIndex", "getTeam", "addMessage", "getGameTurn"]
okAll = 1
for k, nm in enumerate(names):
	RAISE[nm] = RuntimeError
	try:
		v = HS.pulse((TD(0),))
		v2 = HS.pulse((TD(1),))
		v3 = HS.storyCanDo((TD(0, TRIGGERS.index("EVENTTRIGGER_HZ_SW_BERTHS")),))
		HS.onUnitBuildImprovement((Unit(0, rec()["ring"][1]), B_FIELD, True))
		HS.onUnitBuilt((None, Unit(0, 0)))
		if v is not False or v2 is not False or v3 not in (True, False):
			okAll = 0
	except:
		okAll = 0
	del RAISE[nm]
	W.turn = W.turn + 1
check("RV17 no exception ever leaves an entry point: eleven engine calls made to fail one after the other (pulse, "
	"story, build event, unit built)", okAll and rec() is not None and HS._valid(rec()), errs()[:3])

# --- turn cost in engine calls (the bench measures the time)
standard(nPlayers=8, humans=(0,))
r = rec()
ring = r["ring"]
for k in range(80):
	r["f"][ring[k]] = [k % 8, 4]
	W.feat[ring[k]] = F("C")
r["st"] = 4
r["lk"] = 4
for i in W.sun:
	W.feat[i] = F("VEIL_A")
for t in range(5, 10):
	run(t)
c0 = CALLS[0]
run(10)
cA = CALLS[0] - c0
r["st"] = 5
c0 = CALLS[0]
run(11)
cL = CALLS[0] - c0
nW = writesOn(11)
check("RV18 engine calls (8 players, 80 fields, 104 places): an audit turn %d, a turn of %d look changes %d - both far "
	"below a scan turn (2 x SCAN_PER_TURN = 12,000 on the player's map)" % (cA, nW, cL),
	cA < 2000 and nW == D.FEATURES_PER_TURN and cL < 3000 and not errs(), (cA, cL, nW, errs()))

# ================================================================== P. patch 16.1 "Sun Room" (r16-py, 2026-12-08)
# P1 beam points by share (REF_PLACES 104), P2 rivals buy max(1, round(places / 104)) per purchase turn, P3 the veil from
# the rim inward, P4 one budget of FEATURES_PER_TURN (12) a turn shared with the rivals' new fields, P5 the sight at
# the Sun through the engine's rebuilt19 calls (B hzSetExtraSight, A changeVisibilityCount, neither = nothing).
restoreConst()
fresh()
ok = True
for st in range(6):
	for k in range(0, 105):
		if HS.beamPoints(k, st, 104) != min(D.MAX_POINTS, k * D.STAGE_MULT[st] // 100):
			ok = False
check("P1a 104 places: beam points exactly the old rule for every field count and stage; None / 0 places = 104",
	ok and HS.beamPoints(37, 3) == 37 * 125 // 100 and HS.beamPoints(37, 3, 0) == 46)
check("P1b by share: an entire swarm gives 156 at stage 5 on 104, 232 and 392 places; half of 232 gives 78; 60 of 208 "
	"at stage 5 give 45", HS.beamPoints(104, 5, 104) == 156 and HS.beamPoints(232, 5, 232) == 156 and
	HS.beamPoints(392, 5, 392) == 156 and HS.beamPoints(116, 5, 232) == 78 and HS.beamPoints(60, 5, 208) == 45 and
	HS.beamPoints(1, 1, 232) == 1, [HS.beamPoints(k, 5, 232) for k in (1, 2, 3, 116, 232)])
# (decision 42.1: the last term was "== 0" - one field of 232 gave no point; now the first field gives 1, see P6)
standard(nPlayers=3, humans=(0,))
r = rec()
for k in r["ring"][:60]:
	r["f"][k] = [0, 4]
	W.feat[k] = F("C")
for k in r["ring"][60:70]:
	r["f"][k] = [1, 4]
	W.feat[k] = F("C")
r["st"] = 5
r["lk"] = 5
pr0 = r["p"][0]
p104 = HS.beamOf(r, pr0, 60)[0]
row104 = [x["points"] for x in HS.owners(0)]
s104 = HS.summary(0)["whole"]
r["n"] = 208
p208 = HS.beamOf(r, pr0, 60)[0]
row208 = [x["points"] for x in HS.owners(0)]
s208 = HS.summary(0)["whole"]
run(5)
mk = list(rec()["p"][0]["mk"])
want = HS.beamOf(rec(), rec()["p"][0], 60)[2]
check("P1c the game: 60 fields at stage 5 give 90 points of 104 places, 45 of 208; the owners table (90, 15 -> 45, 7) and "
	"the tab's 'whole swarm' (156 both) follow; the capital's markers follow at the next pulse",
	p104 == 90 and p208 == 45 and row104 == [90, 15] and row208 == [45, 7] and s104 == 156 and s208 == 156 and
	mk == want and not errs(), (p104, p208, row104, row208, s104, s208, mk, want, errs()))

# P2: the 104-place test Sun with REF_PLACES 52 asks for two fields per purchase turn
standard(nPlayers=3, humans=(0,))
D.REF_PLACES = 52
W.players[1].gold = 10 ** 6
W.players[2].gold = 600 + 599					# one field's price and not two
W.teams[0].met = {1: 1, 2: 1}
for t in range(5, 17):
	run(t)
by = {}
for e in rec()["f"].values():
	by[e[0]] = by.get(e[0], 0) + 1
m1 = msgsOf(0, "TXT_KEY_HZ_SW_RIVAL_FIELD")
check("P2a round(places / REF): two fields in one purchase turn, each paid (1200 gold); a rival that can pay one buys "
	"one; one message per purchase turn and rival", by.get(1) == 2 and by.get(2) == 1 and
	W.players[1].gold == 10 ** 6 - 1200 and W.players[2].gold == 599 and len(m1) == 2, (by, W.players[1].gold,
	W.players[2].gold, m1))
D.AI_PERIOD = 1
D.AI_LAG = 0
D.AI_MAX_SHARE = 3						# 3 percent of 104 = 3.1 fields
for t in range(17, 25):
	run(t)
by = {}
for e in rec()["f"].values():
	by[e[0]] = by.get(e[0], 0) + 1
check("P2b the cap is checked before each field of a purchase turn: AI 1 stops at 3 of 104 (not 4)", by.get(1) == 3,
	by)
restoreConst()
check("P2c 232 places: two a turn; 104: one; 8: one; 392: four", [(n + 52) // 104 for n in (232, 104, 8, 392)] ==
	[2, 1, 0, 4] and max(1, (8 + 52) // 104) == 1)

# P3: the veil from the rim inward
standard()
r = rec()
for i in r["ring"][:73]:
	r["f"][i] = [0, 3]
	W.feat[i] = F("C")
for i in W.sun:
	W.feat[i] = F("VEIL_A")
r["st"] = 4
r["lk"] = 4
run(5)
for i in r["ring"][73:94]:
	r["f"][i] = [0, 5]
	W.feat[i] = F("C")
d0 = len(W.writes)
for t in range(6, 18):
	run(t)
veil = [x[1] for x in W.writes[d0:] if x[2] == F("VEIL_B")]
cx, cy = rec()["c"]
dist = [(i % W.w - cx) * (i % W.w - cx) + (i // W.w - cy) * (i // W.w - cy) for i in veil]
srt = list(dist)
srt.sort()
srt.reverse()
check("P3 The Veil -> The Swarm Entire: all 109 Sun plots, the farthest from the centre first (distance never grows), "
	"ties in plot order", len(veil) == 109 and dist == srt and dist[0] == max(dist) and dist[-1] == 0 and
	sorted(veil) == sorted(W.sun), (len(veil), dist[:5], dist[-5:]))

# P4: one budget a turn, the rivals' new fields included
standard(nPlayers=3, humans=(0,))
r = rec()
for i in r["ring"][:20]:
	r["f"][i] = [0, 3]
	W.feat[i] = F("A")
r["st"] = 2						# 20 of 104: stage 2 (15 percent) - the looks A -> B are owed
r["lk"] = 1
D.AI_LAG = 0
D.AI_PERIOD = 1
W.players[1].gold = 10 ** 6
for t in range(5, 9):
	run(t)
per = [writesOn(t) for t in range(5, 9)]
aiF = [i for i, e in rec()["f"].items() if e[0] == 1]
look = HS._ids["F"][D.FIELD_LOOK[rec()["st"]]]
shown = [W.feat[i] for i in aiF]
check("P4a the stage looks spend the turn's 12, then a rival's field waits: at most 12 writes a turn in all, the waiting "
	"look written first the next turn: %s" % per, max(per) <= 12 and sum(per) >= 20 and per[0] == 12 and
	len(aiF) == 4 and shown.count(look) >= 3, (per, aiF, shown, HS._lookDue))
due = HS._lookDue.keys()
check("P4b at most one rival look waits at the end (the last turn's field)", len(due) <= 1 and
	[i for i in due if i not in aiF] == [], due)
# a load with a look still owed: the audit after the load repairs it
if due:
	iDue = due[0]
else:
	iDue = aiF[-1]
	W.feat[iDue] = F("BERTH")
STORE[("Horizons", "sunward")] = marshal.loads(marshal.dumps(rec()))
HS.resetCaches()
run(9)
check("P4c after a load the owed look is not lost: the audit repairs the field that still shows a berth",
	W.feat[iDue] == HS._ids["F"][D.FIELD_LOOK[rec()["st"]]] and writesOn(9) <= 12, (W.feat[iDue], writesOn(9)))
n0 = HS._turnBudget(50)
n0[0] = 0
same = HS._turnBudget(50) is n0
fresh51 = HS._turnBudget(51)[0]
restoreConst()
check("P4d the budget: one list per game turn (shared), a new turn starts with FEATURES_PER_TURN = 12",
	same and fresh51 == 12 and D.FEATURES_PER_TURN == 12)

# P5: the sight
SIGHT = []


def _hzSet(self, iTeam, bOn):
	SIGHT.append(("B", self.i, iTeam, bOn))
	return True


def _cvc(self, iTeam, iChange, iInv, bUpd):
	SIGHT.append(("A", self.i, iTeam, iChange, iInv, bUpd))


def fogExpected():
	s = {}
	for i in W.sun:
		x = i % W.w
		y = i // W.w
		for dx in range(-3, 4):
			for dy in range(-3, 4):
				if 0 <= x + dx < W.w and 0 <= y + dy < W.h:
					s[idx(x + dx, y + dy)] = 1
	k = s.keys()
	k.sort()
	return k

standard(nPlayers=3, humans=(0,))
r = rec()
iMine = r["ring"][0]
iTheirs = r["ring"][50]
lay(0, iMine, 5)
run(5)
check("P5a an engine without the calls (rebuilt18): no sight call, no error", not SIGHT and not errs() and
	not HS.fogLog, (SIGHT, errs()))
Plot.hzSetExtraSight = _hzSet
FOG = fogExpected()
iOwned = None
for j in FOG:
	if W.ter[j] == T_RING and j != iMine and W.feat[j] == F("BERTH") and j != iTheirs:
		iOwned = j
		break
W.own[iOwned] = 1					# a plot of AI 1's borders inside the sight
run(6)
got = [x[1] for x in SIGHT if x[2] == 0]
check("P5b rebuilt19 (B): team 0, holding a field, gets hzSetExtraSight(team, True) on the Sun and every plot within 3 "
	"(%d plots), once each, but not on AI 1's plot (no meeting)" % len(FOG), sorted(got) == [j for j in FOG if
	j != iOwned] and len(got) == len(FOG) - 1 and [x for x in SIGHT if x[3] is not True] == [] and
	HS.fogLog[-1][1:] == (0, len(FOG) - 1, "B"), (len(got), len(FOG), HS.fogLog))
del SIGHT[:]
run(7)
check("P5c the next turn: nothing again (the engine keeps the flags), only the skipped plot is looked at", not SIGHT,
	SIGHT[:3])
W.own[iOwned] = -1
run(8)
check("P5d the plot leaves AI 1's borders: it gets its sight then", [x[1] for x in SIGHT] == [iOwned], SIGHT)
del SIGHT[:]
rec()["f"][iTheirs] = [1, 8]
W.feat[iTheirs] = F("A")
run(9)
t1 = [x[1] for x in SIGHT if x[2] == 1]
check("P5e AI 1 holds a field now: its team gets the same plots (its own plot included)", sorted(t1) == FOG, len(t1))
del SIGHT[:]
STORE[("Horizons", "sunward")] = marshal.loads(marshal.dumps(rec()))
HS.onLoad(())
c0 = len(SIGHT)
check("P5f a load: the engine forgot the flags, onLoad gives them again at once to both teams", c0 == 2 * len(FOG) and
	not errs(), (c0, errs()))
del SIGHT[:]
run(10)
check("P5g ... and the first turn after the load does not give them twice", not SIGHT, len(SIGHT))
del Plot.hzSetExtraSight
Plot.changeVisibilityCount = _cvc
HS.resetCaches()
run(11)
nA = len(SIGHT)
run(12)
nA2 = len(SIGHT) - nA
check("P5h only call A there: +1 (plain count, -1 = no invisible type, no plot-group update) once per team and game "
	"turn (the engine clears the counts each turn end); never a -1", nA == 2 * len(FOG) and nA2 == 2 * len(FOG) and
	[x for x in SIGHT if x[0] != "A" or x[3] != 1 or x[4] != -1 or x[5] is not False] == [], (nA, nA2))
del Plot.changeVisibilityCount
del SIGHT[:]
HS._retire(rec(), 1)
HS.resetCaches()
Plot.hzSetExtraSight = _hzSet
run(13)
teams = {}
for x in SIGHT:
	teams[x[2]] = 1
check("P5i an owner gone (-1): its fields give nobody sight; team 0 still sees", teams.keys() == [0], teams.keys())
del SIGHT[:]
fresh()
reset()
giveSO()
run(1)
check("P5j while the Sun is searched (no record of fields): no sight call", not SIGHT and not errs())
del Plot.hzSetExtraSight
check("P5k fields are never removed from the ledger: no line of the module deletes from rec[\"f\"]",
	SRC.count('del rec["f"]') == 0 and SRC.count('del f[') == 0 and read(PY + "/HzSunward.py").count('["f"].pop') == 0)
restoreConst()

# ================================================================== review 16.1 (grow\REVIEW_161.md): R3
# R3: a C2C_Sol map grown east (188 x 164) whose round-16 record is not converted yet: the module waits
Map.getMapScriptName = lambda self: W.script
fresh()
reset(w=188, h=164)
W.script = "C2C_Sol"
giveSO()
STORE[("Horizons", "sunroom")] = {"st": "stopped"}
STORE[("Horizons", "growremap")] = {"v": 1, "grid": [164, 164, 188], "done": {"deeptime": [1, 0]}}
run(1)
run(2)
check("RV19 R3 grown map, 'sunward' not remapped (HzGrow stopped): no record made, nothing written, one note",
	rec() is None and not W.writes and len(errs()) == 1, (rec(), len(W.writes), errs()))
STORE[("Horizons", "growremap")]["done"]["sunward"] = [3, 0]
run(3)
check("RV20 R3 ... once HzGrowRemap has converted it (the flag set later in the same session): the module runs",
	rec() is not None and rec().get("v") == D.VERSION, rec())
fresh()
reset(w=188, h=164)
W.script = "C2C_Sol.py"
giveSO()
STORE[("Horizons", "sunroom")] = {"st": "new"}
run(1)
check("RV21 R3 a v5 game laid out by the map script (HzGrow 'new'): no wait", rec() is not None)
fresh()
reset(w=188, h=164)
W.script = "Pangaea"
giveSO()
run(1)
check("RV22 R3 another script on a 188 x 164 grid: no wait", rec() is not None)
fresh()
reset(w=188, h=164)
W.script = "C2C_Sol"
giveSO()
run(1)
check("RV23 R3 a grown C2C_Sol map with no HzGrow record at all: waits (the conversion never ran)", rec() is None and
	not W.writes)
fresh()
reset()
W.script = "C2C_Sol"
giveSO()
run(1)
check("RV24 R3 a 40 x 40 C2C_Sol map (any grid but 188 x 164): no wait, no script lookup needed", rec() is not None)
del Map.getMapScriptName
STORE.clear()
restoreConst()

# ================================================================== decision 42.1 (bench N1): the first field gives 1 point
fresh()
ok = True
bad = []
for st in range(6):
	for k in (1, 2):
		if HS.beamPoints(k, st, 232) != 1:
			ok = False
			bad.append((k, st, HS.beamPoints(k, st, 232)))
	if HS.beamPoints(0, st, 232) != 0 or HS.beamPoints(0, st, 104) != 0 or HS.beamPoints(0, st) != 0:
		ok = False
		bad.append((0, st))
	if HS.beamPoints(3, st, 232) != 3 * D.STAGE_MULT[st] * 104 // 23200:
		ok = False
		bad.append((3, st, HS.beamPoints(3, st, 232)))
	for k in range(0, 105):
		if HS.beamPoints(k, st, 104) != min(D.MAX_POINTS, k * D.STAGE_MULT[st] // 100):
			ok = False
			bad.append((k, st, 104))
check("P6a 1 and 2 fields of 232 give 1 point at every stage; 0 fields give 0 (232, 104, None places); 3 of 232 by the "
	"share rule as before; every 104-place value as before; 232 of 232 at stage 5 still 156",
	ok and HS.beamPoints(232, 5, 232) == 156 and HS.beamPoints(3, 1, 232) == 1 and HS.beamPoints(1, 0, 10 ** 6) == 1,
	bad)
standard(nPlayers=3, humans=(0,))
r = rec()
r["n"] = 232
r["st"] = 1
r["lk"] = 1
k0 = r["ring"][0]
r["f"][k0] = [0, 4]
W.feat[k0] = F("C")
pr0 = r["p"][0]
b1 = HS.beamOf(r, pr0, 1)
row1 = [(x["owner"], x["points"]) for x in HS.owners(0)]
run(2)
mk = list(rec()["p"][0]["mk"])
want = HS.beamOf(rec(), rec()["p"][0], 1)[2]
check("P6b the game: one field of 232 at stage 1 - beam 1 point, split by the dial (shares sum to 1), the owners row "
	"shows 1, the capital's markers follow at the next pulse, no error", b1[0] == 1 and b1[1][0] + b1[1][1] + b1[1][2] +
	b1[1][3] == 1 and row1 == [(0, 1)] and mk == want and not errs(), (b1, row1, mk, want, errs()))
restoreConst()

# ================================================================== R20. computer players and the Keystone (2026-12-13)
# the user: "they should be able to win the Swarm keystone as well" - HzSunwardData section rivals (r20)
for _k, _v in R20CONST.items():
	CONST[_k] = _v
restoreConst()


def quarryMass(opened, tEnd):
	"""Mass a set of quarries gives from their opening turns to tEnd (Normal speed: stage 2 at 15, 3 at 45 turns)."""
	n = 0
	for t0 in opened:
		for age in range(0, tEnd - t0 + 1):
			if age >= 45:
				n += 3
			elif age >= 15:
				n += 2
			else:
				n += 1
	return n

standard(nPlayers=3, humans=(0,))
W.players[1].gold = 10 ** 7
W.players[2].gold = 500							# too poor for a quarry (1,000 gold)
for t in range(5, 30):
	run(t)
r = rec()
p1 = r["p"][1]
aq1 = p1.get("aq")
n1 = len([e for e in r["f"].values() if e[0] == 1])
n2 = len([e for e in r["f"].values() if e[0] == 2])
inc = quarryMass([5, 13, 21, 29], 29)
check("R20-1 an AI with Mercury Disassembly opens a virtual quarry every 8 turns (1,000 gold each); a poor AI opens none "
	"and lays no field", aq1 == [5, 13, 21, 29] and r["p"][2].get("aq", []) == [] and n2 == 0, (aq1, n2))
check("R20-2 every AI field costs 12 mass and 1,500 gold: mass = income - 12 x fields, gold = 4 quarries + fields "
	"(%d fields, income %d)" % (n1, inc), n1 >= 3 and p1["m"] == inc - 12 * n1 and
	W.players[1].gold == 10 ** 7 - 4 * 1000 - 1500 * n1, (n1, inc, p1["m"], W.players[1].gold))
check("R20-3 the virtual quarries leave no trace on the map (no quarry ledger entry, no map write for them) and no error",
	r["q"] == {} and not errs(), (r["q"], errs()))
del W.teams[2].techs[TECH_MD]
W.players[2].gold = 10 ** 7
for t in range(30, 40):
	run(t)
check("R20-4 an AI without Mercury Disassembly opens no virtual quarry (and so buys no field)",
	rec()["p"][2].get("aq", []) == [] and len([e for e in rec()["f"].values() if e[0] == 2]) == 0, rec()["p"][2])

# the caps: two rich AIs with a full stock every turn
standard(nPlayers=3, humans=(0,))
D.AI_PERIOD = 1
D.AI_LAG = 0
D.AI_BUY_MULT = 50
for i in (1, 2):
	W.players[i].gold = 10 ** 8
for t in range(5, 60):
	for i in (1, 2):
		if i in rec()["p"]:
			rec()["p"][i]["m"] = 144
	run(t)
by = {}
for e in rec()["f"].values():
	by[e[0]] = by.get(e[0], 0) + 1
restoreConst()
check("R20-5 the caps hold: one AI at most 50 percent of the places (52 of 104); no total cap (AI_TOTAL_SHARE 100): "
	"two AIs fill every place: %s" % by, max(by.get(1, 0), by.get(2, 0)) <= 52 and by.get(1, 0) + by.get(2, 0) == 104,
	(by, rec()["st"]))
r = rec()
lead = 1
if by.get(2, 0) > by.get(1, 0):
	lead = 2
check("R20-6 a swarm built by AIs alone reaches The Swarm Entire and the leading AI (52, more than a quarter) gets the "
	"Keystone in its capital", r["st"] == 5 and r["key"] == lead and B(D.B_KEYSTONE) in W.players[lead].capital.b,
	(r["st"], r["key"], lead))

# the Coordinator stand-in
r = keyGame([(2, 94)], humans=(0,))
del W.teams[2].techs[TECH_MD]					# no virtual quarries here: the gold counts the Coordinator alone
W.coordTech = 2									# TECH_OTHER
HS._ids["coordTech"] = 2						# the ids were resolved (in keyGame) before the fixture named the tech
W.players[2].gold = 10 ** 7
for t in range(6, 9):
	run(t)
noTech = (B(D.COORDINATOR) not in W.players[2].capital.b and W.players[2].gold == 10 ** 7)
W.teams[2].techs[2] = 1
W.canBuild[(2, 200, B(D.COORDINATOR))] = True
run(9)
ownBuild = (B(D.COORDINATOR) not in W.players[2].capital.b and W.players[2].gold == 10 ** 7)
W.canBuild = {}
W.victoryValid = False
run(10)
noVictory = (B(D.COORDINATOR) not in W.players[2].capital.b and W.players[2].gold == 10 ** 7)
W.victoryValid = True
check("R20-7 no stand-in without the Coordinator's technology, while a city of the AI can build it itself, or with the "
	"Dyson victory switched off", noTech and ownBuild and noVictory, (noTech, ownBuild, noVictory))
run(11)
check("R20-8 the Keystone holder pays 300 percent of the Coordinator's 80,000 (240,000 gold) and raises it in its capital; "
	"the human, who has not met it, hears of an unknown power", B(D.COORDINATOR) in W.players[2].capital.b and
	W.players[2].gold == 10 ** 7 - 240000 and rec()["p"][2].get("cg") == 240000 and
	msgsOf(0, "TXT_KEY_HZ_SW_COORD_AI") == [u"TXT_KEY_HZ_SW_COORD_AI_UNKNOWN"],
	(W.players[2].capital.b.keys(), W.players[2].gold, rec()["p"][2].get("cg"), msgsOf(0, "TXT_KEY_HZ_SW_COORD_AI")))
for t in range(12, 16):
	run(t)
check("R20-9 raised once: no second payment or message, no error", W.players[2].gold == 10 ** 7 - 240000 and
	len(msgsOf(0, "TXT_KEY_HZ_SW_COORD_AI")) == 1 and not errs(), (W.players[2].gold, errs()))
r = keyGame([(2, 94)], humans=(0,))
del W.teams[2].techs[TECH_MD]
W.coordTech = -1
W.players[2].gold = 1000000
run(6)
g6 = W.players[2].gold
run(7)
check("R20-10 a poorer AI pays at most 20 percent of its treasury a turn (200,000, then the 40,000 still owed) and keeps "
	"the payment in its part (cg)", g6 == 800000 and W.players[2].gold == 760000 and rec()["p"][2].get("cg") == 240000 and
	B(D.COORDINATOR) in W.players[2].capital.b, (g6, W.players[2].gold, rec()["p"][2].get("cg")))
restoreConst()

# ================================================================== T. Types missing -> dormant
fresh()
reset()
W.features.remove(D.FEATURES["VEIL_B"])
giveSO()
run(1)
c0 = CALLS[0]
HS.onUnitBuildImprovement((Unit(0, 0), B_FIELD, True))
check("T1 a required Type missing (VEIL_B): dormant - no record, no map write, one log line, the build event costs "
	"nothing", rec() is None and not W.writes and len(errs()) == 1 and CALLS[0] == c0, (rec(), errs()))
check("T2 every text key the module asked for is in the batch's GameText", not BADKEYS, BADKEYS)

# ------------------------------------------------------------------ result
lines = []
nFail = 0
for name, ok, detail in RESULTS:
	if ok:
		lines.append("PASS  " + name)
	else:
		nFail = nFail + 1
		lines.append("FAIL  " + name + "   [" + detail[:600] + "]")
lines.append("interpreter: Python %s" % sys.version.split()[0])
lines.append("RESULT: %d checks, %d failed" % (len(RESULTS), nFail))
out = open(HZ_OUT, "w")
out.write("\n".join(lines) + "\n")
out.write("\n--- stderr of the module (first 40 lines) ---\n" + "".join(ERR.lines[:40]))
out.close()
