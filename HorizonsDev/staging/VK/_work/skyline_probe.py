# Scenario for the bench hook (Python 2.4, tabs): round 12 Act II probe - the three wonder models of batch VK in
# their cities (ENGINE_MAP_SKYLINE "What I would build", steps S1-S6; checklist in notes_VK.md). r12-model-probe.
# For the bench owner (r12-bench) ONLY, with the VK stage installed (models + art defines from the patched
# build_art.py --skyline=VK). Pictures need a declared picture session (DECISIONS_R12 9):
#   bench.py run <run> turns=50 timeout=900 quickstart=1 WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600
#     screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded"
#     "ctl:scenario=<HZ>\staging\VK\_work\skyline_probe.py" "ctl:scn_mode=new" "ctl:scn_layout=a"
# Modes (ctl:scn_mode):
#   new   (default) a new small map: a city on FLAT land and a city on a HILL (made a hill if none is near), the three
#         wonders granted (each world wonder once per run; layout decides which city), plus stock wonders for scale:
#           scn_layout=a  flat: Step Pyramid + Stelae of Aksum + Great Pyramid (stock 4x4)   hill: Pantheon + Stonehenge
#           scn_layout=b  flat: Pantheon + Stonehenge                                         hill: Step Pyramid + Great
#                         Pyramid + Stelae of Aksum      (run a, then b: every model on flat AND on hill ground)
#           scn_layout=both  all three in BOTH cities (a world wonder twice - a test-only state; only after a / b ran
#                         clean)
#         pictures per city at close / default / far zoom, the city screen, the three Civilopedia pages
#   save  a loaded COPY of the player's save ("ctl:loadfile=<copy>" "ctl:autoplay=0", never the original): finds the
#         human player's cities that own one of the three (the Step Pyramid is at column 23 and may be built), else
#         any player's; same pictures. scn_grant=1 (default) grants the Step Pyramid to the human capital when no city
#         has any of the three - logged as GRANTED (the copy is never saved).
# Other keys: scn_pop (8), scn_zclose (0.08), scn_zdef (0.28), scn_zfar (0.5), scn_frontwait (10), scn_toastwait (12)
# Log lines: "SKY ..." - every city line names its wonders, so pictures (named <city tag>_<zoom>) can be matched.
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
SK = {"mode": cfg.get("scn_mode", "new"), "layout": cfg.get("scn_layout", "a"), "err": [], "shots": 0}
PACK = [("BUILDING_HZ_STEP_PYRAMID", "djoser"), ("BUILDING_HZ_STELAE_OF_AKSUM", "aksum"), ("BUILDING_HZ_PANTHEON", "pantheon")]
LAYOUT = {
	"a": (["BUILDING_HZ_STEP_PYRAMID", "BUILDING_HZ_STELAE_OF_AKSUM", "BUILDING_THE_GREAT_PYRAMID"],
		["BUILDING_HZ_PANTHEON", "BUILDING_STONEHENGE"]),
	"b": (["BUILDING_HZ_PANTHEON", "BUILDING_STONEHENGE"],
		["BUILDING_HZ_STEP_PYRAMID", "BUILDING_THE_GREAT_PYRAMID", "BUILDING_HZ_STELAE_OF_AKSUM"]),
	"both": (["BUILDING_HZ_STEP_PYRAMID", "BUILDING_HZ_STELAE_OF_AKSUM", "BUILDING_HZ_PANTHEON", "BUILDING_THE_GREAT_PYRAMID"],
		["BUILDING_HZ_STEP_PYRAMID", "BUILDING_HZ_STELAE_OF_AKSUM", "BUILDING_HZ_PANTHEON", "BUILDING_STONEHENGE"]),
}


def slog(s):
	log("SKY " + s)


def T(s):
	return GC.getInfoTypeForString(s)


def asc(u):
	try:
		return u.encode("ascii", "replace")
	except:
		return str(u)


def call(what, fn, *args):
	try:
		fn(*args)
		return True
	except:
		fail("SKY %s" % what)
		SK["err"].append(what)
		return False


def wonderClose():
	import CvScreensInterface
	import CvScreenEnums
	s = CvScreensInterface.screenMap.get(CvScreenEnums.WONDER_MOVIE_SCREEN)
	if s is not None and hasattr(s, "screenId"):
		CyGInterfaceScreen("WonderMovieScreen", CvScreenEnums.WONDER_MOVIE_SCREEN).hideScreen()


def eraClose():
	import CvScreenEnums
	for e in xrange(GC.getNumEraInfos()):
		try:
			CyGInterfaceScreen("EraMovieScreen" + str(e), CvScreenEnums.ERA_MOVIE_SCREEN).hideScreen()
		except:
			pass
	wonderClose()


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


def describe(c):
	p = c.plot()
	names = []
	for ty, short in PACK:
		i = T(ty)
		if i >= 0 and c.hasBuilding(i):
			names.append(ty)
	for ty in ("BUILDING_THE_GREAT_PYRAMID", "BUILDING_STONEHENGE"):
		i = T(ty)
		if i >= 0 and c.hasBuilding(i):
			names.append(ty + " (stock)")
	kind = "flat"
	if p.isHills():
		kind = "HILL"
	return "city %s owner %d at (%d, %d) %s %s pop %d: %s" % (asc(c.getName()), c.getOwner(), c.getX(), c.getY(), kind,
		GC.getTerrainInfo(p.getTerrainType()).getType(), c.getPopulation(), ", ".join(names) or "none of the three")


# ------------------------------------------------------------------------------------------------ new map
def clearSite(x, y, r):
	MAP = GC.getMap()
	for dx in xrange(-r, r + 1):
		for dy in xrange(-r, r + 1):
			q = MAP.plot(x + dx, y + dy)
			if q is None or q.getX() < 0:
				continue
			f = q.getFeatureType()
			if f >= 0 and GC.getFeatureInfo(f).getType().find("_PLATY_") >= 0:
				q.setFeatureType(-1, 0)


def landOk(q):
	return q is not None and q.getX() >= 0 and not q.isWater() and not q.isPeak() and not q.isCity() and q.getNumUnits() == 0


def findSites():
	"""a flat plot (the starting plot if it is flat) and a hill plot 4-8 plots away; a land plot is made a hill if no
	hill is near"""
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	sp = pl.getStartingPlot()
	MAP = GC.getMap()
	flat = None
	if not sp.isHills() and not sp.isWater() and not sp.isPeak():
		flat = sp
	hill = None
	best = None
	for r in xrange(1, 9):
		for dx in xrange(-r, r + 1):
			for dy in xrange(-r, r + 1):
				if max(abs(dx), abs(dy)) != r:
					continue
				q = MAP.plot(sp.getX() + dx, sp.getY() + dy)
				if q is None or q.getX() < 0 or q.isWater() or q.isPeak() or q.isCity():
					continue
				if flat is None and not q.isHills():
					flat = q
				if r >= 4 and hill is None and q.isHills() and landOk(q):
					hill = q
				if r >= 5 and best is None and not q.isHills() and landOk(q):
					best = q
	if hill is None and best is not None:
		best.setPlotType(PlotTypes.PLOT_HILLS, True, True)
		hill = best
		slog("no hill within 8 plots: (%d, %d) made a hill" % (hill.getX(), hill.getY()))
	return flat, hill


def quietCity(p, pop):
	G = GC.getGame()
	iP = G.getActivePlayer()
	pl = GC.getPlayer(iP)
	p.setFeatureType(-1, 0)
	G.setAIAutoPlay(iP, 1)                     # no naming popup for a human player
	c = pl.initCity(p.getX(), p.getY())
	G.setAIAutoPlay(iP, 0)
	c.setPopulation(pop)
	c.changeExtraHappiness(20)
	c.changeExtraHealth(20)
	return c


def cityOk(c):
	# a real city (CyCity has no isNone() in this DLL - BENCH_PROBES_R12 section 3; a missing capital has no plot)
	if c is None:
		return False
	try:
		return c.getX() >= 0 and c.getID() >= 0
	except:
		return False


def grant(c, types):
	for ty in types:
		i = T(ty)
		if i < 0:
			slog("MISSING building type %s" % ty)
			SK["err"].append("type " + ty)
			continue
		if not c.hasBuilding(i):
			call("grant %s" % ty, c.changeHasBuilding, i, True)


def newMode():
	G = GC.getGame()
	if not G.isDebugMode():
		G.toggleDebugMode()                    # draw the whole map without revealing (no discovery popups)
	flat, hill = findSites()
	if flat is None or hill is None:
		slog("no site found (flat %s, hill %s)" % (flat, hill))
		SK["err"].append("sites")
		return []
	clearSite(flat.getX(), flat.getY(), 7)
	clearSite(hill.getX(), hill.getY(), 7)
	pop = int(cfg.get("scn_pop", "8"))
	lay = LAYOUT.get(SK["layout"], LAYOUT["a"])
	cf = quietCity(flat, pop)
	grant(cf, lay[0])
	ch = quietCity(hill, pop)
	grant(ch, lay[1])
	quietUnits()
	slog("layout %s" % SK["layout"])
	out = [("flat", cf), ("hill", ch)]
	for tag, c in out:
		slog("%s: %s" % (tag, describe(c)))
	return out


# ------------------------------------------------------------------------------------------------ copy of the save
def saveMode():
	iP = GC.getGame().getActivePlayer()
	found = []
	others = []
	for k in xrange(GC.getMAX_PLAYERS()):
		q = GC.getPlayer(k)
		if not q.isAlive():
			continue
		for c in q.cities():
			has = 0
			for ty, short in PACK:
				i = T(ty)
				if i >= 0 and c.hasBuilding(i):
					has = 1
			if has:
				if k == iP:
					found.append(c)
				else:
					others.append(c)
	slog("save: turn %d; %d city(ies) of the human player %d and %d of other players own one of the three" % (
		GC.getGame().getGameTurn(), len(found), iP, len(others)))
	for c in found + others:
		slog("save: %s" % describe(c))
	sel = found
	if not sel and others:
		sel = others[:2]
		slog("save: none of the player's cities owns one; pictures of other players' cities (fog may hide them)")
	if not sel and cfg.get("scn_grant", "1") == "1":
		cap = GC.getPlayer(iP).getCapitalCity()
		if cityOk(cap):
			call("grant the Step Pyramid", cap.changeHasBuilding, T("BUILDING_HZ_STEP_PYRAMID"), True)
			slog("save: GRANTED the Step Pyramid to the capital (none existed; this copy is never saved): %s" % describe(cap))
			sel = [cap]
	out = []
	k = 0
	for c in sel[:4]:
		k += 1
		tag = "save%d" % k
		if c.plot().isHills():
			tag += "_hill"
		out.append((tag, c))
	return out


# ------------------------------------------------------------------------------------------------ pictures
def pictures(cities):
	zc = float(cfg.get("scn_zclose", "0.08"))
	zd = float(cfg.get("scn_zdef", "0.28"))
	zf = float(cfg.get("scn_zfar", "0.5"))
	interface("hideall")
	for tag, c in cities:
		do(slog, "pictures of %s = %s" % (tag, describe(c)))
		for z, zt in ((zd, "default"), (zc, "close"), (zf, "far")):
			look(c.getX(), c.getY(), z)
			wait(2.5)
			shot("%s_%s" % (tag, zt))
	interface("show")
	for tag, c in cities:
		city_screen(c)
		wait(3)
		do(eraClose)
		shot("%s_cityscreen" % tag)
		city_close()
		wait(1.5)
	for ty, short in PACK:
		pedia("building", ty)
		wait(3)
		shot("pedia_%s" % short)
		pedia_close()
		wait(1.5)


def onStart():
	try:
		slog("mode %s; player %d human %s" % (SK["mode"], GC.getGame().getActivePlayer(), GC.getPlayer(GC.getGame().getActivePlayer()).isHuman()))
		for ty, short in PACK:
			i = T(ty)
			if i >= 0:
				try:
					slog("%s index %d art define %s" % (ty, i, GC.getBuildingInfo(i).getArtDefineTag()))
				except:
					slog("%s index %d" % (ty, i))
			else:
				slog("%s NOT LOADED" % ty)
		if SK["mode"] == "save":
			cities = saveMode()
		else:
			cities = newMode()
		wait(float(cfg.get("scn_frontwait", "10")))
		if SK["mode"] == "save":
			shot("save_first_screen", differ=False)        # a recalculation question would show here (not expected: art is not checksummed)
		do(wonderClose)
		wait(float(cfg.get("scn_toastwait", "12")))
		for k in (1, 2, 3):
			do(eraClose)
			wait(1)
		if cities:
			pictures(cities)
		else:
			slog("no city to picture")
	except:
		fail("skyline_probe")
	do(lambda: check("SKY", not SK["err"], "no call failed %s" % SK["err"]))
	then_finish("skyline pictures done")
