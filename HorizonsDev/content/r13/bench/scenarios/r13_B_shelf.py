# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage B - TERRAIN_HZ_SHELF on a hand-made stage of DT's three
# terrain files (INTERFACE_DT_DM.md DT-1) (r13-bench, 2026-12-05; paper content/r13/BENCH_R13.md).
#   ctl:scn_mode=new     a NEW small C2C_Sol game, every seat AI: the terrain's info, DT-1's probe code (A = land retiled,
#                        B = water raised by reshape(PLOT_LAND, shelf)) around a coast plot near player 0's start, a few
#                        neighbours set to PLAINS / TUNDRA so that every seam the brief names exists, worker builds and
#                        improvements on shelf plots against grassland controls, two background pictures (expected BAD:
#                        the window is behind), save to ctl:scn_save, sites to ctl:scn_sites
#   ctl:scn_mode=reload  the save loaded: the shelf plots read back against ctl:scn_sites
# Lines "R13B".
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
SV = {"ticks": 0, "stage": 0, "x0": -1, "y0": -1, "plots": []}
RING = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]


def note(s):
	log("R13B " + s)


def T(s):
	return GC.getInfoTypeForString(s)


def P(x, y):
	m = GC.getMap()
	if x < 0 or y < 0 or x >= m.getGridWidth() or y >= m.getGridHeight():
		return None
	return m.plot(x, y)


def tname(t):
	if t < 0:
		return "-"
	return GC.getTerrainInfo(t).getType().replace("TERRAIN_", "")


def ylds(p):
	return "%d/%d/%d" % (p.getYield(YieldTypes.YIELD_FOOD), p.getYield(YieldTypes.YIELD_PRODUCTION), p.getYield(YieldTypes.YIELD_COMMERCE))


def info(iS):
	t = GC.getTerrainInfo(iS)
	y = [t.getYield(i) for i in xrange(3)]
	s = "id %d type %s description '%s' yields %s water %d found %d movement %d impassable %d" % (iS, t.getType(), t.getDescription(), y,
		int(t.isWaterTerrain()), int(t.isFound()), t.getMovementCost(), int(t.isImpassable()))
	try:
		s += " art '%s'" % t.getArtDefineTag()
	except:
		pass
	note("TERRAIN " + s)
	try:
		h = CyGameTextMgr().getTerrainHelp(iS, False)
		note("TERRAIN help text: %s" % h.encode("ascii", "replace").replace("\n", " | "))
		h = CyGameTextMgr().getTerrainHelp(iS, True)
		note("TERRAIN pedia text: %s" % h.encode("ascii", "replace").replace("\n", " | ")[:600])
	except:
		fail("R13B help text")


def findSite():
	pl = GC.getPlayer(0)
	sp = pl.getStartingPlot()
	best = None
	bd = 99
	for dx in xrange(-8, 9):
		for dy in xrange(-8, 9):
			p = P(sp.getX() + dx, sp.getY() + dy)
			if p is None or not p.isWater() or p.isLake():
				continue
			nl = 0
			for ex, ey in RING:
				q = P(p.getX() + ex, p.getY() + ey)
				if q is not None and not q.isWater():
					nl += 1
			d = max(abs(dx), abs(dy))
			if nl >= 2 and nl <= 5 and d < bd:
				best = p
				bd = d
	return best, sp


def probe():
	iS = T("TERRAIN_HZ_SHELF")
	if iS < 0:
		note("TERRAIN_HZ_SHELF NOT FOUND - the stage did not load it")
		return
	info(iS)
	site, sp = findSite()
	if site is None:
		note("no coast site within 8 of player 0's start (%d,%d)" % (sp.getX(), sp.getY()))
		return
	x0 = site.getX()
	y0 = site.getY()
	SV["x0"] = x0
	SV["y0"] = y0
	M = GC.getMap()
	note("site: coast plot (%d,%d) %s, player 0 start (%d,%d); %s areas %d" % (x0, y0, tname(site.getTerrainType()), sp.getX(), sp.getY(), "", M.getNumAreas()))
	done = []
	tA = tB = 0.0
	for dx in range(-3, 4):
		for dy in range(-3, 4):
			p = M.plot(x0 + dx, y0 + dy)
			if p is None or p.isCity() or p.getNumUnits() > 0:
				continue
			if not p.isWater():
				old = tname(p.getTerrainType())
				a = time.clock()
				p.setFeatureType(-1, 0)
				p.setTerrainType(iS, True, True)
				tA += time.clock() - a
				done.append(("A", p.getX(), p.getY(), old))
			elif not p.wouldRecalculateAreas(PlotTypes.PLOT_LAND):
				old = tname(p.getTerrainType())
				a = time.clock()
				r = p.reshape(PlotTypes.PLOT_LAND, iS)
				tB += time.clock() - a
				if r:
					done.append(("B", p.getX(), p.getY(), old))
	SV["plots"] = [(d[1], d[2]) for d in done]
	nA = len([d for d in done if d[0] == "A"])
	nB = len(done) - nA
	note("DT-1 probe: A (land retiled) %d plots %.0f ms, B (water raised by reshape) %d plots %.0f ms; areas now %d" % (nA, 1000 * tA, nB, 1000 * tB, M.getNumAreas()))
	note("DT-1 plots: %s" % " ".join(["%s(%d,%d)%s>%s" % (d[0], d[1], d[2], d[3], tname(M.plot(d[1], d[2]).getTerrainType())) for d in done]))
	# seams: in the ring at distance 4, every third land plot PLAINS, every third TUNDRA (terrain only), the rest stays
	k = 0
	seam = []
	for dx in range(-4, 5):
		for dy in range(-4, 5):
			if max(abs(dx), abs(dy)) != 4:
				continue
			p = M.plot(x0 + dx, y0 + dy)
			if p is None or p.isWater() or p.isCity() or p.isPeak():
				continue
			k += 1
			if k % 3 == 1:
				p.setTerrainType(T("TERRAIN_PLAINS"), True, True)
				seam.append("PLAINS(%d,%d)" % (p.getX(), p.getY()))
			elif k % 3 == 2:
				p.setTerrainType(T("TERRAIN_TUNDRA"), True, True)
				seam.append("TUNDRA(%d,%d)" % (p.getX(), p.getY()))
	note("seam plots set at distance 4: %s" % " ".join(seam))
	nb = {}
	for x, y in SV["plots"]:
		for ex, ey in RING:
			q = P(x + ex, y + ey)
			if q is not None and q.getTerrainType() != iS:
				k2 = tname(q.getTerrainType())
				nb[k2] = nb.get(k2, 0) + 1
	note("shelf plots' non-shelf neighbours by terrain: %s" % " ".join(["%s %d" % (k3, v) for k3, v in sorted(nb.items())]))
	works(iS)


def works(iS):
	M = GC.getMap()
	shelf = [M.plot(x, y) for x, y in SV["plots"]]
	ctrl = []
	gr = T("TERRAIN_GRASSLAND")
	for i in xrange(M.numPlots()):
		if len(ctrl) >= 40:
			break
		p = M.plotByIndex(i)
		if p.getTerrainType() == gr and p.isFlatlands() and not p.isCity() and p.getFeatureType() < 0 and p.getOwner() < 0:
			ctrl.append(p)
	note("shelf plots %d (yields %s; fresh water %d, river side %d); grassland controls %d" % (len(shelf), " ".join([ylds(p) for p in shelf[:6]]),
		len([p for p in shelf if p.isFreshWater()]), len([p for p in shelf if p.isRiverSide()]), len(ctrl)))
	bs = {}
	bc = {}
	for b in xrange(GC.getNumBuildInfos()):
		for p in shelf:
			if p.canBuild(b, 0, False):
				bs[b] = bs.get(b, 0) + 1
		for p in ctrl:
			if p.canBuild(b, 0, False):
				bc[b] = bc.get(b, 0) + 1
	def bn(b):
		return GC.getBuildInfo(b).getType().replace("BUILD_", "")
	note("worker builds possible on shelf plots (canBuild for player 0, techs not tested): %s" % (" ".join(["%s %d" % (bn(b), v) for b, v in sorted(bs.items())]) or "NONE"))
	note("worker builds on the grassland controls: %d build types, e.g. %s" % (len(bc), " ".join([bn(b) for b in sorted(bc.keys())[:25]])))
	im = {}
	for i in xrange(GC.getNumImprovementInfos()):
		for p in shelf:
			if p.canHaveImprovement(i, -1, True):
				im[i] = im.get(i, 0) + 1
	note("improvements canHaveImprovement(potential) on shelf plots: %s" % (" ".join(["%s %d" % (GC.getImprovementInfo(i).getType().replace("IMPROVEMENT_", ""), v) for i, v in sorted(im.items())]) or "NONE"))
	fe = []
	for f in xrange(GC.getNumFeatureInfos()):
		for p in shelf:
			if p.canHaveFeature(f):
				fe.append(GC.getFeatureInfo(f).getType())
				break
	note("features canHaveFeature on any shelf plot: %s" % (" ".join(fe) or "NONE"))


def pictures():
	try:
		revealAll()
		interface("hideall")
		look(SV["x0"], SV["y0"], 0.18)
		shot("shelf_regional")
		look(SV["x0"], SV["y0"], 0.08)
		shot("shelf_close")
		interface("show")
	except:
		fail("R13B pictures")


def onStart():
	G = GC.getGame()
	mode = cfg.get("scn_mode", "new")
	note("START mode %s turn %d map %s %dx%d" % (mode, G.getGameTurn(), GC.getMap().getMapScriptName(), GC.getMap().getGridWidth(), GC.getMap().getGridHeight()))
	if mode == "reload":
		try:
			f = open(cfg["scn_sites"])
			sites = eval(f.read())
			f.close()
			iS = T("TERRAIN_HZ_SHELF")
			ok = 0
			for x, y in sites["plots"]:
				if P(x, y).getTerrainType() == iS:
					ok += 1
			note("RELOAD shelf id %d; %d of %d shelf plots read back; yields %s" % (iS, ok, len(sites["plots"]), " ".join([ylds(P(x, y)) for x, y in sites["plots"][:6]])))
		except:
			fail("R13B reload")
		SV["stage"] = 90
		return
	try:
		probe()
	except:
		fail("R13B probe")
	if SV["x0"] >= 0 and cfg.get("scn_pics", "1") == "1":
		pictures()
	SV["stage"] = 1


def onUpdate():
	SV["ticks"] += 1
	if SV["stage"] == 1 and SV["ticks"] >= 40:
		SV["stage"] = 2
		try:
			f = open(cfg["scn_sites"], "w")
			f.write(repr({"x0": SV["x0"], "y0": SV["y0"], "plots": SV["plots"]}))
			f.close()
			sp = cfg["scn_save"]
			GC.getGame().saveGame(sp)
			note("SAVED %s; sites %s" % (sp, cfg["scn_sites"]))
		except:
			fail("R13B save")
		then_finish("R13B done")
	if SV["stage"] == 90:
		SV["stage"] = 99
		finish("R13B reload done")
