# Scenario for the bench hook (Python 2.4, runs inside the game): the orbital city era by era.
# Techs are granted era by era. At the end of each era a NEW cislunar city is founded the normal way and measured:
#   which habitat buildings it receives free, its food ceiling with the colony core alone and with every habitat
#   building whose technology is known, and happiness / health / yields at that ceiling.
# Lines start with OE2. Everything happens at game start; one turn is enough.
from CvPythonExtensions import *
GC = CyGlobalContext()

OH = ["BERNAL_SPHERE", "STANFORD_TORUS", "CYLINDER_ARCHIPELAGO", "HABITAT_CONSTELLATION", "HABITAT_BELT", "SUNWARD_HABITAT_SHELL",
	"SLAG_SHIELD_SHELL", "RADIATOR_VANE_ARRAY", "COMET_CISTERN", "WILDERNESS_CYLINDER", "ECOPOIESIS_CORE",
	"SPINDLE_WORKSHOPS", "ZERO_G_ASSEMBLY_HALLS", "SWARM_FABRICATION_COMMONS",
	"RING_COLLEGES", "FREEFALL_INSTITUTES", "SWARM_ACADEMY",
	"RING_BAZAAR", "INTER_HABITAT_EXCHANGE", "SWARM_BOURSE",
	"SUNWARD_PROMENADE", "AXIAL_PARK", "FESTIVAL_OF_A_THOUSAND_HULLS",
	"HABITAT_ASSEMBLY_HALL", "HULL_WARDEN_NETWORK", "HABITAT_LEAGUE_CHAMBER",
	"OPEN_WORKSHOPS", "VOCATION_EXCHANGE", "POSTHUMAN_GUILDS"]


def T(s):
	return GC.getInfoTypeForString(s)


def hzNames(city):
	out = []
	for i in xrange(GC.getNumBuildingInfos()):
		if city.hasBuilding(i):
			ty = GC.getBuildingInfo(i).getType()
			if ty.find("_HZ_") >= 0:
				out.append(ty.replace("BUILDING_HZ_", ""))
	return out


def ceiling(city):
	# largest population the city can feed (food made >= food eaten)
	lo, hi = 1, 900
	while lo < hi:
		mid = (lo + hi + 1) / 2
		city.setPopulation(mid)
		if city.getYieldRate(0) >= city.foodConsumption(False, 0):
			lo = mid
		else:
			hi = mid - 1
	city.setPopulation(lo)
	return lo


def line(city, tag):
	log("OE2 %s | pop %d | food %d eats %d | production %d | gold %d research %d culture %d | happy %d unhappy %d | health %d sick %d | buildings %d" % (
		tag, city.getPopulation(), city.getYieldRate(0), city.foodConsumption(False, 0), city.getYieldRate(1),
		city.getCommerceRate(0), city.getCommerceRate(1), city.getCommerceRate(2),
		city.happyLevel(), city.unhappyLevel(0), city.goodHealth(), city.badHealth(False), city.getNumBuildings()))


def spots(n):
	MAP = GC.getMap()
	want = T("TERRAIN_CISLUNAR_SPACE")
	out = []
	for i in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(i)
		if p.getTerrainType() != want or p.isCity() or p.getFeatureType() != -1:
			continue
		ok = True
		for (x, y) in out:
			if abs(x - p.getX()) < 7 and abs(y - p.getY()) < 7:
				ok = False
				break
		if ok:
			out.append((p.getX(), p.getY()))
			if len(out) >= n:
				break
	return out


def onStart():
	GAME = GC.getGame()
	MAP = GC.getMap()
	iPlayer = GAME.getActivePlayer()
	pl = GC.getPlayer(iPlayer)
	team = GC.getTeam(pl.getTeam())
	eras = [GC.getEraInfo(e).getType() for e in xrange(GC.getNumEraInfos())]
	log("OE2 eras: %s" % eras)
	# a capital on Earth first, so that no measured city carries the palace
	for i in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(i)
		if p.isWater() or p.isCity() or p.isPeak() or p.getOwner() != -1:
			continue
		if GC.getTerrainInfo(p.getTerrainType()).getType() in ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH"):
			pl.found(p.getX(), p.getY())
			log("OE2 capital founded on Earth at (%d,%d): %s" % (p.getX(), p.getY(), MAP.plot(p.getX(), p.getY()).isCity()))
			break
	iCap = T("TECH_KARDASHEV_ASCENSION")
	sp = spots(6)
	stages = []
	nE = len(eras)
	# the last four eras that have techs, then the capstone alone
	withTech = {}
	for i in xrange(GC.getNumTechInfos()):
		info = GC.getTechInfo(i)
		if not info.isDisable():
			withTech[info.getEra()] = withTech.get(info.getEra(), 0) + 1
	used = [e for e in xrange(nE) if withTech.get(e, 0) > 0]
	log("OE2 techs per era: %s" % ", ".join(["%s %d" % (eras[e].replace("C2C_ERA_", ""), withTech[e]) for e in used]))
	last = used[-4:]
	k = 0
	for e in last:
		n = 0
		for i in xrange(GC.getNumTechInfos()):
			info = GC.getTechInfo(i)
			if info.isDisable() or i == iCap or info.getEra() > e:
				continue
			if not team.isHasTech(i):
				team.setHasTech(i, True, iPlayer, False, False)
				n += 1
		try:
			measure(pl, iPlayer, team, sp[k], "end of %s (%d techs added)" % (eras[e].replace("C2C_ERA_", ""), n))
		except:
			fail("stage %s" % eras[e])
		k += 1
	if iCap >= 0:
		team.setHasTech(iCap, True, iPlayer, False, False)
		try:
			measure(pl, iPlayer, team, sp[k], "with the last technology")
		except:
			fail("stage capstone")


def measure(pl, iPlayer, team, xy, tag):
	MAP = GC.getMap()
	x, y = xy
	pl.found(x, y)
	c = MAP.plot(x, y).getPlotCity()
	if c is None:
		log("OE2 %s | no city could be founded at (%d,%d)" % (tag, x, y))
		return
	c.setCulture(iPlayer, 20000000, True)
	free = hzNames(c)
	log("OE2 %s | new cislunar city: free Horizons buildings %s; buildings in all %d" % (tag, free, c.getNumBuildings()))
	# colony core alone: take the free habitat buildings out
	for s in OH:
		i = T("BUILDING_HZ_" + s)
		if i >= 0 and c.hasBuilding(i):
			c.changeHasBuilding(i, False)
	p0 = ceiling(c)
	line(c, "%s | core alone, at its food ceiling" % tag)
	# every habitat building whose technology is known, in chain order
	got = []
	for s in OH:
		i = T("BUILDING_HZ_" + s)
		if i < 0:
			continue
		tech = GC.getBuildingInfo(i).getPrereqAndTech()
		if tech >= 0 and not team.isHasTech(tech):
			continue
		if s == "SUNWARD_HABITAT_SHELL":
			for extra in ("BUILDING_CISLUNAR_SOLAR_ARRAY", "BUILDING_SWARM_COLLECTOR"):
				j = T(extra)
				if j >= 0 and not c.hasBuilding(j):
					c.changeHasBuilding(j, True)
		c.changeHasBuilding(i, True)
		got.append(s)
	p1 = ceiling(c)
	line(c, "%s | with the %d habitat buildings known by then, at its food ceiling" % (tag, len(got)))
	missing = [s for s in OH if s not in got]
	log("OE2 %s | food ceiling %d -> %d citizens; habitat buildings not yet known: %s" % (tag, p0, p1, missing))
	inactive = [s for s in got if not c.isActiveBuilding(T("BUILDING_HZ_" + s))]
	if inactive:
		log("OE2 %s | !!! inactive: %s" % (tag, inactive))
	# what the same city looks like half way there
	c.setPopulation(max(1, p1 / 2))
	line(c, "%s | the same city at half its ceiling" % tag)
	c.setPopulation(p1)


def onTurn(iTurn):
	pass
