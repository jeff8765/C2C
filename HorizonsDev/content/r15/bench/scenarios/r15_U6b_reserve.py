# Scenario for the bench hook (Python 2.4, tabs): round 15 U6 second run - the rules' mechanism with TRIAL constants and
# a harness boost (r14-bench, 2026-12-06; paper content/r15/BENCH_R15.md). Lines "R15B". Player save copy (go15 STAGE).
#   onStart: every team granted every enabled technology to column ctl:scn_col (188 = all twelve ships); the module's
#     constants set for this session: AI_LAG ctl:scn_lag, AI_GAP ctl:scn_gap (the test stage's copy, varied as the
#     brief allows); ONE AI (the first with a city) boosted: largest city 300 citizens, 3,000,000 gold, Voyage
#     Precursors in it -> it should launch up to AI_MAX_PER_TEAM ships by the rule itself and reach The Fleet Is Away
#   from the start player 0 keeps the cheapest ship in its capital queue (re-pushed at every player's turn start);
#     whether HzVoyages._humanMaking sees it is logged at every AI turn start (making.tsv)
#   when the boosted AI holds 4 ships: its first entry's launch turn moved back so that the stage-1 news comes 2 turns
#     later (Word of Landfall by the new rule for an AI team); then every other AI boosted (60 citizens, 3,000,000
#     gold) -> they launch until the reserve stops them (reserve.tsv: free stars, the human need, launches)
#   ends at ctl:scn_max turns after the second boost or ctl:scn_secs seconds.
from CvPythonExtensions import *
import os
import time
execfile(cfg.get("scn_lib", ""), globals())
ST = {"t0": None, "done": 0, "clock": None, "make": None, "one": -1, "k2": None, "shifted": 0}


def note(s):
	log("R15B " + s)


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
		if best is None or c.getPopulation() > best.getPopulation():
			best = c
	return best


def boost(i, iPop):
	p = GC.getPlayer(i)
	c = largest(p)
	if c is None:
		return None
	if c.getPopulation() < iPop:
		c.setPopulation(iPop)
	if p.getGold() < 3000000:
		p.setGold(3000000)
	return c


def makeHuman(tag):
	M = HVmod()
	pl = GC.getPlayer(0)
	cap = pl.getCapitalCity()
	if cap is None:
		return
	if ST["make"] is None:
		if not cap.hasBuilding(B("BUILDING_HZ_WORLDSHIP_YARD")):
			cap.changeHasBuilding(B("BUILDING_HZ_WORLDSHIP_YARD"), True)
		best = None
		for s in M.ships():
			if s["unit"] >= 0 and s["tech"] >= 0 and GC.getTeam(pl.getTeam()).isHasTech(s["tech"]) and \
					not GC.getGame().isUnitMaxedOut(s["unit"], 0) and (best is None or s["cost"] < best["cost"]):
				best = s
		ST["make"] = best
		note("MAKE player 0 builds %s in %s" % (best["key"], cityName(cap)))
	u = ST["make"]["unit"]
	if pl.getUnitMaking(u) <= 0 and not GC.getGame().isUnitMaxedOut(u, 0):
		cap.pushOrder(OrderTypes.ORDER_TRAIN, u, -1, False, False, False, True)
		wappend("making.tsv", "%d\t%s\tre-pushed" % (GC.getGame().getGameTurn(), tag))


def shiftOne():
	M = HVmod()
	ok, rec = M._load()
	pr = rec.get("p", {}).get(ST["one"])
	if pr is None or not pr.get("ships"):
		return
	iTurn = GC.getGame().getGameTurn()
	k = pr["ships"].keys()[0]
	e = pr["ships"][k]
	e["L"] = iTurn + 2 - e["T"] - e["D"]
	M._store(rec)
	ST["shifted"] = 1
	note("SHIFT player %d %s: L %d -> stage-1 news on turn %d" % (ST["one"], k, e["L"], M.newsTurn(e, 1)))


def onStart():
	G = GC.getGame()
	ST["t0"] = G.getGameTurn()
	ST["clock"] = time.clock()
	M = HVmod()
	D = M.D
	try:
		spyMessages()
		col = int(cfg.get("scn_col", "188"))
		teams = {}
		for i in majors():
			teams[GC.getPlayer(i).getTeam()] = 1
		n = 0
		for iT in teams.keys():
			n += grantTeam(iT, col)
		old = (D.AI_LAG, D.AI_GAP, D.AI_POP_MARGIN, D.AI_GOLD_PERCENT)
		D.AI_LAG = int(cfg.get("scn_lag", "1"))
		D.AI_GAP = int(cfg.get("scn_gap", "1"))
		note("START turn %d: granted %d to %d teams (columns <= %d); constants lag / gap / margin / gold %% %s -> %s; max %d reserve %d period %d" % (
			ST["t0"], n, len(teams), col, old, (D.AI_LAG, D.AI_GAP, D.AI_POP_MARGIN, D.AI_GOLD_PERCENT), D.AI_MAX_PER_TEAM, D.AI_RESERVE,
			D.AI_PERIOD))
		for i in majors():
			if i != 0 and GC.getPlayer(i).getTeam() != GC.getPlayer(0).getTeam() and GC.getPlayer(i).getNumCities() > 0:
				ST["one"] = i
				break
		c = boost(ST["one"], 300)
		c.changeHasBuilding(B("BUILDING_HZ_VOYAGE_PRECURSORS"), True)
		note("BOOST ONE player %d (team %d): %s pop %d, gold %d, Precursors %d" % (ST["one"], GC.getPlayer(ST["one"]).getTeam(), cityName(c),
			c.getPopulation(), GC.getPlayer(ST["one"]).getGold(), c.hasBuilding(B("BUILDING_HZ_VOYAGE_PRECURSORS"))))
		makeHuman("start")
	except:
		fail("R15B start")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 500)
		return
	if ST["t0"] is None or ST["done"] or ST["make"] is None:
		return
	try:
		M = HVmod()
		makeHuman("begin %d" % iPlayer)
		u = ST["make"]["unit"]
		wappend("making.tsv", "%d\tbegin %d\tteam 0 making %d\t_humanMaking %s\tmaxed %d" % (iTurn, iPlayer,
			GC.getTeam(GC.getPlayer(0).getTeam()).getUnitMaking(u), M._humanMaking(M._humanTeams(GC.getGame().getGameTurn()), u),
			GC.getGame().isUnitMaxedOut(u, 0)))
	except:
		fail("R15B begin %d" % iPlayer)


def onTurn(iTurn):
	if ST["t0"] is None or ST["done"]:
		return
	k = iTurn - ST["t0"]
	try:
		M = HVmod()
		rec = record()
		makeHuman("turn")
		logNew("turn")
		iTeam1 = GC.getPlayer(ST["one"]).getTeam()
		nOne = M._teamShips(rec, iTeam1)
		wappend("reserve.tsv", "%d\t%d\t%d\t%d\t%d\t%s" % (iTurn, M.freeStars(), M._humanNeedOf(M._humanTeams(iTurn)), len(M.launchLog), nOne,
			teamMarkers(iTeam1)))
		if nOne >= 4 and not ST["shifted"]:
			shiftOne()
		if ST["k2"] is None and (nOne >= 4 or k >= int(cfg.get("scn_second", "40"))):
			ST["k2"] = k
			n = 0
			for i in majors():
				if i != 0 and i != ST["one"] and GC.getPlayer(i).getTeam() != GC.getPlayer(0).getTeam():
					if boost(i, 60) is not None:
						n += 1
			note("BOOST ALL turn %d (k %d): %d other AIs to 60 citizens + 3,000,000 gold; player %d has %d ships; %s" % (iTurn, k, n, ST["one"], nOne,
				teamMarkers(iTeam1)))
		if k % 5 == 0:
			note("TURN %d k %d (%.0f s): free %d human need %d launches %d; one %d ships %s; ledger %s" % (iTurn, k, time.clock() - ST["clock"],
				M.freeStars(), M._humanNeedOf(M._humanTeams(iTurn)), len(M.launchLog), nOne, teamMarkers(iTeam1), ledgerRows()))
		if (ST["k2"] is not None and k >= ST["k2"] + int(cfg.get("scn_max", "16"))) or time.clock() - ST["clock"] > int(cfg.get("scn_secs", "1500")):
			ST["done"] = 1
			note("END turn %d k %d: launches %d %s; free %d human need %d; human ship %s maxed %d; one %s; messages %d; ledger %s; STATS %s" % (iTurn, k,
				len(M.launchLog), M.launchLog, M.freeStars(), M._humanNeedOf(M._humanTeams(iTurn)), ST["make"]["key"],
				GC.getGame().isUnitMaxedOut(ST["make"]["unit"], 0), teamMarkers(iTeam1), len(LIB["msgs"]), ledgerRows(), M.STATS))
			finish("R15B done")
	except:
		fail("R15B turn %d" % k)
