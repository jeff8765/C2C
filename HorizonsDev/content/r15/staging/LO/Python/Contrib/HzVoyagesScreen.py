## HzVoyagesScreen.py - Horizons pack, round 15 "The Long Voyages", batch LO: the Voyages tab of the History screen.
##
## Installed as Assets\Python\Contrib\HzVoyagesScreen.py. Registered by batch LV: HzVoyages.__init__ calls
## register(eventManager) when this file exists (R15\INTERFACE_CHANGES_R15.md). register() adds tab code 3 through
## HzHistory.registerTab (round 13's run-time registry, HzHistory.py 2358-2401); without that registry it binds Alt Ctrl V
## to a plain text popup with the same table. Specification: R15\PYTHON_SPEC_R15.md section 9, CONTENT_PLAN_R15.md
## sections A ("What rivals see") and D; notes with the facts used: R15\staging\LO\_work\notes_LO.md.
##
## What the tab shows: left, a chart of the near sky (the Sun in the middle, rings at 5, 10 and 15 light years, the
## twelve target stars at their real right ascension and true distance, TRAPPIST-1 on the rim), each known ship a dot on
## its line at the share of the way covered, in its owner's colour; right (or below at narrow widths), one row per ship
## the viewer may know, and a card per star (a click on a row or a star name). Once the viewer's team has completed the
## project Atlas of the Daughter Worlds, each card lists its star's planets as known on Earth in 2026 (PLANETS) and a
## star label adds its count of confirmed planets where the longer label fits.
## Read only: the ledger is read through HzVoyages.ledger(iViewer) and the API of LV notes section 4; this module
## writes nothing to the game or the save. NOTHING RUNS WHILE THE TAB IS CLOSED: no event handler, no cache filled at
## import; everything is read when the page is drawn.
## Defensive: every entry point catches its own exceptions, logs the first failure of each to PythonErr.log and draws
## a plain notice instead (HzVoyages absent, ledger unreadable, an engine call failing).
## Python 2.4 (the game's interpreter): no conditional expressions, no "with", no any() / all(), no str.format.

import sys
import math
from CvPythonExtensions import *

GC = CyGlobalContext()

# ---------------------------------------------------------------------------------------------------------- constants
TAB_CODE = 3					# HzHistory tab codes: 0 Book, 1 Ledger, 2 World (round 13), 3 Voyages
TAB_NAME = "HzHistTabVoyages"	# widget name of the tab label (PYTHON_SPEC_R15 9)
TAB_LABEL = "Voyages"			# fallback when the text key cannot be read at registration time
HOTKEY = "Alt Ctrl V"			# only without HzHistory.registerTab (Alt Ctrl H and Alt Ctrl F are taken)
PLATE_ART = "INTERFACE_HZ_LO_SKY_CHART"	# art define of the chart's background plate (Horizons_LO_CIV4ArtDefines_Interface.xml)
RIM_LY = 17.5					# light years at the chart's rim; a star farther away is drawn ON the rim with its distance
RINGS = (5, 10, 15)				# distance rings, light years
RING_SEGMENTS = 48				# straight lines per ring
MAX_ROWS = 12					# table rows drawn (one ship per star: never more than twelve in a normal game)
WIDE = 1400						# from this screen width on, the table stands right of the chart; below it, under it
MIN_CHART = 340					# smallest chart (px) under the table; a shorter screen of 1200 px or more goes side by side

# The twelve stars' places on the sky: J2000 right ascension and declination in degrees, from the Starbox templates of
# their Wikipedia articles (fetched 2026-12-06 by _work\fetch_stars.py, table _work\stars_LO.tsv; Hipparcos 2007 for
# Alpha Centauri A and Epsilon Eridani, Gaia DR3 / EDR3 for the others). Distances are the ledger's (the live texts').
STARS = {
	"ALPHA_CENTAURI": (219.9021, -60.8340),
	"BARNARDS_STAR": (269.4521, 4.6934),
	"EPSILON_ERIDANI": (53.2327, -9.4583),
	"ROSS_128": (176.9350, 0.8046),
	"TAU_CETI": (26.0170, -15.9375),
	"TEEGARDENS_STAR": (43.2537, 16.8813),
	"LALANDE_21185": (165.8341, 35.9699),
	"GLIESE_1061": (53.9990, -44.5127),
	"LUYTENS_STAR": (111.8521, 5.2258),
	"WOLF_1061": (247.5752, -12.6626),
	"GLIESE_1002": (1.6796, -7.5379),
	"TRAPPIST_1": (346.6224, -5.0414),
}

# Table columns: (text key of the header, share of the table width in per cent)
COLUMNS = (
	("TXT_KEY_HZ_LO_COL_STAR", 20),
	("TXT_KEY_HZ_LO_COL_OWNER", 14),
	("TXT_KEY_HZ_LO_COL_LAUNCHED", 10),
	("TXT_KEY_HZ_LO_COL_ARRIVAL", 13),
	("TXT_KEY_HZ_LO_COL_STAGE", 13),
	("TXT_KEY_HZ_LO_COL_NEXT", 13),
	("TXT_KEY_HZ_LO_COL_GIVES", 17),
)

KNOWN = ("own", "team", "met")	# the relations (HzVoyages.ledger "rel") whose owner the viewer knows

# The team project "Atlas of the Daughter Worlds" (batch LW, Horizons_LW_CIV4ProjectInfo.xml): once the VIEWER'S TEAM has
# completed it, every star's card lists the planets below and a star label adds its count of confirmed planets where it
# fits. Read only while the tab is drawn: CyTeam.getProjectCount (CyTeamInterface.cpp 146 -> CyTeam.cpp 607 ->
# CvTeam::getProjectCount, CvTeam.cpp 4367). Facts about the star, so shown for rivals' and unknown powers' ships too.
ATLAS_PROJECT = "PROJECT_HZ_LV_ATLAS"

# The planets as known on Earth in 2026: (name, kind, 1 confirmed / 0 candidate), confirmed ones by orbit outward, then
# the candidates. Nothing refuted is listed (Barnard's Star 2018 "b", Alpha Centauri Bb, van de Kamp's planets). Sources:
# the Orbitbox tables of the star pages in _work\web (fetched 2026-12-06), the truth table R14\research\
# INTERSTELLAR_OPTIONS.md section 4 + anchors_interstellar.tsv, and batch LK's reviewed "Known on Earth in 2026" lines
# (staging\LK\_work\gen_lk.py KNOWN_OVERRIDE), which these entries must never contradict (notes_LO.md section 9).
# Kinds from the (minimum) masses: SMALL smaller than Earth, SUB under Earth's mass, EARTH about Earth's mass (0.8-1.4),
# SUPER a super-Earth (1.5-8), HEAVY nine Earth masses or more, GIANT a giant planet, DISPUTED a disputed signal.
PLANETS = {
	"ALPHA_CENTAURI": (("Proxima d", "SUB", 1), ("Proxima b", "EARTH", 1), ("Proxima c", "DISPUTED", 0),
		("Alpha Centauri Ab", "GIANT", 0)),
	"BARNARDS_STAR": (("Barnard's Star d", "SMALL", 1), ("Barnard's Star b", "SMALL", 1), ("Barnard's Star c", "SMALL", 1),
		("Barnard's Star e", "SMALL", 1)),
	"EPSILON_ERIDANI": (("Epsilon Eridani b (AEgir)", "GIANT", 1),),
	"ROSS_128": (("Ross 128 b", "EARTH", 1),),
	"TAU_CETI": (),
	"TEEGARDENS_STAR": (("Teegarden's Star b", "EARTH", 1), ("Teegarden's Star c", "EARTH", 1),
		("Teegarden's Star d", "EARTH", 1)),
	"LALANDE_21185": (("Lalande 21185 b", "SUPER", 1), ("Lalande 21185 c", "HEAVY", 1), ("Lalande 21185 d", "SUPER", 0)),
	"GLIESE_1061": (("Gliese 1061 b", "EARTH", 1), ("Gliese 1061 c", "SUPER", 1), ("Gliese 1061 d", "SUPER", 1)),
	"LUYTENS_STAR": (("Luyten's Star c", "EARTH", 1), ("Luyten's Star b", "SUPER", 1), ("Luyten's Star d", "HEAVY", 0),
		("Luyten's Star e", "HEAVY", 0)),
	"WOLF_1061": (("Wolf 1061 b", "SUPER", 1), ("Wolf 1061 c", "SUPER", 1), ("Wolf 1061 d", "SUPER", 1)),
	"GLIESE_1002": (("Gliese 1002 b", "EARTH", 1), ("Gliese 1002 c", "EARTH", 1)),
	"TRAPPIST_1": (("TRAPPIST-1 b", "EARTH", 1), ("TRAPPIST-1 c", "EARTH", 1), ("TRAPPIST-1 d", "SUB", 1),
		("TRAPPIST-1 e", "SUB", 1), ("TRAPPIST-1 f", "EARTH", 1), ("TRAPPIST-1 g", "EARTH", 1), ("TRAPPIST-1 h", "SUB", 1)),
	# TRAPPIST-1 i (a 2025 JWST signal) left out by the coordinator 2026-12-06: its own page calls it tentative and
	# statistically disfavoured, below the bar of the other candidates (review_LO_planets.md).
}
PLANET_KINDS = {
	"SMALL": "TXT_KEY_HZ_LO_KIND_SMALL",
	"SUB": "TXT_KEY_HZ_LO_KIND_SUB",
	"EARTH": "TXT_KEY_HZ_LO_KIND_EARTH",
	"SUPER": "TXT_KEY_HZ_LO_KIND_SUPER",
	"HEAVY": "TXT_KEY_HZ_LO_KIND_HEAVY",
	"GIANT": "TXT_KEY_HZ_LO_KIND_GIANT",
	"DISPUTED": "TXT_KEY_HZ_LO_KIND_DISPUTED",
}
# a star whose empty list needs its own words (Tau Ceti: candidates proposed, none beyond doubt, none named - truth table)
PLANET_NOTES = {
	"TAU_CETI": "TXT_KEY_HZ_LO_ATLAS_TAU_CETI",
}

GOLD = "<color=255,220,120>"	# HzHistory's highlight colour
LIGHT = "<color=220,220,220>"
DIM = "<color=150,150,150>"
END = "</color>"

# ---------------------------------------------------------------------------------------------------------- state
_errors = []					# entry points logged once
_state = {"sel": None, "rows": [], "stars": []}		# session only: the open card's star key, the keys drawn per row / label
LAST = {}						# the last page drawn (tests and bench): layout, counts, label boxes


def _log(where):
	"""Report the first failure of an entry point to PythonErr.log; later failures of the same one are silent."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		t, v = sys.exc_info()[:2]
		sys.stderr.write("HzVoyagesScreen: %s failed (%s: %s) - a plain notice is drawn; not logged again\n"
			% (where, getattr(t, "__name__", t), v))
	except:
		pass
	try:
		import traceback
		traceback.print_exc()
	except:
		pass


def _voyages():
	"""The ledger module (batch LV), or None when it is not installed or does not load."""
	try:
		import HzVoyages
		if HzVoyages is not None and hasattr(HzVoyages, "ledger"):
			return HzVoyages
	except:
		pass
	return None


def _t(key, args=()):
	try:
		return CyTranslator().getText(key, args)
	except:
		_log("text " + key)
		return u""


def _cap(s):
	if not s:
		return s
	return s[:1].upper() + s[1:]


def _year(HV, iTurn):
	try:
		return HV.turnYearText(iTurn)
	except:
		return u"turn %d" % iTurn


def _endTurn():
	"""The game's last turn (CvGame::getEstimateEndTurn, saved with the game), or None when unknown."""
	try:
		n = GC.getGame().getEstimateEndTurn()
		if n > 0:
			return n
	except:
		pass
	return None


def _atlas(iViewer):
	"""True when the viewer's team has completed the Atlas of the Daughter Worlds; False without it, without the project
	in the XML (getInfoTypeForString answers -1) or on any failure. Called once per drawing, never while the tab is closed."""
	try:
		eProject = GC.getInfoTypeForString(ATLAS_PROJECT)
		if eProject < 0:
			return False
		return GC.getTeam(GC.getPlayer(iViewer).getTeam()).getProjectCount(eProject) > 0
	except:
		_log("the Atlas project")
		return False


def _confirmed(key):
	n = 0
	for name, kind, bConfirmed in PLANETS.get(key, ()):
		if bConfirmed:
			n += 1
	return n


def _planetLines(key, f):
	"""The Atlas block of a star's card: a heading, then one line per planet (name - kind - status) or a plain line."""
	lines = [f[4] + GOLD + _t("TXT_KEY_HZ_LO_ATLAS_HEAD") + END]
	if key not in PLANETS:
		lines.append(f[4] + DIM + _t("TXT_KEY_HZ_LO_ATLAS_UNLISTED") + END)
		return lines
	planets = PLANETS[key]
	if not planets:
		lines.append(f[4] + LIGHT + _t(PLANET_NOTES.get(key, "TXT_KEY_HZ_LO_ATLAS_NONE")) + END)
		return lines
	for name, kind, bConfirmed in planets:
		sKind = kind
		if kind in PLANET_KINDS:
			sKind = _t(PLANET_KINDS[kind])
		if bConfirmed:
			lines.append(f[4] + LIGHT + u"%s - %s - %s" % (name, sKind, _t("TXT_KEY_HZ_LO_CONFIRMED")) + END)
		else:
			lines.append(f[4] + DIM + u"%s - %s - %s" % (name, sKind, _t("TXT_KEY_HZ_LO_CANDIDATE")) + END)
	return lines


def _color(sType):
	"""ColorTypes of a core colour (all five used exist in Assets\XML\Interface\CIV4ColorVals.xml)."""
	c = _state.get("col_" + sType)
	if c is None:
		try:
			c = GC.getInfoTypeForString(sType)
		except:
			c = -1
		_state["col_" + sType] = c
	return c


def _ownerColor(r):
	"""(ColorTypes for lines, colour tag for text) of a row's owner; grey for an unknown power or an orphan ship."""
	grey = _color("COLOR_GREY")
	if r.get("rel") not in KNOWN or r.get("orphan"):
		return grey, DIM
	try:
		iCol = GC.getPlayerColorInfo(GC.getPlayer(r["owner"]).getPlayerColor()).getColorTypePrimary()
		if iCol < 0:
			return grey, LIGHT
		c = GC.getColorInfo(iCol).getColor()
		rgb = (c.r, c.g, c.b)
		# patch 15.1 F4: the old rule lightened only when r + g + b < 0.9 - Rome's purple (114, 0, 124) sums to 0.93 and
		# stayed at contrast 1.9 on the panel. Now by contrast: the text is mixed with white up to 4.5, the line and dot
		# take the nearest-hue colour that stands out on the plate.
		rr, gg, bb = _lighten(rgb, PANEL_RGB, TEXT_CONTRAST + 0.05)		# + 0.05: the tag rounds to whole numbers
		return _lineColor(iCol, rgb), "<color=%d,%d,%d>" % (int(rr * 255 + 0.5), int(gg * 255 + 0.5), int(bb * 255 + 0.5))
	except:
		return grey, LIGHT


# Text widths (patch 15.1, decision 24 F3). The font of entry fi of the font list at font scale fs is ScreenResolution's
# (Assets\Python\DataStorage\ScreenResolution.py calibrate, 53-68): its size number and whether it is bold.
FONT_NUM = {0: (2, 2, 1, 1, 0, 0, 0, 0), 1: (3, 3, 2, 2, 1, 1, 0, 0), 2: (4, 4, 3, 3, 2, 2, 1, 1), 3: (4, 4, 4, 4, 3, 3, 2, 2)}
FONT_BOLD = {0: (1, 0, 1, 0, 1, 0, 0, 0), 1: (1, 0, 1, 0, 1, 0, 1, 1), 2: (1, 0, 1, 0, 1, 0, 1, 0), 3: (1, 1, 1, 0, 1, 0, 1, 0)}
# One "unit" = a lower-case letter. Measured on the game's own frames (R15\pictures V12, V13, 2026-12-06): font 0 about
# 6.0 px, font 2 about 8.2 px per unit; bold about 10 per cent wider; plus 8 per cent so that a cell is cut only when the
# text really does not fit. Narrow characters, digits, capitals and spaces have their own weights (_tw).
NARROW = u"ilj.,'!|:;()-tfrI1"
WIDTH_MARGIN = 1.08


def _cw(fs, fi):
	"""Estimated width in pixels of one unit (a lower-case letter) of font list entry fi at font scale fs."""
	n = FONT_NUM.get(fs, FONT_NUM[1])
	b = FONT_BOLD.get(fs, FONT_BOLD[1])
	if fi < 0 or fi >= len(n):
		fi = 5
	w = 6.03 + 1.075 * n[fi]
	if b[fi]:
		w = w * 1.1
	return w * WIDTH_MARGIN


def _tw(s, fs, fi):
	"""Estimated width in pixels of the plain text s (no colour tags) in font list entry fi at font scale fs."""
	t = 0.0
	for ch in s:
		if ch == u" ":
			t += 0.9
		elif ch in NARROW:
			t += 0.65
		elif ch.isdigit():
			t += 1.15
		elif ch.isupper() or ch in u"%mwMW@":
			t += 1.3
		else:
			t += 1.0
	return t * _cw(fs, fi)


def _fit(s, px, fs, fi):
	"""s itself when it fits into px; else as much of it as fits, ending in '.' (never a space before the dot)."""
	if _tw(s, fs, fi) <= px:
		return s
	n = len(s) - 1
	while n > 1:
		c = s[:n].rstrip() + u"."
		if _tw(c, fs, fi) <= px:
			return c
		n -= 1
	return s[:1] + u"."


# Colours that must be readable (patch 15.1 F4): text on the panels, lines and dots on the chart's dark plate. The
# backgrounds are measured on the game's frames (picture V15: panel 23, 31, 51); the plate is the darkest part of the
# chart (about 14, 18, 36). WCAG contrast: 4.5 for text, 3.0 for lines and marks.
PANEL_RGB = (23 / 255.0, 31 / 255.0, 51 / 255.0)
PLATE_RGB = (14 / 255.0, 18 / 255.0, 36 / 255.0)
TEXT_CONTRAST = 4.5
LINE_CONTRAST = 3.0
COLOR_SCAN = 512				# colour infos looked at for a line colour (CyGlobalContext.getColorInfo answers None past the end)


def _lum(rgb):
	out = 0.0
	for c, f in zip(rgb, (0.2126, 0.7152, 0.0722)):
		if c <= 0.04045:
			v = c / 12.92
		else:
			v = math.pow((c + 0.055) / 1.055, 2.4)
		out += f * v
	return out


def _contrast(a, b):
	la = _lum(a)
	lb = _lum(b)
	if la < lb:
		la, lb = lb, la
	return (la + 0.05) / (lb + 0.05)


def _lighten(rgb, bg, target):
	"""rgb mixed with white just enough for the contrast target against bg (the hue stays)."""
	t = 0.0
	while t < 1.0:
		c = (rgb[0] + (1.0 - rgb[0]) * t, rgb[1] + (1.0 - rgb[1]) * t, rgb[2] + (1.0 - rgb[2]) * t)
		if _contrast(c, bg) >= target:
			return c
		t += 0.05
	return (1.0, 1.0, 1.0)


def _hueSat(rgb):
	mx = max(rgb)
	mn = min(rgb)
	if mx <= 0 or mx - mn < 1e-6:
		return 0.0, 0.0
	d = mx - mn
	r, g, b = rgb
	if mx == r:
		h = ((g - b) / d) % 6.0
	elif mx == g:
		h = (b - r) / d + 2.0
	else:
		h = (r - g) / d + 4.0
	return h * 60.0, d / mx


def _lineColor(iCol, rgb):
	"""ColorTypes for a player's line and dot on the plate: its own when bright enough, else the colour info of the
	nearest hue that is (lines take only a ColorTypes, addLineGFC). Looked up once per colour and session."""
	if _contrast(rgb, PLATE_RGB) >= LINE_CONTRAST:
		return iCol
	subst = _state.setdefault("subst", {})
	if iCol in subst:
		return subst[iCol]
	h0, s0 = _hueSat(rgb)
	best = None
	for i in range(COLOR_SCAN):
		info = GC.getColorInfo(i)
		if info is None:
			break
		c = info.getColor()
		if getattr(c, "a", 1.0) < 0.9:
			continue
		cand = (c.r, c.g, c.b)
		if _contrast(cand, PLATE_RGB) < LINE_CONTRAST:
			continue
		h, sat = _hueSat(cand)
		if s0 < 0.15:
			if sat >= 0.15:
				continue
			score = abs(_lum(cand) - 0.3)
		else:
			if sat < 0.3:
				continue
			dh = abs(h - h0)
			if dh > 180:
				dh = 360 - dh
			score = dh + 60.0 * abs(sat - s0)
		if best is None or score < best[0]:
			best = (score, i)
	if best is None:
		res = _color("COLOR_GREY")
	else:
		res = best[1]
	subst[iCol] = res
	return res


# Clickable widget names carry their index in LETTERS (A = 0 ... Z = 25, BA = 26 ...): the exe cuts a widget name at its
# first digit (szFunctionName = the text before it, iItemID = the number; HzHistory.py 62, CvInfoScreen.py 1520-1523,
# city governor 2026-11-30), and HzHistory's tab registry hands a tab only szFunctionName (_hzExtraInput(self, name),
# HzHistory.py 2647) - "HzLORow3" would arrive as "HzLORow" and the click would be lost. (review LO, 2026-12-06)
ROW_PREFIX = "HzLORow"
STAR_PREFIX = "HzLOStar"


def _code(i):
	s = ""
	while 1:
		s = chr(65 + i % 26) + s
		i = i // 26
		if i == 0:
			return s


def _index(s):
	"""The index a _code() suffix stands for, or -1."""
	if not s or not s.isalpha() or s.upper() != s:
		return -1
	n = 0
	for ch in s:
		n = n * 26 + ord(ch) - 65
	return n

# ---------------------------------------------------------------------------------------------------------- the rows


def _read(HV, iViewer):
	"""("ok", rows) / ("absent", []) / ("bad", []): the viewer's ledger rows."""
	if HV is None:
		return "absent", []
	try:
		rows = HV.ledger(iViewer)
	except:
		_log("ledger")
		return "bad", []
	if not isinstance(rows, list):
		return "bad", []
	out = []
	for r in rows:
		if isinstance(r, dict) and "key" in r and "L" in r and "arrive" in r:
			out.append(r)
	return "ok", out


def _shipsByKey(HV):
	out = {}
	order = []
	try:
		for s in HV.ships():
			out[s["key"]] = s
			order.append(s)
	except:
		_log("ships")
	return out, order


def _cells(HV, r, ship, iTurn, iEnd):
	"""The table cells of one row: [(text, colour tag, building for the pedia or -1)] in COLUMNS order."""
	rel = r.get("rel")
	own = (rel == "own")
	known = (rel in KNOWN)				# fail closed: a row without a known relation shows as an unknown power's
	iLine, cOwner = _ownerColor(r)
	# star
	cStar = LIGHT
	if own:
		cStar = GOLD
	star = u"%s, %s ly" % (r["star"], r["ly"])
	# owner
	owner = r.get("adj") or u"?"
	if not known and rel != "unknown":
		owner = u"?"					# LV puts the "unknown power" text into adj only for rel "unknown"
	if r.get("orphan") and known:
		owner = _t("TXT_KEY_HZ_LO_GONE", (owner,))
	# launched
	launched = _year(HV, r["L"])
	# arrival
	if iEnd is not None and r["arrive"] > iEnd:
		arrival = (_t("TXT_KEY_HZ_LO_AFTER_END"), DIM)
	elif r.get("stage", 0) >= 1 and known:
		arrival = (_year(HV, r["arrive"]), LIGHT)
	else:
		arrival = (_year(HV, r["arrive"]) + u"?", DIM)
	# stage
	if r.get("stage", 0) >= 1 and known:
		stage = (_cap(HV.stageName(r["stage"])), LIGHT)
	elif r.get("progress", 0) >= 1000:
		if known:
			stage = (_t("TXT_KEY_HZ_LO_AWAITED"), DIM)
		else:
			stage = (_t("TXT_KEY_HZ_LO_UNHEARD"), DIM)
	else:
		stage = (u"%s %d%%" % (_t("TXT_KEY_HZ_LO_UNDER_WAY"), r.get("progress", 0) // 10), LIGHT)
	# next word and what the colony gives: the owner's own only (plan A "What rivals see")
	nxt = (u"-", DIM)
	gives = (u"-", DIM, -1)
	if own:
		if r.get("next") is None:
			nxt = (_t("TXT_KEY_HZ_LO_ALL_HEARD"), DIM)
		elif iEnd is not None and r["next"] > iEnd:
			nxt = (_t("TXT_KEY_HZ_LO_AFTER_END"), DIM)
		else:
			nxt = (_t("TXT_KEY_HZ_LO_IN_TURNS", (max(0, r["next"] - iTurn),)), LIGHT)
		iStage = r.get("stage", 0)
		if iStage >= 1 and ship is not None:
			b = ship["markers"][iStage - 1]
			if b >= 0:
				gives = (GC.getBuildingInfo(b).getDescription(), LIGHT, b)
		elif iStage < 1:
			gives = (_t("TXT_KEY_HZ_LO_NOTHING_YET"), DIM, -1)
	return [(star, cStar, -1), (owner, cOwner, -1), (launched, LIGHT, -1), (arrival[0], arrival[1], -1),
		(stage[0], stage[1], -1), (nxt[0], nxt[1], -1), gives]

# ---------------------------------------------------------------------------------------------------------- the page


def voyagesPage(scr):
	"""Draw the Voyages tab (scr = HzHistory's HistoryScreen: getScreen, fonts, add, xRes, yRes, fontScale)."""
	try:
		_page(scr)
	except:
		_log("Voyages page")
		try:
			_notice(scr, _t("TXT_KEY_HZ_LO_BROKEN"))
		except:
			pass


def _notice(scr, text):
	screen = scr.getScreen()
	f = scr.fonts
	screen.addMultilineText(scr.add("HzLONotice"), f[3] + text, 24, 64, scr.xRes - 48, 120, WidgetTypes.WIDGET_GENERAL,
		0, 0, 1 << 0)


def _layout(X, Y, fs):
	"""Rectangles of the page: chart (x, y, size), caption y, table (x, y, w), card (x, y, w, h); lh = line height."""
	top = 56
	bottom = Y - 44
	lh = 18 + 3 * fs
	tableH = lh + 6 + MAX_ROWS * lh + lh
	# side by side from WIDE on, and also on a short screen whose chart would be too small under the table (review LO:
	# 1280 x 720 gave a 306 px chart with star labels on one another; 1024 x 768 and 1366 x 768 give 354 px)
	L = {"lh": lh, "wide": X >= WIDE or (X >= 1200 and bottom - top - tableH - 2 * lh - 20 < MIN_CHART)}
	if L["wide"]:
		S = min(bottom - top - 3 * lh - 8, (X * 40) // 100)	# 40 (was 42) per cent: patch 15.1 F3, the table's columns
		L["chart"] = (16, top, S)
		L["caption"] = top + S + 4
		# patch 15.2: the 40 per cent chart makes the caption three rows at 1920 wide; it gets the room under the
		# chart (at least three rows, at most four) instead of two rows and a scroll bar
		L["capH"] = min(bottom - L["caption"], 4 * lh + 4)
		tx = 16 + S + 24
		L["table"] = (tx, top, X - tx - 16)
		yC = top + tableH + 12
		L["card"] = (tx, yC, X - tx - 16, bottom - yC)
	else:
		S = bottom - top - tableH - 2 * lh - 20
		if S > (X * 45) // 100:
			S = (X * 45) // 100
		if S < 160:
			S = 160
		L["chart"] = (16, top, S)
		L["caption"] = top + S + 4
		L["table"] = (16, top + S + 2 * lh + 12, X - 32)
		xC = 16 + S + 24
		L["card"] = (xC, top, X - xC - 16, S)		# ends above the caption, which runs the full width
	return L


def _page(scr):
	screen = scr.getScreen()
	f = scr.fonts
	X = scr.xRes
	Y = scr.yRes
	fs = getattr(scr, "fontScale", 1)
	HV = _voyages()
	LAST.clear()
	if HV is None:
		LAST["status"] = "absent"
		_notice(scr, _t("TXT_KEY_HZ_LO_ABSENT"))
		return
	iViewer = GC.getGame().getActivePlayer()
	status, rows = _read(HV, iViewer)
	LAST["status"] = status
	byKey, order = _shipsByKey(HV)
	iTurn = GC.getGame().getGameTurn()
	iEnd = _endTurn()
	L = _layout(X, Y, fs)
	LAST["layout"] = L
	bAtlas = _atlas(iViewer)
	LAST["atlas"] = bAtlas
	_chart(scr, screen, f, fs, L, HV, rows, order, bAtlas)
	_table(scr, screen, f, fs, L, HV, rows, byKey, iTurn, iEnd, status)
	sel = _state.get("sel")
	try:
		if sel is not None and sel in byKey:
			_card(scr, screen, f, fs, L, HV, rows, byKey[sel], iTurn, iEnd, bAtlas)
		else:
			_state["sel"] = None
			_summary(scr, screen, f, fs, L, HV, rows, iTurn, iEnd)
	except:
		_log("the card / summary")			# chart and table stay (review LO: a row without a key broke the whole page)
		_state["sel"] = None

# ---------------------------------------------------------------------------------------------------------- the chart


def _plate():
	"""Path of the chart plate, or None (no art define: plain canvas)."""
	try:
		mgr = CyArtFileMgr()
		info = mgr.getInterfaceArtInfo(PLATE_ART)
		if info is None:
			return None
		p = info.getPath()
		err = mgr.getInterfaceArtInfo("ERROR")			# an unknown define answers the ERROR define (CvArtFileMgr.cpp 45-64)
		if not p or (err is not None and err.getPath() == p):
			return None
		return p
	except:
		return None


def _starPoint(key, ly100, cx, cy, R):
	"""(x, y, on the rim) of a star on the chart: angle = right ascension, 0h at the top, counter-clockwise (seen from
	above the Earth's north pole); radius = true distance, a star beyond RIM_LY sits on the rim."""
	ra = STARS[key][0]
	ly = ly100 / 100.0
	rim = ly > RIM_LY - 0.01
	if rim:
		ly = RIM_LY
	r = ly * R / RIM_LY
	a = math.radians(ra)
	return int(round(cx - r * math.sin(a))), int(round(cy - r * math.cos(a))), rim


def _overlaps(b, boxes):
	for o in boxes:
		if b[0] < o[2] and o[0] < b[2] and b[1] < o[3] and o[1] < b[3]:
			return True
	return False


def _placeLabel(x, y, w, h, S, boxes, bNear=False):
	"""Top-left corner of a label for a point (x, y) inside an S x S canvas, avoiding the boxes already placed. bNear:
	only the four places touching the point (right, left, below, above) - patch 15.1 F2, for the Atlas labels."""
	cands = [(x + 7, y - h // 2), (x - 7 - w, y - h // 2), (x - w // 2, y + 6), (x - w // 2, y - h - 6)]
	if bNear:
		for cx, cy in cands:
			if cx < 2 or cy < 2 or cx + w > S - 2 or cy + h > S - 2:
				continue
			if not _overlaps((cx, cy, cx + w, cy + h), boxes):
				return cx, cy, False
		return x, y, True
	for k in range(1, 5):
		cands.append((x + 7, y - h // 2 + k * h))
		cands.append((x - 7 - w, y - h // 2 + k * h))
		cands.append((x + 7, y - h // 2 - k * h))
		cands.append((x - 7 - w, y - h // 2 - k * h))
	for cx, cy in cands:
		b = (cx, cy, cx + w, cy + h)
		if cx < 2 or cy < 2 or cx + w > S - 2 or cy + h > S - 2:
			continue
		if not _overlaps(b, boxes):
			return cx, cy, False
	cx = max(2, min(x + 7, S - 2 - w))
	cy = max(2, min(y - h // 2, S - 2 - h))
	return cx, cy, True


def _chart(scr, screen, f, fs, L, HV, rows, order, bAtlas=False):
	eWid = WidgetTypes.WIDGET_GENERAL
	x0, y0, S = L["chart"]
	lh = L["lh"]
	canvas = scr.add("HzLOChart")
	screen.addDrawControl(canvas, _plate(), x0, y0, S, S, eWid, 1, 2)
	cx = S // 2
	cy = S // 2
	R = S // 2 - lh - 6
	n = [0]

	def line(xa, ya, xb, yb, col):
		screen.addLineGFC(canvas, "HzLOLn%d" % n[0], int(xa), int(ya), int(xb), int(yb), col)
		n[0] += 1

	grey = _color("COLOR_GREY")
	dark = _color("COLOR_DARK_GREY")
	boxes = []
	labels = []
	# rings and the rim
	for ly in RINGS + (RIM_LY,):
		r = ly * R / RIM_LY
		col = dark
		if ly == RIM_LY:
			col = grey
		px = cx + r
		py = cy
		for k in range(1, RING_SEGMENTS + 1):
			a = 2 * math.pi * k / RING_SEGMENTS
			qx = cx + r * math.cos(a)
			qy = cy + r * math.sin(a)
			line(px, py, qx, qy, col)
			px = qx
			py = qy
	# the Sun
	yellow = _color("COLOR_YELLOW")
	line(cx - 4, cy, cx + 5, cy, yellow)
	line(cx, cy - 4, cx, cy + 5, yellow)
	boxes.append((cx - 5, cy - 5, cx + 6, cy + 6))
	# hour marks on the rim (right ascension), ring distances along 9h
	for h, sH in ((0, "0h"), (6, "6h"), (12, "12h"), (18, "18h")):
		a = math.radians(h * 15)
		px = int(cx - (R + 4) * math.sin(a))
		py = int(cy - (R + 4) * math.cos(a))
		w = int(_tw(sH, fs, 5)) + 2
		if h == 0:
			bx, by = px - w // 2, py - lh
		elif h == 12:
			bx, by = px - w // 2, py
		elif h == 6:
			bx, by = px - w, py - lh // 2
		else:
			bx, by = px, py - lh // 2
		bx = max(2, min(bx, S - 2 - w))
		by = max(2, min(by, S - 2 - lh))
		labels.append(("HzLOHour%d" % h, DIM + sH + END, bx, by, False))
		boxes.append((bx, by, bx + w, by + lh))
	a9 = math.radians(135)
	for ly in RINGS:
		r = ly * R / RIM_LY
		s = _t("TXT_KEY_HZ_LO_RING", (ly,))
		w = int(_tw(s, fs, 5)) + 2
		bx = int(cx - r * math.sin(a9)) + 3
		by = int(cy - r * math.cos(a9)) - lh // 2
		labels.append(("HzLORing%d" % ly, DIM + s + END, bx, by, False))
		boxes.append((bx, by, bx + w, by + lh))
	labels.append(("HzLOSun", DIM + _t("TXT_KEY_HZ_LO_SUN") + END, cx + 7, cy + 4, False))
	boxes.append((cx + 7, cy + 4, cx + 7 + int(_tw(_t("TXT_KEY_HZ_LO_SUN"), fs, 5)) + 2, cy + 4 + lh))
	# the stars, then their labels (dots first so that no label covers a star)
	red = _color("COLOR_RED")
	pts = []
	for s in order:
		if s["key"] not in STARS:
			continue
		sx, sy, rim = _starPoint(s["key"], s["ly100"], cx, cy, R)
		pts.append((s, sx, sy, rim))
		col = yellow
		if s.get("red"):
			col = red
		line(sx - 3, sy, sx + 4, sy, col)
		line(sx, sy - 3, sx, sy + 4, col)
		boxes.append((sx - 4, sy - 4, sx + 5, sy + 5))
	# the ships: the way covered in the owner's colour, the rest grey, a dot where the ship is
	byStar = {}
	for r in rows:
		byStar[r["key"]] = r
	nShips = 0
	for s, sx, sy, rim in pts:
		r = byStar.get(s["key"])
		if r is None:
			continue
		iCol, cTxt = _ownerColor(r)
		p = max(0, min(1000, r.get("progress", 0)))
		dx = cx + (sx - cx) * p // 1000
		dy = cy + (sy - cy) * p // 1000
		if p > 0:
			line(cx, cy, dx, dy, iCol)
		if p < 1000:
			line(dx, dy, sx, sy, dark)
		for k in range(-2, 3):
			line(dx - 2, dy + k, dx + 3, dy + k, iCol)
		nShips += 1
	# star labels: clickable (the star's card)
	keys = []
	nForced = 0
	placed = []
	for s, sx, sy, rim in pts:
		name = s["star"]
		if rim:
			name = _t("TXT_KEY_HZ_LO_RIM", (s["star"], s["ly"]))
		name = _fit(name, S - 8, fs, 5)		# a label never wider than the canvas (review LO: the fallback place stays inside)
		w = int(_tw(name, fs, 5)) + 2
		bx, by, forced = _placeLabel(sx, sy, w, lh, S, boxes)
		bLong = False
		nPl = 0
		if bAtlas:
			nPl = _confirmed(s["key"])
		if nPl > 0:						# with the Atlas: the count of confirmed planets, only where the longer label fits
			if nPl == 1:
				sLong = _t("TXT_KEY_HZ_LO_LABEL_PLANET", (name,))
			else:
				sLong = _t("TXT_KEY_HZ_LO_LABEL_PLANETS", (name, nPl))
			wLong = int(_tw(sLong, fs, 5)) + 2
			if wLong <= S - 8:
				# patch 15.1 F2: the longer label only in a place touching its star; else the plain label stays
				lx, ly, lForced = _placeLabel(sx, sy, wLong, lh, S, boxes, True)
				if not lForced:
					name, w, bx, by, forced = sLong, wLong, lx, ly, False
					bLong = True
					LAST["longLabels"] = LAST.get("longLabels", 0) + 1
		if forced:
			nForced += 1
		boxes.append((bx, by, bx + w, by + lh))
		placed.append((s["key"], (bx, by, bx + w, by + lh), (sx, sy), bLong))
		col = LIGHT
		r = byStar.get(s["key"])
		if r is not None and r.get("rel") == "own":
			col = GOLD
		labels.append((STAR_PREFIX + _code(len(keys)), col + name + END, bx, by, True))
		keys.append(s["key"])
	_state["stars"] = keys
	for name, text, bx, by, bClick in labels:
		if bClick:
			screen.setText(scr.add(name), "", f[5] + text, 1 << 0, x0 + bx, y0 + by, 0, FontTypes.GAME_FONT, eWid, 0, 0)
		else:
			screen.setLabel(scr.add(name), "", f[5] + text, 1 << 0, x0 + bx, y0 + by, 0, FontTypes.GAME_FONT, eWid, 0, 0)
	# caption under the chart
	cap = _t("TXT_KEY_HZ_LO_CAPTION")
	wCap = S
	if not L["wide"]:
		wCap = L["table"][2]
	screen.addMultilineText(scr.add("HzLOCaption"), f[5] + DIM + cap + END, x0, L["caption"], wCap, L.get("capH", 2 * lh + 4), eWid,
		0, 0, 1 << 0)
	LAST["lines"] = n[0]
	LAST["ships"] = nShips
	LAST["boxes"] = boxes
	LAST["forced"] = nForced
	LAST["labels"] = placed				# (star, label box, star point, with the Atlas count) - tests and bench
	LAST["stars"] = len(pts)

# ---------------------------------------------------------------------------------------------------------- the table


def _columns(tx, tw, fs, heads, allCells):
	"""[(x, w)] of the columns: each as wide as its widest text (header or cell) needs, the free width shared out in
	the COLUMNS proportions; when the table is too narrow, the widest columns give way down to a common width."""
	need = []
	for k in range(len(COLUMNS)):
		n = _tw(heads[k], fs, 4)
		for cells in allCells:
			n = max(n, _tw(cells[k][0], fs, 5))
		need.append(int(n) + 8)
	total = 0
	for n in need:
		total += n
	LAST["colNeed"] = need
	ws = []
	if total <= tw:
		free = tw - total
		for k in range(len(COLUMNS)):
			ws.append(need[k] + free * COLUMNS[k][1] // 100)
	else:
		lo = 0
		hi = max(need)
		while hi - lo > 1:					# the largest cap c with sum(min(need, c)) <= tw
			mid = (lo + hi) // 2
			s = 0
			for n in need:
				s += min(n, mid)
			if s <= tw:
				lo = mid
			else:
				hi = mid
		for n in need:
			ws.append(min(n, lo))
	xs = []
	x = tx
	for w in ws:
		xs.append((x, w))
		x += w
	return xs


def _table(scr, screen, f, fs, L, HV, rows, byKey, iTurn, iEnd, status):
	eWid = WidgetTypes.WIDGET_GENERAL
	tx, ty, tw = L["table"]
	lh = L["lh"]
	h = lh + 6 + MAX_ROWS * lh + lh
	screen.addPanel(scr.add("HzLOTablePanel"), "", "", True, False, tx - 6, ty - 4, tw + 12, h + 8,
		PanelStyles.PANEL_STYLE_MAIN_BLACK50)
	sel = _state.get("sel")
	# the cells first: the columns get the width their texts need (patch 15.1 F3), the free width shared out
	allCells = []
	for i in range(min(len(rows), MAX_ROWS)):
		r = rows[i]
		try:
			cells = _cells(HV, r, byKey.get(r["key"]), iTurn, iEnd)
		except:
			_log("a table row")
			cells = [(r.get("star", u"?"), LIGHT, -1)] + [(u"-", DIM, -1)] * (len(COLUMNS) - 1)
		if r["key"] == sel:
			cells = [(u"> " + cells[0][0], GOLD, cells[0][2])] + cells[1:]
		allCells.append(cells)
	heads = []
	for key, pc in COLUMNS:
		heads.append(_t(key))
	xs = _columns(tx, tw, fs, heads, allCells)
	LAST["cols"] = xs
	for k in range(len(COLUMNS)):
		x, w = xs[k]
		screen.setLabel(scr.add("HzLOH%d" % k), "", f[4] + GOLD + _fit(heads[k], w - 6, fs, 4) + END, 1 << 0,
			x, ty, 0, FontTypes.GAME_FONT, eWid, 0, 0)
	y = ty + lh + 6
	keys = []
	if not rows:
		key = "TXT_KEY_HZ_LO_EMPTY"
		if status == "bad":
			key = "TXT_KEY_HZ_LO_BAD"
		screen.addMultilineText(scr.add("HzLOEmpty"), f[5] + LIGHT + _t(key) + END, tx, y, tw, 3 * lh, eWid, 0, 0,
			1 << 0)
		_state["rows"] = keys
		LAST["rows"] = 0
		return
	cut = 0
	for i in range(len(rows)):
		r = rows[i]
		if i >= MAX_ROWS:
			cut += 1
			continue
		cells = allCells[i]
		for k in range(len(COLUMNS)):
			text, col, b = cells[k]
			x, w = xs[k]
			s = f[5] + col + _fit(text, w - 6, fs, 5) + END
			if k == 0:
				screen.setText(scr.add(ROW_PREFIX + _code(i)), "", s, 1 << 0, x, y, 0, FontTypes.GAME_FONT, eWid, 0, 0)
			elif b >= 0:
				screen.setText(scr.add("HzLOGive%d" % i), "", s, 1 << 0, x, y, 0, FontTypes.GAME_FONT,
					WidgetTypes.WIDGET_PEDIA_JUMP_TO_BUILDING, b, 1)
			else:
				screen.setLabel(scr.add("HzLOC%d_%d" % (i, k)), "", s, 1 << 0, x, y, 0, FontTypes.GAME_FONT, eWid, 0, 0)
		keys.append(r["key"])
		y += lh
	if cut:
		screen.setLabel(scr.add("HzLOMore"), "", f[5] + DIM + _t("TXT_KEY_HZ_LO_MORE", (cut,)) + END, 1 << 0, tx, y, 0,
			FontTypes.GAME_FONT, eWid, 0, 0)
	_state["rows"] = keys
	LAST["rows"] = len(keys)
	LAST["cut"] = cut
	LAST["tableBottom"] = y + lh

# ---------------------------------------------------------------------------------------------------------- card, summary


def _kindName(HV, kind):
	try:
		return _t(HV.D.KIND_KEYS[kind])
	except:
		return kind


def _cardText(HV, ship, r, iTurn, iEnd, f, bAtlas=False):
	"""The colony card of a star: its facts (with the Atlas, its planets), then what the viewer may know of the ship that
	went there."""
	key = ship["key"]
	lines = []
	lines.append(f[2] + GOLD + ship["star"] + END + f[4] + LIGHT + u" - " + _kindName(HV, ship["kind"]) + u", " + ship["ly"]
		+ u" ly" + END)
	sFact = _t("TXT_KEY_HZ_LO_FACT_" + key)
	if sFact and sFact != "TXT_KEY_HZ_LO_FACT_" + key:		# a star of a later data file without its text: no raw key
		lines.append(f[4] + LIGHT + sFact + END)
	lines.append(f[4] + DIM + _t("TXT_KEY_HZ_LO_LIGHT", (ship["ly"],)) + END)
	if bAtlas:
		lines.extend(_planetLines(key, f))
	lines.append(u"")
	if r is None:
		lines.append(f[4] + LIGHT + _t("TXT_KEY_HZ_LO_CARD_NONE") + END)
		return u"\n".join(lines)
	rel = r.get("rel")
	sArr = _year(HV, r["arrive"])
	if iEnd is not None and r["arrive"] > iEnd:
		sArr = _t("TXT_KEY_HZ_LO_CARD_AFTER_END", (sArr,))
	if rel == "own":
		lines.append(f[4] + LIGHT + _t("TXT_KEY_HZ_LO_CARD_OWN", (_kindName(HV, ship["kind"]), _year(HV, r["L"]),
			r["years"], sArr)) + END)
		if r.get("progress", 0) < 1000:
			lines.append(f[4] + LIGHT + _t("TXT_KEY_HZ_LO_CARD_WAY", (r.get("progress", 0) // 10,)) + END)
		ownKeys = ()
		try:
			ownKeys = HV.D.OWN_KEYS
		except:
			pass
		for n in range(1, r.get("stage", 0) + 1):
			s = u""
			if len(ownKeys) >= n:
				s = _t(ownKeys[n - 1], (ship["star"], ship["ly"]))
			lines.append(f[4] + GOLD + _year(HV, r["news"][n - 1]) + u" - " + _cap(HV.stageName(n)) + END + f[4]
				+ LIGHT + u": " + s + END)
		if r.get("next") is not None:
			sNext = _year(HV, r["next"])
			stName = HV.stageName(r.get("stage", 0) + 1)
			if iEnd is not None and r["next"] > iEnd:
				lines.append(f[4] + DIM + _t("TXT_KEY_HZ_LO_CARD_NEXT_LATE", (stName, sNext)) + END)
			else:
				lines.append(f[4] + LIGHT + _t("TXT_KEY_HZ_LO_CARD_NEXT", (stName, sNext, max(0, r["next"] - iTurn)))
					+ END)
		else:
			lines.append(f[4] + LIGHT + _t("TXT_KEY_HZ_LO_CARD_DONE") + END)
	elif rel not in KNOWN:
		lines.append(f[4] + LIGHT + _t("TXT_KEY_HZ_LO_CARD_UNKNOWN", (_year(HV, r["L"]), sArr)) + END)
	else:
		heard = _t("TXT_KEY_HZ_LO_CARD_NOWORD")
		if r.get("stage", 0) >= 1:
			heard = HV.stageName(r["stage"])
		lines.append(f[4] + LIGHT + _t("TXT_KEY_HZ_LO_CARD_OTHER", (r.get("adj") or u"?", _kindName(HV, ship["kind"]),
			_year(HV, r["L"]), sArr, heard)) + END)
	if r.get("orphan") and rel in KNOWN:		# an unmet power's end is not the viewer's to know (plan A)
		lines.append(f[4] + DIM + _t("TXT_KEY_HZ_LO_CARD_ORPHAN") + END)
	return u"\n".join(lines)


def _card(scr, screen, f, fs, L, HV, rows, ship, iTurn, iEnd, bAtlas=False):
	eWid = WidgetTypes.WIDGET_GENERAL
	x, y, w, h = L["card"]
	lh = L["lh"]
	r = None
	for row in rows:
		if row["key"] == ship["key"]:
			r = row
	try:
		text = _cardText(HV, ship, r, iTurn, iEnd, f, bAtlas)
	except:
		_log("a colony card")			# a ledger row without one of its keys: the star's name and facts only
		text = f[2] + GOLD + ship.get("star", u"?") + END + u"\n" + f[4] + DIM + _t("TXT_KEY_HZ_LO_BAD") + END
	screen.addPanel(scr.add("HzLOCardPanel"), "", "", True, False, x - 6, y - 4, w + 12, h + 8,
		PanelStyles.PANEL_STYLE_MAIN_BLACK50)
	screen.addMultilineText(scr.add("HzLOCardText"), text, x, y, w, h - lh - 8, eWid, 0, 0, 1 << 0)
	screen.setText(scr.add("HzLOCardClose"), "", f[4] + GOLD + "[" + _t("TXT_KEY_HZ_LO_CARD_CLOSE") + "]" + END, 1 << 0,
		x, y + h - lh - 4, 0, FontTypes.GAME_FONT, eWid, 0, 0)
	LAST["card"] = ship["key"]


def _summary(scr, screen, f, fs, L, HV, rows, iTurn, iEnd):
	eWid = WidgetTypes.WIDGET_GENERAL
	x, y, w, h = L["card"]
	nOwn = 0
	nOther = 0
	nxt = None
	for r in rows:
		if r.get("rel") == "own":
			nOwn += 1
			if r.get("next") is not None and (nxt is None or r["next"] < nxt["next"]):
				nxt = r
		else:
			nOther += 1
	lines = [f[2] + GOLD + _t("TXT_KEY_HZ_LO_TITLE") + END, u""]
	lines.append(f[4] + LIGHT + _t("TXT_KEY_HZ_LO_COUNT", (nOwn, nOther)) + END)
	if nxt is not None:
		sStar = nxt.get("star") or u"?"
		if iEnd is not None and nxt["next"] > iEnd:
			lines.append(f[4] + DIM + _t("TXT_KEY_HZ_LO_NEXT_LATE", (sStar,)) + END)
		else:
			lines.append(f[4] + LIGHT + _t("TXT_KEY_HZ_LO_NEXT_WORD", (sStar, HV.stageName(nxt.get("stage", 0) + 1),
				max(0, nxt["next"] - iTurn))) + END)
	lines.append(u"")
	lines.append(f[5] + DIM + _t("TXT_KEY_HZ_LO_LEGEND") + END)
	lines.append(f[5] + DIM + _t("TXT_KEY_HZ_LO_HINT") + END)
	screen.addMultilineText(scr.add("HzLOSummary"), u"\n".join(lines), x, y, w, h, eWid, 0, 0, 1 << 0)
	LAST["card"] = None

# ---------------------------------------------------------------------------------------------------------- input


def voyagesInput(scr, name):
	"""Clicks on the Voyages page; True when handled (then the page is drawn again)."""
	try:
		key = None
		if name == "HzLOCardClose":
			_state["sel"] = None
		elif name.startswith(ROW_PREFIX) and _index(name[len(ROW_PREFIX):]) >= 0:
			k = _index(name[len(ROW_PREFIX):])
			if k < len(_state["rows"]):
				key = _state["rows"][k]
		elif name.startswith(STAR_PREFIX) and _index(name[len(STAR_PREFIX):]) >= 0:
			k = _index(name[len(STAR_PREFIX):])
			if k < len(_state["stars"]):
				key = _state["stars"][k]
		else:
			return False
		if key is not None:
			if _state.get("sel") == key:
				_state["sel"] = None			# a second click closes the card
			else:
				_state["sel"] = key
		scr.drawPage()
		return True
	except:
		_log("Voyages page input")
	return False

# ---------------------------------------------------------------------------------------------------------- the popup


def popupText():
	"""The table as plain text (Alt Ctrl V without the History screen's tab registry)."""
	HV = _voyages()
	head = _t("TXT_KEY_HZ_LO_TITLE")
	if HV is None:
		return head + u"\n\n" + _t("TXT_KEY_HZ_LO_ABSENT")
	iViewer = GC.getGame().getActivePlayer()
	status, rows = _read(HV, iViewer)
	if not rows:
		key = "TXT_KEY_HZ_LO_EMPTY"
		if status == "bad":
			key = "TXT_KEY_HZ_LO_BAD"
		return head + u"\n\n" + _t(key)
	byKey, order = _shipsByKey(HV)
	iTurn = GC.getGame().getGameTurn()
	iEnd = _endTurn()
	heads = []
	for key, pc in COLUMNS:
		heads.append(_t(key))
	lines = [head, u""]
	for r in rows:
		try:
			cells = _cells(HV, r, byKey.get(r["key"]), iTurn, iEnd)
		except:
			_log("a popup row")
			continue
		parts = [cells[0][0]]
		for k in range(1, len(COLUMNS)):
			if cells[k][0] != u"-":
				parts.append(u"%s: %s" % (heads[k], cells[k][0]))
		lines.append(u"; ".join(parts))
	return u"\n".join(lines)


def onHotKey(argsList=None):
	try:
		popup = CyPopup(-1, EventContextTypes.NO_EVENTCONTEXT, True)
		popup.setBodyString(popupText(), 1 << 0)
		popup.launch(True, PopupStates.POPUPSTATE_IMMEDIATE)
	except:
		_log("Voyages popup")
	return 1

# ---------------------------------------------------------------------------------------------------------- registration


def register(eventManager):
	"""Called by HzVoyages.__init__ (BUG start and every Python reload). True: the tab is registered; False: the hot
	key was bound instead (or nothing could be done)."""
	try:
		import HzHistory
	except:
		HzHistory = None
	if HzHistory is not None and hasattr(HzHistory, "registerTab"):
		label = TAB_LABEL
		try:
			s = CyTranslator().getText("TXT_KEY_HZ_LO_TAB", ())
			if s and s != "TXT_KEY_HZ_LO_TAB":
				label = s
		except:
			pass
		try:
			HzHistory.registerTab(TAB_CODE, TAB_NAME, label, voyagesPage, voyagesInput)
			return True
		except:
			_log("register the Voyages tab")
	try:
		if not _rebind(eventManager):
			eventManager.addShortcutHandler(HOTKEY, onHotKey)
	except:
		_log("register the shortcut " + HOTKEY)
	return False


def _rebind(eventManager):
	"""True when Alt Ctrl V is already in the manager's table (BugEventManager.shortcuts, keyed by InputUtil
	Keystrokes): an older copy of onHotKey (a second register, a Python reload) is replaced by this one, another
	module's handler is left alone - BugEventManager.addShortcutHandler would only report "already assigned"
	(BugEventManager.py 267-283)."""
	table = getattr(eventManager, "shortcuts", None)
	if not isinstance(table, dict):
		return False
	import InputUtil
	keys = InputUtil.stringToKeystrokes(HOTKEY)
	found = False
	for k in keys:
		if k in table:
			found = True
			old = table[k]
			if getattr(old, "__name__", "") == "onHotKey" and getattr(old, "__module__", "") == __name__:
				table[k] = onHotKey
	return found
