# Scenario for the bench hook (Python 2.4, in the game): PICTURES of round 7 "Tapestry" (SHOTS.md).  Needs an UNLOCKED
# Windows session, the display awake and the game window in front (bench.py ... autorun=0 "ctl:revpopup=0" "ctl:wake=1"
# "ctl:front=1" "ctl:frontwhen=SCENARIO loaded"): player 0 stays human and the scene stays still at turn 0.
#   scn_mode=map    the 17 resource models - each on flat land (the three hill resources also on a hill, the three sea
#                   resources on the coast), without and with its improvement, close and at the default zoom; three
#                   models in one frame; a re-homed core ship beside one that was not moved (RH3)
#   scn_mode=ui     a city screen with new buildings and with the new resources in its resource bar, pedia pages (a
#                   new resource, a building that needs one, a re-homed unit, a guide page), three wonder splash
#                   screens, and last a story popup (nothing unattended can close it)
#   scn_mode=glyph  the screens with resource glyphs only (run it at a low resolution: the small font texture)
# Other keys: scn_only (resource short names for map mode, e.g. "GINSENG,OYSTERS"), scn_zclose (0.08), scn_zdef (0.28),
# scn_lists (r7_lists.tsv)
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "tapestry_buildings.py"), globals())
PX = {"mode": cfg.get("scn_mode", "map"), "placed": [], "used": []}
IMP = {"plant": "IMPROVEMENT_PLANTATION", "mine": "IMPROVEMENT_MINE", "quarry": "IMPROVEMENT_QUARRY", "sea": "IMPROVEMENT_FISHING_BOATS"}


def plog(s):
	log("PIC " + s)


def debugOn():
	GAME = GC.getGame()
	if not GAME.isDebugMode():
		GAME.toggleDebugMode()
	plog("debug mode %s (the whole map is drawn, nothing is revealed)" % GAME.isDebugMode())


def quietUnits():
	"""settlers asleep (not killed: a player without city and settler is defeated at once), a scout selected"""
	iP = GC.getGame().getActivePlayer()
	pl = GC.getPlayer(iP)
	us = list(pl.units())
	iScout = T("UNIT_SCOUT")
	if us and iScout >= 0:
		pl.initUnit(iScout, us[0].getX(), us[0].getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
	scout = None
	n = 0
	for u in list(pl.units()):
		if GC.getUnitInfo(u.getUnitType()).isFound():
			u.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
			n += 1
		elif scout is None:
			scout = u
	CyInterface().clearSelectionList()
	if scout is not None:
		CyInterface().selectUnit(scout, True, False, False)
	plog("%d settler(s) asleep, a scout selected" % n)


def setResearch():
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	if pl.getCurrentResearch() >= 0:
		return
	for i in xrange(GC.getNumTechInfos()):
		if pl.canResearch(i, False, False):
			pl.pushResearch(i, True)
			plog("research set to %s" % GC.getTechInfo(i).getType())
			return


def hideSplashes():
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


def wonderClose():
	"""close the wonder / discovery screen - only if one is open (its Python object has its fields only then)"""
	import CvScreensInterface
	import CvScreenEnums
	s = CvScreensInterface.screenMap.get(CvScreenEnums.WONDER_MOVIE_SCREEN)
	if s is not None and hasattr(s, "screenId"):
		CyGInterfaceScreen("WonderMovieScreen", CvScreenEnums.WONDER_MOVIE_SCREEN).hideScreen()
		plog("a wonder screen was open: closed")


def clearScreens():
	for k in (1, 2, 3):
		do(wonderClose)
		do(hideSplashes)
		wait(1)


def grantTechs(names):
	iP = GC.getGame().getActivePlayer()
	team = GC.getTeam(GC.getPlayer(iP).getTeam())
	n = 0
	for s in names:
		i = T(s)
		if i >= 0 and not team.isHasTech(i):
			team.setHasTech(i, True, iP, False, False)
			n += 1
	plog("%d technologies given to the human player (no announcement)" % n)


def quietCity(x, y, pop):
	"""a city for the HUMAN player without the "name this settlement" popup (skipped while the player is on autoplay)"""
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	pl = GC.getPlayer(iP)
	GAME.setAIAutoPlay(iP, 1)
	c = pl.initCity(x, y)
	GAME.setAIAutoPlay(iP, 0)
	c.setCulture(iP, 200000, True)
	c.setPopulation(pop)
	return c


def chainOf(d):
	ch = lst(d, "chain")
	if "IMPROVEMENT_PLANTATION" in ch:
		return IMP["plant"]
	if "IMPROVEMENT_MINE" in ch:
		return IMP["mine"]
	if "IMPROVEMENT_QUARRY" in ch:
		return IMP["quarry"]
	if "IMPROVEMENT_FISHING_BOATS" in ch:
		return IMP["sea"]
	if ch:
		return ch[0]
	return ""


def sitePlots(x0, y0, bWater, n, gap):
	"""n free plots (land without hills, or coast water) round (x0, y0), nearest first, at least gap apart"""
	MAP = GC.getMap()
	out = []
	for r in xrange(2, 26):
		for dx in xrange(-r, r + 1):
			for dy in xrange(-r, r + 1):
				if max(abs(dx), abs(dy)) != r:
					continue
				p = MAP.plot(x0 + dx, y0 + dy)
				if not onMap(p) or p.isCity() or p.getNumUnits() > 0 or p.isPeak() or p.isImpassable():
					continue
				if p.isWater() != bWater:
					continue
				if bWater:
					if not p.isCoastal() and GC.getTerrainInfo(p.getTerrainType()).getType().find("COAST") < 0:
						continue
				elif EARTH not in plotCats(p):
					continue
				f = p.getFeatureType()
				if f >= 0 and GC.getFeatureInfo(f).getType().find("_PLATY_") >= 0:
					continue
				xy = (p.getX(), p.getY())
				if [1 for a in PX["used"] + out if dist(a, xy) < gap]:
					continue
				out.append(xy)
				if len(out) >= n:
					return out
	return out


def cleanPlot(p, bHill):
	p.setFeatureType(-1, 0)
	p.setImprovementType(-1)
	p.setRouteType(-1)
	if not p.isWater():
		if bHill and not p.isHills():
			p.setPlotType(PlotTypes.PLOT_HILLS, True, True)
		elif not bHill and p.isHills():
			p.setPlotType(PlotTypes.PLOT_LAND, True, True)


def setImp(xy, name):
	p = GC.getMap().plot(xy[0], xy[1])
	i = -1
	if name:
		i = T(name)
	p.setImprovementType(i)


def setBonus(xy, name):
	p = GC.getMap().plot(xy[0], xy[1])
	b = -1
	if name:
		b = T(name)
	p.setBonusType(b)


def mapMode():
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	pl = GC.getPlayer(iP)
	sp = pl.getStartingPlot()
	x0, y0 = sp.getX(), sp.getY()
	zc = float(cfg.get("scn_zclose", "0.08"))
	zd = float(cfg.get("scn_zdef", "0.28"))
	only = [s for s in cfg.get("scn_only", "").split(",") if s]
	rs = [r for r in rows("R") if not only or short(r[1]) in only]
	# the reveal technologies, so that the human player's own view shows the resources as a player sees them
	grantTechs([r[3].get("reveal", "") for r in rs if r[3].get("reveal")])
	debugOn()
	quietUnits()
	setResearch()
	PX["used"] = [(x0, y0)]
	land = sitePlots(x0, y0, False, len([r for r in rs if r[3].get("sea") != "1"]) + 6, 2)
	PX["used"] += land
	sea = sitePlots(x0, y0, True, 3, 2)
	plog("start plot (%d,%d); %d land plots and %d coast plots chosen for the models" % (x0, y0, len(land), len(sea)))
	wait(float(cfg.get("scn_frontwait", "10")))
	clearScreens()
	interface("hideall")
	li = 0
	si = 0
	n = 0
	for r in rs:
		name = short(r[1]).lower()
		d = r[3]
		bSea = d.get("sea") == "1"
		imp = chainOf(d)
		variants = [("", False)]
		if not bSea and d.get("hills") == "1" and d.get("flat") != "1":
			variants = [("", False), ("_hill", True)]		# a hill resource: the brief asks for flat land and for a hill
		for tag, bHill in variants:
			if bSea:
				if si >= len(sea):
					plog("%s: no coast plot" % name)
					continue
				xy = sea[si]
				si += 1
			else:
				if li >= len(land):
					plog("%s: no land plot" % name)
					continue
				xy = land[li]
				li += 1
			p = GC.getMap().plot(xy[0], xy[1])
			cleanPlot(p, bHill)
			p.setBonusType(T(r[1]))
			PX["placed"].append((r[1], xy, bHill))
			plog("%s%s on (%d,%d): %s, hills %s, water %s; improvement for the second pair of pictures: %s" % (name, tag, xy[0], xy[1],
				GC.getTerrainInfo(p.getTerrainType()).getType(), p.isHills(), p.isWater(), imp or "none"))
			look(xy[0], xy[1], zc)
			shot("res_%s%s_close" % (name, tag))
			look(xy[0], xy[1], zd)
			shot("res_%s%s_default" % (name, tag))
			if imp:
				do(setImp, xy, imp)
				wait(1)
				look(xy[0], xy[1], zc)
				shot("res_%s%s_improved_close" % (name, tag))
				look(xy[0], xy[1], zd)
				shot("res_%s%s_improved_default" % (name, tag))
				do(setImp, xy, "")
			n += 1
	# three models in one frame (the player's "map with three resource models")
	trio = sitePlots(x0, y0, False, 1, 3)
	if trio:
		bx, by = trio[0]
		k = 0
		for r in rs:
			if r[3].get("sea") == "1" or k >= 3:
				continue
			q = GC.getMap().plot(bx + k, by)
			if onMap(q) and not q.isWater() and not q.isPeak() and not q.isCity():
				cleanPlot(q, False)
				q.setBonusType(T(r[1]))
				k += 1
		look(bx + 1, by, 0.14)
		shot("map_three_models")
	run("RH3", shipLook, x0, y0, zc, zd)
	interface("show")


def shipLook(x0, y0, zc, zd):
	"""RH3: a re-homed core ship beside a ship that was not moved, on open water"""
	iP = GC.getGame().getActivePlayer()
	pl = GC.getPlayer(iP)
	MAP = GC.getMap()
	for moved, plain in (("UNIT_OUTRIGGER", "UNIT_GALLEY"), ("UNIT_CARRACK_MERCHANT", "UNIT_CARAVEL")):
		a = T(moved)
		b = T(plain)
		if a < 0 or b < 0:
			plog("RH3: %s / %s not in the game" % (moved, plain))
			continue
		spot = None
		for r in xrange(2, 30):
			for dx in xrange(-r, r + 1):
				for dy in xrange(-r, r + 1):
					if max(abs(dx), abs(dy)) != r:
						continue
					p = MAP.plot(x0 + dx, y0 + dy)
					q = MAP.plot(x0 + dx + 1, y0 + dy)
					if onMap(p) and onMap(q) and p.isWater() and q.isWater() and p.getNumUnits() == 0 and q.getNumUnits() == 0 \
							and p.getBonusType(-1) < 0 and q.getBonusType(-1) < 0 and not [1 for u in PX["used"] if dist(u, (p.getX(), p.getY())) < 2]:
						spot = (p, q)
						break
				if spot:
					break
			if spot:
				break
		if not spot:
			plog("RH3: no pair of free water plots")
			continue
		p, q = spot
		PX["used"] += [(p.getX(), p.getY()), (q.getX(), q.getY())]
		u1 = pl.initUnit(a, p.getX(), p.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
		u2 = pl.initUnit(b, q.getX(), q.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
		u1.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
		u2.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
		plog("RH3: %s at (%d,%d) beside %s at (%d,%d)" % (moved, p.getX(), p.getY(), plain, q.getX(), q.getY()))
		nm = moved.replace("UNIT_", "").lower()
		look(p.getX(), p.getY(), zc)
		shot("rh3_%s_beside_%s_close" % (nm, plain.replace("UNIT_", "").lower()))
		look(p.getX(), p.getY(), zd)
		shot("rh3_%s_beside_%s_default" % (nm, plain.replace("UNIT_", "").lower()))


def tradeTechs():
	out = []
	for r in rows("R"):
		for k in ("reveal", "trade"):
			if r[3].get(k):
				out.append(r[3][k])
	return out


def glyphCity():
	"""a coastal city of the human player with all 17 new resources in its resource bar"""
	iP = GC.getGame().getActivePlayer()
	pl = GC.getPlayer(iP)
	sp = pl.getStartingPlot()
	grantTechs(tradeTechs())
	quietUnits()
	setResearch()
	# no natural wonder within seven plots: the new city's borders would reveal it, and its discovery screen would
	# stand in front of the city screen (runs r7p_ui, r7p_glyph_low)
	MAP = GC.getMap()
	nW = 0
	for dx in xrange(-7, 8):
		for dy in xrange(-7, 8):
			q = MAP.plot(sp.getX() + dx, sp.getY() + dy)
			if onMap(q) and q.getFeatureType() >= 0 and GC.getFeatureInfo(q.getFeatureType()).getType().find("_PLATY_") >= 0:
				q.setFeatureType(-1, 0)
				nW += 1
	plog("%d natural wonders within seven plots of the city site taken off the map" % nW)
	c = quietCity(sp.getX(), sp.getY(), 12)
	c.changeExtraHappiness(30)
	c.changeExtraHealth(30)
	n = 0
	for r in rows("R"):
		b = T(r[1])
		if b >= 0:
			c.changeFreeBonus(b, 1)
			if c.hasBonus(b):
				n += 1
	plog("city %s at (%d,%d): %d of 17 new resources counted in it" % (cname(c), c.getX(), c.getY(), n))
	return c


def cityTabs(iB, iR):
	"""the city screen's building list (left) and resource list (right) switched to another tab - what a click on the
	tab buttons does (CvMainInterface: iShowBuildings / iShowBonus, buildCityListLeft / Right)"""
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
	plog("city screen: building list tab %d, resource list tab %d" % (iB, iR))


def cityShot(c, tag):
	city_screen(c)
	wait(3)
	do(wonderClose)
	wait(2)
	for iB, iR, t2 in ((0, 1, "_tab1"), (1, 2, "_tab2"), (2, 3, "_tab3")):
		do(cityTabs, iB, iR)
		wait(1.5)
		shot("glyph_city_screen%s%s" % (tag, t2))
	city_close()
	wait(1)


def cityMode():
	"""the retake: the city screen with the new buildings and the resource bar, then one wonder splash"""
	c = glyphCity()
	newBuildings(c)
	wait(float(cfg.get("scn_frontwait", "10")))
	clearScreens()
	wait(float(cfg.get("scn_toastwait", "12")))		# the Steam overlay's start notice fades after some seconds
	cityShot(c, cfg.get("scn_tag", ""))
	for w in [x for x in cfg.get("scn_wonders", "").split(",") if x and T(x) >= 0]:
		splash(w, c)
		wait(4)
		shot("splash_%s" % w.replace("BUILDING_HZ_", "").lower())
		do(wonderClose)
		wait(2)


HOLD = {}


def holdClock(seconds, key):
	"""a wait that does not use time.time(): this queue step puts itself back at the head of the picture queue until
	time.clock() (the performance counter) has moved on by so many seconds"""
	import time
	t = time.clock()
	if not HOLD.has_key(key):
		HOLD[key] = t + seconds
	if t < HOLD[key]:
		_SQ.insert(0, ("call", (holdClock, (seconds, key))))


def tlog(tag):
	import time
	plog("clock check %s: time.time %.3f, time.clock %.3f" % (tag, time.time(), time.clock()))


def splashMode():
	"""wonder splash screens only"""
	c = glyphCity()
	wait(float(cfg.get("scn_frontwait", "10")))
	clearScreens()
	wait(float(cfg.get("scn_toastwait", "12")))
	k = 0
	for w in [x for x in cfg.get("scn_wonders", "BUILDING_HZ_CLOACA_MAXIMA").split(",") if x and T(x) >= 0]:
		k += 1
		do(tlog, "before splash %d" % k)
		splash(w, c)
		do(tlog, "splash %d open" % k)
		do(holdClock, 5.0, "a%d" % k)
		do(tlog, "splash %d five seconds later" % k)
		shot("splash_%s" % w.replace("BUILDING_HZ_", "").lower())
		do(tlog, "splash %d after the picture step" % k)
		do(holdClock, 4.0, "b%d" % k)
		do(wonderClose)
		do(holdClock, 2.0, "c%d" % k)
		do(tlog, "splash %d closed" % k)


def newBuildings(c):
	bs = [r for r in rows("B") if not r[3].get("ww") and not r[3].get("nw")]
	bs = [(rowX(r[3]), k, r) for k, r in enumerate(bs)]
	bs.sort()
	nB = 0
	for x, k, r in bs[:14]:
		i = T(r[1])
		if i >= 0 and not c.hasBuilding(i):
			c.changeHasBuilding(i, True)
			nB += 1
	plog("%d new buildings put into %s" % (nB, cname(c)))


def glyphShots(c, tag):
	cityShot(c, tag)
	pedia("bonus", "BONUS_HZ_GINSENG")
	wait(3)
	shot("glyph_pedia_resource%s" % tag)
	pedia_close()
	wait(1)
	pedia("building", "BUILDING_HZ_RED_GINSENG_STEAMERY")
	wait(3)
	shot("glyph_pedia_building%s" % tag)
	pedia_close()
	wait(1)


def glyphMode():
	c = glyphCity()
	wait(float(cfg.get("scn_frontwait", "10")))
	clearScreens()
	glyphShots(c, "_%sx%s" % (cfg.get("scn_w", "low"), cfg.get("scn_h", "res")))


def fireStory(name):
	"""a story popup for the human player: its technology and the pacer's slot (the game turn is set to it)"""
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	pl = GC.getPlayer(iP)
	r = rowOf("T", name)
	i = T(name)
	if r is None or i < 0:
		plog("story %s not in the game / the lists" % name)
		return
	grantTechs(lst(r[3], "tech"))
	byEra = []
	for k in xrange(GC.getNumEventTriggerInfos()):
		ty = GC.getEventTriggerInfo(k).getType()
		rr = rowOf("T", ty)
		if rr is not None and rr[2] in ("ZA", "ZB", "ZC") and rr[3].get("era") == r[3].get("era"):
			byEra.append(ty)
	period = 8 * len(byEra)
	slot = 8 * byEra.index(name)
	if slot == 0:
		slot = period
	t0 = GAME.getGameTurn()
	GAME.setGameTurn(slot)
	pl.trigger(i)
	GAME.setGameTurn(t0)
	plog("story %s fired for the human player (slot turn %d of %d)" % (name, slot, period))


def uiMode():
	iP = GC.getGame().getActivePlayer()
	pl = GC.getPlayer(iP)
	c = glyphCity()
	# a dozen new buildings of the early columns, and three wonders for the splash screens
	bs = [r for r in rows("B") if not r[3].get("ww") and not r[3].get("nw")]
	bs = [(rowX(r[3]), k, r) for k, r in enumerate(bs)]
	bs.sort()
	nB = 0
	for x, k, r in bs[:14]:
		i = T(r[1])
		if i >= 0 and not c.hasBuilding(i):
			c.changeHasBuilding(i, True)
			nB += 1
	plog("%d new buildings put into %s" % (nB, cname(c)))
	wonders = [s for s in cfg.get("scn_wonders", "BUILDING_HZ_CLOACA_MAXIMA,BUILDING_HZ_IRON_BRIDGE,BUILDING_HZ_UNIVERSAL_CONSTRUCTOR").split(",") if T(s) >= 0]
	wait(float(cfg.get("scn_frontwait", "10")))
	clearScreens()
	glyphShots(c, "")
	pedia("unit", "UNIT_OUTRIGGER")
	wait(3)
	shot("pedia_unit_outrigger")
	pedia_close()
	wait(1)
	pedia("concept", cfg.get("scn_concept", "CONCEPT_HZ_TAPESTRY_WEAVE"))
	wait(3)
	shot("pedia_guide_page")
	pedia_close()
	wait(1)
	for w in wonders:
		splash(w, c)
		wait(4)
		shot("splash_%s" % w.replace("BUILDING_HZ_", "").lower())
		do(wonderClose)
		wait(2)
	do(fireStory, cfg.get("scn_story", "EVENTTRIGGER_HZ_ZA_E01_THALES_PRESSES"))
	wait(4)
	shot("popup_story")


def onStart():
	try:
		readLists()
		plog("mode %s; player %d human %s; %d list rows" % (PX["mode"], GC.getGame().getActivePlayer(),
			GC.getPlayer(GC.getGame().getActivePlayer()).isHuman(), len(BK["rows"])))
		if PX["mode"] == "map":
			mapMode()
		elif PX["mode"] == "glyph":
			glyphMode()
		elif PX["mode"] == "city":
			cityMode()
		elif PX["mode"] == "splash":
			splashMode()
		else:
			uiMode()
	except:
		fail("tapestry_pictures")
	then_finish("pictures done")


def onTurn(iTurn):
	return
