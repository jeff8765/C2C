# Scenario for the bench hook (Python 2.4), 2026-11-19: what do the barbarian-type players' units do, turn by turn?
# Used to compare engine rebuilt11 (march memory, engine\apply_patches11march.py) with rebuilt10 "in spirit".
#   ctl:scenario=<this file>   ctl:scn_players=49,50   (default: Neanderthals and barbarians)
# At the start of every turn of the human player one line per watched player:
#   NPC t=<turn> p=<player> units=N land=N moved=N steps=<sum of step distances moved> meandist=<mean step distance to
#   the nearest city of a civ> mindist=N near3=<units within 3 plots of such a city> cities=<own cities>
from CvPythonExtensions import *

GC = CyGlobalContext()
LAST = {}


def _civCities():
	out = []
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive():
			for city in pl.cities():
				out.append((city.getX(), city.getY()))
	return out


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
	cities = _civCities()
	watch = [int(s) for s in cfg.get("scn_players", "49,50").split(",")]
	for p in watch:
		pl = GC.getPlayer(p)
		if not pl.isAlive():
			continue
		nUnits = nLand = nMoved = iSteps = iSum = nNear = 0
		iMin = 9999
		now = {}
		for unit in pl.units():
			nUnits += 1
			x = unit.getX()
			y = unit.getY()
			now[unit.getID()] = (x, y)
			if unit.getDomainType() != DomainTypes.DOMAIN_LAND:
				continue
			nLand += 1
			old = LAST.get((p, unit.getID()))
			if old is not None and old != (x, y):
				nMoved += 1
				iSteps += _step(old[0], old[1], x, y, W, bWrapX)
			best = 9999
			for cx, cy in cities:
				d = _step(x, y, cx, cy, W, bWrapX)
				if d < best:
					best = d
			iSum += best
			if best < iMin:
				iMin = best
			if best <= 3:
				nNear += 1
		for k in LAST.keys():
			if k[0] == p:
				del LAST[k]
		for iID, xy in now.items():
			LAST[(p, iID)] = xy
		fMean = 0.0
		if nLand:
			fMean = float(iSum) / nLand
		log("NPC t=%d p=%d units=%d land=%d moved=%d steps=%d meandist=%.2f mindist=%d near3=%d cities=%d" % (
			iTurn, p, nUnits, nLand, nMoved, iSteps, fMean, iMin, nNear, pl.getNumCities()))
