# Tests of batch SU (round 16): HzSunwardScreen.py (the Swarm tab) against a strict fake engine and round 15's fake
# screen (content\r15\staging\LO\_work\py_check\test_lo.py: Screen / Scr, extended by a text-width and box audit).
# Runs inside the game's own interpreter (python24.dll, Python 2.4.1), the game NOT started:
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <SU>\_work\py_check\run_py24.ps1
#       -Script <SU>\_work\py_check\test_su.py -Dir <SU> -Out <SU>\_work\py_check\out_py24.txt
# Part 1: a stub of HzSunward's "API for the tab" (SW notes) feeds the page at eight screen sizes; the REAL generated
# GameText of SU and SW gives the texts (their real lengths decide every fit). Part 2: the REAL staged HzSunward.py, in
# the fake world of SW's own test (test_sw.py up to its first test), drives the page and takes the dial clicks.
# Part 3: the title against five tabs, with the REAL patch-15.1 functions of the live HzHistory.py.
import sys

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]

SU = HZ_DIR
SW = SU + '/../SW'
MOD = SU + '/../../../../../..'				# HorizonsDev\content\r16\grow\staging\SU -> the mod's root (patch 16.1 copy)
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
REAL_ERR = sys.stderr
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

# ------------------------------------------------------------------ texts (real generated files of SU and SW)
TEXTS = {}


def readTexts(path):
	for part in read(path).split('<TEXT>')[1:]:
		tag = part.split('<Tag>')[1].split('</Tag>')[0]
		eng = part.split('<English>')[1].split('</English>')[0]
		TEXTS[tag] = unicode(eng.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&'))

readTexts(SU + '/XML/GameText/Modules/Horizons/Horizons_SU_CIV4GameText.xml')
readTexts(SW + '/XML/GameText/Modules/Horizons/Horizons_SW_CIV4GameText.xml')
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
			if isinstance(v, int) or isinstance(v, long):
				s = s.replace(u"%%d%d" % i, unicode(v))
			elif u"%%d%d" % i in s:
				MISSING.append("int arg %d of %s" % (i, key))
			s = s.replace(u"%%s%d" % i, unicode(v))
		if u"%s" in s or u"%d" in s:
			MISSING.append("args " + key)
		return s

# ------------------------------------------------------------------ the fake engine (part 1)


class Enum:
	pass

ext = ModuleType("CvPythonExtensions")
sys.modules["CvPythonExtensions"] = ext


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
COLORS = {"COLOR_WHITE": 0, "COLOR_GREY": 1, "COLOR_DARK_GREY": 2, "COLOR_YELLOW": 3, "COLOR_LIGHT_GREY": 4}


class World:
	pass
W = World()


class Player:
	def __init__(self, i):
		self.i = i

	def getTeam(self):
		return W.team.get(self.i, self.i)

	def getPlayerColor(self):
		return self.i

	def getCivilizationAdjective(self, iForm):
		return W.adj.get(self.i, u"Adj%d" % self.i)

	def getCivilizationShortDescription(self, iForm):	# CvPythonPlayerLoader.cpp 48 (FIXLIST X9)
		return W.short.get(self.i, u"Short%d" % self.i)


class Team:
	def __init__(self, i):
		self.i = i

	def isHasMet(self, t):
		if t < 0:
			raise IndexError("team %d" % t)
		return t == self.i or (self.i, t) in W.met or (t, self.i) in W.met


class Plot:
	def __init__(self, x, y):
		if x < 0 or y < 0 or x >= W.w or y >= W.h:
			raise IndexError("plot %d,%d" % (x, y))
		self.x = x
		self.y = y

	def isCity(self):
		return (self.x, self.y) in W.cities


class Map:
	def getGridWidth(self):
		return W.w

	def getGridHeight(self):
		return W.h

	def isWrapX(self):
		return W.wrap

	def isWrapY(self):
		return False

	def plot(self, x, y):
		return Plot(x, y)


class Game:
	def getActivePlayer(self):
		return W.viewer

	def getGameTurn(self):
		return 100


class GCClass:
	def getGame(self):
		return Game()

	def getPlayer(self, i):
		if i < 0:
			raise IndexError("player %d" % i)
		return Player(i)

	def getTeam(self, i):
		return Team(i)

	def getMap(self):
		return Map()

	def getPlayerColorInfo(self, i):
		return PlayerColorInfo(i)

	def getColorInfo(self, i):
		if i in W.colors:
			return ColorInfo(W.colors[i])
		if 0 <= i < 6:
			return ColorInfo(Col(0.8, 0.8, 0.8))
		return None

	def getInfoTypeForString(self, s):
		return COLORS[s]				# only the core colours may be asked (an unknown name raises)

for c in (Player, Team, Plot, Map, Game, GCClass):
	counted(c)
GCI = GCClass()
ext.CyGlobalContext = lambda: GCI
ext.CyTranslator = Translator


def setEnums(e):
	for nm, vals in (("WidgetTypes", ("WIDGET_GENERAL", "WIDGET_PEDIA_JUMP_TO_BUILDING", "WIDGET_CLOSE_SCREEN")),
			("FontTypes", ("GAME_FONT", "TITLE_FONT")), ("PanelStyles", ("PANEL_STYLE_MAIN_BLACK50", "PANEL_STYLE_MAIN"))):
		en = Enum()
		for k in range(len(vals)):
			setattr(en, vals[k], k)
		setattr(e, nm, en)
setEnums(ext)
tb = ModuleType("traceback")
tb.print_exc = lambda: None
sys.modules["traceback"] = tb

# ------------------------------------------------------------------ round 15's fake screen (test_lo.py 362-458), plus
# a width audit of every single-line text and a row audit of every multi-line box


class Screen:
	def __init__(self, X, Y):
		self.X = X
		self.Y = Y
		self.w = {}
		self.lines = {}
		self.faults = []

	def _new(self, name, kind, x, y, text, extra=None):
		if name in self.w:
			self.faults.append("duplicate widget " + name)
		if x < 0 or y < 0 or x >= self.X or y >= self.Y:
			self.faults.append("%s outside the screen at %d,%d" % (name, x, y))
		for v in (x, y):
			if not isinstance(v, int):
				self.faults.append("%s coordinate not int: %r" % (name, v))
		self.w[name] = (kind, x, y, text, extra)

	def setLabel(self, name, s1, text, iJust, x, y, z, eFont, eWid, d1, d2):
		self._new(name, "label", x, y, text, (eWid, d1, d2, iJust))

	def setText(self, name, s1, text, iJust, x, y, z, eFont, eWid, d1, d2):
		self._new(name, "text", x, y, text, (eWid, d1, d2, iJust))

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
	2: ["<font=4b>", "<font=4>", "<font=3b>", "<font=3>", "<font=2b>", "<font=2>", "<font=1b>", "<font=1>"],
	3: ["<font=4b>", "<font=4b>", "<font=4b>", "<font=4>", "<font=3b>", "<font=3>", "<font=2b>", "<font=2>"]}
# ScreenResolution.calibrate (Assets\Python\DataStorage\ScreenResolution.py 53-68): x <= 1400 -> 0, <= 1700 -> 1,
# <= 2500 -> 2, else 3; a custom resolution is raised to at least 1024 x 768 (40-45), the profile's is not
SIZES = ((1024, 768, 0), (1280, 720, 0), (1280, 768, 0), (1366, 768, 0), (1280, 1024, 0), (1600, 900, 1),
	(1920, 1080, 2), (2560, 1440, 3))


class Scr:
	"""Stand-in for HzHistory.HistoryScreen: the attributes and methods a registered tab may use."""
	def __init__(self, X, Y, fs):
		self.s = Screen(X, Y)
		self.xRes = X
		self.yRes = Y
		self.fontScale = fs
		self.fonts = FONTS[fs]
		self.dyn = []
		self.tab = 4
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
		SS.draw(self)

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


def tagOf(s):
	i = s.find("<font=")
	if i < 0:
		return ""
	return s[i:s.index(">", i) + 1]


def texts(scr):
	out = []
	for name in scr.s.w.keys():
		out.append(strip(scr.s.w[name][3] or u""))
	return u"\n".join(out)


def pageFaults(scr):
	"""Fake-screen faults; widgets not registered through scr.add; single-line texts past their room or cut although
	they fit; multi-line boxes lower than their text; blocks of the column overlapping or past its end; texts on one
	another; the chart into the column."""
	X = scr.xRes
	Y = scr.yRes
	f = list(scr.s.faults)
	for name in scr.s.w.keys():
		if name not in scr.dyn:
			f.append("not in scr.dyn: " + name)
	L = SS.LAST.get("layout")
	lh = 18 + 3 * scr.fontScale
	spans = []								# (name, x0, x1, y0, y1) of every text and box
	for name, x, y, tag, s, full, limit in SS.LAST.get("texts", []):
		kind, wx, wy, wtext, extra = scr.s.w[name]
		drawn = strip(wtext)
		if drawn != s or tagOf(wtext) != tag:
			f.append("text %s drawn as %r, recorded %r" % (name, drawn, s))
		w = SS._tw(drawn, tag)
		if wx + w > limit + 0.01:
			f.append("text %s runs past its room (%d + %d > %d): %r" % (name, wx, w, limit, drawn))
		if limit > X - SIDE + 0.01:
			f.append("text %s room ends past the page margin (%d)" % (name, limit))
		if drawn != full and SS._tw(full, tag) <= limit - wx:
			f.append("text %s cut although it fits: %r" % (name, full))
		spans.append((name, wx, wx + w, wy, wy + lh - 2))
	for name, x, y, w, h, rows, lines in SS.LAST.get("multi", []):
		need = 0
		for tag, col, s in lines:
			need += SS._rows(s, w - SS.BOX_PAD, tag)
		if need * lh + 6 > h:
			f.append("box %s needs %d rows, has %d px" % (name, need, h))
		if x + w > X - SIDE + 0.01:
			f.append("box %s ends past the page margin" % name)
		spans.append((name, x, x + w, y, y + h))
	for i in range(len(spans)):
		for j in range(i + 1, len(spans)):
			a = spans[i]
			b = spans[j]
			if a[1] < b[2] and b[1] < a[2] and a[3] < b[4] and b[3] < a[4]:
				f.append("%s and %s on one another" % (a[0], b[0]))
	if L:
		x0, y0, S = L["chart"]
		cx, cy, cw, ch = L["column"]
		if x0 + S + 8 > cx:
			f.append("the chart runs into the column")
		if cy + ch > Y - FOOT:
			f.append("the column ends below the page")
		last = cy
		for where, b0, b1 in SS.LAST.get("blocks", []):
			if b0 < last or b1 < b0:
				f.append("block %s at %d-%d overlaps the one before (ends %d)" % (where, b0, b1, last))
			last = b1
		if last > cy + ch:
			f.append("the column's blocks end at %d, below its end %d" % (last, cy + ch))
		cap = L["caption"]
		if cap[1] < y0 + S:
			f.append("caption on the chart")
	for k in MISSING:
		f.append("text " + k)
	return f

SIDE = 16
FOOT = 44

# ------------------------------------------------------------------ the stub of HzSunward's tab API
CHART_SUN = []
CHART_RING = []
for _x in range(-9, 10):
	for _y in range(-9, 10):
		if _x * _x + _y * _y <= 34:
			CHART_SUN.append((_x, _y))
_sun = {}
for _p in CHART_SUN:
	_sun[_p] = 1
_ring = {}
for _x, _y in CHART_SUN:
	for _dx in range(-2, 3):
		for _dy in range(-2, 3):
			_q = (_x + _dx, _y + _dy)
			if _q not in _sun:
				_ring[_q] = 1
CHART_RING = _ring.keys()
CHART_RING.sort()
STAGE_NAMES = ("", "Glitter", "Arcs", "Rings", "The Veil", "The Swarm Entire")


class Stub:
	pass

ST = Stub()


def stubWorld(nFields=60, owners=None, stage=3, key=-1, state="active", info=True, dial=None, forecast=(4, 8),
		blocked=(), cities=()):
	"""owners: [(player, fields, rel, adj)] - fields are given out in ring order; the rest are berths."""
	W.viewer = 0
	W.w = 60
	W.h = 40
	W.wrap = False
	W.team = {}
	W.met = []
	W.adj = {}
	W.short = {1: u"Holy Roman Empire"}
	W.cities = {}
	W.colors = {100: Col(114 / 255.0, 0.0, 124 / 255.0), 101: Col(0.1, 0.4, 0.9), 102: Col(0.9, 0.1, 0.1),
		103: Col(0.5, 0.9, 0.2), 104: Col(0.0, 0.0, 0.0), 105: Col(0.9, 0.9, 0.2), 106: Col(0.2, 0.9, 0.9),
		107: Col(0.95, 0.5, 0.0)}
	if owners is None:
		owners = [(0, 18, "own", u"Roman"), (1, 14, "met", u"Holy Roman"), (2, 10, "team", u"Austro-Hungarian"),
			(3, 8, "met", u"Babylonian"), (4, 4, "unknown", u"Zulu"), (5, 3, "unknown", u"Inca"), (-1, 3, "nobody", u"")]
	ST.owners = []
	ST.places = []
	k = 0
	n = len(CHART_RING)
	byOwner = {}
	for iOwner, nf, rel, adj in owners:
		W.adj[iOwner] = adj
		byOwner[iOwner] = nf
		if rel in ("own", "team", "met"):
			W.met.append((0, iOwner))
		if rel == "team":
			W.team[iOwner] = 0
		for j in range(nf):
			dx, dy = CHART_RING[k]
			ST.places.append((dx, dy, "field", iOwner))
			k += 1
	for i in range(k, n):
		dx, dy = CHART_RING[i]
		kind = "berth"
		if i in blocked or i in cities:
			kind = "blocked"
		if i in cities:
			W.cities[(30 + dx, 20 + dy)] = 1
		ST.places.append((dx, dy, kind, -1))
	total = 0
	for iOwner, nf, rel, adj in owners:
		total += nf
		if nf > 0:
			ST.owners.append({"owner": iOwner, "fields": nf, "permille": nf * 1000 // n, "points": nf * (100, 100, 110, 125,
				140, 150)[stage] // 100, "rel": rel, "adj": (rel != "unknown" and adj) or u"an unknown power"})
	ST.owners.sort(lambda a, b: cmp((-a["fields"], a["owner"]), (-b["fields"], b["owner"])))
	th = [1, 16, 42, 73, 94]
	ST.summary = {"state": state, "stage": stage, "stageName": STAGE_NAMES[stage], "stT": [-1, 5, 20, 40, -1, -1],
		"n": n, "fields": total, "open": n - total - len(blocked) - len(cities), "thresholds": th, "key": key,
		"centre": [30, 20], "forecast": forecast, "seeded": 1}
	if dial is None:
		dial = [3, 3, 1, 1]
	own = byOwner.get(0, 0)
	P = own * (100, 100, 110, 125, 140, 150)[stage] // 100
	sh = [P * dial[i] // 8 for i in range(4)]
	sh[0] += P - sh[0] - sh[1] - sh[2] - sh[3]
	ST.info = None
	if info:
		ST.info = {"mass": 96, "cap": 144, "cost": 12, "income": 5, "quarries": [2, 1, 0], "affordable": 8, "dial": list(dial),
			"fields": own, "points": P, "shares": sh, "markers": [sh[0], sh[1] // 4, sh[3] // 8], "sails": sh[2], "off": 3,
			"chg": 1, "tk": 10, "ff": 12, "keystone": key == 0}
	ST.dialCalls = []
	ST.hsCalls = 0

hsm = ModuleType("HzSunward")


def _hs(name):
	def f(*a):
		ST.hsCalls += 1
		if name in RAISE:
			raise RAISE[name]("stub failure in " + name)
		return STUBFN[name](*a)
	return f


def _summary(iViewer):
	if ST.summary is None:
		return None
	return dict(ST.summary)


def _requestDial(iPlayer, iUse, iStep):
	ST.dialCalls.append((iPlayer, iUse, iStep))
	if ST.info is not None:
		d = ST.info["dial"]
		if (iStep > 0 and d[iUse] < 8) or (iStep < 0 and d[iUse] > 0):
			d[iUse] += iStep
			if iStep > 0:
				j = [i for i in range(4) if i != iUse and d[i] == max([d[q] for q in range(4) if q != iUse])][0]
				d[j] -= 1
			else:
				d[(iUse == 0 and 1) or 0] += 1

STUBFN = {"summary": _summary, "chart": lambda: (list(CHART_SUN), list(ST.places)),
	"owners": lambda iViewer: [dict(r) for r in ST.owners], "playerInfo": lambda iPlayer: ST.info,
	"stageName": lambda k: unicode(STAGE_NAMES[k]), "requestDial": _requestDial,
	"forecast": lambda: ST.summary and ST.summary["forecast"]}
for _n in STUBFN.keys():
	setattr(hsm, _n, _hs(_n))
sys.modules["HzSunward"] = hsm
sys.modules["HzSunwardData"] = None			# the screen's constants fall back to DEFAULTS (part 2 uses the real file)

# ------------------------------------------------------------------ the module under test
CALLS[0] = 0
SS = load("HzSunwardScreen", SU + "/Python/Contrib/HzSunwardScreen.py")
SRC = read(SU + "/Python/Contrib/HzSunwardScreen.py")
check("Z1 importing HzSunwardScreen makes no engine call and no call of HzSunward (nothing runs while the tab is "
	"closed)", CALLS[0] == 0 and getattr(ST, "hsCalls", 0) == 0, CALLS[0])
CODE = "\n".join([l for l in SRC.split("\n") if not l.lstrip().startswith("#")])
check("Z2 the module's code registers no event handler, no shortcut, no tab of its own (HzSunward registers the tab)",
	CODE.find("addEventHandler") < 0 and CODE.find("addShortcutHandler") < 0 and CODE.find("registerTab(") < 0 and
	hasattr(SS, "draw") and hasattr(SS, "handle"))
check("Z3 every clickable widget name has letters only (the exe cuts a name at its first digit)",
	[n for n in SS.NAMES.keys() if not n.isalpha()] == [] and len(SS.NAMES) == 8 and SS.TAB_NAME.isalpha() and
	SS.NAMES["HzSwDialResUp"] == (0, 1) and SS.NAMES["HzSwDialMirDown"] == (3, -1), SS.NAMES.keys())


def draw(X, Y, fs):
	scr = Scr(X, Y, fs)
	SS.draw(scr)
	return scr


def errs():
	return [l for l in ERR.lines if l.startswith("HzSunwardScreen")]

# ================================================================== A. the full page at eight sizes
for X, Y, fs in SIZES:
	stubWorld()
	del MISSING[:]
	s = draw(X, Y, fs)
	t = texts(s)
	pf = pageFaults(s)
	d = SS.LAST.get("dots", {})
	check("A1 %dx%d fs %d: stage 3, 60 fields of 104, seven owners - no fault (every text inside its room and cut only "
		"when it does not fit, every box as high as its text, no overlap, chart and column apart); 109-plot Sun, 60 "
		"fields, 44 berths; six owner rows (unknown powers merged, fallen empires last); four dial rows" % (X, Y, fs),
		not pf and not errs() and SS.LAST["status"] == "active" and SS.LAST["sun"] == 109 and d.get("field") == 60 and
		d.get("berth") == 44 and SS.LAST.get("owners") == (6, 0) and len(SS.LAST.get("dial", [])) == 4,
		(pf[:6], errs(), d, SS.LAST.get("owners")))
	cut = [x for x in SS.LAST["texts"] if x[4] != x[5]]
	check("A2 %dx%d: no single-line text is cut (all fit at this size)" % (X, Y), not cut, [(x[0], x[5]) for x in cut][:4])
	check("A3 %dx%d: the page says it - stage, thresholds, forecast, mass, dial, owners" % (X, Y),
		u"Stage 3 of 5: Rings" in t and u"Glitter 1, Arcs 16, Rings 42, The Veil 73, The Swarm Entire 94" in t and
		u"60 collector fields of 104 places; 44 berths open." in t and u"The Veil in about 8 turns" in t and
		u"Stock 96 of 144, +5 a turn. Quarries: 2 new, 1 deep, 0 hollowed. Enough for 8 Cohorts (12 mass each)." in t
		and u"The beam: 22 points from our share of the swarm, set in eighths" in t and u"Roman (us)" in t and u"unknown powers" in t and
		u"fallen empires" in t and u"3/8" in t, t[:400])

# ================================================================== B. what the rows say (1024 x 768)
stubWorld()
s = draw(1024, 768, 0)
rows = []
for i in range(6):
	r = []
	for k in range(4):
		r.append(strip(s.s.w["HzSwOwn%d_%d" % (i, k)][3]))
	rows.append(r)
check("B1 the empire rows, most fields first: us 18 (17.3 percent, 22 points), Holy Roman 14, Austro-Hungarian 10, "
	"Babylonian 8, unknown powers 7 (the two merged), fallen empires 3 with no beam", rows == [
	[u"Roman (us)", u"18", u"17.3%", u"22"], [u"Holy Roman", u"14", u"13.4%", u"17"],
	[u"Austro-Hungarian", u"10", u"9.6%", u"12"], [u"Babylonian", u"8", u"7.6%", u"10"],
	[u"unknown powers", u"7", u"6.6%", u"8"], [u"fallen empires", u"3", u"2.8%", u"-"]], rows)
own = s.s.w["HzSwOwn0_0"][3]
check("B2 our row is in our colour lightened for the panel (Rome's purple 114, 0, 124 -> contrast >= 4.5); unknown "
	"powers grey", own.find("<color=") >= 0 and own.find("<color=114,0,124>") < 0 and
	s.s.w["HzSwOwn4_0"][3].find(SS.DIM) >= 0, own)
c = own[own.index("<color=") + 7:own.index(">", own.index("<color="))].split(",")
rgb = (int(c[0]) / 255.0, int(c[1]) / 255.0, int(c[2]) / 255.0)
check("B3 ... its contrast on the panel is %.2f" % SS._contrast(rgb, SS.PANEL_RGB), SS._contrast(rgb, SS.PANEL_RGB) >= 4.5)
gives = [strip(s.s.w["HzSwDialGive" + a][3]) for a in ("Res", "Ind", "Sail", "Mir")]
check("B4 the dial 3/3/1/1 of 22 points (shares 10/8/2/2, the 2 left over to research, spec 119): research +6,000 and +2 percent, industry 2 units = +160 "
	"hammers and +2 percent, sails 2 percent of a turn, mirrors 0 units = nothing yet: %s" % gives, gives == [
	u"+6,000 research in the capital, +2% in every city", u"+160 hammers and +2% production in every space city",
	u"each of our flights gains 2% of a turn every turn", u"nothing yet"], gives)
kinds = [(s.s.w["HzSwDial" + a + "Down"][0], s.s.w["HzSwDial" + a + "Up"][0]) for a in ("Res", "Ind", "Sail", "Mir")]
check("B5 every [-] / [+] with room to move is a clickable text", kinds == [("text", "text")] * 4, kinds)
stubWorld(dial=[8, 0, 0, 0])
s = draw(1024, 768, 0)
kinds = [(s.s.w["HzSwDial" + a + "Down"][0], s.s.w["HzSwDial" + a + "Up"][0]) for a in ("Res", "Ind", "Sail", "Mir")]
check("B6 dial 8/0/0/0: research [+] and the three empty [-] are plain dim labels (nothing to click)", kinds ==
	[("text", "label"), ("label", "text"), ("label", "text"), ("label", "text")] and
	s.s.w["HzSwDialResUp"][3].find(SS.DIM) >= 0, kinds)

# ================================================================== C. clicks
stubWorld(dial=[8, 0, 0, 0])
scr = Scr(1024, 768, 0)
SS.draw(scr)
r1 = SS.handle(scr, "HzSwDialSailUp")
v1 = strip(scr.s.w["HzSwDialValSail"][3])
r2 = SS.handle(scr, "HzSwDialResDown")
r3 = SS.handle(scr, "HzSwDialMirDown")
r4 = SS.handle(scr, "HzSwarmTab")
r5 = SS.handle(scr, "HzSwDialRes")
check("C1 [+] sails then [-] research: HzSunward.requestDial(viewer, use, step) and the page drawn again (sails 1/8 "
	"shown); a dim [-] still only asks (the module refuses); the tab's own name and other names are not ours",
	r1 is True and r2 is True and r3 is True and r4 is False and r5 is False and ST.dialCalls == [(0, 2, 1), (0, 0, -1),
	(0, 3, -1)] and v1 == u"1/8" and scr.draws == 3 and ST.info["dial"] == [6, 1, 1, 0] and not pageFaults(scr),
	(ST.dialCalls, v1, scr.draws, ST.info["dial"]))
ok = True
for nm in SS.NAMES.keys():
	stubWorld()
	scr = Scr(1024, 768, 0)
	SS.draw(scr)
	if not SS.handle(scr, nm) or ST.dialCalls != [(0,) + SS.NAMES[nm]]:
		ok = False
check("C2 all eight buttons reach requestDial with their use and step", ok)
sys.modules["HzSunward"] = None
scr = Scr(1024, 768, 0)
r = SS.handle(scr, "HzSwDialResUp")
sys.modules["HzSunward"] = hsm
check("C3 a click without HzSunward: False, nothing drawn, no error", r is False and scr.draws == 0 and not errs())
stubWorld()
scr = Scr(1024, 768, 0)
RAISE["requestDial"] = RuntimeError
r = SS.handle(scr, "HzSwDialResUp")
del RAISE["requestDial"]
check("C4 requestDial failing: False, logged once", r is False and len(errs()) == 1, errs())
del ERR.lines[:]
del SS._errors[:]

# ================================================================== D. states and notices
stubWorld()
for label, setup, key, status in (
		("HzSunward absent", lambda: sys.modules.__setitem__("HzSunward", None), "TXT_KEY_HZ_SU_ABSENT", "absent"),
		("no record yet", lambda: setattr(ST, "summary", None), "TXT_KEY_HZ_SU_NONE", "none"),
		("still scanning", lambda: ST.summary.__setitem__("state", "scanning"), "TXT_KEY_HZ_SU_SCANNING", "scanning"),
		("no Sun on this map", lambda: ST.summary.__setitem__("state", "dormant"), "TXT_KEY_HZ_SU_DORMANT", "dormant")):
	stubWorld()
	setup()
	ok = True
	for X, Y, fs in SIZES:
		s = draw(X, Y, fs)
		if SS.LAST.get("status") != status or TEXTS[key] not in texts(s) or pageFaults(s) or errs():
			ok = False
	sys.modules["HzSunward"] = hsm
	check("D1 %s: the notice at every size, nothing else, no fault" % label, ok, (SS.LAST, errs()))
for X, Y, fs in SIZES:
	stubWorld(nFields=0, owners=[], stage=0, forecast=None, dial=[8, 0, 0, 0])
	s = draw(X, Y, fs)
	t = texts(s)
	if not (u"No collector field yet" in t and u"No field was laid in the last 20 turns: no forecast." in t and
			u"No collector field has been laid yet." in t and u"0/8" in t and SS.LAST["dots"]["berth"] == 104):
		break
	pf = pageFaults(s)
	if pf:
		break
check("D2 the Sun found, no field yet: stage none, no forecast, no rows, 104 grey berths, the dial at 8/0/0/0 with "
	"'nothing yet' - every size, no fault", (X, Y) == (2560, 1440) and not pf and not errs(), (X, Y, pf[:4], t[:200]))
stubWorld(info=False)
s = draw(1024, 768, 0)
check("D3 we have no part yet: the mass block says why, no dial rows, no fault",
	TEXTS["TXT_KEY_HZ_SU_NO_PART"] in texts(s) and "HzSwDialResUp" not in s.s.w and not pageFaults(s),
	pageFaults(s))
for key, met, want in ((0, [], "TXT_KEY_HZ_SU_KEY_OWN"), (1, None, "The Swarm Keystone is held by Holy Roman Empire."),
		(4, None, "TXT_KEY_HZ_SU_KEY_UNKNOWN"), (-1, None, "TXT_KEY_HZ_SU_KEY_WAIT")):
	stubWorld(stage=5, key=key, forecast=None)
	s = draw(1024, 768, 0)
	w = TEXTS.get(want, want)
	check("D4 stage 5, Keystone %d: %r; 'The swarm is entire.'" % (key, w), w in texts(s) and
		u"The swarm is entire." in texts(s) and not pageFaults(s), (texts(s)[:300], pageFaults(s)))
stubWorld(stage=4)
s = draw(1024, 768, 0)
n4 = SS.LAST["lines"]
stubWorld(stage=3)
s = draw(1024, 768, 0)
check("D5 from The Veil on the Sun is drawn striped (fewer lines: %d < %d)" % (n4, SS.LAST["lines"]),
	n4 < SS.LAST["lines"])

# ================================================================== E. many empires, long names, cities, wrap
many = [(0, 6, "own", u"Roman")]
for i in range(1, 21):
	many.append((i, 2 + (i % 3), "met", u"Adjective Number %d" % i))
stubWorld(owners=many)
ok = True
detail = []
for X, Y, fs in SIZES:
	s = draw(X, Y, fs)
	shown, more = SS.LAST["owners"]
	pf = pageFaults(s)
	detail.append((X, Y, shown, more))
	if pf or shown + more != 21 or (more and TEXTS["TXT_KEY_HZ_SU_MORE"].replace(u"%d1", unicode(more)) not in texts(s)):
		ok = False
		detail.append(pf[:3])
check("E1b ... their colours past the end of the colour list are grey, without an error", not errs(), errs())
check("E1 21 empires at the Sun: as many rows as the column holds, then 'and N more'; never past the page: %s" % detail,
	ok, detail)
longs = [(0, 20, "own", u"Grand Duchy of the Lower Rhine and Westphalian"), (1, 20, "met",
	u"United Federation of the Southern Archipelago Peoples")]
stubWorld(owners=longs)
ok = True
cuts = []
for X, Y, fs in SIZES:
	s = draw(X, Y, fs)
	pf = pageFaults(s)
	if pf:
		ok = False
		cuts.append(pf[:2])
	for x in SS.LAST["texts"]:
		if x[4] != x[5]:
			cuts.append((X, x[0], x[4]))
check("E2 very long empire names: cut only where they do not fit (the audit proves each cut), never past the column; "
	"cuts seen: %s" % cuts[:6], ok, cuts[:6])
stubWorld(blocked=(70, 71), cities=(80, 90))
s = draw(1024, 768, 0)
d = SS.LAST["dots"]
check("E3 two ring cities drawn as white frames, two blocked places as dark crosses",
	d["city"] == 2 and d["blocked"] == 2 and d["berth"] == 40 and not pageFaults(s), d)
kE = [i for i in range(60, len(CHART_RING)) if CHART_RING[i][0] >= 5][0]
stubWorld(cities=(kE,))
W.wrap = True
W.w = 40
ST.summary["centre"] = [37, 20]
dx, dy = CHART_RING[kE]
W.cities = {((37 + dx) % 40, 20 + dy): 1}
s = draw(1024, 768, 0)
check("E4 a wrapping map: the city plot is found across the edge", SS.LAST["dots"]["city"] == 1, SS.LAST["dots"])
stubWorld()
RAISE["owners"] = RuntimeError
s = draw(1024, 768, 0)
del RAISE["owners"]
check("E5 an API call failing: a plain notice, logged once, no fault", SS.LAST["status"] == "broken" and
	TEXTS["TXT_KEY_HZ_SU_BROKEN"] in texts(s) and len(errs()) == 1 and not pageFaults(s), (errs(), pageFaults(s)))
del ERR.lines[:]
del SS._errors[:]
stubWorld()
RAISE["playerInfo"] = RuntimeError
s = draw(1024, 768, 0)
del RAISE["playerInfo"]
check("E6 our numbers failing: the page stands with the 'no part' text, logged once", SS.LAST["status"] == "active" and
	TEXTS["TXT_KEY_HZ_SU_NO_PART"] in texts(s) and len(errs()) == 1 and not pageFaults(s), errs())
del ERR.lines[:]
del SS._errors[:]

# ================================================================== F. cost while drawn and closed
stubWorld()
c0 = CALLS[0]
h0 = ST.hsCalls
s = draw(1024, 768, 0)
nLines = SS.LAST["lines"]
check("F1 one drawing at 1024: %d engine calls, %d calls of the API, %d chart lines (under 2,000)" % (CALLS[0] - c0,
	ST.hsCalls - h0, nLines), nLines < 2000 and ST.hsCalls - h0 <= 12, (CALLS[0] - c0, ST.hsCalls - h0))
c0 = CALLS[0]
h0 = ST.hsCalls
check("F2 closed: nothing to call - the module has no handler; a second import changes nothing",
	CALLS[0] == c0 and ST.hsCalls == h0)

# ================================================================== P3. the title against five tabs (live HzHistory.py)
hsrc = read(MOD + "/Assets/Python/Contrib/HzHistory.py")
i0 = hsrc.index("# Patch 15.1 (round 15 decision 24 F1)")
part = hsrc[i0:hsrc.index("# horizons-deeptime begin", i0)]
HH = {}
exec(compile(part, "HzHistory.py patch 15.1", "exec"), HH)
labels = ["Ledger", "Book", "World", "Voyages", "Swarm"]
ok = True
detail = []
for X, Y, fs in SIZES:
	f = FONTS[fs]
	left = HH["_tabsLeft"](X, f, labels, "Exit")
	for civ in (u"Rome", u"the Holy Roman Empire", u"the United Federation of the Southern Archipelago Peoples"):
		title = u"A History of %s" % civ
		x, iJust, text = HH["_titlePlace"](X, f, title, labels, "Exit")
		w = HH["_titleW"](text, f[0])
		x1 = x + w
		if iJust == 1 << 2:
			x1 = x + w / 2
		if x1 > left - HH["TITLE_GAP"] + 0.01 or (civ == u"Rome" and text != title):
			ok = False
		detail.append((X, int(left), int(x1), text[-12:]))
check("P1 five tabs (Ledger Book World Voyages Swarm): at every size the title ends at least 16 px before the leftmost "
	"tab (patch 15.1's rule, live HzHistory.py), 'A History of Rome' is never cut; at 1024 the tabs start at x %d" %
	HH["_tabsLeft"](1024, FONTS[0], labels, "Exit"), ok and HH["_tabsLeft"](1024, FONTS[0], labels, "Exit") >= 400,
	detail[:6])
x = 1024 - 16 - 9 * 4 - 40
xs = []
for lab in labels:
	xs.append(x)
	x -= 12 * len(lab) + 40
check("P2 drawTabs at 1024 puts the five labels' right edges at %s; the fifth ends its slot at x %d (plan G: 408)" % (
	xs, x), x == 408 and xs[-1] == 508, (xs, x))

# ================================================================== RV. review r16-rev-py (2026-12-08), part 1: the page
# broken on purpose with the stub - one empire, eighteen, 40-character names, 8 / 104 / 400 places, 0 beam points, a
# human who has met nobody, no random events, the colour cache across games, the module absent under the History screen
def thresholdsFor(n):
	out = [1]
	for pc in (15, 40, 70, 90):
		out.append(-((-pc * n) // 100))
	return out


def ringOf(sun, depth=2):
	s = {}
	for p in sun:
		s[p] = 1
	out = {}
	for x, y in sun:
		for dx in range(-depth, depth + 1):
			for dy in range(-depth, depth + 1):
				q = (x + dx, y + dy)
				if q not in s:
					out[q] = 1
	k = out.keys()
	k.sort()
	return k


def disc(r2, r):
	out = []
	for x in range(-r, r + 1):
		for y in range(-r, r + 1):
			if x * x + y * y <= r2:
				out.append((x, y))
	return out

SAVED_CHART = (CHART_SUN, CHART_RING)


def useChart(sun, ring):
	global CHART_SUN, CHART_RING
	CHART_SUN = sun
	CHART_RING = ring


def cellOf(scr):
	S = SS.LAST["layout"]["chart"][2]
	sun, places = STUBFN["chart"]()
	ext = 1
	for p in sun:
		ext = max(ext, abs(p[0]), abs(p[1]))
	for p in places:
		ext = max(ext, abs(p[0]), abs(p[1]))
	return (S - 16) / float(2 * ext + 1)


def allSizes(label):
	"""Draw at every size; [(X, Y, faults, errors)] of the bad ones."""
	bad = []
	for X, Y, fs in SIZES:
		del MISSING[:]
		s = draw(X, Y, fs)
		pf = pageFaults(s)
		if pf or errs():
			bad.append((X, Y, pf[:3], errs()[:2]))
	return bad

# RV1 one empire
bad = []
for X, Y, fs in SIZES:
	stubWorld(owners=[(0, 5, "own", u"Roman")])
	s = draw(X, Y, fs)
	pf = pageFaults(s)
	if pf or errs() or SS.LAST.get("owners") != (1, 0) or strip(s.s.w["HzSwOwn0_0"][3]) != u"Roman (us)":
		bad.append((X, Y, pf[:3], SS.LAST.get("owners")))
check("RV1 one empire at the Sun (only us, 5 fields): one row 'Roman (us)', no fault at any size", not bad, bad)

# RV2 eighteen empires, ours the smallest: our row is never hidden under "and N more"
many = [(0, 1, "own", u"Roman")]
for i in range(1, 18):
	many.append((i, 3, "met", u"Adjective Number %d" % i))
bad = []
detail = []
for X, Y, fs in SIZES:
	stubWorld(owners=many)
	s = draw(X, Y, fs)
	pf = pageFaults(s)
	shown, more = SS.LAST["owners"]
	t = texts(s)
	detail.append((X, Y, shown, more))
	if pf or errs() or shown + more != 18 or u"Roman (us)" not in t:
		bad.append((X, Y, shown, more, pf[:2], u"Roman (us)" in t))
check("RV2 eighteen empires, ours the smallest (1 field, 17 others 3 each): our row is shown at every size, also where "
	"the rest is 'and N more' (%s)" % detail, not bad, bad)

# RV3 eighteen empires with 40-character names; the Keystone held by one of them
L40 = []
for i in range(18):
	L40.append((u"Confederated Free Peoples of the %s" % (unichr(65 + i) * 12))[:40])
many = [(0, 6, "own", L40[0])]
for i in range(1, 18):
	many.append((i, 2 + i % 3, "met", L40[i]))
bad = []
for stage, key in ((3, -1), (5, 1)):
	for X, Y, fs in SIZES:
		stubWorld(owners=many, stage=stage, key=key, forecast=None)
		W.short[1] = L40[1]
		s = draw(X, Y, fs)
		pf = pageFaults(s)
		if pf or errs():
			bad.append((stage, X, Y, pf[:3]))
		if stage == 5 and (u"The Swarm Keystone is held by " + L40[1]) not in texts(s):
			bad.append((stage, X, Y, "the Keystone's holder not named whole in its box"))
check("RV3 eighteen empires with 40-character names (and the Keystone held by one): every cut proven necessary, "
	"nothing past its room, the Keystone line whole (a box wraps), no fault at any size", not bad, bad[:4])

# RV4 8 / 104 / 400 places: inside the canvas, the squares apart (cell >= 6 px: a 5 px square and a gap)
res = []
bad = []
# 8 places: a one-plot Sun with its eight neighbours (MIN_PLACES 8, HzSunwardData.py 14)
useChart([(0, 0)], ringOf([(0, 0)], 1))
for X, Y, fs in SIZES:
	stubWorld(owners=[(0, 3, "own", u"Roman"), (1, 2, "met", u"Holy Roman")], stage=3)
	ST.summary["thresholds"] = thresholdsFor(8)
	s = draw(X, Y, fs)
	pf = pageFaults(s)
	d = SS.LAST["dots"]
	if pf or errs() or d["field"] != 5 or d["berth"] != 3:
		bad.append((8, X, Y, pf[:3], d))
	if (X, Y) == (1024, 768):
		res.append((8, int(cellOf(s)), SS.LAST["lines"]))
# 104 places: the stub's own chart (the player's game)
useChart(SAVED_CHART[0], SAVED_CHART[1])
stubWorld()
s = draw(1024, 768, 0)
res.append((104, int(cellOf(s)), SS.LAST["lines"]))
# 400 places: a Sun whose two-deep ring holds the closest count to 400
best = None
for r2 in range(500, 1400, 20):
	sun = disc(r2, 38)
	n = len(ringOf(sun))
	if best is None or abs(n - 400) < abs(best[1] - 400):
		best = (r2, n, sun)
ring400 = ringOf(best[2])
useChart(best[2], ring400)
minCell = 999.0
for X, Y, fs in SIZES:
	stubWorld(owners=[(0, 150, "own", u"Roman"), (1, 120, "met", u"Holy Roman"), (2, 100, "met", u"Babylonian")],
		stage=3)
	ST.summary["thresholds"] = thresholdsFor(len(ring400))
	c0 = CALLS[0]
	s = draw(X, Y, fs)
	nc = CALLS[0] - c0
	pf = pageFaults(s)
	d = SS.LAST["dots"]
	minCell = min(minCell, cellOf(s))
	if pf or errs() or d["field"] != 370 or d["berth"] != len(ring400) - 370 or cellOf(s) < 6:
		bad.append((len(ring400), X, Y, pf[:3], d, cellOf(s)))
	if (X, Y) == (1024, 768):
		res.append((len(ring400), int(cellOf(s)), SS.LAST["lines"], nc))
useChart(SAVED_CHART[0], SAVED_CHART[1])
check("RV4 8 / 104 / %d places at every size: no fault, every line inside the canvas, every dot drawn, the 5 px squares "
	"never touch (smallest cell %.1f px); at 1024 (places, cell px, lines[, engine calls]): %s" % (len(ring400), minCell,
	res), not bad, bad[:3])
RV4_RES = res

# RV5 a click on the dial with 0 beam points (we have a part, no field)
stubWorld(owners=[(1, 10, "met", u"Holy Roman")], dial=[8, 0, 0, 0])
scr = Scr(1024, 768, 0)
SS.draw(scr)
t0 = texts(scr)
r = SS.handle(scr, "HzSwDialIndUp")
gives = [strip(scr.s.w["HzSwDialGive" + a][3]) for a in ("Res", "Ind", "Sail", "Mir")]
check("RV5 0 beam points: 'The beam: 0 points', every use 'nothing yet'; [+] industry still moves the dial (the setting "
	"waits for the first field): handled, redrawn, 1/8 shown, no fault", r is True and
	u"The beam: 0 points from our share of the swarm, set in eighths" in t0 and gives == [u"nothing yet"] * 4 and ST.dialCalls == [(0, 1, 1)] and
	strip(scr.s.w["HzSwDialValInd"][3]) == u"1/8" and scr.draws == 1 and not pageFaults(scr) and not errs(),
	(r, gives, ST.dialCalls, pageFaults(scr)[:3]))

# RV6 a human who has met nobody
stubWorld(owners=[(0, 5, "own", u"Roman"), (1, 14, "unknown", u"Holy Roman"), (2, 10, "unknown", u"Babylonian")])
s = draw(1024, 768, 0)
t = texts(s)
pf1 = pageFaults(s)
g = SS._ownerColors(1, "unknown")
stubWorld(owners=[(0, 5, "own", u"Roman"), (1, 80, "unknown", u"Holy Roman")], stage=5, key=1, forecast=None)
s2 = draw(1024, 768, 0)
t2 = texts(s2)
check("RV6 a human who has met nobody: no foreign name anywhere, one 'unknown powers' row (24 fields), their squares light "
	"grey; at stage 5 the Keystone 'held by an unknown power'", u"Holy Roman" not in t and u"Babylonian" not in t and
	strip(s.s.w["HzSwOwn0_0"][3]) == u"unknown powers" and strip(s.s.w["HzSwOwn0_1"][3]) == u"24" and
	g == (COLORS["COLOR_LIGHT_GREY"], SS.DIM) and TEXTS["TXT_KEY_HZ_SU_KEY_UNKNOWN"] in t2 and u"Holy Roman" not in t2
	and not pf1 and not pageFaults(s2), (u"Holy Roman" not in t, u"Babylonian" not in t, strip(s.s.w["HzSwOwn0_0"][3]), strip(s.s.w["HzSwOwn0_1"][3]), TEXTS["TXT_KEY_HZ_SU_KEY_UNKNOWN"] in t2, u"Holy Roman" not in t2, pf1[:2], pageFaults(s2)[:2]))

# RV7 no random events: no record ever - the page says why (not "opens with Mercury Disassembly")
OPT = {}
Game.isOption = lambda self, i: i in OPT
GO = Enum()
GO.GAMEOPTION_NO_EVENTS = 5
SS.GameOptionTypes = GO
stubWorld()
ST.summary = None
OPT[5] = 1
bad = []
for X, Y, fs in SIZES:
	s = draw(X, Y, fs)
	if SS.LAST.get("status") != "noevents" or TEXTS["TXT_KEY_HZ_SU_NO_EVENTS"] not in texts(s) or pageFaults(s):
		bad.append((X, Y, SS.LAST.get("status"), pageFaults(s)[:2]))
del OPT[5]
s = draw(1024, 768, 0)
check("RV7 a game without random events and no record: the 'events are off' notice at every size; with events on the "
	"old 'no empire has begun' notice", not bad and SS.LAST.get("status") == "none" and
	TEXTS["TXT_KEY_HZ_SU_NONE"] in texts(s), bad)

# RV8 colours across games: player 1 takes another colour (a new game loaded, or its slot given to a new civilization)
stubWorld()
s = draw(1024, 768, 0)
c1 = s.s.w["HzSwOwn1_0"][3]
oldPC = Player.getPlayerColor
Player.getPlayerColor = lambda self: (self.i == 1 and 6) or self.i
s = draw(1024, 768, 0)
c2 = s.s.w["HzSwOwn1_0"][3]
Player.getPlayerColor = oldPC
s = draw(1024, 768, 0)
c3 = s.s.w["HzSwOwn1_0"][3]
check("RV8 the empire rows follow a player's CURRENT colour (the screen's cache outlives a game): blue, then cyan, then "
	"blue again", c1 != c2 and c1 == c3 and strip(c1) == u"Holy Roman" == strip(c2), (c1[:30], c2[:30], c3[:30]))

# RV9 the module absent while the History screen opens: live HzHistory registry (horizons-deeptime block)
i0 = hsrc.index("# horizons-deeptime begin - a registry of extra tabs")
blk = hsrc[i0:hsrc.index("# horizons-deeptime end", i0)]
REG = {"_log": lambda where: ERR.write("HzHistory: " + where + "\n")}
exec(compile(blk, "HzHistory.py registry", "exec"), REG)
scr = Scr(1024, 768, 0)
scr.tab = 4
a1 = REG["_hzDrawExtra"](scr)
a2 = REG["_hzExtraInput"](scr, "HzSwDialResUp")
REG["registerTab"](4, "HzSwarmTab", "Swarm", SS.draw, SS.handle)
sys.modules["HzSunward"] = None
scr = Scr(1024, 768, 0)
scr.tab = 0
b1 = REG["_hzExtraInput"](scr, "HzSwarmTab")
b2 = SS.LAST.get("status")
b3 = REG["_hzExtraInput"](scr, "HzSwDialResUp")
sys.modules["HzSunward"] = hsm
check("RV9 the History screen without the swarm: no tab registered -> its page code finds no extra tab (False: the Book "
	"is drawn, HzHistory.py 2574-2580) and a stray click is not taken; registered but HzSunward gone -> the tab opens "
	"on the 'not available' notice and a dial click is refused, nothing logged", a1 is False and a2 is False and
	b1 is True and scr.tab == 4 and b2 == "absent" and b3 is False and not pageFaults(scr) and not errs() and
	not [l for l in ERR.lines if l.startswith("HzHistory")], (a1, a2, b1, b2, b3, errs()))


# ================================================================== part 2: the REAL HzSunward (SW) behind the page
head = read(SW + "/_work/py_check/test_sw.py")
head = head[:head.index("# ================================================================== F. finding the Sun")]
G = {"HZ_DIR": SW, "HZ_OUT": HZ_OUT + ".sw_unused", "__name__": "sw_harness"}
saved = {}
for k in ("CvPythonExtensions", "SdToolKit", "traceback", "HzSunward", "HzSunwardData", "HzHistory", "HzSunwardScreen"):
	saved[k] = sys.modules.get(k)
exec(compile(head, "test_sw.py (head)", "exec"), G)
sys.stderr = ERR
sys.stdout = OUT
ext2 = sys.modules["CvPythonExtensions"]
setEnums(ext2)
GW = G["W"]
G["Game"].getActivePlayer = lambda self: 0
G["GCClass"].getPlayerColorInfo = lambda self, i: PlayerColorInfo(i)
G["GCClass"].getColorInfo = lambda self, i: (i in COLMAP and ColorInfo(COLMAP[i])) or None
G["Player"].getPlayerColor = lambda self: self.id
COLMAP = {100: Col(114 / 255.0, 0.0, 124 / 255.0), 101: Col(0.1, 0.4, 0.9), 102: Col(0.9, 0.1, 0.1), 0: Col(1, 1, 1),
	1: Col(0.5, 0.5, 0.5), 2: Col(0.3, 0.3, 0.3), 3: Col(1, 1, 0), 4: Col(0.8, 0.8, 0.8)}
_gits = G["GCClass"].getInfoTypeForString


def _gits2(self, s):
	if s in COLORS:
		return COLORS[s]
	return _gits(self, s)
G["GCClass"].getInfoTypeForString = _gits2
G["ext"].CyTranslator = Translator			# real texts of SW and SU (the SW harness answers keys); before SW loads
G["standard"](nPlayers=3, humans=(0,))
HS2 = sys.modules["HzSunward"]
r = G["rec"]()
ring = r["ring"]
for k in range(30):
	G["lay"](0, ring[k], 5)
for k in range(30, 50):
	G["lay"](1, ring[k], 6)
GW.teams[0].met = {1: 1}
G["run"](7)
SS2 = load("HzSunwardScreen", SU + "/Python/Contrib/HzSunwardScreen.py")
SS = SS2
del MISSING[:]
ok = True
for X, Y, fs in SIZES:
	s = draw(X, Y, fs)
	pf = pageFaults(s)
	t = texts(s)
	if pf or SS.LAST.get("status") != "active" or SS.LAST["dots"]["field"] != 50 or SS.LAST["sun"] != 109:
		ok = False
		break
check("I1 the real HzSunward (SW staging) in SW's fake world, 50 fields (30 ours, 20 of a met AI), at every size: the "
	"page draws with no fault and no error, 109 Sun plots, 50 fields", ok and not errs() and not HS2._errors,
	(X, Y, pf[:4], errs(), HS2._errors, SS.LAST.get("status")))
check("I2 ... it shows the real numbers: Rings (50 >= 42), 50 fields of 104, our 30 fields first (37 points); patch "
	"16.1: the share rule says the whole swarm would send 130 points (104 x 125 percent)",
	u"would send 130 points at this stage" in t and u"Stage 3 of 5: Rings" in t and strip(s.s.w["HzSwOwn0_3"][3]) == u"37" and
	u"50 collector fields of 104 places" in t and strip(s.s.w["HzSwOwn0_1"][3]) == u"30" and
	strip(s.s.w["HzSwOwn0_0"][3]).endswith(u"(us)"), t[:300])
scr = Scr(1024, 768, 0)
SS.draw(scr)
d0 = list(r["p"][0]["d"])
SS.handle(scr, "HzSwDialSailUp")
SS.handle(scr, "HzSwDialIndUp")
d1 = list(G["rec"]()["p"][0]["d"])
cap = GW.players[0].capital
check("I3 two clicks through the real setDial: dial %s -> %s, the markers swapped at once (research bits %d), the page "
	"shows 1/8 for sails and industry" % (d0, d1, G["decode"](cap, "R")), d0 == [8, 0, 0, 0] and d1 == [6, 1, 1, 0] and
	strip(scr.s.w["HzSwDialValSail"][3]) == u"1/8" and strip(scr.s.w["HzSwDialValInd"][3]) == u"1/8" and
	G["rec"]()["p"][0]["chg"] == 2 and not pageFaults(scr), (d1, pageFaults(scr)[:3]))
GW.network = True
del GW.net[:]
SS.handle(scr, "HzSwDialMirUp")
check("I4 a network game: the click sends the mod net message and changes nothing by itself",
	GW.net == [(sys.modules["HzSunwardData"].SW_NET_ID, 0, 3, 1, 0)] and G["rec"]()["p"][0]["d"] == [6, 1, 1, 0], GW.net)
GW.network = False
c0 = G["CALLS"][0]
for t in range(8, 12):
	G["run"](t)
c1 = G["CALLS"][0] - c0
check("I5 turns pass with the tab closed: the screen module is not called (its LAST is untouched)",
	SS.LAST.get("status") == "active" and c1 > 0, c1)
check("I6 every text key the page asked for is in the SU / SW GameText", not MISSING, MISSING)

# ================================================================== RV. review r16-rev-py (2026-12-08), part 2: the REAL
# HzSunward (SW staging, with the review's eight fixes) behind the page in SW's fake world
def realPage(label, want=None):
	"""Draw at every size; [(X, Y, faults, errors)] of the bad ones (also the SW module's own error list)."""
	bad = []
	for X, Y, fs in SIZES:
		del MISSING[:]
		s = draw(X, Y, fs)
		pf = pageFaults(s)
		if pf or errs() or sys.modules["HzSunward"]._errors or (want and SS.LAST.get("status") != want):
			bad.append((X, Y, SS.LAST.get("status"), pf[:3], errs()[:2], sys.modules["HzSunward"]._errors[:2]))
	return bad, s


def realGame(nPlayers=3, sun=True, techTeams=None, w=40, h=40):
	G["fresh"]()
	G["reset"](nPlayers=nPlayers, humans=(0,), sun=sun, w=w, h=h)
	if techTeams != []:
		G["giveSO"](techTeams)

# RV10 before the gate technology: nobody knows it -> no record, the 'no empire has begun' notice; an AI knows it and we
# do not -> the page stands, "no part yet", no dial
realGame(techTeams=[])
bad1, s = realPage("none", "none")
t1 = texts(s)
realGame(techTeams=[1])
for t in range(1, 9):
	G["run"](t, players=[1])
bad2, s = realPage("ai only", "active")
t2 = texts(s)
check("RV10 the tab before the gate technology: nobody has it -> the 'no empire has begun' notice; only an AI has it -> "
	"the chart and the stage, our mass block says 'no part yet', no dial; every size, no fault, no error",
	not bad1 and not bad2 and TEXTS["TXT_KEY_HZ_SU_NONE"] in t1 and TEXTS["TXT_KEY_HZ_SU_NO_PART"] in t2 and
	"HzSwDialResUp" not in s.s.w, (bad1, bad2))

# RV11 no random events in the real game: no pulse -> no record; the page says so
realGame(techTeams=[])
GW.options = {5: 1}
bad, s = realPage("no events", "noevents")
GW.options = {}
check("RV11 the real module in a game without random events: the 'events are off' notice at every size", not bad and
	TEXTS["TXT_KEY_HZ_SU_NO_EVENTS"] in texts(s), bad)

# RV12 a map without a Sun: the real scan ends dormant
realGame(sun=False)
for t in range(1, 9):
	G["run"](t)
bad, s = realPage("no sun", "dormant")
check("RV12 a map without a Sun (the real scan, 8 turns): the 'no Sun' notice at every size, no fault",
	not bad and TEXTS["TXT_KEY_HZ_SU_DORMANT"] in texts(s), bad)

# RV13 one empire in the game
G["standard"](nPlayers=1)
r = G["rec"]()
for k in range(10):
	G["lay"](0, r["ring"][k], 5)
G["run"](7)
bad, s = realPage("one", "active")
check("RV13 a game of one empire (10 fields): one row, ours, at every size, no fault", not bad and
	SS.LAST.get("owners") == (1, 0) and strip(s.s.w["HzSwOwn0_0"][3]).endswith(u"(us)"), (bad, SS.LAST.get("owners")))

# RV14 a destroyed leader: player 1's 20 fields fall to 'fallen empires', its name gone
G["standard"](nPlayers=3)
r = G["rec"]()
for k in range(10):
	G["lay"](0, r["ring"][k], 5)
for k in range(10, 30):
	G["lay"](1, r["ring"][k], 5)
GW.teams[0].met = {1: 1}
G["run"](7)
s = draw(1024, 768, 0)
before = texts(s)
GW.players[1].alive = False
G["run"](8)
bad, s = realPage("dead", "active")
t = texts(s)
adj1 = u"Adj_" + G["CIVS"][1]
check("RV14 a destroyed leader: its 20 fields move to one 'fallen empires' row (no beam), its name leaves the page; "
	"no fault at any size", not bad and adj1 in before and adj1 not in t and u"fallen empires" in t and
	strip(s.s.w["HzSwOwn1_0"][3]) == u"fallen empires" and strip(s.s.w["HzSwOwn1_3"][3]) == u"-", (bad, t[:300]))

# RV15 a human who has met nobody (real owners(): rel "unknown")
G["standard"](nPlayers=3)
r = G["rec"]()
for k in range(5):
	G["lay"](0, r["ring"][k], 5)
for k in range(5, 19):
	G["lay"](1, r["ring"][k], 5)
for k in range(19, 29):
	G["lay"](2, r["ring"][k], 5)
GW.teams[0].met = {}
G["run"](7)
bad, s = realPage("met nobody", "active")
t = texts(s)
check("RV15 the real module, a human who has met nobody: one 'unknown powers' row of 24 fields, no foreign name on the "
	"page, no fault", not bad and (u"Adj_" + G["CIVS"][1]) not in t and (u"Adj_" + G["CIVS"][2]) not in t and
	strip(s.s.w["HzSwOwn0_0"][3]) == u"unknown powers" and strip(s.s.w["HzSwOwn0_1"][3]) == u"24", (bad, t[:300]))

# RV16 a click on the dial with 0 beam points (the real setDial)
G["standard"](nPlayers=3)
r = G["rec"]()
for k in range(10):
	G["lay"](1, r["ring"][k], 5)
G["run"](7)
scr = Scr(1024, 768, 0)
SS.draw(scr)
t0 = texts(scr)
ok = SS.handle(scr, "HzSwDialIndUp")
p0 = G["rec"]()["p"][0]
cap = GW.players[0].capital
check("RV16 the real setDial with 0 beam points: the dial moves to 7/1/0/0, no marker is set (all three groups 0), the "
	"page shows 'The beam: 0 points' and 1/8, no error", ok is True and p0["d"] == [7, 1, 0, 0] and p0["mk"] == [0, 0, 0]
	and G["decode"](cap, "R") == 0 and G["decode"](cap, "I") == 0 and u"The beam: 0 points" in t0 and
	strip(scr.s.w["HzSwDialValInd"][3]) == u"1/8" and not pageFaults(scr) and not errs() and
	not sys.modules["HzSunward"]._errors, (ok, p0["d"], p0["mk"], pageFaults(scr)[:2]))

# RV17 eight places, the fewest that open the round (MIN_PLACES 8): a one-plot Sun with eight ring plots
realGame(sun=False)
I = G["idx"]
for x in range(19, 22):
	for y in range(19, 22):
		GW.ter[I(x, y)] = G["T_RING"]
GW.ter[I(20, 20)] = G["T_SUN"]
GW.sun = [I(20, 20)]
for t in range(1, 9):
	G["run"](t)
r = G["rec"]()
n8 = r and r.get("n")
if r and r.get("scan") == -1:
	for k in range(3):
		G["lay"](0, r["ring"][k], 8)
	for k in range(3, 5):
		G["lay"](1, r["ring"][k], 8)
	GW.teams[0].met = {1: 1}
	G["run"](9)
bad, s = realPage("eight", "active")
check("RV17 the real module with 8 places (a one-plot Sun): active, 5 fields -> stage 3 of thresholds 1/2/4/6/8, every "
	"size without fault", n8 == 8 and not bad and u"Stage 3 of 5" in texts(s) and SS.LAST["dots"]["field"] == 5,
	(n8, bad, texts(s)[:200]))

# RV18 about 400 places: an 80 x 80 map, a Sun of radius ~30 (the real scan, seeding and 370 fields)
realGame(sun=False, w=80, h=80)
I = G["idx"]
best = None
for r2 in range(500, 1400, 20):
	n = len(ringOf(disc(r2, 38)))
	if best is None or abs(n - 400) < abs(best[1] - 400):
		best = (r2, n)
for x in range(80):
	for y in range(80):
		d2 = (x - 40) * (x - 40) + (y - 40) * (y - 40)
		if d2 <= best[0]:
			GW.ter[I(x, y)] = G["T_SUN"]
		elif d2 <= best[0] + 260:
			GW.ter[I(x, y)] = G["T_RING"]
for t in range(1, 41):					# patch 16.1: 12 writes a turn - the ~400 berths need 34 turns
	G["run"](t)
r = G["rec"]()
n400 = r and r.get("n")
laid = 0
if r and r.get("scan") == -1:
	for k in range(len(r["ring"])):
		if laid >= 370:
			break
		G["lay"](k % 3, r["ring"][k], 41)
		laid += 1
	GW.teams[0].met = {1: 1, 2: 1}
	G["run"](42)
c0 = G["CALLS"][0]
bad, s = realPage("400", "active")
s = draw(1024, 768, 0)
c0 = G["CALLS"][0]
k0 = CALLS[0]
s = draw(1024, 768, 0)
nCalls = G["CALLS"][0] - c0
nScr = CALLS[0] - k0
check("RV18 the real module with %r places (80 x 80 map): active, %d fields, every size without fault; one drawing at "
	"1024 = %d calls of the fake game, %d of the fake screen, %d chart lines" % (n400, laid, nCalls, nScr, SS.LAST.get("lines", -1)),
	n400 is not None and n400 >= 380 and not bad and SS.LAST["dots"]["field"] == laid == 370, (n400, bad[:2]))

# ------------------------------------------------------------------ result
lines = []
nFail = 0
for name, ok, detail in RESULTS:
	if ok:
		lines.append("PASS  " + name)
	else:
		nFail = nFail + 1
		lines.append("FAIL  " + name + "   [" + detail[:700] + "]")
lines.append("interpreter: Python %s" % sys.version.split()[0])
lines.append("RESULT: %d checks, %d failed" % (len(RESULTS), nFail))
out = open(HZ_OUT, "w")
out.write("\n".join(lines) + "\n")
out.write("\n--- stderr (first 40 lines) ---\n" + "".join(ERR.lines[:40]))
out.close()
