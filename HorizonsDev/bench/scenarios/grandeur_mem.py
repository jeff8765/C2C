# Scenario for the bench hook (Python 2.4, tabs), round 11 "Grandeur" bench (r11-bench, 2026-11-28).
# Memory / load baseline (BENCH_BRIEF_R11 A3, B1): the game is held still for scn_hold seconds after it has started
# or loaded (no turn is played: use autorun=0 for a new game, ctl:autoplay=0 for a loaded save), then "R11MEM
# settled" is logged - bench\r11tools\memwatch11.py takes the memory at that line - and the run ends after scn_tail
# more seconds.  Nothing in the game is changed and nothing is saved.
#   new game:   bench.py run <n> turns=3 timeout=1500 quickstart=1 autorun=0 Map=C2C_Sol WorldSize=WORLDSIZE_GIANT ... "ctl:scenario=<this>"
#   save copy:  bench.py run <n> turns=3 timeout=1500 quickstart=1 "ctl:loadfile=<copy>" ctl:autoplay=0 "ctl:scenario=<this>"
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
SV = {"t0": None, "settled": 0, "done": 0}


def onStart():
	try:
		SV["t0"] = time.clock()
		G = GC.getGame()
		M = GC.getMap()
		nU = 0
		nC = 0
		for i in xrange(GC.getMAX_PLAYERS()):
			p = GC.getPlayer(i)
			if p.isAlive():
				nU += p.getNumUnits()
				nC += p.getNumCities()
		log("R11MEM start turn %d map %dx%d plots %d cities %d units %d techs %d buildings %d units-types %d civics %d" % (
			G.getGameTurn(), M.getGridWidth(), M.getGridHeight(), M.numPlots(), nC, nU, GC.getNumTechInfos(),
			GC.getNumBuildingInfos(), GC.getNumUnitInfos(), GC.getNumCivicInfos()))
	except:
		fail("grandeur_mem onStart")


def onUpdate():
	if SV["done"] or SV["t0"] is None:
		return
	dt = time.clock() - SV["t0"]
	if not SV["settled"]:
		if dt >= float(cfg.get("scn_hold", "60")):
			SV["settled"] = 1
			log("R11MEM settled after %.0f s" % dt)
		return
	if dt >= float(cfg.get("scn_hold", "60")) + float(cfg.get("scn_tail", "8")):
		SV["done"] = 1
		log("R11MEM DONE")
		finish("memory baseline")
