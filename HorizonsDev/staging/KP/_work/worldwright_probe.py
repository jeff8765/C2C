# Scenario for the bench hook (Python 2.4, tabs): batch KP (HzWorldwright.py, round 12 Act I) on the TEST BUILD of the
# engine (rebuilt15 with earth E1-E8) and a test stage holding KA KB KS KP, on a COPY of a save (never saved).
# For the bench owner r12-bench. Lines start with "KPW"; "KPW DONE" at the end; every check is "KPW PASS ..." or
# "KPW FAIL ...".
#   ctl:loadfile=<copy>  ctl:autoplay=1 (or 0)  ctl:scenario=<this file>
#   ctl:scn_turns=N        end after N turns (default 30: 6-8 turns of body scan + 20 of the Sol process)
#   ctl:scn_real=1         also ONE real Dig Channel by a stack of workers (MISSION_BUILD; needs the units' missions
#                          to survive the harness - with autoplay the AI may re-plan them: then the line says so)
#   ctl:scn_stack=N        workers in that stack (default 40)
#   ctl:scn_sol=0          leave the Sol process out
# What it does
#   (the real build R is the one place where the ENGINE posts mapWorkCompleted; S1-S6 post it themselves)
#   onStart  S0 the module and its tables are loaded; the engine calls of rebuilt15 exist; the repair ran once on this
#            load (HzWorldwright.repairLog, timed) and the automation default holds for the human seat
#            S1-S6 one of each work through the ENGINE's own Python calls (digRiverChannel, reshape, setImprovementType)
#            on the active player's land, each followed by the build event the DLL posts (HzWorldwright's handler called
#            with a real CyUnit, a real plot and the real build index) - so the counters see exactly what they see in
#            play: the unit moved off a reservoir / polder, the plot changed before the event. Then two more channels
#            beside the first city, a recount, and the markers checked (CH3, RS1, RC3 ... as reached).
#            R (scn_real=1) a stack of workers ordered to Dig Channel beside an own city; checked each turn.
#            SOL the gate project and the first-stage triggers given to team 0 (changeProjectCount, and the Venus
#            Sunshade into a city), the module told to look; then every turn the Sol step is timed (the module's own
#            BeginGameTurn hook runs it; its _solTurn is wrapped here only to time it).
#   onTurn   per turn: "KPW SOL <turn> <ms> scan <cursor> changes <n>"; the real channel's progress
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
SV = {"t": [], "real": None, "realStart": -1, "turn0": -1, "wrapped": False}
OCEAN = int(PlotTypes.PLOT_OCEAN)
LAND = int(PlotTypes.PLOT_LAND)
HILLS = int(PlotTypes.PLOT_HILLS)


def note(s):
	log("KPW " + s)


def ok(name, b, detail=""):
	if b:
		note("PASS %s" % name)
	else:
		note("FAIL %s -- %s" % (name, detail))


def T(s):
	return GC.getInfoTypeForString(s)


def _int(k, d):
	try:
		return int(cfg.get(k, d))
	except:
		return int(d)


def cities(iPlayer):
	try:
		return list(GC.getPlayer(iPlayer).cities())
	except:
		return []


def plotsNear(c, r):
	m = GC.getMap()
	out = []
	for dy in range(-r, r + 1):
		for dx in range(-r, r + 1):
			x = c.getX() + dx
			y = c.getY() + dy
			if x < 0 or y < 0 or x >= m.getGridWidth() or y >= m.getGridHeight():
				continue
			out.append(m.plot(x, y))
	return out


def W():
	import HzWorldwright
	return HzWorldwright


def unitAt(sUnit, p, iPlayer):
	return GC.getPlayer(iPlayer).initUnit(T(sUnit), p.getX(), p.getY(), UnitAITypes.NO_UNITAI,
		DirectionTypes.DIRECTION_SOUTH)


def event(u, sBuild, bFinished, p=None):
	"""The events of a finished build as the engine posts them: mapWorkCompleted [iBuild, iPlayer, iX, iY] for a map
	work (rebuilt15 rc1 does not post it for CyPlot.reshape / digRiverChannel called from Python, so the probe posts it
	with the work's plot), then unitBuildImprovement."""
	if bFinished and p is not None:
		W().onMapWork([T(sBuild), p.getOwner(), p.getX(), p.getY()])
	W().onUnitBuildImprovement((u, T(sBuild), bFinished))


def lastWork():
	l = W().workLog
	if l:
		return l[-1]
	return None


def onStart():
	G = GC.getGame()
	iP = G.getActivePlayer()
	SV["turn0"] = G.getGameTurn()
	note("START turn %d player %d" % (SV["turn0"], iP))
	# S0 ---------------------------------------------------------------------------------------------------------------
	try:
		HW = W()
		import HzWorldwrightData as D
		ok("S0a module and tables loaded", len(D.WORKS) >= 8 and len(D.MARKERS) >= 17, "%d works" % len(D.WORKS))
	except:
		fail("KPW S0 import")
		note("FAIL S0a the module cannot be imported - nothing else is probed")
		finish("KPW import failed")
		return
	p0 = GC.getMap().plotByIndex(0)
	api = []
	for n in ("reshape", "canReshape", "findRiverChannelEdge", "digRiverChannel", "updateIrrigated", "updatePlotGroup"):
		if not hasattr(p0, n):
			api.append(n)
	ok("S0b the rebuilt15 Python calls exist", api == [], "missing %s" % api)
	nBuilds = 0
	for row in D.WORKS:
		if T(row[0]) >= 0:
			nBuilds += 1
	note("INFO builds of the works present in this game: %d of %d" % (nBuilds, len(D.WORKS)))
	ok("S0c the repair ran on this load (once per game)", len(HW.repairLog) == 1 or W()._records().get("rep") is not None,
		"repairLog %s rep %s" % (HW.repairLog, W()._records().get("rep")))
	if HW.repairLog:
		note("INFO repair %s" % (HW.repairLog[0],))
	pl = GC.getPlayer(iP)
	offs = []
	for row in D.WORKS:
		i = T(row[0])
		if i >= 0 and row[5]:
			offs.append((row[0], pl.isAutomatedCanBuild(i)))
	ok("S0d automation default: the new works are off for the human seat", [x for x in offs if x[1]] == [], offs)
	# S1-S6 ------------------------------------------------------------------------------------------------------------
	try:
		works(iP)
	except:
		fail("KPW works")
	if _int("scn_real", 0):
		try:
			realStart(iP)
		except:
			fail("KPW real")
	if _int("scn_sol", 1):
		try:
			solStart(iP)
		except:
			fail("KPW sol")


def works(iP):
	HW = W()
	team = GC.getPlayer(iP).getTeam()
	cs = cities(iP)
	ok("S1-0 the player has cities", len(cs) > 0)
	done = {}
	# S1 channel: an own land plot beside a city whose edge the engine finds
	for c in cs:
		for p in plotsNear(c, 2):
			if "CH" in done:
				break
			if p.getOwner() != iP or p.isCity() or p.isWater() or p.isPeak():
				continue
			side, flow = p.findRiverChannelEdge()
			if side < 0:
				continue
			u = unitAt("UNIT_WORKER", p, iP)
			t0 = time.clock()
			bDug = p.digRiverChannel()
			event(u, "BUILD_HZ_DIG_CHANNEL", True, p)
			dt = time.clock() - t0
			w = lastWork()
			ok("S1 a channel is recorded with its side (dig + event %.1f ms)" % (dt * 1000.0),
				bDug and w is not None and w[2] == "CH" and w[3] == GC.getMap().plotNum(p.getX(), p.getY()) * 4 + side,
				"dug %s side %d last %s" % (bDug, side, w))
			done["CH"] = (c, p)
			u.kill(False, -1)
	# S2 reservoir: flat own land with a river side that the engine allows
	lakeShore = T("TERRAIN_LAKE_SHORE")
	for c in cs:
		if "RS" in done:
			break
		for p in plotsNear(c, 2):
			if p.isCity() or p.getOwner() != iP or not p.canReshape(OCEAN, lakeShore, team):
				continue
			u = unitAt("UNIT_WORKER", p, iP)
			event(u, "BUILD_HZ_FLOOD_RESERVOIR", False)		# a step in progress, as in play
			bOk = p.reshape(OCEAN, lakeShore)
			event(u, "BUILD_HZ_FLOOD_RESERVOIR", True, p)
			w = lastWork()
			ok("S2 a reservoir: the plot became fresh water, the worker stands beside it, the plot is recorded",
				bOk and p.isWater() and not (u.getX() == p.getX() and u.getY() == p.getY()) and w is not None and
				w[2] == "RS" and w[3] == GC.getMap().plotNum(p.getX(), p.getY()),
				"reshape %s water %s unit (%d,%d) last %s" % (bOk, p.isWater(), u.getX(), u.getY(), w))
			done["RS"] = (c, p)
			u.kill(False, -1)
			break
	# S3 / S4 reclaim: coast beside own land (Empolder -> Marsh, Land Fill -> Plains), boat moved off
	for sBuild, sTerrain, sBoat, k in (("BUILD_HZ_EMPOLDER", "TERRAIN_MARSH", "UNIT_WORKBOAT_MIDDLE", "S3"),
			("BUILD_HZ_LAND_FILL", "TERRAIN_PLAINS", "UNIT_WORKBOAT_MODERN", "S4")):
		iT = T(sTerrain)
		bDone = False
		for c in cs:
			if bDone:
				break
			for p in plotsNear(c, 2):
				if not p.isWater() or p.getOwner() != iP or not p.canReshape(LAND, iT, team):
					continue
				u = unitAt(sBoat, p, iP)
				bOk = p.reshape(LAND, iT)
				event(u, sBuild, True, p)
				w = lastWork()
				ok("%s %s: the plot became %s, the boat on water beside it, the plot recorded (%s)" % (k, sBuild, sTerrain,
					w and w[5]), bOk and not p.isWater() and w is not None and w[2] == "RC" and
					w[3] == GC.getMap().plotNum(p.getX(), p.getY()), "reshape %s last %s" % (bOk, w))
				u.kill(False, -1)
				bDone = True
				break
		if not bDone:
			note("INFO %s: no coast plot the engine allows beside the player's cities" % k)
	# S5 cut and fill
	for c in cs:
		if "LV" in done:
			break
		for p in plotsNear(c, 2):
			if not p.isHills() or p.getOwner() != iP or p.isCity() or not p.canReshape(LAND, -1, team):
				continue
			u = unitAt("UNIT_WORKER", p, iP)
			bOk = p.reshape(LAND, -1)
			event(u, "BUILD_HZ_CUT_AND_FILL", True, p)
			w = lastWork()
			ok("S5 a levelled hill is recorded", bOk and not p.isHills() and w is not None and w[2] == "LV", "last %s" % (w,))
			done["LV"] = 1
			u.kill(False, -1)
			break
	# S6 canal: the improvement event of the engine alone records it
	iCanal = T("IMPROVEMENT_HZ_BARGE_CANAL")
	for c in cs:
		if "CN" in done or iCanal < 0:
			break
		for p in plotsNear(c, 2):
			if p.isWater() or p.isCity() or p.getOwner() != iP or not p.isCoastal():
				continue
			n0 = len(HW.workLog)
			p.setImprovementType(iCanal)
			w = lastWork()
			ok("S6 a canal tile is recorded by the engine's improvementBuilt event", len(HW.workLog) == n0 + 1 and
				w[2] == "CN", "last %s" % (w,))
			HW._canalFlush()			# in play: at the next safe point (end of a build / a turn start)
			iNow = p.getImprovementType()
			ok("S6b canal look (DECISIONS_R12 21): a lone tile keeps the base cross; the variants exist in this game",
				iNow == iCanal and T("IMPROVEMENT_HZ_BARGE_CANAL_NS") >= 0 and T("IMPROVEMENT_HZ_BARGE_CANAL_EW") >= 0,
				"now %d, swaps %s" % (iNow, HW.canalLog[-3:]))
			done["CN"] = 1
			break
	# two more channels at the first channel's city -> CH3 there after the recount
	if "CH" in done:
		c = done["CH"][0]
		n = 1
		for p in plotsNear(c, 2):
			if n >= 3:
				break
			if p.getOwner() != iP or p.isCity() or p.isWater() or p.isPeak() or p.findRiverChannelEdge()[0] < 0:
				continue
			if p.getWorkingCity() is None or p.getWorkingCity().getID() != c.getID():
				continue
			u = unitAt("UNIT_WORKER", p, iP)
			if p.digRiverChannel():
				event(u, "BUILD_HZ_DIG_CHANNEL", True, p)
				n += 1
			u.kill(False, -1)
		t0 = time.clock()
		HW.recount()
		dt = time.clock() - t0
		cc = HW.counts(iP)
		note("INFO recount %.1f ms; empire %s; city %s %s" % (dt * 1000.0, cc["empire"], c.getName(),
			cc["cities"].get(c.getID())))
		iCH3 = T("BUILDING_HZ_MARK_CHANNELS_3")
		mine = cc["cities"].get(c.getID(), {}).get("CH", 0)
		ok("S7 the marker CH3 follows the city's count (%d segments)" % mine, iCH3 < 0 or
			c.hasBuilding(iCH3) == (mine >= 3), "has %s" % c.hasBuilding(iCH3))
	if "RS" in done:
		c = done["RS"][0]
		i = T("BUILDING_HZ_MARK_RESERVOIR_1")
		ok("S8 RS1 in the reservoir's city", i < 0 or c.hasBuilding(i), W().counts(iP)["cities"].get(c.getID()))
	# idempotence: a second recount changes nothing
	n0 = len(HW.markerLog)
	HW.recount()
	ok("S9 a second recount changes no marker", len(HW.markerLog) == n0, HW.markerLog[n0:])


def realStart(iP):
	"""R: a stack of workers ordered to dig a channel beside the first city."""
	n = _int("scn_stack", 40)
	for c in cities(iP):
		for p in plotsNear(c, 2):
			if p.getOwner() != iP or p.isCity() or p.isWater() or p.isPeak() or p.findRiverChannelEdge()[0] < 0:
				continue
			us = []
			for k in range(n):
				us.append(unitAt("UNIT_WORKER", p, iP))
			for u in us:
				u.getGroup().pushMission(MissionTypes.MISSION_BUILD, T("BUILD_HZ_DIG_CHANNEL"), -1, 0, False, True,
					MissionAITypes.NO_MISSIONAI, p, u)
			SV["real"] = (p.getX(), p.getY(), len(W().workLog))
			SV["realStart"] = GC.getGame().getGameTurn()
			note("R ordered: %d workers dig a channel at (%d,%d), %d turns left by the engine" % (n, p.getX(), p.getY(),
				p.getBuildTurnsLeft(T("BUILD_HZ_DIG_CHANNEL"), 0, 0)))
			return
	note("INFO R: no channel site")


def solStart(iP):
	HW = W()
	team = GC.getTeam(GC.getPlayer(iP).getTeam())
	for s in ("PROJECT_HZ_LIFE_DETECTION_SURVEY", "PROJECT_HZ_COMING_MARTIAN_SPRING", "PROJECT_HZ_LUNAR_WORLDHOUSE"):
		i = T(s)
		if i >= 0:
			team.changeProjectCount(i, 1)
			note("SOL %s given: created count %d" % (s, GC.getGame().getProjectCreatedCount(i)))
		else:
			note("FAIL SOL %s is not in this game" % s)
	i = T("BUILDING_HZ_VENUS_SUNSHADE")
	cs = cities(iP)
	if i >= 0 and cs:
		cs[0].changeHasBuilding(i, True)
	HW._solCheck = True
	orig = HW._solTurn

	def timed(iTurn):
		t0 = time.clock()
		n0 = len(HW.solLog)
		orig(iTurn)
		dt = time.clock() - t0
		rep, sizes = HW.solReport()
		cur = -9
		try:
			cur = HW._records()["sol"]["cur"]
		except:
			pass
		SV["t"].append((iTurn, dt, len(HW.solLog) - n0))
		note("SOL %d %.1f ms scan %d changes %d stages %s sizes %s" % (iTurn, dt * 1000.0, cur, len(HW.solLog) - n0,
			sorted(rep.keys()), sizes))
	HW._solTurn = timed
	SV["wrapped"] = True


def onTurn(iTurn):
	HW = W()
	if SV["real"] is not None:
		x, y, n0 = SV["real"]
		p = GC.getMap().plot(x, y)
		got = [w for w in HW.workLog[n0:] if w[2] == "CH" and w[3] // 4 == GC.getMap().plotNum(x, y)]
		if got:
			ok("R a real Dig Channel by units is counted from the engine's own mapWorkCompleted (turn %d, %d turns after "
				"the order; how: %s)" % (iTurn, iTurn - SV["realStart"], got[0][5]), got[0][5] == "event")
			SV["real"] = None
		else:
			note("R turn %d: %d turns left" % (iTurn, p.getBuildTurnsLeft(T("BUILD_HZ_DIG_CHANNEL"), 0, 0)))
			if iTurn - SV["realStart"] > 12:
				note("FAIL R no channel after 12 turns (the missions may have been re-planned by the AI under autoplay)")
				SV["real"] = None
	if iTurn - SV["turn0"] >= _int("scn_turns", 30):
		if SV["t"]:
			ts = [t[1] for t in SV["t"]]
			note("SOL summary: %d turns, mean %.1f ms, max %.1f ms, plots changed %d, %d stage(s) running" % (len(ts),
				1000.0 * sum(ts) / len(ts), 1000.0 * max(ts), len(HW.solLog), len(HW.solReport()[0])))
			ok("SOL the process changed plots within the run", len(HW.solLog) > 0, HW.solReport())
		note("DONE")
		finish("KPW done")
