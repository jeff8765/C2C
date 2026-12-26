# Scenario for the bench hook (Python 2.4, runs inside the game): test the City Governor (Contrib/CityGovernor.py).
# Founds K cities for the human player on land, leaves their production queues EMPTY, and logs each city's
# production every turn. The governor runs at the start of the human turn, so the SCN lines after turn 1 should
# show a building chosen by the governor, and Autolog/CityGovernor.log has the reasons.
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
K = int(cfg.get("scn_cities", "2"))
ST = {"ids": []}


def _found():
	GAME = GC.getGame()
	MAP = GC.getMap()
	iPlayer = GAME.getActivePlayer()
	pl = GC.getPlayer(iPlayer)
	spots = []
	for i in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(i)
		if p.isWater() or p.isCity() or p.isImpassable():
			continue
		ok = True
		for (x, y) in spots:
			if abs(x - p.getX()) < 10 and abs(y - p.getY()) < 10:
				ok = False
				break
		if ok:
			spots.append((p.getX(), p.getY()))
			if len(spots) >= K:
				break
	for (x, y) in spots:
		city = pl.initCity(x, y)
		ST["ids"].append(city.getID())
	log("SCN founded %d cities for player %d at %s" % (len(ST["ids"]), iPlayer, str(spots)))


def onStart():
	_found()


def onTurn(iTurn):
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	for iId in ST["ids"]:
		c = pl.getCity(iId)
		if c is None:
			log("SCN turn %d city %d gone" % (iTurn, iId))
			continue
		name = c.getName()
		prod = "(empty queue)"
		if c.isProduction():
			prod = c.getProductionName()
		log("SCN turn %d %s pop=%d production=%s automated=%s buildings=%d" % (
			iTurn, name, c.getPopulation(), prod, c.isProductionAutomated(), c.getNumBuildings()))
