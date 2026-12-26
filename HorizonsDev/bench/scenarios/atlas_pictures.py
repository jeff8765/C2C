# Scenario for the bench hook (Python 2.4, in the game): PICTURES of the 46 round-6 natural wonders (SHOTS.md).
# Needs an UNLOCKED Windows session (the game draws no frames while it is locked) and autorun=0 (player 0 human, the
# scene stays still at turn 0).  cfg keys:
#   scn_r6_lists   the lists file (F rows: terrain, water, peak)
#   scn_mode       "probe" (a start picture, then 3 wonders at 6 zooms) | "wonders" (every wonder at scn_zooms)
#   scn_zooms      e.g. "0.3,0.55" (wonders mode)          scn_only   e.g. "GALAPAGOS,RICHAT" (short names)
#   scn_debug      "1" (default): CyGame.toggleDebugMode() - the whole map drawn without fog, and no plot is
#                  REVEALED (revealing a wonder plot queues Platyping's discovery popup for a human player)
# Each wonder goes on the best free plot of its own terrain (natural terrain preferred, neighbours of the same kind;
# peak-like wonders next to real peaks), at least 4 plots from any city and from each other.
from CvPythonExtensions import *
GC = CyGlobalContext()
PS = {"rows": [], "placed": []}


def _T(s):
	return GC.getInfoTypeForString(s)


def _lst(d, k):
	v = d.get(k, "")
	return (v and v.split(",")) or []


def _short(s):
	return s.replace("FEATURE_PLATY_HZ_NW_", "")


def _readF():
	out = []
	for line in open(cfg["scn_r6_lists"]).read().split("\n"):
		parts = line.split("\t")
		if len(parts) < 4 or parts[0] != "F":
			continue
		d = {}
		for kv in parts[3].split(";"):
			if kv.find("=") > 0:
				k, v = kv.split("=", 1)
				d[k] = v
		out.append((parts[1], d))
	return out


def _dist(a, b):
	return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def _choose(ty, d, taken, cities):
	MAP = GC.getMap()
	terrs = [_T(t) for t in _lst(d, "terr") if _T(t) >= 0]
	water = d.get("water") == "1"
	peak = d.get("peak") == "1"
	best = None
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.isCity() or p.getNumUnits() > 0 or p.isWater() != water:
			continue
		xy = (p.getX(), p.getY())
		far = True
		for c in cities + taken:
			if _dist(c, xy) < 4:
				far = False
				break
		if not far:
			continue
		f = p.getFeatureType()
		if f >= 0 and GC.getFeatureInfo(f).getType().find("_PLATY_") >= 0:
			continue
		s = 0
		if p.getTerrainType() in terrs:
			s += 100
			# stage 2a: a plot where the game itself would allow the wonder (Shangri-La: no water neighbour)
			if f < 0 and p.canHaveFeature(_T(ty)):
				s += 150
		if not water and (p.isHills() or p.isPeak()):
			s -= 40
		nb = 0
		for dx in (-1, 0, 1):
			for dy in (-1, 0, 1):
				if dx == 0 and dy == 0:
					continue
				q = MAP.plot(xy[0] + dx, xy[1] + dy)
				if q is None:
					s -= 10
					continue
				if q.isWater() == water:
					nb += 1
				if q.getTerrainType() in terrs:
					s += 4
				if peak and q.isPeak():
					s += 6
				if q.isCity():
					s -= 50
				g = q.getFeatureType()
				if g >= 0 and GC.getFeatureInfo(g).getType().find("_PLATY_") >= 0:
					s -= 30
		if water:
			# a sea wonder looks best off a coast: mostly water, some land in sight
			s += min(nb, 6) * 3 - max(0, nb - 6) * 2
		else:
			s += nb * 3
		if best is None or s > best[0]:
			best = (s, p)
	return best


def _place(ty, d, p):
	water = d.get("water") == "1"
	terrs = [_T(t) for t in _lst(d, "terr") if _T(t) >= 0]
	p.setFeatureType(-1, 0)
	p.setBonusType(-1)
	p.setImprovementType(-1)
	p.setRouteType(-1)
	if water and not p.isWater():
		p.setPlotType(PlotTypes.PLOT_OCEAN, True, True)
	elif not water and (p.isWater() or p.isHills() or p.isPeak()):
		p.setPlotType(PlotTypes.PLOT_LAND, True, True)
	if terrs and p.getTerrainType() not in terrs:
		p.setTerrainType(terrs[0], True, True)
	i = _T(ty)
	ok = p.canHaveFeature(i)
	p.setFeatureType(i, 0)
	return ok, p.getFeatureType() == i


def placeAll(names):
	MAP = GC.getMap()
	cities = []
	for iP in xrange(GC.getMAX_PLAYERS()):
		for c in GC.getPlayer(iP).cities():
			cities.append((c.getX(), c.getY()))
		# keep clear of the starting units too
		for u in GC.getPlayer(iP).units():
			cities.append((u.getX(), u.getY()))
	taken = []
	for ty, d in PS["rows"]:
		if names and _short(ty) not in names:
			continue
		b = _choose(ty, d, taken, cities)
		if b is None:
			log("PIC %s: NO PLOT" % _short(ty))
			continue
		s, p = b
		natural = GC.getTerrainInfo(p.getTerrainType()).getType()
		log("PIC placing %s at (%d,%d) score %d, plot terrain %s, model %s" % (_short(ty), p.getX(), p.getY(), s, natural, d.get("model", "?")))
		can, has = _place(ty, d, p)
		log("PIC %s at (%d,%d): canHaveFeature %s, on the plot %s, terrain now %s" % (_short(ty), p.getX(), p.getY(), can, has,
			GC.getTerrainInfo(p.getTerrainType()).getType()))
		taken.append((p.getX(), p.getY()))
		PS["placed"].append((ty, p.getX(), p.getY(), d))


def _noUnits():
	# run r6pic_nw2: killing ALL units made player 0 "defeated" at once (popup, the queue stopped) - only the
	# city founders go; one other unit keeps the player alive
	iP = GC.getGame().getActivePlayer()
	pl = GC.getPlayer(iP)
	us = list(pl.units())
	if us and not PS.get("scout"):
		# a scout of our own first, so the player never runs out of units
		iScout = _T("UNIT_SCOUT")
		if iScout >= 0:
			pl.initUnit(iScout, us[0].getX(), us[0].getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
			PS["scout"] = 1
	# run r6pic_nw3: a player without a city AND without a settler is defeated at once, even with other units -
	# so nothing is killed: the settlers are put to sleep (not picked by the auto-selection) and the scout selected
	n = 0
	scout = None
	for u in list(pl.units()):
		if GC.getUnitInfo(u.getUnitType()).isFound():
			u.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
			n += 1
		elif scout is None:
			scout = u
	CyInterface().clearSelectionList()
	if scout is not None:
		CyInterface().selectUnit(scout, True, False, False)
	log("PIC %d settler(s) of player 0 asleep, selected %s" % (n, (scout and GC.getUnitInfo(scout.getUnitType()).getType()) or "nothing"))


def _mapCopies():
	"""the map script's own copies of the new wonders: plot, terrain, legal (canHaveFeature with the feature lifted
	for the test), and the neighbours' terrains (an edge plot of a space body has empty-space neighbours)"""
	MAP = GC.getMap()
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		f = p.getFeatureType()
		if f < 0:
			continue
		ty = GC.getFeatureInfo(f).getType()
		if ty.find("_PLATY_HZ_NW_") < 0:
			continue
		p.setFeatureType(-1, 0)
		can = p.canHaveFeature(f)
		p.setFeatureType(f, 0)
		nb = {}
		for dx in (-1, 0, 1):
			for dy in (-1, 0, 1):
				q = MAP.plot(p.getX() + dx, p.getY() + dy)
				if (dx or dy) and q is not None:
					t = GC.getTerrainInfo(q.getTerrainType()).getType().replace("TERRAIN_", "")
					nb[t] = nb.get(t, 0) + 1
		log("PIC MAPCOPY %s at (%d,%d) on %s water %s: canHaveFeature %s; neighbours %s" % (_short(ty), p.getX(), p.getY(),
			GC.getTerrainInfo(p.getTerrainType()).getType(), p.isWater(), can, nb))


# ------------------------------------------------------------------------------------- stage 1b: popups / screens
def _quietCity(pl, iP, x, y, pop):
	"""a city for the HUMAN player without the "name this settlement" popup (CvEventManager.onCityBuilt skips it
	while the player is on AI autoplay)"""
	GAME = GC.getGame()
	GAME.setAIAutoPlay(iP, 1)
	c = pl.initCity(x, y)
	GAME.setAIAutoPlay(iP, 0)
	c.setCulture(iP, 200000, True)
	c.setPopulation(pop)
	return c


def _freeNear(x0, y0, rmin, rmax, land=True, avoid=()):
	MAP = GC.getMap()
	for r in xrange(rmin, rmax + 1):
		for dx in xrange(-r, r + 1):
			for dy in xrange(-r, r + 1):
				if max(abs(dx), abs(dy)) != r:
					continue
				p = MAP.plot(x0 + dx, y0 + dy)
				if p is None or p.isCity() or p.isWater() == land or p.isPeak() or p.getNumUnits() > 0:
					continue
				if (p.getX(), p.getY()) in avoid:
					continue
				f = p.getFeatureType()
				if f >= 0 and GC.getFeatureInfo(f).getType().find("_PLATY_") >= 0:
					continue
				return p
	return None


def _debug(on):
	GAME = GC.getGame()
	if GAME.isDebugMode() != on:
		GAME.toggleDebugMode()
	log("PIC debug mode %s" % GAME.isDebugMode())


def _clear():
	# run r6pic_uiB: the new city's borders revealed an old natural wonder, and its discovery popup came up late
	# run r6pic_uiD: a goody hut's free tech brought up the tech splash (Nomadism) over everything
	for k in (1, 2, 3, 4, 5, 6):
		splash_close()
		do(_hideTechSplash)
		wait(1)


def _hideTechSplash():
	# run r6pic_ui3A: granting a tech of a new era brings up the era screen ("You have entered the Medieval era!")
	import CvScreenEnums
	for e in xrange(GC.getNumEraInfos()):
		try:
			CyGInterfaceScreen("EraMovieScreen" + str(e), CvScreenEnums.ERA_MOVIE_SCREEN).hideScreen()
		except:
			pass
	import CvScreensInterface
	s = CvScreensInterface.screenMap.get(12)       # CvScreenEnums.TECH_SPLASH
	if s is not None:
		try:
			s.getScreen().hideScreen()
		except:
			pass


def _setResearch():
	"""run r6pic_ui2B/C: the "What would you like to research next?" popup of a human without research sat in front
	of every event popup - give the player something to research"""
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	if pl.getCurrentResearch() >= 0:
		return
	for i in xrange(GC.getNumTechInfos()):
		if pl.canResearch(i, False, False):
			pl.pushResearch(i, True)
			log("PIC research set to %s (now %d)" % (GC.getTechInfo(i).getType(), pl.getCurrentResearch()))
			return


def _fire(name):
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	i = _T(name)
	pl.trigger(i)
	log("PIC fired %s (%d) for the human player" % (name, i))


def _selectUnit(u):
	CyInterface().clearSelectionList()
	CyInterface().selectUnit(u, True, False, False)
	log("PIC selected %s at (%d,%d)" % (GC.getUnitInfo(u.getUnitType()).getType(), u.getX(), u.getY()))


def _grant(pl, techs):
	team = GC.getTeam(pl.getTeam())
	for t in techs:
		if _T(t) >= 0 and not team.isHasTech(_T(t)):
			team.setHasTech(_T(t), True, pl.getID(), False, False)


def uiPart(part):
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	pl = GC.getPlayer(iP)
	us = list(pl.units())
	settler = None
	for u in us:
		if GC.getUnitInfo(u.getUnitType()).isFound():
			settler = u
	x0, y0 = (settler or us[0]).getX(), (settler or us[0]).getY()
	cap = _quietCity(pl, iP, x0, y0, 8)
	if _T("BUILDING_PALACE") >= 0 and not cap.hasBuilding(_T("BUILDING_PALACE")):
		cap.changeHasBuilding(_T("BUILDING_PALACE"), True)
	if settler is not None:
		settler.kill(False, -1)       # the player has a city now; a selected settler would show the yield icons
	log("PIC part %s: capital %s at (%d,%d)" % (part, cap.getName(), x0, y0))
	_setResearch()
	wait(5)
	do(_setResearch)
	splash_close()                  # a wonder discovered by the start units
	wait(2)
	splash_close()
	interface("show")
	if part == "A":
		# a Wonder of Nature next to the capital, its building, then the screens; last the wonder's story popup
		# (EVENTTRIGGER_HZ_AV_GREAT_GEYSIR: pacer slot 0 of 12, i.e. turn 0)
		p = _freeNear(x0, y0, 1, 2, True)
		gi = _T("FEATURE_PLATY_HZ_NW_GREAT_GEYSIR")
		MAP = GC.getMap()
		for k in xrange(MAP.numPlots()):           # the map's own copy goes, so the story can only pick ours
			q = MAP.plotByIndex(k)
			if q.getFeatureType() == gi:
				q.setFeatureType(-1, 0)
		p.setBonusType(-1)
		p.setImprovementType(-1)
		p.setTerrainType(_T("TERRAIN_TUNDRA"), True, True)
		p.setFeatureType(gi, 0)
		if p.getOwner() != iP:
			p.setOwner(iP)
		cap.changeHasBuilding(_T("BUILDING_HZ_WONDER_OF_NATURE_GREAT_GEYSIR"), True)
		_grant(pl, ["TECH_MEDIEVAL_LIFESTYLE"])
		log("PIC Great Geysir at (%d,%d) in %s's radius, building %s" % (p.getX(), p.getY(), cap.getName(),
			cap.hasBuilding(_T("BUILDING_HZ_WONDER_OF_NATURE_GREAT_GEYSIR"))))
		# a new civilization next door (its flag on the map): Vietnam / Trung Trac
		q = _freeNear(x0, y0, 14, 22, True)    # run r6pic_uiA: at 4-7 plots the first-contact diplomacy screen covered everything
		slot = -1
		for s in xrange(GC.getMAX_PC_PLAYERS()):
			if not GC.getPlayer(s).isEverAlive():
				slot = s
				break
		if q is not None and slot >= 0:
			GAME.addPlayer(slot, _T("LEADER_HZ_TRUNG_TRAC"), _T("CIVILIZATION_HZ_VIETNAM"), False)
			np = GC.getPlayer(slot)
			np.setAlive(True, False)
			nc = np.initCity(q.getX(), q.getY())
			nc.setPopulation(6)
			nc.changeHasBuilding(_T("BUILDING_PALACE"), True)
			log("PIC new player %d Vietnam / Trung Trac, city %s at (%d,%d)" % (slot, nc.getName(), q.getX(), q.getY()))
			PS["nc"] = (q.getX(), q.getY())
		_clear()
		look(x0, y0, 0.3)
		wait(2)
		shot("ui_capital_with_geysir", differ=False)
		if PS.get("nc"):
			# debug mode for this one picture: the city is in the fog otherwise, and revealing plots could queue
			# discovery popups in front of the story popup
			do(_debug, True)
			_clear()
			look(PS["nc"][0], PS["nc"][1], 0.25)
			shot("ui_new_civ_city_flag_vietnam")
			do(_debug, False)
		pedia("feature", "FEATURE_PLATY_HZ_NW_GRAND_CANYON")
		wait(2)
		shot("ui_pedia_earth_wonder_grand_canyon")
		pedia("feature", "FEATURE_PLATY_HZ_NW_OLYMPUS_MONS")
		wait(2)
		shot("ui_pedia_space_wonder_olympus_mons")
		pedia("building", "BUILDING_HZ_WONDER_OF_NATURE_GREAT_GEYSIR")
		wait(2)
		shot("ui_pedia_building_wonder_of_nature")
		pedia("concept", "CONCEPT_HZ_ATLAS_OVERVIEW")
		wait(2)
		shot("ui_pedia_atlas_guide_overview")
		pedia("concept", "CONCEPT_HZ_ATLAS_SPACE")
		wait(2)
		shot("ui_pedia_atlas_guide_space")
		pedia("leader", "LEADER_HZ_TRUNG_TRAC")
		wait(2)
		shot("ui_pedia_leader_trung_trac")
		pedia("civ", "CIVILIZATION_HZ_VIETNAM")
		wait(2)
		shot("ui_pedia_civ_vietnam")
		pedia_close()
		wait(1)
		_clear()
		city_screen(cap)
		wait(3)
		shot("ui_city_screen_wonder_of_nature")
		city_close()
		wait(1)
		look(x0, y0, 0.3)
		_clear()
		do(_fire, "EVENTTRIGGER_HZ_AV_GREAT_GEYSIR")
		wait(2)
		_clear()
		wait(2)
		shot("ui_popup_story_great_geysir")
	elif part == "B":
		# the Great Survey: possible only when no Horizons wonder is on the map at all
		MAP = GC.getMap()
		n = 0
		for k in xrange(MAP.numPlots()):
			q = MAP.plotByIndex(k)
			f = q.getFeatureType()
			if f >= 0 and GC.getFeatureInfo(f).getType().find("_PLATY_HZ_NW_") >= 0:
				q.setFeatureType(-1, 0)
				n += 1
		log("PIC removed %d Horizons wonders from the map for the survey" % n)
		look(x0, y0, 0.3)
		_clear()
		do(_fire, "EVENTTRIGGER_HZ_GREAT_SURVEY")
		wait(2)
		_clear()
		wait(2)
		shot("ui_popup_great_survey", differ=False)
	elif part == "C":
		_grant(pl, ["TECH_SEDENTARY_LIFESTYLE"])
		look(x0, y0, 0.3)
		_clear()
		do(_fire, "EVENTTRIGGER_HZ_AGE_ANCIENT")
		wait(2)
		_clear()
		wait(2)
		shot("ui_popup_spirit_of_the_age_ancient", differ=False)
	elif part == "D":
		# a worldship in a cislunar city with the yard (Depart needs population >= 120), then an outbound report
		_grant(pl, ["TECH_NANOTECH_LIFESTYLE"])
		MAP = GC.getMap()
		sp = None
		for k in xrange(MAP.numPlots()):
			q = MAP.plotByIndex(k)
			if q.getTerrainType() == _T("TERRAIN_CISLUNAR_SPACE") and not q.isCity() and q.getNumUnits() == 0:
				ok = True
				for dx in (-1, 0, 1):
					for dy in (-1, 0, 1):
						r = MAP.plot(q.getX() + dx, q.getY() + dy)
						if r is None or r.getTerrainType() != _T("TERRAIN_CISLUNAR_SPACE"):
							ok = False
				if ok:
					sp = q
					break
		if sp is not None:
			sc = _quietCity(pl, iP, sp.getX(), sp.getY(), 130)
			for b in ("BUILDING_SPACE_COLONY_LUNAR_BASE", "BUILDING_SPACE_COLONY_CISLUNAR", "BUILDING_HZ_WORLDSHIP_YARD"):
				if _T(b) >= 0:
					sc.changeHasBuilding(_T(b), True)
			u = pl.initUnit(_T("UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI"), sp.getX(), sp.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
			log("PIC worldship in %s at (%d,%d), population %d, Depart possible %s" % (sc.getName(), sp.getX(), sp.getY(),
				sc.getPopulation(), u.getGroup().canStartMission(_T("MISSION_HZ_DEPART"), -1, -1, sp, False)))
			_clear()
			do(_selectUnit, u)
			look(sp.getX(), sp.getY(), 0.2)
			wait(3)
			shot("ui_worldship_with_depart_button", differ=False)
			city_screen(sc)
			wait(3)
			shot("ui_city_screen_worldship_yard")
			city_close()
			wait(1)
		else:
			log("PIC no cislunar plot for the worldship city")
		cap.changeHasBuilding(_T("BUILDING_VOYAGER_PROGRAM"), True)
		look(x0, y0, 0.3)
		_clear()
		do(_fire, "EVENTTRIGGER_HZ_AO_HELIOPAUSE")
		wait(2)
		_clear()
		wait(2)
		shot("ui_popup_outbound_report_heliopause")


def onStart():
	try:
		PS["rows"] = _readF()
		mode = cfg.get("scn_mode", "wonders")
		GAME = GC.getGame()
		log("PIC %d F rows, mode %s, map %dx%d" % (len(PS["rows"]), mode, GC.getMap().getGridWidth(), GC.getMap().getGridHeight()))
		_mapCopies()
		if mode == "ui":
			uiPart(cfg.get("scn_part", "A"))
			then_finish("atlas ui pictures done")
			return
		if mode == "probe":
			wait(4)
			shot("00_start_as_is", differ=False)
		if cfg.get("scn_debug", "1") == "1" and not GAME.isDebugMode():
			GAME.toggleDebugMode()
			log("PIC debug mode on: %s" % GAME.isDebugMode())
		names = [n for n in cfg.get("scn_only", "").split(",") if n]
		if mode == "probe" and not names:
			names = ["GRAND_CANYON", "GALAPAGOS", "OLYMPUS_MONS"]
		placeAll(names)
		# probe 2026-11-13: a wonder near the start units was discovered at game start, and its discovery popup
		# (the WonderMovieScreen with its painting) sat in the middle of every picture - close it (twice: the popup
		# queue can show it a moment after the turn starts)
		wait(5)
		splash_close()
		wait(2)
		splash_close()
		# run r6pic_nw: once the popup was closed the game selected the human's settler, and a selected settler shows
		# the yield icons of every plot - so player 0's starting units go (the turn is never ended, nothing checks)
		do(_noUnits)
		wait(1)
		do(_noUnits)
		interface("hideall")
		wait(4)
		if mode == "probe":
			shot("01_debug_hideall", differ=False)
			zs = [0.15, 0.25, 0.35, 0.5, 0.7, 1.0]
		else:
			zs = [float(z) for z in cfg.get("scn_zooms", "0.3,0.55").split(",")]
		# with scn_only, the pictures follow the order given there (r6pic_fix6: Grand Canyon last)
		if names and mode != "probe":
			order = {}
			for k, n in enumerate(names):
				order[n] = k
			PS["placed"].sort(lambda a, b: cmp(order.get(_short(a[0]), 99), order.get(_short(b[0]), 99)))
		# coordinator 2026-11-13: the first wonder's close frame carried the "Autosaving..." message bar of the game
		# start - a throwaway frame first, then wait for the message to fade
		if PS["placed"]:
			ty0, x0, y0, d0 = PS["placed"][0]
			look(x0, y0, zs[0])
			wait(1)
			shot("_throwaway_start", differ=False)
			wait(int(cfg.get("scn_msgwait", "12")))
		for ty, x, y, d in PS["placed"]:
			for z in zs:
				splash_close()
				look(x, y, z)
				wait(1)
				shot("nw_%s_z%02d" % (_short(ty).lower(), int(z * 100 + 0.5)))
		interface("show")
	except:
		fail("atlas_pictures onStart")
	then_finish("atlas pictures done")
