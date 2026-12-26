# s6_info.py: S6 scenario (r10-bench, 2026-11-17): logs what the new game really got - map script size, plots, speed,
# era, sea level / climate, and every game option that is ON - then lets the bench's autoplay run its turns.
# Python 2.4, tabs.
from CvPythonExtensions import *
GC = CyGlobalContext()


def onStart():
	try:
		G = CyGame()
		M = GC.getMap()
		on = []
		for i in range(GC.getNumGameOptionInfos()):
			if G.isOption(i):
				on.append("%d %s" % (i, GC.getGameOptionInfo(i).getType().replace("GAMEOPTION_", "")))
		log("S6 map %d x %d = %d plots, world %s, speed %s, era %s, sea %s, climate %s, players alive %d" % (
			M.getGridWidth(), M.getGridHeight(), M.numPlots(),
			GC.getWorldInfo(M.getWorldSize()).getType(), GC.getGameSpeedInfo(G.getGameSpeedType()).getType(),
			GC.getEraInfo(G.getStartEra()).getType(), GC.getSeaLevelInfo(M.getSeaLevel()).getType(),
			GC.getClimateInfo(M.getClimate()).getType(), G.countCivPlayersAlive()))
		log("S6 options ON (%d): %s" % (len(on), ", ".join(on)))
	except:
		fail("s6 info")
