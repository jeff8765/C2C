# VARIANT v2 of probe_gfx.py (r10-bench, 2026-11-16, after runs r10probe1b / r10probe2), mode "new" only:
#   * sites on LAND near the capital (greedy pick, not a row - run 1b's row had to be made of converted sea plots, so
#     every test plot was a one-plot island and no unit could walk onto (b));
#   * P2 control: (h) a REAL Modern Windmill (primary) worked by the capital, (i) Farm + Modern Windmill proxy worked by
#     the capital, (j) a REAL Modern Windmill not worked - does the turbine turn at all, and only when worked?
#   * P4 replacement: paging in this DLL only pages IN (CvPlotPaging::UpdatePaging; graphics are hidden only by
#     EvictGraphics under memory pressure), so run 1b's camera trips never destroyed a builder.  Here every host is
#     un-revealed and revealed again ten times (CvPlot::setRevealed -> hideGraphics(ALL) -> updateGraphics), which
#     destroys and re-creates the proxy builders the way paging-out would;
#   * P1 hover / P7 clicks with real mouse input to the bench's game window only (run\mouseserver.py answers the
#     mouse() requests; it refuses when the game is not the foreground window);
#   * P3, P5, P6, P8 are not repeated (run 1b / run 2 have them).
# Original header follows.
#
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
NAMES = "abcdefghij"
MSEQ = [0]
MHOLD = {}


def _mouseStep(kind, fx, fy, key):
	# a queue step that writes a mouse request for run\mouseserver.py and holds the queue until it is answered (20 s)
	import time
	d = os.path.join(outdir, "mouse")
	if not MHOLD.has_key(key):
		if not os.path.isdir(d):
			os.makedirs(d)
		MSEQ[0] += 1
		base = os.path.join(d, "%03d" % MSEQ[0])
		f = open(base + ".tmp", "w")
		f.write("%s %.4f %.4f\n" % (kind, fx, fy))
		f.close()
		os.rename(base + ".tmp", base + ".req")
		MHOLD[key] = (time.clock() + 20.0, base + ".res")
	tEnd, res = MHOLD[key]
	if os.path.isfile(res):
		txt = open(res).read().strip()
		if txt:
			log("PROBE MOUSE %s %s %.3f %.3f: %s" % (key, kind, fx, fy, txt))
			return
	if time.clock() > tEnd:
		log("PROBE MOUSE %s %s: no answer within 20 s" % (key, kind))
		return
	_SQ.insert(0, ("call", (_mouseStep, (kind, fx, fy, key))))


def mouse(kind, fx, fy, key):
	do(_mouseStep, kind, fx, fy, key)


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


def landOk(p):
	return not (p is None or p.getX() < 0 or p.isWater() or p.isPeak() or p.isCity() or p.getNumUnits() > 0)


def landNeighbours(p):
	n = 0
	for dx in (-1, 0, 1):
		for dy in (-1, 0, 1):
			if dx or dy:
				q = GC.getMap().plot(p.getX() + dx, p.getY() + dy)
				if q is not None and q.getX() >= 0 and not q.isWater():
					n += 1
	return n


def pickLand(cx, cy, dmin, dmax, count, taken, minLand):
	# greedy: land plots at Chebyshev distance dmin..dmax from the capital, nearest first, at least 2 apart from
	# every plot taken so far, with at least minLand land neighbours (no one-plot islands)
	MAP = GC.getMap()
	cand = []
	for dx in range(-dmax, dmax + 1):
		for dy in range(-dmax, dmax + 1):
			d = max(abs(dx), abs(dy))
			if d < dmin:
				continue
			p = MAP.plot(cx + dx, cy + dy)
			if landOk(p) and landNeighbours(p) >= minLand:
				cand.append((d, abs(dy), dx, p.getX(), p.getY()))
	cand.sort()
	out = []
	for c in cand:
		xy = (c[3], c[4])
		ok = True
		for t in taken + out:
			if max(abs(t[0] - xy[0]), abs(t[1] - xy[1])) < 2:
				ok = False
				break
		if ok:
			out.append(xy)
			if len(out) == count:
				return out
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
	plotAt(S["i"]).setDebugVisualLayer(0, MW)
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
	S = PP["sites"]
	# (h) (i): next to the capital (worked); (a) (b) (c) (f) (g) (j): land 3-7 plots away
	hi = pickLand(c.getX(), c.getY(), 1, 1, 2, [], 4)
	if hi is None:
		hi = pickLand(c.getX(), c.getY(), 1, 1, 2, [], 0)
	if hi is None:
		log("PROBE v2: no two land plots next to the capital (%d,%d); its neighbours:" % (c.getX(), c.getY()))
		free = []
		for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)):
			q = MAP.plot(c.getX() + dx, c.getY() + dy)
			log("PROBE   (%d,%d) type %d water %s peak %s city %s units %d" % (q.getX(), q.getY(), int(q.getPlotType()), q.isWater(), q.isPeak(), q.isCity(), q.getNumUnits()))
			if q.getX() >= 0 and not q.isCity():
				free.append((dx, dy, q.getX(), q.getY()))
		# fall-back: two neighbours 2 apart, made into grassland (clearPlot below)
		for a in free:
			for b in free:
				if max(abs(a[0] - b[0]), abs(a[1] - b[1])) >= 2 and hi is None:
					hi = [(a[2], a[3]), (b[2], b[3])]
		if hi is None:
			return False
		log("PROBE v2: (h) (i) = %s, converted to land" % (hi,))
	S["h"], S["i"] = hi
	rest = pickLand(c.getX(), c.getY(), 3, 7, 6, list(hi), 6)
	if rest is None:
		rest = pickLand(c.getX(), c.getY(), 3, 8, 6, list(hi), 4)
	if rest is None:
		rest = pickLand(c.getX(), c.getY(), 3, 9, 6, list(hi), 0)
	if rest is None:
		log("PROBE v2: not six land plots 3-9 from the capital - stop")
		return False
	for n, xy in zip("abcfgj", rest):
		S[n] = xy
	log("PROBE v2 sites picked on land: %s" % " ".join(["%s(%d,%d)" % (n, S[n][0], S[n][1]) for n in "abcfghij"]))
	taken = [S[n] for n in S.keys()] + [PP["cap"]]
	w = findWater(c.getX(), c.getY(), taken)
	if w is None:
		w = pickLand(c.getX(), c.getY(), 3, 9, 1, taken, 0)[0]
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
	# v2: P2 control plots
	for n in "hij":
		clearPlot(plotAt(S[n]), PlotTypes.PLOT_LAND)
		plotAt(S[n]).setOwner(iP)
	plotAt(S["h"]).setImprovementType(T("IMPROVEMENT_MODERN_WINDMILL"))
	plotAt(S["i"]).setImprovementType(T("IMPROVEMENT_FARM"))
	plotAt(S["j"]).setImprovementType(T("IMPROVEMENT_MODERN_WINDMILL"))
	c.setPopulation(12)		# more citizens than workable plots: every plot in the capital's radius is worked
	# the unit beside (d) (P3) and one for P7, beside (b) on land (the mouse move order takes it onto (b))
	u = helperUnit(pl)
	if u is None:
		u = pl.initUnit(T("UNIT_WARRIOR"), c.getX(), c.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
	PP["fogunit"] = u.getID()
	u.setXY(S["d"][0] + 1, S["d"][1], False, True, False)
	u2 = pl.initUnit(u.getUnitType(), c.getX(), c.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
	PP["p7unit"] = u2.getID()
	PP["p7from"] = None
	for dx, dy in ((-1, 0), (0, -1), (1, 0), (-1, -1), (1, -1), (0, 1), (-1, 1), (1, 1)):
		q = MAP.plot(S["b"][0] + dx, S["b"][1] + dy)
		if landOk(q) and (q.getX(), q.getY()) not in [S[n] for n in S.keys()]:
			PP["p7from"] = (q.getX(), q.getY())
			break
	log("PROBE v2 P7 start plot beside (b): %s" % (PP["p7from"],))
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


# ------------------------------------------------------------------------------------------------- v2 additions
# screen points (fractions of the 1600x900 client area) at the CLOSE zoom with the camera on a plot: plot centre, the
# NE corner model's mast and the NW corner model's tower (measured on run 1b's p1_b_close.png)
PT_CENTRE = (0.494, 0.433)
PT_NE = (0.6125, 0.25)
PT_NW = (0.405, 0.23)


def _worked(tag):
	c = GC.getMap().plot(PP["cap"][0], PP["cap"][1]).getPlotCity()
	s = []
	for n in "abchij":
		p = plotAt(PP["sites"][n])
		w = False
		try:
			w = c.isWorkingPlot(p)
		except:
			w = "?"
		s.append("%s %s" % (n, w))
	log("PROBE v2 worked %s: pop %d; %s" % (tag, c.getPopulation(), ", ".join(s)))


def _reveal(bValue, k):
	iTeam = GC.getGame().getActiveTeam()
	for n in "abcdefgi":
		plotAt(PP["sites"][n]).setRevealed(iTeam, bValue, False, -1)
	counters("P4r cycle %d after %s" % (k, (bValue and "reveal") or "un-reveal"))


def _p7place():
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	u = GC.getPlayer(iP).getUnit(PP["p7unit"])
	fr = PP["p7from"]
	if fr is None:
		log("PROBE v2 P7: no land plot beside (b) - the move part is skipped")
		return
	GAME.setAIAutoPlay(iP, 1)
	u.setXY(fr[0], fr[1], False, True, False)
	GAME.setAIAutoPlay(iP, 0)
	CyInterface().selectUnit(u, True, False, False)
	log("PROBE v2 P7 unit %d placed at (%d,%d), selected, moves %d" % (u.getID(), u.getX(), u.getY(), u.getMoves()))


def _p7where(tag):
	u = GC.getPlayer(GC.getGame().getActivePlayer()).getUnit(PP["p7unit"])
	sel = CyInterface().getHeadSelectedUnit()
	sid = -1
	if sel is not None and not sel.isNone():
		sid = sel.getID()
	log("PROBE v2 P7 %s: unit at (%d,%d); head selected unit id %d" % (tag, u.getX(), u.getY(), sid))
	counters("P7 %s" % tag)


def _p7clear():
	CyInterface().clearSelectionList()


def queueV2():
	S = PP["sites"]
	interface("hideall")
	wait(4)
	look(S["h"][0], S["h"][1], ZC)
	wait(2)
	shot("_throwaway_start", differ=False)
	wait(10)
	do(_worked, "start")
	# P1 again on land (default and close)
	pictures("p1")
	look(S["c"][0], S["c"][1], 0.4)
	wait(3)
	shot("p1_overview")
	do(counters, "P1 done")
	# P2 control: three frames per plot (0, +0.5 s, +2.5 s)
	for n in ("h", "i", "j", "b"):
		look(S[n][0], S[n][1], ZC)
		wait(3)
		shot("p2_%s_frame1" % n, differ=False)
		wait(0.5)
		shot("p2_%s_frame2" % n, differ=False)
		wait(2)
		shot("p2_%s_frame3" % n, differ=False)
	do(_worked, "after P2")
	# P4 replacement: un-reveal / reveal every host ten times
	look(S["b"][0], S["b"][1], ZD)
	wait(2)
	for k in range(10):
		do(_reveal, False, k)
		wait(1)
		if k == 0:
			shot("p4r_b_unrevealed", differ=False)
		do(_reveal, True, k)
		wait(1.5)
	pictures("p4r")
	do(counters, "P4r done")
	# P1 hover with the real pointer (interface shown: the plot help appears bottom left)
	interface("show")
	wait(2)
	for n in "abcdefg":
		look(S[n][0], S[n][1], ZC)
		wait(3)
		mouse("move", PT_CENTRE[0], PT_CENTRE[1], "hover_%s_centre" % n)
		wait(2.5)
		shot("p1h_%s_centre" % n, differ=False)
		if n in "abc":
			mouse("move", PT_NE[0], PT_NE[1], "hover_%s_ne" % n)
			wait(2.5)
			shot("p1h_%s_ne" % n, differ=False)
		if n in "abd":
			mouse("move", PT_NW[0], PT_NW[1], "hover_%s_nw" % n)
			wait(2.5)
			shot("p1h_%s_nw" % n, differ=False)
		do(counters, "P1 hover %s" % n)
	# P7 with the real pointer
	look(S["b"][0], S["b"][1], ZC)
	wait(3)
	do(_p7place)
	wait(1.5)
	mouse("rclick", PT_NE[0], PT_NE[1], "p7_rclick_b_ne")
	wait(4)
	do(_p7where, "after right-click on (b)'s NE model")
	shot("p7_b_after_move", differ=False)
	mouse("lclick", PT_CENTRE[0], PT_CENTRE[1], "p7_lclick_b_centre")
	wait(2)
	do(_p7where, "after left-click on (b) centre")
	shot("p7_b_select", differ=False)
	mouse("lclick", PT_NW[0], PT_NW[1], "p7_lclick_b_nw")
	wait(2)
	do(_p7where, "after left-click on (b)'s NW model")
	mouse("rclick", PT_NW[0], PT_NW[1], "p7_rclick_b_nw")
	wait(2)
	do(_p7where, "after right-click on (b)'s NW model")
	look(S["c"][0], S["c"][1], ZC)
	wait(3)
	mouse("lclick", PT_NE[0], PT_NE[1], "p7_lclick_c_ne")
	wait(2)
	do(_p7where, "after left-click on (c)'s NE model")
	shot("p7_c_click", differ=False)
	mouse("rclick", PT_CENTRE[0], PT_CENTRE[1], "p7_rclick_c_centre")
	wait(3)
	do(_p7where, "after right-click on (c) centre")
	shot("p7_c_rclick", differ=False)
	mouse("move", 0.5, 0.9, "park")
	do(_p7clear)
	do(counters, "P7 end")
	wait(2)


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
			queueV2()
	except:
		fail("probe_gfx onStart")
	then_finish("probe_gfx %s done" % cfg.get("scn_mode", "new"))
