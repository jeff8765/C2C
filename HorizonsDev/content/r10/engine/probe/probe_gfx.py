# Scenario for the bench hook (Python 2.4, tabs): round 10 "Strata", step E0 - the drawing probe rebuilt8-gfxprobe.
# PREPARED, NOT RUN (2026-11-16, r10-eng-probe).  Design: content\r10\ENGINE_MAP_GFX.md section D; staging and the
# full command lines: content\r10\ENGINE_PROBE_BUILD.md section 6.
#
# Needs the probe DLL (CyPlot.setDebugVisualLayer & co. do not exist in rebuilt7g - the scenario stops at once with
# "PROBE no setDebugVisualLayer" there) and, for the corner placement, the staged test LSystem; for (g) the staged
# dummy feature FEATURE_HZ_PROBE_WATCHTOWER.
#
# Seven test plots on a row south / north of the capital (two plots apart), one far plot for the fog test:
#   (a) Farm + Stone Watchtower proxy          (slot 0; test LSystem: NW corner)
#   (b) Mine on hills + Modern Windmill proxy (slot 0, NE) + Stone Watchtower proxy (slot 1, NW) - two proxies
#   (c) Town + Modern Windmill proxy           (NE)
#   (d) Forest, no primary + Stone Watchtower  - host without a builder of its own; FAR from the capital, unowned,
#       a unit beside it (fog test P3)
#   (e) Fishing Boats (water) + Sea Mill proxy - no LSystem leaf for the sea mill: the fallback (centre) placement
#   (f) Farm + Windmill proxy                  - point-offset mode (P8): offset 0, then (60, 60), then (-60, 60)
#   (g) grassland + a second feature entity of FEATURE_HZ_PROBE_WATCHTOWER (fall-back probe, no proxy at all)
# The owner (player 0) starts in C2C_ERA_INDUSTRIAL and is moved to C2C_ERA_ATOMIC for P6.
#
# Modes (cfg scn_mode):
#   new        (default) a new game: set up, P1 P2 P8 P6 P3 P4 P7(programmatic part), then save the game for P5
#              (outdir\probe_gfx_p5.CivBeyondSwordSave) and the site list (outdir\probe_gfx_sites.txt)
#   afterload  run 2 with loadfile=<that save> and scn_sites=<that list>: proxies were not saved (counters 0, layers
#              NO_IMPROVEMENT), the layers are set again and drawn (P5)
# Every check writes a "PROBE ..." line to bench.log; the DLL's own lines are in Logs\HorizonsVisualProxies.log.
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
ZD = float(cfg.get("scn_zdef", "0.28"))
ZC = float(cfg.get("scn_zclose", "0.12"))
PP = {"sites": {}}
NAMES = "abcdefg"


def T(s):
	return GC.getInfoTypeForString(s)


def plotAt(xy):
	return GC.getMap().plot(xy[0], xy[1])


def counters(tag):
	# 0 proxy pointers normalised (P7: must stay 0), 1 proxies alive, 2 builders alive, 3 created, 4 destroyed,
	# 5 debug feature entities created
	p = GC.getMap().plot(0, 0)
	c = [p.getDebugVisualInfo(i) for i in range(6)]
	log("PROBE counters %s: hits %d proxies %d builders alive %d created %d destroyed %d features %d" % (tag, c[0], c[1], c[2], c[3], c[4], c[5]))
	if c[0] != 0:
		log("PROBE P7 FAIL: %d proxy pointer(s) reached game code (see Logs\\HorizonsVisualProxies.log)" % c[0])
	return c


def plotLine(n):
	xy = PP["sites"][n]
	p = plotAt(xy)
	imp = p.getImprovementType()
	feat = p.getFeatureType()
	s = "PROBE site %s (%d,%d) %s terrain %s feature %s improvement %s owner %d revealed %s visible %s layers %d/%d" % (n, xy[0], xy[1],
		["peak", "hills", "land", "water"][min(3, max(0, int(p.getPlotType())))], GC.getTerrainInfo(p.getTerrainType()).getType(),
		(feat >= 0 and GC.getFeatureInfo(feat).getType()) or "-", (imp >= 0 and GC.getImprovementInfo(imp).getType()) or "-",
		p.getOwner(), p.isRevealed(GC.getGame().getActiveTeam(), False), p.isVisible(GC.getGame().getActiveTeam(), False),
		p.getDebugVisualLayer(0), p.getDebugVisualLayer(1))
	log(s)


def clearPlot(p, plotType):
	if p.getPlotType() != plotType:
		p.setPlotType(plotType, True, True)
	if plotType != PlotTypes.PLOT_OCEAN and p.getTerrainType() != T("TERRAIN_GRASSLAND"):
		p.setTerrainType(T("TERRAIN_GRASSLAND"), True, True)
	if p.getFeatureType() >= 0:
		p.setFeatureType(-1, 0)
	if p.getBonusType(-1) >= 0:
		p.setBonusType(-1)
	if p.getImprovementType() >= 0:
		p.setImprovementType(-1)


def findRow(cx, cy, iP):
	# r10-bench 2026-11-16: run r10probe1 (C2C_Pangaea 96x64) found no row with the strict test.  Pass 1 = the
	# original strict test over more offsets; pass 2 also takes water / peak plots (clearPlot turns them into
	# grassland / hills anyway) and only refuses cities, units and plots off the map.
	MAP = GC.getMap()
	for strict in (True, False):
		for dy in (3, -3, 4, -4, 5, -5, 6, -6):
			for x0 in (cx - 6, cx - 8, cx - 4, cx - 10, cx - 2, cx - 12, cx):
				ok = True
				xs = []
				for k in range(6):
					p = MAP.plot(x0 + 2 * k, cy + dy)
					if p is None or p.getX() < 0 or p.isCity() or p.getNumUnits() > 0:
						ok = False
						break
					if strict and (p.isWater() or p.isPeak()):
						ok = False
						break
					xs.append((p.getX(), p.getY()))
				if ok:
					if not strict:
						log("PROBE findRow: no all-land row; using a row with water / peak plots (converted to land)")
					return xs
	return None


def findWater(cx, cy, taken):
	MAP = GC.getMap()
	best = None
	for dx in range(-9, 10):
		for dy in range(-9, 10):
			p = MAP.plot(cx + dx, cy + dy)
			if p is None or p.getX() < 0 or not p.isWater() or p.isLake() or p.getNumUnits() > 0:
				continue
			if (p.getX(), p.getY()) in taken:
				continue
			d = max(abs(dx), abs(dy))
			if d >= 2 and (best is None or d < best[0]):
				best = (d, p.getX(), p.getY())
	if best is None:
		return None
	return (best[1], best[2])


def findFar(cx, cy, taken):
	# a land plot 8-11 plots from the capital (outside its sight and borders) for the fog test
	MAP = GC.getMap()
	for d in (9, 10, 8, 11):
		for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d), (d, d), (-d, -d), (d, -d), (-d, d)):
			p = MAP.plot(cx + dx, cy + dy)
			if p is None or p.getX() < 0 or p.isWater() or p.isPeak() or p.isCity() or p.getOwner() >= 0:
				continue
			q = MAP.plot(p.getX() + 1, p.getY())
			if q is None or q.isWater() or q.isPeak():
				continue
			if (p.getX(), p.getY()) not in taken:
				return (p.getX(), p.getY())
	return None


def helperUnit(pl):
	for u in list(pl.units()):
		if not GC.getUnitInfo(u.getUnitType()).isFound() and GC.getUnitInfo(u.getUnitType()).getDomainType() == DomainTypes.DOMAIN_LAND:
			return u
	return None


def setLayers():
	# the debug layers of the seven plots (set again after a load, P5)
	S = PP["sites"]
	WT = T("IMPROVEMENT_STONE_WATCHTOWER")
	MW = T("IMPROVEMENT_MODERN_WINDMILL")
	plotAt(S["a"]).setDebugVisualLayer(0, WT)
	plotAt(S["b"]).setDebugVisualLayer(0, MW)
	plotAt(S["b"]).setDebugVisualLayer(1, WT)
	plotAt(S["c"]).setDebugVisualLayer(0, MW)
	plotAt(S["d"]).setDebugVisualLayer(0, WT)
	plotAt(S["e"]).setDebugVisualLayer(0, T("IMPROVEMENT_SEA_MILL"))
	plotAt(S["f"]).setDebugVisualLayer(0, T("IMPROVEMENT_WINDMILL"))
	fg = T("FEATURE_HZ_PROBE_WATCHTOWER")
	if fg < 0:
		log("PROBE (g) FEATURE_HZ_PROBE_WATCHTOWER is not loaded (dummy feature not staged) - check g skipped")
	else:
		plotAt(S["g"]).setDebugVisualFeature(fg)
	for n in NAMES:
		plotLine(n)
	counters("after setLayers")


def setup():
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	pl = GC.getPlayer(iP)
	MAP = GC.getMap()
	log("PROBE map %d x %d, %d plots" % (MAP.getGridWidth(), MAP.getGridHeight(), MAP.numPlots()))
	sp = pl.getStartingPlot()
	c = pl.initCity(sp.getX(), sp.getY())
	PP["cap"] = (c.getX(), c.getY())
	pl.setCurrentEra(T("C2C_ERA_INDUSTRIAL"))
	row = findRow(c.getX(), c.getY(), iP)
	if row is None:
		log("PROBE no free land row near the capital - stop")
		for k in range(6):
			p = MAP.plot(c.getX() - 6 + 2 * k, c.getY() + 3)
			log("PROBE   row plot %d: x %d water %s peak %s city %s units %d" % (k, p.getX(), p.isWater(), p.isPeak(), p.isCity(), p.getNumUnits()))
		return False
	S = PP["sites"]
	for n, xy in zip("abcfg", [row[0], row[1], row[2], row[3], row[4]]):
		S[n] = xy
	taken = [S[n] for n in S.keys()] + [PP["cap"]]
	w = findWater(c.getX(), c.getY(), taken)
	if w is None:
		w = row[5]
		p = plotAt(w)
		clearPlot(p, PlotTypes.PLOT_OCEAN)
		p.setTerrainType(T("TERRAIN_COAST"), True, True)
		log("PROBE no sea plot near the capital: (%d,%d) turned into coast" % w)
	S["e"] = w
	d = findFar(c.getX(), c.getY(), taken + [w])
	if d is None:
		log("PROBE no far land plot for (d) - stop")
		return False
	S["d"] = d
	# terrain and primaries
	for n in "acfg":
		clearPlot(plotAt(S[n]), PlotTypes.PLOT_LAND)
	clearPlot(plotAt(S["b"]), PlotTypes.PLOT_HILLS)
	clearPlot(plotAt(S["d"]), PlotTypes.PLOT_LAND)
	plotAt(S["d"]).setFeatureType(T("FEATURE_FOREST"), 0)
	pe = plotAt(S["e"])
	if pe.getImprovementType() >= 0:
		pe.setImprovementType(-1)
	for n in "abcefg":
		plotAt(S[n]).setOwner(iP)
	plotAt(S["a"]).setImprovementType(T("IMPROVEMENT_FARM"))
	plotAt(S["b"]).setImprovementType(T("IMPROVEMENT_MINE"))
	plotAt(S["c"]).setImprovementType(T("IMPROVEMENT_TOWN"))
	pe.setImprovementType(T("IMPROVEMENT_FISHING_BOATS"))
	plotAt(S["f"]).setImprovementType(T("IMPROVEMENT_FARM"))
	# the unit beside (d) (P3) and one for P7
	u = helperUnit(pl)
	if u is None:
		u = pl.initUnit(T("UNIT_WARRIOR"), c.getX(), c.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
	PP["fogunit"] = u.getID()
	u.setXY(S["d"][0] + 1, S["d"][1], False, True, False)
	u2 = pl.initUnit(u.getUnitType(), c.getX(), c.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
	PP["p7unit"] = u2.getID()
	f = open(os.path.join(outdir, "probe_gfx_sites.txt"), "w")
	for n in NAMES:
		f.write("%s %d %d\n" % (n, S[n][0], S[n][1]))
	f.close()
	log("PROBE sites written to %s" % os.path.join(outdir, "probe_gfx_sites.txt"))
	return True


def readSites():
	for line in open(cfg["scn_sites"], "r").readlines():
		p = line.split()
		if len(p) == 3:
			PP["sites"][p[0]] = (int(p[1]), int(p[2]))


def _noUnits():
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	for u in list(pl.units()):
		if GC.getUnitInfo(u.getUnitType()).isFound():
			u.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
	CyInterface().clearSelectionList()


def _era(name):
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	GAME.setAIAutoPlay(iP, 1)		# no era popup for the human player during the picture run
	GC.getPlayer(iP).setCurrentEra(T(name))
	GAME.setAIAutoPlay(iP, 0)
	log("PROBE P6 owner era now %s" % name)
	counters("after era %s" % name)


def _offset(dx, dy):
	plotAt(PP["sites"]["f"]).setDebugVisualPointOffset(0, dx, dy)
	log("PROBE P8 (f) slot 0 point offset (%d, %d)" % (dx, dy))
	counters("after offset (%d,%d)" % (dx, dy))


def _moveFogUnit(toCapital):
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	u = GC.getPlayer(iP).getUnit(PP["fogunit"])
	S = PP["sites"]
	GAME.setAIAutoPlay(iP, 1)
	if toCapital:
		u.setXY(PP["cap"][0], PP["cap"][1], False, True, False)
	else:
		u.setXY(S["d"][0] + 1, S["d"][1], False, True, False)
	GAME.setAIAutoPlay(iP, 0)
	plotLine("d")


def _removeFogged():
	plotAt(PP["sites"]["d"]).setDebugVisualLayer(0, -1)
	log("PROBE P3 (d) watchtower layer removed while fogged: it must stay drawn until (d) is seen again")
	plotLine("d")


def _p7():
	# the programmatic half of P7: a unit selected on (b), moved to (c), the counters read.  The exe's own picking
	# (click, right-click flyout, hover) needs a person or mouse input - see ENGINE_PROBE_BUILD.md section 6.
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	u = GC.getPlayer(iP).getUnit(PP["p7unit"])
	S = PP["sites"]
	u.setXY(S["b"][0], S["b"][1], False, True, False)
	CyInterface().selectUnit(u, True, False, False)
	log("PROBE P7 unit %d on (b), selected; plot of the unit (%d,%d)" % (u.getID(), u.getX(), u.getY()))
	u.getGroup().pushMission(MissionTypes.MISSION_MOVE_TO, S["c"][0], S["c"][1], 0, False, True, MissionAITypes.NO_MISSIONAI, u.plot(), u)
	counters("P7 after select + move order")


def _p7after():
	u = GC.getPlayer(GC.getGame().getActivePlayer()).getUnit(PP["p7unit"])
	log("PROBE P7 unit now at (%d,%d)" % (u.getX(), u.getY()))
	CyInterface().clearSelectionList()
	counters("P7 end")


def _save():
	sp = os.path.join(outdir, "probe_gfx_p5.CivBeyondSwordSave")
	counters("before save")
	GC.getGame().saveGame(sp)
	try:
		sz = os.path.getsize(sp)
	except:
		sz = -1
	log("PROBE P5 saved %s (%d bytes); run 2: loadfile=<this> ctl:scn_mode=afterload ctl:scn_sites=%s" % (sp, sz, os.path.join(outdir, "probe_gfx_sites.txt")))


def pictures(prefix):
	S = PP["sites"]
	for n in NAMES:
		for z, zn in ((ZD, "default"), (ZC, "close")):
			look(S[n][0], S[n][1], z)
			wait(3)
			shot("%s_%s_%s" % (prefix, n, zn))


def queueNew():
	S = PP["sites"]
	interface("hideall")
	wait(4)
	look(S["a"][0], S["a"][1], ZD)
	wait(2)
	shot("_throwaway_start", differ=False)
	wait(10)
	# P1: all seven drawn where intended
	pictures("p1")
	look(S["c"][0], S["c"][1], 0.4)
	wait(3)
	shot("p1_overview_row")
	do(counters, "P1 done")
	# P2: animation - two frames of the turbine half a second apart (compare them by eye / pixel difference)
	for n in ("b", "c"):
		look(S[n][0], S[n][1], ZC)
		wait(3)
		shot("p2_%s_frame1" % n, differ=False)
		wait(0.5)
		shot("p2_%s_frame2" % n, differ=False)
	# P8: point offset on (f)
	look(S["f"][0], S["f"][1], ZC)
	wait(3)
	shot("p8_f_offset_0", differ=False)
	for dx, dy in ((60, 60), (-60, 60), (0, 0)):
		do(_offset, dx, dy)
		wait(3)
		shot("p8_f_offset_%d_%d" % (dx, dy), differ=False)
	# P6: era change of the owner (industrial -> atomic): (b) mine and (f) windmill proxy swap their era art
	for n in ("b", "f"):
		look(S[n][0], S[n][1], ZC)
		wait(3)
		shot("p6_%s_industrial" % n, differ=False)
	do(_era, "C2C_ERA_ATOMIC")
	wait(3)
	for n in ("b", "f"):
		look(S[n][0], S[n][1], ZC)
		wait(3)
		shot("p6_%s_atomic" % n, differ=False)
	# P3: fog memory on (d)
	look(S["d"][0], S["d"][1], ZC)
	wait(3)
	shot("p3_d_visible", differ=False)
	do(_moveFogUnit, True)
	wait(3)
	shot("p3_d_fogged")
	do(_removeFogged)
	wait(3)
	shot("p3_d_fogged_removed", differ=False)
	do(_moveFogUnit, False)
	wait(3)
	shot("p3_d_seen_again")
	# P4: paging - the camera far away and back ten times
	MAP = GC.getMap()
	fx = (S["a"][0] + MAP.getGridWidth() / 2) % MAP.getGridWidth()
	log("PROBE P4 far point (%d,%d), %d plots from (a) along x" % (fx, S["a"][1], MAP.getGridWidth() / 2))
	for k in range(10):
		look(fx, S["a"][1], ZD)
		wait(3)
		do(counters, "P4 away %d" % k)
		look(S["b"][0], S["b"][1], ZD)
		wait(3)
		do(counters, "P4 back %d" % k)
	pictures("p4")
	# P7 (programmatic part)
	interface("show")
	look(S["b"][0], S["b"][1], ZD)
	wait(2)
	do(_p7)
	wait(4)
	shot("p7_b_c_unit", differ=False)
	do(_p7after)
	# P5 (first half): save
	do(_save)
	wait(2)


def queueAfterLoad():
	S = PP["sites"]
	for n in NAMES:
		plotLine(n)
	c = counters("P5 right after load (expected: proxies 0, builders 0, layers -1/-1)")
	if c[1] != 0 or c[2] != 0:
		log("PROBE P5 FAIL: proxies or builders exist right after loading")
	interface("hideall")
	wait(4)
	look(S["b"][0], S["b"][1], ZD)
	wait(2)
	shot("_throwaway_start", differ=False)
	wait(10)
	pictures("p5_loaded_nolayers")
	do(setLayers)
	wait(3)
	pictures("p5_loaded_relayered")
	do(counters, "P5 end")


def onStart():
	try:
		GAME = GC.getGame()
		if GAME.isDebugMode():
			GAME.toggleDebugMode()		# debug mode shows the TRUE layer and would hide the fog test
		p0 = GC.getMap().plot(0, 0)
		if not hasattr(p0, "setDebugVisualLayer"):
			log("PROBE no setDebugVisualLayer: this is not the rebuilt8-gfxprobe DLL - stop")
			then_finish("probe: wrong DLL")
			return
		iP = GAME.getActivePlayer()
		counters("start")
		if cfg.get("scn_mode", "new") == "afterload":
			readSites()
			queueAfterLoad()
		else:
			# while player 0 is on AI autoplay every popup of the setup is dropped (CvPlayer::addPopup)
			GAME.setAIAutoPlay(iP, 1)
			ok = setup()
			GAME.setAIAutoPlay(iP, 0)
			if not ok:
				then_finish("probe: setup failed")
				return
			setLayers()
			do(_noUnits)
			queueNew()
	except:
		fail("probe_gfx onStart")
	then_finish("probe_gfx %s done" % cfg.get("scn_mode", "new"))
