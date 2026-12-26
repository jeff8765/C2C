# Scenario for the bench hook (Python 2.4, runs inside the game): how does the engine cope with very large orbital
# cities?  Founds K cities in cislunar space for the active player, gives all enabled techs, and raises their
# population step by step; turn times are in the hook's T / P lines, the city read-outs in the SCN lines.
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
K = int(cfg.get("scn_cities", "12"))
POPS = [50, 100, 150, 200, 250, 300, 350, 400, 450, 500]
ST = {"ids": [], "step": -1, "first": None}


def _stats(city, tag):
	iCit = GC.getInfoTypeForString("SPECIALIST_CITIZEN")
	nSpec = 0
	for i in xrange(GC.getNumSpecialistInfos()):
		nSpec += city.getSpecialistCount(i)
	log("SCN %s pop=%d real=%d food=%d cons=%d diff=%d prod=%d com=%d research=%d gold=%d happy=%d unhappy=%d health=%d sick=%d working=%d specialists=%d citizens=%d buildings=%d thr=%d" % (
		tag, city.getPopulation(), city.getRealPopulation(), city.getYieldRate(0), city.foodConsumption(False, 0),
		city.foodDifference(False), city.getYieldRate(1), city.getYieldRate(2), city.getCommerceRate(1), city.getCommerceRate(0),
		city.happyLevel(), city.unhappyLevel(0), city.goodHealth(), city.badHealth(False),
		city.getWorkingPopulation(), nSpec, city.getSpecialistCount(iCit), city.getNumBuildings(), city.growthThreshold()))


def onStart():
	GAME = GC.getGame()
	MAP = GC.getMap()
	iPlayer = GAME.getActivePlayer()
	pl = GC.getPlayer(iPlayer)
	team = GC.getTeam(pl.getTeam())
	iCap = GC.getInfoTypeForString("TECH_KARDASHEV_ASCENSION")
	n = 0
	t0 = time.clock()
	for i in xrange(GC.getNumTechInfos()):
		if i == iCap or GC.getTechInfo(i).isDisable():
			continue
		if not team.isHasTech(i):
			team.setHasTech(i, True, iPlayer, False, False)
			n += 1
	log("SCN techs granted: %d in %.1f s" % (n, time.clock() - t0))
	iT = GC.getInfoTypeForString("TERRAIN_CISLUNAR_SPACE")
	iCore = GC.getInfoTypeForString("BUILDING_SPACE_COLONY_CISLUNAR")
	iCyl = GC.getInfoTypeForString("BUILDING_CISLUNAR_ONEILL_CYLINDER")
	spots = []
	for i in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(i)
		if p.getTerrainType() != iT or p.isCity():
			continue
		ok = True
		for (x, y) in spots:
			if abs(x - p.getX()) < 8 and abs(y - p.getY()) < 8:
				ok = False
				break
		if ok:
			spots.append((p.getX(), p.getY()))
			if len(spots) >= K:
				break
	for (x, y) in spots:
		city = pl.initCity(x, y)
		city.setCulture(iPlayer, 20000000, True)
		if iCore >= 0:
			city.changeHasBuilding(iCore, True)
		if iCyl >= 0:
			city.changeHasBuilding(iCyl, True)
		ST["ids"].append(city.getID())
	log("SCN founded %d cislunar cities for player %d (terrain %d, core %d)" % (len(ST["ids"]), iPlayer, iT, iCore))
	if ST["ids"]:
		_stats(pl.getCity(ST["ids"][0]), "new")


def onTurn(iTurn):
	GAME = GC.getGame()
	pl = GC.getPlayer(GAME.getActivePlayer())
	if not ST["ids"]:
		return
	c0 = pl.getCity(ST["ids"][0])
	if c0 is None:
		log("SCN city 0 is gone")
		return
	_stats(c0, "turn %d before" % iTurn)
	ST["step"] += 1
	k = ST["step"] // 2			# two turns at each size
	if k >= len(POPS):
		return
	for cid in ST["ids"]:
		c = pl.getCity(cid)
		if c is None:
			continue
		c.setPopulation(POPS[k])
		c.setFood(0)
	_stats(c0, "turn %d set %d" % (iTurn, POPS[k]))
