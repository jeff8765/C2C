# Scenario for the bench hook (Python 2.4, tabs): round 15 U6 - rivals (r14-bench, 2026-12-06; paper
# content/r15/BENCH_R15.md). Lines "R15R". Runs on the player's save copy (go15 STAGE, stage on, every seat AI, player 0
# a human seat under autoplay) or a RIVALS game.
#   onStart: every team granted every enabled technology up to column ctl:scn_col (180); census of every AI (cities,
#     largest city, gold, gold per turn) against the rule (citizens + AI_POP_MARGIN, price = production needed x
#     AI_GOLD_PERCENT / 100); HzVoyages' messages logged (messages.tsv)
#   every turn: launches, news; every turn an AI's own pulse looks (AI_PERIOD): the rule's blocker per AI (rules.tsv)
#   ctl:scn_make=k: player 0's capital gets a Worldship Yard and the cheapest ship the AIs could take in its queue (kept
#     there every turn) - an AI must not take that star
#   ctl:scn_hallai=k: the TRAPPIST-1 Departure Hall put into the largest Earth city of an AI with the technology
#     (WorldBuilder way) -> its ledger entry; ctl:scn_recalc=k: recalculateModifiers() (entries and halls before / after)
#   ctl:scn_fleetai=k: one AI gets 4 ships made + consumed (initUnit + kill) and their halls + Voyage Precursors in its
#     capital -> The Fleet Is Away for that team, then the Landfall rule
#   ends at ctl:scn_secs seconds or ctl:scn_max turns.
from CvPythonExtensions import *
import os
import time
execfile(cfg.get("scn_lib", ""), globals())
ST = {"t0": None, "done": 0, "clock": None, "make": None, "hallai": -1, "fleetai": -1}


def note(s):
	log("R15R " + s)


def majors():
	out = []
	for i in range(GC.getMAX_PC_PLAYERS()):
		p = GC.getPlayer(i)
		if p.isAlive() and not p.isNPC() and not p.isMinorCiv() and p.getTeam() >= 0:
			out.append(i)
	return out


def largest(p):
	best = None
	for c in p.cities():
		if c.isDisorder() or c.isOccupation():
			continue
		if best is None or c.getPopulation() > best.getPopulation():
			best = c
	return best


def census(tag):
	M = HVmod()
	D = M.D
	lines = []
	for i in majors():
		if i == 0:
			continue
		p = GC.getPlayer(i)
		c = largest(p)
		pops = [x.getPopulation() for x in p.cities()]
		pops.sort()
		pops.reverse()
		cheap = None
		for s in M.ships():
			if s["unit"] < 0:
				continue
			pr = p.getUnitProductionNeeded(s["unit"]) * D.AI_GOLD_PERCENT // 100
			if cheap is None or s["cost"] < cheap[0]:
				cheap = (s["cost"], s["key"], s["cit"], pr)
		line = "%d\t%s\t%d\t%s\t%d\t%d\t%s\t%s" % (i, asc(p.getCivilizationShortDescription(0)), p.getNumCities(), pops[:5], p.getGold(),
			p.calculateGoldRate(), cheap and "%s cit %d need pop %d price %d" % (cheap[1], cheap[2], cheap[2] + D.AI_POP_MARGIN, cheap[3]) or "-",
			c and cityName(c) or "-")
		lines.append(line)
		wappend("census.tsv", "%s\t%d\t%s" % (tag, GC.getGame().getGameTurn(), line))
	note("CENSUS %s turn %d: %d AIs; largest cities %s; gold %s" % (tag, GC.getGame().getGameTurn(), len(lines),
		[l.split("\t")[3] for l in lines][:24], [int(l.split("\t")[4]) for l in lines][:24]))


def blocker(i):
	"""Why AI i would not launch on a pulse now (the rule of HzVoyages._rivals, read only)."""
	M = HVmod()
	D = M.D
	rec = record()
	if rec is None:
		return "no record"
	p = GC.getPlayer(i)
	iTeam = p.getTeam()
	T = GC.getTeam(iTeam)
	G = GC.getGame()
	iTurn = G.getGameTurn()
	iPct = M.speedPercent()
	pr = rec.get("p", {}).get(i)
	if pr is None:
		return "no part (no pulse yet)"
	seen = pr.get("tech", {})
	iLag = M._scaled(D.AI_LAG, iPct)
	cand = []
	lagged = []
	for s in M.ships():
		if s["unit"] < 0 or s["tech"] < 0 or G.isUnitMaxedOut(s["unit"], 0) or not T.isHasTech(s["tech"]):
			continue
		iSeen = seen.get(s["key"])
		if iSeen is None or iTurn - iSeen < iLag:
			lagged.append(s["key"])
			continue
		if M._humanMaking(M._humanTeams(iTurn), s["unit"]):
			lagged.append(s["key"] + "(human making)")
			continue
		cand.append(s)
	if not cand:
		return "lag (%d turns): %s" % (iLag, lagged[:4])
	if iTurn - pr.get("last", -100000) < M._scaled(D.AI_GAP, iPct):
		return "gap since %s" % pr.get("last")
	if M._teamShips(rec, iTeam) >= D.AI_MAX_PER_TEAM:
		return "team cap"
	if D.AI_RESERVE and M.freeStars() - 1 < M._humanNeedOf(M._humanTeams(iTurn)):
		return "reserve (free %d, human needs %d)" % (M.freeStars(), M._humanNeedOf(M._humanTeams(iTurn)))
	c = M._launchCity(p)
	if c is None:
		return "no city"
	cand.sort(lambda a, b: cmp(a["cost"], b["cost"]))
	s = cand[0]
	price = p.getUnitProductionNeeded(s["unit"]) * D.AI_GOLD_PERCENT // 100
	parts = []
	if c.getPopulation() < s["cit"] + D.AI_POP_MARGIN:
		parts.append("pop %d < %d" % (c.getPopulation(), s["cit"] + D.AI_POP_MARGIN))
	if p.getGold() < price:
		parts.append("gold %d < %d" % (p.getGold(), price))
	if parts:
		return "cheapest %s: %s" % (s["key"], ", ".join(parts))
	return "CAN launch %s" % s["key"]


def rules():
	M = HVmod()
	iTurn = GC.getGame().getGameTurn()
	for i in majors():
		if i == 0 or (iTurn + i) % M.D.AI_PERIOD != 0:
			continue
		if not GC.getTeam(GC.getPlayer(i).getTeam()).isHasTech(GC.getInfoTypeForString("TECH_HZ_GENERATION_SHIPS")):
			continue
		b = blocker(i)
		wappend("rules.tsv", "%d\t%d\t%s" % (iTurn, i, b))


def makeHuman():
	M = HVmod()
	pl = GC.getPlayer(0)
	cap = pl.getCapitalCity()
	if cap is None:
		return
	if not cap.hasBuilding(B("BUILDING_HZ_WORLDSHIP_YARD")):
		cap.changeHasBuilding(B("BUILDING_HZ_WORLDSHIP_YARD"), True)
	if ST["make"] is None:
		best = None
		for s in M.ships():
			if s["unit"] >= 0 and s["tech"] >= 0 and GC.getTeam(pl.getTeam()).isHasTech(s["tech"]) and 					not GC.getGame().isUnitMaxedOut(s["unit"], 0) and (best is None or s["cost"] < best["cost"]):
				best = s
		ST["make"] = best
		note("MAKE player 0 builds %s in %s" % (best["key"], cityName(cap)))
	u = ST["make"]["unit"]
	if pl.getUnitMaking(u) <= 0 and not GC.getGame().isUnitMaxedOut(u, 0):
		cap.pushOrder(OrderTypes.ORDER_TRAIN, u, -1, False, False, False, True)
	note("MAKE turn %d: player 0 making %s: %d; team making %d; maxed %d" % (GC.getGame().getGameTurn(), ST["make"]["key"], pl.getUnitMaking(u),
		GC.getTeam(pl.getTeam()).getUnitMaking(u), GC.getGame().isUnitMaxedOut(u, 0)))


def firstAI(skip):
	for i in majors():
		if i == 0 or i in skip:
			continue
		p = GC.getPlayer(i)
		if p.getNumCities() > 0 and GC.getTeam(p.getTeam()).isHasTech(GC.getInfoTypeForString("TECH_HZ_GENERATION_SHIPS")) and \
				p.getTeam() != GC.getPlayer(0).getTeam():
			return i
	return -1


def hallAI():
	i = firstAI([ST["fleetai"]])
	ST["hallai"] = i
	c = largest(GC.getPlayer(i))
	c.changeHasBuilding(hallOf("TRAPPIST_1"), True)
	note("HALLAI TRAPPIST-1 hall into %s of player %d (plot terrain %s): %d" % (cityName(c), i,
		GC.getTerrainInfo(c.plot().getTerrainType()).getType(), c.hasBuilding(hallOf("TRAPPIST_1"))))


def fleetAI():
	i = firstAI([ST["hallai"]])
	ST["fleetai"] = i
	p = GC.getPlayer(i)
	c = p.getCapitalCity()
	for sKey in ("ROSS_128", "TAU_CETI", "WOLF_1061", "GLIESE_1002"):
		u = p.initUnit(GC.getInfoTypeForString(UNITS[sKey]), c.getX(), c.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
		u.kill(True, -1)
		c.changeHasBuilding(hallOf(sKey), True)
	c.changeHasBuilding(B("BUILDING_HZ_VOYAGE_PRECURSORS"), True)
	note("FLEETAI player %d team %d: 4 ships made + consumed, halls + Precursors in %s; %s" % (i, p.getTeam(), cityName(c), teamMarkers(p.getTeam())))


def phaseB():
	"""Trial values (set on the module's data at run time = the test stage's copy of HzVoyagesData, for this session)."""
	M = HVmod()
	D = M.D
	old = (D.AI_LAG, D.AI_GAP, D.AI_POP_MARGIN, D.AI_GOLD_PERCENT)
	D.AI_LAG = int(cfg.get("scn_b_lag", str(D.AI_LAG)))
	D.AI_GAP = int(cfg.get("scn_b_gap", str(D.AI_GAP)))
	D.AI_POP_MARGIN = int(cfg.get("scn_b_margin", str(D.AI_POP_MARGIN)))
	D.AI_GOLD_PERCENT = int(cfg.get("scn_b_gold", str(D.AI_GOLD_PERCENT)))
	note("PHASEB turn %d: lag / gap / margin / gold %% %s -> %s" % (GC.getGame().getGameTurn(), old, (D.AI_LAG, D.AI_GAP, D.AI_POP_MARGIN,
		D.AI_GOLD_PERCENT)))
	iPop = int(cfg.get("scn_b_pop", "0"))
	iGold = int(cfg.get("scn_b_goldgive", "0"))
	if iPop or iGold:
		n = 0
		for i in majors():
			if i == 0 or GC.getPlayer(i).getTeam() == GC.getPlayer(0).getTeam():
				continue
			p = GC.getPlayer(i)
			c = largest(p)
			if c is not None and c.getPopulation() < iPop:
				c.setPopulation(iPop)
				n += 1
			if p.getGold() < iGold:
				p.setGold(iGold)
		note("PHASEB harness: largest AI cities raised to %d citizens (%d cities), AI treasuries to at least %d gold" % (iPop, n, iGold))
	census("phase B")


def onStart():
	G = GC.getGame()
	ST["t0"] = G.getGameTurn()
	ST["clock"] = time.clock()
	M = HVmod()
	note("START turn %d speed %s (%d %%); players %d; HzVoyages %s; constants lag %d gap %d max %d margin %d gold %d%% reserve %d period %d" % (
		ST["t0"], GC.getGameSpeedInfo(G.getGameSpeedType()).getType(), M.speedPercent(), len(majors()), M is not None, M.D.AI_LAG, M.D.AI_GAP,
		M.D.AI_MAX_PER_TEAM, M.D.AI_POP_MARGIN, M.D.AI_GOLD_PERCENT, M.D.AI_RESERVE, M.D.AI_PERIOD))
	try:
		spyMessages()
		census("load")
		col = int(cfg.get("scn_col", "180"))
		t = time.clock()
		teams = {}
		for i in majors():
			if i == 0 and cfg.get("scn_granthuman", "1") != "1":
				continue
			teams[GC.getPlayer(i).getTeam()] = 1
		n = 0
		for iT in teams.keys():
			n += grantTeam(iT, col)
		note("GRANT columns <= %d: %d grants to %d teams (%.1f s)" % (col, n, len(teams), time.clock() - t))
		census("granted")
	except:
		fail("R15R start")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 500)


def onTurn(iTurn):
	if ST["t0"] is None or ST["done"]:
		return
	k = iTurn - ST["t0"]
	try:
		M = HVmod()
		pl = GC.getPlayer(0)
		if k == int(cfg.get("scn_phaseb", "-1")):
			phaseB()
		if k >= int(cfg.get("scn_make", "-1")) >= 0 and ST["make"] != "done":
			makeHuman()
		if k == int(cfg.get("scn_hallai", "-1")):
			hallAI()
		if k == int(cfg.get("scn_fleetai", "-1")):
			fleetAI()
		if k == int(cfg.get("scn_recalc", "-1")):
			a = ledgerRows()
			t = time.clock()
			GC.getGame().recalculateModifiers()
			b = ledgerRows()
			note("RECALC %.1f s; ledger same %s; TRAPPIST hall still %s" % (time.clock() - t, a == b,
				ST["hallai"] >= 0 and GC.getPlayer(ST["hallai"]).getBuildingCount(hallOf("TRAPPIST_1")) or -1))
		logNew("turn")
		rules()
		wappend("reserve.tsv", "%d	%d	%d	%d" % (iTurn, M.freeStars(), M._humanNeedOf(M._humanTeams(iTurn)), len(M.launchLog)))
		if k % int(cfg.get("scn_every", "5")) == 0:
			note("TURN %d (k %d, %.0f s): ledger %s; STATS %s" % (iTurn, k, time.clock() - ST["clock"], ledgerRows(), M.STATS))
			if ST["fleetai"] >= 0:
				note("FLEETAI team %s" % teamMarkers(GC.getPlayer(ST["fleetai"]).getTeam()))
		if k % 20 == 0:
			census("turn %d" % k)
		if k >= int(cfg.get("scn_max", "400")) or time.clock() - ST["clock"] > int(cfg.get("scn_secs", "2400")):
			ST["done"] = 1
			census("end")
			note("END turn %d k %d: launches %d %s; ledger %s; messages %d; STATS %s" % (iTurn, k, len(M.launchLog), M.launchLog,
				ledgerRows(), len(LIB["msgs"]), M.STATS))
			for i in majors():
				note("END team markers player %d: %s" % (i, teamMarkers(GC.getPlayer(i).getTeam())))
			sp = cfg.get("scn_save", "")
			if sp:
				GC.getGame().saveGame(sp)
				note("SAVED %s" % sp)
			finish("R15R done")
	except:
		fail("R15R turn %d" % k)
