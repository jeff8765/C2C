# s10_sol.py: S10 scenario (r10-bench, 2026-11-17): a new C2C_Sol game after the start-rule change - every civ's start
# plot (= its capital site): terrain, land plots among the 8 neighbours (and how many of them are ice / permafrost /
# peak), the smallest distance between two starts and which pair.  Python 2.4, tabs.
from CvPythonExtensions import *
GC = CyGlobalContext()


def tname(p):
	return GC.getTerrainInfo(p.getTerrainType()).getType().replace("TERRAIN_", "")


def onStart():
	try:
		M = GC.getMap()
		log("S10 map %d x %d, world %s, sea %s, Earth option %s" % (M.getGridWidth(), M.getGridHeight(),
			GC.getWorldInfo(M.getWorldSize()).getType(), GC.getSeaLevelInfo(M.getSeaLevel()).getType(), M.getCustomMapOption(0)))
		starts = []
		terr = {}
		for i in range(GC.getMAX_PC_PLAYERS()):
			pl = GC.getPlayer(i)
			if not pl.isAlive():
				continue
			sp = pl.getStartingPlot()
			if sp is None or sp.getX() < 0:
				log("S10 player %d: no starting plot" % i)
				continue
			land = polar = peak = 0
			for dx in (-1, 0, 1):
				for dy in (-1, 0, 1):
					if not (dx or dy):
						continue
					q = M.plot(sp.getX() + dx, sp.getY() + dy)
					if q is None or q.getX() < 0 or q.isWater():
						continue
					land += 1
					if tname(q) in ("ICE", "PERMAFROST"):
						polar += 1
					if q.isPeak():
						peak += 1
			t = tname(sp)
			terr[t] = terr.get(t, 0) + 1
			nm = pl.getCivilizationShortDescription(0)
			starts.append((sp.getX(), sp.getY(), nm))
			log("S10 start %d %s (%d,%d) %s, inner ring: land %d (ice/permafrost %d, peaks %d)" % (i, nm, sp.getX(), sp.getY(), t, land, polar, peak))
		best = None
		for a in range(len(starts)):
			for b in range(a + 1, len(starts)):
				d = plotDistance(starts[a][0], starts[a][1], starts[b][0], starts[b][1])
				if best is None or d < best[0]:
					best = (d, starts[a], starts[b])
		log("S10 starts %d; terrain: %s; smallest distance %s" % (len(starts), ", ".join(["%s %d" % (k, terr[k]) for k in terr.keys()]), best))
	except:
		fail("s10")
