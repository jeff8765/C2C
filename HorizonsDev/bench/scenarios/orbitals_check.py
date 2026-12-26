# Scenario for the bench hook (Python 2.4, runs inside the game): functional test of round 3 "Orbitals".
# Builds the situations the content is for and writes what the ENGINE then reports (lines starting with OC).
#   A  a city founded the normal way in cislunar space with late techs: which buildings arrive free (NewCityFree)
#   B  a megacity: yields, happiness, health and specialists at several sizes, without and with the whole OH set;
#      the one-time population gates of the big hulls; every OH building buildable in chain order
#   C  a deep-space city can build the set too;  D  a lunar surface city cannot
#   E  disease and pollution over ten turns in a city of 300, with and without the life-support chain
#   F  tile improvements of batch OT: where they may stand, what they yield
#   G  units of batch OU: seed ships found a city with a head start, liners add population
#   H  every OE event trigger fired once at the megacity
#   W  every other new building of the round: can it be built in the megacity, on Earth, nowhere (and why not)
#   X  every special gate of the round can be met (receivers on the worlds, legacy set, terrain-gated wonders)
#   Y  what AI-run space workers do with hand-placed habitats around the megacity over the following turns
#   Z  what the AI-run orbital cities build and how they grow over the following turns
# Errors appear in the log as HOOKERROR followed by a traceback. Note: the first turn pays out several hundred thousand
# gold - nine one-time milestone events (first colonies, census at 100 / 200 / 300) fire at once in this instant empire.
from CvPythonExtensions import *
import time
GC = CyGlobalContext()

OH = ["BERNAL_SPHERE", "STANFORD_TORUS", "CYLINDER_ARCHIPELAGO", "HABITAT_CONSTELLATION", "HABITAT_BELT", "SUNWARD_HABITAT_SHELL",
	"SLAG_SHIELD_SHELL", "RADIATOR_VANE_ARRAY", "COMET_CISTERN", "WILDERNESS_CYLINDER", "ECOPOIESIS_CORE",
	"SPINDLE_WORKSHOPS", "ZERO_G_ASSEMBLY_HALLS", "SWARM_FABRICATION_COMMONS",
	"RING_COLLEGES", "FREEFALL_INSTITUTES", "SWARM_ACADEMY",
	"RING_BAZAAR", "INTER_HABITAT_EXCHANGE", "SWARM_BOURSE",
	"SUNWARD_PROMENADE", "AXIAL_PARK", "FESTIVAL_OF_A_THOUSAND_HULLS",
	"HABITAT_ASSEMBLY_HALL", "HULL_WARDEN_NETWORK", "HABITAT_LEAGUE_CHAMBER",
	"OPEN_WORKSHOPS", "VOCATION_EXCHANGE", "POSTHUMAN_GUILDS"]
LIFE = ["SLAG_SHIELD_SHELL", "RADIATOR_VANE_ARRAY", "COMET_CISTERN", "WILDERNESS_CYLINDER", "ECOPOIESIS_CORE"]
PROPS = ["PROPERTY_DISEASE", "PROPERTY_AIR_POLLUTION", "PROPERTY_WATER_POLLUTION", "PROPERTY_CRIME", "PROPERTY_EDUCATION"]
ST = {}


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


def stats(city, tag):
	nSpec = 0
	for i in xrange(GC.getNumSpecialistInfos()):
		nSpec += city.getSpecialistCount(i)
	log("OC %s | pop %d real %s | food %d eats %d | prod %d | commerce %d | gold %d research %d culture %d espionage %d | happy %d unhappy %d | health %d sick %d | plots worked %d specialists %d citizens %d free %d | buildings %d" % (
		tag, city.getPopulation(), city.getRealPopulation(), city.getYieldRate(0), city.foodConsumption(False, 0),
		city.getYieldRate(1), city.getYieldRate(2), city.getCommerceRate(0), city.getCommerceRate(1), city.getCommerceRate(2), city.getCommerceRate(3),
		city.happyLevel(), city.unhappyLevel(0), city.goodHealth(), city.badHealth(False),
		city.getWorkingPopulation(), nSpec, city.getSpecialistCount(T("SPECIALIST_CITIZEN")), city.totalFreeSpecialists(), city.getNumBuildings()))


def props(city, tag):
	p = city.getProperties()
	out = []
	for s in PROPS:
		i = T(s)
		if i >= 0:
			out.append("%s %d (%+d)" % (s.replace("PROPERTY_", "").lower(), p.getValueByProperty(i), p.getChangeByProperty(i)))
	log("OC %s | pop %d | %s" % (tag, city.getPopulation(), ", ".join(out)))


def findPlots(terrains, n, gap, taken):
	MAP = GC.getMap()
	want = [T(t) for t in terrains]
	spots = []
	for i in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(i)
		if p.getTerrainType() not in want or p.isCity() or p.getFeatureType() != -1:
			continue
		ok = True
		for (x, y) in taken + spots:
			if abs(x - p.getX()) < gap and abs(y - p.getY()) < gap:
				ok = False
				break
		if ok:
			spots.append((p.getX(), p.getY()))
			if len(spots) >= n:
				break
	return spots


def newCity(pl, iPlayer, xy, core):
	city = pl.initCity(xy[0], xy[1])
	city.setCulture(iPlayer, 20000000, True)
	if core is not None and T(core) >= 0:
		city.changeHasBuilding(T(core), True)
	return city


def canBuild(city, s):
	i = T(s)
	if i < 0:
		return "MISSING"
	if city.hasBuilding(i):
		return "has"
	# bContinue = True: the plain call is answered from the city's can-construct cache, which the engine only clears
	# at the start of a city turn and on building / resource changes - not when the population changes
	if city.canConstruct(i, True, False, False):
		return "yes"
	return "no"


def onStart():
	GAME = GC.getGame()
	MAP = GC.getMap()
	iPlayer = GAME.getActivePlayer()
	pl = GC.getPlayer(iPlayer)
	team = GC.getTeam(pl.getTeam())
	iCap = T("TECH_KARDASHEV_ASCENSION")
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		if i == iCap or GC.getTechInfo(i).isDisable():
			continue
		if not team.isHasTech(i):
			team.setHasTech(i, True, iPlayer, False, False)
			n += 1
	log("OC techs granted: %d (all enabled ones except the last)" % n)
	missing = [s for s in OH if T("BUILDING_HZ_" + s) < 0]
	log("OC OH buildings missing from the game: %s" % missing)
	taken = []
	cis = findPlots(["TERRAIN_CISLUNAR_SPACE"], 5, 9, taken)
	taken += cis
	# ---------------------------------------------------------------- A: founding and free buildings
	try:
		x, y = cis[0]
		log("OC A canFound(%d,%d) = %s" % (x, y, pl.canFound(x, y)))
		pl.found(x, y)
		c = MAP.plot(x, y).getPlotCity()
		if c is None:
			log("OC A found() made no city")
		else:
			log("OC A new cislunar city, all techs but the last: free HZ buildings = %s" % hzNames(c))
			ST["A"] = c.getID()
	except:
		fail("A")
	# ---------------------------------------------------------------- B: the megacity
	try:
		b = newCity(pl, iPlayer, cis[1], "BUILDING_SPACE_COLONY_CISLUNAR")
		ST["B"] = b.getID()
		for pop in (50, 100, 200, 340):
			b.setPopulation(pop)
			stats(b, "B core only")
		# population gates: chain present up to the hull before, city too small / large enough
		b.setPopulation(60)
		for s in ("BERNAL_SPHERE", "STANFORD_TORUS", "CYLINDER_ARCHIPELAGO"):
			log("OC B pop 60: can build %s = %s" % (s, canBuild(b, "BUILDING_HZ_" + s)))
			if T("BUILDING_HZ_" + s) >= 0:
				b.changeHasBuilding(T("BUILDING_HZ_" + s), True)
		log("OC B pop 60 (gate: more than 100): can build HABITAT_CONSTELLATION = %s" % canBuild(b, "BUILDING_HZ_HABITAT_CONSTELLATION"))
		b.setPopulation(101)
		log("OC B pop 101: can build HABITAT_CONSTELLATION = %s" % canBuild(b, "BUILDING_HZ_HABITAT_CONSTELLATION"))
		if T("BUILDING_HZ_HABITAT_CONSTELLATION") >= 0:
			b.changeHasBuilding(T("BUILDING_HZ_HABITAT_CONSTELLATION"), True)
		b.setPopulation(160)
		log("OC B pop 160 (gate: more than 160): can build HABITAT_BELT = %s" % canBuild(b, "BUILDING_HZ_HABITAT_BELT"))
		b.setPopulation(161)
		log("OC B pop 161: can build HABITAT_BELT = %s" % canBuild(b, "BUILDING_HZ_HABITAT_BELT"))
		if T("BUILDING_HZ_HABITAT_BELT") >= 0:
			b.changeHasBuilding(T("BUILDING_HZ_HABITAT_BELT"), True)
		b.setPopulation(230)
		log("OC B pop 230, no Swarm Collector: can build SUNWARD_HABITAT_SHELL = %s" % canBuild(b, "BUILDING_HZ_SUNWARD_HABITAT_SHELL"))
		for s in ("BUILDING_CISLUNAR_SOLAR_ARRAY", "BUILDING_SWARM_COLLECTOR"):
			if T(s) >= 0:
				b.changeHasBuilding(T(s), True)
		log("OC B pop 230 with Swarm Collector: can build SUNWARD_HABITAT_SHELL = %s" % canBuild(b, "BUILDING_HZ_SUNWARD_HABITAT_SHELL"))
		b.setPopulation(40)
		log("OC B shrunk to 40: Habitat Belt still active = %s" % b.isActiveBuilding(T("BUILDING_HZ_HABITAT_BELT")))
		b.setPopulation(340)
		for s in OH:
			i = T("BUILDING_HZ_" + s)
			if i < 0:
				continue
			st = canBuild(b, "BUILDING_HZ_" + s)
			if st == "no":
				log("OC B !!! cannot build %s in chain order at pop 340" % s)
			if not b.hasBuilding(i):
				b.changeHasBuilding(i, True)
		inactive = [s for s in OH if T("BUILDING_HZ_" + s) >= 0 and not b.isActiveBuilding(T("BUILDING_HZ_" + s))]
		log("OC B whole OH set added; inactive: %s" % inactive)
		for pop in (50, 100, 200, 340, 450):
			b.setPopulation(pop)
			stats(b, "B with OH set")
		b.setPopulation(340)
	except:
		fail("B")
	# ---------------------------------------------------------------- C / D: who may build the set
	try:
		deep = findPlots(["TERRAIN_INNER_SOLAR_SYSTEM"], 2, 9, taken)
		taken += deep
		c = newCity(pl, iPlayer, deep[0], "BUILDING_SPACE_COLONY_DEEP_SPACE")
		c.setPopulation(60)
		ST["C"] = c.getID()
		log("OC C deep-space city (inner system): %s" % ", ".join(["%s=%s" % (s, canBuild(c, "BUILDING_HZ_" + s)) for s in ("BERNAL_SPHERE", "SLAG_SHIELD_SHELL", "SPINDLE_WORKSHOPS", "RING_COLLEGES", "RING_BAZAAR", "SUNWARD_PROMENADE", "AXIAL_PARK", "HABITAT_ASSEMBLY_HALL", "OPEN_WORKSHOPS")]))
		luna = findPlots(["TERRAIN_LUNAR_MARE", "TERRAIN_LUNAR_REGOLITH", "TERRAIN_LUNAR_HIGHLAND"], 1, 4, taken)
		if luna:
			taken += luna
			d = newCity(pl, iPlayer, luna[0], "BUILDING_SPACE_COLONY_LUNAR_BASE")
			d.setPopulation(60)
			ST["D"] = d.getID()
			log("OC D lunar surface city (expected: no): %s" % ", ".join(["%s=%s" % (s, canBuild(d, "BUILDING_HZ_" + s)) for s in ("BERNAL_SPHERE", "SLAG_SHIELD_SHELL", "SPINDLE_WORKSHOPS", "RING_COLLEGES")]))
		else:
			log("OC D no lunar plot found")
	except:
		fail("C/D")
	# ---------------------------------------------------------------- E: twin cities for the property test
	try:
		e1 = newCity(pl, iPlayer, cis[2], "BUILDING_SPACE_COLONY_CISLUNAR")
		e2 = newCity(pl, iPlayer, cis[3], "BUILDING_SPACE_COLONY_CISLUNAR")
		for s in LIFE:
			if T("BUILDING_HZ_" + s) >= 0:
				e2.changeHasBuilding(T("BUILDING_HZ_" + s), True)
		ST["E1"] = e1.getID()
		ST["E2"] = e2.getID()
	except:
		fail("E")
	for part in (partF, partG, partW, partX, partY):
		try:
			part(pl, iPlayer, taken)
		except:
			fail(part.__name__)


def around(city, tag):
	# what stands on the tiles of the megacity's work area, by improvement type
	MAP = GC.getMap()
	cnt = {}
	for dx in xrange(-3, 4):
		for dy in xrange(-3, 4):
			p = MAP.plot(city.getX() + dx, city.getY() + dy)
			if p is None or p.isCity():
				continue
			i = p.getImprovementType()
			if i < 0:
				ty = "(empty)"
			else:
				ty = GC.getImprovementInfo(i).getType().replace("IMPROVEMENT_", "")
			cnt[ty] = cnt.get(ty, 0) + 1
	keys = cnt.keys()
	keys.sort()
	pl = GC.getPlayer(city.getOwner())
	log("OC %s | gold %d | tiles around the megacity: %s | free specialists %d" % (tag, pl.getGold(), ", ".join(["%s %d" % (k, cnt[k]) for k in keys]), city.totalFreeSpecialists()))


def partY(pl, iPlayer, taken):
	# Y: what do AI-run space workers do with hand-placed habitats? (in this run the AI plays the active player, so
	# its workers decide exactly as automated workers do). Reported again on later turns.
	b = pl.getCity(ST["B"])
	iW = T("UNIT_NANOWORKER")
	if b is None or iW < 0:
		log("OC Y no megacity or no Nanoworker in the game")
		return
	for n in xrange(3):
		pl.initUnit(iW, b.getX(), b.getY(), UnitAITypes.UNITAI_WORKER, DirectionTypes.NO_DIRECTION)
	ST["Y"] = 1
	safe = "?"
	try:
		safe = pl.isOption(int(PlayerOptionTypes.PLAYEROPTION_SAFE_AUTOMATION))
	except:
		pass
	log("OC Y three Nanoworkers placed in the megacity; player option 'leave old improvements' = %s; human = %s" % (safe, pl.isHuman()))
	around(b, "Y turn 0")


def partF(pl, iPlayer, taken):
	MAP = GC.getMap()
	iTeam = pl.getTeam()
	imps = []
	for i in xrange(GC.getNumImprovementInfos()):
		ty = GC.getImprovementInfo(i).getType()
		if ty.find("_HZ_") >= 0:
			imps.append((i, ty))
	log("OC F improvements of this round: %s" % [ty for i, ty in imps])
	terr = ["TERRAIN_CISLUNAR_SPACE", "TERRAIN_INNER_SOLAR_SYSTEM", "TERRAIN_OUTER_SOLAR_SYSTEM", "TERRAIN_TRANSNEPTUNIAN_SPACE", "TERRAIN_ORBIT", "TERRAIN_LUNAR_MARE", "TERRAIN_GRASSLAND"]
	b = pl.getCity(ST["B"])
	for i, ty in imps:
		res = []
		for t in terr:
			sp = findPlots([t], 1, 1, [])
			if not sp:
				res.append("%s=none" % t.replace("TERRAIN_", "").lower())
				continue
			p = MAP.plot(sp[0][0], sp[0][1])
			res.append("%s=%s" % (t.replace("TERRAIN_", "").lower(), p.canHaveImprovement(i, iTeam, False)))
		info = GC.getImprovementInfo(i)
		up = info.getImprovementUpgrade()
		upName = "-"
		if up >= 0:
			upName = GC.getImprovementInfo(up).getType()
		log("OC F %s valid on: %s | grows into %s" % (ty, " ".join(res), upName))
	# put each improvement on a plot beside the megacity and read the plot yield with all techs but the last
	if b is not None:
		bx, by = b.getX(), b.getY()
		k = 0
		for i, ty in imps:
			for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1), (2, 0), (-2, 0)):
				p = MAP.plot(bx + dx, by + dy)
				if p is None or p.isCity() or p.getImprovementType() != -1:
					continue
				if p.canHaveImprovement(i, iTeam, False):
					p.setImprovementType(i)
					log("OC F %s beside the megacity: plot yield %d/%d/%d, upgrade turns left %d" % (ty, p.getYield(0), p.getYield(1), p.getYield(2), p.getUpgradeTimeLeft(i, iPlayer)))
					k += 1
					break
		if k:
			stats(b, "F megacity with %d improved plots" % k)
			log("OC F megacity free specialists now %d" % b.totalFreeSpecialists())
	builds = []
	for i in xrange(GC.getNumBuildInfos()):
		ty = GC.getBuildInfo(i).getType()
		if ty.find("_HZ_") >= 0:
			builds.append(ty)
	log("OC F builds of this round: %s" % builds)
	for i in xrange(GC.getNumUnitInfos()):
		info = GC.getUnitInfo(i)
		got = []
		for k2 in xrange(info.getNumBuilds()):
			j = info.getBuild(k2)
			if j >= 0 and GC.getBuildInfo(j).getType().find("_HZ_") >= 0:
				got.append(GC.getBuildInfo(j).getType())
		if got:
			log("OC F unit %s can do %s (of %d builds in all)" % (info.getType(), got, info.getNumBuilds()))


def partG(pl, iPlayer, taken):
	MAP = GC.getMap()
	iMission = T("MISSION_PLANET_LAND")
	log("OC G mission id %d" % iMission)
	seeds = [("UNIT_HZ_HABITAT_SEEDSHIP", "TERRAIN_CISLUNAR_SPACE"), ("UNIT_HZ_COLONY_ARK", "TERRAIN_INNER_SOLAR_SYSTEM"), ("UNIT_HZ_SWARM_SEEDER", "TERRAIN_OUTER_SOLAR_SYSTEM")]
	for sUnit, sTerr in seeds:
		iUnit = T(sUnit)
		if iUnit < 0:
			log("OC G %s is not in the game" % sUnit)
			continue
		sp = findPlots([sTerr], 1, 9, taken)
		if not sp:
			log("OC G no free %s plot" % sTerr)
			continue
		taken += sp
		x, y = sp[0]
		u = pl.initUnit(iUnit, x, y, UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
		ST.setdefault("seeds", []).append((sUnit, x, y, u.getID()))
		g = u.getGroup()
		ok = g.canStartMission(iMission, -1, -1, MAP.plot(x, y), False)
		log("OC G %s on %s (%d,%d): canStartMission = %s, canFound = %s" % (sUnit, sTerr, x, y, ok, pl.canFound(x, y)))
		if ok:
			g.pushMission(MissionTypes(iMission), -1, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, MAP.plot(x, y), u)
		c = MAP.plot(x, y).getPlotCity()
		if c is None:
			log("OC G %s: no city on the plot right after the mission (it may run at the end of the turn)" % sUnit)
		else:
			log("OC G %s founded a city: pop %d, HZ buildings %s, units left on plot %d" % (sUnit, c.getPopulation(), hzNames(c), MAP.plot(x, y).getNumUnits()))
	# a seed ship must refuse a planet surface
	iUnit = T("UNIT_HZ_HABITAT_SEEDSHIP")
	luna = findPlots(["TERRAIN_LUNAR_MARE", "TERRAIN_LUNAR_REGOLITH"], 1, 4, taken)
	if iUnit >= 0 and luna:
		x, y = luna[0]
		u = pl.initUnit(iUnit, x, y, UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
		log("OC G seed ship on the lunar surface (expected False): canStartMission = %s" % u.getGroup().canStartMission(iMission, -1, -1, MAP.plot(x, y), False))
		u.kill(False, -1)
	# liners: into the megacity (allowed) and into the lunar city (not allowed)
	iMission = T("MISSION_HZ_SETTLE_PASSENGERS")
	log("OC G liner mission id %d" % iMission)
	for sUnit in ("UNIT_HZ_EMIGRANT_LINER", "UNIT_HZ_EXODUS_FLEET"):
		iUnit = T(sUnit)
		if iUnit < 0:
			log("OC G %s is not in the game" % sUnit)
			continue
		b = pl.getCity(ST["B"])
		# a liner may only come where the newcomers can be fed: at 300 the megacity has food to spare, at 340 it has none
		b.setPopulation(300)
		before = b.getPopulation()
		u = pl.initUnit(iUnit, b.getX(), b.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
		g = u.getGroup()
		ok = g.canStartMission(iMission, -1, -1, b.plot(), False)
		if ok:
			g.pushMission(MissionTypes(iMission), -1, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, b.plot(), u)
		log("OC G %s in the megacity at 300 (food %d, eats %d): canStartMission = %s, population %d -> %d, units on plot %d" % (
			sUnit, b.getYieldRate(0), b.foodConsumption(False, 0), ok, before, b.getPopulation(), b.plot().getNumUnits()))
		b.setPopulation(340)
		u3 = pl.initUnit(iUnit, b.getX(), b.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
		log("OC G %s in the megacity at 340, its food ceiling (food %d, eats %d; expected False): canStartMission = %s" % (
			sUnit, b.getYieldRate(0), b.foodConsumption(False, 0), u3.getGroup().canStartMission(iMission, -1, -1, b.plot(), False)))
		u3.kill(False, -1)
		if "D" in ST:
			d = pl.getCity(ST["D"])
			u2 = pl.initUnit(iUnit, d.getX(), d.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
			log("OC G %s in the lunar city (expected False): canStartMission = %s" % (sUnit, u2.getGroup().canStartMission(iMission, -1, -1, d.plot(), False)))
			u2.kill(False, -1)
		b.setPopulation(340)


def partW(pl, iPlayer, taken):
	b = pl.getCity(ST["B"])
	cap = pl.getCapitalCity()
	c = None
	if "C" in ST:
		c = pl.getCity(ST["C"])
	skip = {}
	for s in OH:
		skip["BUILDING_HZ_" + s] = 1
	first = T("BUILDING_HZ_BERNAL_SPHERE")
	rows = []
	for i in xrange(GC.getNumBuildingInfos()):
		info = GC.getBuildingInfo(i)
		ty = info.getType()
		if ty.find("_HZ_") < 0 or ty in skip:
			continue
		rows.append((i, ty))
	log("OC W HZ buildings in the game outside OH: %d" % len(rows))
	ST["W"] = [ty for i, ty in rows]
	for i, ty in rows:
		where = []
		if b is not None and b.canConstruct(i, False, False, False):
			where.append("megacity")
		if c is not None and c.canConstruct(i, False, False, False):
			where.append("deep-space")
		if cap is not None and cap.canConstruct(i, False, False, False):
			where.append("capital")
		if "D" in ST and pl.getCity(ST["D"]).canConstruct(i, False, False, False):
			where.append("luna")
		vis = []
		if b is not None and b.canConstruct(i, False, True, False):
			vis.append("megacity")
		if c is not None and c.canConstruct(i, False, True, False):
			vis.append("deep-space")
		if cap is not None and cap.canConstruct(i, False, True, False):
			vis.append("capital")
		ST.setdefault("Wrows", []).append((ty, where, vis))
	# only report the round-3 ones in detail: those listed in the control file
	want = cfg.get("scn_r3_types", "")
	r3 = {}
	if want:
		try:
			for line in open(want).read().split():
				r3[line.strip()] = 1
		except:
			fail("r3 type list")
	for ty, where, vis in ST.get("Wrows", []):
		if r3 and ty not in r3:
			continue
		log("OC W %s: buildable now in %s; listed (greyed or not) in %s" % (ty, where, vis))


def give(city, names):
	for s in names:
		i = T(s)
		if i >= 0 and not city.hasBuilding(i):
			city.changeHasBuilding(i, True)
		elif i < 0:
			log("OC X building %s does not exist" % s)


def partX(pl, iPlayer, taken):
	# Every special gate of the round can be met: receivers on the worlds, legacy set, terrain-gated wonders.
	MAP = GC.getMap()
	b = pl.getCity(ST["B"])
	# ---- an Earth city (flat land nobody owns)
	earth = None
	for i in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(i)
		if p.isWater() or p.isCity() or p.isPeak() or p.getOwner() != -1:
			continue
		ty = GC.getTerrainInfo(p.getTerrainType()).getType()
		if ty in ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH"):
			earth = p
			break
	if earth is None:
		log("OC X no Earth plot found")
	else:
		e = pl.initCity(earth.getX(), earth.getY())
		e.setCulture(iPlayer, 5000000, True)
		e.setPopulation(40)
		ST["EARTH"] = e.getID()
		log("OC X Earth city at (%d,%d) on %s" % (e.getX(), e.getY(), GC.getTerrainInfo(earth.getTerrainType()).getType()))
		for s in ("BUILDING_HZ_BERNAL_SPHERE", "BUILDING_HZ_SPINDLE_WORKSHOPS", "BUILDING_HZ_KALPANA_ONE"):
			log("OC X Earth city (expected no): %s = %s" % (s, canBuild(e, s)))
		log("OC X Earth city: SPACE_STUDIES_INSTITUTE = %s" % canBuild(e, "BUILDING_HZ_SPACE_STUDIES_INSTITUTE"))
		give(e, ["BUILDING_POWER_LINES", "BUILDING_COMMERCIAL_SPACEPORT"])
		log("OC X Earth city, no transmitter in the empire (expected no): RECTENNA_FARM = %s" % canBuild(e, "BUILDING_HZ_RECTENNA_FARM"))
		give(b, ["BUILDING_HZ_PHASED_ARRAY_TRANSMITTER"])
		log("OC X megacity has Beamed Power: %s" % b.hasBonus(T("BONUS_HZ_BEAMED_POWER")))
		log("OC X Earth city with one transmitter in the empire: RECTENNA_FARM = %s, BEAMED_POWER_MAINS (needs the resource, expected no) = %s" % (canBuild(e, "BUILDING_HZ_RECTENNA_FARM"), canBuild(e, "BUILDING_HZ_BEAMED_POWER_MAINS")))
		give(e, ["BUILDING_HZ_RECTENNA_FARM"])
		iR = T("BUILDING_HZ_RECTENNA_FARM")
		log("OC X Earth city has Beamed Power: %s, power: %s; BEAMED_POWER_MAINS = %s; rectenna gold with 1 transmitter = %d" % (
			e.hasBonus(T("BONUS_HZ_BEAMED_POWER")), e.isPower(), canBuild(e, "BUILDING_HZ_BEAMED_POWER_MAINS"), e.getBuildingCommerceByBuilding(0, iR)))
		for key in ("E1", "E2"):
			if key in ST:
				c = pl.getCity(ST[key])
				give(c, ["BUILDING_CISLUNAR_SOLAR_ARRAY", "BUILDING_HZ_PHASED_ARRAY_TRANSMITTER"])
		log("OC X rectenna gold with 3 transmitters in the empire = %d" % e.getBuildingCommerceByBuilding(0, iR))
		p0 = e.getYieldRate(1)
		give(e, ["BUILDING_HZ_BEAMED_POWER_MAINS"])
		log("OC X Beamed Power Mains at 40 citizens: production %d -> %d" % (p0, e.getYieldRate(1)))
		give(b, ["BUILDING_FB8_PHOTOSYNTHETIC_BAYS"])
		log("OC X megacity: PERPETUAL_HARVEST_DECKS = %s" % canBuild(b, "BUILDING_HZ_PERPETUAL_HARVEST_DECKS"))
		give(b, ["BUILDING_HZ_PERPETUAL_HARVEST_DECKS"])
		log("OC X Earth city: HARVEST_DOWNPORT = %s" % canBuild(e, "BUILDING_HZ_HARVEST_DOWNPORT"))
		give(e, ["BUILDING_HZ_HARVEST_DOWNPORT"])
		log("OC X Earth city has Orbital Harvest: %s; ORBITAL_PRODUCE_MARKET = %s" % (e.hasBonus(T("BONUS_HZ_ORBITAL_HARVEST")), canBuild(e, "BUILDING_HZ_ORBITAL_PRODUCE_MARKET")))
		log("OC X megacity, no old stations (expected no): ORBITAL_HERITAGE_TRUST = %s" % canBuild(b, "BUILDING_HZ_ORBITAL_HERITAGE_TRUST"))
		give(e, ["BUILDING_SKYLAB", "BUILDING_MIR"])
		log("OC X megacity, Skylab and Mir owned: ORBITAL_HERITAGE_TRUST = %s" % canBuild(b, "BUILDING_HZ_ORBITAL_HERITAGE_TRUST"))
	# ---- modules and the outfitting dock
	give(b, ["BUILDING_FB8_TRUSS_YARD"])
	log("OC X megacity: HABITAT_MODULE_WORKS = %s" % canBuild(b, "BUILDING_HZ_HABITAT_MODULE_WORKS"))
	give(b, ["BUILDING_HZ_HABITAT_MODULE_WORKS"])
	log("OC X megacity has Habitat Modules: %s; HULL_OUTFITTING_DOCK = %s" % (b.hasBonus(T("BONUS_HZ_HABITAT_MODULES")), canBuild(b, "BUILDING_HZ_HULL_OUTFITTING_DOCK")))
	give(b, ["BUILDING_CISLUNAR_MICROSATELLITE_CONSTELLATION"])
	log("OC X megacity: NOORDUNGS_WHEEL = %s" % canBuild(b, "BUILDING_HZ_NOORDUNGS_WHEEL"))
	# ---- Tether Commons: one archipelago was placed beside the megacity in part F
	f0 = b.totalFreeSpecialists()
	nArch = 0
	iArch = T("IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO")
	for dx in xrange(-3, 4):
		for dy in xrange(-3, 4):
			p = MAP.plot(b.getX() + dx, b.getY() + dy)
			if p is not None and iArch >= 0 and p.getImprovementType() == iArch:
				nArch += 1
	give(b, ["BUILDING_HZ_TETHER_COMMONS"])
	log("OC X Tether Commons: archipelagos near the megacity %d, free specialists %d -> %d" % (nArch, f0, b.totalFreeSpecialists()))
	# ---- lunar, martian and Titan receivers
	if "D" in ST:
		d = pl.getCity(ST["D"])
		log("OC X lunar city: LUNAR_NIGHT_RECTENNA = %s, COLONY_PROVISION_DEPOT = %s, PREFAB_DOME_QUARTER = %s" % (
			canBuild(d, "BUILDING_HZ_LUNAR_NIGHT_RECTENNA"), canBuild(d, "BUILDING_HZ_COLONY_PROVISION_DEPOT"), canBuild(d, "BUILDING_HZ_PREFAB_DOME_QUARTER")))
	for terr, core, names in ((["TERRAIN_MARTIAN_PLAINS", "TERRAIN_MARTIAN_BARREN"], "BUILDING_SPACE_COLONY_MARTIAN", ["BUILDING_HZ_DUST_STORM_RECTENNA", "BUILDING_HZ_PREFAB_DOME_QUARTER", "BUILDING_HZ_COLONY_PROVISION_DEPOT"]),
			(["TERRAIN_TITAN"], "BUILDING_SPACE_COLONY_TITAN_BASE", ["BUILDING_HZ_TITAN_RELAY_RECTENNA", "BUILDING_HZ_COLONY_PROVISION_DEPOT"])):
		sp = findPlots(terr, 1, 3, taken)
		if not sp:
			log("OC X no plot of %s" % terr)
			continue
		taken += sp
		c = newCity(pl, iPlayer, sp[0], core)
		c.setPopulation(40)
		log("OC X city on %s: %s" % (terr[0], ", ".join(["%s=%s" % (n.replace("BUILDING_HZ_", ""), canBuild(c, n)) for n in names])))
	# ---- terrain-gated wonders
	tno = findPlots(["TERRAIN_TRANSNEPTUNIAN_SPACE"], 1, 9, taken)
	if tno:
		taken += tno
		c = newCity(pl, iPlayer, tno[0], "BUILDING_SPACE_COLONY_DEEP_SPACE")
		c.setPopulation(60)
		log("OC X city in trans-Neptunian space: DYSON_TREE_GROVE = %s" % canBuild(c, "BUILDING_HZ_DYSON_TREE_GROVE"))
	else:
		log("OC X no trans-Neptunian plot")
	iAst = T("TERRAIN_ASTEROID_SURFACE")
	done = False
	for i in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(i)
		if p.getTerrainType() != iAst:
			continue
		for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, -1), (2, 2), (-2, -2)):
			q = MAP.plot(p.getX() + dx, p.getY() + dy)
			if q is None or q.isCity() or q.getTerrainType() not in (T("TERRAIN_INNER_SOLAR_SYSTEM"), T("TERRAIN_OUTER_SOLAR_SYSTEM")):
				continue
			ok = True
			for (x, y) in taken:
				if abs(x - q.getX()) < 3 and abs(y - q.getY()) < 3:
					ok = False
			if not ok:
				continue
			c = newCity(pl, iPlayer, (q.getX(), q.getY()), "BUILDING_SPACE_COLONY_DEEP_SPACE")
			taken.append((q.getX(), q.getY()))
			c.setPopulation(120)
			give(c, ["BUILDING_HZ_BERNAL_SPHERE", "BUILDING_HZ_STANFORD_TORUS", "BUILDING_HZ_CYLINDER_ARCHIPELAGO", "BUILDING_HZ_HABITAT_CONSTELLATION"])
			log("OC X city beside an asteroid surface (Ceres): CERES_MEGASATELLITE = %s, BUBBLEWORLD = %s" % (canBuild(c, "BUILDING_HZ_CERES_MEGASATELLITE"), canBuild(c, "BUILDING_HZ_BUBBLEWORLD")))
			done = True
			break
		if done:
			break
	if not done:
		log("OC X no site beside an asteroid surface found")
	if "C" in ST:
		c = pl.getCity(ST["C"])
		c.setPopulation(260)
		give(c, ["BUILDING_HZ_BERNAL_SPHERE", "BUILDING_HZ_STANFORD_TORUS", "BUILDING_HZ_CYLINDER_ARCHIPELAGO", "BUILDING_HZ_HABITAT_CONSTELLATION", "BUILDING_HZ_HABITAT_BELT"])
		y0 = (c.getYieldRate(0), c.getYieldRate(1), c.getYieldRate(2))
		log("OC X inner-system city, 260 citizens, Habitat Belt: TOPOPOLIS = %s" % canBuild(c, "BUILDING_HZ_TOPOPOLIS"))
		give(c, ["BUILDING_HZ_TOPOPOLIS"])
		log("OC X Topopolis at 260 citizens: food/production/commerce %s -> %s" % (y0, (c.getYieldRate(0), c.getYieldRate(1), c.getYieldRate(2))))


def detail(pl, city, tag):
	# specialists by type, trade routes and growth bookkeeping of one city
	spec = []
	for i in xrange(GC.getNumSpecialistInfos()):
		n = city.getSpecialistCount(i)
		if n:
			spec.append("%s %d" % (GC.getSpecialistInfo(i).getType().replace("SPECIALIST_", "").lower(), n))
	log("OC %s | specialists by type: %s" % (tag, ", ".join(spec)))
	live = 0
	for i in xrange(city.getTradeRoutes()):
		if city.getTradeCity(i) is not None:
			live += 1
	linked = "?"
	if "E1" in ST:
		other = pl.getCity(ST["E1"])
		if other is not None:
			linked = city.isConnectedTo(other)
	log("OC %s | trade routes allowed %d, in use %d, commerce from trade %d, connected to the capital %s, connected to another cislunar megacity %s" % (
		tag, city.getTradeRoutes(), live, city.getTradeYield(2), city.isConnectedToCapital(city.getOwner()), linked))
	log("OC %s | food %d eats %d, surplus %d, growth threshold %d, food kept after growth %d, food stored %d" % (
		tag, city.getYieldRate(0), city.foodConsumption(False, 0), city.foodDifference(True), city.growthThreshold(), city.getFoodKept(), city.getFood()))


def aiBuilt(pl, k):
	# Z: which Horizons buildings did the AI-run cities add by themselves since turn 1, and how did they grow?
	MAP = GC.getMap()
	watch = []
	for key in ("A", "C", "EARTH"):
		if key in ST:
			c = pl.getCity(ST[key])
			if c is not None:
				watch.append((key, c))
	for sUnit, x, y, uid in ST.get("seeds", []):
		c = MAP.plot(x, y).getPlotCity()
		if c is not None:
			watch.append((sUnit.replace("UNIT_HZ_", "").lower(), c))
	snap = ST.setdefault("snap", {})
	for key, c in watch:
		now = hzNames(c)
		if key not in snap:
			snap[key] = now
			continue
		added = [s for s in now if s not in snap[key]]
		log("OC Z turn %d | city %s: pop %d, food %d eats %d, buildings %d, producing %s; Horizons buildings added by the AI since turn 1: %s" % (
			k, key, c.getPopulation(), c.getYieldRate(0), c.foodConsumption(False, 0), c.getNumBuildings(), c.getProductionName(), added))


def onTurn(iTurn):
	GAME = GC.getGame()
	pl = GC.getPlayer(GAME.getActivePlayer())
	if "t0" not in ST:
		ST["t0"] = iTurn
	k = iTurn - ST["t0"]
	if k in (1, 8, 16, 25, 40):
		try:
			aiBuilt(pl, k)
		except:
			fail("Z turn %d" % k)
	# E: keep both twins at 300 and report their properties
	for key, tag in (("E1", "E no life support"), ("E2", "E life-support chain")):
		if key in ST:
			c = pl.getCity(ST[key])
			if c is not None:
				props(c, "%s turn %d" % (tag, k))
				c.setPopulation(300)
				c.setFood(0)
	if "B" in ST:
		b = pl.getCity(ST["B"])
		if b is not None:
			if k in (1, 5, 10):
				stats(b, "B megacity turn %d" % k)
				props(b, "B megacity turn %d" % k)
			if k in (10, 25):
				try:
					detail(pl, b, "B megacity turn %d" % k)
					if "C" in ST and pl.getCity(ST["C"]) is not None:
						detail(pl, pl.getCity(ST["C"]), "C inner-system city turn %d" % k)
				except:
					fail("detail turn %d" % k)
			if "Y" in ST and k in (1, 2, 3, 5, 8, 12, 16, 20, 24):
				try:
					around(b, "Y turn %d" % k)
				except:
					fail("Y turn %d" % k)
			# G follow-up: seed-ship cities one turn later
			if k == 1:
				MAP = GC.getMap()
				for sUnit, x, y, uid in ST.get("seeds", []):
					c = MAP.plot(x, y).getPlotCity()
					if c is None:
						log("OC G %s: still no city at (%d,%d) one turn later; units on plot %d" % (sUnit, x, y, MAP.plot(x, y).getNumUnits()))
					else:
						log("OC G %s city one turn later: pop %d, HZ buildings %s, units on plot %d" % (sUnit, c.getPopulation(), hzNames(c), MAP.plot(x, y).getNumUnits()))
						stats(c, "G %s city" % sUnit)
			# H: one event trigger per turn from turn 2 on
			trig = ST.get("trig")
			if trig is None:
				trig = []
				for i in xrange(GC.getNumEventTriggerInfos()):
					ty = GC.getEventTriggerInfo(i).getType()
					if ty.find("_HZ_") >= 0 and ty in OE_SET:
						trig.append((i, ty))
				ST["trig"] = trig
				log("OC H OE triggers in the game: %d" % len(trig))
			if k >= 2 and k - 2 < len(trig):
				i, ty = trig[k - 2]
				b.setPopulation(340)
				g0 = pl.getGold()
				h0, u0, p0 = b.happyLevel(), b.unhappyLevel(0), b.getPopulation()
				try:
					pl.trigger(i)
					log("OC H %s fired: gold %+d, happy %+d, unhappy %+d, pop %+d, disorder %s" % (ty, pl.getGold() - g0, b.happyLevel() - h0, b.unhappyLevel(0) - u0, b.getPopulation() - p0, b.isDisorder()))
				except:
					fail("H " + ty)


OE_SET = {}
for _s in ("ORBITAL_CENSUS_100", "ORBITAL_CENSUS_200", "ORBITAL_CENSUS_300", "SPIN_UP_DAY", "FIRST_RAIN", "LONG_HOT_WEEK", "DARK_VALLEY",
	"DAY_LENGTH_VOTE", "AXIS_FLYERS", "NEWCOMER_LINER", "BORN_IN_SPIN", "CISTERN_SCANDAL", "WILDERNESS_PREDATORS", "LIGHT_TERRACES",
	"NITROGEN_DEBT", "SHADOW_LINE", "FLAWLESS_FIBER", "FAR_SIDE"):
	OE_SET["EVENTTRIGGER_HZ_" + _s] = 1
