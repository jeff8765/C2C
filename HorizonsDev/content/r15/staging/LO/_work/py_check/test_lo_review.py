# Review checks of batch LO (round 15, r15-rev-py, 2026-12-06): HzVoyagesScreen.py against the REAL staged LV ledger.
# Reuses the fake engine, fake screen and helpers of test_lo.py (everything above its "A:" marker is executed here),
# then tries to break the tab: clicks as the exe delivers them (widget name cut at its first digit), 12 ships of 7
# owners, 40-character names, 1024 x 768 / 1280 x 720 / 1366 x 768 / 2560 x 1440 at font scales 0-2 (positions AND
# estimated right edges), turn 0, ledger rows without one of their keys, star Types the data file or the chart does not
# know, what a rival's row and card may show, registration twice and across a reload.
# Run (32-bit PowerShell, the game NOT started):
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <LO>\_work\py_check\run_py24.ps1
#       -Script <LO>\_work\py_check\wrap_lo_review.py -Dir <LO> -Out <LO>\_work\py_check\out_review_py24.txt
import sys

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]

_f = open(HZ_DIR + '/_work/py_check/test_lo.py', 'rb')
_src = _f.read().replace('\r\n', '\n')
_f.close()
_cut = _src.index('# ------------------------------------------------------------------ A:')
exec compile(_src[:_cut], HZ_DIR + '/_work/py_check/test_lo.py', 'exec')
del RESULTS[:]				# test_lo's own Z1 is counted there, not here
# The font scale is a function of the width (ScreenResolution.calibrate, Assets\Python\DataStorage\ScreenResolution.py
# 53-68: x <= 1400 -> 0, <= 1700 -> 1, <= 2500 -> 2, above -> 3 with its own font list); test_lo knows 0-2 only.
FONTS[3] = ["<font=4b>", "<font=4b>", "<font=4b>", "<font=4>", "<font=3b>", "<font=3>", "<font=2b>", "<font=2>"]


def scaleOf(X):
	if X > 2500:
		return 3
	if X > 1700:
		return 2
	if X > 1400:
		return 1
	return 0

# ------------------------------------------------------------------ helpers


def exeCut(name):
	"""What the exe hands to handleInput for a click on a widget: the name cut at its FIRST digit, and that number
	(city governor 2026-11-30, HzHistory.py 62, CvInfoScreen.py 1520-1523)."""
	for i in range(len(name)):
		if name[i].isdigit():
			j = i
			while j < len(name) and name[j].isdigit():
				j += 1
			return name[:i], int(name[i:j])
	return name, -1


def click(scr, widget):
	"""HzHistory.handleInput -> _hzExtraInput(self, name): the tab gets only the cut name."""
	name, iID = exeCut(widget)
	return VS.voyagesInput(scr, name)


def fontIndex(scr, text):
	F = FONTS[scr.fontScale]
	if text.startswith(F[4]):
		return 4
	if text.startswith(F[2]):
		return 2
	return 5


def extents(scr):
	"""Faults of estimated right / bottom edges (the fake screen checks only the top-left corner) and chart label boxes
	outside the canvas."""
	out = []
	X = scr.xRes
	Y = scr.yRes
	lh = 18 + 3 * scr.fontScale
	for name in scr.s.w.keys():
		kind, x, y, text, extra = scr.s.w[name]
		if kind in ("label", "text"):
			t = text or u""
			w = VS._tw(strip(t), scr.fontScale, fontIndex(scr, t))		# patch 15.1: the module's width estimate
			if x + w > X + 0.01 or y + lh > Y:
				out.append("%s right / bottom edge %d,%d off the screen" % (name, int(x + w), y + lh))
		elif kind in ("multi", "panel", "draw"):
			w, h = extra
			if w <= 0 or h <= 0 or x < 0 or y < 0 or x + w > X or y + h > Y:
				out.append("%s box %d,%d %dx%d" % (name, x, y, w, h))
	L = VS.LAST.get("layout")
	if L:
		S = L["chart"][2]
		for b in VS.LAST.get("boxes", []):
			if b[0] < 0 or b[1] < 0 or b[2] > S or b[3] > S:
				out.append("chart box %r outside the %d canvas" % (b, S))
		for k in ("card", "table"):
			for v in L[k]:
				if v < 0:
					out.append("layout %s %r negative" % (k, L[k]))
	return out


def faults(scr, bOverlap=True):
	f = pageFaults(scr) + extents(scr)
	if not bOverlap:
		f = [x for x in f if not x.startswith("chart boxes overlap")]
	return f


def uniq(l):
	out = []
	for x in l:
		if x not in out:
			out.append(x)
	return out


def rowIndex(key):
	return VS._state["rows"].index(key)


def cellsOf(scr, key):
	i = rowIndex(key)
	out = []
	for name in scr.s.w.keys():
		if name == VS.ROW_PREFIX + VS._code(i) or name.startswith("HzLOC%d_" % i) or name == "HzLOGive%d" % i:
			out.append((scr.s.w[name][1], strip(scr.s.w[name][3]), name))
	out.sort()
	return out


def cardText(scr):
	return strip(scr.s.w.get("HzLOCardText", ("", 0, 0, u""))[3])


class StubHV:
	def __init__(self, rows, ships=None):
		self.rows = rows
		self.sh = ships
		self.D = D

	def ledger(self, i):
		return self.rows

	def ships(self):
		if self.sh is None:
			return HV.ships()
		return self.sh

	def stageName(self, n):
		return HV.stageName(n)

	def turnYearText(self, t):
		return HV.turnYearText(t)


def world7(turn=300, end=390):
	"""Seven owners: 0 the viewer, 1 and 4 met, 7 the viewer's team mate, 2 5 6 never met (6 with an orphan ship)."""
	W.turn = turn
	W.end = end
	W.team = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 0}
	W.civ = {0: "CIV_HOME", 1: "CIV_MET", 2: "CIV_HIDDEN", 3: "CIV_DEAD", 4: "CIV_NEW", 5: "CIV_FIVE", 6: "CIV_SIX",
		7: "CIV_MATE"}
	W.civs = ["CIV_HOME", "CIV_MET", "CIV_HIDDEN", "CIV_DEAD", "CIV_NEW", "CIV_FIVE", "CIV_SIX", "CIV_MATE"]
	W.met = [(0, 1), (0, 4)]
	W.colors = {100: Col(0.1, 0.4, 0.9), 101: Col(0.0, 0.0, 0.0), 102: Col(0.9, 0.1, 0.1), 104: Col(0.9, 0.9, 0.2),
		105: Col(0.2, 0.8, 0.6), 106: Col(0.6, 0.2, 0.8), 107: Col(0.3, 0.3, 0.9)}
	HV.resetCaches()


def rec7():
	return {"v": 1, "t0": 1, "old": [], "gone": [], "p": {
		0: part("CIV_HOME", 0, {"ALPHA_CENTAURI": entry(200, 25, 1, 4), "LALANDE_21185": entry(270, 20, 1, 2)}),
		1: part("CIV_MET", 1, {"EPSILON_ERIDANI": entry(250, 42, 2, 1), "ROSS_128": entry(240, 20, 2, 2)}),
		2: part("CIV_HIDDEN", 2, {"TEEGARDENS_STAR": entry(260, 42, 2), "GLIESE_1061": entry(200, 28, 2, 4)}),
		4: part("CIV_NEW", 4, {"TAU_CETI": entry(230, 40, 2, 1), "BARNARDS_STAR": entry(280, 30, 1)}),
		5: part("CIV_FIVE", 5, {"WOLF_1061": entry(290, 34, 2)}),
		6: part("CIV_SIX", 6, {"GLIESE_1002": entry(220, 38, 2, 4), "LUYTENS_STAR": entry(210, 29, 2, 4, o=280)}),
		7: part("CIV_MATE", 0, {"TRAPPIST_1": entry(150, 97, 5, 1)}),
	}}

def colTag(c):
	return u"<color=%d,%d,%d>" % (int(c.r * 255), int(c.g * 255), int(c.b * 255))
world7()
UNMET = (u"Adj_CIV_HIDDEN", u"Adj_CIV_FIVE", u"Adj_CIV_SIX", colTag(W.colors[102]), colTag(W.colors[105]),
	colTag(W.colors[106]))


def raw(scr):
	return u"\n".join([scr.s.w[n][3] or u"" for n in scr.s.w.keys()])

# ------------------------------------------------------------------ R1-R3: clicks as the exe delivers them
world()
SD["rec"] = rec12()
VS._state["sel"] = None
scr = Scr(1024, 768, 0)
scr.drawPage()
rowsKeys = list(VS._state["rows"])
okRows = 0
for i in range(len(rowsKeys)):
	VS._state["sel"] = None
	scr.drawPage()
	r = click(scr, VS.ROW_PREFIX + VS._code(i))
	if r is True and VS.LAST.get("card") == rowsKeys[i]:
		okRows += 1
check("R1 a click on each of the 12 rows, its name cut by the exe at the first digit, opens that row's card",
	okRows == 12 and len(rowsKeys) == 12, (okRows, rowsKeys))
VS._state["sel"] = None
scr.drawPage()
starKeys = list(VS._state["stars"])
okStars = 0
for i in range(len(starKeys)):
	VS._state["sel"] = None
	scr.drawPage()
	r = click(scr, VS.STAR_PREFIX + VS._code(i))
	if r is True and VS.LAST.get("card") == starKeys[i]:
		okStars += 1
check("R2 a click on each of the 12 star labels (exe-cut name) opens that star's card", okStars == 12 and
	len(starKeys) == 12, okStars)
VS._state["sel"] = None
scr.drawPage()
bad = []
for name in scr.s.w.keys():
	kind, x, y, text, extra = scr.s.w[name]
	if kind == "text" and extra[0] == ext.WidgetTypes.WIDGET_GENERAL:
		for ch in name:
			if ch.isdigit():
				bad.append(name)
				break
check("R3 no clickable widget of the page (WIDGET_GENERAL text) has a digit in its name; the old form 'HzLORow3' "
	"arrives as 'HzLORow' and is ignored (False)", not bad and VS.voyagesInput(scr, "HzLORow") is False and
	exeCut(VS.TAB_NAME)[0] == VS.TAB_NAME, bad)
okCode = True
for i in range(0, 800):
	c = VS._code(i)
	if VS._index(c) != i or exeCut("HzLORow" + c)[0] != "HzLORow" + c:
		okCode = False
check("R4 the letter index codes 0-799 and back, never cut by the exe; lower case / digits / empty refused",
	okCode and VS._index("a") == -1 and VS._index("") == -1 and VS._index("A1") == -1)

# ------------------------------------------------------------------ R5-R9: 12 ships of 7 owners, what rivals see
world7()
SD["rec"] = rec7()
VS._state["sel"] = None
s = draw(1024, 768, 0)
L7 = HV.ledger(0)
rel = {}
for r in L7:
	rel[r["key"]] = r
owners = {}
for r in L7:
	owners[r["owner"]] = 1
t7 = texts(s)
rw = raw(s)
check("R5 12 ships of 7 owners (own, 2 met, a team mate, 3 never met): 12 rows, 12 dots, no fault, no edge off the page",
	len(L7) == 12 and len(owners) == 7 and VS.LAST.get("rows") == 12 and VS.LAST.get("ships") == 12 and
	not faults(s), (len(L7), owners.keys(), faults(s)[:5]))
leak = [u for u in UNMET if u in rw]
check("R6 nothing of the three unmet owners on the page: no adjective, no player colour; the met ones and the team "
	"mate named", not leak and u"Adj_CIV_MET" in t7 and u"Adj_CIV_NEW" in t7 and u"Adj_CIV_MATE" in t7, leak)
bad = []
nMetNext = 0
for r in L7:
	if r["rel"] == "own":
		continue
	c = cellsOf(s, r["key"])
	texts7 = [t for x, t, n in c]
	if r["rel"] in ("met", "team") and r["next"] is not None and r["stage"] >= 1:
		nMetNext += 1
	if texts7[5] != u"-" or texts7[6] != u"-" or [n for x, t, n in c if n.startswith("HzLOGive")]:
		bad.append((r["key"], texts7))
	if r["rel"] == "unknown":
		if not texts7[1].startswith(u"an unknown") or not (texts7[4].startswith(u"under way") or
				texts7[4] == u"no word reaches us") or not (texts7[3].endswith(u"?") or texts7[3].startswith(u"after")):
			bad.append((r["key"], texts7))
check("R7 rivals' rows: never the next word nor what the colony gives (no pedia widget), also for met rivals and the "
	"team mate whose next word is due (%d such rows); unknown powers: 'an unknown power', no stage name, arrival '?'"
	% nMetNext, not bad and nMetNext >= 2, bad)
cardsBad = []
for r in L7:
	if r["rel"] == "own":
		continue
	VS._state["sel"] = None
	scr = Scr(1024, 768, 0)
	scr.drawPage()
	click(scr, VS.ROW_PREFIX + VS._code(rowIndex(r["key"])))
	c = cardText(scr)
	if u"turns from now" in c or u"Word from" in c or u"is due in" in c:
		cardsBad.append((r["key"], "stage timer or own stage text", c[-200:]))
	for u in UNMET:
		if u in c:
			cardsBad.append((r["key"], u))
	if r["rel"] == "unknown" and u"Those who sent this ship are gone" in c:
		cardsBad.append((r["key"], "the end of an unmet power", c[-200:]))
check("R8 rivals' cards: no stage timer, no own-stage text, nothing of an unmet owner - not even that it is gone (the "
	"orphan line of an unknown power's ship)", not cardsBad and rel["LUYTENS_STAR"]["orphan"] == 1 and
	rel["LUYTENS_STAR"]["rel"] == "unknown", cardsBad)
VS._state["sel"] = None
body = VS.popupText()
check("R9 the Alt Ctrl V popup of the same world: 12 lines, nothing of the unmet owners", len(body.split(u"\n")) == 14 and
	not [u for u in UNMET if u in body], body[:300])

# ------------------------------------------------------------------ R10: every size and font scale, summary and cards
SIZES2 = []
for X, Y in ((1024, 768), (1280, 720), (1366, 768), (1440, 900), (1600, 900), (1680, 1050), (1920, 1080), (2560, 1080),
		(2560, 1440), (3840, 2160)):
	SIZES2.append((X, Y, scaleOf(X)))
allBad = []
nDraw = 0
for X, Y, fs in SIZES2:
	VS._state["sel"] = None
	scr = Scr(X, Y, fs)
	scr.drawPage()
	nDraw += 1
	for x in faults(scr):
		allBad.append((X, Y, fs, "summary", x))
	for i in range(12):
		VS._state["sel"] = None
		scr.drawPage()
		click(scr, VS.ROW_PREFIX + VS._code(i))
		nDraw += 1
		if VS.LAST.get("card") is None:
			allBad.append((X, Y, fs, i, "no card"))
		for x in faults(scr):
			allBad.append((X, Y, fs, i, x))
VS._state["sel"] = None
check("R10 %d drawings (10 screen sizes at the font scale the game gives them, summary + each card, 12 ships of 7 owners): no negative or off-screen "
	"position, no estimated right / bottom edge past the screen, chart labels inside the canvas" % nDraw,
	not allBad, (allBad[:3], uniq([(a[0], a[1], a[3]) for a in allBad])))

# ------------------------------------------------------------------ R11: names of 40 characters
world7()
W.civ[1] = "M" * 36				# adjective "Adj_" + 36 = 40 characters
SD["rec"] = rec7()
HV.resetCaches()
L40 = HV.ledger(0)
longShips = []
for sh in HV.ships():
	d = dict(sh)
	d["star"] = (sh["star"] + u" of the forty-character name test").ljust(40, u"x")[:40]
	longShips.append(d)
longRows = []
for r in L40:
	d = dict(r)
	d["star"] = (r["star"] + u" of the forty-character name test").ljust(40, u"x")[:40]
	longRows.append(d)
realHV = sys.modules["HzVoyages"]
sys.modules["HzVoyages"] = StubHV(longRows, longShips)
bad40 = []
forced = []
for X, Y, fs in ((1024, 768, 0), (2560, 1440, 3), (1366, 768, 0)):
	VS._state["sel"] = None
	scr = Scr(X, Y, fs)
	scr.drawPage()
	forced.append(VS.LAST.get("forced"))
	for x in faults(scr, False):
		bad40.append((X, Y, x))

	click(scr, VS.ROW_PREFIX + VS._code(0))
	for x in faults(scr, False):
		bad40.append((X, Y, "card", x))
sys.modules["HzVoyages"] = realHV
check("R11 40-character star names and owner adjective: every cell inside its column, every star label inside the "
	"canvas (labels forced onto others: %r - legible overlap only at such lengths), no edge off the screen" % forced,
	not bad40, bad40[:6])

# ------------------------------------------------------------------ R12: turn 0
world7(0, 0)
SD["rec"] = {"v": 1, "t0": 0, "old": [], "gone": [], "p": {0: part("CIV_HOME", 0, {"ALPHA_CENTAURI": entry(0, 25, 1)}),
	1: part("CIV_MET", 1, {"TAU_CETI": entry(0, 40, 2)})}}
VS._state["sel"] = None
del ERR.lines[:]
s0 = draw(1024, 768, 0)
t0 = texts(s0)
VS._state["sel"] = "ALPHA_CENTAURI"
s0c = draw(1024, 768, 0)
VS._state["sel"] = None
check("R12 turn 0 (ships launched on turn 0, no end turn known): two rows 'under way 0%', card drawn, "
	"popup text, no error, no fault", VS.LAST.get("card") == "ALPHA_CENTAURI" and t0.count(u"under way 0%") == 2 and
	u"AD 2000" in t0 and u"after the" not in t0 and not faults(s0) and not faults(s0c) and not errs() and
	VS.popupText().count(u"\n") == 3, (t0[:200], faults(s0), errs()))
SD["rec"] = None
s0n = draw(1024, 768, 0)
check("R13 turn 0 without a ledger: the empty text, no fault", TEXTS["TXT_KEY_HZ_LO_EMPTY"] in texts(s0n) and
	not faults(s0n), faults(s0n))

# ------------------------------------------------------------------ R14-R15: ledger rows without one of their keys
world()
SD["rec"] = rec12()
base = HV.ledger(0)
broken = []
for k in ("star", "ly", "adj", "owner", "rel", "progress", "stage", "next", "news", "years", "team", "orphan", "kind",
		"L", "arrive", "key"):
	rows = []
	for r in base:
		d = dict(r)
		if r["key"] in ("LALANDE_21185", "EPSILON_ERIDANI", "TEEGARDENS_STAR") and k in d:
			del d[k]
		rows.append(d)
	sys.modules["HzVoyages"] = StubHV(rows)
	want = 12
	if k in ("L", "arrive", "key"):
		want = 9
	for sel in ("LALANDE_21185", "EPSILON_ERIDANI", "TEEGARDENS_STAR", None):
		VS._state["sel"] = sel
		scr = Scr(1024, 768, 0)
		scr.drawPage()
		tt = texts(scr)
		if TEXTS["TXT_KEY_HZ_LO_BROKEN"] in tt or VS.LAST.get("rows") != want or faults(scr):
			broken.append((k, sel, VS.LAST.get("rows"), faults(scr)[:2]))
		if "HzLOSummary" not in scr.s.w and "HzLOCardText" not in scr.s.w:
			broken.append((k, sel, "neither card nor summary"))
	try:
		VS.popupText()
	except:
		broken.append((k, "popup raised"))
sys.modules["HzVoyages"] = realHV
VS._state["sel"] = None
check("R14 a ledger row (own / met / unknown) without any one of 16 keys: the page, its card or summary and the popup "
	"still draw - never the 'could not be drawn' notice; rows without L / arrive / key left out", not broken,
	broken[:6])
rows = [dict(r) for r in base]
for d in rows:
	if d["key"] == "EPSILON_ERIDANI":
		del d["rel"]
sys.modules["HzVoyages"] = StubHV(rows)
s = draw(1024, 768, 0)
c = [t for x, t, n in cellsOf(s, "EPSILON_ERIDANI")]
sys.modules["HzVoyages"] = realHV
check("R15 a row without its relation fails closed: shown as an unknown power's (owner '?', no stage name, grey)",
	c[1] == u"?" and c[4] != u"Landfall" and u"Adj_CIV_MET" not in u"".join(c), c)

# ------------------------------------------------------------------ R16-R18: star Types the data file / the chart do not know
world()
rec = rec12()
rec["p"][0]["ships"]["SIRIUS"] = entry(290, 20, 1)
SD["rec"] = rec
del ERR.lines[:]
s = draw(1024, 768, 0)
check("R16 a stored entry for a star the data file does not know: left out by the ledger, the 12 others drawn, no error",
	VS.LAST.get("rows") == 12 and VS.LAST.get("ships") == 12 and not errs() and not faults(s), (errs(), faults(s)))
SD["rec"] = rec12()
rows = [dict(r) for r in HV.ledger(0)]
for d in rows:
	if d["key"] == "WOLF_1061":
		d["key"] = "SIRIUS"
		d["star"] = u"Sirius"
sys.modules["HzVoyages"] = StubHV(rows)
VS._state["sel"] = None
scr = Scr(1024, 768, 0)
scr.drawPage()
nShips = VS.LAST.get("ships")
ok = click(scr, VS.ROW_PREFIX + VS._code(rowIndex("SIRIUS")))
check("R17 a ledger row whose star is in neither the data file nor the chart: its row drawn, no dot, a click on it "
	"opens nothing and breaks nothing", nShips == 11 and ok is True and VS.LAST.get("card") is None and
	not faults(scr) and u"Sirius" in texts(scr), (nShips, ok, VS.LAST.get("card"), faults(scr)))
shipsX = []
for sh in HV.ships():
	shipsX.append(sh)
	if sh["key"] == "LALANDE_21185":
		d = dict(sh)
		d["key"] = "SIRIUS"
		d["star"] = u"Sirius"
		shipsX.append(d)
sys.modules["HzVoyages"] = StubHV(rows, shipsX)
del MISSING[:]
VS._state["sel"] = None
scr = Scr(1024, 768, 0)
scr.drawPage()
nStars = VS.LAST.get("stars")
click(scr, VS.ROW_PREFIX + VS._code(rowIndex("SIRIUS")))
c = cardText(scr)
sys.modules["HzVoyages"] = realHV
VS._state["sel"] = None
check("R18 a 13th star in a later data file but not in the chart's table: not drawn on the chart, its card opens with "
	"its name and no raw text key", nStars == 12 and VS.LAST.get("card") == "SIRIUS" and u"Sirius" in c and
	u"TXT_KEY" not in c and not faults(scr), (nStars, VS.LAST.get("card"), c[:200]))

# ------------------------------------------------------------------ R19-R22: registration, reload, nothing while closed
iu = ModuleType("InputUtil")


class KS:
	def __init__(self, s):
		self.s = s

	def __hash__(self):
		return hash(self.s)

	def __eq__(self, o):
		return isinstance(o, KS) and o.s == self.s

iu.stringToKeystrokes = lambda s: (KS(s),)
sys.modules["InputUtil"] = iu


class BugEM:
	"""BugEventManager's shortcut table (BugEventManager.py 267-283) and addEventHandler."""
	def __init__(self):
		self.shortcuts = {}
		self.errors = []
		self.ev = []

	def addShortcutHandler(self, keys, handler):
		for k in iu.stringToKeystrokes(keys):
			if k in self.shortcuts:
				self.errors.append(k.s)
			else:
				self.shortcuts[k] = handler

	def addEventHandler(self, ev, fn):
		self.ev.append(ev)

hh = ModuleType("HzHistory")
hh.EXTRA_TABS = []
hh.FACT_SOURCES = []


def _registerTab(code, name, label, draw, handle):		# HzHistory.py 2361-2366
	for t in hh.EXTRA_TABS:
		if t[0] == code:
			hh.EXTRA_TABS.remove(t)
			break
	hh.EXTRA_TABS.append((code, name, label, draw, handle))


def _registerFacts(fn):								# HzHistory.py 2367-2369
	if fn not in hh.FACT_SOURCES:
		hh.FACT_SOURCES.append(fn)
hh.registerTab = _registerTab
hh.registerFacts = _registerFacts
hh.EXTRA_TABS.append((2, "HzHistTabWorld", u"World", None, None))		# round 13's World tab is there already
sys.modules["HzHistory"] = hh
cres = ModuleType("HzCrescendo")
cres._RULES = {"landfall": lambda *a: False}
sys.modules["HzCrescendo"] = cres
em = BugEM()
HV.HzVoyages(em)
VS.register(em)
HV, VS = freshModules()					# a Python reload: new module objects, the History registry kept
sys.modules["HzHistory"] = hh
sys.modules["HzCrescendo"] = cres
em2 = BugEM()
HV.HzVoyages(em2)
codes = [t[0] for t in hh.EXTRA_TABS]
check("R19 LV's class + register twice and again after a reload: one Voyages tab (code 3) beside the World tab, "
	"holding the NEW module's page and input; one Book source", codes == [2, 3] and
	hh.EXTRA_TABS[1][3] is VS.voyagesPage and hh.EXTRA_TABS[1][4] is VS.voyagesInput and len(hh.FACT_SOURCES) == 1 and
	hh.FACT_SOURCES[0] is HV.voyagesFacts and not em.shortcuts and not em2.shortcuts, (codes, len(hh.FACT_SOURCES)))
sys.modules["HzHistory"] = None
em3 = BugEM()
VS.register(em3)
VS.register(em3)
oldHandler = em3.shortcuts.values()[0]
HV, VS = freshModules()
VS.register(em3)
check("R20 without the History registry: Alt Ctrl V bound once; a second register and one after a reload raise no "
	"'already assigned' and leave the NEW module's handler bound", len(em3.shortcuts) == 1 and not em3.errors and
	em3.shortcuts.values()[0] is VS.onHotKey and oldHandler is not VS.onHotKey, (em3.errors, em3.shortcuts))
em4 = BugEM()
other = lambda a: 0
em4.shortcuts[KS("Alt Ctrl V")] = other
VS.register(em4)
check("R21 Alt Ctrl V already taken by another module: left to it, no error", em4.shortcuts.values()[0] is other and
	not em4.errors)
CALLS[0] = 0
HV, VS = freshModules()
nImport = CALLS[0]
sys.modules["HzHistory"] = hh
em5 = BugEM()
CALLS[0] = 0
VS.register(em5)
check("R22 nothing runs while the tab is closed: importing makes no engine call, register only reads the tab's label "
	"(one call) and adds no event handler", nImport == 0 and CALLS[0] == 1 and not em5.ev and not em5.shortcuts,
	(nImport, CALLS[0], em5.ev))
del sys.modules["HzHistory"]

# ------------------------------------------------------------------ R23: the source uses only proven screen calls / widgets
_f = open(HZ_DIR + '/Python/Contrib/HzVoyagesScreen.py', 'rb')
code = _f.read()
_f.close()


def idents(text, prefix):
	out = {}
	parts = text.split(prefix)
	for p in parts[1:]:
		n = ""
		for ch in p:
			if ch.isalnum() or ch == "_":
				n += ch
			else:
				break
		out[n] = 1
	return out.keys()

wid = [w for w in idents(code, "WidgetTypes.") if w]
scrCalls = [c for c in idents(code, "screen.") if c]
PROVEN = ("setText", "setLabel", "addMultilineText", "addPanel", "addDrawControl", "addLineGFC")
check("R23 the module uses only WIDGET_GENERAL and WIDGET_PEDIA_JUMP_TO_BUILDING and only screen calls with live "
	"uses (HzHistory, HzDeepTime, CvInfoScreen, CvMainInterface)", [w for w in wid if w not in
	("WIDGET_GENERAL", "WIDGET_PEDIA_JUMP_TO_BUILDING")] == [] and [c for c in scrCalls if c not in PROVEN] == [],
	(wid, scrCalls))

# ------------------------------------------------------------------ R24: the cost of one drawing
world7()
SD["rec"] = rec7()
cost = []
for X, Y in ((1024, 768), (2560, 1440)):
	VS._state["sel"] = None
	scr = Scr(X, Y, scaleOf(X))
	CALLS[0] = 0
	scr.drawPage()
	n1 = CALLS[0]
	CALLS[0] = 0
	click(scr, VS.ROW_PREFIX + VS._code(0))
	cost.append((X, n1, CALLS[0], len(scr.s.lines.get("HzLOChart", []))))
check("R24 the cost of a drawing, 12 ships (width, calls for the page, calls for a click with its card, chart lines): "
	"%r - paid only on opening the tab and on a click" % cost, max([c[1] for c in cost] + [c[2] for c in cost]) < 1500,
	cost)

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
