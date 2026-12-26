# Tests of batch LV (round 15): HzVoyages.py + HzVoyagesData.py against a STRICT fake engine. Runs inside the game's
# own interpreter (python24.dll, Python 2.4.1, no standard library), the game NOT started:
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <LV>\_work\py_check\run_py24.ps1
#       -Script <LV>\_work\py_check\test_lv.py -Dir <LV> -Out <LV>\_work\py_check\out_py24.txt
# The fake classes have ONLY the methods the module may call, with the engine's argument counts (a wrong call raises,
# the module logs it, and every test checks the module's error list). Engine calls are counted. The module under test
# is staging\LV\Python\Contrib\HzVoyages.py with the REAL staged HzVoyagesData.py, the REAL generated GameText file
# (every key the module asks for must be there or be a live key) and plan\ships_r15.tsv (the turn table).
import sys

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]

LV = HZ_DIR
PY = LV + '/Python/Contrib'
R15 = LV + '/../..'
RESULTS = []
ModuleType = type(sys)
MIN_INT = -2147483648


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

# ------------------------------------------------------------------ the data (real staged file)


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
D = load("HzVoyagesData", PY + "/HzVoyagesData.py")

# GameText keys of the batch
TEXTKEYS = {}
for part in read(LV + '/XML/GameText/Modules/Horizons/Horizons_LV_CIV4GameText.xml').split('<Tag>')[1:]:
	TEXTKEYS[part.split('</Tag>')[0]] = 1
LIVE_PREFIX = ('TXT_KEY_HZ_AX_DEPARTURE_NEWS', 'TXT_KEY_HZ_DV_DEPARTURE_NEWS', 'TXT_KEY_UNIT_HZ_')
BADKEYS = []

# ------------------------------------------------------------------ the fake world


class Info:
	def __init__(self, sType, desc=None):
		self.t = sType
		self.d = desc or sType

	def getType(self):
		return self.t

	def getDescription(self):
		return self.d

	def getButton(self):
		return "btn_" + self.t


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

	def getAdjective(self):
		return u"Adj_" + self.t

SPEEDS = [('ULTRAFAST', 25), ('BLITZ', 50), ('NORMAL', 100), ('LONG', 200), ('EPIC', 300), ('MARATHON', 400),
	('SNAIL', 600), ('EONS', 800), ('ETERNITY', 1000)]


class World:
	pass

W = World()

BUILDINGS = []
for row in D.SHIPS:
	BUILDINGS.append(row[4])
	for n in range(1, 5):
		BUILDINGS.append(D.MARKER_PATTERN % (row[0], n))
BUILDINGS += [D.FLEET_AWAY, D.RECEIVER, "BUILDING_OTHER"]
UNITS = [row[3] for row in D.SHIPS] + ["UNIT_OTHER"]
TECHS = []
for row in D.SHIPS:
	if row[5] not in TECHS:
		TECHS.append(row[5])
TECHS.append("TECH_RESEARCHED_NOW")
TRIGGERS = ["EVENTTRIGGER_HZ_LV_PULSE", "EVENTTRIGGER_HZ_LP_CARRIER", "EVENTTRIGGER_HZ_LP_SILENCE",
	"EVENTTRIGGER_HZ_LP_SHIELD", "EVENTTRIGGER_HZ_LP_TWO_SKIES", "EVENTTRIGGER_HZ_LP_WAIT", "EVENTTRIGGER_HZ_LP_RIVAL_SAIL",
	"EVENTTRIGGER_HZ_LP_STAR_TAKEN", "EVENTTRIGGER_HZ_LP_ORPHAN", "EVENTTRIGGER_HZ_LP_QUIET_AIR",
	"EVENTTRIGGER_HZ_LP_CONVERSATION", "EVENTTRIGGER_HZ_LP_LAST_SHIP", "EVENTTRIGGER_HZ_LP_NOT_A_RULE"]
for row in D.SHIPS:
	TRIGGERS.append("EVENTTRIGGER_HZ_LS_%s_APPROACH" % row[0])
CIVS = ["CIVILIZATION_A", "CIVILIZATION_B", "CIVILIZATION_C", "CIVILIZATION_D", "CIVILIZATION_E", "CIVILIZATION_F",
	"CIVILIZATION_G", "CIVILIZATION_H", "CIVILIZATION_X"]


def B(sType):
	return BUILDINGS.index(sType)


def U(sKey):
	for i in range(len(D.SHIPS)):
		if D.SHIPS[i][0] == sKey:
			return i
	raise KeyError(sKey)


def HALL(sKey):
	return B(D.SHIPS[U(sKey)][4])


def MK(sKey, n):
	return B(D.MARKER_PATTERN % (sKey, n))


def T(sType):
	return TECHS.index(sType)


class City:
	def __init__(self, iOwner, iID, pop=200, name="City"):
		self.owner = iOwner
		self.id = iID
		self.pop = pop
		self.food = 5000
		self.threshold = 6000
		self.b = {}
		self.happy = 0
		self.culture = 0
		self.disorder = False
		self.occupation = False
		self.name = name

	def getID(self):
		return self.id

	def getX(self):
		return self.id

	def getY(self):
		return self.owner

	def hasBuilding(self, i):
		return i in self.b

	def changeHasBuilding(self, i, bNew):
		W.bcalls.append((self.owner, self.id, i, bNew))
		if bNew:
			if i not in self.b:
				self.b[i] = W.yearOf(W.turn)
		elif i in self.b:
			del self.b[i]

	def getBuildingOriginalTime(self, i):
		return self.b.get(i, MIN_INT)

	def getPopulation(self):
		return self.pop

	def changePopulation(self, n):
		self.pop = self.pop + n

	def growthThreshold(self):
		return self.threshold

	def getFood(self):
		return self.food

	def setFood(self, n):
		self.food = n

	def changeHappinessTimer(self, n):
		self.happy = self.happy + n

	def changeCulture(self, iPlayer, n, bPlots):
		W.culture.append((self.owner, iPlayer, n, bPlots))
		self.culture = self.culture + n

	def isDisorder(self):
		return self.disorder

	def isOccupation(self):
		return self.occupation

	def getName(self):
		return self.name

	def getOwner(self):
		return self.owner
counted(City)


class Unit:
	def __init__(self, iUnit, iOwner):
		self.u = iUnit
		self.owner = iOwner

	def kill(self, bDelay, ePlayer):
		W.kills.append((self.u, self.owner, bDelay, ePlayer))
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
		self.research = T("TECH_RESEARCHED_NOW")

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

	def cities(self):
		return list(self.cityList)

	def getBuildingCount(self, i):
		n = 0
		for c in self.cityList:
			if i in c.b:
				n += 1
		return n

	def getCurrentResearch(self):
		return self.research

	def getUnitProductionNeeded(self, iUnit):
		return D.SHIPS[iUnit][10] * 2

	def getGold(self):
		return self.gold

	def changeGold(self, n):
		self.gold = self.gold + n

	def initUnit(self, iUnit, iX, iY, eAI, eDir):
		if eAI != ext.UnitAITypes.NO_UNITAI or eDir != ext.DirectionTypes.DIRECTION_SOUTH:
			raise ValueError("initUnit arguments")
		W.created[iUnit] = W.created.get(iUnit, 0) + 1
		W.inits.append((iUnit, self.id, iX, iY))
		return Unit(iUnit, self.id)

	def getCivilizationAdjective(self, iForm):
		return u"Adj_" + CIVS[self.civ]
counted(Player)


class Team:
	def __init__(self, iID):
		self.id = iID
		self.techs = {}
		self.met = {}
		self.progress = {}

	def isHasTech(self, i):
		return i in self.techs

	def getResearchCost(self, i):
		return W.techCost

	def getResearchProgress(self, i):
		return self.progress.get(i, 0)

	def changeResearchProgress(self, i, n, iPlayer):
		if not isinstance(n, int):
			raise TypeError("changeResearchProgress needs an int")
		W.research.append((self.id, i, n, iPlayer))
		self.progress[i] = self.progress.get(i, 0) + n

	def isHasMet(self, i):
		return i == self.id or i in self.met

	def getUnitMaking(self, i):					# review r15-rev-py: CyTeamInterface.cpp 39
		return getattr(self, "making", {}).get(i, 0)

	def getBuildingCount(self, i):
		n = 0
		for p in W.players:
			if p.team == self.id and p.alive:
				n += p.getBuildingCount(i)
		return n
counted(Team)


class Game:
	def getGameTurn(self):
		return W.turn

	def getTurnYear(self, t):
		return W.yearOf(t)

	def getGameSpeedType(self):
		return W.speed

	def isUnitMaxedOut(self, i, iExtra):
		return W.created.get(i, 0) + iExtra >= 1

	def addReplayMessage(self, eType, iPlayer, szText, iX, iY, iColor):
		W.replay.append((iPlayer, szText))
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

	def getNumBuildingInfos(self):
		return len(W.buildingInfos)

	def getBuildingInfo(self, i):
		return W.buildingInfos[i]

	def getNumUnitInfos(self):
		return len(UNITS)

	def getUnitInfo(self, i):
		return Info(UNITS[i])

	def getNumTechInfos(self):
		return len(TECHS)

	def getTechInfo(self, i):
		return Info(TECHS[i], "Tech" + str(i))

	def getNumEventTriggerInfos(self):
		return len(TRIGGERS)

	def getEventTriggerInfo(self, i):
		return Info(TRIGGERS[i])

	def getGameSpeedInfo(self, i):
		return SpeedInfo(SPEEDS[i][1])

	def getNumCivilizationInfos(self):
		return len(CIVS)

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
		ok = key in TEXTKEYS
		for p in LIVE_PREFIX:
			if key.startswith(p):
				ok = True
		if not ok:
			BADKEYS.append(key)
		out = key
		for a in args:
			out = out + u"|" + unicode(a)
		return out
counted(Translator)

ext.CyGlobalContext = lambda: GCOBJ
ext.CyInterface = lambda: IFACE
ext.CyTranslator = lambda: Translator()
ext.InterfaceMessageTypes = Enum()
ext.InterfaceMessageTypes.MESSAGE_TYPE_MAJOR_EVENT = 3
ext.ReplayMessageTypes = Enum()
ext.ReplayMessageTypes.REPLAY_MESSAGE_MAJOR_EVENT = 2
ext.UnitAITypes = Enum()
ext.UnitAITypes.NO_UNITAI = -1
ext.DirectionTypes = Enum()
ext.DirectionTypes.DIRECTION_SOUTH = 4

# SdToolKit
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

# HzCrescendo (round 8, read only): the parts HzVoyages touches
ORIG_CALLS = []


def makeCrescendo(bRules=True, bLandfall=True):
	m = ModuleType("HzCrescendo")

	def _ruleLandfall(iPlayer, pPlayer, iTeam, pTeam, iGate):
		ORIG_CALLS.append(iTeam)
		return "orig"
	m._ruleLandfall = _ruleLandfall
	if bRules:
		m._RULES = {"fleet": lambda *a: False}
		if bLandfall:
			m._RULES["landfall"] = _ruleLandfall
	sys.modules["HzCrescendo"] = m
	return m

# HzHistory (round 12 / 13 registry)
FACTS = []
hh = ModuleType("HzHistory")
hh.registerFacts = lambda fn: FACTS.append(fn)
hh.registerTab = lambda *a: None
sys.modules["HzHistory"] = hh
sys.modules["HzVoyagesScreen"] = None			# batch LO not installed: "import HzVoyagesScreen" fails


def yearsLinear(t):
	return 2000 + 10 * t


def reset(nPlayers=3, speed=2, years=yearsLinear):
	W.turn = 0
	W.speed = speed
	W.yearOf = years
	W.techCost = 100000
	W.players = []
	W.teams = []
	W.created = {}
	W.msgs = []
	W.replay = []
	W.research = []
	W.bcalls = []
	W.culture = []
	W.kills = []
	W.inits = []
	W.buildingInfos = [Info(s) for s in BUILDINGS]
	W.game = Game()
	for i in range(8):
		W.teams.append(Team(i))
		p = Player(i, i, i)
		p.alive = i < nPlayers
		W.players.append(p)
	STORE.clear()
	del BADKEYS[:]
	del ORIG_CALLS[:]
	makeCrescendo()


def addCity(iPlayer, pop=200, capital=False, name=None):
	p = W.players[iPlayer]
	c = City(iPlayer, 100 * iPlayer + len(p.cityList), pop, name or ("C%d_%d" % (iPlayer, len(p.cityList))))
	p.cityList.append(c)
	if capital or p.capital is None:
		p.capital = c
	return c


def giveHall(iPlayer, sKey, iTurn, city=None):
	"""A hall put in on iTurn (its build year = that turn's year) - as the human Depart does; the unit counted."""
	if city is None:
		city = W.players[iPlayer].capital
	city.b[HALL(sKey)] = W.yearOf(iTurn)
	W.created[U(sKey)] = W.created.get(U(sKey), 0) + 1


class TD:
	def __init__(self, iPlayer, iTrigger=0):
		self.ePlayer = iPlayer
		self.eTrigger = iTrigger


HV = None


def fresh():
	global HV
	HV = load("HzVoyages", PY + "/HzVoyages.py")
	HV.resetCaches()
	del HV._errors[:]
	HV._ORIG[0] = None
	return HV


def run(iTurn, players=None):
	"""Game turn iTurn: the pulse of every living player (ascending ids, as the engine's player order)."""
	W.turn = iTurn
	for i in range(8):
		if players is not None and i not in players:
			continue
		if W.players[i].alive:
			HV.pulse((TD(i),))


def rec():
	return STORE.get((D.RECORD_MOD, D.RECORD_KEY))


def errs():
	return list(HV._errors)


def msgsOf(iPlayer, key):
	out = []
	for p, t in W.msgs:
		if p == iPlayer and t.startswith(key):
			out.append(t)
	return out


def tsv():
	lines = read(R15 + '/plan/ships_r15.tsv').split('\n')
	head = lines[0].split('\t')
	out = []
	for ln in lines[1:]:
		if not ln.strip():
			continue
		cells = ln.split('\t')
		d = {}
		for i in range(len(head)):
			d[head[i]] = cells[i]
		out.append(d)
	return out

# ================================================================== A. turn arithmetic at all nine speeds
fresh()
reset()
rows = tsv()
bad = []
nCmp = 0
for r in rows:
	ship = D.SHIPS[U(r['key'])]
	for si in range(len(SPEEDS)):
		name, pct = SPEEDS[si]
		a = HV.travelTurns(ship[7], pct)
		b = HV.delayTurns(ship[6], pct)
		nCmp += 2
		if a != int(r['T_' + name]):
			bad.append("%s T %s %d != %s" % (r['key'], name, a, r['T_' + name]))
		if b != int(r['delay_' + name]):
			bad.append("%s D %s %d != %s" % (r['key'], name, b, r['delay_' + name]))
	for col, pct, n in (('normal_news_landfall', 100, 1), ('normal_news_foothold', 100, 2),
			('normal_news_settlement', 100, 3), ('normal_news_daughter_world', 100, 4), ('snail_news_landfall', 600, 1),
			('snail_news_daughter_world', 600, 4)):
		e = {"L": 0, "T": HV.travelTurns(ship[7], pct), "D": HV.delayTurns(ship[6], pct), "st": 0}
		v = HV.newsTurn(e, n, HV.stageOffsets(pct))
		nCmp += 1
		if v != int(r[col]):
			bad.append("%s %s %d != %s" % (r['key'], col, v, r[col]))
check("A1 travel and light delay turns of all 12 ships at all 9 speeds, and the news turns at Normal (4 stages) and "
	"Snail (landfall, daughter world), equal plan\\ships_r15.tsv (%d numbers)" % nCmp, not bad and len(rows) == 12, bad[:5])
offs = []
for name, pct in SPEEDS:
	o = HV.stageOffsets(pct)
	offs.append("%s %s" % (name, "/".join([str(x) for x in o])))
	gaps = [o[k + 1] - o[k] for k in range(3)]
ok = True
for name, pct in SPEEDS:
	o = HV.stageOffsets(pct)
	for k in range(3):
		if o[k + 1] - o[k] < D.STAGE_MIN_GAP:
			ok = False
check("A2 stage offsets keep at least STAGE_MIN_GAP turns between stages at every speed: " + "; ".join(offs), ok)
check("A3 HzVoyagesData has the 12 ships of the plan with the live Depart numbers (citizens 20/24/28/32/36/40, "
	"10/12/12/14/16/18)", [x[8] for x in D.SHIPS] == [20, 24, 28, 32, 36, 40, 10, 12, 12, 14, 16, 18])

# ================================================================== B. seeding a running game from the build year
fresh()


def years2(t):
	return 2000 + t // 2			# two turns share each year (a slow calendar)
reset(nPlayers=2, speed=2, years=years2)
addCity(0, capital=True)
addCity(1, capital=True)
W.players[0].human = True
giveHall(0, "ALPHA_CENTAURI", 7)		# year 2003: turns 6 and 7 share it -> latest turn 7
giveHall(0, "LALANDE_21185", 10)		# year 2005: turns 10 and 11 -> 11
W.players[0].capital.b[HALL("TAU_CETI")] = MIN_INT		# a hall whose time is unknown -> the activation turn
W.created[U("TAU_CETI")] = 1
run(30)
r = rec()
e0 = r["p"][0]["ships"]
check("B1 activation on the first pulse: v 1, t0 30, the halls found with launch turn = the LATEST turn whose year is "
	"<= the build year (7 -> 7, 10 -> 11 where turns share a year; unknown time -> 30), each marked seed",
	r["v"] == 1 and r["t0"] == 30 and e0["ALPHA_CENTAURI"]["L"] == 7 and e0["LALANDE_21185"]["L"] == 11 and
	e0["TAU_CETI"]["L"] == 30 and e0["ALPHA_CENTAURI"].get("seed") == 1 and not errs(), (e0, errs()))
check("B2 T and D fixed at launch from the speed (Normal: Alpha Centauri 25 / 1, Lalande 21185 20 / 1)",
	e0["ALPHA_CENTAURI"]["T"] == 25 and e0["ALPHA_CENTAURI"]["D"] == 1 and e0["LALANDE_21185"]["T"] == 20)
fresh()
reset(nPlayers=2, speed=2)
addCity(0, capital=True)
addCity(1, capital=True)
run(5)
giveHall(1, "BARNARDS_STAR", 12)
run(13)
e1 = rec()["p"][1]["ships"]["BARNARDS_STAR"]
check("B3 a hall that appears in an ACTIVE ledger: launch turn from its year, never later than the previous turn "
	"(built 12, seen 13 -> L 12; not a seed)", e1["L"] == 12 and not e1.get("seed") and not errs(), e1)
calls = CALLS[0]
run(14)
c1 = CALLS[0] - calls
check("B4 seeding asks the cities only once: a later pulse of the same players costs %d engine calls" % c1, c1 < 80,
	c1)

# ================================================================== C. stages, catch-up, markers, bursts
fresh()
reset(nPlayers=3, speed=2)
for i in range(3):
	addCity(i, capital=True)
	addCity(i)
W.players[0].human = True
W.teams[0].met = {1: 1}
W.teams[1].met = {0: 1}
giveHall(0, "ALPHA_CENTAURI", 10)		# news: 36, 44, 56, 71 at Normal
run(60)
e = rec()["p"][0]["ships"]["ALPHA_CENTAURI"]
cap0 = W.players[0].capital
catch = msgsOf(0, "TXT_KEY_HZ_LV_CATCHUP")
own = msgsOf(0, "TXT_KEY_HZ_LV_NEWS_OWN")
burst = [x for x in W.research if x[3] == 0]
check("C1 catch-up at activation (hall built turn 10, activated turn 60): stages 1-3 handled in ONE pulse, st 3",
	e["st"] == 3, e)
check("C2 one marker only - the last (S3) in the capital; S1 and S2 never left behind",
	cap0.hasBuilding(MK("ALPHA_CENTAURI", 3)) and not cap0.hasBuilding(MK("ALPHA_CENTAURI", 1)) and
	W.players[0].getBuildingCount(MK("ALPHA_CENTAURI", 2)) == 0)
check("C3 ONE summary message, no per-stage message, no world message to the rivals",
	len(catch) == 1 and not own and not msgsOf(1, "TXT_KEY_HZ_LV_NEWS_WORLD"), (catch, own))
check("C4 the bursts of every stage passed, paid at once: (100 + 100 + 150) per mille x 100,000 = 35,000 beakers "
	"into the current research", len(burst) == 1 and burst[0][2] == 35000, burst)
check("C5 the feast of landfall in the capital (20 x 100 / 100 turns)", cap0.happy == 20, cap0.happy)
del W.msgs[:]
run(71)
own4 = msgsOf(0, "TXT_KEY_HZ_LV_NEWS_OWN_4")
check("C6 stage 4 on its own news turn (71): the own message, a world line to the civilization that met us (1), none "
	"to the one that did not (2), one replay line; S4 replaces S3",
	len(own4) == 1 and msgsOf(1, "TXT_KEY_HZ_LV_NEWS_WORLD_4") and not msgsOf(2, "TXT_KEY_HZ_LV_NEWS_WORLD_4") and
	cap0.hasBuilding(MK("ALPHA_CENTAURI", 4)) and not cap0.hasBuilding(MK("ALPHA_CENTAURI", 3)) and
	W.replay and rec()["p"][0]["ships"]["ALPHA_CENTAURI"]["st"] == 4, (own4, W.msgs))
run(72)
check("C7 nothing more after the last stage (no second burst, no message)", len([x for x in W.research if x[3] == 0]) == 2
	and not errs(), (W.research, errs()))
# a normal launch, stage by stage
fresh()
reset(nPlayers=2, speed=2)
addCity(0, capital=True)
addCity(1, capital=True)
W.players[0].human = True
run(1)
giveHall(0, "LALANDE_21185", 1)		# seen turn 2: L 1, T 20, D 1 -> news 22, 30, 42, 57
got = []
for t in range(2, 60):
	run(t)
	for x in HV.newsLog:
		if x[1] == 0 and (x[0], x[3]) not in got:
			got.append((x[0], x[3]))
check("C8 a ship launched in a running ledger: news of stages 1-4 on turns 22, 30, 42, 57 exactly", got == [(22, 1),
	(30, 2), (42, 3), (57, 4)], got)
check("C9 every changeHasBuilding of a marker went to player 0's capital or took one away: 4 gives, 3 removals",
	len([x for x in W.bcalls if x[3]]) == 4 and len([x for x in W.bcalls if not x[3]]) == 3, W.bcalls)

# ================================================================== D. the keep step after a capital move
fresh()
reset(nPlayers=2, speed=2)
cA = addCity(0, capital=True, name="Old")
cB = addCity(0, name="New")
addCity(1, capital=True)
W.players[0].human = True
giveHall(0, "TAU_CETI", 5)
run(6)
run(47)				# L 5, T 40, D 2: landfall news 47, foothold 55
check("D1 landfall marker in the capital (Old)", cA.hasBuilding(MK("TAU_CETI", 1)))
W.players[0].capital = cB			# the palace moved; the old copy stays in Old
run(48)				# (48 + 0) % 4 == 0: keep turn of player 0
check("D2 keep step (turn 48): the marker given to the new capital, the copy in the old one removed - exactly one",
	cB.hasBuilding(MK("TAU_CETI", 1)) and not cA.hasBuilding(MK("TAU_CETI", 1)) and
	W.players[0].getBuildingCount(MK("TAU_CETI", 1)) == 1, W.bcalls[-3:])
del cB.b[MK("TAU_CETI", 1)]		# the capital was captured / razed: marker gone (bNeverCapture)
cA.b[MK("TAU_CETI", 3)] = 1		# and a wrong stage's marker somewhere
W.players[0].capital = cA
run(51)
check("D3a not a keep turn (51): nothing given back yet", not cA.hasBuilding(MK("TAU_CETI", 1)))
run(52)
check("D3 keep step (turn 52): a lost marker given back, a wrong stage's marker taken away",
	cA.hasBuilding(MK("TAU_CETI", 1)) and W.players[0].getBuildingCount(MK("TAU_CETI", 3)) == 0)
W.players[0].capital = None
run(56)
check("D4 no capital on a keep turn: nothing is given, nothing fails", not errs(), errs())

# ================================================================== E. rivals
fresh()
reset(nPlayers=3, speed=2)
addCity(0, capital=True)
c1 = addCity(1, pop=60, capital=True)
addCity(1, pop=30)
addCity(2, capital=True)
W.players[0].human = True
W.players[1].gold = 10 ** 6
W.teams[1].techs = {T("TECH_HZ_EMBRYO_COLONIZATION"): 1}
W.teams[0].met = {1: 1}
for t in range(1, 40):
	run(t)
lg = list(HV.launchLog)
check("E1 an AI launches the cheapest ship whose technology it has held for AI_LAG (15) turns, on its own AI_PERIOD "
	"cadence: Lalande 21185 by player 1, first seen turn 3, launched turn 19", lg == [(19, 1, "LALANDE_21185")], lg)
e = rec()["p"][1]["ships"]["LALANDE_21185"]
kills = [x for x in W.kills if x[1] == 1]
news = [x for x in W.msgs if x[1].startswith("TXT_KEY_HZ_DV_DEPARTURE_NEWS")]
check("E2 what Depart does: 10 citizens leave the largest city (60 -> 50), the food box halved (5000 -> 3000 of 6000), "
	"the hall rises there, the feast (20), 6000 culture to the owner, the ship made (world count 1) and killed with "
	"delay (True, -1), the live DV news only to civilizations that have met the launcher (0; not 2, who has not - patch 15.1 F6)",
	c1.pop == 50 and c1.food == 3000 and c1.hasBuilding(HALL("LALANDE_21185")) and c1.happy == 20 and
	c1.culture == 6000 and W.created.get(U("LALANDE_21185")) == 1 and kills == [(U("LALANDE_21185"), 1, True, -1)]
	and [x[0] for x in news] == [0], (c1.pop, c1.food, c1.happy, c1.culture, kills, news))
check("E3 the gold price (production needed 24,000 x AI_GOLD_PERCENT 10 %%, DECISIONS_R15 20): 1,000,000 - 2,400", D.AI_GOLD_PERCENT == 10 and W.players[1].gold == 997600,
	W.players[1].gold)
check("E4 the ledger entry of the launch: L 19, ai 1, T 20, D 1", e["L"] == 19 and e.get("ai") == 1 and e["T"] == 20
	and e["D"] == 1, e)
check("E5 nothing of the human player was touched (no building, unit, gold or citizen change of player 0)",
	not [x for x in W.bcalls if x[0] == 0] and W.players[0].gold == 0 and not [x for x in W.inits if x[1] == 0])
# gap, cap, city size, gold, human team
W.teams[1].techs = {}
for row in D.SHIPS:
	W.teams[1].techs[T(row[5])] = 1
c1.pop = 10000
for t in range(40, 140):
	run(t)
mine = [x for x in HV.launchLog if x[1] == 1]
gaps = [mine[k + 1][0] - mine[k][0] for k in range(len(mine) - 1)]
check("E6 one AI player: at most AI_MAX_PER_TEAM (4) ships, at least AI_GAP (12) turns apart: %s" % mine,
	len(mine) == 4 and min(gaps) >= 12, gaps)
fresh()
reset(nPlayers=3, speed=2)
addCity(0, capital=True)
addCity(1, pop=12, capital=True)			# Lalande needs 10 + 3 (AI_POP_MARGIN, DECISIONS_R15 20)
addCity(2, capital=True)
W.players[0].human = True
W.players[1].gold = 2399					# price 2,400 (10 % of 24,000)
W.teams[1].techs = {T("TECH_HZ_EMBRYO_COLONIZATION"): 1}
for t in range(1, 40):
	run(t)
check("E7 no launch with a city too small (12 < 10 + 3) or a treasury too small (2,399 < 2,400)",
	not HV.launchLog and not errs(), (HV.launchLog, errs()))
W.players[1].capital.pop = 13
W.players[1].gold = 2400
for t in range(40, 60):
	run(t)
check("E8 ... and a launch once both are just enough", [x[1] for x in HV.launchLog] == [1], HV.launchLog)
fresh()
reset(nPlayers=3, speed=2)
addCity(0, capital=True)
addCity(1, pop=10000, capital=True)
addCity(2, pop=10000, capital=True)
W.players[0].human = True
W.players[2].team = 0						# player 2 is an AI on the human's team
W.players[1].humanDisabled = True			# player 1 is a human seat under AI autoplay
for i in (1, 2):
	W.players[i].gold = 10 ** 7
for i in (0, 1):
	for row in D.SHIPS:
		W.teams[i].techs[T(row[5])] = 1
for t in range(1, 80):
	run(t)
check("E9 never for a team with a human seat: an AI on the human's team and a human seat under autoplay launch "
	"nothing", not HV.launchLog and not W.inits, HV.launchLog)
# the reserve rule
fresh()
reset(nPlayers=2, speed=2)
addCity(0, capital=True)
addCity(1, pop=10000, capital=True)
W.players[0].human = True
W.players[1].gold = 10 ** 7
for row in D.SHIPS:
	W.teams[1].techs[T(row[5])] = 1
giveHall(0, "ALPHA_CENTAURI", 1)			# the human has 1 hall: needs 3 more
others = ["BARNARDS_STAR", "EPSILON_ERIDANI", "ROSS_128", "TAU_CETI", "TEEGARDENS_STAR", "GLIESE_1061", "LUYTENS_STAR",
	"WOLF_1061"]
for k in others[:7]:
	W.created[U(k)] = 1						# 7 more ships built somewhere: 4 stars free
HV.resetCaches()
W.turn = 2
check("E10 reserve: humanNeed 3, freeStars 4", HV.humanNeed() == 3 and HV.freeStars() == 4,
	(HV.humanNeed(), HV.freeStars()))
for t in range(2, 40):
	run(t)
check("E11 with 4 free and a human needing 3, the AI takes ONE star (4 - 1 >= 3) and then stops",
	len(HV.launchLog) == 1 and HV.freeStars() == 3, HV.launchLog)
W.created[U(others[7])] = 1
fresh()
reset(nPlayers=2, speed=2)
addCity(0, capital=True)
addCity(1, pop=10000, capital=True)
W.players[0].human = True
W.players[1].gold = 10 ** 7
for row in D.SHIPS:
	W.teams[1].techs[T(row[5])] = 1
giveHall(0, "ALPHA_CENTAURI", 1)
for k in others:
	W.created[U(k)] = 1						# 3 stars free, the human needs 3: nothing
for t in range(2, 60):
	run(t)
check("E12 with 3 free and a human needing 3, no AI launch at all", not HV.launchLog, HV.launchLog)
# the property: in a world of 7 AIs racing, a human team can always still reach four
fresh()
reset(nPlayers=8, speed=0)
addCity(0, capital=True)
W.players[0].human = True
for i in range(1, 8):
	addCity(i, pop=10000, capital=True)
	W.players[i].gold = 10 ** 8
	for row in D.SHIPS:
		W.teams[i].techs[T(row[5])] = 1
worst = 99
for t in range(1, 300):
	run(t)
	m = HV.freeStars() - HV.humanNeed()
	if m < worst:
		worst = m
check("E13 seven AI teams with every technology, gold and citizens, 300 turns at Ultrafast: %d launches; free stars "
	"never fall below what the human team still needs (lowest margin %d); 4 stars stay free" % (len(HV.launchLog),
	worst), worst >= 0 and HV.freeStars() == 4 and len(HV.launchLog) == 8, HV.launchLog)
perTeam = {}
for x in HV.launchLog:
	perTeam[x[1]] = perTeam.get(x[1], 0) + 1
check("E14 ... no AI team above AI_MAX_PER_TEAM", max(perTeam.values()) <= D.AI_MAX_PER_TEAM, perTeam)

# ================================================================== F. the Landfall rule and the hook
fresh()
reset(nPlayers=3, speed=2)
for i in range(3):
	addCity(i, capital=True)
W.players[0].human = True
cres = sys.modules["HzCrescendo"]
origFn = cres._ruleLandfall
HV._hook()
HV._hook()
check("F1 the hook put in twice: _RULES['landfall'] is HzVoyages' rule, the remembered original is round 8's own",
	cres._RULES["landfall"] is HV._ruleLandfall and HV._ORIG[0] is origFn and cres._RULES["fleet"] is not None)
W.players[2].capital.b[B(D.FLEET_AWAY)] = 1		# team 2 had The Fleet Is Away before round 15
run(10)
check("F2 activation records the teams that owned The Fleet Is Away: [2]", rec()["old"] == [2], rec()["old"])
del ORIG_CALLS[:]
r2 = HV._ruleLandfall(2, W.players[2], 2, W.teams[2], B(D.FLEET_AWAY))
check("F3 an 'old' team keeps round 8's flat timer (the original rule answers)", r2 == "orig" and ORIG_CALLS == [2])
giveHall(0, "ALPHA_CENTAURI", 10)
run(11)
check("F4 a new team without an arrival: False", HV._ruleLandfall(0, W.players[0], 0, W.teams[0], 0) is False)
W.turn = 36
check("F5 a new team on the turn the word of its first arrival is home (L 10 + 25 + 1 = 36): True, whatever the "
	"pulse order", HV._ruleLandfall(0, W.players[0], 0, W.teams[0], 0) is True)
STORE[(D.RECORD_MOD, D.RECORD_KEY)] = {"v": 1, "t0": "broken"}
del ORIG_CALLS[:]
check("F6 a damaged record: the rule gives round 8's answer", HV._ruleLandfall(0, W.players[0], 0, W.teams[0], 0) ==
	"orig" and ORIG_CALLS == [0])
makeCrescendo(bRules=False)
fresh()
HV._hook()
check("F7 HzCrescendo without _RULES: the hook does nothing, nothing fails", HV._ORIG[0] is None and not errs())
makeCrescendo(bLandfall=False)
HV._hook()
check("F8 _RULES without 'landfall': the hook does nothing", HV._ORIG[0] is None and "landfall" not in
	sys.modules["HzCrescendo"]._RULES)
sys.modules["HzCrescendo"] = None
HV._hook()
check("F9 HzCrescendo absent (round 8 removed): the hook does nothing, the pulse still runs", not errs())
cres = makeCrescendo()
fresh()
HV._hook()
first = HV
fresh()						# a Python reload: a second copy of the module
HV._hook()
check("F10 after a reload the new copy's rule is in the dictionary and the remembered original is still round 8's "
	"(never the old copy's)", cres._RULES["landfall"] is HV._ruleLandfall and HV._ORIG[0] is cres._ruleLandfall and
	first._ruleLandfall is not HV._ruleLandfall)

# ================================================================== G. damaged records
for label, bad in (("a record of another version", {"v": 99, "t0": 3, "p": {}}),
		("a record with a broken entry", {"v": 1, "t0": 3, "old": [], "p": {0: {"civ": "CIVILIZATION_A", "ships": {
			"ALPHA_CENTAURI": {"L": "x"}}}}}), ("not a dictionary at all", ["junk"])):
	fresh()
	reset(nPlayers=2, speed=2)
	addCity(0, capital=True)
	addCity(1, capital=True)
	giveHall(0, "ALPHA_CENTAURI", 5)
	STORE[(D.RECORD_MOD, D.RECORD_KEY)] = bad
	run(20)
	r = rec()
	check("G %s: set aside under 'bad', a fresh record activated and seeded from the halls, the turn goes on" % label,
		r.get("bad") == bad and r.get("v") == 1 and r["p"][0]["ships"]["ALPHA_CENTAURI"]["L"] == 5 and
		len(errs()) == 1, (r, errs()))

# ================================================================== H. a destroyed owner, a reused slot
fresh()
reset(nPlayers=3, speed=2)
for i in range(3):
	addCity(i, capital=True)
W.players[0].human = True
W.teams[0].met = {1: 1}
giveHall(1, "TAU_CETI", 5)					# L 5, T 40, D 2: news 47, 55, 67, 82
run(6)
W.players[1].alive = False					# destroyed while its ship is under way
W.players[1].cityList = []
W.players[1].capital = None
run(20)
e = rec()["p"][1]["ships"]["TAU_CETI"]
check("H1 the owner is gone: the entry becomes an orphan (o = the turn it was found)", e.get("o") == 20, e)
check("H2 The Orphan Ship story for a civilization that had met the owner (true), not for one that had not",
	HV.story("EVENTTRIGGER_HZ_LP_ORPHAN", 0) and not HV.story("EVENTTRIGGER_HZ_LP_ORPHAN", 2))
del W.msgs[:]
del W.bcalls[:]
run(47)
check("H3 its landfall news is world news only (to 0 who met the owner, not to 2), no marker for anybody, no burst",
	msgsOf(0, "TXT_KEY_HZ_LV_NEWS_WORLD_1") and not msgsOf(2, "TXT_KEY_HZ_LV_NEWS_WORLD_1") and not W.bcalls and
	not [x for x in W.research if x[3] == 1] and e["st"] == 1, (W.msgs, W.bcalls))
for t in range(48, 90):
	run(t)
check("H4 the orphan's colony runs to its last stage (st 4) on world news alone; no error", e["st"] == 4 and not errs(),
	(e, errs()))
fresh()
reset(nPlayers=3, speed=2)
for i in range(3):
	addCity(i, capital=True)
giveHall(2, "ROSS_128", 5)
run(6)
W.players[2].civ = 8						# the slot is taken by another civilization
run(7)
r = rec()
check("H5 a reused slot: the old part moves to 'gone' with its ship (an orphan), the new civilization starts fresh",
	r["p"][2]["civ"] == "CIVILIZATION_X" and not r["p"][2]["ships"] and r["gone"][0]["id"] == 2 and
	r["gone"][0]["ships"]["ROSS_128"].get("o") and not errs(), r)

# ================================================================== I. bursts without research, the Receiver, the cap
fresh()
reset(nPlayers=2, speed=2)
addCity(0, capital=True)
addCity(1, capital=True)
W.players[0].research = -1
giveHall(0, "LALANDE_21185", 1)
run(2)
run(22)
r = rec()
check("I1 no current research at the news: the burst waits in the record (due 100 per mille), nothing paid",
	r["p"][0]["due"] == 100 and not W.research, r["p"][0])
W.players[0].research = T("TECH_RESEARCHED_NOW")
W.players[0].capital.b[B(D.RECEIVER)] = 1
run(23)
check("I2 paid on the next pulse with a research goal, x 1.5 with the Long Watch Receiver: 15,000",
	W.research == [(0, T("TECH_RESEARCHED_NOW"), 15000, 0)] and rec()["p"][0]["due"] == 0, W.research)
W.techCost = 10 ** 10
del W.research[:]
HV._pay({"due": 100}, 0, W.players[0], 0)
check("I3 a huge cost (10^10 x 0.15): one payment never exceeds BURST_CAP (10^9)", W.research and
	W.research[0][2] == 10 ** 9, W.research)
W.teams[0].progress[T("TECH_RESEARCHED_NOW")] = 1900000000
del W.research[:]
HV._pay({"due": 100}, 0, W.players[0], 0)
check("I4 ... and never pushes the engine's int progress past 2,000,000,000 (progress 1.9e9: 100,000,000 paid)",
	W.research and W.research[0][2] == 100000000, W.research)

# ================================================================== J. stories
fresh()
reset(nPlayers=3, speed=2)
for i in range(3):
	addCity(i, capital=True)
W.players[0].human = True
W.teams[0].met = {1: 1}
W.teams[0].techs = {T("TECH_HZ_EMBRYO_COLONIZATION"): 1}
run(1)
st = HV.story
check("J1 before any ship: every story rule answers False", not st("EVENTTRIGGER_HZ_LP_CARRIER", 0) and
	not st("EVENTTRIGGER_HZ_LP_TWO_SKIES", 0) and not st("EVENTTRIGGER_HZ_LP_WAIT", 0) and
	not st("EVENTTRIGGER_HZ_LP_RIVAL_SAIL", 0) and not st("EVENTTRIGGER_HZ_LP_LAST_SHIP", 0) and
	not st("EVENTTRIGGER_HZ_LS_ALPHA_CENTAURI_APPROACH", 0))
giveHall(0, "ALPHA_CENTAURI", 1)				# L 1, T 25, D 1: arrival 26, landfall news 27
giveHall(1, "LALANDE_21185", 1)
run(2)
W.turn = 2
check("J2 under way: Two Skies and Wait true; Carrier not yet (2 x speed turns after launch = turn 3)",
	st("EVENTTRIGGER_HZ_LP_TWO_SKIES", 0) and st("EVENTTRIGGER_HZ_LP_WAIT", 0) and
	not st("EVENTTRIGGER_HZ_LP_CARRIER", 0))
W.turn = 3
check("J3 Carrier on turn 3", st("EVENTTRIGGER_HZ_LP_CARRIER", 0))
W.turn = 7
s7 = st("EVENTTRIGGER_HZ_LP_SHIELD", 0)
W.turn = 8
check("J4 Shield: past 25 percent (ceil(25 x 0.25) = 7 turns after launch: turn 8, not 7)", not s7 and
	st("EVENTTRIGGER_HZ_LP_SHIELD", 0))
W.turn = 15
s15 = st("EVENTTRIGGER_HZ_LP_SILENCE", 0)
W.turn = 15 + 0
W.turn = 16
check("J5 Silence: the first ship past 55 percent (ceil(13.75) = 14 turns: turn 15)", s15)
W.turn = 24
a24 = st("EVENTTRIGGER_HZ_LS_ALPHA_CENTAURI_APPROACH", 0)
W.turn = 25
a25 = st("EVENTTRIGGER_HZ_LS_ALPHA_CENTAURI_APPROACH", 0)
check("J6 First Light of Alpha Centauri: 90 percent of the way (23 turns) + 90 percent of the light time (1) = turn 25, "
	"before the word of landfall (27); not for another star; not for player 2", not a24 and a25 and
	not st("EVENTTRIGGER_HZ_LS_LALANDE_21185_APPROACH", 0) and not st("EVENTTRIGGER_HZ_LS_ALPHA_CENTAURI_APPROACH", 2))
check("J7 Rival Sail: player 0 has met 1, which has a ship (true); player 2 has met nobody (false)",
	st("EVENTTRIGGER_HZ_LP_RIVAL_SAIL", 0) and not st("EVENTTRIGGER_HZ_LP_RIVAL_SAIL", 2))
check("J8 Star Taken: team 0 holds Embryo Colonization and team 1 launched Lalande 21185 (true); team 2 holds nothing",
	st("EVENTTRIGGER_HZ_LP_STAR_TAKEN", 0) and not st("EVENTTRIGGER_HZ_LP_STAR_TAKEN", 2))
W.turn = 26
q26 = st("EVENTTRIGGER_HZ_LP_QUIET_AIR", 0)
W.turn = 27
check("J9 Quiet Air from the word of landfall (27), not on the arrival itself (26)", not q26 and
	st("EVENTTRIGGER_HZ_LP_QUIET_AIR", 0))
W.turn = 28
c28 = st("EVENTTRIGGER_HZ_LP_CONVERSATION", 0)
W.turn = 29
check("J10 Slow Conversation: two light times (2 x 1) after the word of landfall: turn 29, not 28", not c28 and
	st("EVENTTRIGGER_HZ_LP_CONVERSATION", 0))
W.turn = 30
check("J11 Wait false once the ship has arrived", not st("EVENTTRIGGER_HZ_LP_WAIT", 0))
check("J12 an unknown trigger name: False, noted once", not st("EVENTTRIGGER_HZ_LP_NOT_A_RULE", 0) and
	len(HV._errors) == 1)
del HV._errors[:]
for row in D.SHIPS:
	if row[0] not in ("ALPHA_CENTAURI", "LALANDE_21185"):
		giveHall(2, row[0], 30)
run(31)
check("J13 Last Ship once all twelve stars are in the ledger", st("EVENTTRIGGER_HZ_LP_LAST_SHIP", 0))
check("J14 storyCanDo through the trigger index (Carrier), and False for a broken argument",
	HV.storyCanDo((TD(0, TRIGGERS.index("EVENTTRIGGER_HZ_LP_CARRIER")),)) is True and
	HV.storyCanDo((None,)) is False)
check("J15 every LS / LP trigger of plan\\events_r15.tsv that names hzVoyagesStory has a rule here",
	len(HV._STORIES) == 23, len(HV._STORIES))

# ================================================================== K. API for the tab and the Book
fresh()
reset(nPlayers=3, speed=2)
for i in range(3):
	addCity(i, capital=True)
W.teams[0].met = {1: 1}
giveHall(0, "ALPHA_CENTAURI", 1)
giveHall(1, "LALANDE_21185", 1)
giveHall(2, "TAU_CETI", 1)
run(2)
W.turn = 40
L = HV.ledger(0)
rels = {}
for x in L:
	rels[x["key"]] = (x["rel"], x["stage"], x["next"])
check("K1 ledger(0): own / met / unknown, the stage whose news is home and the next news turn (the tab's rows)",
	rels == {"ALPHA_CENTAURI": ("own", 2, 47), "LALANDE_21185": ("met", 2, 42), "TAU_CETI": ("unknown", 0, 43)}, rels)
check("K2 an unknown owner is written with the UNKNOWN_KEY text", [x["adj"] for x in L if x["key"] == "TAU_CETI"] ==
	[u"TXT_KEY_HZ_LV_UNKNOWN_POWER"])
facts = HV.voyagesFacts(0)
check("K3 Book facts for player 0: own launch and landfall, the met rival's launch and landfall, nothing of the unknown "
	"power (4 clauses)", len(facts) == 4 and facts[0][0] == 1, facts)
FACTS_BEFORE = len(FACTS)


class EM:
	def __init__(self):
		self.h = []

	def addEventHandler(self, ev, fn):
		self.h.append(ev)
em = EM()
HV.HzVoyages(em)
check("K4 the BUG class: OnLoad and GameStart handlers, the Book source registered, the hook in, no tab without LO",
	em.h == ["OnLoad", "GameStart"] and len(FACTS) == FACTS_BEFORE + 1 and
	sys.modules["HzCrescendo"]._RULES["landfall"] is HV._ruleLandfall and not errs(), (em.h, errs()))

# ================================================================== L. defensive paths, cost, removal
fresh()
reset(nPlayers=2, speed=2)
addCity(0, capital=True)
addCity(1, capital=True)
giveHall(0, "ALPHA_CENTAURI", 1)
run(2)
RAISE["getBuildingCount"] = RuntimeError
W.turn = 3
v = HV.pulse((TD(0),))
v2 = HV.pulse((TD(1),))
del RAISE["getBuildingCount"]
nErr = len(errs())
check("L1 an engine failure inside the pulse: False returned, the turn goes on, each failing step logged ONCE "
	"(%s)" % errs(), v is False and v2 is False and nErr >= 1 and nErr == len(dict([(x, 1) for x in errs()])))
check("L2 pulse with a broken argument: False", HV.pulse((None,)) is False)
check("L3 every text key the module asked for is in the batch's GameText or a live key", not BADKEYS, BADKEYS)
# cost of a steady pulse with all twelve ships in ledgers
fresh()
reset(nPlayers=8, speed=2)
for i in range(8):
	addCity(i, capital=True)
	for k in range(5):
		addCity(i)
k = 0
for row in D.SHIPS:
	giveHall(k % 8, row[0], 1)
	k += 1
run(2)
run(3)
c0 = CALLS[0]
run(5)
c1 = CALLS[0] - c0
check("L4 cost: a whole game turn of 8 players with all twelve ships in ledgers (no news, no keep turn for most) "
	"needs %d engine calls" % c1, c1 < 400, c1)
# removal: module gone, record left; installed again later
fresh()
reset(nPlayers=2, speed=2)
addCity(0, capital=True)
addCity(1, capital=True)
W.players[0].human = True
giveHall(0, "ALPHA_CENTAURI", 1)
run(2)
run(27)
saved = repr(rec())
blk = read(LV + '/_work/blocks_LV.md').split('```python\n')[1].split('```')[0]
ns = {}
sys.modules["HzVoyages"] = None					# the module removed: "import HzVoyages" fails
makeCrescendo()									# the game restarted: round 8's dictionary is the file's again
exec(compile(blk, "CvRandomEventInterface block", "exec"), ns)
w1 = ns["hzVoyagesPulse"]((TD(0),))
w2 = ns["hzVoyagesStory"]((TD(0, 1),))
check("W1 removal: the wrappers answer False without the module (logged once each), the record stays in the save "
	"unread, round 8's Landfall rule is the file's own", w1 is False and w2 is False and repr(rec()) == saved and
	ns["_hzVoyagesFailed"] == ["hzVoyagesPulse", "hzVoyagesStory"] and
	sys.modules["HzCrescendo"]._RULES["landfall"] is sys.modules["HzCrescendo"]._ruleLandfall)
fresh()
ns = {}
exec(compile(blk, "CvRandomEventInterface block", "exec"), ns)
del W.msgs[:]
W.turn = 60
w3 = ns["hzVoyagesPulse"]((TD(0),))
e = rec()["p"][0]["ships"]["ALPHA_CENTAURI"]
check("W2 installed again on turn 60: the record is found (t0 unchanged), stages 2 and 3 that came meanwhile are caught "
	"up in one pulse with one summary message", w3 is False and rec()["t0"] == 2 and e["st"] == 3 and
	len(msgsOf(0, "TXT_KEY_HZ_LV_CATCHUP")) == 1 and not msgsOf(0, "TXT_KEY_HZ_LV_NEWS_OWN"), (e, W.msgs))
W.turn = 61
check("W3 the wrapper of the stories passes through (Two Skies for player 0: True)",
	ns["hzVoyagesStory"]((TD(0, TRIGGERS.index("EVENTTRIGGER_HZ_LP_TWO_SKIES")),)) is True)
sys.modules["SdToolKit"] = None
fresh()
W.turn = 62
w4 = HV.pulse((TD(0),))
sys.modules["SdToolKit"] = sdtk
check("W4 without SdToolKit: the pulse returns False and notes it once", w4 is False and len(errs()) >= 1, errs())

# ------------------------------------------------------------------ patch 15.1 F6: who hears a rival's departure
fresh()
reset(nPlayers=7, speed=2)
W.players[3].team = 1				# a team mate of the launcher (player 1, team 1)
W.teams[0].met = {1: 1}				# team 0 has met team 1
W.teams[2].met = {}					# team 2 has not
W.teams[4].met = {1: 1}				# team 4 has met team 1, but player 4 is dead
W.players[4].alive = False
W.teams[5].met = {3: 1}				# team 5 met another team only
W.teams[6].met = {1: 1}				# player 6 alive, has met team 1
r6 = HV._newsRecipients(1, 1)
check("P15.1 F6a recipients of news naming player 1 (team 1): the met players 0 and 6 and the team mate 3; not the "
	"launcher, not 2 or 5 (never met team 1), not the dead 4: %r" % (r6,), r6 == [0, 3, 6], r6)
check("P15.1 F6b a negative team hears nothing and asks nothing", HV._newsRecipients(1, -1) == [], HV._newsRecipients(1, -1))
fresh()
reset(nPlayers=4, speed=2)
addCity(0, capital=True)
cF = addCity(1, pop=60, capital=True)
addCity(2, capital=True)
addCity(3, capital=True)
W.players[0].human = True
W.players[1].gold = 10 ** 6
W.teams[1].techs = {T("TECH_HZ_EMBRYO_COLONIZATION"): 1}
W.players[3].team = 1
W.teams[0].met = {}
for t in range(1, 40):
	run(t)
newsF = [x[0] for x in W.msgs if x[1].startswith("TXT_KEY_HZ_DV_DEPARTURE_NEWS")]
check("P15.1 F6c a real AI launch (player 1) when the human has NOT met it: its team mate 3 hears the departure, the "
	"human 0 and player 2 get no line (launches %r)" % (list(HV.launchLog),), [x[1] for x in HV.launchLog][:1] == [1] and
	newsF == [3], (newsF, list(HV.launchLog)))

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
