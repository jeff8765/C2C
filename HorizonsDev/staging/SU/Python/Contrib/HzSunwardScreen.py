## HzSunwardScreen.py - Horizons pack, round 16 "Sunward", batch SU: the Swarm tab of the History screen.
##
## Installed as Assets\Python\Contrib\HzSunwardScreen.py. Registered by batch SW: HzSunward.__init__ imports this file
## (when it exists) and calls HzHistory.registerTab(4, "HzSwarmTab", "Swarm", draw, handle) (round 13's run-time
## registry, HzHistory.py 2423-2466). Specification: R16\PYTHON_SPEC_R16.md section 11, CONTENT_PLAN_R16.md section G;
## notes with the facts used: R16\staging\SU\_work\notes_SU.md.
##
## What the tab shows: left, a chart of the Sun (its plots as a disc) and of every place around it (a grey dot = an open
## berth, a square in its builder's colour = a collector field, a white frame = a city on a ring plot, a dark cross = a
## place that is not free); under it a caption. Right, in one column: the world's stage with a bar and the thresholds,
## the forecast and the Keystone; our mass; the dial of our beam in eighths with what each use gives now and the [-] /
## [+] buttons; one row per empire at the Sun (fields, share, beam points), unknown powers in one row.
## Read only, except the dial: everything is read through HzSunward's "API for the tab" (SW notes) when the page is
## drawn; a click on [-] / [+] calls HzSunward.requestDial (a mod net message in a network game). NOTHING RUNS WHILE THE
## TAB IS CLOSED: no event handler, no engine call at import.
## Layout rules learnt from round 15's pictures (R15\PICTURES_R15.md, patches 15.1 / 15.2): every single-line text is
## fitted to the room it has and cut only when it does not fit there (estimated widths, as HzVoyagesScreen); every
## multi-line box gets the rows its text needs (no scroll bar); nothing is drawn on the chart but dots and lines (no
## label can run past its edge); the title against the five tabs is HzHistory's own rule (patch 15.1).
## Defensive: every entry point catches its own exceptions, logs the first failure of each to PythonErr.log and draws a
## plain notice instead.
## Reviewed by r16-rev-py 2026-12-08 (R16\staging\SU\_work\review_SU.md): a game without random events gets its own
## notice; owner colours are cached by colour type (not by player, across games); our own empire row is never hidden
## under "and N more".
## Python 2.4 (the game's interpreter): no conditional expressions, no "with", no any() / all(), no str.format.

import sys
import math
from CvPythonExtensions import *

GC = CyGlobalContext()

# ---------------------------------------------------------------------------------------------------------- constants
TAB_CODE = 4					# HzHistory tab codes: 0 Book, 1 Ledger, 2 World (round 13), 3 Voyages (round 15), 4 Swarm
TAB_NAME = "HzSwarmTab"			# widget name of the tab label (letters only)
TOP = 56						# the page starts under the title and the tabs
SIDE = 16						# left and right margin
GAP = 24						# between the chart and the column
FOOT = 44						# room kept free at the bottom (HzHistory's frame)
CHART_PCT = 40					# the chart is at most this percent of the screen width ...
MIN_COLUMN = 520				# ... and leaves the column at least this wide (the dial rows need it at 1024)
MIN_CHART = 240					# smallest chart
BAR_H = 14						# height of the stage bar
BOX_PAD = 12					# a multi-line box's inner margins (estimate): its text wraps at width - BOX_PAD
OWNER_COLS = (40, 20, 20, 20)	# free width of the empire table shared out in these proportions
DIAL_WIDGETS = (("Res", 0), ("Ind", 1), ("Sail", 2), ("Mir", 3))	# widget names HzSwDial<abbr>Up / Down -> use
DEFAULTS = {"FORECAST_WINDOW": 20, "DIAL_STEPS": 8, "RESEARCH_FLAT": 600, "RESEARCH_PCT_PER_4": 1, "INDUSTRY_FLAT": 80,
	"INDUSTRY_PCT": 1, "SAIL_PCT": 1, "SAIL_CAP": 60, "MIRROR_PCT": 5}	# used only when HzSunwardData lacks a name
USE_KEYS = ("TXT_KEY_HZ_SW_USE_RESEARCH", "TXT_KEY_HZ_SW_USE_INDUSTRY", "TXT_KEY_HZ_SW_USE_SAILS",
	"TXT_KEY_HZ_SW_USE_MIRRORS")	# the four uses' names (batch SW's texts)
KNOWN = ("own", "team", "met")	# relations (HzSunward.owners "rel") whose owner the viewer knows

GOLD = "<color=255,220,120>"	# HzHistory's highlight colour
LIGHT = "<color=220,220,220>"
DIM = "<color=150,150,150>"
END = "</color>"

NAMES = {}						# clickable widget name -> (use, step)
for _abbr, _use in DIAL_WIDGETS:
	NAMES["HzSwDial" + _abbr + "Up"] = (_use, 1)
	NAMES["HzSwDial" + _abbr + "Down"] = (_use, -1)

# ---------------------------------------------------------------------------------------------------------- state
_errors = []					# entry points logged once
_state = {}						# session only: colour lookups
LAST = {}						# the last page drawn (tests and bench): layout, texts, boxes, counts


def _log(where):
	"""Report the first failure of an entry point to PythonErr.log; later failures of the same one are silent."""
	if where in _errors:
		return
	_errors.append(where)
	try:
		t, v = sys.exc_info()[:2]
		sys.stderr.write("HzSunwardScreen: %s failed (%s: %s) - a plain notice is drawn; not logged again\n"
			% (where, getattr(t, "__name__", t), v))
	except:
		pass
	try:
		import traceback
		traceback.print_exc()
	except:
		pass


def _sun():
	"""The swarm module (batch SW) with its tab API, or None."""
	try:
		import HzSunward
		if HzSunward is not None and hasattr(HzSunward, "summary") and hasattr(HzSunward, "requestDial"):
			return HzSunward
	except:
		pass
	return None


def _noEvents():
	"""True in a game without random events (CyGame.isOption, CyGameInterface.cpp 173). review r16-rev-py"""
	try:
		return bool(GC.getGame().isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS))
	except:
		return False


def _const(name):
	try:
		import HzSunwardData
		return getattr(HzSunwardData, name, DEFAULTS.get(name))
	except:
		return DEFAULTS.get(name)


def _t(key, args=()):
	try:
		return CyTranslator().getText(key, args)
	except:
		_log("text " + key)
		return u""


def _num(n):
	"""12345 -> u"12,345"."""
	n = int(n)
	sign = u""
	if n < 0:
		sign = u"-"
		n = -n
	s = str(n)
	out = []
	while len(s) > 3:
		out.insert(0, s[-3:])
		s = s[:-3]
	out.insert(0, s)
	return sign + u",".join(out)


def _pct(n):
	return u"%d%%" % n

# ---------------------------------------------------------------------------------------------------------- text widths
# As HzVoyagesScreen (patch 15.1 F3, measured on the game's frames, R15 pictures V12 / V13): one lower-case letter of a
# "<font=N>" text is about 6.03 + 1.075 x N px, bold 10 percent wider, plus 8 percent margin so that a text is cut only
# when it really does not fit. Narrow characters, digits, capitals and spaces have their own weights.
NARROW = u"ilj.,'!|:;()-tfrI1[]"
WIDTH_MARGIN = 1.08


def _unit(tag):
	n = 1
	bold = 0
	try:
		i = tag.index("<font=")
		n = int(tag[i + 6])
		bold = tag[i + 7] == "b"
	except:
		pass
	u = 6.03 + 1.075 * n
	if bold:
		u = u * 1.1
	return u * WIDTH_MARGIN


def _tw(s, tag):
	"""Estimated width in pixels of the plain text s (no colour tags) in the font of tag."""
	t = 0.0
	for ch in s:
		if ch == u" ":
			t += 0.9
		elif ch in NARROW:
			t += 0.65
		elif ch.isdigit():
			t += 1.15
		elif ch.isupper() or ch in u"%mwMW@+":
			t += 1.3
		else:
			t += 1.0
	return t * _unit(tag)


def _fit(s, px, tag):
	"""s itself when it fits into px; else as much of it as fits, ending in '.' (never a space before the dot)."""
	if _tw(s, tag) <= px:
		return s
	n = len(s) - 1
	while n > 1:
		c = s[:n].rstrip() + u"."
		if _tw(c, tag) <= px:
			return c
		n -= 1
	return s[:1] + u"."


def _rows(s, px, tag):
	"""Rows the text s needs when wrapped at px (word by word; a word wider than px takes as many rows as it covers)."""
	n = 0
	px = max(px, 40)
	sp = _tw(u" ", tag)
	for para in s.split(u"\n"):
		n += 1
		cur = 0.0
		for w in para.split(u" "):
			ww = _tw(w, tag)
			if cur <= 0:
				cur = ww
				while cur > px:
					n += 1
					cur -= px
			elif cur + sp + ww <= px:
				cur += sp + ww
			else:
				n += 1
				cur = ww
				while cur > px:
					n += 1
					cur -= px
	return max(1, n)

# ---------------------------------------------------------------------------------------------------------- colours
# As HzVoyagesScreen patch 15.1 F4: text in an owner's colour is mixed with white up to contrast 4.5 on the panel; a dot
# takes the owner's colour when it stands out on the dark chart (3.0), else the colour info of the nearest hue that does.
PANEL_RGB = (23 / 255.0, 31 / 255.0, 51 / 255.0)
PLATE_RGB = (14 / 255.0, 18 / 255.0, 36 / 255.0)
TEXT_CONTRAST = 4.5
LINE_CONTRAST = 3.0
COLOR_SCAN = 512				# colour infos looked at for a dot colour (getColorInfo answers None past the end)


def _color(sType):
	c = _state.get("col_" + sType)
	if c is None:
		try:
			c = GC.getInfoTypeForString(sType)
		except:
			c = -1
		_state["col_" + sType] = c
	return c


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
		res = _color("COLOR_LIGHT_GREY")
	else:
		res = best[1]
	subst[iCol] = res
	return res


def _ownerColors(iOwner, rel):
	"""(ColorTypes for the owner's dots, colour tag for its text); light grey / DIM for an unknown power or nobody."""
	grey = _color("COLOR_LIGHT_GREY")
	if rel not in KNOWN or iOwner < 0:
		return grey, DIM
	# review r16-rev-py: cached by colour type, not by player - _state lives for the whole session, and another game
	# loaded (or a dead player's slot given to a new civilization) gives the same player number another colour
	cache = _state.setdefault("owner", {})
	drawn = _state.setdefault("drawn", {})		# this drawing only (draw() empties it): one lookup per owner, not per dot
	if iOwner in drawn:
		return drawn[iOwner]
	res = (grey, LIGHT)
	drawn[iOwner] = res
	try:
		iCol = GC.getPlayerColorInfo(GC.getPlayer(iOwner).getPlayerColor()).getColorTypePrimary()
		if iCol in cache:
			drawn[iOwner] = cache[iCol]
			return cache[iCol]
		info = None
		if iCol >= 0:
			info = GC.getColorInfo(iCol)		# None past the end of the colour list (CyGlobalContext.cpp 428-431): grey
		if info is not None:
			c = info.getColor()
			rgb = (c.r, c.g, c.b)
			rr, gg, bb = _lighten(rgb, PANEL_RGB, TEXT_CONTRAST + 0.05)	# + 0.05: the tag rounds to whole numbers
			res = (_lineColor(iCol, rgb), "<color=%d,%d,%d>" % (int(rr * 255 + 0.5), int(gg * 255 + 0.5),
				int(bb * 255 + 0.5)))
		cache[iCol] = res
		drawn[iOwner] = res
	except:
		_log("an owner's colour")
	return res

# ---------------------------------------------------------------------------------------------------------- layout


def _layout(X, Y, fs, f):
	"""Rectangles of the page: chart (x, y, S), caption (x, y, w, h), column (x, y, w, h); lh = line height."""
	lh = 18 + 3 * fs
	top = TOP
	bottom = Y - FOOT
	cap = _t("TXT_KEY_HZ_SU_CAPTION")
	S = min((X * CHART_PCT) // 100, X - 2 * SIDE - GAP - MIN_COLUMN)
	capH = 0
	for k in range(3):					# the caption's rows depend on S, S on the caption's height: settle it
		capH = (_rows(cap, S - BOX_PAD, f[5]) + 1) * lh + 6		# one spare row (patch 15.2: never a scroll bar)
		S = min(S, bottom - top - capH - 6)
	if S < MIN_CHART:
		S = MIN_CHART
		capH = (_rows(cap, S - BOX_PAD, f[5]) + 1) * lh + 6
	L = {"lh": lh, "top": top, "bottom": bottom}
	L["chart"] = (SIDE, top, S)
	L["caption"] = (SIDE, top + S + 6, S, capH)
	cx = SIDE + S + GAP
	L["column"] = (cx, top, X - SIDE - cx, bottom - top)
	return L

# ---------------------------------------------------------------------------------------------------------- drawing kit


def _text(scr, screen, name, tag, col, s, x, y, limit, bClick=False):
	"""One line of text at (x, y), fitted to end before limit; recorded in LAST["texts"] for the tests."""
	full = s
	s = _fit(s, limit - x, tag)
	LAST["texts"].append((name, x, y, tag, s, full, limit))
	t = tag + col + s + END
	if bClick:
		screen.setText(scr.add(name), "", t, 1 << 0, x, y, 0, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, 0, 0)
	else:
		screen.setLabel(scr.add(name), "", t, 1 << 0, x, y, 0, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, 0, 0)


def _multi(scr, screen, name, lines, x, y, w, lh):
	"""A multi-line box as high as its text needs (estimated rows); lines = [(tag, colour, text)]. Returns its height."""
	rows = 0
	parts = []
	for tag, col, s in lines:
		rows += _rows(s, w - BOX_PAD, tag)
		parts.append(tag + col + s + END)
	h = rows * lh + 6
	screen.addMultilineText(scr.add(name), u"\n".join(parts), x, y, w, h, WidgetTypes.WIDGET_GENERAL, 0, 0, 1 << 0)
	LAST["multi"].append((name, x, y, w, h, rows, lines))
	return h


def _notice(scr, text):
	screen = scr.getScreen()
	f = scr.fonts
	w = scr.xRes - 2 * SIDE - 32
	lh = 18 + 3 * getattr(scr, "fontScale", 1)
	_multi(scr, screen, "HzSwNotice", [(f[3], LIGHT, text)], SIDE + 16, 72, w, lh)

# ---------------------------------------------------------------------------------------------------------- entry points


def draw(scr):
	"""Draw the Swarm tab (scr = HzHistory's HistoryScreen: getScreen, fonts, add, xRes, yRes, fontScale, drawPage)."""
	LAST.clear()
	LAST["texts"] = []
	LAST["multi"] = []
	_state["drawn"] = {}
	try:
		_page(scr)
	except:
		_log("Swarm page")
		LAST["status"] = "broken"
		try:
			_notice(scr, _t("TXT_KEY_HZ_SU_BROKEN"))
		except:
			pass


def handle(scr, name):
	"""Clicks on the Swarm page: True when handled (the page is drawn again)."""
	if name not in NAMES:
		return False
	try:
		HS = _sun()
		if HS is None:
			return False
		use, step = NAMES[name]
		HS.requestDial(GC.getGame().getActivePlayer(), use, step)
		scr.drawPage()
		return True
	except:
		_log("Swarm page input")
	return False


def _page(scr):
	screen = scr.getScreen()
	f = scr.fonts
	X = scr.xRes
	Y = scr.yRes
	fs = getattr(scr, "fontScale", 1)
	HS = _sun()
	if HS is None:
		LAST["status"] = "absent"
		_notice(scr, _t("TXT_KEY_HZ_SU_ABSENT"))
		return
	iViewer = GC.getGame().getActivePlayer()
	s = HS.summary(iViewer)
	if s is None:
		# review r16-rev-py: without random events no pulse ever runs (CvPlayer.cpp 22801-22804), so there is never a
		# record - say why instead of promising that the swarm opens with the technologies
		if _noEvents():
			LAST["status"] = "noevents"
			_notice(scr, _t("TXT_KEY_HZ_SU_NO_EVENTS"))
			return
		LAST["status"] = "none"
		_notice(scr, _t("TXT_KEY_HZ_SU_NONE"))
		return
	LAST["status"] = s["state"]
	if s["state"] == "scanning":
		_notice(scr, _t("TXT_KEY_HZ_SU_SCANNING"))
		return
	if s["state"] != "active":
		_notice(scr, _t("TXT_KEY_HZ_SU_DORMANT"))
		return
	L = _layout(X, Y, fs, f)
	LAST["layout"] = L
	rows = HS.owners(iViewer)
	rel = {}
	for r in rows:
		rel[r["owner"]] = r["rel"]
	sun, places = HS.chart()
	_chart(scr, screen, f, L, sun, places, rel, s)
	info = None
	try:
		info = HS.playerInfo(iViewer)
	except:
		_log("our numbers")
	cx, cy, cw, ch = L["column"]
	lh = L["lh"]
	screen.addPanel(scr.add("HzSwColumn"), "", "", True, False, cx - 6, cy - 4, cw + 12, ch + 8,
		PanelStyles.PANEL_STYLE_MAIN_BLACK50)
	blocks = []
	y = cy
	for where, fn in (("stage", _stage), ("mass", _mass), ("dial", _dial)):
		y0 = y
		try:
			y = fn(scr, screen, f, L, HS, s, info, iViewer, y)
		except:
			_log("the %s block" % where)		# the other blocks stay
		blocks.append((where, y0, y))
		y += lh // 2
	y0 = y
	try:
		y = _owners(scr, screen, f, L, HS, s, rows, iViewer, y)
	except:
		_log("the empires block")
	blocks.append(("owners", y0, y))
	LAST["blocks"] = blocks

# ---------------------------------------------------------------------------------------------------------- the chart


def _chart(scr, screen, f, L, sun, places, rel, s):
	eWid = WidgetTypes.WIDGET_GENERAL
	x0, y0, S = L["chart"]
	screen.addPanel(scr.add("HzSwChartPanel"), "", "", True, False, x0 - 4, y0 - 4, S + 8, S + 8,
		PanelStyles.PANEL_STYLE_MAIN_BLACK50)
	canvas = scr.add("HzSwChart")
	screen.addDrawControl(canvas, None, x0, y0, S, S, eWid, 1, 2)
	n = [0]

	def line(xa, ya, xb, yb, col):
		xa = max(0, min(S, int(xa)))
		xb = max(0, min(S, int(xb)))
		ya = max(0, min(S, int(ya)))
		yb = max(0, min(S, int(yb)))
		screen.addLineGFC(canvas, "HzSwLn%d" % n[0], xa, ya, xb, yb, col)
		n[0] += 1

	ext = 1
	for dx, dy in sun:
		ext = max(ext, abs(dx), abs(dy))
	for p in places:
		ext = max(ext, abs(p[0]), abs(p[1]))
	cell = (S - 16) / float(2 * ext + 1)
	c = S / 2.0

	def pt(dx, dy):
		return int(c + dx * cell), int(c - dy * cell)			# the map's y grows northwards: north is up

	# the Sun: a disc of its plots' area; from The Veil on it is drawn striped (the films dim it)
	if sun:
		rS = math.sqrt(len(sun) / math.pi) * cell
		step = 1
		if s["stage"] >= 4:
			step = 3
		col = _color("COLOR_YELLOW")
		yy = int(c - rS) + 1
		while yy < c + rS:
			half = math.sqrt(max(0.0, rS * rS - (yy - c) * (yy - c)))
			line(c - half, yy, c + half, yy, col)
			yy += step
	# the places
	grey = _color("COLOR_GREY")
	dark = _color("COLOR_DARK_GREY")
	white = _color("COLOR_WHITE")
	M = GC.getMap()
	W = M.getGridWidth()
	H = M.getGridHeight()
	cnt = {"field": 0, "berth": 0, "blocked": 0, "city": 0}
	centre = s.get("centre") or [0, 0]
	for dx, dy, kind, owner in places:
		px, py = pt(dx, dy)
		if kind == "field":
			iCol = _ownerColors(owner, rel.get(owner, "nobody"))[0]
			for k in range(-2, 3):
				line(px - 2, py + k, px + 3, py + k, iCol)
			cnt["field"] += 1
		elif kind == "berth":
			for k in range(-1, 2):
				line(px - 1, py + k, px + 2, py + k, grey)
			cnt["berth"] += 1
		else:
			bCity = False
			try:
				ax = centre[0] + dx
				ay = centre[1] + dy
				if M.isWrapX():
					ax = ax % W
				if M.isWrapY():
					ay = ay % H
				if 0 <= ax < W and 0 <= ay < H:
					bCity = M.plot(ax, ay).isCity()
			except:
				_log("a city on the ring")
			if bCity:
				line(px - 3, py - 3, px + 4, py - 3, white)
				line(px - 3, py + 3, px + 4, py + 3, white)
				line(px - 3, py - 3, px - 3, py + 4, white)
				line(px + 3, py - 3, px + 3, py + 4, white)
				cnt["city"] += 1
			else:
				line(px - 2, py - 2, px + 3, py + 3, dark)
				line(px - 2, py + 2, px + 3, py - 3, dark)
				cnt["blocked"] += 1
	x, y, w, h = L["caption"]
	_multi(scr, screen, "HzSwCaption", [(f[5], DIM, _t("TXT_KEY_HZ_SU_CAPTION"))], x, y, w, L["lh"])
	LAST["lines"] = n[0]
	LAST["dots"] = cnt
	LAST["sun"] = len(sun)

# ---------------------------------------------------------------------------------------------------------- the column


def _heading(scr, screen, f, L, name, text, y):
	cx, cy, cw, ch = L["column"]
	_text(scr, screen, name, f[2], GOLD, text, cx, y, cx + cw)
	return y + L["lh"] + 6


def _stage(scr, screen, f, L, HS, s, info, iViewer, y):
	cx, cy, cw, ch = L["column"]
	lh = L["lh"]
	st = s["stage"]
	if st >= 1:
		title = _t("TXT_KEY_HZ_SU_STAGE", (st, s["stageName"]))
	else:
		title = _t("TXT_KEY_HZ_SU_STAGE_NONE")
	y = _heading(scr, screen, f, L, "HzSwStageHead", title, y)
	# the bar: the share of the places that hold fields, a tick at each threshold
	n = s["n"]
	th = s["thresholds"]
	bar = scr.add("HzSwBar")
	screen.addDrawControl(bar, None, cx, y, cw, BAR_H, WidgetTypes.WIDGET_GENERAL, 1, 2)
	k = [0]

	def line(xa, ya, xb, yb, col):
		screen.addLineGFC(bar, "HzSwBarLn%d" % k[0], int(max(0, min(cw, xa))), int(ya), int(max(0, min(cw, xb))),
			int(yb), col)
		k[0] += 1

	dark = _color("COLOR_DARK_GREY")
	fill = 0
	if n > 0:
		fill = cw * min(n, s["fields"]) // n
	for yy in range(2, BAR_H - 1):
		line(0, yy, cw, yy, dark)
		if fill > 0:
			line(0, yy, fill, yy, _color("COLOR_YELLOW"))
	white = _color("COLOR_WHITE")
	if n > 0:
		for t in th:
			xt = cw * min(n, t) // n
			line(xt, 0, xt, BAR_H, white)
	LAST["bar"] = (cx, y, cw, fill, k[0])
	y += BAR_H + 6
	names = []
	for i in range(len(th)):
		names.append(u"%s %d" % (HS.stageName(i + 1), th[i]))
	lines = [(f[5], DIM, _t("TXT_KEY_HZ_SU_THRESHOLDS", (u", ".join(names),))),
		(f[5], LIGHT, _t("TXT_KEY_HZ_SU_FIELDS", (s["fields"], n, s["open"])))]
	if n > 0 and s.get("whole", 0) > 0:
		lines.append((f[5], DIM, _t("TXT_KEY_HZ_SU_SHARE_RULE", (s["whole"],))))		# patch 16.1
	window = _const("FORECAST_WINDOW")
	if st >= 5:
		lines.append((f[5], LIGHT, _t("TXT_KEY_HZ_SU_ENTIRE")))
	elif s.get("forecast"):
		nxt, turns = s["forecast"]
		lines.append((f[5], LIGHT, _t("TXT_KEY_HZ_SU_FORECAST", (window, HS.stageName(nxt), turns))))
	else:
		lines.append((f[5], DIM, _t("TXT_KEY_HZ_SU_FORECAST_NONE", (window,))))
	key = s.get("key", -1)
	if key == iViewer:
		lines.append((f[5], GOLD, _t("TXT_KEY_HZ_SU_KEY_OWN")))
	elif key >= 0:
		sKey = None
		try:
			pKey = GC.getPlayer(key)
			if GC.getTeam(GC.getPlayer(iViewer).getTeam()).isHasMet(pKey.getTeam()):
				sKey = _t("TXT_KEY_HZ_SU_KEY_OTHER", (pKey.getCivilizationShortDescription(0),))	# FIXLIST X9
		except:
			_log("the Keystone's holder")
		if sKey is None:
			sKey = _t("TXT_KEY_HZ_SU_KEY_UNKNOWN")
		lines.append((f[5], LIGHT, sKey))
	elif st >= 5:
		lines.append((f[5], DIM, _t("TXT_KEY_HZ_SU_KEY_WAIT")))
	return y + _multi(scr, screen, "HzSwStageText", lines, cx, y, cw, lh)


def _mass(scr, screen, f, L, HS, s, info, iViewer, y):
	cx, cy, cw, ch = L["column"]
	y = _heading(scr, screen, f, L, "HzSwMassHead", _t("TXT_KEY_HZ_SU_MASS_HEAD"), y)
	if info is None:
		return y + _multi(scr, screen, "HzSwMassText", [(f[5], DIM, _t("TXT_KEY_HZ_SU_NO_PART"))], cx, y, cw, L["lh"])
	q = info["quarries"]
	text = _t("TXT_KEY_HZ_SU_MASS", (info["mass"], info["cap"], u"+%d" % info["income"], q[0], q[1], q[2],
		info["affordable"], info["cost"]))
	return y + _multi(scr, screen, "HzSwMassText", [(f[5], LIGHT, text)], cx, y, cw, L["lh"])


def _gives(use, info):
	"""What a use gives now, from the markers the capital holds (the numbers of CONTENT_PLAN_R16 D)."""
	R, I, M = info["markers"]
	if use == 0 and R > 0:
		return _t("TXT_KEY_HZ_SU_GIVES_RESEARCH", (_num(R * _const("RESEARCH_FLAT")),
			_pct((R // 4) * _const("RESEARCH_PCT_PER_4"))))
	if use == 1 and I > 0:
		return _t("TXT_KEY_HZ_SU_GIVES_INDUSTRY", (_num(I * _const("INDUSTRY_FLAT")), _pct(I * _const("INDUSTRY_PCT"))))
	if use == 2 and info["sails"] > 0:
		return _t("TXT_KEY_HZ_SU_GIVES_SAILS", (_pct(min(_const("SAIL_CAP"), info["sails"] * _const("SAIL_PCT"))),))
	if use == 3 and M > 0:
		return _t("TXT_KEY_HZ_SU_GIVES_MIRRORS", (_pct(M * _const("MIRROR_PCT")),))
	return _t("TXT_KEY_HZ_SU_GIVES_NOTHING")


def _dial(scr, screen, f, L, HS, s, info, iViewer, y):
	"""Four rows "Research [-] 5/8 [+] gives ..."; nothing without a part (the mass block says why)."""
	if info is None:
		return y
	cx, cy, cw, ch = L["column"]
	lh = L["lh"]
	y = _heading(scr, screen, f, L, "HzSwDialHead", _t("TXT_KEY_HZ_SU_DIAL_HEAD", (info["points"],)), y)
	steps = _const("DIAL_STEPS")
	names = []
	wName = 0
	for k in range(4):
		names.append(_t(USE_KEYS[k]))
		wName = max(wName, _tw(names[k], f[4]))
	xDown = cx + int(wName) + 14
	xVal = xDown + int(_tw(u"[-]", f[4])) + 10
	xUp = xVal + int(_tw(u"%d/%d" % (steps, steps), f[4])) + 10
	xGive = xUp + int(_tw(u"[+]", f[4])) + 14
	right = cx + cw
	d = info["dial"]
	dial = []
	for abbr, use in DIAL_WIDGETS:
		_text(scr, screen, "HzSwDialName" + abbr, f[4], LIGHT, names[use], cx, y, xDown - 6)
		bDown = d[use] > 0
		bUp = d[use] < steps
		col = GOLD
		if not bDown:
			col = DIM
		_text(scr, screen, "HzSwDial" + abbr + "Down", f[4], col, u"[-]", xDown, y, xVal - 2, bDown)
		_text(scr, screen, "HzSwDialVal" + abbr, f[4], LIGHT, u"%d/%d" % (d[use], steps), xVal, y, xUp - 2)
		col = GOLD
		if not bUp:
			col = DIM
		_text(scr, screen, "HzSwDial" + abbr + "Up", f[4], col, u"[+]", xUp, y, xGive - 2, bUp)
		_text(scr, screen, "HzSwDialGive" + abbr, f[5], DIM, _gives(use, info), xGive, y, right)
		dial.append((use, d[use], bDown, bUp))
		y += lh
	LAST["dial"] = dial
	y += 4
	return y + _multi(scr, screen, "HzSwDialHint", [(f[5], DIM, _t("TXT_KEY_HZ_SU_DIAL_HINT"))], cx, y, cw, lh)


def _ownerCells(s, rows, iViewer, f):
	"""[(cells, colour tag, fields, ours)] per row: empire, fields, share, beam; unknown powers and fallen empires in one
	row each."""
	out = []
	unknown = [0, 0, 0]
	nobody = [0, 0]
	for r in rows:
		if r["rel"] == "unknown":
			unknown[0] += r["fields"]
			unknown[1] += r["permille"]
			unknown[2] += r["points"]
			continue
		if r["rel"] == "nobody":
			nobody[0] += r["fields"]
			nobody[1] += r["permille"]
			continue
		name = r["adj"] or u"?"
		if r["rel"] == "own":
			name = _t("TXT_KEY_HZ_SU_US", (name,))
		col = _ownerColors(r["owner"], r["rel"])[1]
		out.append(([name, u"%d" % r["fields"], u"%d.%d%%" % (r["permille"] // 10, r["permille"] % 10),
			u"%d" % r["points"]], col, r["fields"], r["rel"] == "own"))
	if unknown[0] > 0:
		out.append(([_t("TXT_KEY_HZ_SU_UNKNOWN"), u"%d" % unknown[0], u"%d.%d%%" % (unknown[1] // 10, unknown[1] % 10),
			u"%d" % unknown[2]], DIM, unknown[0], False))
	out.sort(lambda a, b: cmp(-a[2], -b[2]))
	if nobody[0] > 0:
		out.append(([_t("TXT_KEY_HZ_SU_NOBODY"), u"%d" % nobody[0], u"%d.%d%%" % (nobody[1] // 10, nobody[1] % 10),
			u"-"], DIM, nobody[0], False))
	return out


def _columns(x0, width, need):
	"""[(x, w)]: each column as wide as its widest text needs, the free width shared out in OWNER_COLS; when the room is
	too narrow, the widest columns give way down to a common width."""
	total = 0
	for n in need:
		total += n
	ws = []
	if total <= width:
		free = width - total
		for k in range(len(need)):
			ws.append(need[k] + free * OWNER_COLS[k] // 100)
	else:
		lo = 0
		hi = max(need)
		while hi - lo > 1:
			mid = (lo + hi) // 2
			t = 0
			for n in need:
				t += min(n, mid)
			if t <= width:
				lo = mid
			else:
				hi = mid
		for n in need:
			ws.append(min(n, lo))
	xs = []
	x = x0
	for w in ws:
		xs.append((x, w))
		x += w
	return xs


def _owners(scr, screen, f, L, HS, s, rows, iViewer, y):
	cx, cy, cw, ch = L["column"]
	lh = L["lh"]
	bottom = cy + ch
	y = _heading(scr, screen, f, L, "HzSwOwnHead", _t("TXT_KEY_HZ_SU_OWNERS_HEAD"), y)
	cells = _ownerCells(s, rows, iViewer, f)
	if not cells:
		return y + _multi(scr, screen, "HzSwOwnNone", [(f[5], DIM, _t("TXT_KEY_HZ_SU_NO_FIELDS"))], cx, y, cw, lh)
	heads = [_t("TXT_KEY_HZ_SU_COL_EMPIRE"), _t("TXT_KEY_HZ_SU_COL_FIELDS"), _t("TXT_KEY_HZ_SU_COL_SHARE"),
		_t("TXT_KEY_HZ_SU_COL_BEAM")]
	need = []
	for k in range(4):
		n = _tw(heads[k], f[4])
		for c, col, nf, bOwn in cells:
			n = max(n, _tw(c[k], f[5]))
		need.append(int(n) + 10)
	xs = _columns(cx, cw, need)
	LAST["cols"] = xs
	for k in range(4):
		x, w = xs[k]
		_text(scr, screen, "HzSwOwnH%d" % k, f[4], GOLD, heads[k], x, y, x + w - 6)
	y += lh + 2
	room = (bottom - y) // lh
	shown = len(cells)
	more = 0
	if shown > room:
		shown = max(0, room - 1)
		more = len(cells) - shown
		# review r16-rev-py: our own row is never hidden under "and N more" - it takes the last row shown
		own = -1
		for i in range(len(cells)):
			if cells[i][3]:
				own = i
		if own >= shown and shown > 0:
			cells = cells[:shown - 1] + [cells[own]] + cells[shown - 1:own] + cells[own + 1:]
	for i in range(shown):
		c, col, nf, bOwn = cells[i]
		for k in range(4):
			x, w = xs[k]
			_text(scr, screen, "HzSwOwn%d_%d" % (i, k), f[5], col, c[k], x, y, x + w - 6)
		y += lh
	if more:
		_text(scr, screen, "HzSwOwnMore", f[5], DIM, _t("TXT_KEY_HZ_SU_MORE", (more,)), cx, y, cx + cw)
		y += lh
	LAST["owners"] = (shown, more)
	return y
