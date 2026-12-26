# Scenario for the bench hook (Python 2.4, tabs): PICTURES of round 11 "Grandeur" - BENCH_BRIEF_R11 B6 (SHOTS.md).
# Needs an UNLOCKED session, the display awake and the game window in front: bench.py ... autorun=0 "ctl:revpopup=0"
# "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" (player 0 human, the scene still at turn 0).  r11-bench.
#   scn_mode=screens  the technology screen at 181 columns: pictures at scroll positions across the whole width (first
#                     column, 25, 30, 60, 100, 140, 165, the last) and at both ends of the three LONGEST arrows (the
#                     prerequisite links that span most columns); a scroll sweep over the whole tree (no exception);
#                     the civics screen in both display types (21 categories), the Foreign Advisor's Info tab
#   scn_mode=city     a city of the human player: WM resources in its resource list (all three tabs), the Civilopedia
#                     page of a WM resource and of a JC corporation, the city with a JC headquarters, three WN
#                     improvements drawn on tiles next to it (a wrong KFM kills the exe - that is then the finding),
#                     six wonder splashes, the build list with six round-11 units
#   scn_mode=tile     the camera on a WM resource tile at the centre of the view (for a mouse-hover of its help text)
# Other keys: scn_lists (r11_lists.tsv), scn_frontwait (10), scn_toastwait (12), scn_zclose (0.08), scn_zdef (0.28)
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "grandeur_lib.py"), globals())
PX = {"mode": cfg.get("scn_mode", "screens"), "rows": [], "used": [], "err": []}


def plog(s):
	log("PIC " + s)


def readLists():
	path = cfg.get("scn_lists", os.path.join(_D, "r11_lists.tsv"))
	for line in open(path, "r").readlines():
		parts = line.rstrip("\r\n").split("\t")
		if len(parts) < 3:
			continue
		d = {}
		if len(parts) > 3:
			for kv in parts[3].split(";"):
				if kv.find("=") > 0:
					k, v = kv.split("=", 1)
					d[k] = v
		PX["rows"].append((parts[0], parts[1], parts[2], d))


def rows(kind):
	return [r for r in PX["rows"] if r[0] == kind]


def call(what, fn, *args):
	try:
		fn(*args)
		return True
	except:
		fail("PIC %s" % what)
		PX["err"].append(what)
		return False


def debugOn():
	G = GC.getGame()
	if not G.isDebugMode():
		G.toggleDebugMode()


def quietUnits():
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	scout = None
	for u in list(pl.units()):
		if GC.getUnitInfo(u.getUnitType()).isFound():
			u.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
		elif scout is None:
			scout = u
	CyInterface().clearSelectionList()
	if scout is not None:
		CyInterface().selectUnit(scout, True, False, False)


def setResearch():
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	if pl.getCurrentResearch() >= 0:
		return
	for i in xrange(GC.getNumTechInfos()):
		if pl.canResearch(i, False, False):
			pl.pushResearch(i, True)
			return


def wonderClose():
	import CvScreensInterface
	import CvScreenEnums
	s = CvScreensInterface.screenMap.get(CvScreenEnums.WONDER_MOVIE_SCREEN)
	if s is not None and hasattr(s, "screenId"):
		CyGInterfaceScreen("WonderMovieScreen", CvScreenEnums.WONDER_MOVIE_SCREEN).hideScreen()


def eraClose():
	"""close the era splash ("You have entered the ... era!") that the granted technologies open, and a wonder /
	discovery screen if one is open (tapestry_pictures.hideSplashes / wonderClose)"""
	import CvScreenEnums
	for e in xrange(GC.getNumEraInfos()):
		try:
			CyGInterfaceScreen("EraMovieScreen" + str(e), CvScreenEnums.ERA_MOVIE_SCREEN).hideScreen()
		except:
			pass
	try:
		import CvScreensInterface
		s = CvScreensInterface.screenMap.get(12)
		if s is not None:
			s.getScreen().hideScreen()
	except:
		pass
	wonderClose()


def clearAll():
	for k in (1, 2, 3):
		do(eraClose)
		wait(1)


def grantUpTo(x):
	iP = GC.getGame().getActivePlayer()
	team = GC.getTeam(GC.getPlayer(iP).getTeam())
	n = 0
	# on AI autoplay for the grant: the era popups ("You have entered the ... era!") go to a human player only
	# (CvPlayer::addPopup drops them otherwise) - run r11b6_city2 had one in front of the pictures
	GC.getGame().setAIAutoPlay(iP, 1)
	for i in xrange(GC.getNumTechInfos()):
		ti = GC.getTechInfo(i)
		if not ti.isDisable() and ti.getGridX() <= x and not team.isHasTech(i):
			team.setHasTech(i, True, iP, False, False)
			n += 1
	GC.getGame().setAIAutoPlay(iP, 0)
	plog("%d technologies up to column %d given to the human player (no announcement)" % (n, x))


def quietCity(x, y, pop):
	G = GC.getGame()
	iP = G.getActivePlayer()
	pl = GC.getPlayer(iP)
	G.setAIAutoPlay(iP, 1)
	c = pl.initCity(x, y)
	G.setAIAutoPlay(iP, 0)
	c.setCulture(iP, 200000, True)
	c.setPopulation(pop)
	return c


# ------------------------------------------------------------------------------------------------ screens
def tc():
	import CvScreensInterface
	import CvScreenEnums
	return CvScreensInterface.screenMap[CvScreenEnums.TECH_CHOOSER]


def treeTargets():
	byX = {}
	r11 = {}
	for r in rows("X"):
		r11[r[1]] = 1
	links = []
	for i in xrange(GC.getNumTechInfos()):
		ti = GC.getTechInfo(i)
		if ti.isDisable() or ti.getGridX() < 1:
			continue
		x = ti.getGridX()
		if not byX.has_key(x) or (r11.has_key(ti.getType()) and not r11.has_key(GC.getTechInfo(byX[x]).getType())):
			byX[x] = i
		for j in orList(i) + andList(i):
			if j >= 0 and not GC.getTechInfo(j).isDisable():
				links.append((x - GC.getTechInfo(j).getGridX(), i, j))
	xs = sorted(byX.keys())
	out = [("col%03d_first" % xs[0], byX[xs[0]])]
	for c in (25, 30, 60, 100, 140, 165):
		if byX.has_key(c):
			out.append(("col%03d" % c, byX[c]))
	out.append(("col%03d_last" % xs[-1], byX[xs[-1]]))
	links.sort()
	links.reverse()
	k = 0
	for span, i, j in links[:3]:
		k += 1
		out.append(("arrow%d_span%d_from_%s" % (k, span, tshort(j).lower()), j))
		out.append(("arrow%d_span%d_to_%s" % (k, span, tshort(i).lower()), i))
	plog("tree targets: %s; three longest arrows: %s" % (", ".join([n for n, i in out]), ["%s->%s (%d columns)" % (tshort(j), tshort(i), s) for s, i, j in links[:3]]))
	return out


def treeInfo():
	t = tc()
	plog("tech chooser: screen %dx%d, column pitch %s px, panel %s..%s px, eras %s" % (getattr(t, "xRes", -1), getattr(t, "yRes", -1),
		getattr(t, "xCellDist", "?"), getattr(t, "minX", "?"), getattr(t, "maxX", "?"), getattr(t, "iNumEras", "?")))


def treeClose():
	tc().screen().hideScreen()


def treeSweep():
	t = tc()
	try:
		mx = t.maxX - t.xRes - t.minX
	except:
		PX["err"].append("tree extent")
		return
	nErr = 0
	for s in xrange(81):
		if not call("scrollTo %d" % (mx * s / 80), t.scrollTo, mx * s / 80):
			nErr += 1
			if nErr > 3:
				break
	call("scroll past the end", t.scrollTo, mx + 5000)
	call("scroll before the start", t.scrollTo, -5000)
	check("B6T", nErr == 0, "tech chooser: the whole tree in 80 scroll steps (0..%d px) and past both ends without an exception" % mx)


def civScreen():
	import CvScreensInterface
	import CvScreenEnums
	return CvScreensInterface.screenMap[CvScreenEnums.CIVICS_SCREEN]


def civOpen():
	import CvScreensInterface
	s = civScreen()
	PX["civ0"] = (s.iTab, s.iType)
	call("open the civics screen", CvScreensInterface.showCivicsScreen)


def civToggle():
	s = civScreen()
	s.iType = (s.iType + 1) % 2
	call("civics screen, other display", s.drawContents, s.getScreen())


def civClose():
	s = civScreen()
	if PX.has_key("civ0"):
		s.iTab, s.iType = PX["civ0"]
	call("close the civics screen", s.getScreen().hideScreen)


def faOpen():
	import CvScreensInterface
	import CvScreenEnums
	fa = CvScreensInterface.screenMap[CvScreenEnums.FOREIGN_ADVISOR]
	PX["fa0"] = fa.iTab
	fa.iTab = 4
	call("open the Foreign Advisor, Info tab", CvScreensInterface.showForeignAdvisorScreen, [-1])


def faClose():
	import CvScreensInterface
	import CvScreenEnums
	fa = CvScreensInterface.screenMap[CvScreenEnums.FOREIGN_ADVISOR]
	call("close the Foreign Advisor", fa.getScreen().hideScreen)
	fa.iTab = PX.get("fa0", 0)


def screensMode():
	import CvScreensInterface
	quietUnits()
	setResearch()
	wait(float(cfg.get("scn_frontwait", "10")))
	do(wonderClose)
	wait(float(cfg.get("scn_toastwait", "12")))
	do(call, "open the tech chooser", CvScreensInterface.showTechChooser)
	wait(4)
	do(treeInfo)
	for name, i in treeTargets():
		do(call, "scroll to %s" % name, tc().scrollToTech, i)
		wait(2.5)
		shot("tree_" + name)
	do(treeSweep)
	wait(1)
	do(call, "close the tech chooser", treeClose)
	wait(1.5)
	do(civOpen)
	wait(3)
	shot("civics_type_a")
	do(civToggle)
	wait(3)
	shot("civics_type_b")
	do(civClose)
	wait(1.5)
	do(faOpen)
	wait(3)
	shot("foreign_advisor_info")
	do(faClose)
	wait(1)


# ------------------------------------------------------------------------------------------------ city
def homeSite():
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	sp = pl.getStartingPlot()
	MAP = GC.getMap()
	for dx in xrange(-7, 8):
		for dy in xrange(-7, 8):
			q = MAP.plot(sp.getX() + dx, sp.getY() + dy)
			if q is not None and q.getX() >= 0 and q.getFeatureType() >= 0 and GC.getFeatureInfo(q.getFeatureType()).getType().find("_PLATY_") >= 0:
				q.setFeatureType(-1, 0)
	return sp


def picks(kind, n, key):
	"""n rows of a kind spread over the technology columns (first, ..., last)"""
	rs = []
	for r in rows(kind):
		t = T(r[3].get(key, ""))
		if t >= 0 and T(r[1]) >= 0 and not r[3].get("space"):
			rs.append((GC.getTechInfo(t).getGridX(), r[1], r))
	rs.sort()
	if len(rs) <= n:
		return [r for x, ty, r in rs]
	out = []
	for k in xrange(n):
		out.append(rs[k * (len(rs) - 1) / (n - 1)][2])
	return out


def cityTabs(iB, iR):
	import CvScreensInterface
	import CvScreenEnums
	mi = CvScreensInterface.mainInterface
	if mi.InCity is None:
		plog("city tabs: no city screen is up")
		return
	screen = CyGInterfaceScreen("MainInterface", CvScreenEnums.MAIN_INTERFACE)
	mi.iShowBuildings = iB
	mi.buildCityListLeft(screen, mi.InCity)
	mi.iShowBonus = iR
	mi.buildCityListRight(screen, mi.InCity)


def queueUnits(c):
	"""six round-11 units the city can train now, spread over the list, put into its production queue (so that their
	buttons show in the city screen's queue as well as in the build list)"""
	ok_ = []
	for r in rows("U"):
		u = T(r[1])
		if u >= 0 and c.canTrain(UnitTypes(u), False, False, True, False):
			ok_.append(r[1])
	pick = []
	if ok_:
		for k in xrange(min(6, len(ok_))):
			pick.append(ok_[k * (len(ok_) - 1) / max(1, min(6, len(ok_)) - 1)])
	for ty in pick:
		c.pushOrder(OrderTypes.ORDER_TRAIN, T(ty), -1, False, False, True, False)
	plog("%d round-11 units trainable in the city now; queued: %s" % (len(ok_), pick))


def cityMode():
	G = GC.getGame()
	iP = G.getActivePlayer()
	pl = GC.getPlayer(iP)
	sp = homeSite()
	wm = rows("R")
	jc = rows("C")
	wn = rows("I")
	units = picks("U", 6, "tech")
	wonders = picks("B", 40, "tech")
	wonders = [r for r in wonders if r[3].get("ww")][:6]
	maxX = 0
	for r in wm + jc + units:
		for k in ("reveal", "trade", "tech"):
			t = T(r[3].get(k, ""))
			if t >= 0 and GC.getTechInfo(t).getGridX() > maxX:
				maxX = GC.getTechInfo(t).getGridX()
	grantUpTo(maxX)
	quietUnits()
	setResearch()
	debugOn()
	c = quietCity(sp.getX(), sp.getY(), 16)
	c.changeExtraHappiness(40)
	c.changeExtraHealth(40)
	n = 0
	for r in wm:
		b = T(r[1])
		if b >= 0:
			c.changeFreeBonus(b, 1)
			n += int(c.hasBonus(b))
	plog("city %s at (%d, %d): %d of %d WM resources counted in it" % (asc(c.getName()), c.getX(), c.getY(), n, len(wm)))
	# a JC headquarters and its corporation
	if jc:
		hq = [r for r in rows("B") if r[2] == "JC"]
		iC = T(jc[0][1])
		if hq:
			call("JC headquarters", c.changeHasBuilding, T(hq[0][1]), True)
		call("JC corporation in the city", c.setHasCorporation, iC, True, False, False)
		plog("JC: %s headquarters %s, corporation active %s" % (jc[0][1], hq and hq[0][1], c.isHasCorporation(iC)))
	# WN improvements on three tiles beside the city
	MAP = GC.getMap()
	put = []
	for r in wn[:3]:
		im = T(r[1])
		for dx, dy in ((2, 0), (2, 1), (2, -1), (-2, 0), (0, 2), (0, -2)):
			q = MAP.plot(c.getX() + dx, c.getY() + dy)
			if q is None or q.isCity() or q.isWater() or (q.getX(), q.getY()) in put:
				continue
			q.setFeatureType(-1, 0)
			q.setImprovementType(im)
			put.append((q.getX(), q.getY()))
			plog("WN: %s on (%d, %d), %s" % (r[1], q.getX(), q.getY(), GC.getTerrainInfo(q.getTerrainType()).getType()))
			break
	wait(float(cfg.get("scn_frontwait", "10")))
	do(wonderClose)
	wait(float(cfg.get("scn_toastwait", "12")))
	clearAll()
	zc = float(cfg.get("scn_zclose", "0.08"))
	zd = float(cfg.get("scn_zdef", "0.28"))
	interface("hideall")
	for k in xrange(len(put)):
		look(put[k][0], put[k][1], zc)
		shot("wn_%d_close" % (k + 1))
	if put:
		look(put[0][0], put[0][1], zd)
		shot("wn_default")
	interface("show")
	city_screen(c)
	wait(3)
	clearAll()
	for iB, iR, tag in ((0, 1, "tab1"), (1, 2, "tab2"), (2, 3, "tab3")):
		do(cityTabs, iB, iR)
		wait(1.5)
		shot("city_%s" % tag)
	city_close()
	wait(1)
	if wm:
		pedia("bonus", wm[0][1])
		wait(3)
		shot("pedia_wm_%s" % wm[0][1].replace("BONUS_HZ_", "").lower())
		pedia_close()
		wait(1)
	if jc:
		pedia("corporation", jc[0][1])
		wait(3)
		shot("pedia_jc_%s" % jc[0][1].replace("CORPORATION_HZ_", "").lower())
		pedia_close()
		wait(1)
	for r in wonders:
		splash(r[1], c)
		wait(4)
		shot("splash_%s" % r[1].replace("BUILDING_HZ_", "").lower())
		do(wonderClose)
		wait(2)
	do(queueUnits, c)
	city_screen(c)
	wait(3)
	clearAll()
	shot("city_build_list")
	city_close()


def tileMode():
	G = GC.getGame()
	sp = homeSite()
	wm = rows("R")
	grantUpTo(max([GC.getTechInfo(T(r[3].get("reveal"))).getGridX() for r in wm if T(r[3].get("reveal", "")) >= 0] or [0]))
	quietUnits()
	setResearch()
	debugOn()
	c = quietCity(sp.getX(), sp.getY(), 8)
	MAP = GC.getMap()
	q = MAP.plot(c.getX() + 1, c.getY())
	if q is not None and wm:
		q.setFeatureType(-1, 0)
		q.setBonusType(T(wm[0][1]))
		plog("tile: %s on (%d, %d)" % (wm[0][1], q.getX(), q.getY()))
	wait(float(cfg.get("scn_frontwait", "10")))
	look(q.getX(), q.getY(), float(cfg.get("scn_zdef", "0.28")))
	wait(3)
	shot("tile_centre")
	wait(float(cfg.get("scn_hover", "40")))
	shot("tile_hover")


def holdFile(path):
	"""a queue step that waits (puts itself back at the head of the picture queue) until a file exists - the bench
	owner writes it after looking at the picture before"""
	if not os.path.isfile(path):
		_SQ.insert(0, ("call", (holdFile, (path,))))


HOLD = {}


def holdClock(seconds, key):
	import time
	t = time.clock()
	if not HOLD.has_key(key):
		HOLD[key] = t + seconds
	if t < HOLD[key]:
		_SQ.insert(0, ("call", (holdClock, (seconds, key))))


def saveTo(path):
	import time
	t0 = time.clock()
	GC.getGame().saveGame(path)
	plog("saved to %s in %.1f s (%d bytes)" % (path, time.clock() - t0, os.path.isfile(path) and os.path.getsize(path) or -1))


def civicsAt(o):
	"""the civics screen (list display) with category o in view"""
	import CvScreensInterface
	s = civScreen()
	call("open the civics screen", CvScreensInterface.showCivicsScreen)
	try:
		scr = s.getScreen()
		plog("civics screen: display %s tab %s" % (getattr(s, "iType", "?"), getattr(s, "iTab", "?")))
	except:
		pass


def recalcMode():
	"""a loaded COPY of the player's save (stage on, player 0 human, no autoplay): the recalculation question is the
	first popup; picture, then wait for recalc_go.txt (written by the bench owner after the guarded click), let the
	game work, save to scn_savefile (a NEW name in the bench's folder), picture, the civics screen"""
	d = outdir
	wait(float(cfg.get("scn_frontwait", "12")))
	shot("recalc_popup", differ=False)
	do(plog, "waiting for recalc_go.txt (the click on Yes)")
	do(holdFile, os.path.join(d, "recalc_go.txt"))
	do(plog, "recalc_go.txt seen")
	do(holdClock, float(cfg.get("scn_after", "60")), "after")
	shot("after_click", differ=False)
	sp = cfg.get("scn_savefile")
	if sp:
		do(saveTo, sp)
	do(civOpen)
	wait(3)
	shot("civics_after_recalc", differ=False)
	do(civClose)
	wait(1)

def onStart():
	try:
		readLists()
		plog("mode %s; player %d human %s; %d list rows" % (PX["mode"], GC.getGame().getActivePlayer(), GC.getPlayer(GC.getGame().getActivePlayer()).isHuman(), len(PX["rows"])))
		if PX["mode"] == "screens":
			screensMode()
		elif PX["mode"] == "city":
			cityMode()
		elif PX["mode"] == "tile":
			tileMode()
		elif PX["mode"] == "recalc":
			recalcMode()
	except:
		fail("grandeur_pictures")
	do(lambda: check("B6E", not PX["err"], "no screen call failed %s" % PX["err"]))
	then_finish("pictures done")
