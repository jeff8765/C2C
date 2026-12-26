# Offline test of batch JK (HzHistory.py, HzHistoryText.py, HzHistoryData.py). Runs UNCHANGED under the game's own
# interpreter (python24.dll, Python 2.4.1) and under Python 3:
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <HZ>\staging\BA\_work\py_check\run_py24.ps1
#       -Script <HZ>\staging\JK\_work\test_history.py -Dir <HZ> -Out <HZ>\staging\JK\_work\out_py24.txt
#   python test_history.py <HZ> <HZ>\staging\JK\_work\out_py3.txt
# The engine is faked with classes that have ONLY the methods the module may call (an unknown one raises
# AttributeError). The world is the player's REAL game (a copy of the save of 2026-11-30, turn 1485, read by
# extract_fixture.py): every replay line, every city, every building of every city with its year, the building infos
# from the XML, the eras, the pack events' texts. What is synthetic is said where it is made: the per-turn statistics
# (the save reader cannot read the player section), the civilization names of the AI leaders, and the extra lines /
# cities / records of the scale case. BugData and SdToolKit are the mod's own files (Assets\Python\BUG, Contrib).
# Writes the Book of the fixture game as plain text into book_sample.txt next to this script.
import sys

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]

PY3 = sys.version_info[0] >= 3
MOD = HZ_DIR.replace('\\', '/').rstrip('/')
MOD = MOD[:MOD.rfind('/')]
JK = HZ_DIR + '/staging/JK'
# The game's standard library (cPickle's helpers) for python24.dll; it ships compiled only, nothing is written there.
# The mod's and the batch's modules are NOT put on sys.path: loadMod() below runs them from their source, so no
# interpreter ever writes a .pyc / __pycache__ into Assets or into the staging folder (a first version of this test
# did, under Assets\Python\Contrib - removed 2026-12-01, see notes_JK.md).
if not PY3:
	sys.path.insert(0, "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Assets/Python/System")
ModuleType = type(sys)
if PY3:
	sys.dont_write_bytecode = True
	# Python 3 stand-ins for what the game's Python 2.4 gives BugData: cPickle with protocol 0 text strings
	import pickle as _pickle
	import builtins
	_cp = ModuleType('cPickle')

	def _dumps(obj, protocol=0):
		return _pickle.dumps(obj, protocol).decode('latin-1')

	def _loads(s):
		if isinstance(s, str):
			s = s.encode('latin-1')
		return _pickle.loads(s)
	_cp.dumps = _dumps
	_cp.loads = _loads
	sys.modules['cPickle'] = _cp
	builtins.basestring = str
	builtins.unicode = str
	builtins.xrange = range
import time
try:
	clock = time.clock
except AttributeError:
	clock = time.perf_counter

RESULTS = []
LOG = []


def check(name, ok, detail=""):
	RESULTS.append((name, bool(ok), detail))


def say(s):
	LOG.append(s)


def readTsv(name):
	f = open(JK + '/_work/' + name, 'rb')
	try:
		data = f.read().decode('utf-8')
	finally:
		f.close()
	out = []
	for line in data.split('\n'):
		if line:
			out.append(line.split('\t'))
	return out

# ------------------------------------------------------------------------------------------------ fixture
REPLAY = []				# (turn, type, player, x, y, colour, text)
for r in readTsv('fixture_replay.tsv'):
	REPLAY.append((int(r[0]), int(r[1]), int(r[2]), int(r[3]), int(r[4]), int(r[5]), r[6]))
CITIES = []				# (id, owner, x, y, name key, founded, acquired, original, previous, pop, highest)
for r in readTsv('fixture_cities.tsv'):
	CITIES.append((int(r[0]), int(r[1]), int(r[2]), int(r[3]), r[4], int(r[5]), int(r[6]), int(r[7]), int(r[8]),
		int(r[9]), int(r[10])))
LEDGER = {}				# (owner, city id) -> {building Type: year}
BUILTBY = {}			# (owner, city id) -> {building Type: player who built it}
for r in readTsv('fixture_ledger.tsv'):
	LEDGER.setdefault((int(r[0]), int(r[1])), {})[r[2]] = int(r[4])
	BUILTBY.setdefault((int(r[0]), int(r[1])), {})[r[2]] = int(r[3])
BINFO = []				# (Type, name, max global, max player, era Type, movie, prereq tech, special building, bAutoBuild, iCost)
for r in readTsv('fixture_buildings.tsv'):
	while len(r) < 10:
		r.append('')
	BINFO.append(r)
ERAS = readTsv('fixture_eras.tsv')
EVTEXT = {}
for r in readTsv('fixture_events.tsv'):
	EVTEXT[r[0]] = (len(r) > 1 and r[1]) or ''

# leader names as the replay writes them (the handle of player 0 included - it must never reach the book)
NAMES = {}
for t, ty, p, x, y, c, text in REPLAY:
	for sep in (' has adopted the ', ' has made peace with ', "'s Golden Age begins", ' declares war on '):
		k = text.find(sep)
		if k > 0 and p not in NAMES and p >= 0:
			NAMES[p] = text[:k]
HANDLE = NAMES.get(0, 'PLAYER0')
# SYNTHETIC: the civilizations of the leaders (adjective, short description) - for the fake engine only
CIVS = {0: ("American", "America"), 1: ("Mayan", "Maya"), 2: ("Incan", "Inca"), 3: ("Dutch", "the Netherlands"),
	4: ("Japanese", "Japan"), 5: ("French", "France"), 6: ("Shuar", "Shuar"), 7: ("Polynesian", "Polynesia"),
	8: ("Celtic", "the Celts"), 9: ("Zulu", "Zululand"), 10: ("Ottoman", "the Ottomans"), 11: ("Thai", "Siam"),
	12: ("Holy Roman", "the Holy Roman Empire"), 13: ("Egyptian", "Egypt"), 14: ("Kushite", "Kush"),
	15: ("Hungarian", "Hungary"), 16: ("Gran Colombian", "Gran Colombia"), 17: ("Carthaginian", "Carthage"),
	18: ("City State", "City State"), 19: ("City State", "City State"), 49: ("Neanderthal", "Neanderthals"),
	50: ("Barbarian", "Barbarians")}
# Snail calendar (CIV4GameSpeedInfo.xml GAMESPEED_SNAIL: (months, days, turns) per increment), START_YEAR -200000
SNAIL = [(3072, 0, 586), (778, 0, 586), (0, 3732, 1041), (0, 778, 763), (0, 481, 712), (0, 171, 737), (0, 68, 793),
	(0, 26, 1244), (0, 20, 1080), (0, 31, 1162), (0, 50, 1080), (0, 303, 832), (0, 579, 622), (0, 945, 762)]
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
	"November", "December")


def snailDays(turn):
	days = 0.0
	left = turn
	for mo, dy, n in SNAIL:
		k = min(left, n)
		days += k * (mo * 30.4375 + dy)
		left -= k
		if left <= 0:
			break
	return days


def yearOf(turn):
	return int(-200000 + snailDays(turn) / 365.25)

# ------------------------------------------------------------------------------------------------ fake engine
CALLS = [0]


class Enum:
	def __init__(self, **kw):
		for k in kw:
			setattr(self, k, kw[k])


ext = ModuleType("CvPythonExtensions")
ext.WidgetTypes = Enum(WIDGET_GENERAL=0, WIDGET_CLOSE_SCREEN=1, WIDGET_PEDIA_JUMP_TO_BUILDING=2)
ext.PanelStyles = Enum(PANEL_STYLE_MAIN=0, PANEL_STYLE_MAIN_BLACK50=1)
ext.FontTypes = Enum(TITLE_FONT=0, GAME_FONT=1)
ext.PopupStates = Enum(POPUPSTATE_IMMEDIATE=0)
ext.TableStyles = Enum(TABLE_STYLE_STANDARD=0)
ext.NotifyCode = Enum(NOTIFY_CLICKED=0, NOTIFY_CURSOR_MOVE_ON=4, NOTIFY_CHARACTER=6)	# HandleInputUtil.NOTIFY_CODES
ext.InputTypes = Enum(KB_ESCAPE=1, KB_H=20, KB_LCONTROL=45, KB_LALT=56)	# the game's values (bench log HIST3)
ext.InterfaceVisibility = Enum(INTERFACE_SHOW=0, INTERFACE_HIDE=1, INTERFACE_HIDE_ALL=2, INTERFACE_MINIMAP_ONLY=3,
	INTERFACE_ADVANCED_START=4)


class Info:
	def __init__(self, sType, desc, **kw):
		self.sType = sType
		self.desc = desc
		self.kw = kw

	def getType(self):
		return self.sType

	def getDescription(self):
		CALLS[0] += 1
		return self.desc


class BuildingInfo(Info):
	def getMaxGlobalInstances(self):
		return self.kw.get("glob", -1)

	def getMaxPlayerInstances(self):
		return self.kw.get("plr", -1)

	def getPrereqAndTech(self):
		return self.kw.get("tech", -1)

	def getProductionCost(self):
		return self.kw.get("cost", 100)

	def getSpecialBuildingType(self):
		sp = self.kw.get("special", "")
		if not sp:
			return -1
		if sp not in SPECIALS:
			SPECIALS.append(sp)
		return SPECIALS.index(sp)

	def isAutoBuild(self):
		return self.kw.get("auto", False)

	def getMovie(self):
		return self.kw.get("movie", "")

	def getButton(self):
		return "Art/Interface/Buttons/" + self.sType + ".dds"


SPECIALS = []


class TechInfo(Info):
	def getEra(self):
		return self.kw.get("era", 0)

	def getButton(self):
		return ",Art/Interface/Buttons/TechTree.dds,1,1"


class EventInfo(Info):
	pass


class World:
	pass


W = World()


def setupWorld(scale=False):
	"""The fixture world. scale=True: player 0 owns all 35 cities, the game is at turn 1500, 1,200 replay lines."""
	W.eras = [Info(e[0], e[1]) for e in ERAS]
	eraIdx = {}
	for i in range(len(ERAS)):
		eraIdx[ERAS[i][0]] = i
	W.techs = []
	techIdx = {}
	for r in BINFO:
		if r[6] and r[6] not in techIdx:
			techIdx[r[6]] = len(W.techs)
			W.techs.append(TechInfo(r[6], r[6].replace("TECH_", "").replace("_", " ").title(), era=eraIdx.get(r[4], 0)))
	for ty in ("TECH_WRITING", "TECH_IRON_WORKING", "TECH_MATHEMATICS"):
		if ty not in techIdx:
			techIdx[ty] = len(W.techs)
			W.techs.append(TechInfo(ty, ty.replace("TECH_", "").replace("_", " ").title(), era=1))
	W.techIdx = techIdx
	W.buildings = []
	W.bIdx = {}
	for r in BINFO:
		W.bIdx[r[0]] = len(W.buildings)
		W.buildings.append(BuildingInfo(r[0], r[1], glob=int(r[2]), plr=int(r[3]), tech=techIdx.get(r[6], -1),
			movie=r[5], cost=int(r[9] or 0), special=r[7], auto=(r[8] == "1")))
	import HzHistoryData as HD
	extra = list(HD.RACES) + [row[0] for row in HD.SPIRITS] + list(HD.LEGACY)
	for row in HD.SAGAS + HD.CHARTERS:
		extra += list(row)
	try:
		import HzGrandeurData
		extra += [row[0] for row in HzGrandeurData.CAPSTONES]
	except ImportError:
		pass
	try:
		import HzCrescendoData
		for row in HzCrescendoData.DESTINIES:
			extra += [st[1] for st in row[2]]
		extra += [HzCrescendoData.FILTER_ACCEPTED, HzCrescendoData.FILTER_DECLINED]
	except ImportError:
		pass
	eraTech = {}
	for i in range(len(W.techs)):
		eraTech.setdefault(W.techs[i].getEra(), i)
	for e in range(len(ERAS)):
		if e not in eraTech:
			eraTech[e] = len(W.techs)
			W.techs.append(TechInfo("TECH_ERA_%d" % e, "Era %d Technology" % e, era=e))
	k = 0
	for ty in extra:
		if ty not in W.bIdx:
			W.bIdx[ty] = len(W.buildings)
			W.buildings.append(BuildingInfo(ty, ty.replace("BUILDING_HZ_", "").replace("_", " ").title(),
				plr=1, tech=k % len(W.techs)))
			k += 1
	W.events = []
	W.evIdx = {}
	for ty in sorted(HD.EVENTS.keys()):
		W.evIdx[ty] = len(W.events)
		W.events.append(EventInfo(ty, EVTEXT.get(ty, "")))
	W.civicOptions = [Info("CIVICOPTION_GOVERNMENT", "Government"), Info("CIVICOPTION_HZ_LANGUAGE", "Language Ladder")]
	W.civics = [Info("CIVIC_CHIEFDOM", "Chiefdom"), Info("CIVIC_HZ_ORAL_LORE", "Oral Lore")]
	W.turn = 1485
	if scale:
		W.turn = 1500
	W.replay = list(REPLAY)
	if scale:
		for k in range(1200 - len(W.replay)):
			W.replay.append((1486 + k % 14, 0, 17, -1, -1, 0, "%s has made peace with %s!" % (NAMES[17], NAMES[k % 15 + 1])))
	W.scriptData = ""
	W.players = {}
	for p in CIVS:
		pl = Player(p)
		W.players[p] = pl
	for row in CITIES:
		cid, owner, x, y, key, tf, ta, orig, prev, pop, hp = row
		if scale and owner != 0:
			orig = owner
			owner = 0
			ta = max(tf, 1400 + cid % 90)
		c = City(cid, owner, x, y, key, tf, ta, orig, LEDGER.get((row[1], cid), {}), BUILTBY.get((row[1], cid), {}))
		W.players[owner].cityList.append(c)
	W.players[0].era = 0
	for c in W.players[0].cityList:
		for ty in c.ledgerTypes:
			i = W.bIdx.get(ty)
			if i is not None and W.buildings[i].kw.get("tech", -1) >= 0:
				W.players[0].era = max(W.players[0].era, W.techs[W.buildings[i].kw["tech"]].getEra())
	W.knownTeams = {}
	W.active = 0
	W.startTurn = 0
	W.mapsInitialized = 1


class City:
	def __init__(self, cid, owner, x, y, key, tf, ta, orig, ledger, builtBy=None):
		self.cid = cid
		self.owner = owner
		self.x = x
		self.y = y
		name = key.replace("TXT_KEY_CITY_NAME_", "").replace("_", " ").title()
		if name.endswith(" Dc"):
			name = name[:-3] + " D.C."
		self.name = name
		self.tf = tf
		self.ta = ta
		self.orig = orig
		self.ledger = {}
		for ty, yr in ledger.items():
			i = W.bIdx.get(ty)
			if i is not None:
				self.ledger[i] = yr
		self.ledgerTypes = ledger
		self.builtBy = {}
		for ty, by in (builtBy or {}).items():
			i = W.bIdx.get(ty)
			if i is not None:
				self.builtBy[i] = by

	def getName(self):
		CALLS[0] += 1
		return self.name

	def getGameTurnFounded(self):
		CALLS[0] += 1
		return self.tf

	def getGameTurnAcquired(self):
		CALLS[0] += 1
		return self.ta

	def getOriginalOwner(self):
		CALLS[0] += 1
		return self.orig

	def getOwner(self):
		CALLS[0] += 1
		return self.owner

	def getID(self):
		return self.cid

	def getX(self):
		return self.x

	def getY(self):
		return self.y

	def getBuildingOriginalTime(self, b):
		CALLS[0] += 1
		return self.ledger.get(b, -2147483648)

	def getBuildingOriginalOwner(self, b):
		CALLS[0] += 1
		return self.builtBy.get(b, self.owner)


def ledgerCall(c):
	def call():
		CALLS[0] += 1
		out = []
		for b in sorted(c.ledger.keys()):
			out.append((b, c.builtBy.get(b, c.owner), c.ledger[b]))
		return out
	return call


class EventData:
	def __init__(self, t):
		self.iTurn = t


class Player:
	def __init__(self, p):
		self.p = p
		self.cityList = []
		self.era = 0
		self.human = (p == 0)
		self.events = {}		# event index -> turn (getEventOccured: only the last two turns)

	def getName(self):
		return NAMES.get(self.p, "Leader %d" % self.p)

	def getCivilizationAdjective(self, i):
		return CIVS[self.p][0]

	def getCivilizationShortDescription(self, i):
		return CIVS[self.p][1]

	def getCivilizationType(self):
		return self.p

	def isEverAlive(self):
		return True

	def isAlive(self):
		return True

	def isHuman(self):
		return self.human

	def isHumanDisabled(self):
		return False

	def getCurrentEra(self):
		return self.era

	def cities(self):
		CALLS[0] += 1
		return list(self.cityList)

	def getBuildingCount(self, b):
		CALLS[0] += 1
		n = 0
		for c in self.cityList:
			if b in c.ledger:
				n += 1
		return n

	def getCivics(self, o):
		return o % 2

	def getEventOccured(self, e):
		CALLS[0] += 1
		t = self.events.get(e)
		if t is None or W.turn - t > 2:
			return None
		return EventData(t)

	# SYNTHETIC statistics (the save reader cannot read the player section)
	def getAgricultureHistory(self, t):
		return 20 + t // 12

	def getIndustryHistory(self, t):
		return 5 + (t * t) // 40000

	def getEconomyHistory(self, t):
		return 10 + t // 30

	def getCultureHistory(self, t):
		return 1 + (t * t) // 9000


class PlayerB(Player):
	"""a player of an engine WITH the round-12 binding getEventOccuredTurn"""

	def getEventOccuredTurn(self, e):
		CALLS[0] += 1
		return self.allEvents.get(e, -1)


class Game:
	def getGameTurn(self):
		return W.turn

	def getStartTurn(self):
		return W.startTurn

	def getStartEra(self):
		return 0

	def getActivePlayer(self):
		return W.active

	def getNumReplayMessages(self):
		return len(W.replay)

	def getReplayMessageType(self, i):
		CALLS[0] += 1
		return W.replay[i][1]

	def getReplayMessageTurn(self, i):
		CALLS[0] += 1
		return W.replay[i][0]

	def getReplayMessagePlayer(self, i):
		CALLS[0] += 1
		return W.replay[i][2]

	def getReplayMessageText(self, i):
		CALLS[0] += 1
		return W.replay[i][6]

	def getReplayMessagePlotX(self, i):
		return W.replay[i][3]

	def getReplayMessagePlotY(self, i):
		return W.replay[i][4]

	def getTurnYear(self, t):
		CALLS[0] += 1
		return yearOf(t)

	def countKnownTechNumTeams(self, t):
		return W.knownTeams.get(t, 1)

	def getScriptData(self):
		return W.scriptData

	def setScriptData(self, s):
		W.scriptData = s


class GlobalContext:
	def getGame(self):
		return Game()

	def getPlayer(self, i):
		return W.players.get(i)

	def getMAX_PLAYERS(self):
		return 51

	def getNumBuildingInfos(self):
		return len(W.buildings)

	def getBuildingInfo(self, i):
		return W.buildings[i]

	def getNumTechInfos(self):
		return len(W.techs)

	def getTechInfo(self, i):
		return W.techs[i]

	def getNumEraInfos(self):
		return len(W.eras)

	def getEraInfo(self, i):
		return W.eras[i]

	def getNumEventInfos(self):
		return len(W.events)

	def getEventInfo(self, i):
		return W.events[i]

	def getNumCivicOptionInfos(self):
		return len(W.civicOptions)

	def getCivicOptionInfo(self, i):
		return W.civicOptions[i]

	def getSpecialBuildingInfo(self, i):
		return Info(SPECIALS[i], SPECIALS[i])

	def getCivicInfo(self, i):
		return W.civics[i]

	def getCivilizationInfo(self, i):
		return Info("CIVILIZATION_%d" % i, CIVS.get(i, ("?", "?"))[1])

	def getNumMapsInitialized(self):
		return W.mapsInitialized


class Translator:
	def getText(self, key, args):
		if key == "TXT_KEY_TIME_BC":
			return "%d BC" % args[0]
		if key == "TXT_KEY_TIME_AD":
			return "%d AD" % args[0]
		if key.startswith("TXT_KEY_HZ_LG_THREAD_"):
			return "the " + key[len("TXT_KEY_HZ_LG_THREAD_"):].title()
		return key


class GameTextMgr:
	def getTimeStr(self, t, bSave):
		"""C2C's CvGameTextMgr::setDateStr: years while the increment is whole years, an exact date after"""
		y = yearOf(t)
		if t < 1172:
			if y < 0:
				return "%d BC" % -y
			return "%d AD" % y
		days = snailDays(t)
		doy = int(days - int(days / 365.25) * 365.25)
		s = "%d BC" % -y
		if y >= 0:
			s = "%d AD" % y
		return "%s %d, %s" % (MONTHS[min(11, doy // 31)], doy % 28 + 1, s)


SCREEN = {}


class Screen:
	"""The exe's screen: widgets by name; adding a name that exists is a test failure."""

	def __init__(self, name, sid):
		self.key = (name, sid)
		st = SCREEN.get(self.key)
		if st is None:
			st = {"widgets": {}, "active": False, "dup": [], "out": [], "moves": [], "calls": 0}
			SCREEN[self.key] = st
		self.st = st

	def _add(self, name, x=0, y=0, w=0, h=0):
		self.st["calls"] += 1
		if name and name in self.st["widgets"]:
			self.st["dup"].append(name)
		if name:
			self.st["widgets"][name] = (x, y, w, h)
		xr = RES[0]
		if x + w > xr + 20 or x < -10:
			self.st["out"].append((name, x, w))

	def setRenderInterfaceOnly(self, b):
		pass

	def addPanel(self, name, a, b, c, d, x, y, w, h, style):
		self._add(name, x, y, w, h)

	def showScreen(self, state, b):
		self.st["active"] = True

	def hideScreen(self):
		was = self.st["active"]
		self.st["active"] = False
		self.st["widgets"] = {}
		if was:
			import CvScreensInterface
			CvScreensInterface.onClose([self.key[1]])

	def isActive(self):
		return self.st["active"]

	def getXResolution(self):
		return RES[0]

	def getYResolution(self):
		return RES[1]

	def setLabel(self, name, parent, text, align, x, y, z, font, wid, d1, d2):
		self._add(name, x, y, 0, 0)
		self.st.setdefault("texts", []).append(text)

	def setText(self, name, parent, text, align, x, y, z, font, wid, d1, d2):
		self._add(name, x, y, 0, 0)
		self.st.setdefault("texts", []).append(text)

	def addMultilineText(self, name, text, x, y, w, h, wid, d1, d2, just):
		self._add(name, x, y, w, h)
		self.st.setdefault("texts", []).append(text)
		if h < 20:
			self.st["out"].append((name, "height", h))

	def addDDSGFC(self, name, path, x, y, w, h, wid, d1, d2):
		self._add(name, x, y, w, h)
		self.st["dds"] = path

	def setImageButton(self, name, path, x, y, w, h, wid, d1, d2):
		self._add(name, x, y, w, h)
		self.st.setdefault("img", {})[name] = path

	def setStyle(self, name, style):
		pass

	def hide(self, name):
		self.st.setdefault("hidden", {})[name] = 1

	def show(self, name):
		self.st.setdefault("hidden", {})[name] = 0

	def moveItem(self, name, x, y, z):
		self.st["moves"].append((name, x, y))

	def addTableControlGFC(self, name, cols, x, y, w, h, header, sort, iw, ih, style):
		self._add(name, x, y, w, h)
		self.st["rows"] = 0

	def setTableColumnHeader(self, name, col, text, w):
		pass

	def appendTableRow(self, name):
		self.st["rows"] += 1

	def setTableText(self, name, col, row, text, icon, wid, d1, d2, just):
		self.st.setdefault("texts", []).append(text)

	def deleteWidget(self, name):
		if name in self.st["widgets"]:
			del self.st["widgets"][name]


ART = {}				# interface art defines that exist (the JK button's define in case T7b)


class ArtInfo:
	def __init__(self, path):
		self.path = path

	def getPath(self):
		return self.path


class ArtFileMgr:
	def getInterfaceArtInfo(self, name):
		if name in ART:
			return ArtInfo(ART[name])
		return None			# exe behaviour for a missing define UNVERIFIED: None or an empty path are both handled


ext.CyGlobalContext = GlobalContext
ext.CyGame = Game
ext.CyTranslator = Translator
ext.CyGameTextMgr = GameTextMgr
ext.CyGInterfaceScreen = Screen
ext.CyArtFileMgr = ArtFileMgr


def isWorldWonder(b):
	return W.buildings[b].getMaxGlobalInstances() != -1


def isNationalWonder(b):
	return W.buildings[b].getMaxPlayerInstances() != -1


ext.isWorldWonder = isWorldWonder
ext.isNationalWonder = isNationalWonder
sys.modules["CvPythonExtensions"] = ext
RES = [1600, 900]
sr = ModuleType("ScreenResolution")
sr.x = 1600
sr.y = 900
sr.iFontScale = 1
sr.aFontList = ["<font=4b>", "<font=4>", "<font=3b>", "<font=3>", "<font=2b>", "<font=2>", "<font=1b>", "<font=1>"]
sys.modules["ScreenResolution"] = sr
csi = ModuleType("CvScreensInterface")
csi.screenMap = {}


def _onClose(argsList):
	s = csi.screenMap.get(argsList[0])
	if s is not None and hasattr(s, "onClose"):
		s.onClose()


csi.onClose = _onClose
IDATA = [[False, False, False]]
idm = ModuleType("InputData")


class _ID:
	def getModifierKeys(self):
		return IDATA[0]


idm.instance = _ID()
sys.modules["InputData"] = idm
sys.modules["CvScreensInterface"] = csi
ERRLOG = []


class Err:
	def write(self, s):
		ERRLOG.append(s)

	def flush(self):
		pass


realErr = sys.stderr
realOut = sys.stdout


class Out:
	def write(self, s):
		LOG.append(s.rstrip("\n"))

	def flush(self):
		pass


sys.stderr = Err()
sys.stdout = Out()
tb = ModuleType("traceback")


def _pe():
	t, v = sys.exc_info()[:2]
	ERRLOG.append("TRACE %s: %s" % (getattr(t, "__name__", t), v))


tb.print_exc = _pe
sys.modules["traceback"] = tb

# ------------------------------------------------------------------------------------------------ the modules
def loadMod(name, path):
	"""The mod's own module from its file; under Python 3 its Python 2 print statements become 'pass' (BugData has
	one, in a destructor warning) - nothing else is changed."""
	f = open(path, 'rb')
	try:
		src = f.read().decode('latin-1')
	finally:
		f.close()
	if PY3:
		lines = []
		for line in src.replace('\r\n', '\n').split('\n'):
			s = line.lstrip()
			if s.startswith('print ') or s == 'print':
				line = line[:len(line) - len(s)] + 'pass'
			lines.append(line.replace('.itervalues()', '.values()'))
		src = '\n'.join(lines)
	m = ModuleType(name)
	m.__file__ = path
	sys.modules[name] = m
	eval(compile(src.replace('\r\n', '\n'), path, 'exec'), m.__dict__)	# eval runs an 'exec' code object (2.4 and 3)
	return m


BugData = loadMod('BugData', MOD + '/Assets/Python/BUG/BugData.py')
SdToolKit = loadMod('SdToolKit', MOD + '/Assets/Python/Contrib/SdToolKit.py')
loadMod('HzGrandeurData', MOD + '/Assets/Python/Contrib/HzGrandeurData.py')		# round 11's live table
loadMod('HzCrescendoData', MOD + '/Assets/Python/Contrib/HzCrescendoData.py')	# round 8's live table
HD = loadMod('HzHistoryData', JK + '/Assets/Python/Contrib/HzHistoryData.py')
TX = loadMod('HzHistoryText', JK + '/Assets/Python/Contrib/HzHistoryText.py')
setupWorld(False)
H = loadMod('HzHistory', JK + '/Assets/Python/Contrib/HzHistory.py')


def freshGame(scale=False, script=""):
	setupWorld(scale)
	W.scriptData = script
	try:
		BugData.initGameData().load()		# BUG's own OnLoad handler; it fails on garbage (BUG logs it, not us)
	except:
		pass
	H.resetCaches()
	del ERRLOG[:]
	del H._errors[:]


def bookOf():
	return H.bookText(0)


def textChecks(name, txt):
	check(name + " no percent sign", txt.find("%") < 0, "")
	check(name + " no colour / font tags", txt.find("<color") < 0 and txt.find("[COLOR") < 0 and txt.find("<font") < 0, "")
	check(name + " never the player's handle", txt.find(HANDLE) < 0, "handle %r" % HANDLE[:2])
	bad = [ch for ch in txt if ord(ch) > 126 or (ord(ch) < 32 and ch != "\n")]
	check(name + " ASCII only", not bad, repr(bad[:5]))

# ------------------------------------------------------------------------------------------------ 1. the player's game
freshGame(False)
CALLS[0] = 0
t0 = clock()
book, ledger = H.build(0)
dt = (clock() - t0) * 1000.0
calls1 = CALLS[0]
txt = bookOf()
check("T1 fixture builds without a logged error", not ERRLOG, "".join(ERRLOG)[:300])
check("T1 prologue + chapters", len(book["pages"]) >= 2, "%d pages" % len(book["pages"]))
textChecks("T1", txt)
check("T1 the first city is named", txt.find("Washington D.C.") >= 0, "")
check("T1 own world wonders from the ledger with their cities", txt.find("Cleopatra's Needle in Washington D.C.") >= 0, "")
body1 = "\n".join([p[2] for p in book["pages"]])
nums1 = "\n".join([p[4] for p in book["pages"]])
check("D10 (1) culture buildings are no wonders: one sentence of their own", body1.find("Culture (") < 0 and
	body1.find("C.Ad.") < 0 and body1.find("took in the ways of the") >= 0 or body1.find("became part of the realm") >= 0, "")
check("D10 (2) the Palace is not news", body1.find("Palace") < 0, "")
check("D10 (3) articles: the Cradle of Humankind, the Fertility Festival; none before Cleopatra's Needle / Sibudu Cave",
	body1.find("the Cradle of Humankind") >= 0 and body1.find("the Fertility Festival") >= 0 and
	body1.find("the Cleopatra's") < 0 and body1.find("the Sibudu") < 0 and body1.find("the Venus") < 0, "")
check("D10 (4) the buildings once per chapter, in the numbers", body1.find("buildings were raised") < 0 and
	nums1.count("buildings were raised") == len(book["pages"]) - 1, "")
PARA = chr(10) + chr(10)
paras2 = [x for x in book["pages"][2][2].split(PARA) if x.find("first of all peoples") >= 0]
check("D10 (5) a paragraph leads with its weightiest event (first city, first discovery)",
	book["pages"][1][2].find("Washington D.C.") < book["pages"][1][2].find(".") and paras2 and
	paras2[0].find("first of all peoples") < paras2[0].find(". "), "")
view = H.ledgerView(ledger)
viewAll = H.ledgerView(ledger, True)
sums = [r for r in view if r[5]]
check("D10 Ledger: one summary line per section, only what has begun below it, every row on demand",
	len(sums) == len(dict([(r[0], 1) for r in ledger])) and len(view) < len(viewAll) and
	len([r for r in viewAll if not r[5]]) == len(ledger) and txt.find(" capstones, none built yet") >= 0, "")
check("T1 civics of the replay", txt.find("Native Language (Language)") >= 0, "")
check("T1 great people of the replay", txt.find("Francesco Rastrelli") >= 0, "")
check("T1 religions founded in our cities", txt.find("Mesopotamism") >= 0, "")
check("T1 the world beyond the borders", txt.find("Beyond the borders") >= 0, "")
check("T1 a painting or button highlight", txt.find("[painting:") >= 0 or txt.find("[button:") >= 0, "")
check("T1 game dates as the game writes them", txt.find(" BC") >= 0, "")
check("T1 no event history claimed without the binding", txt.find(TX.PROLOGUE_NO_EVENTS[:40]) >= 0, "")
check("T1 ledger rows for the pack's systems", len(ledger) > 50, "%d rows" % len(ledger))
check("T1 replay lines read", H.lastTimes.get("replay_lines", 0) > 250, str(H.lastTimes.get("replay_lines")))
f = open(JK + '/_work/book_sample.txt', 'wb')
try:
	f.write(H._ascii(txt).replace("\n", "\r\n").encode("ascii"))
finally:
	f.close()
say("T1 fixture game (turn 1485, %d cities of player 0, %d replay lines): build %.0f ms here, %d fake engine calls, "
	"book %d characters, %d pages, %d ledger rows; times %s" % (len(W.players[0].cityList), len(W.replay), dt, calls1,
	len(txt), len(book["pages"]), len(ledger), H.lastTimes))
t0 = clock()
H.build(0)
check("T1 second opening in the same turn comes from the cache", (clock() - t0) * 1000.0 < 5, "")
H.resetCaches()
book2, ledger2 = H.build(0)
check("T1 deterministic: the same game reads the same", H.bookText(0) == txt, "")
sizes = [len(p[2]) for p in book["pages"]]
say("T1 page body sizes: %s" % sizes)
check("T1 no page body above 40 KB", max(sizes) < 40000, str(max(sizes)))

# ------------------------------------------------------------------------------------------------ 2. scale: 35 cities, 1,500 turns, 1,200 lines, binding, records
freshGame(True)
old0 = W.players[0]
W.players[0] = PlayerB(0)
for c in old0.cityList:
	c.getBuildingLedger = ledgerCall(c)		# rebuilt15: CyCity.getBuildingLedger()
W.players[0].cityList = old0.cityList		# setupWorld(True) gave player 0 all 35 cities
W.players[0].era = 2
allEv = {}
k = 0
for ty in sorted(HD.EVENTS.keys()):
	if k % 12 == 0:
		allEv[W.evIdx[ty]] = (k * 7) % 1500
	k += 1
W.players[0].allEvents = allEv
import HzGrandeurData
import HzCrescendoData
capT = HzGrandeurData.CAPSTONES[0][0]
c0 = W.players[0].cityList[0]
c0.ledger[W.bIdx[capT]] = yearOf(1420)
c0.ledger[W.bIdx[HD.RACES[0]]] = yearOf(1300)
c0.ledger[W.bIdx[HD.LEGACY[0]]] = yearOf(900)
st = HzCrescendoData.DESTINIES[0][2][0][1]
c0.ledger[W.bIdx[st]] = yearOf(1450)
SdToolKit.sdSetGlobal("Horizons", "grandeur", {"p": {0: {"civ": "CIVILIZATION_0", "ages": {capT: 1421}}}})
SdToolKit.sdSetGlobal("Horizons", "crescendo", {0: {"civ": "CIVILIZATION_0", "g": {st: 1450}, "f": {1: [1460, 1470], 2: [1490, -1]}}})
tbl = H._table()
pr = H._part(tbl, 0, True)
pr["from"] = 900
for i in range(3000):
	pr["ev"].append((900 + i // 5, H.K_TECH, H._intern(pr, W.techs[i % len(W.techs)].getType()), int(i % 97 == 0), 0))
pr["ev"].append((1100, H.K_ERA, 1, 0, 0))
pr["ev"].append((1350, H.K_ERA, 2, 0, 0))
pr["ev"].append((1460, H.K_LOST, H._intern(pr, "Old Harbour"), 17, 1))
pr["ev"].append((1470, H.K_WORK, H._intern(pr, "IMPROVEMENT_HZ_CHANNEL"), 3, 4))
tbl["p"] = tbl["p"]
del ERRLOG[:]
CALLS[0] = 0
t0 = clock()
book, ledger = H.build(0)
dt = (clock() - t0) * 1000.0
txt2 = bookOf()
check("T2 scale case builds without a logged error", not ERRLOG, "".join(ERRLOG)[:300])
textChecks("T2", txt2)
check("T2 three chapters from the record's eras", len(book["pages"]) >= 4, "%d pages" % len(book["pages"]))
check("T2 events from the binding", H.lastTimes.get("events_source") == "binding" and txt2.find("the realm chose") >= 0, "")
check("T2 Age of Glory told", txt2.find("Age of Glory") >= 0, "")
check("T2 destiny station told", txt2.find("On the road of the Voyage destiny") >= 0, "")
check("T2 Great Filter told", txt2.find("Filter 1") >= 0, "")
check("T2 acquired cities told", txt2.find("came into the realm") >= 0 or txt2.find("first founded by other") >= 0, "")
check("T2 wonders built by others before a city came are not told as the realm's", txt2.find("Cuevas de la Arana in") < 0, "")
check("T2 lost city from the record", txt2.find("Old Harbour") >= 0, "")
check("T2 technologies from the record, first ones marked", txt2.find("before any other people") >= 0, "")
check("T2 ledger: race won, capstone Age", txt2.find(TX.ST_WON) >= 0 and txt2.find(TX.ST_AGE) >= 0, "")
check("T2 buildings read through CyCity.getBuildingLedger (rebuilt15)", H.lastTimes.get("ledger_binding") == 1, "")
pick = BugData.getGameData()
BugData.save()
size = len(W.scriptData)
say("T2 scale case (turn 1500, %d cities, %d replay lines, %d record entries, binding): build %.0f ms here, %d fake "
	"engine calls, book %d characters; script data after save %d bytes; times %s" % (len(W.players[0].cityList),
	len(W.replay), len(pr["ev"]), dt, CALLS[0], len(txt2), size, H.lastTimes))
check("T2 script data under 0.5 MB with 3,000 entries", size < 500000, str(size))

# ------------------------------------------------------------------------------------------------ 3. an empty new game
freshGame(False)
W.turn = 0
W.replay = []
for p in W.players.values():
	p.cityList = []
W.players[0].era = 0
H.onGameStart([])
book, ledger = H.build(0)
txt3 = bookOf()
check("T3 new game: no error", not ERRLOG, "".join(ERRLOG)[:300])
check("T3 new game: one page that says nothing has happened", len(book["pages"]) == 2 and txt3.find("begins now") >= 0,
	"%d pages" % len(book["pages"]))
check("T3 new game: ledger still lists the systems", len(ledger) > 50, "%d" % len(ledger))
check("T3 new game: record started at turn 0", H._part(H._table(), 0, False)["from"] == 0, "")
textChecks("T3", txt3)

# ------------------------------------------------------------------------------------------------ 4. hooks, the record, save and load, no binding
freshGame(False)
W.turn = 1486
H.onBeginPlayerTurn([1486, 0])				# first look: the era is noted, no entry
W.players[0].era += 1
H.onBeginPlayerTurn([1487, 0])				# an era change
w = W.bIdx["BUILDING_CLEOPATRAS_NEEDLE"]
c0 = W.players[0].cityList[0]
H.onBuildingBuilt([c0, w])
H.onBuildingBuilt([c0, W.bIdx["BUILDING_CIVIC_MILITIA"]])		# ordinary: not noted
H.onTechAcquired([W.techIdx["TECH_WRITING"], 0, 0, True])
H.onTechAcquired([W.techIdx["TECH_WRITING"], 1, 1, True])		# an AI: early exit
newCity = City(99999, 0, 10, 10, "TXT_KEY_CITY_NAME_TESTVILLE", 1486, 1486, 0, {})
H.onCityBuilt([newCity, None])
H.onCityAcquired([17, 0, City(77, 0, 1, 1, "TXT_KEY_CITY_NAME_HIPPO", 1463, 1486, 17, {}), True, False, False])
H.onCityAcquired([0, 17, City(78, 17, 1, 1, "TXT_KEY_CITY_NAME_BOSTON", 898, 1486, 0, {}), True, False, False])
H.onCityRazed([City(79, 0, 1, 1, "TXT_KEY_CITY_NAME_HONOLULU", 2, 1486, 7, {}), 0])
H.onEndGoldenAge([0])
H.onEndGoldenAge([5])
evs = [W.evIdx[ty] for ty in sorted(HD.EVENTS.keys())[:2]]
W.players[0].events[evs[0]] = 1486
W.players[0].events[evs[1]] = 1485
H.onBeginPlayerTurn([1488, 0])
H.onBeginPlayerTurn([1488, 0])				# the same events again: not noted twice
pr = H._part(H._table(), 0, False)
kinds = [e[1] for e in pr["ev"]]
check("T4 hooks: no error", not ERRLOG, "".join(ERRLOG)[:300])
check("T4 hooks noted era, wonder, tech, city, acquired, lost, razed, golden end, 2 events",
	kinds.count(H.K_ERA) == 1 and kinds.count(H.K_WONDER) == 1 and kinds.count(H.K_TECH) == 1 and
	kinds.count(H.K_FOUND) == 1 and kinds.count(H.K_ACQUIRED) == 1 and kinds.count(H.K_LOST) == 1 and
	kinds.count(H.K_RAZED) == 1 and kinds.count(H.K_GOLDEN_END) == 1 and kinds.count(H.K_EVENT) == 2, str(kinds))
BugData.save()
saved = W.scriptData
BugData.initGameData().load()				# a reload of the save
H.onLoad([])
pr2 = H._part(H._table(), 0, False)
check("T4 the record survives save and load (BugData, protocol 0 pickles)", pr2 is not None and pr2["ev"] == pr["ev"], "")
book, ledger = H.build(0)
txt4 = bookOf()
check("T4 the book tells the noted events", txt4.find("Testville") >= 0 and txt4.find("Hippo") >= 0 and
	txt4.find("the realm chose") >= 0 and txt4.find("The realm lost Boston") >= 0 and txt4.find("Honolulu") >= 0, "")
textChecks("T4", txt4)
# the cap
for i in range(25000):
	H._add(0, H.K_TECH, 0, 0, 0, 1488)
pr = H._part(H._table(), 0, False)
check("T4 the record is capped", len(pr["ev"]) <= H.RECORD_CAP and [e for e in pr["ev"] if e[1] == H.K_WONDER],
	"%d entries" % len(pr["ev"]))

# ------------------------------------------------------------------------------------------------ 5. corrupt and missing data
# a) the whole script data is garbage (BugData itself cannot read it)
freshGame(False, "this is not a pickle")
ok = True
try:
	book, ledger = H.build(0)
	H.onTechAcquired([0, 0, 0, True])
	H.onBeginPlayerTurn([1486, 0])
except:
	ok = False
check("T5a unreadable script data: the screen still builds, hooks do not raise", ok and len(book["pages"]) >= 2, "")
# b) our child table is a corrupt pickle
freshGame(False)
BugData.getGameData()["HzHistory"] = "(dp0\nS'broken"
H.resetCaches()
del ERRLOG[:]
ok = True
try:
	H.onTechAcquired([0, 0, 0, True])
	book, ledger = H.build(0)
except:
	ok = False
pr = H._part(H._table(), 0, False)
check("T5b corrupt record pickle: replaced by a new record, logged once", ok and pr is not None and len(pr["ev"]) == 1
	and len([e for e in ERRLOG if e.find("record unreadable") >= 0]) == 1, "".join(ERRLOG)[:200])
# c) wrong shapes inside
freshGame(False)
tbl = H._table()
tbl["p"] = {0: {"civ": "CIVILIZATION_0", "from": "x", "era": None, "ev": [(1, 2), "junk", (5, H.K_TECH, 999, 0, 0),
	(6, H.K_ERA, "a", 0, 0)], "types": [], "evseen": None}}
SdToolKit.sdSetGlobal("Horizons", "grandeur", {"p": "junk"})
SdToolKit.sdSetGlobal("Horizons", "crescendo", {0: {"g": {"BUILDING_NOT_THERE": 5}, "f": {1: "x"}}})
ok = True
try:
	book, ledger = H.build(0)
	H.onBeginPlayerTurn([1486, 0])
	txt5 = bookOf()
except:
	ok = False
check("T5c malformed record and pack records: skipped, no exception", ok, "")
tbl["p"] = ["not", "a", "dict"]
H.resetCaches()
ok = True
try:
	H.onTechAcquired([0, 0, 0, True])
	book, ledger = H.build(0)
except:
	ok = False
check("T5c a record whose player table is not a dict is started afresh", ok and isinstance(H._table()["p"], dict), "")
# d) the generated table is missing
freshGame(False)
saveHD = sys.modules["HzHistoryData"]
sys.modules["HzHistoryData"] = None
H.resetCaches()
ok = True
try:
	book, ledger = H.build(0)
	txt5d = bookOf()
except:
	ok = False
sys.modules["HzHistoryData"] = saveHD
check("T5d without HzHistoryData: book and a shorter ledger", ok and len(book["pages"]) >= 2, "")
# e) an engine call that raises in the middle of the replay
freshGame(False)
W.replay[100] = (W.replay[100][0], 0, 0, -1, -1, 0, None)
ok = True
try:
	book, ledger = H.build(0)
except:
	ok = False
check("T5e a replay line that cannot be read is skipped", ok and len(book["pages"]) >= 2, "")

# ------------------------------------------------------------------------------------------------ 6. the screen at three widths
for xr, yr in ((1366, 768), (1600, 900), (1920, 1080)):
	freshGame(False)
	RES[0] = xr
	RES[1] = yr
	sr.x = xr
	sr.y = yr
	sr.iFontScale = {1366: 0, 1600: 1, 1920: 2}[xr]
	SCREEN.clear()
	csi.screenMap.clear()
	ok = H.show()
	s = H.screen()
	stt = SCREEN[(H.SCREEN_NAME, H.SCREEN_ID)]
	n = len(s.book["pages"])
	for k in range(n):
		s.showPage(k)
	s.showLedger()
	rows = stt.get("rows", 0)
	s.showPage(0)
	# clicks as the exe sends them: names with the trailing number split off, and whole
	class Inp:
		def __init__(self, name, iid):
			self.name = name
			self.iid = iid

		def getNotifyCode(self):
			return 0

		def getFunctionName(self):
			return self.name

		def getID(self):
			return self.iid

	class Key:
		"""a key event as ScreenInput gives it: notify code 16 down / 17 up, iData the key, the modifier flags"""
		def __init__(self, code, key, alt=False, ctrl=False, iid=0):
			self.code = code
			self.key = key
			self.alt = alt
			self.ctrl = ctrl
			self.iid = iid

		def getNotifyCode(self):
			return self.code

		def getData(self):
			return self.key

		def getFunctionName(self):
			return ""

		def getID(self):
			return self.iid

		def isAltKeyDown(self):
			return self.alt

		def isCtrlKeyDown(self):
			return self.ctrl
	r1 = s.handleInput(Inp("HzHistChap", 1))
	p1 = s.page
	r2 = s.handleInput(Inp("HzHistChap2", 0))
	p2 = s.page
	s.handleInput(Inp("HzHistNext", 0))
	s.handleInput(Inp("HzHistPrev", 0))
	s.handleInput(Inp("HzHistTabLedger", 0))
	tab = s.tab
	rows = stt.get("rows", 0)
	s.handleInput(Inp("HzHistAhead", 0))
	rowsAll = stt.get("rows", 0)
	s.handleInput(Inp("HzHistAhead", 0))
	rowsBack = stt.get("rows", 0)
	s.back()
	s.forward()
	s.showPage(1)
	capH = stt["widgets"].get("HzHistCaption", (0, 0, 0, 0))[3]
	picH = stt["widgets"].get("HzHistPicture", (0, 0, 0, 0))[3]
	bodyY = stt["widgets"].get("HzHistBody", (0, 0, 0, 0))[1]
	picY = stt["widgets"].get("HzHistPicture", (0, 0, 0, 0))[1]
	check("T6 %d: the caption box holds two lines of its font and the body starts below it" % xr,
		capH >= 2 * (18 + 3 * sr.iFontScale) + 8 and bodyY >= picY + picH + capH, "caption %d px" % capH)
	# the key sequences the game sent to the open screen, as the bench logged them (r12_pic_hist3d, HIST3IN):
	# (code, key, Alt flag, Ctrl flag, getID(), InputData's Alt / Ctrl)
	KA = ext.InputTypes.KB_LALT
	KC = ext.InputTypes.KB_LCONTROL
	KH = ext.InputTypes.KB_H
	KE = ext.InputTypes.KB_ESCAPE
	OPENING = [(16, KA, 0, 0, 0, 0), (16, KC, 0, 0, 0, 0), (16, KH, 0, 0, 0, 0), (6, KH, 1, 1, 0, 0), (17, KH, 0, 0, 0, 0),
		(6, KC, 1, 0, 0, 0), (17, KC, 0, 0, 0, 0), (6, KA, 0, 0, 0, 0), (17, KA, 0, 0, 0, 0)]
	SECOND = [(6, KA, 1, 0, 1, 1), (6, KC, 1, 1, 1, 1), (6, KH, 1, 1, 1, 1), (6, KH, 1, 1, 0, 0), (17, KH, 0, 0, 0, 0),
		(6, KC, 1, 0, 0, 0), (17, KC, 0, 0, 0, 0), (6, KA, 0, 0, 0, 0), (17, KA, 0, 0, 0, 0)]
	ESC = [(6, KE, 0, 0, 1, 0), (6, KE, 0, 0, 0, 0)]
	PLAIN_H = [(6, KH, 0, 0, 1, 0), (6, KH, 0, 0, 0, 0), (17, KH, 0, 0, 0, 0)]

	def feed(seq):
		"""send a logged sequence; an event after the screen closed goes to the main interface, not to us"""
		for code, key, alt, ctrl, iid, mods in seq:
			if not stt["active"]:
				break
			IDATA[0] = [bool(mods), bool(mods), False]
			s.handleInput(Key(code, key, bool(alt), bool(ctrl), iid))
		IDATA[0] = [False, False, False]
		return stt["active"]
	ks = []
	ks.append(feed(OPENING))		# the press that opened it: stays open
	ks.append(feed(PLAIN_H))		# a plain H: stays open
	ks.append(feed(SECOND))			# a second Alt+Ctrl+H: closes
	H.show()
	ks.append(feed(ESC))			# Esc: closes
	H.show()
	ks.append(feed([(6, KH, 0, 0, 1, 1)]))	# flags missing, InputData says Alt+Ctrl: closes
	check("T6 %d: logged key sequences: the opening press and a plain H keep it open, a second Alt+Ctrl+H and Esc close it" % xr,
		ks == [True, True, False, False, False], str(ks))
	H.show()
	s.showPage(0)
	check("T6 %d: opens, every page and the ledger draw, no duplicate widget, nothing outside the screen" % xr,
		ok and csi.screenMap.get(H.SCREEN_ID) is s and not stt["dup"] and not stt["out"] and not ERRLOG,
		"dup %s out %s err %s" % (stt["dup"][:3], stt["out"][:3], "".join(ERRLOG)[:200]))
	check("T6 %d: clicks (split and whole names) change the page; the ledger tab" % xr,
		r1 == 1 and p1 == 1 and r2 == 1 and p2 == min(2, n - 1) and tab == 1 and rows > 5, "")
	check("T6 %d: the Ledger toggle shows what lies ahead and back" % xr, rowsAll > rows and rowsBack == rows,
		"%d / %d / %d" % (rows, rowsAll, rowsBack))
	H.onHotKey([])
	check("T6 %d: the hot key closes an open screen, onClose arrives" % xr, not stt["active"] and s.dyn == [], "")
	H.onHotKey([])
	check("T6 %d: the hot key opens it again" % xr, stt["active"], "")
	H.hide()
	texts = "\n".join([t for t in stt.get("texts", []) if t])
	check("T6 %d: no percent sign in any widget text" % xr, texts.find("%") < 0, "")
	say("T6 %d x %d: %d pages, %d ledger rows (%d with what lies ahead), %d widget calls" % (xr, yr, n, rows, rowsAll,
		stt["calls"]))

# ------------------------------------------------------------------------------------------------ 6b. patch 15.1 F1: the title
# against the leftmost tab (round 15 decision 24; picture V3: "A History of Rome" ran into "Voyages" at 1024 x 768). The
# font lists are ScreenResolution.calibrate's (Assets\Python\DataStorage\ScreenResolution.py 53-68).
FONTS151 = {0: ["<font=2b>", "<font=2>", "<font=1b>", "<font=1>", "<font=0b>", "<font=0>", "<font=0>", "<font=0>"],
	1: ["<font=3b>", "<font=3>", "<font=2b>", "<font=2>", "<font=1b>", "<font=1>", "<font=0b>", "<font=0b>"],
	2: ["<font=4b>", "<font=4>", "<font=3b>", "<font=3>", "<font=2b>", "<font=2>", "<font=1b>", "<font=1>"]}
TABS151 = (["Ledger", "Book"], ["Ledger", "Book", "World"], ["Ledger", "Book", "World", "Voyages"])
NAMES151 = ("Rome", "the Holy Roman Empire", "the United Federation of the Free Planets of the Long Voyages Beyond the Sun")
bad151 = []
seen151 = {}
for xr, fsT in ((1024, 0), (1366, 0), (1920, 2)):
	f = FONTS151[fsT]
	for labels in TABS151:
		# the leftmost tab's left edge by the layout's own rule (12 px per character), independent of the estimate
		xs = xr - 16 - 9 * len("Exit") - 40
		left = xs
		for lab in labels:
			left = min(left, xs - 12 * len(lab))
			xs = xs - 12 * len(lab) - 40
		left = min(left, H._tabsLeft(xr, f, labels, "Exit"))
		for nm in NAMES151:
			title = "A History of " + nm
			x, iJ, text = H._titlePlace(xr, f, title, labels, "Exit")
			w = H._titleW(text, f[0])
			if iJ == 1 << 2:
				right = x + w / 2
				lft = x - w / 2
			else:
				right = x + w
				lft = x
			mode = {4: "centred", 1: "left"}[iJ]
			if text != title:
				mode = "cut"
			seen151[(xr, len(labels), nm[:8])] = mode
			if right > left - 16 or lft < 0 or (text != title and not text.endswith("...")):
				bad151.append((xr, len(labels), nm[:12], mode, int(right), left))
check("T15.1 F1 the title ends 16 px before the leftmost tab (by the layout's 12 px per character and by the width "
	"estimate) at 1024 / 1366 / 1920 px with 2, 3 and 4 tabs and three name lengths (27 cases)", not bad151 and
	len(seen151) == 27, bad151)
check("T15.1 F1 placement: V3's case (1024, 4 tabs, Rome) left-aligned and whole; 1920 with 4 tabs centred; the longest "
	"name cut with '...' at 1024: %r" % ((seen151[(1024, 4, "Rome")], seen151[(1920, 4, "Rome")],
	seen151[(1024, 4, "the Unit")]),), seen151[(1024, 4, "Rome")] == "left" and seen151[(1920, 4, "Rome")] == "centred" and
	seen151[(1024, 4, "the Unit")] == "cut", seen151)
freshGame(False)
RES[0] = 1024
RES[1] = 768
sr.x = 1024
sr.y = 768
sr.iFontScale = 0
oldFonts = sr.aFontList
sr.aFontList = FONTS151[0]
H.EXTRA_TABS = [(2, "HzHistTabWorld", "World", None, None), (3, "HzHistTabVoyages", "Voyages", None, None)]
SCREEN.clear()
csi.screenMap.clear()
H.show()
s = H.screen()
stt = SCREEN[(H.SCREEN_NAME, H.SCREEN_ID)]
s.showLedger()
s.showPage(0)
wT = stt["widgets"].get("HzHistTitle")
xT, jT, tT = H._titlePlace(1024, FONTS151[0], s.book["title"], ["Ledger", "Book", "World", "Voyages"], "Exit")
check("T15.1 F1 in the screen at 1024 x 768 with four tabs: the title widget at x %r (expected %r, '%s'), drawn again on "
	"each tab change without a duplicate widget" % (wT and wT[0], xT, tT), wT is not None and wT[0] == xT and
	not stt["dup"], (wT, stt["dup"]))
H.hide()
del H.EXTRA_TABS
sr.aFontList = oldFonts

# ------------------------------------------------------------------------------------------------ 7. the main-interface button
SCREEN.clear()
del ERRLOG[:]
mi = Screen("MainInterface", 1)
H.createButton(mi, 400, 2, 28, 34)
IV = ext.InterfaceVisibility
H.mainButton(mi, IV.INTERFACE_SHOW, False, False)
shown1 = mi.st["hidden"].get(H.BUTTON)
H.mainButton(mi, IV.INTERFACE_SHOW, True, False)
shown2 = mi.st["hidden"].get(H.BUTTON)
H.mainButton(mi, IV.INTERFACE_HIDE_ALL, False, False)
shown3 = mi.st["hidden"].get(H.BUTTON)
H.mainButton(mi, IV.INTERFACE_SHOW, False, True)
W.mapsInitialized = 2
H.mainButton(mi, IV.INTERFACE_SHOW, False, False)
check("T7 button: created hidden, shown on the map, hidden in the city screen and with the interface hidden",
	shown1 == 0 and shown2 == 1 and shown3 == 1 and not ERRLOG, "")
check("T7 button: moved beside the last visible button (none / debug / parallel maps)",
	[m[1] for m in mi.st["moves"]] == [400 + 34 - 68, 400 + 34, 400 + 34 - 34], str(mi.st["moves"]))


class MI:
	def __init__(self):
		self.tips = []

	def updateTooltip(self, screen, text):
		self.tips.append(text)


m = MI()
H.hover(m, mi)
check("T7 hover names the screen and the hot key", m.tips and m.tips[0].find("History") >= 0 and
	m.tips[0].find("(Alt+Ctrl+H)") >= 0, "")
artFallback = mi.st["img"].get(H.BUTTON)
ART["INTERFACE_HZ_HISTORY_BUTTON"] = "Art/Interface/Buttons/Horizons/hz_history_button.dds"
mi2 = Screen("MainInterface2", 2)
H.createButton(mi2, 400, 2, 28, 34)
check("T7 button art: its own icon through INTERFACE_HZ_HISTORY_BUTTON, the Writing button without the define",
	mi2.st["img"].get(H.BUTTON) == "Art/Interface/Buttons/Horizons/hz_history_button.dds" and
	artFallback == ",Art/Interface/Buttons/TechTree.dds,1,1", "%s / %s" % (artFallback, mi2.st["img"].get(H.BUTTON)))
H.click()
check("T7 click opens the screen", SCREEN.get((H.SCREEN_NAME, H.SCREEN_ID), {}).get("active"), "")
H.hide()

# ------------------------------------------------------------------------------------------------ 8. BUG registration


class EM:
	def __init__(self):
		self.ev = {}
		self.keys = {}

	def addEventHandler(self, name, fn):
		self.ev[name] = fn

	def addShortcutHandler(self, keys, fn):
		self.keys[keys] = fn


em = EM()
H.HzHistory(em)
check("T8 BUG: nine event handlers and the shortcut Alt Ctrl H", len(em.ev) == 9 and "Alt Ctrl H" in em.keys, str(sorted(em.ev.keys())))

# ------------------------------------------------------------------------------------------------ report
sys.stderr = realErr
sys.stdout = realOut
nFail = len([r for r in RESULTS if not r[1]])
out = ["python %s" % sys.version.split()[0]]
out += LOG
for name, ok, detail in RESULTS:
	s = "PASS"
	if not ok:
		s = "FAIL"
	line = "%s  %s" % (s, name)
	if detail and not ok:
		line += "  [%s]" % detail
	out.append(line)
out.append("%d checks, %d failed" % (len(RESULTS), nFail))
f = open(HZ_OUT, "w")
f.write("\n".join([H._ascii(x) for x in out]) + "\n")
f.close()
