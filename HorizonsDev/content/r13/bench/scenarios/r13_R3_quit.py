# Scenario for the bench hook (Python 2.4): round 13 Stage R3 - ends the run right after a load (the hook's ctl:savetest
# has written its save in the load event before this runs) (r13-bench, 2026-12-05). Lines "R13R3".
from CvPythonExtensions import *
GC = CyGlobalContext()


def onStart():
	log("R13R3 loaded turn %d, players alive %d" % (GC.getGame().getGameTurn(), GC.getGame().countCivPlayersAlive()))
	if cfg.get("scn_cities"):
		for p in xrange(GC.getMAX_PC_PLAYERS()):
			pl = GC.getPlayer(p)
			if not pl.isAlive():
				continue
			c, it = pl.firstCity(False)
			while c:
				log("R13R3 CITYPOS P%d %d %d %s" % (p, c.getX(), c.getY(), c.getName().encode("ascii", "replace")))
				c, it = pl.nextCity(it, False)
	finish("R13R3 done")
