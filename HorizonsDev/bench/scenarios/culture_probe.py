# Scenario for the bench hook (Python 2.4), 2026-11-20: who owns what around the cities of a player?
# Used to test the softer Realistic Culture Spread of engine rebuilt13 (engine\apply_patches13culture.py).
#   ctl:scenario=<this file>   ctl:scn_player=0
# At the start of every turn of the human player (after a save was loaded):
#   CULT t=<turn> percent=<HZ_RCS_COST_PERCENT> ring=<HZ_RCS_CITY_RING> world_owned=N player_owned=N
#   CITY t=<turn> <name> at x,y level=L culture=C pop=P ring=<NW N NE W E SW S SE, 1 = ours> near=<tiles of the player
#        that are nearer to this city than to any other of its cities, within 6 steps> land=<of those, land>
from CvPythonExtensions import *

GC = CyGlobalContext()


def _step(x0, y0, x1, y1, W, bWrapX):
	dx = abs(x0 - x1)
	if bWrapX and dx > W // 2:
		dx = W - dx
	dy = abs(y0 - y1)
	if dx > dy:
		return dx
	return dy


def onPlayerBegin(iPlayer, iTurn):
	GAME = GC.getGame()
	if iPlayer != GAME.getActivePlayer():
		return
	MAP = GC.getMap()
	W = MAP.getGridWidth()
	bWrapX = MAP.isWrapX()
	p = int(cfg.get("scn_player", "0"))
	pl = GC.getPlayer(p)
	nWorld = 0
	mine = []
	for i in xrange(MAP.numPlots()):
		plot = MAP.plotByIndex(i)
		o = plot.getOwner()
		if o >= 0:
			nWorld += 1
			if o == p:
				mine.append((plot.getX(), plot.getY(), plot.isWater()))
	log("CULT t=%d percent=%d ring=%d world_owned=%d player_owned=%d" % (
		iTurn, GC.getDefineINT("HZ_RCS_COST_PERCENT"), GC.getDefineINT("HZ_RCS_CITY_RING"), nWorld, len(mine)))
	cities = [(c.getX(), c.getY(), c) for c in pl.cities()]
	for cx, cy, city in cities:
		ring = ""
		for dy in (1, 0, -1):
			for dx in (-1, 0, 1):
				if dx == 0 and dy == 0:
					continue
				q = MAP.plot(cx + dx, cy + dy)
				if q is None:
					ring += "-"
				elif q.getOwner() == p:
					ring += "1"
				else:
					ring += "0"
		nNear = nLand = 0
		for x, y, bWater in mine:
			d = _step(x, y, cx, cy, W, bWrapX)
			if d == 0 or d > 6:
				continue
			bNearest = True
			for ox, oy, other in cities:
				if (ox, oy) != (cx, cy) and _step(x, y, ox, oy, W, bWrapX) < d:
					bNearest = False
					break
			if bNearest:
				nNear += 1
				if not bWater:
					nLand += 1
		log("CITY t=%d %s at %d,%d level=%d culture=%d pop=%d ring=%s near=%d land=%d" % (
			iTurn, city.getName().encode("ascii", "replace"), cx, cy, city.getCultureLevel(),
			city.getCulture(p), city.getPopulation(), ring, nNear, nLand))
