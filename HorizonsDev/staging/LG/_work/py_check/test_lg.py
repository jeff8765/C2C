# Proof (c) of batch LG: offline test of HzGrandeur.py against a STRICT fake engine. Runs UNCHANGED under the game's
# own interpreter (python24.dll, Python 2.4.1, no standard library) and under Python 3:
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <HZ>\staging\LG\_work\py_check\run_py24.ps1
#       -Script <HZ>\staging\LG\_work\py_check\test_lg.py -Dir <HZ> -Out <result file>
#   python test_lg.py <HZ> <result file>
# The fake classes have ONLY the methods the module may call (an unknown one raises AttributeError, which the module
# logs - every test also checks that nothing was logged unless it expects so). Engine calls are counted. The module
# under test is staging\LG\Python\Contrib\HzGrandeur.py; round 7's INSTALLED HzTapestry.py is loaded as it is (the
# prospectors call its _bonusTerrains, _target and _ranges); the tables are a test table plus the REAL generated
# HzGrandeurData.py (structure, text keys) and the REAL GameText file of the batch (every key the module asks for).
import sys

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]

ModuleType = type(sys)
LG_DIR = HZ_DIR + '/staging/LG'
MOD_DIR = HZ_DIR + '/..'
RESULTS = []


def check(name, ok, detail=""):
	RESULTS.append((name, bool(ok), detail))


def read(path):
	f = open(path, 'rb')
	data = f.read()
	f.close()
	if not isinstance(data, str):
		data = data.decode('latin-1')
	return data.replace('\r\n', '\n')

# ------------------------------------------------------------------ call counting
CALLS = [0]
RAISE = {}				# method name -> exception class to raise (tests of the defensive paths)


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

# ------------------------------------------------------------------ fake infos


class Info:
	def __init__(self, sType, desc=None, button="btn"):
		self.t = sType
		self.d = desc or sType
		self.b = button

	def getType(self):
		return self.t

	def getDescription(self):
		return self.d

	def getButton(self):
		return self.b
counted(Info)


class BonusInfo:
	def __init__(self, sType, terrains, reveal=-1, bclass=0, urange=0, minland=0, randapp=300, perplayer=0,
				tilesper=0, order=9, latmax=None):
		self.latmax = latmax
		self.t = sType
		self.terr = terrains
		self.reveal = reveal
		self.bclass = bclass
		self.urange = urange
		self.minland = minland
		self.randapp = randapp
		self.perplayer = perplayer
		self.tilesper = tilesper
		self.order = order
		self.rolls = 0

	def getType(self):
		return self.t

	def getDescription(self):
		return "Res" + self.t[9:]

	def getButton(self):
		return "bbtn"

	def getTechReveal(self):
		return self.reveal

	def getBonusClassType(self):
		return self.bclass

	def getUniqueRange(self):
		return self.urange

	def getMinLandPercent(self):
		return self.minland

	def isTerrain(self, i):
		return i in self.terr

	def isFeatureTerrain(self, i):
		return False

	def getRandAppearance(self):
		self.rolls = self.rolls + 1
		return self.randapp

	def getPercentPerPlayer(self):
		return self.perplayer

	def getTilesPer(self):
		return self.tilesper

	def getPlacementOrder(self):
		return self.order
counted(BonusInfo)


class BonusClassInfo:
	def __init__(self, r):
		self.r = r

	def getUniqueRange(self):
		return self.r
counted(BonusClassInfo)

# ------------------------------------------------------------------ fake world


class Plot:
	def __init__(self, x, y, terrain, water=False, area=1):
		self.x = x
		self.y = y
		self.terrain = terrain
		self.bonus = -1
		self.impr = -1
		self.city = None
		self.owner = -1
		self.area = area
		self.water = water
		self.revealed = {}
		self.feature = -1

	def getTerrainType(self):
		return self.terrain

	def getBonusType(self, iTeam):
		return self.bonus

	def canHaveBonus(self, iBonus, bIgnoreLatitude):
		if iBonus < 0:
			return True
		if self.bonus >= 0:
			return False
		b = W.bonuses[iBonus]
		if not bIgnoreLatitude and b.latmax is not None and self.y > b.latmax:
			return False			# the fake's latitude: the row
		return self.terrain in b.terr

	def getFeatureType(self):
		return self.feature

	def isCity(self):
		return self.city is not None

	def getImprovementType(self):
		return self.impr

	def getArea(self):
		return self.area

	def isWater(self):
		return self.water

	def setBonusType(self, iBonus):
		W.placements.append((self.x, self.y, iBonus, self.bonus, self.impr, self.city is not None))
		self.bonus = iBonus

	def getOwner(self):
		return self.owner

	def isRevealed(self, iTeam, bDebug):
		return iTeam in self.revealed

	def getX(self):
		return self.x

	def getY(self):
		return self.y
counted(Plot)


class Map:
	def __init__(self, w, h):
		self.w = w
		self.h = h
		self.p = []
		for y in range(h):
			for x in range(w):
				self.p.append(Plot(x, y, 0))

	def numPlots(self):
		return len(self.p)

	def getGridWidth(self):
		return self.w

	def getGridHeight(self):
		return self.h

	def isWrapX(self):
		return False

	def isWrapY(self):
		return False

	def plotByIndex(self, i):
		return self.p[i]

	def plot(self, x, y):
		return self.p[y * self.w + x]

	def getNumBonuses(self, iBonus):
		n = 0
		for p in self.p:
			if p.bonus == iBonus:
				n = n + 1
		return n

	def getNumBonusesOnLand(self, iBonus):
		n = 0
		for p in self.p:
			if p.bonus == iBonus and not p.water:
				n = n + 1
		return n

	def getWorldSize(self):
		return 3
counted(Map)


class City:
	def __init__(self, owner, x, y, name="City"):
		self.owner = owner
		self.x = x
		self.y = y
		self.name = name
		self.b = {}

	def hasBuilding(self, i):
		return i in self.b

	def getX(self):
		return self.x

	def getY(self):
		return self.y

	def getOwner(self):
		return self.owner

	def getName(self):
		return self.name

	def getCultureLevel(self):
		return 1

	def getCityIndexPlot(self, i):
		# CvGlobals city plot order, as HzFirmament.CITY_PLOT_DX / DY
		x = self.x + HZF.CITY_PLOT_DX[i]
		y = self.y + HZF.CITY_PLOT_DY[i]
		if x < 0 or y < 0 or x >= W.map.w or y >= W.map.h:
			return None
		return W.map.plot(x, y)

	def isWorkingPlot(self, pPlot):
		return (pPlot.x, pPlot.y) in self.worked
counted(City)
City.worked = {}


class Player:
	def __init__(self, i, team, civ=0, human=False, npc=False, alive=True):
		self.i = i
		self.team = team
		self.civ = civ
		self.human = human
		self.npc = npc
		self.alive = alive
		self.cs = []
		self.capital = None
		self.ga = 0
		self.gamod = 0
		self.civdesc = "Civ%d" % i

	def isAlive(self):
		return self.alive

	def isNPC(self):
		return self.npc

	def isHuman(self):
		return self.human

	def isHumanDisabled(self):
		# review LG: C2C's AI autoplay (CvPlayer::setHumanDisabled) - isHuman is False then
		return getattr(self, "disabled", False)

	def getTeam(self):
		return self.team

	def getBuildingCount(self, iBuilding):
		n = 0
		for c in self.cs:
			if iBuilding in c.b:
				n = n + 1
		return n

	def getGoldenAgeTurns(self):
		return self.ga

	def getGoldenAgeLength(self):
		# CvPlayer::getGoldenAgeLength: max(1, GOLDEN_AGE_LENGTH x speed percent x (100 + modifier) / 100 / 100)
		v = (4 * W.speed * (100 + self.gamod) // 100) // 100
		if v < 1:
			v = 1
		return v

	def changeGoldenAgeTurns(self, n):
		self.ga = self.ga + n

	def getCivilizationType(self):
		return self.civ

	def getCivilizationShortDescription(self, iForm):
		return self.civdesc

	def getCapitalCity(self):
		return self.capital

	def cities(self):
		return list(self.cs)
counted(Player)


class Team:
	def __init__(self, i):
		self.i = i
		self.met = {i: 1}
		self.techs = {}

	def isHasMet(self, j):
		return j in self.met

	def isHasTech(self, t):
		return t in self.techs
counted(Team)


class Game:
	def __init__(self):
		self.turn = 0
		self.seed = 12345
		self.replays = []
		self.wb = False
		self.options = {}

	def getGameTurn(self):
		return self.turn

	def addReplayMessage(self, eType, ePlayer, szText, iX, iY, eColor):
		self.replays.append((eType, ePlayer, szText, iX, iY))

	def GetWorldBuilderMode(self):
		return self.wb

	def getSorenRandNum(self, n, why):
		self.seed = (self.seed * 1103515245 + 12345) % 2147483648
		return (self.seed // 65536) % n

	def countCivPlayersAlive(self):
		return 4

	def isOption(self, o):
		return o in self.options

	def getActivePlayer(self):
		return 0
counted(Game)


class GCClass:
	def getMAX_PC_PLAYERS(self):
		return 8

	def getMAX_PLAYERS(self):
		return 10

	def getPlayer(self, i):
		return W.players[i]

	def getTeam(self, i):
		return W.teams[i]

	def getGame(self):
		return W.game

	def getMap(self):
		return W.map

	def getNumBuildingInfos(self):
		return len(W.buildings)

	def getBuildingInfo(self, i):
		return W.buildings[i]

	def getNumEventTriggerInfos(self):
		return len(W.triggers)

	def getEventTriggerInfo(self, i):
		return W.triggers[i]

	def getNumTerrainInfos(self):
		return len(W.terrains)

	def getTerrainInfo(self, i):
		return W.terrains[i]

	def getNumMapBonuses(self):
		n = 0
		for b in W.bonuses:
			if b.order > -1:
				n = n + 1
		return n

	def getMapBonus(self, i):
		lst = []
		for k in range(len(W.bonuses)):
			if W.bonuses[k].order > -1:
				lst.append(k)
		return lst[i]

	def getBonusInfo(self, i):
		return W.bonuses[i]

	def getBonusClassInfo(self, i):
		if i <= 0:
			return None			# as CyGlobalContext.getBonusClassInfo does for class 0 (HzTapestry._ranges)
		return W.classes[i]

	def getCivilizationInfo(self, i):
		return W.civs[i]

	def getEventInfo(self, i):
		return W.events[i]

	def getInfoTypeForString(self, s):
		if s == "COLOR_HIGHLIGHT_TEXT":
			return 7
		raise KeyError("getInfoTypeForString(%s) - the module must not ask for Types this way" % s)

	def getDefineINT(self, s):
		if s == "BONUS_COUNT_PERCENTAGE_MODIFIER_ON_MORE_RESOURCES":
			return 50
		raise KeyError(s)
counted(GCClass)

MESSAGES = []
TEXTS_ASKED = []
ALL_TEXTS = []			# never cleared


class Translator:
	def getText(self, key, args):
		TEXTS_ASKED.append((key, len(args)))
		ALL_TEXTS.append((key, len(args)))
		parts = [key]
		for a in args:
			parts.append(str(a))
		return "|".join(parts)


class Interface:
	def addMessage(self, iPlayer, bForce, iLength, szString, szSound, eType, szIcon, eColor, iX, iY, bOff, bOn):
		MESSAGES.append((iPlayer, szString, eType, iX, iY, bOff))


class Enum:
	pass

IMT = Enum()
IMT.MESSAGE_TYPE_INFO = 0
IMT.MESSAGE_TYPE_MAJOR_EVENT = 2
RMT = Enum()
RMT.REPLAY_MESSAGE_MAJOR_EVENT = 1
GOT = Enum()
GOT.GAMEOPTION_MAP_MORE_RESOURCES = 77
GOT.GAMEOPTION_EXP_LARGER_CITIES = 78


class World:
	pass

W = World()


def newWorld(speed=600):
	W.speed = speed
	W.game = Game()
	W.map = Map(40, 30)
	W.buildings = []
	W.triggers = []
	W.terrains = [Info("TERRAIN_GRASS"), Info("TERRAIN_PLAINS"), Info("TERRAIN_OCEAN"), Info("TERRAIN_CISLUNAR_SPACE"),
		Info("TERRAIN_NOWHERE")]
	W.bonuses = []
	W.classes = {1: BonusClassInfo(2)}
	W.civs = [Info("CIVILIZATION_A"), Info("CIVILIZATION_B"), Info("CIVILIZATION_C")]
	W.players = []
	W.teams = []
	for i in range(10):
		W.teams.append(Team(i))
	W.placements = []
	W.events = [Info("EVENT_HZ_LG_SURVEYORS_1"), Info("EVENT_HZ_LG_SURVEYORS_2")]
	del MESSAGES[:]
	del TEXTS_ASKED[:]


ext = ModuleType("CvPythonExtensions")
ext.CyGlobalContext = GCClass
ext.CyTranslator = Translator
ext.CyInterface = Interface
ext.InterfaceMessageTypes = IMT
ext.ReplayMessageTypes = RMT
ext.GameOptionTypes = GOT
sys.modules["CvPythonExtensions"] = ext

STORE = {}
sdtk = ModuleType("SdToolKit")


def sdGetGlobal(mod, var):
	return STORE.get((mod, var))


def sdSetGlobal(mod, var, val):
	STORE[(mod, var)] = val
sdtk.sdGetGlobal = sdGetGlobal
sdtk.sdSetGlobal = sdSetGlobal
sys.modules["SdToolKit"] = sdtk

tb = ModuleType("traceback")


def print_exc():
	pass
tb.print_exc = print_exc
sys.modules["traceback"] = tb


def deepcopy(v):
	"""What a pickle round trip (BugData save / load) gives back: dicts, lists, tuples, strings, numbers."""
	if isinstance(v, dict):
		d = {}
		for k in v.keys():
			d[deepcopy(k)] = deepcopy(v[k])
		return d
	if isinstance(v, list):
		return [deepcopy(x) for x in v]
	if isinstance(v, tuple):
		return tuple([deepcopy(x) for x in v])
	return v


def load(name, path, extra=None):
	src = read(path)
	m = ModuleType(name)
	if extra:
		for k in extra.keys():
			setattr(m, k, extra[k])
	sys.modules[name] = m
	code = compile(src, path, "exec")
	exec(code, m.__dict__)
	return m

# ------------------------------------------------------------------ the tables under test
REAL = load("HzGrandeurData_real", LG_DIR + "/Python/Contrib/HzGrandeurData.py")
TD = ModuleType("HzGrandeurData")
sys.modules["HzGrandeurData"] = TD
CAPS = ["BUILDING_CAP_A", "BUILDING_CAP_B", "BUILDING_CAP_C", "BUILDING_CAP_D", "BUILDING_CAP_E", "BUILDING_CAP_F",
	"BUILDING_CAP_G"]
TD.CAPSTONES = tuple([(c, "TXT_KEY_HZ_LG_THREAD_" + c[-1], 11) for c in CAPS] +
	[("BUILDING_NOT_IN_GAME", "TXT_KEY_HZ_LG_THREAD_X", 7)])
TD.STORIES = {}
TD.PROSPECT = ()

G = load("HzGrandeur", LG_DIR + "/Python/Contrib/HzGrandeur.py")
SAID = []
G._say = SAID.append					# the module's log lines (PythonDbg.log in the game) are kept, not printed


def mdBlocks(text):
	"""[(file, anchor, where, body)] of a patch_*_LG.md, as apply_core_patch_lg.parse_md reads it (str.find only:
	the embedded interpreter has no re)."""
	out = []
	pos = 0
	target = None
	anchor = None
	while 1:
		i = text.find("```", pos)
		if i < 0:
			break
		j = text.find("\n", i)
		kind = text[i + 3:j].strip()
		k = text.find("\n```", j)
		body = text[j + 1:k + 1]
		pos = k + 4
		if kind == "file":
			target = body.strip()
		elif kind == "anchor":
			anchor = body
		elif kind in ("insert-before", "insert-after"):
			out.append((target, anchor, kind[7:], body))
	return out


def applyMd(src, blocks):
	for target, anchor, where, body in blocks:
		i = src.find(anchor)
		if i < 0 or src.find(anchor, i + 1) >= 0:
			raise ValueError("anchor not unique: " + anchor)
		if where == "after":
			i = i + len(anchor)
		src = src[:i] + body + src[i:]
	return src

TAP_SRC = read(MOD_DIR + "/Assets/Python/Contrib/HzTapestry.py")
TAP_MD = mdBlocks(read(LG_DIR + "/Python/patch_hztapestry_LG.md"))
TAP_PATCHED = applyMd(TAP_SRC, TAP_MD)
HZT = ModuleType("HzTapestry")
sys.modules["HzTapestry"] = HZT
exec(compile(TAP_PATCHED, "HzTapestry.py (installed + patch_hztapestry_LG.md)", "exec"), HZT.__dict__)
HZF = load("HzFirmament", MOD_DIR + "/Assets/Python/Contrib/HzFirmament.py")
GAMETEXT = read(LG_DIR + "/XML/GameText/Modules/Horizons/Horizons_LG_CIV4GameText.xml")


class Data:
	pass


def args(iPlayer, iTrigger=-1):
	d = Data()
	d.ePlayer = iPlayer
	d.eTrigger = iTrigger
	return [d]


def setupAges(speed=600):
	newWorld(speed)
	STORE.clear()
	G.resetCaches()
	del G._errors[:]
	for c in CAPS:
		W.buildings.append(Info(c, button="cap_" + c[-1]))
	W.buildings.append(Info("BUILDING_OTHER"))
	# players: 0 human (team 0), 1 AI (team 1), 2 AI (team 2, unmet by team 0), 3 AI in team 0, 4 barbarian (NPC),
	# 5 dead, 6 AI (team 6) with many cities, 7 AI (team 7)
	W.players = [Player(0, 0, 0, human=True), Player(1, 1, 1), Player(2, 2, 2), Player(3, 0, 0), Player(4, 4, 0, npc=True),
		Player(5, 5, 0, alive=False), Player(6, 6, 1), Player(7, 7, 2), Player(8, 8, 0, npc=True), Player(9, 9, 0, npc=True)]
	for p in W.players:
		c = City(p.i, 2 + p.i * 3, 5, "City%d" % p.i)
		p.cs.append(c)
		p.capital = c
	for a, b in ((0, 1), (1, 2), (0, 6), (1, 6), (0, 7)):
		W.teams[a].met[b] = 1
		W.teams[b].met[a] = 1


def give(iPlayer, cap, iCity=0):
	W.players[iPlayer].cs[iCity].b[CAPS.index(cap)] = 1


def pulse(iPlayer):
	return G.pulse(args(iPlayer))


def msgsFor(iPlayer):
	return [m for m in MESSAGES if m[0] == iPlayer]


def errorsClean(name):
	check(name + ": nothing logged", not G._errors, str(G._errors))

# ------------------------------------------------------------------ 1. Ages of Glory
setupAges()
W.game.turn = 10
give(0, "BUILDING_CAP_A")
r = pulse(0)
check("A1 the pulse answers False", r is False)
check("A1 first capstone: one Age", len(G.ageLog) == 1 and G.ageLog[0][2] == "BUILDING_CAP_A", str(G.ageLog))
check("A1 Snail (600): golden age 24 -> an Age of 8 turns", W.players[0].ga == 8, str(W.players[0].ga))
own = msgsFor(0)
check("A1 the builder gets one message (no popup exists in the fake: messages only)", len(own) == 1)
check("A1 the builder's message is the proclamation + 'a golden age of 8 turns', with an arrow to the city",
	own and own[0][1].startswith("TXT_KEY_HZ_LG_AGE_PROCLAIMED|TXT_KEY_HZ_LG_THREAD_A|Civ0") and
	"TXT_KEY_HZ_LG_AGE_GOLDEN|8" in own[0][1] and own[0][3] == W.players[0].capital.x and own[0][5], str(own))
check("A1 message type MAJOR_EVENT (turn log)", own and own[0][2] == IMT.MESSAGE_TYPE_MAJOR_EVENT)
check("A1 the team mate (player 3) gets the proclamation with the arrow, not the builder's golden-age line (review LG)",
	len(msgsFor(3)) == 1 and msgsFor(3)[0][1] == "TXT_KEY_HZ_LG_AGE_PROCLAIMED|TXT_KEY_HZ_LG_THREAD_A|Civ0" and
	msgsFor(3)[0][3] == W.players[0].capital.x)
check("A1 met players 1, 6, 7 get the proclamation without the turns and without coordinates",
	len(msgsFor(1)) == 1 and len(msgsFor(6)) == 1 and len(msgsFor(7)) == 1 and msgsFor(1)[0][1] ==
	"TXT_KEY_HZ_LG_AGE_PROCLAIMED|TXT_KEY_HZ_LG_THREAD_A|Civ0" and msgsFor(1)[0][3] == -1)
check("A1 unmet player 2 and the dead player 5 get nothing", not msgsFor(2) and not msgsFor(5))
check("A1 one replay line", len(W.game.replays) == 1 and W.game.replays[0][1] == 0)
rec = STORE.get(("Horizons", "grandeur"))
check("A1 the record holds the Age", rec and rec["p"][0]["ages"].get("BUILDING_CAP_A") == 10 and
	rec["p"][0]["civ"] == "CIVILIZATION_A", str(rec))
errorsClean("A1")
n = len(MESSAGES)
c0 = CALLS[0]
r = pulse(0)
check("A2 a second pulse in the same turn: nothing, two engine calls (getGame, getGameTurn)", r is False and
	len(MESSAGES) == n and CALLS[0] - c0 == 2 and len(G.ageLog) == 1, str(CALLS[0] - c0))
W.game.turn = 11
pulse(0)
check("A2 next turn: the Age is not proclaimed again", len(G.ageLog) == 1 and W.players[0].ga == 8)

# second and third capstone of an AI in the same turn, while its golden age runs
W.game.turn = 11
give(1, "BUILDING_CAP_B")
give(1, "BUILDING_CAP_C")
W.players[1].ga = 5
pulse(1)
check("A3 two capstones built in one turn: ONE Age this turn (table order: B)", len(G.ageLog) == 2 and
	G.ageLog[1][2] == "BUILDING_CAP_B")
check("A3 during a running golden age: 5 + 8 = 13, marked as running", W.players[1].ga == 13 and G.ageLog[1][4])
m1 = msgsFor(1)
check("A3 the AI builder's own line says 'lengthened'", m1 and "TXT_KEY_HZ_LG_AGE_EXTENDED|8" in m1[-1][1])
check("A3 the human (met) hears of the AI's Age", msgsFor(0)[-1][1] == "TXT_KEY_HZ_LG_AGE_PROCLAIMED|"
	"TXT_KEY_HZ_LG_THREAD_B|Civ1")
check("A3 player 2 (met by team 1) hears too", len(msgsFor(2)) == 1)
W.game.turn = 12
pulse(1)
check("A3 next turn: the second capstone (C)", len(G.ageLog) == 3 and G.ageLog[2][2] == "BUILDING_CAP_C" and
	W.players[1].ga == 21)
W.game.turn = 13
pulse(1)
check("A3 then nothing more", len(G.ageLog) == 3)
errorsClean("A3")

# save / load
saved = deepcopy(STORE[("Horizons", "grandeur")])
W.game.turn = 14
give(0, "BUILDING_CAP_D")
G.resetCaches()						# the session ends; a later session loads the save
STORE[("Horizons", "grandeur")] = deepcopy(saved)
pulse(0)
check("A4 after save / load: the new capstone D proclaims, A does not again", len(G.ageLog) == 1 and
	G.ageLog[0][2] == "BUILDING_CAP_D" and W.players[0].ga == 16, str(G.ageLog))
# an earlier save (turn runs backwards): its record has neither D; the per-turn memo is dropped
G.resetCaches()
STORE[("Horizons", "grandeur")] = deepcopy(saved)
W.game.turn = 20
pulse(0)
W.game.turn = 9
pulse(0)
check("A4 a game turn that runs backwards (another save) clears the per-turn memo; the record decides: no second Age",
	len(G.ageLog) == 1 and G._lastTurn == 9, str(G.ageLog))
errorsClean("A4")

# capstones built before round 11: four at the first pulse, one per turn
setupAges()
for c in ("BUILDING_CAP_A", "BUILDING_CAP_B", "BUILDING_CAP_E", "BUILDING_CAP_F"):
	give(2, c)
for t in range(30, 36):
	W.game.turn = t
	pulse(2)
	pulse(2)
turns = [e[0] for e in G.ageLog]
check("A5 four capstones from before the install: four Ages on four turns, never two on one", turns == [30, 31, 32, 33],
	str(turns))
check("A5 golden age 4 x 8 = 32 turns", W.players[2].ga == 32)
check("A6 a builder nobody (but team 1) has met: the human hears nothing", not msgsFor(0) and len(msgsFor(1)) == 4 and
	len(msgsFor(2)) == 4)
errorsClean("A5")

# NPC, dead, out of range
setupAges()
give(4, "BUILDING_CAP_A")
c0 = CALLS[0]
pulse(4)
pulse(5)
pulse(-1)
pulse(99)
check("A7 an NPC, a dead player, -1 and 99: no Age", not G.ageLog and not MESSAGES)
check("A7 ... for at most 6 engine calls each", CALLS[0] - c0 <= 24, str(CALLS[0] - c0))
errorsClean("A7")

# a slot taken over by another civilization starts afresh
setupAges()
W.game.turn = 3
give(1, "BUILDING_CAP_A")
pulse(1)
W.players[1].civ = 2
W.game.turn = 4
pulse(1)
check("A8 another civilization in the same slot: its capstone is proclaimed for it", len(G.ageLog) == 2 and
	STORE[("Horizons", "grandeur")]["p"][1]["civ"] == "CIVILIZATION_C")

# game speeds and the golden-age modifier
for speed, gamod, want in ((100, 0, 4), (600, 0, 8), (1000, 0, 13), (600, 50, 12), (25, 0, 4), (300, 0, 4)):
	setupAges(speed)
	W.players[0].gamod = gamod
	give(0, "BUILDING_CAP_A")
	W.game.turn = 1
	pulse(0)
	check("A9 speed %d, modifier %d: an Age of %d turns" % (speed, gamod, want), W.players[0].ga == want,
		str(W.players[0].ga))

# 160 cities and every capstone of the real table
setupAges()
big = W.players[6]
for k in range(159):
	big.cs.append(City(6, k % 40, 20 + k // 40))
for sType, sKey, iRound in REAL.CAPSTONES:
	W.buildings.append(Info(sType))
G.resetCaches()
TD.CAPSTONES = REAL.CAPSTONES
G._capstones()						# the name table of the session, built once (not a per-turn cost)
W.game.turn = 50
c0 = CALLS[0]
pulse(7)
quiet = CALLS[0] - c0
check("A10 a player without capstones, %d capstones in the table: one count per capstone (%d engine calls)" % (
	len(REAL.CAPSTONES), quiet), quiet <= len(REAL.CAPSTONES) + 8, str(quiet))
# the big player owns all of them (in its last city: the worst case for the arrow's city search)
for sType, sKey, iRound in REAL.CAPSTONES:
	big.cs[-1].b[[b.getType() for b in W.buildings].index(sType)] = 1
CALLS[0] = 0
pulse(6)
first = CALLS[0]
for t in range(51, 51 + len(REAL.CAPSTONES) + 2):
	W.game.turn = t
	pulse(6)
check("A10 160 cities, all %d capstones owned: one Age per turn, all of them" % len(REAL.CAPSTONES),
	len(G.ageLog) == len(REAL.CAPSTONES) and G.ageLog[0][0] == 50 and G.ageLog[-1][0] == 50 + len(REAL.CAPSTONES) - 1)
W.game.turn = 200
c0 = CALLS[0]
pulse(6)
steady = CALLS[0] - c0
# Player.getBuildingCount of the fake loops over the cities, but counts as ONE engine call, as CyPlayer's does
check("A10 afterwards, every turn: %d engine calls (one per capstone + a few), not per city" % steady,
	steady <= len(REAL.CAPSTONES) + 10, str(steady))
check("A10 a proclaiming turn with the capstone in the 160th city: %d engine calls" % first, first < 1000, str(first))
TD.CAPSTONES = tuple([(c, "TXT_KEY_HZ_LG_THREAD_" + c[-1], 11) for c in CAPS])
errorsClean("A10")

# SdToolKit missing; an engine failure
setupAges()
give(0, "BUILDING_CAP_A")
sys.modules["SdToolKit"] = None		# "import SdToolKit" fails
W.game.turn = 5
r = pulse(0)
check("A11 without SdToolKit: no Age (it could not be remembered), False, logged once", r is False and not G.ageLog
	and W.players[0].ga == 0 and "records" in G._errors)
sys.modules["SdToolKit"] = sdtk
setupAges()
give(0, "BUILDING_CAP_A")
RAISE["getBuildingCount"] = RuntimeError
W.game.turn = 5
r = pulse(0)
del RAISE["getBuildingCount"]
check("A12 an engine call that raises: False, nothing changed, logged once", r is False and not G.ageLog and
	"Ages" in G._errors)
RAISE["getGameTurn"] = RuntimeError
r = pulse(0)
del RAISE["getGameTurn"]
check("A12 a failure before anything: False", r is False and "pulse" in G._errors)

# the texts: every key the module asks for exists in the batch's GameText file, with as many parameters as given
setupAges()
give(0, "BUILDING_CAP_A")
W.players[0].ga = 3
W.game.turn = 1
pulse(0)
bad = []
for key, nArgs in TEXTS_ASKED:
	if key.startswith("TXT_KEY_HZ_LG_THREAD_") and key[-2:] in ("_A", "_B", "_C", "_D", "_E", "_F", "_G", "_X"):
		continue			# the test table's own thread keys
	i = GAMETEXT.find("<Tag>%s</Tag>" % key)
	if i < 0:
		bad.append(key + " missing")
		continue
	j = GAMETEXT.find("<English>", i)
	k = GAMETEXT.find("</English>", j)
	txt = GAMETEXT[j:k]
	nParams = 0
	for p in ("%s1", "%s2", "%d1", "%d2"):
		if p in txt:
			nParams = nParams + 1
	if nParams != nArgs:
		bad.append("%s: %d parameters, %d given" % (key, nParams, nArgs))
check("T1 every text key asked for is in Horizons_LG_CIV4GameText.xml with matching parameters", not bad and
	TEXTS_ASKED, str(bad))
missing = []
for sType, sKey, iRound in REAL.CAPSTONES:
	if GAMETEXT.find("<Tag>%s</Tag>" % sKey) < 0:
		missing.append(sKey)
check("T2 the real table: %d capstones (rounds 7 / 8 / 11: %d / %d / %d), every thread key in the GameText file" % (
	len(REAL.CAPSTONES), len([1 for c in REAL.CAPSTONES if c[2] == 7]), len([1 for c in REAL.CAPSTONES if c[2] == 8]),
	len([1 for c in REAL.CAPSTONES if c[2] == 11])), len(REAL.CAPSTONES) == 69 and not missing, str(missing))
types = {}
for c in REAL.CAPSTONES:
	types[c[0]] = 1
check("T3 the real table has no Type twice", len(types) == len(REAL.CAPSTONES))

# ------------------------------------------------------------------ 2. the story pacer
setupAges()
G.resetCaches()
STORY = {}
for era in range(1, 11):
	for rank in range(6):
		sType = "EVENTTRIGGER_HZ_E%s_E%02d_STORY_%d" % ("ABC"[rank // 2], era, rank)
		STORY[sType] = (era, rank)
		W.triggers.append(Info(sType))
W.triggers.append(Info("EVENTTRIGGER_OTHER"))
W.triggers.append(Info("EVENTTRIGGER_HZ_ZA_E03_ROUND7"))
TD.STORIES = STORY
TD.STORIES["EVENTTRIGGER_HZ_EC_E10_NOT_IN_GAME"] = (10, 5)
okAll = True
detail = ""
for era in range(1, 11):
	idx = [i for i in range(len(W.triggers)) if W.triggers[i].getType() in STORY and STORY[W.triggers[i].getType()][0] == era]
	fires = {}
	for t in range(1000, 1048):
		W.game.turn = t
		for i in idx:
			if G.storyTurn(args(0, i)):
				fires.setdefault(i, []).append(t)
	for i in idx:
		ts = fires.get(i, [])
		if len(ts) != 1:
			okAll = False
			detail = "era %d trigger %d fires %s" % (era, i, ts)
	slots = [fires[i][0] % 48 for i in idx if i in fires]
	slots.sort()
	if slots != [2, 10, 18, 26, 34, 42]:
		okAll = False
		detail = "era %d slots %s" % (era, slots)
	for s in slots:
		if s % 8 in (0, 4):
			okAll = False
			detail = "era %d slot %d meets round 7 / 8" % (era, s)
check("S1 every era: each of its six stories exactly once in 48 turns, slots 2 10 18 26 34 42 (never a round-7 "
	"multiple of 8 nor a round-8 8r + 4)", okAll, detail)
W.game.turn = 7
check("S2 a trigger that calls the pacer but is not in the table (and a round-7 one): False - never fires (review LG)",
	G.storyTurn(args(0, len(W.triggers) - 1)) is False and G.storyTurn(args(0, len(W.triggers) - 2)) is False)
d = Data()
check("S3 a malformed argument: False (never rather than unpaced - review LG), logged", G.storyTurn([d]) is False and
	"storyTurn" in G._errors)
check("S4 the real table is a dict of %d stories" % len(REAL.STORIES), isinstance(REAL.STORIES, dict))
# the REAL table through the pacer: every era it covers gets distinct slots, each story once per 48 turns
setupAges()
G.resetCaches()
for sType in REAL.STORIES.keys():
	W.triggers.append(Info(sType))
TD.STORIES = REAL.STORIES
perEra = {}
okReal = True
for i in range(len(W.triggers)):
	hits = []
	for t in range(480, 528):
		W.game.turn = t
		if G.storyTurn(args(0, i)):
			hits.append(t % 48)
	if len(hits) != 1:
		okReal = False
	else:
		era = REAL.STORIES[W.triggers[i].getType()][0]
		perEra.setdefault(era, []).append(hits[0])
for era in perEra.keys():
	s = perEra[era][:]
	s.sort()
	if len(s) != len(dict.fromkeys(s).keys()):
		okReal = False
eras = perEra.keys()
eras = list(eras)
eras.sort()
check("S5 the real table (%d stories, eras %s): each story exactly once per 48 turns, no two of an era on one turn" % (
	len(REAL.STORIES), eras), okReal)
TD.STORIES = {}

# ------------------------------------------------------------------ 3. the prospectors and the question


class Area:
	def __init__(self, i):
		self.i = i

	def getNumTiles(self):
		n = 0
		for p in W.map.p:
			if p.area == self.i:
				n = n + 1
		return n
counted(Area)
Map.getArea = lambda self, i: Area(i)


def setupMap(seed=777, withBonuses=True):
	setupAges()
	G.resetCaches()
	HZT.resetCaches()
	HZF.resetCaches()
	G.PROSPECT_CHUNK = 500
	G.setTestMode(False, 0)
	W.game.seed = seed
	M = W.map
	# areas: 1 grass (x 4-19, rows 0-24, 384 plots), 5 plains (x 20-39, rows 0-24, 500), 3 open space (x 0-3, rows 0-3,
	# 16), 6 grass strip x 0-3 rows 4-24 (84: under 100), 2 ocean rows 25-29 (185), 4 a grass island in it (15)
	for p in M.p:
		if p.y >= 25:
			if 34 <= p.x <= 38 and 26 <= p.y <= 28:
				p.terrain = 0
				p.area = 4
			else:
				p.terrain = 2
				p.water = True
				p.area = 2
		elif p.x < 4 and p.y < 4:
			p.terrain = 3
			p.area = 3
		elif p.x < 4:
			p.terrain = 0
			p.area = 6
		elif p.x < 20:
			p.terrain = 0
			p.area = 1
		else:
			p.terrain = 1
			p.area = 5
	for p in M.p:
		if not p.water and (p.x + p.y) % 3 == 0:
			p.impr = 1
	W.bonuses = [
		BonusInfo("BONUS_HZ_X", [0], reveal=3, randapp=300),							# grass, seen with tech 3
		BonusInfo("BONUS_HZ_Y", [1], bclass=1, randapp=500),							# plains, class range 2
		BonusInfo("BONUS_HZ_Z", [2], randapp=200),										# ocean
		BonusInfo("BONUS_HZ_W", [3], randapp=100),										# open space (area under 100)
		BonusInfo("BONUS_HZ_V", [0], randapp=300),										# already on the map
		BonusInfo("BONUS_HZ_U", [4], randapp=300),										# no ground anywhere
		BonusInfo("BONUS_OLD", [0, 1], randapp=300),									# a live resource
		BonusInfo("BONUS_HZ_NOMAP", [0], order=-1),										# not a map resource
		BonusInfo("BONUS_HZ_Q", [0, 1], randapp=300),									# grass and plains
	]
	M.plot(10, 10).bonus = 6
	M.plot(30, 10).bonus = 6
	if withBonuses:
		M.plot(12, 12).bonus = 4
	for p in W.players:
		p.cs = []
		p.capital = None
	# player 0 (human): (8, 8) on grass, (25, 23) on plains by the sea; AIs 1 and 6 on land, 7 in open space
	for owner, x, y in ((0, 8, 8), (0, 25, 23), (1, 32, 12), (6, 15, 20), (7, 1, 1)):
		c = City(owner, x, y, "C%d_%d" % (owner, x))
		c.worked = {}
		W.players[owner].cs.append(c)
		if W.players[owner].capital is None:
			W.players[owner].capital = c
		M.plot(x, y).city = c
		M.plot(x, y).impr = -1
		for dx in range(-2, 3):
			for dy in range(-2, 3):
				xx = x + dx
				yy = y + dy
				if 0 <= xx < 40 and 0 <= yy < 30:
					M.plot(xx, yy).owner = owner
					M.plot(xx, yy).revealed[W.players[owner].team] = 1
	TD.PROSPECT = (("BONUS_HZ_X", "human"), ("BONUS_HZ_Y", "human"), ("BONUS_HZ_Z", "human"), ("BONUS_HZ_W", "none"),
		("BONUS_HZ_V", "human"), ("BONUS_HZ_U", "human"), ("BONUS_HZ_NOMAP", "human"), ("BONUS_HZ_Q", "none"))


def runTurns(t0, n, players=(0, 1, 6, 7)):
	for t in range(t0, t0 + n):
		W.game.turn = t
		for i in players:
			pulse(i)


def ev(iEvent, iPlayer=0):
	d = Data()
	d.ePlayer = iPlayer
	d.eTrigger = -1
	return [iEvent, d]


def answerYes(iPlayer=0):
	"""What the engine does when the question fires for player 0 and choice 1 is taken: the trigger's CanDo said yes,
	the event's CanDo says yes, its callback runs. (Tests that shrink the table leave round 7's other BONUS_HZ_
	resources missing, so round 7's gate holds: as if its question had been answered long ago, LG's one-turn wait is
	marked as past - Q12 tests the wait itself.)"""
	if G._waitTurn is None:
		G._waitTurn = -1
	ok = G.canAsk(args(iPlayer)) and G.canSend(ev(0, iPlayer))
	if ok:
		G.doSend(ev(0, iPlayer))
	return ok


def cheb(a, b):
	dx = a[0] - b[0]
	dy = a[1] - b[1]
	if dx < 0:
		dx = -dx
	if dy < 0:
		dy = -dy
	if dx > dy:
		return dx
	return dy


def kinds():
	return [(W.bonuses[pl[2]].getType()[9:], e[4]) for pl, e in zip(W.placements, G.prospectLog)]


def humanRadius(xy, r=2):
	for c in W.players[0].cs:
		if cheb(xy, (c.x, c.y)) <= r:
			return True
	return False

# --- round 7's set no longer holds WM's resources (patch_hztapestry_LG.md, applied here as written)
setupMap()
W.bonuses.append(BonusInfo("BONUS_HZ_ROUND7", [0], randapp=300))
HZT.resetCaches()
names = [W.bonuses[i].getType() for i in HZT._newMapBonuses()]
check("H1 round 7's set after the patch: only the BONUS_HZ_ map resources that are not round 11's (%s)" % names,
	names == ["BONUS_HZ_ROUND7"], str(names))
sys.modules["HzGrandeurData"] = None
HZT.resetCaches()
names2 = [W.bonuses[i].getType() for i in HZT._newMapBonuses()]
sys.modules["HzGrandeurData"] = TD
check("H2 without HzGrandeurData (round 11 removed) the set is the old one (every BONUS_HZ_ map resource)",
	len(names2) == 8 and "BONUS_HZ_X" in names2, str(names2))
check("H3 the patched HzTapestry holds exactly two fenced LG blocks and compiles", TAP_PATCHED.count(
	"# horizons-grandeur begin") == 2 and TAP_PATCHED.count("# horizons-grandeur end") == 2)
HZT.resetCaches()
G.resetCaches()

# --- the reading, the question, then the deposits
setupMap()
runTurns(100, 1)
st = STORE[("Horizons", "grandeur")]["pr"]
check("P1 the first look: the set = the resources with no copy (V stands on the map; NOMAP is no map resource)",
	st["set"] == ["BONUS_HZ_X", "BONUS_HZ_Y", "BONUS_HZ_Z", "BONUS_HZ_W", "BONUS_HZ_U", "BONUS_HZ_Q"] and not st["done"]
	and not st["gall"], str(st))
check("Q1 while the map is being read: no question (canAsk False), nothing placed", not G.canAsk(args(0)) and
	not W.placements)
runTurns(101, 2)
check("Q2 the reading done (1200 plots at 500 a turn): still nothing placed before the answer", not W.placements)
check("Q3 U has no plot inside its latitude limits: a second pass reads the map for it - no question yet",
	not G.canAsk(args(0)) and G._scan["pass"] == 2)
runTurns(103, 3)
check("Q3 the question is never asked of an AI player", not G.canAsk(args(1)))
check("Q4 the human is asked now (canAsk True); choice 1 is possible", G.canAsk(args(0)) and G.canSend(ev(0)))
help1 = G.getAskHelp(ev(0))
help2 = G.getAskHelp(ev(1))
check("Q5 the help lines: choice 1 counts the kinds that have ground (%s), choice 2 says it does not come again" % help1,
	help1 == "TXT_KEY_EVENT_HZ_LG_SURVEYORS_1_HELP|5" and help2 == "TXT_KEY_EVENT_HZ_LG_SURVEYORS_2_HELP")
check("Q6 unanswered: nothing placed", not W.placements)
W.game.turn = 105
check("Q7 the human says yes (choice 1)", answerYes())
check("Q7 one message to him: the surveyors set out", [m for m in MESSAGES if m[1] ==
	"TXT_KEY_HZ_LG_SURVEYORS_SENT|5" and m[0] == 0])
check("Q8 answered: the question is not possible again", not G.canAsk(args(0)))
runTurns(106, 1)
check("P2 the next turn: the first deposit, ONE although four players pulsed", len(W.placements) == 1,
	str(W.placements))
runTurns(107, 2)
k = kinds()
check("P3 the human's guarantees come first: Y, Z (X waits for its reveal technology, U has no ground at all); "
	"then the spread: %s" % k, k[:3] == [("Y", "guarantee"), ("Z", "guarantee"), ("X", "area")], str(k))
g = [(pl[0], pl[1]) for pl, e in zip(W.placements, G.prospectLog) if e[4] == "guarantee"]
check("P4 a guarantee copy lies on the human's own plot in the work radius of one of his cities (Z on water)",
	g and not [xy for xy in g if not humanRadius(xy) or W.map.plot(xy[0], xy[1]).owner != 0] and
	W.map.plot(g[1][0], g[1][1]).water, str(g))
runTurns(109, 3)
k = kinds()
q = [(pl[0], pl[1]) for pl, e in zip(W.placements, G.prospectLog) if e[4] == "area" and e[1] == "BONUS_HZ_Q"]
check("P4b the spread: Q (grass and plains) first on the plains (more ground) then on the grass; no spread copy on an "
	"area under 100 plots; %s" % k, [W.map.plot(xy[0], xy[1]).area for xy in q] == [5, 1] and
	not [1 for pl, e in zip(W.placements, G.prospectLog) if e[4] == "area" and W.map.plot(pl[0], pl[1]).area in (3, 4, 6)],
	str(q))
runTurns(112, 200)
bad = [pl for pl in W.placements if pl[3] >= 0 or pl[4] >= 0 or pl[5]]
check("P5 never on a plot with a resource, an improvement or a city (%d deposits)" % len(W.placements), not bad and
	W.placements, str(bad[:3]))
st = STORE[("Horizons", "grandeur")]["pr"]
counts = {}
for i in range(len(W.bonuses)):
	counts[W.bonuses[i].getType()] = W.map.getNumBonuses(i)
reach = []
for sType in ("BONUS_HZ_X", "BONUS_HZ_Y", "BONUS_HZ_Z", "BONUS_HZ_W", "BONUS_HZ_Q"):
	reach.append((sType[9:], counts[sType], st["t"].get(sType), st["gx"].get(sType, 0)))
check("P6 each resource reaches the engine's count plus its guarantee copies, the copies are done (copies, count, "
	"guarantees: %s)" % reach, st["done"] == 1 and not [r for r in reach if r[1] != r[2] + r[3]], str(reach))
check("P6 V (on the map before) and the live resource are untouched", counts["BONUS_HZ_V"] == 1 and
	counts["BONUS_OLD"] == 2)
check("P6 X's guarantee still open (its reveal technology is unknown), U settled (no ground on the map)",
	not st["gall"] and "0 BONUS_HZ_U" in st["g"] and "0 BONUS_HZ_X" not in st["g"], str(st["g"]))
# the reveal moment: a copy of X in his work radius already -> settled without a copy; else one extra copy
had = 0
for p in W.map.p:
	if p.bonus == 0 and p.owner == 0 and humanRadius((p.x, p.y)):
		had = 1
n = len(W.placements)
W.teams[0].techs[3] = 1
runTurns(312, 1)
st = STORE[("Horizons", "grandeur")]["pr"]
if had:
	check("P6b the team learns X's reveal technology; a copy already stands in his work radius: settled, none placed",
		len(W.placements) == n and "0 BONUS_HZ_X" in st["g"])
else:
	last = G.prospectLog[-1]
	check("P6b the team learns X's reveal technology: next turn the human's X guarantee, on his land near his city",
		len(W.placements) == n + 1 and last[1] == "BONUS_HZ_X" and last[4] == "guarantee" and last[5] == 0 and
		humanRadius((last[2], last[3])), str(last))
runTurns(313, 2)
st = STORE[("Horizons", "grandeur")]["pr"]
check("P6c then everything is settled: done and every guarantee settled", st["done"] == 1 and st["gall"] == 1)
check("P6d the AI players got no guarantee", not [e for e in G.prospectLog if e[4] == "guarantee" and e[5] != 0])
perTurn = {}
for e in G.prospectLog:
	perTurn[e[0]] = perTurn.get(e[0], 0) + 1
check("P7 at most one deposit per game turn (%d turns with a deposit)" % len(perTurn), max(perTurn.values()) == 1)
ys = [(pl[0], pl[1]) for pl in W.placements if W.bonuses[pl[2]].getType() == "BONUS_HZ_Y"]
close = []
for a in range(len(ys)):
	for b in range(a + 1, len(ys)):
		if cheb(ys[a], ys[b]) <= 4:
			close.append((ys[a], ys[b]))
check("P8 the class range of Y holds between its %d copies (the guarantee copy included)" % len(ys), not close and
	len(ys) >= 2, str(close))
rolls = [W.bonuses[i].rolls for i in (0, 1, 2, 3, 8)]
check("P9 the count was rolled once per resource, after the answer (getRandAppearance %s)" % rolls,
	rolls == [1, 1, 1, 1, 1])
msgs = [(m[0], m[3], m[4]) for m in MESSAGES if m[1].startswith("TXT_KEY_HZ_LG_PROSPECT")]
near = [m for m in MESSAGES if m[1].startswith("TXT_KEY_HZ_LG_PROSPECT_NEAR")]
want = []
for e in G.prospectLog:
	if e[5] < 0:
		continue
	b = [x for x in W.bonuses if x.getType() == e[1]][0]
	iTeam = W.players[e[5]].team
	visible = b.reveal < 0 or (b.reveal == 3 and iTeam == 0 and e[0] >= 312)	# team 0 learns tech 3 on turn 312
	if visible and iTeam in W.map.plot(e[2], e[3]).revealed:
		want.append((e[5], e[2], e[3]))
msgs.sort()
want.sort()
check("P10 one message per deposit on an owned plot whose owner can see the resource, to that owner only, pointing "
	"at it (%d messages, %d 'near <city>' for the guarantees)" % (len(msgs), len(near)), msgs == want and msgs and
	len(near) == len([e for e in G.prospectLog if e[4] == "guarantee"]), str(msgs[:3]) + " / " + str(want[:3]))
n = len(MESSAGES)
G._report(0, W.map.plot(15, 21), None)		# X on player 6's land: team 6 lacks X's reveal technology
G._report(0, W.map.plot(20, 0), None)		# X on a plot nobody owns
G._report(1, W.map.plot(7, 9), None)			# Y (no reveal technology) on player 0's revealed land
check("P10b silent for an owner that cannot see the resource and for an unowned plot; told otherwise",
	len(MESSAGES) == n + 1 and MESSAGES[-1][0] == 0 and MESSAGES[-1][1] == "TXT_KEY_HZ_LG_PROSPECT_LAND|ResY")
c0 = CALLS[0]
runTurns(400, 1)
check("P11 once everything is settled: a pulse turn costs %d engine calls for four players (7 capstones each)" % (
	CALLS[0] - c0), CALLS[0] - c0 < 60)
errorsClean("P1-P11")

# --- "not now": nothing is ever placed
setupMap()
runTurns(100, 3)
W.game.turn = 102
G.doDecline(ev(1))
runTurns(103, 50)
st = STORE[("Horizons", "grandeur")]["pr"]
check("Q9 declined: nothing placed in 50 turns, the work settled, the question gone", not W.placements and
	st["ask"] == 0 and st["done"] == 1 and st["gall"] == 1 and not G.canAsk(args(0)))
c0 = CALLS[0]
runTurns(200, 1)
check("Q9 ... and a declined game's turn costs %d calls" % (CALLS[0] - c0), CALLS[0] - c0 < 60)
# --- a game without a human seat: no question, the resources come
setupMap()
W.players[0].human = False
runTurns(100, 7)
st = STORE[("Horizons", "grandeur")]["pr"]
check("Q10 no human seat: no question (ask = 2), the deposits begin when the reading is done (turns 105, 106)",
	st.get("ask") == 2 and
	len(W.placements) == 2 and not [e for e in G.prospectLog if e[4] == "guarantee"], str(st.get("ask")))
# --- the test switch (bench): the active player is asked although the harness runs it as AI
setupMap()
W.players[0].human = False
G.setTestMode(True, 0)
runTurns(100, 6)
check("Q11 test switch: the active (AI-run) player is asked", G.canAsk(args(0)) and G.canSend(ev(0)))
G.setTestMode(True, 2)
check("Q11 test switch 2: choice 1 is not possible (the AI then takes choice 2)", not G.canSend(ev(0)))
G.setTestMode(False, 0)
# --- another round's question may come in this turn: LG waits one turn
setupMap()
W.bonuses.append(BonusInfo("BONUS_HZ_ROUND7", [0], randapp=300))		# round 7's set: 1 of 1 missing -> its gate holds
HZT.resetCaches()
runTurns(100, 6)
first = G.canAsk(args(0))
W.game.turn = 106
second = G.canAsk(args(0))
check("Q12 round 7's gate holds: LG says no in the first turn it sees it, asks in a later one", not first and second)
# --- most of WM's resources stand already (the engine's own discovery): no question
setupMap()
runTurns(100, 3)
# integration r11 (DECISIONS_R11 21): the question comes while AT LEAST ONE resource has no copy (was: two thirds)
for i, xy in ((0, (5, 5)), (1, (25, 5)), (2, (5, 27)), (3, (2, 2)), (5, (14, 14)), (8, (16, 16))):
	W.map.plot(xy[0], xy[1]).bonus = i				# V (4) stands at (12, 12) since setupMap
check("Q13 all seven map resources of the set now stand (none missing): no question", not G.canAsk(args(0)))
errorsClean("Q1-Q13")

# --- the guarantee in detail (WM 5): unworked plots first; the own range not applied, only no touching copy
setupMap()
TD.PROSPECT = (("BONUS_HZ_Y", "human"),)
G.resetCaches()
c = W.players[0].cs[1]									# (25, 23)
for dx in range(-2, 3):
	for dy in range(-2, 3):
		c.worked[(25 + dx, 23 + dy)] = 1
del c.worked[(26, 21)]									# the one unworked, unimproved plains plot to be found
runTurns(100, 3)
W.game.turn = 102
answerYes()
runTurns(103, 1)
last = G.prospectLog[-1]
check("G1 the guarantee takes the unworked plot first: %s" % ((last[2], last[3]),), (last[2], last[3]) == (26, 21) and
	last[4] == "guarantee", str(last))
setupMap()
W.bonuses[0].urange = 3									# X: own range 3 + world size 3 = 6
W.teams[0].techs[3] = 1
TD.PROSPECT = (("BONUS_HZ_X", "human"),)
G.resetCaches()
runTurns(100, 3)
W.game.turn = 102
answerYes()
W.map.plot(11, 8).bonus = 0								# a copy turns up (the engine's discovery), 3 from the city
runTurns(103, 1)
last = G.prospectLog[-1]
d = cheb((last[2], last[3]), (11, 8))
check("G2 the guarantee ignores the own range (6) but never touches another copy: distance %d" % d, last[4] ==
	"guarantee" and 2 <= d <= 6 and humanRadius((last[2], last[3])), str(last))
runTurns(104, 30)
others = [e for e in G.prospectLog if e[4] != "guarantee"]
bad = [e for e in others if cheb((e[2], e[3]), (11, 8)) <= 6 or cheb((e[2], e[3]), (last[2], last[3])) <= 6]
check("G3 the other copies keep the own range of 6 (%d of them)" % len(others), not bad, str(bad[:2]))
# under "larger cities" a city's work radius is 1 (HzFirmament._cityPlots): the guarantee stays inside it
setupMap()
W.game.options[GOT.GAMEOPTION_EXP_LARGER_CITIES] = 1
TD.PROSPECT = (("BONUS_HZ_Y", "human"),)
G.resetCaches()
runTurns(100, 3)
W.game.turn = 102
answerYes()
runTurns(103, 1)
last = G.prospectLog[-1]
check("G4 'larger cities': the guarantee lies within radius 1 of his city (round 9's work radius)", last[4] ==
	"guarantee" and humanRadius((last[2], last[3]), 1), str(last))
# no ground in his land: one look, then settled (WM: "no forest on the steppe")
setupMap()
TD.PROSPECT = (("BONUS_HZ_W", "human"),)				# open space only: the human's cities are on Earth
G.resetCaches()
runTurns(100, 3)
W.game.turn = 102
answerYes()
runTurns(103, 5)
st = STORE[("Horizons", "grandeur")]["pr"]
check("G5 no ground in the human's land: looked for once, settled without a copy; W still got its count elsewhere",
	st["gn"].get("0 BONUS_HZ_W") == 1 and "0 BONUS_HZ_W" in st["g"] and st["gall"] == 1 and st["done"] == 1 and
	W.map.getNumBonuses(3) >= 1 and not [e for e in G.prospectLog if e[4] == "guarantee"], str(st))
errorsClean("G1-G5")

# --- latitude limits: a resource with no plot inside them is read once more without them (round 7's rule, WM 2)
setupMap()
W.bonuses.append(BonusInfo("BONUS_HZ_L", [1], randapp=200, latmax=-1))	# no row qualifies inside its limits
TD.PROSPECT = (("BONUS_HZ_L", "none"),)
G.resetCaches()
runTurns(100, 3)
check("L1 after the first pass L has no ground: a second pass without the latitude limits (not done yet)",
	G._scan is not None and not G._scan["done"] and G._scan["pass"] == 2)
runTurns(103, 3)
check("L2 the second pass finds ground", G._scan["done"] and len(G._scan["cands"][9]) > 0)
W.game.turn = 105
answerYes()
runTurns(106, 5)
check("L3 L is placed (canHaveBonus without latitude for it)", W.map.getNumBonuses(9) >= 1)
errorsClean("L1-L3")

# --- save / load in the middle: the reading starts again, the counts are not rolled again, no double deposit
setupMap(seed=4242)
runTurns(100, 6)
W.game.turn = 105
answerYes()
runTurns(106, 4)
saved = deepcopy(STORE[("Horizons", "grandeur")])
nBefore = len(W.placements)
G.resetCaches()
STORE[("Horizons", "grandeur")] = deepcopy(saved)
W.game.turn = 109
pulse(0)
check("P12 a reload in the same turn as a deposit (%d before): no second deposit that turn" % nBefore,
	len(W.placements) == nBefore and nBefore == 4)
runTurns(110, 5)
check("P12 after a reload the map is read again (both passes: five turns without a deposit)",
	len(W.placements) == nBefore)
runTurns(115, 1)
check("P12 ... the sixth turn after the reload places again; no second question", len(W.placements) == nBefore + 1
	and not G.canAsk(args(0)))
runTurns(116, 300)
rolls = [W.bonuses[i].rolls for i in (0, 1, 2, 3, 8)]
check("P12 the counts are not rolled again after the reload", rolls == [1, 1, 1, 1, 1], str(rolls))
st = STORE[("Horizons", "grandeur")]["pr"]
check("P12 ... the copies complete; no guarantee twice", st["done"] == 1 and len(st["g"]) == len(dict.fromkeys(
	st["g"]).keys()) and len([e for e in G.prospectLog if e[4] == "guarantee"]) <= 2)
errorsClean("P12")

# --- a new map: the engine placed them all - nothing is ever read, asked or placed
setupMap()
for i, xy in ((0, (5, 5)), (1, (25, 5)), (2, (5, 27)), (3, (2, 2)), (8, (6, 6))):
	W.map.plot(xy[0], xy[1]).bonus = i
runTurns(10, 5)
st = STORE[("Horizons", "grandeur")]["pr"]
check("P13 a new map (every resource with ground has a copy; U none): only U in the set, never asked (1 of 6 missing)",
	st["set"] == ["BONUS_HZ_U"] and not G.canAsk(args(0)) and not W.placements, str(st))
setupMap()
W.map.plot(30, 28).bonus = 5		# give U a copy too (by hand): then every one stands
for i, xy in ((0, (5, 5)), (1, (25, 5)), (2, (5, 27)), (3, (2, 2)), (8, (6, 6))):
	W.map.plot(xy[0], xy[1]).bonus = i
runTurns(10, 3)
st = STORE[("Horizons", "grandeur")]["pr"]
check("P13 all present: done at the first look, the map is never read, nothing asked", st["done"] == 1 and
	st["set"] == [] and st["gall"] == 1 and G._scan is None and not G.canAsk(args(0)))
TD.PROSPECT = TD.PROSPECT + (("BONUS_OLD", "human"),)
G.resetCaches()
runTurns(20, 1)
st = STORE[("Horizons", "grandeur")]["pr"]
check("P14 a resource added to the table later is looked at once (it stands: still done)", "BONUS_OLD" in st["seen"]
	and st["done"] == 1)
errorsClean("P13-P14")

# --- determinism, an empty table, WorldBuilder, the real table
setupMap(seed=99)
runTurns(100, 6)
W.game.turn = 105
answerYes()
runTurns(106, 60)
a = list(W.placements)
setupMap(seed=99)
runTurns(100, 6)
W.game.turn = 105
answerYes()
runTurns(106, 60)
check("P15 the same game state and seed: the same deposits (multiplayer safety)", a == W.placements and a)
setupMap()
TD.PROSPECT = ()
G.resetCaches()
runTurns(100, 10)
check("P16 an empty table: nothing read, nothing asked, nothing stored", not W.placements and not G.canAsk(args(0))
	and "pr" not in STORE.get(("Horizons", "grandeur"), {}))
setupMap()
runTurns(100, 6)
W.game.wb = True
check("P17 in WorldBuilder: no question", not G.canAsk(args(0)))
W.game.wb = False
W.game.turn = 105
check("P17 (outside WorldBuilder the question is possible and answered yes)", answerYes())
W.game.wb = True
runTurns(106, 10)
check("P17 in WorldBuilder: nothing placed", not W.placements)
errorsClean("P15-P17")
rules = list(dict.fromkeys([r for t, r in REAL.PROSPECT]).keys())
rules.sort()
check("P18 the real table: %d resources, rules %s" % (len(REAL.PROSPECT), rules), isinstance(REAL.PROSPECT, tuple) and
	not [1 for t, r in REAL.PROSPECT if r not in ("human", "none")])
# every text key the question and the prospectors asked for exists, with matching parameters
bad = []
for key, nArgs in ALL_TEXTS:
	if key.startswith("TXT_KEY_HZ_LG_THREAD_") and key[-2:] in ("_A", "_B", "_C", "_D", "_E", "_F", "_G", "_X"):
		continue
	i = GAMETEXT.find("<Tag>%s</Tag>" % key)
	if i < 0:
		bad.append(key + " missing")
		continue
	j = GAMETEXT.find("<English>", i)
	k = GAMETEXT.find("</English>", j)
	txt = GAMETEXT[j:k]
	nParams = 0
	for p in ("%s1", "%s2", "%d1", "%d2"):
		if p in txt:
			nParams = nParams + 1
	if nParams != nArgs:
		bad.append("%s: %d parameters, %d given" % (key, nParams, nArgs))
check("T4 the question's and the prospectors' text keys are in the GameText file with matching parameters", not bad,
	str(bad))

# ------------------------------------------------------------------ 4. the screens (patch_screens_LG.md, run as written)
MD = read(LG_DIR + "/Python/patch_screens_LG.md")
blocks = []
pos = 0
while 1:
	i = MD.find("```insert-after\n", pos)
	if i < 0:
		break
	j = MD.find("\n```", i)
	body = MD[i + len("```insert-after\n"):j + 1]
	lines = []
	for l in body.split("\n"):
		if l.startswith("\t\t"):
			l = l[2:]
		lines.append(l)
	blocks.append("\n".join(lines))
	pos = j + 4
check("C0 the payload holds two insertions", len(blocks) == 2)


class CivicDataStub:
	pass

okF = True
okC = True
info = []
info18 = []
for xRes in (1024, 1280, 1366, 1440, 1600, 1680, 1920, 2560):
	if xRes > 1700:
		iSize0 = 64
		iSize = 64
	elif xRes > 1400:
		iSize0 = 56
		iSize = 56
	else:
		iSize0 = 48
		iSize = 48
	# install 2026-11-29 (decision 32 b): the panel model measured on the bench's pictures (r11b6_s1366 /
	# r11b6_screens / r11b6_s1920): visible width xRes - 29; the "Favorite Civics" title centred at
	# (N + 4) x dx + 32, half width 54 / 62 / 67 px in the fonts of the three width classes.
	vis = xRes - 29
	if xRes > 1700:
		half = 67
	elif xRes > 1400:
		half = 62
	else:
		half = 54
	for nCat in (15, 18, 21):
		ns = {"xRes": xRes, "iCivicOptions": nCat, "iSize0": iSize0, "iSize1": iSize0 - 8, "dx": iSize0 + 8}
		exec(compile(blocks[0], "foreign", "exec"), ns)
		w = max((nCat + 5) * ns["dx"] + 32, (nCat + 4) * ns["dx"] + 32 + half)
		d0 = iSize0 + 8
		fits0 = max((nCat + 5) * d0 + 32, (nCat + 4) * d0 + 32 + half) <= vis
		if w > vis and ns["dx"] > 24:
			okF = False
		if ns["iSize1"] > ns["dx"] - 8 or ns["iSize1"] > iSize0 - 8:
			okF = False
		if fits0 and (ns["dx"] != iSize0 + 8 or ns["iSize1"] != iSize0 - 8):
			if nCat == 18:   # (N + 6) is one column conservative: 18 categories at 1366 get 55 px for 56 (no game of the pack has 18)
				info18.append("%d: %d" % (xRes, ns["dx"]))
			else:
				okF = False
		if nCat == 21:
			info.append("%d: %d/%d" % (xRes, ns["dx"], ns["iSize1"]))
	for longest in (12, 20, 21, 22):
		cd = CivicDataStub()
		cd.civicLists = [[0] * longest, [0] * 5]
		wScroll = xRes - 14
		ns = {"CivicData": cd, "wScroll": wScroll, "iSize": iSize, "dx": iSize + 12}
		exec(compile(blocks[1], "civics", "exec"), ns)
		fits0 = longest * (iSize + 12) + 28 <= wScroll
		if longest * ns["dx"] + 28 > wScroll and ns["dx"] > 24:
			okC = False
		if ns["iSize"] > ns["dx"] - 12 and not fits0:
			okC = False
		if fits0 and (ns["dx"] != iSize + 12 or ns["iSize"] != iSize):
			okC = False
check("C1 Foreign Advisor: with 15, 18 or 21 categories the row and the favourite-civic title fit the visible panel "
	"(xRes - 29) from 1024 to 2560 pixels; a row of 15 or 21 categories that fitted is unchanged (21 categories, step / "
	"icon: %s; 18 categories that fitted but narrowed: %s)" % (", ".join(info), ", ".join(info18) or "none"), okF)
check("C2 Civics screen icon display: rows of 12-22 civics fit the panel; rows that fitted are unchanged", okC)
ns = {"CivicData": None, "wScroll": 1000, "iSize": 48, "dx": 60}
exec(compile(blocks[1], "civics", "exec"), ns)
check("C3 a failure inside the civics block (no CivicData) leaves the screen's values", ns["dx"] == 60 and
	ns["iSize"] == 48)
# round 7's civicColumns (HzTapestry, unchanged) titles the six categories beyond the fifteen
W.civicOptions = []
for k in range(21):
	W.civicOptions.append(Info("CIVICOPTION_C%d" % k, "Category%d" % k))
GCClass.getCivicOptionInfo = lambda self, i: W.civicOptions[i]
cols = []
for k in range(18):
	cols.append([10, "t%d" % k])
newCols, newW = HZT.civicColumns(tuple(cols), 500, 10, 21)
check("C4 HzTapestry.civicColumns with 21 categories: six more titles before the favourite, the row 6 x dx wider "
	"(it needs only the ABBR texts IA / IB / IC stage)", len(newCols) == 24 and newW == 560 and newCols[-1] == cols[-1]
	and newCols[-2][1] == "Cate", str(newCols[-3:]))

# ------------------------------------------------------------------ result
lines = []
nFail = 0
for name, ok, detail in RESULTS:
	if ok:
		lines.append("PASS  " + name)
	else:
		nFail = nFail + 1
		lines.append("FAIL  " + name + "   [" + detail + "]")
lines.append("interpreter: Python %s" % sys.version.split()[0])
lines.append("RESULT: %d checks, %d failed" % (len(RESULTS), nFail))
out = open(HZ_OUT, "w")
out.write("\n".join(lines) + "\n")
out.close()
