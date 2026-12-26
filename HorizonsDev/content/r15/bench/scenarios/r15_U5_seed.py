# Scenario for the bench hook (Python 2.4, tabs): round 15 U5 - seeding a running game (r14-bench, 2026-12-06; paper
# content/r15/BENCH_R15.md). Lines "R15U".
#   ctl:scn_mode=make (go15 NEW, ULTRAFAST, stage OFF): player 0 granted every technology to column 185, cities A (capital,
#     population 300, Worldship Yard, Voyage Precursors = the gate of The Fleet Is Away) and B; the real Depart of
#     Lalande + Alpha Centauri pushed on turn 1 and of Gliese 1061 + Barnard's Star on turn 4 (they run on the next
#     player turn); an AI player gets Generation Ships and (turn 3) the Teegarden's Star Departure Hall in its capital;
#     turn ctl:scn_savet: CyGame.saveGame(ctl:scn_save), end.
#   ctl:scn_mode=load (go15 RELOAD of that save, stage ON): the ledger, its record (t0, old), every message of HzVoyages,
#     news, markers, The Fleet Is Away / Word of Landfall per turn, ctl:scn_max turns; ctl:scn_save: saved at the end.
#   lib: ctl:scn_lib=<path of r15_lib.py>
from CvPythonExtensions import *
import os
import time
execfile(cfg.get("scn_lib", ""), globals())
ST = {"t0": None, "done": 0, "A": None, "ai": -1}
SHIPS1 = ("LALANDE_21185", "ALPHA_CENTAURI")
SHIPS2 = ("GLIESE_1061", "BARNARDS_STAR")


def note(s):
	log("R15U " + s)


def capOf(i):
	return GC.getPlayer(i).getCapitalCity()


def state(tag):
	G = GC.getGame()
	pl = GC.getPlayer(0)
	halls = [k for k in UNITS.keys() if hallOf(k) >= 0 and pl.getBuildingCount(hallOf(k)) > 0]
	halls.sort()
	s = "STATE %s turn %d year %d: P0 halls %s; team 0 %s" % (tag, G.getGameTurn(), G.getGameTurnYear(), halls, teamMarkers(pl.getTeam()))
	if ST["ai"] >= 0:
		pa = GC.getPlayer(ST["ai"])
		ah = [k for k in UNITS.keys() if hallOf(k) >= 0 and pa.getBuildingCount(hallOf(k)) > 0]
		s += "; AI %d halls %s tech %d" % (ST["ai"], ah, GC.getTeam(pa.getTeam()).isHasTech(GC.getInfoTypeForString("TECH_HZ_GENERATION_SHIPS")))
	note(s)
	rec = record()
	if rec is not None:
		note("RECORD t0 %s old %s seen %s players %s" % (rec.get("t0"), rec.get("old"), rec.get("seen"), rec.get("p", {}).keys()))
		note("LEDGER %s" % ledgerRows())
		note("MARKERS P0 %s" % markersOf(0))
		M = HVmod()
		note("STATS %s" % M.STATS)
	logNew(tag)


def pickAI():
	for i in range(1, GC.getMAX_PC_PLAYERS()):
		p = GC.getPlayer(i)
		if p.isAlive() and not p.isNPC() and not p.isMinorCiv() and p.getNumCities() > 0 and p.getTeam() != GC.getPlayer(0).getTeam():
			return i
	return -1


def onStart():
	G = GC.getGame()
	ST["t0"] = G.getGameTurn()
	mode = cfg.get("scn_mode", "make")
	note("START mode %s turn %d speed %s HzVoyages %s" % (mode, ST["t0"], GC.getGameSpeedInfo(G.getGameSpeedType()).getType(), HVmod() is not None))
	try:
		if mode == "make":
			pl = GC.getPlayer(0)
			n = grantTeam(pl.getTeam(), 185)
			xs = plotsFor(0, 2)
			for xy in xs:
				pl.initCity(xy[0], xy[1])
			A = CyMap().plot(xs[0][0], xs[0][1]).getPlotCity()
			ST["A"] = xs[0]
			if pl.getCapitalCity() is None:
				A.changeHasBuilding(B("BUILDING_PALACE"), True)
			A.setPopulation(300)
			A.changeHasBuilding(B("BUILDING_HZ_WORLDSHIP_YARD"), True)
			A.changeHasBuilding(B("BUILDING_HZ_VOYAGE_PRECURSORS"), True)
			note("MADE granted %d; A %s capital %s pop %d" % (n, cityName(A), cityName(pl.getCapitalCity()), A.getPopulation()))
		else:
			spyMessages()
		state("start")
	except:
		fail("R15U start")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if ST["t0"] is None or ST["done"]:
		return
	k = iTurn - ST["t0"]
	mode = cfg.get("scn_mode", "make")
	try:
		pl = GC.getPlayer(0)
		if pl.getAnarchyTurns() > 0:
			pl.changeAnarchyTurns(-pl.getAnarchyTurns())
		if mode == "make":
			A = CyMap().plot(ST["A"][0], ST["A"][1]).getPlotCity()
			if k == 1:
				for s in SHIPS1:
					depart(0, A, s)
			if k == 4:
				for s in SHIPS2:
					depart(0, A, s)
			if k >= 1 and ST["ai"] < 0:
				ST["ai"] = pickAI()
				if ST["ai"] >= 0:
					pa = GC.getPlayer(ST["ai"])
					GC.getTeam(pa.getTeam()).setHasTech(GC.getInfoTypeForString("TECH_HZ_GENERATION_SHIPS"), True, ST["ai"], False, False)
					note("AI %d (%s) picked; Generation Ships given" % (ST["ai"], asc(pa.getCivilizationShortDescription(0))))
			if k == 3 and ST["ai"] >= 0:
				c = capOf(ST["ai"])
				c.changeHasBuilding(hallOf("TEEGARDENS_STAR"), True)
				note("AI HALL Teegarden's Star in %s of player %d: %d" % (cityName(c), ST["ai"], c.hasBuilding(hallOf("TEEGARDENS_STAR"))))
		state("turn %d" % k)
		if mode == "make" and k >= int(cfg.get("scn_savet", "11")):
			ST["done"] = 1
			sp = cfg.get("scn_save", "")
			t = time.clock()
			G = GC.getGame()
			G.saveGame(sp)
			note("SAVED %s turn %d (%.1f s, %d bytes)" % (sp, G.getGameTurn(), time.clock() - t, os.path.getsize(sp)))
			finish("R15U done")
		elif mode == "load" and k >= int(cfg.get("scn_max", "8")):
			ST["done"] = 1
			note("MESSAGES of HzVoyages: %d" % len(LIB["msgs"]))
			sp = cfg.get("scn_save", "")
			if sp:
				t = time.clock()
				GC.getGame().saveGame(sp)
				note("SAVED %s (%.1f s, %d bytes)" % (sp, time.clock() - t, os.path.getsize(sp)))
			M = HVmod()
			note("REPORT %s" % M.report())
			finish("R15U done")
	except:
		fail("R15U turn %d" % k)
