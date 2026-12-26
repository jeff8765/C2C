# Tests of batch LO (round 15): HzVoyagesScreen.py (the Voyages tab) against a STRICT fake engine and a fake screen,
# reading the REAL staged ledger module of batch LV (HzVoyages.py + HzVoyagesData.py) and the REAL generated GameText
# files of LV and LO. Runs inside the game's own interpreter (python24.dll, Python 2.4.1), the game NOT started:
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <LO>\_work\py_check\run_py24.ps1
#       -Script <LO>\_work\py_check\test_lo.py -Dir <LO> -Out <LO>\_work\py_check\out_py24.txt
# The fakes have ONLY the methods the modules may call, with the engine's argument counts (a wrong call raises). The
# fake screen keeps every widget, checks names (unique, registered through scr.add so the page's clear() removes them),
# coordinates inside the screen, and the estimated width of every table cell against its column.
import sys

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]

LO = HZ_DIR
LV = LO + '/../LV'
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

# ------------------------------------------------------------------ texts (real generated files)
TEXTS = {}


def readTexts(path):
	data = read(path)
	for part in data.split('<TEXT>')[1:]:
		tag = part.split('<Tag>')[1].split('</Tag>')[0]
		eng = part.split('<English>')[1].split('</English>')[0]
		eng = eng.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
		TEXTS[tag] = unicode(eng)		# all texts are ASCII (python24 here has no codec registry)

readTexts(LO + '/XML/GameText/Modules/Horizons/Horizons_LO_CIV4GameText.xml')
readTexts(LV + '/XML/GameText/Modules/Horizons/Horizons_LV_CIV4GameText.xml')
MISSING = []


class Translator:
	def getText(self, key, args):
		CALLS[0] = CALLS[0] + 1
		if not isinstance(args, tuple):
			raise TypeError("getText needs a tuple")
		if key not in TEXTS:
			MISSING.append(key)
			return unicode(key)
		s = TEXTS[key]
		for i in range(len(args), 0, -1):
			v = args[i - 1]
			if isinstance(v, int):
				s = s.replace(u"%%d%d" % i, unicode(v))
			s = s.replace(u"%%s%d" % i, unicode(v))
		if u"%s" in s or u"%d" in s:
			MISSING.append("args " + key)
		return s

# ------------------------------------------------------------------ the fake world


class Enum:
	pass

ext = ModuleType("CvPythonExtensions")
sys.modules["CvPythonExtensions"] = ext
D = load("HzVoyagesData", LV + '/Python/Contrib/HzVoyagesData.py')


class Info:
	def __init__(self, sType, desc=None):
		self.t = sType
		self.d = desc or sType

	def getType(self):
		return self.t

	def getDescription(self):
		return self.d

	def getButton(self):
		return "btn"


class CivInfo:
	def __init__(self, sType):
		self.t = sType

	def getType(self):
		return self.t

	def getAdjective(self):
		return u"Adj_" + self.t


class SpeedInfo:
	def getSpeedPercent(self):
		return 100


class Col:
	def __init__(self, r, g, b):
		self.r = r
		self.g = g
		self.b = b
		self.a = 1.0


class ColorInfo:
	def __init__(self, c):
		self.c = c

	def getColor(self):
		return self.c


class PlayerColorInfo:
	def __init__(self, i):
		self.i = i

	def getColorTypePrimary(self):
		return 100 + self.i

counted(ColorInfo)
counted(PlayerColorInfo)

BUILDINGS = []
for row in D.SHIPS:
	BUILDINGS.append(Info(row[4]))
	for n in range(1, 5):
		BUILDINGS.append(Info(D.MARKER_PATTERN % (row[0], n), u"%s %s" % (row[1], ("Landfall", "Foothold Station",
			"Settlement Relay", "Daughter World Archive")[n - 1])))
UNITS = [Info(row[3]) for row in D.SHIPS]
TECHS = [Info(row[5]) for row in D.SHIPS]
COLORS = {"COLOR_WHITE": 0, "COLOR_GREY": 1, "COLOR_DARK_GREY": 2, "COLOR_YELLOW": 3, "COLOR_RED": 4,
	"COLOR_HIGHLIGHT_TEXT": 5}


class World:
	pass
W = World()
W.atlas = []				# teams that have completed PROJECT_HZ_LV_ATLAS (section P)
W.project = 77				# the project's index; -1 = the project is not in the XML


class Player:
	def __init__(self, i):
		self.i = i

	def getTeam(self):
		return W.team[self.i]

	def getCivilizationAdjective(self, iForm):
		return u"Adj_" + W.civ[self.i]

	def getPlayerColor(self):
		return self.i

	def isAlive(self):
		return self.i != 3


class Team:
	def __init__(self, i):
		self.i = i

	def isHasMet(self, t):
		return t == self.i or (self.i, t) in W.met or (t, self.i) in W.met

	def getProjectCount(self, e):
		# CyTeamInterface.cpp 146 -> CvTeam::getProjectCount (CvTeam.cpp 4367, FASSERT_BOUNDS on the index)
		if not isinstance(e, int) or e < 0 or e != W.project:
			raise IndexError("project index %r" % (e,))
		if self.i in W.atlas:
			return 1
		return 0


class Game:
	def getGameTurn(self):
		return W.turn

	def getActivePlayer(self):
		return 0

	def getEstimateEndTurn(self):
		return W.end

	def getTurnYear(self, t):
		return 2000 + 5 * t

	def getGameSpeedType(self):
		return 2


class GCClass:
	def getGame(self):
		return Game()

	def getGameSpeedInfo(self, i):
		return SpeedInfo()

	def getPlayer(self, i):
		return Player(i)

	def getTeam(self, i):
		return Team(i)

	def getMAX_PC_PLAYERS(self):
		return 8

	def getNumCivilizationInfos(self):
		return len(W.civs)

	def getCivilizationInfo(self, i):
		return CivInfo(W.civs[i])

	def getNumBuildingInfos(self):
		return len(BUILDINGS)

	def getBuildingInfo(self, i):
		return BUILDINGS[i]

	def getNumUnitInfos(self):
		return len(UNITS)

	def getUnitInfo(self, i):
		return UNITS[i]

	def getNumTechInfos(self):
		return len(TECHS)

	def getTechInfo(self, i):
		return TECHS[i]

	def getPlayerColorInfo(self, i):
		return PlayerColorInfo(i)

	def getColorInfo(self, i):
		# CyGlobalContext::getColorInfo answers NULL (None) outside 0 .. getNumColorInfos - 1 (CyGlobalContext.cpp 428-431):
		# here the core colours 0-5 (grey), the player colours of W.colors and nothing else
		if i in W.colors:
			return ColorInfo(W.colors[i])
		if 0 <= i < 6:
			return ColorInfo(Col(0.5, 0.5, 0.5))
		return None

	def getInfoTypeForString(self, s):
		if s == "PROJECT_HZ_LV_ATLAS":
			return W.project		# -1 like the engine for a Type that is not loaded
		return COLORS[s]			# only core colours and the Atlas project may be asked (an unknown name raises here)

for c in (Player, Team, Game, GCClass):
	counted(c)
GCI = GCClass()


class ArtInfo:
	def __init__(self, p):
		self.p = p

	def getPath(self):
		return self.p

ART = {"ERROR": "Art/error.dds"}


class ArtMgr:
	def getInterfaceArtInfo(self, tag):
		if tag in ART:
			return ArtInfo(ART[tag])
		return ArtInfo(ART["ERROR"])			# CvArtFileMgr.cpp 45-64: an unknown define answers the ERROR define

POPUPS = []


class Popup:
	def __init__(self, iId, eContext, bDynamic):
		self.body = None
		POPUPS.append(self)

	def setBodyString(self, s, iJustify):
		self.body = s

	def launch(self, bCreateOk, eState):
		self.launched = (bCreateOk, eState)

ext.CyGlobalContext = lambda: GCI
ext.CyTranslator = Translator
ext.CyArtFileMgr = ArtMgr
ext.CyPopup = Popup
ext.CyInterface = None
for nm, vals in (("WidgetTypes", ("WIDGET_GENERAL", "WIDGET_PEDIA_JUMP_TO_BUILDING", "WIDGET_CLOSE_SCREEN")),
		("FontTypes", ("GAME_FONT", "TITLE_FONT")), ("PanelStyles", ("PANEL_STYLE_MAIN_BLACK50", "PANEL_STYLE_MAIN")),
		("EventContextTypes", ("NO_EVENTCONTEXT",)), ("PopupStates", ("POPUPSTATE_IMMEDIATE",)),
		("InterfaceMessageTypes", ("MESSAGE_TYPE_MAJOR_EVENT",)), ("ReplayMessageTypes", ("REPLAY_MESSAGE_MAJOR_EVENT",))):
	e = Enum()
	for k in range(len(vals)):
		setattr(e, vals[k], k)
	setattr(ext, nm, e)

SD = {"rec": None}
sdtk = ModuleType("SdToolKit")
sdtk.sdGetGlobal = lambda mod, var: SD["rec"]
sdtk.sdSetGlobal = lambda mod, var, val: SD.__setitem__("rec", val)
sys.modules["SdToolKit"] = sdtk
tb = ModuleType("traceback")
tb.print_exc = lambda: None
sys.modules["traceback"] = tb

# ------------------------------------------------------------------ fake screen + HistoryScreen stand-in


class Screen:
	def __init__(self, X, Y):
		self.X = X
		self.Y = Y
		self.w = {}			# name -> (kind, x, y, text, extra)
		self.lines = {}		# canvas -> [names]
		self.faults = []

	def _new(self, name, kind, x, y, text, extra=None):
		if name in self.w:
			self.faults.append("duplicate widget " + name)
		if x < 0 or y < 0 or x >= self.X or y >= self.Y:
			self.faults.append("%s outside the screen at %d,%d" % (name, x, y))
		self.w[name] = (kind, x, y, text, extra)

	def setLabel(self, name, s1, text, iJust, x, y, z, eFont, eWid, d1, d2):
		self._new(name, "label", x, y, text, (eWid, d1, d2))

	def setText(self, name, s1, text, iJust, x, y, z, eFont, eWid, d1, d2):
		self._new(name, "text", x, y, text, (eWid, d1, d2))

	def addMultilineText(self, name, text, x, y, w, h, eWid, d1, d2, iJust):
		self._new(name, "multi", x, y, text, (w, h))
		if x + w > self.X or y + h > self.Y - 40:
			self.faults.append("%s box %d,%d %dx%d leaves the page" % (name, x, y, w, h))

	def addPanel(self, name, title, helpText, bVert, bScroll, x, y, w, h, style):
		self._new(name, "panel", x, y, u"", (w, h))
		if x + w > self.X or y + h > self.Y - 36:
			self.faults.append("%s panel %d,%d %dx%d leaves the page" % (name, x, y, w, h))

	def addDrawControl(self, name, img, x, y, w, h, eWid, d1, d2):
		self._new(name, "draw", x, y, img, (w, h))
		self.lines[name] = []
		if x + w > self.X or y + h > self.Y - 40:
			self.faults.append("%s canvas %d,%d %dx%d leaves the page" % (name, x, y, w, h))

	def addLineGFC(self, canvas, name, x1, y1, x2, y2, col):
		if canvas not in self.lines:
			self.faults.append("line on a missing canvas " + canvas)
			return
		if name in self.lines[canvas]:
			self.faults.append("duplicate line " + name)
		for v in (x1, y1, x2, y2):
			if not isinstance(v, int):
				self.faults.append("line %s coordinate not int: %r" % (name, v))
		w, h = self.w[canvas][4]
		if min(x1, x2) < 0 or min(y1, y2) < 0 or max(x1, x2) > w or max(y1, y2) > h:
			self.faults.append("line %s outside its canvas" % name)
		if not isinstance(col, int) or col < 0:
			self.faults.append("line %s colour %r" % (name, col))
		self.lines[canvas].append(name)

	def deleteWidget(self, name):
		if name in self.w:
			del self.w[name]
		if name in self.lines:
			del self.lines[name]

counted(Screen)

FONTS = {0: ["<font=2b>", "<font=2>", "<font=1b>", "<font=1>", "<font=0b>", "<font=0>", "<font=0>", "<font=0>"],
	1: ["<font=3b>", "<font=3>", "<font=2b>", "<font=2>", "<font=1b>", "<font=1>", "<font=0b>", "<font=0b>"],
	2: ["<font=4b>", "<font=4>", "<font=3b>", "<font=3>", "<font=2b>", "<font=2>", "<font=1b>", "<font=1>"]}


class Scr:
	"""Stand-in for HzHistory.HistoryScreen: the attributes and methods a registered tab may use."""
	def __init__(self, X, Y, fs):
		self.s = Screen(X, Y)
		self.xRes = X
		self.yRes = Y
		self.fontScale = fs
		self.fonts = FONTS[fs]
		self.dyn = []
		self.tab = 3
		self.draws = 0

	def getScreen(self):
		return self.s

	def add(self, name):
		self.dyn.append(name)
		return name

	def clear(self):
		for n in self.dyn:
			self.s.deleteWidget(n)
		self.dyn = []

	def drawPage(self):
		self.clear()
		self.draws += 1
		VS.voyagesPage(self)

	def drawTabs(self):
		pass


def strip(s):
	out = u""
	inTag = False
	for ch in s:
		if ch == u"<":
			inTag = True
		elif ch == u">":
			inTag = False
		elif not inTag:
			out += ch
	return out


def texts(scr):
	out = []
	for name in scr.s.w.keys():
		out.append(strip(scr.s.w[name][3] or u""))
	return u"\n".join(out)


def pageFaults(scr):
	"""Fake-screen faults + widgets not registered through scr.add + table cells wider than their column."""
	f = list(scr.s.faults)
	for name in scr.s.w.keys():
		if name not in scr.dyn:
			f.append("not in scr.dyn: " + name)
	L = VS.LAST.get("layout")
	if L:
		xs = VS.LAST.get("cols", [])		# patch 15.1: the columns are sized from their texts
		for name in scr.s.w.keys():
			kind, x, y, text, extra = scr.s.w[name]
			if not (name.startswith("HzLORow") or (name.startswith("HzLOC") and name[5:6].isdigit()) or name.startswith("HzLOGive")):
				continue
			for cx, w in xs:
				if x == cx and VS._tw(strip(text), scr.fontScale, 5) > w - 6 + 0.01:
					f.append("cell %s too wide: %r" % (name, strip(text)))
		b = VS.LAST.get("boxes", [])
		for i in range(len(b)):
			for j in range(i + 1, len(b)):
				p = b[i]
				q = b[j]
				if p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]:
					f.append("chart boxes overlap %r %r" % (p, q))
		yb = VS.LAST.get("tableBottom")
		if yb is not None and yb > scr.yRes - 40:
			f.append("table bottom %d below the page" % yb)
	return f

# ------------------------------------------------------------------ the modules


def errs():
	return [l for l in ERR.lines if l.startswith("HzVoyages")]


def freshModules():
	for n in ("HzVoyages", "HzVoyagesScreen"):
		if n in sys.modules:
			del sys.modules[n]
	del ERR.lines[:]
	hv = load("HzVoyages", LV + '/Python/Contrib/HzVoyages.py')
	vs = load("HzVoyagesScreen", LO + '/Python/Contrib/HzVoyagesScreen.py')
	return hv, vs

CALLS[0] = 0
HV, VS = freshModules()
check("Z1 importing HzVoyagesScreen makes no engine call (nothing runs while the tab is closed)", CALLS[0] == 0, CALLS[0])


def entry(L, T, Dd, st=0, **kw):
	e = {"L": L, "T": T, "D": Dd, "st": st}
	for k in kw.keys():
		e[k] = kw[k]
	return e


def part(civ, tm, ships):
	return {"civ": civ, "tm": tm, "ships": ships, "tech": {}, "last": -100000, "due": 0}


def world(turn=300, end=390):
	W.turn = turn
	W.end = end
	W.team = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7}
	W.civ = {0: "CIV_HOME", 1: "CIV_MET", 2: "CIV_HIDDEN", 3: "CIV_DEAD", 4: "CIV_NEW", 5: "CIV_X", 6: "CIV_X",
		7: "CIV_X"}
	W.civs = ["CIV_HOME", "CIV_MET", "CIV_HIDDEN", "CIV_DEAD", "CIV_NEW", "CIV_OLD", "CIV_X"]
	W.met = [(0, 1), (0, 3), (0, 4)]
	W.colors = {100: Col(0.1, 0.4, 0.9), 101: Col(0.0, 0.0, 0.0), 102: Col(0.9, 0.1, 0.1), 103: Col(0.5, 0.9, 0.2),
		104: Col(0.9, 0.9, 0.2)}
	HV.resetCaches()


def rec12():
	"""Twelve ships at turn 300 (Normal speed, end turn 390): own under way / arrived / all stages / after the end, a met
	rival, an unknown power, an orphan of a destroyed owner, an orphan of a reused slot."""
	return {"v": 1, "t0": 1, "old": [], "gone": [dict(part("CIV_OLD", 4, {"WOLF_1061": entry(220, 34, 2, 4, o=250)}),
			id=4)],
		"p": {
			0: part("CIV_HOME", 0, {"ALPHA_CENTAURI": entry(200, 25, 1, 4), "LALANDE_21185": entry(270, 20, 1, 2),
				"TRAPPIST_1": entry(295, 97, 5), "BARNARDS_STAR": entry(295, 30, 1),
				"GLIESE_1002": entry(299, 38, 2)}),
			1: part("CIV_MET", 1, {"EPSILON_ERIDANI": entry(250, 42, 2, 1), "ROSS_128": entry(280, 44, 2),
				"TAU_CETI": entry(200, 40, 2, 4)}),
			2: part("CIV_HIDDEN", 2, {"TEEGARDENS_STAR": entry(260, 42, 2), "GLIESE_1061": entry(240, 28, 2, 4)}),
			3: part("CIV_DEAD", 3, {"LUYTENS_STAR": entry(230, 29, 2, 1, o=280)}),
			4: part("CIV_NEW", 4, {}),
		}}


def draw(X, Y, fs):
	scr = Scr(X, Y, fs)
	VS.voyagesPage(scr)
	return scr

SIZES = ((1024, 768, 0), (1600, 900, 1), (1920, 1080, 2), (1366, 768, 0), (2560, 1440, 2))

# ------------------------------------------------------------------ A: zero, one, twelve ships at three widths
for X, Y, fs in SIZES:
	world()
	SD["rec"] = {"v": 1, "t0": 1, "old": [], "gone": [], "p": {0: part("CIV_HOME", 0, {})}}
	VS._state["sel"] = None
	s0 = draw(X, Y, fs)
	t0 = texts(s0)
	check("A0 %dx%d: 0 ships - 12 stars, no ship dot, the empty-ledger text, no fault" % (X, Y),
		VS.LAST.get("stars") == 12 and VS.LAST.get("ships") == 0 and VS.LAST.get("rows") == 0 and
		TEXTS["TXT_KEY_HZ_LO_EMPTY"] in t0 and not pageFaults(s0) and not errs(), (pageFaults(s0), errs(), VS.LAST.get("rows")))
	world()
	SD["rec"] = {"v": 1, "t0": 1, "old": [], "gone": [], "p": {0: part("CIV_HOME", 0, {"ALPHA_CENTAURI": entry(290, 25,
		1)})}}
	s1 = draw(X, Y, fs)
	t1 = texts(s1)
	check("A1 %dx%d: 1 own ship under way - one row, one dot, 40 percent, next word in 16 turns, nothing given yet" % (X, Y),
		VS.LAST.get("rows") == 1 and VS.LAST.get("ships") == 1 and u"under way 40%" in t1 and u"in 16 turns" in t1 and
		u"nothing yet" in t1 and not pageFaults(s1) and not errs(), (pageFaults(s1), errs(), t1[:300]))
	world()
	SD["rec"] = rec12()
	s12 = draw(X, Y, fs)
	t12 = texts(s12)
	check("A12 %dx%d: 12 ships - twelve rows, twelve dots, no label forced onto another, every cell inside its column, "
		"no widget off the page" % (X, Y), VS.LAST.get("rows") == 12 and VS.LAST.get("ships") == 12 and
		VS.LAST.get("forced") == 0 and VS.LAST.get("cut") == 0 and not pageFaults(s12) and not errs(),
		(pageFaults(s12)[:6], errs(), VS.LAST.get("forced")))

# ------------------------------------------------------------------ B: what each row shows (1024 x 768, twelve ships)
world()
SD["rec"] = rec12()
VS._state["sel"] = None
s = draw(1024, 768, 0)
rows = HV.ledger(0)
byKey = {}
for i in range(len(VS._state["rows"])):
	byKey[VS._state["rows"][i]] = i


def rowText(key):
	i = byKey[key]
	out = []
	for name in s.s.w.keys():
		if name == VS.ROW_PREFIX + VS._code(i) or name.startswith("HzLOC%d_" % i) or name == "HzLOGive%d" % i:
			out.append((s.s.w[name][1], strip(s.s.w[name][3])))
	out.sort()
	return [t for x, t in out]


def rowRaw(key):
	i = byKey[key]
	out = []
	for name in s.s.w.keys():
		if name == VS.ROW_PREFIX + VS._code(i) or name.startswith("HzLOC%d_" % i) or name == "HzLOGive%d" % i:
			out.append(s.s.w[name][3])
	return u"".join(out)

r = rowText("TEEGARDENS_STAR")
check("B1 unmet owner: 'an unknown power', no adjective of that civilization anywhere on the page, no stage name, no "
	"next word, nothing given, grey", r[1].startswith(u"an unknown") and u"Adj_CIV_HIDDEN" not in texts(s) and
	r[5] == u"-" and r[6] == u"-" and VS.DIM in rowRaw("TEEGARDENS_STAR"), r)
r = rowText("GLIESE_1061")
check("B2 unmet owner whose colony reached stage 4: the stage stays unheard ('no word reaches us'), arrival only "
	"expected ('?')", r[4] == u"no word reaches us" and r[3].endswith(u"?"), r)
r = rowText("LUYTENS_STAR")
check("B3 orphan (owner destroyed, met): owner '(gone)' in grey, stage still announced (world news; stage 4 by now), no next word",
	r[1] == u"Adj_CIV_DEAD (gone)" and r[4] == u"Daughter world" and r[5] == u"-" and VS.DIM + u"Adj_CIV_DEAD" in
	rowRaw("LUYTENS_STAR"), r)
r = rowText("WOLF_1061")
check("B4 orphan of a reused slot: the OLD civilization's adjective (not the new one in that slot)",
	r[1] == u"Adj_CIV_OLD (gone)", r)
r = rowText("TRAPPIST_1")
check("B5 own ship arriving after the game's last turn: arrival 'after the game's end' (cut to its column), next word "
	"too", r[3].startswith(u"after the") and r[5].startswith(u"after the"), r)
r = rowText("ALPHA_CENTAURI")
check("B6 own colony at stage 4: confirmed year (no '?'), 'Daughter world', 'all four heard', the stage-4 marker as "
	"the gift (a pedia link to that building)", r[3] == u"AD 3125" and r[4] == u"Daughter world" and
	r[5] == u"all four heard" and r[6].startswith(u"Alpha Centauri Daug") and
	s.s.w["HzLOGive%d" % byKey["ALPHA_CENTAURI"]][4][0] == 1, r)
r = rowText("LALANDE_21185")
check("B7 own colony at stage 2: 'Foothold', next word in 11 turns, the foothold marker", r[4] == u"Foothold" and
	r[5] == u"in 11 turns" and r[6].startswith(u"Lalande 21185 Foot"), r)
r = rowText("EPSILON_ERIDANI")
check("B8 met rival at stage 1: its adjective in its colour, confirmed arrival, 'Landfall', no next word, nothing given",
	r[1] == u"Adj_CIV_MET" and r[4] == u"Landfall" and r[5] == u"-" and r[6] == u"-" and not r[3].endswith(u"?"), r)
tagB9 = rowRaw("EPSILON_ERIDANI")
tagB9 = tagB9[tagB9.find(u"<color=", tagB9.find(u"</color>")):]
tagB9 = tagB9[7:tagB9.find(u">")].split(u",")
rgbB9 = (int(tagB9[0]) / 255.0, int(tagB9[1]) / 255.0, int(tagB9[2]) / 255.0)
check("B9 a black player colour is lightened for its text: a grey of contrast >= 4.5 on the panel (patch 15.1: by "
	"contrast, %r)" % (tagB9,), tagB9[0] == tagB9[1] == tagB9[2] and VS._contrast(rgbB9, VS.PANEL_RGB) >= 4.5 and
	u">Adj_CIV_MET" in rowRaw("EPSILON_ERIDANI"), rowRaw("EPSILON_ERIDANI")[:200])
r = rowText("BARNARDS_STAR")
check("B10 own ship launched 5 turns ago (30-turn voyage): 'under way 16%', arrival expected ('?')",
	r[4] == u"under way 16%" and r[3].endswith(u"?"), r)
check("B11 the chart: rings, rim, Sun, 12 stars, 12 ship lines and dots drawn as lines on one canvas (count %d)"
	% VS.LAST.get("lines"), VS.LAST.get("lines") > 200 and len(s.s.lines.get("HzLOChart", [])) == VS.LAST.get("lines"))
check("B12 TRAPPIST-1 sits on the rim with its distance written", u"TRAPPIST-1, 40.7 ly" in texts(s))
check("B13 the stars' own-ship labels are gold, the others light", VS.GOLD + u"Alpha Centauri" in
	s.s.w[VS.STAR_PREFIX + VS._code(VS._state["stars"].index("ALPHA_CENTAURI"))][3] and VS.LIGHT + u"Tau Ceti" in
	s.s.w[VS.STAR_PREFIX + VS._code(VS._state["stars"].index("TAU_CETI"))][3])
check("B14 no text key missing and none called with the wrong arguments", not MISSING, MISSING)

# ------------------------------------------------------------------ C: input and the card
called = [0]
scr = Scr(1024, 768, 0)
VS._state["sel"] = None
scr.drawPage()
i = VS._state["rows"].index("LALANDE_21185")
ok = VS.voyagesInput(scr, VS.ROW_PREFIX + VS._code(i))
card = strip(scr.s.w.get("HzLOCardText", ("", 0, 0, u""))[3])
check("C1 a click on an own row opens its card: the star's facts, light time, the voyage, both stage texts so far with "
	"their years, the next word", ok is True and VS.LAST.get("card") == "LALANDE_21185" and
	TEXTS["TXT_KEY_HZ_LO_FACT_LALANDE_21185"] in card and u"8.3 years to reach us" in card and
	u"Landfall: Word from Lalande 21185" in card and u"Foothold: Word from Lalande 21185" in card and
	u"Word of its settlement is due in AD 3555, 11 turns from now." in card and not pageFaults(scr), (card, pageFaults(scr)))
ok = VS.voyagesInput(scr, VS.ROW_PREFIX + VS._code(VS._state["rows"].index("LALANDE_21185")))
check("C2 a second click on the same row closes the card (summary again)", ok is True and VS.LAST.get("card") is None and
	"HzLOSummary" in scr.s.w)
VS.voyagesInput(scr, VS.STAR_PREFIX + VS._code(VS._state["stars"].index("TEEGARDENS_STAR")))
card = strip(scr.s.w.get("HzLOCardText", ("", 0, 0, u""))[3])
check("C3 a click on a star of an unknown power's ship: facts and 'an unknown power', nothing of its stage",
	VS.LAST.get("card") == "TEEGARDENS_STAR" and u"A ship of an unknown power" in card and u"Adj_" not in card, card)
VS.voyagesInput(scr, VS.STAR_PREFIX + VS._code(VS._state["stars"].index("TRAPPIST_1")))
card = strip(scr.s.w.get("HzLOCardText", ("", 0, 0, u""))[3])
check("C4 card of the own ship that arrives after the end: the year and 'after the game's last turn'",
	u"expected arrival AD 3960, after the game's last turn" in card, card)
VS.voyagesInput(scr, VS.STAR_PREFIX + VS._code(VS._state["stars"].index("LUYTENS_STAR")))
card = strip(scr.s.w.get("HzLOCardText", ("", 0, 0, u""))[3])
check("C5 card of an orphan ship: the owner's adjective, the last word heard, the orphan line",
	u"The Adj_CIV_DEAD seedship left in AD 3150" in card and u"Last word heard: daughter world" in card and
	u"Those who sent this ship are gone" in card, card)
VS.voyagesInput(scr, "HzLOCardClose")
check("C6 [Close] closes the card", VS._state["sel"] is None and VS.LAST.get("card") is None)
n = scr.draws
check("C7 a name that is not this page's is left to HzHistory (False, nothing drawn)",
	VS.voyagesInput(scr, "HzHistTabBook") is False and VS.voyagesInput(scr, "HzLORowx") is False and scr.draws == n)
check("C8 a row index from an older drawing that no longer exists is ignored (page redrawn, no card)",
	VS.voyagesInput(scr, VS.ROW_PREFIX + VS._code(99)) is True and VS.LAST.get("card") is None)
for X, Y, fs in SIZES:
	scr = Scr(X, Y, fs)
	VS._state["sel"] = "GLIESE_1002"
	scr.drawPage()
	check("C9 %dx%d: the card of an own ship drawn beside the twelve rows, no fault" % (X, Y),
		VS.LAST.get("card") == "GLIESE_1002" and not pageFaults(scr), pageFaults(scr)[:4])
VS._state["sel"] = None
check("C10 redrawing deletes every widget of the old page (only the new page's names remain)",
	not [n for n in scr.s.w.keys() if n not in scr.dyn], len(scr.s.w))

# ------------------------------------------------------------------ D: ledger states and failures
world()
SD["rec"] = None
s = draw(1024, 768, 0)
check("D1 no ledger in the save yet (round 15 just installed): the empty text, chart without ships, no error",
	TEXTS["TXT_KEY_HZ_LO_EMPTY"] in texts(s) and VS.LAST.get("ships") == 0 and not errs() and not pageFaults(s),
	(errs(), pageFaults(s)))
SD["rec"] = {"v": 7, "t0": "x", "p": []}
s = draw(1024, 768, 0)
check("D2 a damaged ledger (LV's _peek refuses it): the empty text, no error, nothing written to the record",
	TEXTS["TXT_KEY_HZ_LO_EMPTY"] in texts(s) and SD["rec"] == {"v": 7, "t0": "x", "p": []} and not errs(),
	(errs(), SD["rec"]))
SD["rec"] = rec12()
before = repr(SD["rec"])
s = draw(1024, 768, 0)
check("D3 drawing never writes the ledger", repr(SD["rec"]) == before)


class StubHV:
	def __init__(self, rows, bRaise=False):
		self.rows = rows
		self.bRaise = bRaise
		self.D = D

	def ledger(self, i):
		if self.bRaise:
			raise ValueError("broken ledger")
		return self.rows

	def ships(self):
		return HV.ships()

	def stageName(self, n):
		return HV.stageName(n)

	def turnYearText(self, t):
		return HV.turnYearText(t)

realHV = sys.modules["HzVoyages"]
sys.modules["HzVoyages"] = StubHV(None, True)
del ERR.lines[:]
s = draw(1024, 768, 0)
check("D4 the ledger call raises: the 'cannot be read' text, the failure logged ONCE", TEXTS["TXT_KEY_HZ_LO_BAD"] in
	texts(s) and len(errs()) == 1 and not pageFaults(s), (errs(), pageFaults(s)))
s = draw(1024, 768, 0)
check("D5 ... drawn again: not logged a second time", len(errs()) == 1, errs())
sys.modules["HzVoyages"] = StubHV("nonsense")
s = draw(1024, 768, 0)
check("D6 the ledger answers something that is not a list: the 'cannot be read' text", TEXTS["TXT_KEY_HZ_LO_BAD"] in
	texts(s))
big = HV.ledger(0)
big = big + [dict(big[0], key="ALPHA_CENTAURI"), dict(big[1], key="LALANDE_21185")]
sys.modules["HzVoyages"] = StubHV(big)
s = draw(1024, 768, 0)
check("D7 fourteen rows (cannot happen in a normal game): twelve drawn and 'and 2 more'", VS.LAST.get("rows") == 12 and
	u"and 2 more" in texts(s) and not pageFaults(s), pageFaults(s))
sys.modules["HzVoyages"] = None
s = draw(1024, 768, 0)
check("D8 module HzVoyages absent: the 'not installed' notice, no error, no fault", TEXTS["TXT_KEY_HZ_LO_ABSENT"] in
	texts(s) and VS.LAST.get("status") == "absent" and not pageFaults(s), pageFaults(s))
check("D9 ... the popup text says the same", TEXTS["TXT_KEY_HZ_LO_ABSENT"] in VS.popupText())
sys.modules["HzVoyages"] = realHV
del ERR.lines[:]
RAISE["getPlayerColorInfo"] = RuntimeError
s = draw(1024, 768, 0)
del RAISE["getPlayerColorInfo"]
check("D10 the player-colour call fails: the page still draws all twelve rows (owner colours fall back)",
	VS.LAST.get("rows") == 12 and not pageFaults(s), pageFaults(s))
del ERR.lines[:]
RAISE["addDrawControl"] = RuntimeError
s = draw(1024, 768, 0)
del RAISE["addDrawControl"]
check("D11 a screen call fails inside the page: logged once, the 'could not be drawn' notice instead, the History screen "
	"goes on", len(errs()) == 1 and TEXTS["TXT_KEY_HZ_LO_BROKEN"] in texts(s), (errs(), texts(s)[:200]))
del ERR.lines[:]
ART["INTERFACE_HZ_LO_SKY_CHART"] = "Art/Interface/Screens/Horizons/hz_lo_sky_chart.dds"
s = draw(1024, 768, 0)
plate1 = s.s.w["HzLOChart"][3]
del ART["INTERFACE_HZ_LO_SKY_CHART"]
s = draw(1024, 768, 0)
plate2 = s.s.w["HzLOChart"][3]
check("D12 the chart plate: drawn from its art define when present; without the define (ERROR answer) a plain canvas",
	plate1 == "Art/Interface/Screens/Horizons/hz_lo_sky_chart.dds" and plate2 is None, (plate1, plate2))

# ------------------------------------------------------------------ E: registration, hot key, popup


class EM:
	def __init__(self):
		self.keys = []

	def addShortcutHandler(self, keys, fn):
		self.keys.append((keys, fn))


class HH:
	pass

hh = ModuleType("HzHistory")
hh.TABS = []
hh.registerTab = lambda code, name, label, draw, handle: hh.TABS.append((code, name, label, draw, handle))
sys.modules["HzHistory"] = hh
em = EM()
CALLS[0] = 0
rr = VS.register(em)
check("E1 with HzHistory.registerTab: tab code 3 'HzHistTabVoyages' labelled 'Voyages' with this module's page and "
	"input; no hot key; no engine call but the label's text", rr is True and len(hh.TABS) == 1 and
	hh.TABS[0][:3] == (3, "HzHistTabVoyages", u"Voyages") and hh.TABS[0][3] is VS.voyagesPage and
	hh.TABS[0][4] is VS.voyagesInput and not em.keys and CALLS[0] == 1, (hh.TABS, em.keys, CALLS[0]))
hh2 = ModuleType("HzHistory")
sys.modules["HzHistory"] = hh2
em = EM()
rr = VS.register(em)
check("E2 HzHistory without the registry (round 13's patch missing): Alt Ctrl V bound to the popup", rr is False and
	em.keys == [("Alt Ctrl V", VS.onHotKey)], em.keys)
sys.modules["HzHistory"] = None
em = EM()
rr = VS.register(em)
check("E3 HzHistory absent: Alt Ctrl V bound as well", rr is False and em.keys == [("Alt Ctrl V", VS.onHotKey)])
del sys.modules["HzHistory"]
world()
SD["rec"] = rec12()
del POPUPS[:]
rv = VS.onHotKey(None)
body = POPUPS and POPUPS[0].body or u""
check("E4 Alt Ctrl V: one popup, launched immediately, a line per ship with the same cells as the table (unknown power, "
	"after the end, stages)", rv == 1 and len(POPUPS) == 1 and POPUPS[0].launched == (True, 0) and
	len(body.split(u"\n")) == 14 and u"an unknown power" in body and u"after the game's end" in body and
	u"Daughter world" in body and u"Adj_CIV_HIDDEN" not in body, body[:400])
SD["rec"] = None
check("E5 popup with no ledger: the empty text", TEXTS["TXT_KEY_HZ_LO_EMPTY"] in VS.popupText())

# ------------------------------------------------------------------ F: the real LV class registers this module


class EMfull:
	def __init__(self):
		self.ev = []
		self.keys = []

	def addEventHandler(self, ev, fn):
		self.ev.append(ev)

	def addShortcutHandler(self, keys, fn):
		self.keys.append(keys)

hh3 = ModuleType("HzHistory")
hh3.TABS = []
hh3.FACTS = []
hh3.registerTab = lambda code, name, label, draw, handle: hh3.TABS.append(code)
hh3.registerFacts = lambda fn: hh3.FACTS.append(fn)
sys.modules["HzHistory"] = hh3
cres = ModuleType("HzCrescendo")
cres._RULES = {"landfall": lambda *a: False}
sys.modules["HzCrescendo"] = cres
emf = EMfull()
HV.HzVoyages(emf)
check("F1 HzVoyages' BUG class (batch LV) imports this module and registers the Voyages tab (code 3) once",
	hh3.TABS == [3] and not emf.keys, (hh3.TABS, emf.keys))

# ------------------------------------------------------------------ G: the star table


def num(x):
	return float(x)
rowsT = read(LO + '/_work/stars_LO.tsv').split('\n')[1:]
nOK = 0
for line in rowsT:
	if not line:
		continue
	c = line.split('\t')
	m = VS.STARS.get(c[0])
	if m is not None and abs(m[0] - num(c[2])) < 0.001 and abs(m[1] - num(c[3])) < 0.001:
		nOK += 1
check("G1 the module's star table equals the fetched coordinates (12 stars)", nOK == 12 and len(VS.STARS) == 12, nOK)
keys = [row[0] for row in D.SHIPS]
keys.sort()
mk = VS.STARS.keys()
mk.sort()
check("G2 the star keys are LV's twelve ship keys", keys == mk, (keys, mk))
world()
x, y, rim = VS._starPoint("ALPHA_CENTAURI", 437, 100, 100, 80)
x2, y2, rim2 = VS._starPoint("TRAPPIST_1", 4070, 100, 100, 80)
x3, y3, rim3 = VS._starPoint("TAU_CETI", 1190, 100, 100, 80)
check("G3 directions: Alpha Centauri (14h40) lower right of the Sun at 4.37 / 17.5 of the radius; Tau Ceti (1h44) "
	"upper left; TRAPPIST-1 on the rim", x > 100 and y > 100 and abs(((x - 100) ** 2 + (y - 100) ** 2) ** 0.5 -
	80 * 4.37 / 17.5) < 1.0 and x3 < 100 and y3 < 100 and rim2 and not rim and
	abs(((x2 - 100) ** 2 + (y2 - 100) ** 2) ** 0.5 - 80) < 1.0, (x, y, x2, y2, x3, y3))

# ------------------------------------------------------------------ P: the Atlas of the Daughter Worlds (planets)
world()
SD["rec"] = rec12()
HEAD = TEXTS["TXT_KEY_HZ_LO_ATLAS_HEAD"]
PC = [0]
_origPC = Team.getProjectCount


def _countPC(self, e):
	PC[0] += 1
	return _origPC(self, e)
Team.getProjectCount = _countPC


def cardOf(scr, key):
	VS._state["sel"] = None
	scr.drawPage()
	VS.voyagesInput(scr, VS.STAR_PREFIX + VS._code(VS._state["stars"].index(key)))
	return strip(scr.s.w.get("HzLOCardText", ("", 0, 0, u""))[3])


def starLabels(scr):
	out = []
	for n in scr.s.w.keys():
		if n.startswith(VS.STAR_PREFIX):
			out.append(strip(scr.s.w[n][3]))
	out.sort()
	return out

W.atlas = []
del ERR.lines[:]
scr = Scr(1920, 1080, 2)
cNo = cardOf(scr, "ALPHA_CENTAURI")
lNo = starLabels(scr)
W.project = -1
scr2 = Scr(1920, 1080, 2)
cNoXml = cardOf(scr2, "ALPHA_CENTAURI")
W.project = 77
check("P1 project not completed (or not in the XML): the card is as before (no Atlas lines, no planet), labels without "
	"counts, no error", HEAD not in cNo and u"Proxima b" not in cNo and cNo == cNoXml and VS.LAST.get("atlas") is False
	and not [l for l in lNo if u"planet" in l] and not errs(), (cNo[:200], lNo, errs()))
W.atlas = [0]
cYes = cardOf(scr, "ALPHA_CENTAURI")
pl = cYes[cYes.find(HEAD):]
check("P2 project completed by the viewer's team: the own Alpha Centauri card lists Proxima d, b (confirmed), Proxima c "
	"(a disputed signal, candidate) and Alpha Centauri Ab (candidate); nothing refuted (no Bb)", VS.LAST.get("atlas") is True
	and HEAD in cYes and u"Proxima d - less than Earth's mass - confirmed" in pl and
	u"Proxima b - about Earth's mass - confirmed" in pl and u"Proxima c - a disputed signal - candidate" in pl and
	u"Alpha Centauri Ab - a giant planet - candidate" in pl and u"Bb" not in cYes and cYes.startswith(cNo[:40]) and
	not pageFaults(scr), (pl[:400], pageFaults(scr)[:3]))
cUnk = cardOf(scr, "TEEGARDENS_STAR")
cMet = cardOf(scr, "EPSILON_ERIDANI")
cOrph = cardOf(scr, "LUYTENS_STAR")
check("P3 the planets are facts about the star: shown on an unknown power's card (Teegarden's Star, still nothing of "
	"its owner), a met rival's (Epsilon Eridani) and an orphan's (Luyten's Star: 2 confirmed, 2 candidates)",
	u"Teegarden's Star d - about Earth's mass - confirmed" in cUnk and u"Adj_" not in cUnk and
	u"Epsilon Eridani b (AEgir) - a giant planet - confirmed" in cMet and
	u"Luyten's Star b - a super-Earth - confirmed" in cOrph and u"Luyten's Star e - nine Earth masses or more - candidate"
	in cOrph, (cUnk[:300], cMet[:300]))
cTau = cardOf(scr, "TAU_CETI")
VS.PLANETS["ROSS_128"] = ()
cNone = cardOf(scr, "ROSS_128")
del VS.PLANETS["ROSS_128"]
cUnl = cardOf(scr, "ROSS_128")
VS.PLANETS["ROSS_128"] = (("Ross 128 b", "EARTH", 1),)
check("P4 a star without planets says so plainly: Tau Ceti its own line (candidates proposed, none named), a star with an "
	"empty list 'No planet ... was known', a star the Atlas lacks 'no entry'", TEXTS["TXT_KEY_HZ_LO_ATLAS_TAU_CETI"] in cTau
	and u" - candidate" not in cTau and u" - confirmed" not in cTau and u" - confirmed" not in cNone
	and TEXTS["TXT_KEY_HZ_LO_ATLAS_NONE"] in cNone and TEXTS["TXT_KEY_HZ_LO_ATLAS_UNLISTED"] in cUnl and not errs(),
	(cTau[:300], cNone[:300], errs()))
badL = []
nLong = []
for X, Y, fs in SIZES:
	s = Scr(X, Y, fs)
	VS._state["sel"] = None
	s.drawPage()
	nLong.append(VS.LAST.get("longLabels", 0))
	for t in starLabels(s):
		if u"planet" in t:
			hits = [sh["key"] for sh in HV.ships() if t.startswith(sh["star"])]
			if len(hits) != 1 or not t.endswith(u"(%d planet)" % VS._confirmed(hits[0])) and not t.endswith(
					u"(%d planets)" % VS._confirmed(hits[0])):
				badL.append((X, t))
	for x in pageFaults(s):
		badL.append((X, x))
check("P5 with the Atlas the star labels add the count of confirmed planets where it fits (per size %r), each count "
	"right, Tau Ceti without one, no label on another or off the canvas, no fault" % nLong, not badL and min(nLong) >= 4
	and not [t for t in starLabels(s) if t.startswith(u"Tau Ceti (")], badL[:4])
NAME40 = u"Luyten's Star b of the forty-character name test"[:40]
VS.PLANETS["ROSS_128"] = ((NAME40, "HEAVY", 0),)
s = Scr(1024, 768, 0)
c40 = cardOf(s, "ROSS_128")
line40 = u"%s - %s - %s" % (NAME40, TEXTS["TXT_KEY_HZ_LO_KIND_HEAVY"], TEXTS["TXT_KEY_HZ_LO_CANDIDATE"])
cardW = VS.LAST["layout"]["card"][2]
VS.PLANETS["ROSS_128"] = (("Ross 128 b", "EARTH", 1),)
check("P6 a planet name of 40 characters at 1024 x 768: its line drawn whole (%d characters), estimated %d px inside the "
	"card's %d px (one line, no wrap), no fault" % (len(line40), int(VS._tw(line40, 0, 4)), cardW),
	line40 in c40 and VS._tw(line40, 0, 4) <= cardW and not pageFaults(s), (c40[:300], pageFaults(s)[:3]))
dig = []
opened = 0
for X, Y, fs in ((1024, 768, 0), (2560, 1440, 2)):
	s = Scr(X, Y, fs)
	VS._state["sel"] = "TRAPPIST_1"
	s.drawPage()
	for n in s.s.w.keys():
		kind, x, y, text, extra = s.s.w[n]
		if kind == "text" and extra[0] == ext.WidgetTypes.WIDGET_GENERAL and [ch for ch in n if ch.isdigit()]:
			dig.append(n)
	for i in range(len(VS._state["stars"])):
		VS._state["sel"] = None
		s.drawPage()
		nm = VS.STAR_PREFIX + VS._code(i)
		cut = nm
		for j in range(len(nm)):
			if nm[j].isdigit():
				cut = nm[:j]
				break
		if VS.voyagesInput(s, cut) and VS.LAST.get("card") == VS._state["stars"][i]:
			opened += 1
check("P7 with the Atlas every clickable widget name is still free of digits (%d star labels opened their cards by the "
	"exe-cut name)" % opened, not dig and opened == 24, dig[:5])
VS._state["sel"] = None
s = Scr(1024, 768, 0)
PC[0] = 0
s.drawPage()
n1 = PC[0]
VS.voyagesInput(s, VS.STAR_PREFIX + VS._code(0))
n2 = PC[0]
check("P8 the project is asked only while the tab is drawn: one getProjectCount per drawing (%d, then %d after a click)"
	% (n1, n2), n1 == 1 and n2 == 2, (n1, n2))
del ERR.lines[:]
RAISE["getProjectCount"] = ValueError
s = Scr(1024, 768, 0)
cErr = cardOf(s, "ALPHA_CENTAURI")
cardOf(s, "ROSS_128")
del RAISE["getProjectCount"]
check("P9 a failing project call: the page and card drawn as without the Atlas, logged once, no 'could not be drawn' "
	"notice", HEAD not in cErr and VS.LAST.get("card") == "ROSS_128" and "HzLONotice" not in s.s.w and len([l for l in errs() if "Atlas" in l]) == 1, errs())
Team.getProjectCount = _origPC
W.atlas = []
VS._state["sel"] = None

# ------------------------------------------------------------------ Q: patch 15.1 (decision 24 F2, F3, F4)


def boxDist(b, pt):
	dx = max(b[0] - pt[0], 0, pt[0] - b[2])
	dy = max(b[1] - pt[1], 0, pt[1] - b[3])
	return (dx * dx + dy * dy) ** 0.5

world()
SD["rec"] = rec12()
VS._state["sel"] = None
farLong = []
farPlain = []
nLongQ = 0
for atl in ([], [0]):
	W.atlas = atl
	for X, Y, fs in SIZES:
		s = Scr(X, Y, fs)
		s.drawPage()
		lh = VS.LAST["layout"]["lh"]
		for key, b, pt, bLong in VS.LAST.get("labels", []):
			d = boxDist(b, pt)
			if bLong:
				nLongQ += 1
				if d > 8:
					farLong.append((X, key, int(d)))
			elif d > 5 * lh:
				farPlain.append((X, key, int(d), atl))
W.atlas = []
check("Q1 F2 a label with the Atlas count touches its own star (within 8 px of it, %d such labels at 5 sizes); a plain "
	"label stays within five lines of its star, with and without the Atlas" % nLongQ, nLongQ > 20 and not farLong and
	not farPlain, (farLong, farPlain))
W.atlas = [0]
s = Scr(1024, 768, 0)
s.drawPage()
pl = {}
for key, b, pt, bLong in VS.LAST["labels"]:
	pl[key] = (bLong, int(boxDist(b, pt)))
W.atlas = []
check("Q2 F2 at 1024 x 768 with the Atlas: Alpha Centauri and Wolf 1061 (V12: far from their stars) are beside them, "
	"with or without the count: %r" % ((pl.get("ALPHA_CENTAURI"), pl.get("WOLF_1061")),),
	pl["ALPHA_CENTAURI"][1] <= 8 and pl["WOLF_1061"][1] <= 8, pl)


def cutCells(scr):
	"""Drawn cells whose text is not the whole text of the row's cell (by _cells)."""
	out = []
	byK, order = VS._shipsByKey(HV)
	rowsQ = VS._read(HV, 0)[1]
	for i in range(len(VS._state["rows"])):
		r = rowsQ[i]
		full = VS._cells(HV, r, byK.get(r["key"]), W.turn, W.end)
		for x, t, n in cellsOfRow(scr, i):
			k = [j for j in range(len(VS.LAST["cols"])) if VS.LAST["cols"][j][0] == x][0]
			if t != full[k][0]:
				out.append((r["key"], k, t))
	return out


def cellsOfRow(scr, i):
	out = []
	for name in scr.s.w.keys():
		if name == VS.ROW_PREFIX + VS._code(i) or name.startswith("HzLOC%d_" % i) or name == "HzLOGive%d" % i:
			out.append((scr.s.w[name][1], strip(scr.s.w[name][3]), name))
	return out

cutQ = {}
fitsQ = {}
for X, Y, fs in ((1920, 1080, 2), (1024, 768, 0), (1366, 768, 0), (2560, 1440, 2)):
	s = Scr(X, Y, fs)
	VS._state["sel"] = None
	s.drawPage()
	need = VS.LAST["colNeed"]
	cols = VS.LAST["cols"]
	tot = 0
	for n in need:
		tot += n
	fitsQ[X] = (tot, VS.LAST["layout"]["table"][2])
	bad = [x for x in pageFaults(s) if "too wide" in x]
	for key, k, t in cutCells(s):
		if tot <= VS.LAST["layout"]["table"][2] or cols[k][1] >= need[k]:
			bad.append((key, k, t))			# cut although the table, or its column, had the room
	cutQ[X] = bad
check("Q3 F3 twelve ships of the test world at 1920, 1024, 1366 and 2560 px (needed / table width %r): a cell is cut "
	"only in a column narrower than its text needs, and only when the whole table lacks the room; every cell inside "
	"its column" % (fitsQ,), not [v for v in cutQ.values() if v], cutQ)
V13 = [(u"Teegarden's Star, 12.5 ly", u"an unknown power", u"200000 BC", u"196939 BC?", u"under way 95%",
	u"all four heard", u"Daughter World of Alpha Centauri"), (u"Alpha Centauri, 4.37 ly", u"Roman", u"200000 BC",
	u"200000 BC", u"Daughter world", u"in 52 turns", u"nothing yet"), (u"Epsilon Eridani, 10.5 ly", u"Viking",
	u"200000 BC", u"143369 BC?", u"under way 11%", u"-", u"-")]
cellsV = [[(t, u"", -1) for t in row] for row in V13]
headsV = [TEXTS[k] for k, pc in VS.COLUMNS]
v13 = {}
for X, Y, fs in ((1920, 1080, 2), (1024, 768, 0)):
	tx, ty, tw = VS._layout(X, Y, fs)["table"]
	xs = VS._columns(tx, tw, fs, headsV, cellsV)
	v13[X] = [VS._fit(c[0], xs[k][1] - 6, fs, 5) for row in cellsV for k, c in [(j, row[j]) for j in range(7)]
		if VS._fit(c[0], xs[k][1] - 6, fs, 5) != c[0]]
check("Q3b F3 the texts of picture V13 (1920 x 1080, cut there: 'Teegarden's Star, 12.5.', 'Daughter World of .') and "
	"at 1024 x 768 ('Daughter World of Alpha.'): all whole now %r" % (v13,), not v13[1920] and not v13[1024], v13)
fitT = (VS._fit(u"Alpha Centauri Daughter World", 1000, 0, 5), VS._fit(u"Daughter World of Alpha", 
	VS._tw(u"Daughter World of A", 0, 5), 0, 5))
check("Q4 F3 _fit keeps a text that fits whole and never leaves a space before the cut's dot: %r" % (fitT,),
	fitT[0] == u"Alpha Centauri Daughter World" and fitT[1].endswith(u".") and not fitT[1].endswith(u" .") and
	VS._tw(fitT[1], 0, 5) <= VS._tw(u"Daughter World of A", 0, 5), fitT)
W.colors[101] = Col(114 / 255.0, 0.0, 124 / 255.0)	# Rome's purple (picture V15)
W.colors[6] = Col(1.0, 0.0, 1.0)					# magenta
W.colors[7] = Col(0.7, 0.6, 1.0)					# a light lilac
W.colors[8] = Col(0.1, 0.1, 0.4)					# a dark blue (too dark for the plate)
VS._state.pop("subst", None)
rowQ = [r for r in VS._read(HV, 0)[1] if r["key"] == "EPSILON_ERIDANI"][0]
iLineQ, tagQ = VS._ownerColor(rowQ)
vQ = tagQ[7:-1].split(",")
rgbQ = (int(vQ[0]) / 255.0, int(vQ[1]) / 255.0, int(vQ[2]) / 255.0)
h0 = VS._hueSat((W.colors[101].r, W.colors[101].g, W.colors[101].b))[0]
hT = VS._hueSat(rgbQ)[0]
lineRgb = (W.colors[iLineQ].r, W.colors[iLineQ].g, W.colors[iLineQ].b)
check("Q5 F4 Rome's purple 114/0/124 (old rule: r + g + b = 0.93, not lightened, contrast %.1f): the owner text %r has "
	"contrast %.1f on the panel and keeps its hue (%d -> %d degrees)" % (VS._contrast((114 / 255.0, 0, 124 / 255.0),
	VS.PANEL_RGB), tagQ, VS._contrast(rgbQ, VS.PANEL_RGB), h0, hT), VS._contrast(rgbQ, VS.PANEL_RGB) >= 4.5 and
	abs(hT - h0) <= 10, tagQ)
check("Q6 F4 its line and dot take colour %d (magenta, contrast %.1f on the plate, hue %d) instead of the purple "
	"(contrast %.1f); a bright colour keeps its own (player 0: %r)" % (iLineQ, VS._contrast(lineRgb, VS.PLATE_RGB),
	VS._hueSat(lineRgb)[0], VS._contrast((114 / 255.0, 0, 124 / 255.0), VS.PLATE_RGB),
	VS._ownerColor({"rel": "own", "owner": 0})[0]), iLineQ == 6 and VS._contrast(lineRgb, VS.PLATE_RGB) >= 3.0 and
	VS._ownerColor({"rel": "own", "owner": 0})[0] == 100, iLineQ)
s = Scr(1024, 768, 0)
VS._state["sel"] = None
s.drawPage()
check("Q7 F4 the page with the purple owner draws without fault, the scan of colour infos cached (one per colour)",
	not pageFaults(s) and VS._state.get("subst", {}).get(101) == 6, (pageFaults(s)[:3], VS._state.get("subst")))
for k in (6, 7, 8):
	del W.colors[k]
W.colors[101] = Col(0.0, 0.0, 0.0)
VS._state.pop("subst", None)

# ------------------------------------------------------------------ N: negative controls (the checkers can fail)
world()
SD["rec"] = rec12()
s = draw(1024, 768, 0)
nBoxes = len(VS.LAST.get("boxes", []))
s.s.setLabel("HzLOC0_1", "", u"x", 0, 5, 5, 0, 0, 0, 0, 0)
s.s.setLabel("HzLOStray", "", u"x", 0, -1, 5, 0, 0, 0, 0, 0)
k = VS._state["rows"].index("ALPHA_CENTAURI")
kind, x, y, text, extra = s.s.w["HzLOC%d_2" % k]
s.s.w["HzLOC%d_2" % k] = (kind, x, y, u"a launch year text far too long for its column", extra)
VS.LAST["boxes"].append(VS.LAST["boxes"][-1])
pf = " ".join(pageFaults(s))
check("N1 the page checker catches a duplicate widget, one off the screen, one not registered through scr.add, a cell "
	"wider than its column and two overlapping chart labels", "duplicate widget HzLOC0_1" in pf and "outside the screen"
	in pf and "not in scr.dyn: HzLOStray" in pf and "too wide" in pf and "chart boxes overlap" in pf, pf[:300])
check("N2 the overlap check had something to check: %d chart boxes (Sun, its label, 4 hours, 3 rings, 12 stars, 12 labels)"
	% nBoxes, nBoxes == 1 + 4 + 3 + 1 + 12 + 12, nBoxes)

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
out.write("\n--- stderr of the modules (first 40 lines) ---\n" + "".join(ERR.lines[:40]))
out.close()
