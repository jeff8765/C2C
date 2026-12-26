# Helpers for the Stage P picture scenarios (Python 2.4, tabs; execfile'd by r13_P_*.py into the scenario namespace)
# (r13-bench, 2026-12-06; paper content\r13\BENCH_R13.md "Stage P"). Lines "R13P ...".
from CvPythonExtensions import *
GC = CyGlobalContext()
HOLD = {}


def plog(s):
	log("R13P " + s)


def T(s):
	return GC.getInfoTypeForString(s)


def tname(i, kind="terrain"):
	if i < 0:
		return "-"
	if kind == "terrain":
		return GC.getTerrainInfo(i).getType()
	if kind == "feature":
		return GC.getFeatureInfo(i).getType()
	return str(i)


def holdClock(seconds, key):
	import time
	t = time.clock()
	if not HOLD.has_key(key):
		HOLD[key] = t + seconds
	if t < HOLD[key]:
		_SQ.insert(0, ("call", (holdClock, (seconds, key))))


def holdFile(path, key, maxs=900):
	"""a queue step that stays at the head of the queue until the file exists (a human-side step outside the game, e.g.
	the guarded click) or maxs seconds passed"""
	import os, time
	t = time.clock()
	if not HOLD.has_key(key):
		HOLD[key] = t + maxs
		plog("HOLD %s: waiting for %s" % (key, path))
	if os.path.exists(path):
		plog("HOLD %s: file there - going on" % key)
		return
	if t > HOLD[key]:
		plog("HOLD %s: gave up after %d s" % (key, maxs))
		return
	_SQ.insert(0, ("call", (holdFile, (path, key, maxs))))


def noEvents():
	try:
		GC.getGame().setOption(T("GAMEOPTION_NO_EVENTS"), True)
	except:
		pass


def deselect():
	try:
		CyInterface().clearSelectionList()
	except:
		pass
	try:
		CyInterface().clearSelectedCities()
	except:
		pass


def DT():
	import HzDeepTime
	return HzDeepTime


def rec():
	return DT()._records()


def recLine(where):
	r = rec()
	if r is None:
		plog("RECORD %s: none" % where)
		return
	pulse = r.get("pulse")
	ps = "-"
	if pulse is not None:
		try:
			ps = "%s pos %d" % (pulse.get("id", "?"), pulse.get("pos", -1))
		except:
			ps = "yes"
	plog("RECORD %s: turn %d v=%s ice=%s ep=%s ph=%s win=%s ans=%s lead=%s q=%s pulse=%s kept=%s road=%d roadMsg=%s" % (where,
		GC.getGame().getGameTurn(), r.get("v"), r.get("ice"), r.get("ep"), r.get("ph"), r.get("win"), r.get("ans"),
		r.get("lead"), [e[0] for e in r.get("q", [])], ps, r.get("kept") is not None, len(r.get("road", {})),
		r.get("roadMsg", {})))


def cities(iPlayer):
	pl = GC.getPlayer(iPlayer)
	out = []
	c, it = pl.firstCity(False)
	while c:
		if c.getX() >= 0:
			out.append(c)
		c, it = pl.nextCity(it, False)
	return out


def allCities():
	out = []
	for i in xrange(GC.getMAX_PLAYERS()):
		p = GC.getPlayer(i)
		if p is not None and p.isAlive():
			out.extend(cities(i))
	return out


def dist(x0, y0, x1, y1):
	M = GC.getMap()
	try:
		return plotDistance(x0, y0, x1, y1)
	except:
		return max(abs(x0 - x1), abs(y0 - y1))


def around(x, y, r):
	M = GC.getMap()
	w = M.getGridWidth()
	h = M.getGridHeight()
	bx = M.isWrapX()
	by = M.isWrapY()
	out = []
	for dx in xrange(-r, r + 1):
		for dy in xrange(-r, r + 1):
			nx = x + dx
			ny = y + dy
			if bx:
				nx = nx % w
			if by:
				ny = ny % h
			if 0 <= nx < w and 0 <= ny < h:
				out.append(M.plot(nx, ny))
	return out


def overlayCounts():
	"""(items, held, counts by colour kind) of DT's overlay list now"""
	r = DT()._ensure()
	items, held = DT()._overlayItems(r)
	cnt = {}
	for it in items:
		cnt[it[6]] = cnt.get(it[6], 0) + 1
	return items, held, cnt


def overlayOn():
	n = DT().overlay(True)
	plog("OVERLAY on: %s coloured plots" % n)


def overlayOff():
	DT().overlay(False)
	plog("OVERLAY off")


def worldOpen():
	import HzHistory
	HzHistory.show()
	s = HzHistory.screen()
	s.tab = 2
	s.drawTabs()
	s.drawPage()
	plog("WORLD tab drawn; screen open %s" % s.isOpen())


def worldClose():
	import HzHistory
	HzHistory.hide()
	plog("WORLD screen closed; open %s" % HzHistory.screen().isOpen())


def wonderClose():
	import CvScreensInterface
	import CvScreenEnums
	s = CvScreensInterface.screenMap.get(CvScreenEnums.WONDER_MOVIE_SCREEN)
	if s is not None and hasattr(s, "screenId"):
		CyGInterfaceScreen("WonderMovieScreen", CvScreenEnums.WONDER_MOVIE_SCREEN).hideScreen()
		plog("a wonder screen was open: closed")


def mouseOver(tag):
	try:
		p = CyInterface().getMouseOverPlot()
		plog("MOUSEOVER %s: plot (%d,%d) %s" % (tag, p.getX(), p.getY(), tname(p.getTerrainType())))
	except:
		plog("MOUSEOVER %s: no plot" % tag)


def glide(x, y, hold):
	log("R12IN GLIDE %d %d %d" % (x, y, hold))


def key(k):
	log("R12IN KEY %s" % k)


def popupUp(tag):
	try:
		plog("POPUP %s: interface focused %s" % (tag, CyInterface().isFocused()))
	except:
		pass


HOV = {}


def hoverSeek(tx, ty, sx, sy, n, name):
	"""closed loop: glide to client (sx, sy), then (queued) check the plot under the cursor; correct by the plot
	difference (about 90 px per plot across, 70 px per plot down at zoom 0.28) up to n times, then picture"""
	glide(sx, sy, 7)
	HOV["at"] = (sx, sy)
	_SQ.insert(0, ("call", (_hoverCheck, (tx, ty, n, name))))
	_SQ.insert(0, ("wait", (3.0,)))


def _hoverCheck(tx, ty, n, name):
	sx, sy = HOV["at"]
	try:
		p = CyInterface().getMouseOverPlot()
		gx, gy = p.getX(), p.getY()
	except:
		gx, gy = -1, -1
	plog("HOVER try at (%d,%d): plot (%d,%d), want (%d,%d)" % (sx, sy, gx, gy, tx, ty))
	if (gx, gy) == (tx, ty) or n <= 0 or gx < 0:
		_SQ.insert(0, ("shot", (name, False)))
		_SQ.insert(0, ("wait", (0.5,)))
		return
	nx = sx + (tx - gx) * 90
	ny = sy - (ty - gy) * 70
	nx = max(300, min(1300, nx))
	ny = max(120, min(700, ny))
	_SQ.insert(0, ("call", (hoverSeek, (tx, ty, nx, ny, n - 1, name))))
	_SQ.insert(0, ("wait", (5.0,)))
