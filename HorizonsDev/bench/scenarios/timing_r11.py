# Scenario for the bench hook (Python 2.4, tabs): round 11 "Grandeur" turn timing WITH / WITHOUT round 11
# (r11-timing, 2026-11-29; content\r11\TIMING_R11.md).  Neutral on purpose: it uses no round-11 code and does no
# per-turn work, so that the same scenario runs on the game with and without round 11 and costs nothing inside the
# timed turns.  Turn wall times are the hook's own "T <turn> <seconds>" lines.
#   ctl:scn_turns=N     end the run after N turns (counted from the turn of the start / load)
#   ctl:scn_keepauto=1  a loaded save: keep player 0 on AI autoplay at the start of each of its turns (as grandeur_save)
#   ctl:scn_hold=S ctl:scn_play=1   a NEW game started with autorun=0: hold it still S seconds ("R11MEM settled" for
#                       memwatch11's memory at "settled", as grandeur_mem / recipe B1N1), then put player 0 on AI
#                       autoplay and let the game move
# Lines: "R11T START ...", "R11T STATE start|end ...", "R11T PLAYER ...", "R11T DONE".
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
TV = {"t0": None, "clock": None, "settled": 0, "playing": 0, "done": 0}


def _int(k, d):
	try:
		return int(cfg.get(k, d))
	except:
		return int(d)


def _cities(pl):
	try:
		return list(pl.cities())
	except:
		out = []
		(c, it) = pl.firstCity(False)
		while c and not c.isNone():
			out.append(c)
			(c, it) = pl.nextCity(it, False)
		return out


def state(tag):
	G = GC.getGame()
	tot = [0, 0, 0, 0, 0]	# alive, cities, units, buildings, population
	rows = []
	for i in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive():
			continue
		nB = 0
		for c in _cities(pl):
			nB += c.getNumBuildings()
		nC = pl.getNumCities()
		nU = pl.getNumUnits()
		nP = pl.getTotalPopulation()
		tot[0] += 1
		tot[1] += nC
		tot[2] += nU
		tot[3] += nB
		tot[4] += nP
		if i < GC.getMAX_PC_PLAYERS() or nC:
			try:
				nm = pl.getName().encode("ascii", "replace")
			except:
				nm = "?"
			techs = -1
			try:
				tm = GC.getTeam(pl.getTeam())
				techs = 0
				for t in xrange(GC.getNumTechInfos()):
					if tm.isHasTech(t):
						techs += 1
			except:
				techs = -1
			rows.append("R11T PLAYER %s %d %s cities %d units %d buildings %d pop %d techs %d gold %d" % (tag, i, nm, nC, nU, nB, nP, techs, pl.getGold()))
	log("R11T STATE %s turn %d players %d cities %d units %d buildings %d pop %d" % (tag, G.getGameTurn(), tot[0], tot[1], tot[2], tot[3], tot[4]))
	for r in rows:
		log(r)


def onStart():
	try:
		G = GC.getGame()
		TV["t0"] = G.getGameTurn()
		TV["clock"] = time.clock()
		log("R11T START turn %d techs %d buildings %d unit-types %d civics %d; scn_turns %d keepauto %s hold %s play %s" % (
			TV["t0"], GC.getNumTechInfos(), GC.getNumBuildingInfos(), GC.getNumUnitInfos(), GC.getNumCivicInfos(),
			_int("scn_turns", "12"), cfg.get("scn_keepauto", "0"), cfg.get("scn_hold", "-"), cfg.get("scn_play", "0")))
		state("start")
		if cfg.get("scn_play") != "1":
			TV["playing"] = 1
	except:
		fail("timing_r11 onStart")


def onUpdate():
	# only for scn_play=1: hold the new game still scn_hold seconds, then start AI autoplay of player 0
	if TV["playing"] or TV["done"] or TV["clock"] is None:
		return
	dt = time.clock() - TV["clock"]
	if dt >= float(cfg.get("scn_hold", "60")):
		TV["settled"] = 1
		TV["playing"] = 1
		log("R11MEM settled after %.0f s" % dt)
		G = GC.getGame()
		G.setAIAutoPlay(0, _int("scn_turns", "40") + 5)
		log("R11T AUTOPLAY player 0 for %d turns (turn %d)" % (_int("scn_turns", "40") + 5, G.getGameTurn()))


def onPlayerBegin(iPlayer, iTurn):
	if cfg.get("scn_keepauto") == "1" and not TV["done"] and iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if TV["done"] or TV["t0"] is None:
		return
	if iTurn - TV["t0"] >= _int("scn_turns", "12"):
		TV["done"] = 1
		try:
			state("end")
		except:
			fail("timing_r11 end state")
		log("R11T DONE %d turns (turn %d -> %d)" % (iTurn - TV["t0"], TV["t0"], iTurn))
		finish("timing_r11")
