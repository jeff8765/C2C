# Scenario for the bench hook (Python 2.4, tabs): round 15 U4 - time lapse of the Long Voyages in a NEW small game at a
# fast speed (go15 kind NEW + GameSpeed=...; every seat AI, player 0 on autoplay). r14-bench, 2026-12-06; paper
# content/r15/BENCH_R15.md. Lines "R15L". Nothing of the round's content is changed; HzVoyages._pay is wrapped to log
# each payment (the call itself is the module's).
#   onStart: player 0's team granted every enabled technology up to column ctl:scn_col (185); two Earth cities A (capital,
#            population 300, Worldship Yard) and B; the marker values of plan B dumped (markers.tsv)
#   turn ctl:scn_launch: a ship unit per star of ctl:scn_ships made in A and the REAL Depart mission pushed
#            (CySelectionGroup.pushMission(MISSION_HZ_DEPART) -> CvSelectionGroup::startMission -> doOutcomeMission);
#            a hall missing afterwards is put in by changeHasBuilding (said so: "MODULE PATH")
#   every turn: ledger, news, markers (which cities), research, payments, triggers fired, events, Fleet / Landfall
#   turn ctl:scn_recv: the Long Watch Receiver in the capital; ctl:scn_move: the Palace moved A -> B;
#   ctl:scn_recalc: turns (a;b) of recalculateModifiers() between snapshots (twice); ctl:scn_give: buildings for A at the start;
#   ctl:scn_fallback=0: no hall by changeHasBuilding when the Depart mission waits for the player's turn; ctl:scn_atlas: the Atlas project + the Voyages tab;
#   ctl:scn_max turns after the start: end.
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
ST = {"t0": None, "done": 0, "bt": {}, "A": None, "B": None, "news": 0, "fired": {}, "ev": {}, "launchTurn": -1}
EARTH_LAND = ("TERRAIN_GRASSLAND", "TERRAIN_LUSH", "TERRAIN_PLAINS", "TERRAIN_BARREN", "TERRAIN_ROCKY", "TERRAIN_BADLAND",
	"TERRAIN_DESERT", "TERRAIN_SCRUB", "TERRAIN_TAIGA", "TERRAIN_TUNDRA", "TERRAIN_MARSH", "TERRAIN_MUDDY")
RECEIVER = "BUILDING_HZ_LV_LONG_WATCH_RECEIVER"


def asc(s):
	try:
		if isinstance(s, unicode):
			return s.encode("ascii", "replace")
		return str(s)
	except:
		return "?"


def note(s):
	log("R15L " + s)


def B(ty):
	if not ST["bt"]:
		for b in xrange(GC.getNumBuildingInfos()):
			ST["bt"][GC.getBuildingInfo(b).getType()] = b
	return ST["bt"].get(ty, -1)


def tname(i):
	if i < 0 or i >= GC.getNumTechInfos():
		return "NONE"
	return GC.getTechInfo(i).getType()


def wappend(name, line):
	f = open(os.path.join(outdir, name), "a")
	f.write(line + "\n")
	f.close()


def plotsFor(p, n):
	tid = {}
	for t in xrange(GC.getNumTerrainInfos()):
		tid[t] = GC.getTerrainInfo(t).getType()
	sp = GC.getPlayer(p).getStartingPlot()
	M = CyMap()
	cand = []
	for i in xrange(M.numPlots()):
		x = M.plotByIndex(i)
		if x.isWater() or x.isPeak() or x.isCity():
			continue
		if x.getOwner() != -1 and x.getOwner() != p:
			continue
		if tid.get(x.getTerrainType()) not in EARTH_LAND:
			continue
		cand.append((plotDistance(x.getX(), x.getY(), sp.getX(), sp.getY()), x.getX(), x.getY()))
	cand.sort()
	out = []
	for d, x, y in cand:
		ok = 1
		for (ax, ay) in out:
			if plotDistance(x, y, ax, ay) < 5:
				ok = 0
				break
		if ok:
			out.append((x, y))
			if len(out) >= n:
				break
	return out


def cityAt(xy):
	return CyMap().plot(xy[0], xy[1]).getPlotCity()


def calm():
	pl = GC.getPlayer(0)
	if pl.getAnarchyTurns() > 0:
		pl.changeAnarchyTurns(-pl.getAnarchyTurns())
	if pl.getRevolutionTimer() < 500:
		pl.changeRevolutionTimer(1000)
	if pl.getGold() < 1000000:
		pl.changeGold(1000000 - pl.getGold())


def ships():
	return [s for s in cfg.get("scn_ships", "LALANDE_21185").split(";") if s]


def HV():
	import HzVoyages
	return HzVoyages


def wrapPay():
	M = HV()
	if getattr(M._pay, "_bench", 0):
		return
	orig = M._pay

	def pay(pr, iPlayer, pPlayer, iTeam):
		iTech = pPlayer.getCurrentResearch()
		T = GC.getTeam(iTeam)
		due = pr.get("due", 0)
		p0 = -1
		cost = -1
		if iTech >= 0:
			p0 = T.getResearchProgress(iTech)
			cost = T.getResearchCost(iTech)
		nRec = pPlayer.getBuildingCount(B(RECEIVER))
		r = orig(pr, iPlayer, pPlayer, iTeam)
		p1 = -1
		if iTech >= 0:
			p1 = T.getResearchProgress(iTech)
		if iPlayer == 0 or iTech >= 0:
			note("PAY turn %d player %d tech %s cost %d due %d receiver %d progress %d -> %d (+%d; expected %d) returned %s" % (
				GC.getGame().getGameTurn(), iPlayer, tname(iTech), cost, due, nRec, p0, p1, p1 - p0,
				cost * due * (nRec and 150 or 100) // 100000, r))
		return r
	pay._bench = 1
	M._pay = pay


def dumpMarkers():
	lines = ["type\tculture\tresearch\tglobal_culture_pct\tglobal_research_pct\tglobal_happy\tgp_points\tgp_unit\tcost"]
	for row in HV().D.SHIPS:
		for n in range(1, 5):
			ty = HV().D.MARKER_PATTERN % (row[0], n)
			b = B(ty)
			if b < 0:
				lines.append("%s\tABSENT" % ty)
				continue
			info = GC.getBuildingInfo(b)
			u = info.getGreatPeopleUnitType()
			un = "-"
			if u >= 0:
				un = GC.getUnitInfo(u).getType()
			lines.append("%s\t%d\t%d\t%d\t%d\t%d\t%d\t%s\t%d" % (ty, info.getCommerceChange(2), info.getCommerceChange(1),
				info.getGlobalCommerceModifier(2), info.getGlobalCommerceModifier(1), info.getGlobalHappiness(),
				info.getGreatPeopleRateChange(), un, info.getProductionCost()))
	f = open(os.path.join(outdir, "markers.tsv"), "w")
	f.write("\n".join(lines) + "\n")
	f.close()
	note("MARKERS dumped %d rows" % (len(lines) - 1))


def capital():
	return GC.getPlayer(0).getCapitalCity()


def cityName(c):
	if c is None:
		return "-"
	return "%s#%d" % (asc(c.getName()), c.getID())


def markerState():
	pl = GC.getPlayer(0)
	cap = capital()
	parts = []
	bad = 0
	for key in ships():
		have = []
		for n in range(1, 5):
			b = B(HV().D.MARKER_PATTERN % (key, n))
			if b < 0:
				continue
			c, it = pl.firstCity(False)
			while c:
				if c.hasBuilding(b):
					have.append("S%d@%s" % (n, (cap is not None and c.getID() == cap.getID()) and "cap" or cityName(c)))
				c, it = pl.nextCity(it, False)
		if len(have) > 1 or [h for h in have if not h.endswith("@cap")]:
			bad += 1
		parts.append("%s[%s]" % (key, ",".join(have)))
	return bad, " ".join(parts)


def snapshot(tag):
	cap = capital()
	pl = GC.getPlayer(0)
	if cap is None:
		return "no capital"
	mk = []
	for key in ships():
		for n in range(1, 5):
			b = B(HV().D.MARKER_PATTERN % (key, n))
			if b >= 0 and cap.hasBuilding(b):
				mk.append("%s_S%d culture %d research %d" % (key, n, cap.getBuildingCommerceByBuilding(2, b), cap.getBuildingCommerceByBuilding(1, b)))
	s = "SNAP %s turn %d capital %s: commerce rates %s; player commerce %s; happy %d unhappy %d; GP rate %d; markers %s" % (tag,
		GC.getGame().getGameTurn(), cityName(cap), [cap.getCommerceRate(k) for k in xrange(4)], [pl.getCommerceRate(CommerceTypes(k)) for k in xrange(4)],
		cap.happyLevel(), cap.unhappyLevel(0), cap.getGreatPeopleRate(), mk)
	note(s)
	return s


def happy(tag):
	pl = GC.getPlayer(0)
	parts = ["player building %d extra %d" % (pl.getBuildingHappiness(), pl.getExtraHappiness())]
	c, it = pl.firstCity(False)
	while c:
		parts.append("%s happy %d unhappy %d extra %d timer %d military units %d" % (cityName(c), c.happyLevel(), c.unhappyLevel(0),
			c.getExtraHappiness(), c.getHappinessTimer(), c.getMilitaryHappinessUnits()))
		c, it = pl.nextCity(it, False)
	s = " | ".join(parts)
	note("HAPPY %s turn %d: %s" % (tag, GC.getGame().getGameTurn(), s))
	return " " + s


def stories():
	pl = GC.getPlayer(0)
	iTurn = GC.getGame().getGameTurn()
	for i in xrange(GC.getNumEventTriggerInfos()):
		ty = GC.getEventTriggerInfo(i).getType()
		if not (ty.startswith("EVENTTRIGGER_HZ_LS_") or ty.startswith("EVENTTRIGGER_HZ_LP_")):
			continue
		if pl.isTriggerFired(i) and not ST["fired"].has_key(ty):
			ST["fired"][ty] = iTurn
			note("FIRED turn %d %s" % (iTurn, ty))
	for i in xrange(GC.getNumEventInfos()):
		ty = GC.getEventInfo(i).getType()
		if not (ty.startswith("EVENT_HZ_LS_") or ty.startswith("EVENT_HZ_LP_")):
			continue
		t = pl.getEventOccuredTurn(i)
		if t >= 0 and ST["ev"].get(ty) != t:
			n = ST["ev"].has_key(ty) and 2 or 1
			ST["ev"][ty] = t
			note("EVENT turn %d (occurred turn %d) %s%s; gold %d; capital culture %d" % (iTurn, t, ty, (n > 1 and " AGAIN") or "",
				pl.getGold(), capital() and capital().getCulture(0) or -1))


def crescendo():
	T = GC.getTeam(GC.getPlayer(0).getTeam())
	out = []
	for ty in ("BUILDING_HZ_VOYAGE_FLEET_AWAY", "BUILDING_HZ_VOYAGE_LANDFALL", "BUILDING_HZ_VOYAGE_FINALE"):
		out.append("%s %d" % (ty[18:], T.getBuildingCount(B(ty))))
	return " ".join(out)


def ledgerLine():
	rows = []
	for r in HV().ledger(-1):
		rows.append("%s:o%d L%d T%d D%d st%d next %s news %s" % (r["key"], r["owner"], r["L"], r["T"], r["D"], r["stage"], r["next"], r["news"]))
	return rows


def turnLog():
	M = HV()
	G = GC.getGame()
	pl = GC.getPlayer(0)
	T = GC.getTeam(pl.getTeam())
	iTech = pl.getCurrentResearch()
	new = M.newsLog[ST["news"]:]
	ST["news"] = len(M.newsLog)
	for e in new:
		note("NEWS %s" % (e,))
		wappend("news.tsv", "\t".join([str(x) for x in e]))
	bad, ms = markerState()
	cap = capital()
	note("TURN %d capital %s pop %d timer %d; research %s %d / %d; markers bad %d %s; %s; STATS %s" % (G.getGameTurn(), cityName(cap),
		cap and cap.getPopulation() or -1, cap and cap.getHappinessTimer() or -1, tname(iTech), iTech >= 0 and T.getResearchProgress(iTech) or -1,
		iTech >= 0 and T.getResearchCost(iTech) or -1, bad, ms, crescendo(), M.STATS))
	wappend("ledger.tsv", "%d\t%s" % (G.getGameTurn(), " | ".join(ledgerLine())))
	stories()


def launch():
	pl = GC.getPlayer(0)
	A = cityAt(ST["A"])
	iMission = GC.getInfoTypeForString("MISSION_HZ_DEPART")
	iTurn = GC.getGame().getGameTurn()
	ST["launchTurn"] = iTurn
	for row in HV().D.SHIPS:
		key = row[0]
		if key not in ships():
			continue
		iUnit = GC.getInfoTypeForString(row[3])
		iHall = B(row[4])
		pop0 = A.getPopulation()
		u = pl.initUnit(iUnit, A.getX(), A.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
		how = "?"
		try:
			g = u.getGroup()
			g.pushMission(MissionTypes(iMission), -1, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, A.plot(), u)
		except:
			fail("R15L pushMission %s" % key)
		if A.hasBuilding(iHall):
			how = "DEPART MISSION"
		elif cfg.get("scn_fallback", "1") == "0":
			how = "mission queued (the player's turn is not active: CvSelectionGroup::startMission waits); no fallback"
		else:
			A.changeHasBuilding(iHall, True)
			A.changePopulation(-row[8])
			how = "MODULE PATH (hall by changeHasBuilding)"
		alive = 0
		try:
			alive = int(not u.isDead())
		except:
			alive = -1
		note("LAUNCH turn %d %s (%s): %s; population %d -> %d; hall %d; unit alive %d; happiness timer %d" % (iTurn, key, row[2], how,
			pop0, A.getPopulation(), A.hasBuilding(iHall), alive, A.getHappinessTimer()))


def moveCapital():
	pl = GC.getPlayer(0)
	A = cityAt(ST["A"])
	Bc = cityAt(ST["B"])
	iPal = B("BUILDING_PALACE")
	old = cityName(capital())
	Bc.changeHasBuilding(iPal, True)
	if A.hasBuilding(iPal):
		A.changeHasBuilding(iPal, False)
	note("MOVE capital %s -> %s (palace in A %d, in B %d)" % (old, cityName(capital()), A.hasBuilding(iPal), Bc.hasBuilding(iPal)))


def atlas():
	import HzHistory
	import HzVoyagesScreen as VS
	T = GC.getTeam(GC.getPlayer(0).getTeam())
	e = GC.getInfoTypeForString("PROJECT_HZ_LV_ATLAS")
	before = VS._atlas(0)
	T.changeProjectCount(e, 1)
	note("ATLAS project %d count %d; _atlas before %s after %s" % (e, T.getProjectCount(e), before, VS._atlas(0)))
	f = ["", "", "", "", "", ""]
	for key in ships() + ["TAU_CETI", "TRAPPIST_1"]:
		lines = VS._planetLines(key, f)
		note("ATLAS lines %s: %d %s" % (key, len(lines), [asc(l) for l in lines[1:4]]))
	t = time.clock()
	HzHistory.show()
	s = HzHistory.screen()
	s.tab = 3
	s.drawTabs()
	s.drawPage()
	note("TAB drawn in %.2f s; LAST %s" % (time.clock() - t, dict([(k, v) for k, v in VS.LAST.items() if k != "layout"])))
	for k in range(len(VS._state.get("rows", []))):
		t = time.clock()
		ok = VS.voyagesInput(s, VS.ROW_PREFIX + VS._code(k))
		note("TAB click row %d (%s): handled %s, card %s (%.2f s)" % (k, VS._state["rows"][k], ok, VS.LAST.get("card"), time.clock() - t))
	try:
		ship = None
		for x in HV().ships():
			if x["key"] == ships()[0]:
				ship = x
		r = None
		for x in HV().ledger(0):
			if x["key"] == ships()[0]:
				r = x
		txt = VS._cardText(HV(), ship, r, GC.getGame().getGameTurn(), None, f, True)
		note("CARD %s with the Atlas: %d lines: %s" % (ships()[0], len(txt.split("\n")), asc(txt)[:900]))
	except:
		fail("R15L card text")
	HzHistory.hide()


def onStart():
	t0 = time.clock()
	G = GC.getGame()
	ST["t0"] = G.getGameTurn()
	note("START turn %d speed %s (%d %%)" % (ST["t0"], GC.getGameSpeedInfo(G.getGameSpeedType()).getType(),
		GC.getGameSpeedInfo(G.getGameSpeedType()).getSpeedPercent()))
	try:
		wrapPay()
		pl = GC.getPlayer(0)
		T = GC.getTeam(pl.getTeam())
		col = int(cfg.get("scn_col", "185"))
		n = 0
		for i in xrange(GC.getNumTechInfos()):
			ti = GC.getTechInfo(i)
			if ti.isDisable() or ti.getGridX() > col or ti.getType() == "TECH_DUMMY" or T.isHasTech(i):
				continue
			T.setHasTech(i, True, 0, False, False)
			n += 1
		note("GRANT columns <= %d: %d technologies (%.1f s); now researching %s" % (col, n, time.clock() - t0, tname(pl.getCurrentResearch())))
		calm()
		xs = plotsFor(0, 2)
		for xy in xs:
			pl.initCity(xy[0], xy[1])
		ST["A"] = xs[0]
		ST["B"] = xs[1]
		A = cityAt(ST["A"])
		if capital() is None:
			A.changeHasBuilding(B("BUILDING_PALACE"), True)
		A.setPopulation(int(cfg.get("scn_pop", "300")))
		cityAt(ST["B"]).setPopulation(20)
		A.changeHasBuilding(B("BUILDING_HZ_WORLDSHIP_YARD"), True)
		for ty in cfg.get("scn_give", "").split(";"):
			if ty:
				A.changeHasBuilding(B(ty), True)
				note("GIVEN %s to A: %d" % (ty, A.hasBuilding(B(ty))))
		note("CITIES A %s %s (capital %s, pop %d, yard %d) B %s %s" % (ST["A"], cityName(A), cityName(capital()), A.getPopulation(),
			A.hasBuilding(B("BUILDING_HZ_WORLDSHIP_YARD")), ST["B"], cityName(cityAt(ST["B"]))))
		dumpMarkers()
		turnLog()
	except:
		fail("R15L start")


def onTurn(iTurn):
	if ST["t0"] is None or ST["done"]:
		return
	k = iTurn - ST["t0"]
	try:
		calm()
		if k == int(cfg.get("scn_launch", "1")):
			launch()
		if k == int(cfg.get("scn_recv", "-1")):
			cap = capital()
			cap.changeHasBuilding(B(RECEIVER), True)
			note("RECEIVER in %s: %d" % (cityName(cap), GC.getPlayer(0).getBuildingCount(B(RECEIVER))))
		if k == int(cfg.get("scn_move", "-1")):
			moveCapital()
		if str(k) in cfg.get("scn_recalc", "-1").split(";"):
			a = snapshot("before-recalc") + happy("before-recalc")
			t = time.clock()
			GC.getGame().recalculateModifiers()
			note("RECALC done in %.2f s" % (time.clock() - t))
			b = snapshot("after-recalc") + happy("after-recalc")
			note("RECALC same %s" % (a.split(":", 1)[1] == b.split(":", 1)[1]))
			GC.getGame().recalculateModifiers()
			c = snapshot("after-recalc2") + happy("after-recalc2")
			note("RECALC second = first %s" % (b.split(":", 1)[1] == c.split(":", 1)[1]))
		turnLog()
		if k % 3 == 0:
			snapshot("turn")
		if k == int(cfg.get("scn_atlas", "-1")):
			atlas()
		if k >= int(cfg.get("scn_max", "24")):
			ST["done"] = 1
			note("REPORT %s" % HV().report())
			note("FIRED all %s" % sorted(ST["fired"].items()))
			finish("R15L done")
	except:
		fail("R15L turn %d" % k)


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)
