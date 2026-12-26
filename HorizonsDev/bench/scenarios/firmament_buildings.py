# ROUND 9 "Firmament" (r9-bench, 2026-11-16): a copy of tapestry_buildings.py (round 7's Stage 2a sweep, reused by round
# 8) run on the TEST STAGE of round 9 with bench\scenarios\r9_lists.tsv (make_r9_lists.py).  Lines start "R9 OK" /
# "R9 FAIL" / "R9".  Round 9 adds, besides the sweep below:
#   space cities made BEFORE the sweep: the B1 cislunar / solar-system cities with BR's 14 resources put into their radius
#        before founding (the raw-vicinity cache is cleared only in the city's own turn), and BARE cities of the same
#        categories without resources, gate terrains or features in their radius (B5 for space buildings)
#   B8   a building that requires another in its city (PrereqInCityBuildings) is NOT buildable when that one is taken away
#        (the charter lines: a step without its predecessor)
#   FB   ExtraFreeBonuses: the city's count of each made resource rises by the stated number when the building stands
#   CH   charters: one cislunar city of 241 citizens takes all eight charters and every step of their lines, in order;
#        then it shrinks to 10 citizens - all 40 stay active, at once and one turn later
#   CQ   a step queued in a city of 45 is dropped when the city shrinks to 35 (control: the same queue in a city that
#        keeps 45 citizens)
#   GD   BI's goods: maker built -> the city has the good -> each user buildable without the good handed out -> built,
#        active; makers taken away -> the users switched off at the city's turn; makers back -> users on again
#   PB   partner bonuses (GlobalBuildingExtraCommerces): with the wonder standing, every copy of the partner building in
#        other cities of the player yields the stated commerce more
#   SH   UnitCombatProdModifiers: a unit of that combat costs (100 + n) / 100 times less production in the city
#   FL   static Properties (flammability): twin cities, the building in one: the difference is the stated value at
#        once, one turn and two turns later (given once, not per turn)
#   PR   PropertyManipulators constant sources (Preparedness of BM, crime, ...): twin cities, the difference after one
#        and two turns
#   BR6  BR's buildings stand in their cities; their resource is taken off the map: at the next city turn they are
#        switched off and no longer buildable
# Scenario for the bench hook (Python 2.4, runs inside the game): EVERY NEW BUILDING of round 7 "Tapestry" in a new
# game on the real install (Stage 2, step 2).  Commands and results: bench\TAPESTRY_TESTS.md.
# Every check is one line "R7 OK <test> ..." / "R7 FAIL <test> ...".  The rows come from bench\scenarios\r7_lists.tsv
# (make_r7_lists.py reads the INSTALLED XML: what the files ask for and state).
#   C1   the engine holds as many Types of the pack per kind as the installed files define
#   B1   for each BUILDING_HZ_* of the round: the test player knows every technology of the columns before the
#        building's own column plus the building's technologies (the state in which a player meets it); one city is
#        given what the XML asks for (required buildings, resources, power, population, map category, river, coast,
#        terrain, the resource in the radius) and canConstruct must say yes
#   B1e  it is built: the engine's info numbers equal the XML's, and the city's / the player's totals move by what
#        the XML states (happiness, health, yields, yield modifiers, base commerce, the plain number tags, specialist
#        slots, free specialists)
#   B1r  it is removed again: every total is back where it was
#   B2   free buildings (FreeBuilding / FreeAreaBuilding): every city where the free building is valid has it,
#        the others not; it goes when the wonder goes
#   B3   population gates (ConstructCondition population > N): not buildable with N citizens, buildable with N + 1;
#        five of them are then built and the city shrunk to one citizen: they stay and stay active a turn later
#   B4   capstones (PrereqAmountBuildings): the engine's counts on this map size against the XML and the map's
#        count modifier; one building short of a count: not buildable; at the counts: buildable
#   B5   the same preparation in a plain inland city (no river, coast, hill, dry terrain or resource in the radius),
#        or on Earth for a building of a space map category: not buildable
#   B6   obsolete technologies: a copy of the building is put into a museum city and its ObsoleteTech given for a
#        moment: the engine takes the copy away (and puts the ObsoletesToBuilding there); at the end, with every
#        technology known, every building with an ObsoleteTech is obsolete and no other
#   B7   replacements: with the replacing building in the city the building is switched off and cannot be built
#   RH1  re-homes (step 3): every row of content\r7\rehome_accepted.tsv - the game's prerequisite technology of the
#        building / unit and the reveal / trade technology of the resource equal the table
#   RH2  the engine's other numbers of every re-homed Type are written to rehome_engine.tsv (compared with the XML
#        of the mod by tapestry_offline.py rehome: nothing else of a merged entry changed)
#   RH4  the bauxite chain for a player with Aluminum Smelting and without Industrialism (open) and the other way
#        round (closed); vulcanized rubber and claytronic atoms count with their new technology only
#   RH5  Svalbard Seed Vault + the Conservation legacy, the Worldship Yard + the two worldships, the two caravans and
#        the Caravan Post: all there with the one technology, none without
# ctl keys: scn_tests (default all), scn_lists (r7_lists.tsv), scn_batches (only these batches, e.g. "TA,TB"),
# scn_only (only Types containing this text), scn_capstones=1 (only the buildings with PrereqAmountBuildings),
# scn_rehome (the re-home table)
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "firmament_lib.py"), globals())
BK = {"tests": cfg.get("scn_tests", "C1,B1,B2,B3,B4,B5,B6,B7,B8,FB,CH,CQ,GD,PB,SH,FL,PR,BR6").split(","), "rh": {}, "rhc": {}, "done": 0, "rows": [], "cities": {}, "taken": [], "tpos": 0,
	"gates": [], "museum": [], "unmeasured": {}, "latebonus": [], "stage": 0, "kept": [], "soft": 0, "nrows": 0}
EARTH = "MAPCATEGORY_EARTH"
DRY = ("TERRAIN_DESERT", "TERRAIN_DUNES", "TERRAIN_SCRUB", "TERRAIN_SALT_FLATS", "TERRAIN_BADLAND", "TERRAIN_BARREN", "TERRAIN_ROCKY", "TERRAIN_JAGGED")
# a city for a space map category: the terrains to found it on, in this order of preference
CAT_TERR = (("MAPCATEGORY_CISLUNAR", ["TERRAIN_CISLUNAR_SPACE"]), ("MAPCATEGORY_LUNAR", ["TERRAIN_LUNAR_REGOLITH", "TERRAIN_LUNAR_HIGHLAND", "TERRAIN_LUNAR_MARE"]),
	("MAPCATEGORY_MARTIAN", ["TERRAIN_MARTIAN_PLAINS", "TERRAIN_MARTIAN_BARREN", "TERRAIN_MARTIAN_DESERT", "TERRAIN_MARTIAN_ROCKY"]),
	("MAPCATEGORY_VENUSIAN", ["TERRAIN_VENUS"]), ("MAPCATEGORY_TITANIC", ["TERRAIN_TITAN"]),
	("MAPCATEGORY_SOLAR_SYSTEM", ["TERRAIN_INNER_SOLAR_SYSTEM"]), ("MAPCATEGORY_JOVIAN", ["TERRAIN_EUROPA", "TERRAIN_GANYMEDE", "TERRAIN_CALLISTO", "TERRAIN_IO"]))
CORE_CAT = (("BUILDING_SPACE_COLONY_LUNAR_BASE", "MAPCATEGORY_LUNAR"), ("BUILDING_SPACE_COLONY_MARTIAN", "MAPCATEGORY_MARTIAN"),
	("BUILDING_SPACE_COLONY_VENUS", "MAPCATEGORY_VENUSIAN"), ("BUILDING_SPACE_COLONY_TITAN_BASE", "MAPCATEGORY_TITANIC"),
	("BUILDING_SPACE_COLONY_CISLUNAR", "MAPCATEGORY_CISLUNAR"), ("BUILDING_SPACE_COLONY_DEEP_SPACE", "MAPCATEGORY_SOLAR_SYSTEM"))
# plain number tags: (tag, c = the city / p = the player, getter)
SC = (("iTradeRoutes", "c", "getExtraTradeRoutes"), ("iTradeRouteModifier", "c", "getTradeRouteModifier"),
	("iForeignTradeRouteModifier", "c", "getForeignTradeRouteModifier"), ("iMaintenanceModifier", "c", "getMaintenanceModifier"),
	("iGreatPeopleRateModifier", "c", "getGreatPeopleRateModifier"), ("iGreatPeopleRateChange", "c", "getBaseGreatPeopleRate"),
	("iDefense", "c", "getBuildingDefense"), ("iEspionageDefense", "c", "getEspionageDefenseModifier"),
	("iMilitaryProductionModifier", "c", "getMilitaryProductionModifier"), ("iWarWearinessModifier", "c", "getWarWearinessModifier"),
	("iFreeSpecialist", "c", "totalFreeSpecialists"), ("iCoastalTradeRoutes", "p", "getCoastalTradeRoutes"), ("iWorkerSpeedModifier", "p", "getWorkerSpeedModifier"),
	("iAnarchyModifier", "p", "getAnarchyModifier"), ("iGlobalWarWearinessModifier", "p", "getWarWearinessModifier"))
YN = ("food", "production", "commerce")
CN = ("gold", "research", "culture", "espionage")
KINDS = (("BuildingInfos", "getNumBuildingInfos", "getBuildingInfo"), ("UnitInfos", "getNumUnitInfos", "getUnitInfo"),
	("BonusInfos", "getNumBonusInfos", "getBonusInfo"), ("EventTriggerInfos", "getNumEventTriggerInfos", "getEventTriggerInfo"),
	("EventInfos", "getNumEventInfos", "getEventInfo"), ("CivicInfos", "getNumCivicInfos", "getCivicInfo"),
	("CivicOptionInfos", "getNumCivicOptionInfos", "getCivicOptionInfo"), ("TechInfos", "getNumTechInfos", "getTechInfo"),
	("FeatureInfos", "getNumFeatureInfos", "getFeatureInfo"), ("ImprovementInfos", "getNumImprovementInfos", "getImprovementInfo"),
	("LeaderHeadInfos", "getNumLeaderHeadInfos", "getLeaderHeadInfo"), ("CivilizationInfos", "getNumCivilizationInfos", "getCivilizationInfo"),
	("ProjectInfo", "getNumProjectInfos", "getProjectInfo"))


def want(t):
	return t in BK["tests"]


def lst(d, k):
	s = d.get(k, "")
	if not s:
		return []
	return [x for x in s.split(",") if x]


def num(d, k, default=0):
	try:
		return int(d.get(k, default))
	except:
		return default


def short(s):
	for pre in ("BUILDING_HZ_", "BUILDING_", "BONUS_HZ_", "BONUS_", "TECH_HZ_", "TECH_", "TERRAIN_", "MAPCATEGORY_", "FEATURE_", "SPECIALIST_", "UNIT_"):
		if s.startswith(pre):
			return s[len(pre):]
	return s


def readLists():
	path = cfg.get("scn_lists", os.path.join(os.path.dirname(cfg["scenario"]), "r9_lists.tsv"))
	f = open(path, "r")
	out = []
	for line in f.readlines():
		parts = line.rstrip("\r\n").split("\t")
		if len(parts) < 3:
			continue
		d = {}
		if len(parts) > 3:
			for kv in parts[3].split(";"):
				if kv.find("=") > 0:
					k, v = kv.split("=", 1)
					d[k] = v
		out.append((parts[0], parts[1], parts[2], d))
	f.close()
	BK["rows"] = out
	BK["byType"] = {}
	for r in out:
		BK["byType"][(r[0], r[1])] = r
	BK["counts"] = {}
	for r in out:
		if r[0] == "C":
			BK["counts"][r[1]] = num(r[3], "n")
	tc = {}
	for r in out:
		if r[0] == "M":
			tc[r[1]] = lst(r[3], "cats")
	BK["tcats"] = tc
	return len(out)


def rows(kind):
	bs = [b for b in cfg.get("scn_batches", "").split(",") if b]
	only = cfg.get("scn_only", "")
	out = []
	for r in BK["rows"]:
		if r[0] != kind:
			continue
		if bs and r[2] not in bs:
			continue
		if only and r[1].find(only) < 0:
			continue
		if kind == "B" and cfg.get("scn_capstones") == "1" and not r[3].get("amount"):
			continue
		out.append(r)
	return out


def rowOf(kind, ty):
	return BK["byType"].get((kind, ty))


def plotCats(p):
	"""map categories of a plot's terrain (M rows of the lists file - no Python API reads them)"""
	t = p.getTerrainType()
	if t < 0:
		return []
	return BK["tcats"].get(GC.getTerrainInfo(t).getType(), [])


def cname(c):
	return asc(c.getName())


# ------------------------------------------------------------------------------------------------------------ C1
def c1():
	parts = []
	wrong = []
	for kind, fn, fi in KINDS:
		n = getattr(GC, fn)()
		get = getattr(GC, fi)
		nh = 0
		for k in xrange(n):
			if get(k).getType().find("_HZ_") >= 0:
				nh += 1
		w = BK["counts"].get(kind, -1)
		parts.append("%s %d of %d" % (kind.replace("Infos", "").replace("Info", ""), nh, n))
		if w != nh:
			wrong.append("%s: the files define %d, the engine holds %d" % (kind, w, nh))
	check("C1", not wrong, "Types of the pack in the engine = Types the installed Horizons files define, per kind (pack / all): %s %s" % (", ".join(parts), wrong))
	miss = []
	nR = 0
	for r in BK["rows"]:
		if r[0] in ("B", "T", "R"):
			nR += 1
			if T(r[1]) < 0:
				miss.append(r[1])
	check("C1", not miss, "every round-7 building, story trigger and map resource of the lists (%d Types) is known to the engine %s" % (nR, miss[:8]))


# -------------------------------------------------------------------------------------------------- technologies
def techOrder():
	iCap = T("TECH_KARDASHEV_ASCENSION")
	o = []
	for i in xrange(GC.getNumTechInfos()):
		info = GC.getTechInfo(i)
		if i != iCap and not info.isDisable():
			o.append((info.getGridX(), i))
	o.sort()
	BK["tord"] = o


def grantBelow(x):
	"""every enabled technology of the columns before x (the victory technology never)"""
	team = GC.getTeam(GC.getPlayer(BK["p0"]).getTeam())
	o = BK["tord"]
	n = 0
	while BK["tpos"] < len(o) and o[BK["tpos"]][0] < x:
		i = o[BK["tpos"]][1]
		if not team.isHasTech(i):
			team.setHasTech(i, True, BK["p0"], False, False)
			n += 1
		BK["tpos"] += 1
	return n


def techX(name):
	i = T(name)
	if i < 0:
		return -1
	return GC.getTechInfo(i).getGridX()


def rowTechs(d):
	return [t for t in [d.get("tech", "")] + lst(d, "techs") if t]


def rowX(d):
	xs = [techX(t) for t in rowTechs(d)]
	if not xs:
		return 0
	return max(xs)


# -------------------------------------------------------------------------------------------------------- cities
def fatCross(x, y):
	"""the 20 plots round (x, y) of the two inner rings, nearest first"""
	MAP = GC.getMap()
	out = []
	for ring in (1, 2):
		for dx in xrange(-ring, ring + 1):
			for dy in xrange(-ring, ring + 1):
				if max(abs(dx), abs(dy)) != ring or (abs(dx) == 2 and abs(dy) == 2):
					continue
				q = MAP.plot(x + dx, y + dy)
				if onMap(q):
					out.append(q)
	return out


def onMap(q):
	return q is not None and q.getX() >= 0


def isEarthLand(p):
	return not p.isWater() and not p.isPeak() and not p.isImpassable() and EARTH in plotCats(p)


def far(xy, gap):
	for a in BK["taken"]:
		if dist(a, xy) < gap:
			return False
	return True


def pickHome():
	"""an unowned flat Earth plot on a real coast with room: (plot, land plots, water plots of its two inner rings)"""
	MAP = GC.getMap()
	best = None
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if not isEarthLand(p) or p.isHills() or p.isCity() or p.getOwner() != -1:
			continue
		if not far((p.getX(), p.getY()), 5):
			continue
		sea = False
		for q in fatCross(p.getX(), p.getY())[:8]:
			if q.isWater() and not q.isLake() and q.area().getNumTiles() >= 20:
				sea = True
		if not sea:
			continue
		land = []
		water = []
		for q in fatCross(p.getX(), p.getY()):
			if q.isCity() or q.getOwner() != -1:
				continue
			if q.isWater():
				water.append(q)
			elif isEarthLand(q):
				land.append(q)
		if len(land) >= 14 and len(water) >= 3:
			return p, land, water
		if best is None or len(land) + min(len(water), 3) * 4 > best[3]:
			best = (p, land, water, len(land) + min(len(water), 3) * 4)
	if best is not None:
		return best[0], best[1], best[2]
	return None, [], []


def claim(c, iP):
	for q in fatCross(c.getX(), c.getY()):
		if q.getOwner() != iP and not q.isCity():
			q.setOwner(iP)


def makeHome():
	pl = GC.getPlayer(BK["p0"])
	iP = BK["p0"]
	p, land, water = pickHome()
	if p is None:
		bad("setup", "no coastal Earth plot for the home city")
		return
	x, y = p.getX(), p.getY()
	# river on the city plot (bRiver, bFreshWater)
	p.setNOfRiver(True, CardinalDirectionTypes.CARDINALDIRECTION_EAST)
	if not p.isRiver():
		p.setWOfRiver(True, CardinalDirectionTypes.CARDINALDIRECTION_SOUTH)
	# a hill and a dry plot in the radius (PrereqOrTerrain TERRAIN_HILL / desert, dunes, scrub ...)
	notes = []
	if len(land) > 0:
		land[0].setPlotType(PlotTypes.PLOT_HILLS, True, True)
		notes.append("hill at (%d,%d)" % (land[0].getX(), land[0].getY()))
	if len(land) > 1:
		land[1].setTerrainType(T("TERRAIN_DESERT"), True, True)
		notes.append("desert at (%d,%d)" % (land[1].getX(), land[1].getY()))
	# every resource a building wants "in the radius" (RawVicinityBonus), BEFORE the city exists: the city answers
	# hasRawVicinityBonus from a cache that only its own turn clears
	raws = []
	for r in BK["rows"]:
		if r[0] == "B":
			for b in lst(r[3], "raw"):
				if b not in raws:
					raws.append(b)
	li = 0
	wi = 0
	placed = []
	nowhere = []
	for b in raws:
		rr = rowOf("R", b)
		sea = rr is not None and rr[3].get("sea") == "1"
		if sea:
			if wi < len(water):
				water[wi].setBonusType(T(b))
				placed.append("%s (sea)" % short(b))
				wi += 1
			else:
				nowhere.append(short(b))
		else:
			if li < len(land):
				land[li].setFeatureType(-1, 0)
				land[li].setBonusType(T(b))
				placed.append(short(b))
				li += 1
			else:
				nowhere.append(short(b))
	c = newCity(pl, iP, x, y, 30, True)
	c.setCulture(iP, 2000000, True)
	claim(c, iP)
	if not c.isPower():
		c.changePowerCount(1)
	BK["home"] = c.getID()
	BK["taken"].append((x, y))
	note("setup", "home city %s at (%d,%d) on %s, area %d (%d tiles): population %d, culture level %d, coastal %s, river %s, fresh water %s, power %s; "
		"%s; %d land and %d water plots in the two inner rings; resources put into the radius: %s; no plot for: %s" % (cname(c), x, y,
		short(GC.getTerrainInfo(p.getTerrainType()).getType()), p.getArea(), p.area().getNumTiles(), c.getPopulation(), c.getCultureLevel(),
		c.isCoastal(10), p.isRiver(), p.isFreshWater(), c.isPower(), ", ".join(notes), len(land), len(water), ", ".join(placed), nowhere or "-"))
	check("setup", c.isCoastal(10) and p.isRiver() and p.isFreshWater() and c.isPower() and not nowhere, "the home city is coastal, on a river, "
		"with fresh water and power, and every 'in the radius' resource has a plot")


def pickPlain(iArea):
	"""an unowned flat Earth plot with no water next to it, no river, no fresh water - in the home city's area if any"""
	MAP = GC.getMap()
	for sameArea in (True, False):
		for k in xrange(MAP.numPlots()):
			p = MAP.plotByIndex(k)
			if not isEarthLand(p) or p.isHills() or p.isCity() or p.getOwner() != -1 or p.isRiver() or p.isFreshWater():
				continue
			if sameArea and p.getArea() != iArea:
				continue
			if not far((p.getX(), p.getY()), 6):
				continue
			dry = True
			for q in fatCross(p.getX(), p.getY())[:8]:
				if q.isWater() or q.isCity() or q.getOwner() != -1:
					dry = False
			if dry:
				return p
	return None


def makePlain():
	"""the plain city: Earth, inland, no river, and nothing special in three plots round it"""
	pl = GC.getPlayer(BK["p0"])
	iP = BK["p0"]
	MAP = GC.getMap()
	home = pl.getCity(BK["home"])
	p = pickPlain(home.plot().getArea())
	if p is None:
		bad("setup", "no inland Earth plot for the plain city")
		return
	x, y = p.getX(), p.getY()
	nFlat = 0
	nTerr = 0
	nBon = 0
	iGrass = T("TERRAIN_GRASSLAND")
	for dx in xrange(-3, 4):
		for dy in xrange(-3, 4):
			q = MAP.plot(x + dx, y + dy)
			if not onMap(q):
				continue
			if q.getBonusType(-1) >= 0:
				q.setBonusType(-1)
				nBon += 1
			if q.isWater():
				continue
			if q.isHills() or q.isPeak():
				q.setPlotType(PlotTypes.PLOT_LAND, True, True)
				nFlat += 1
			if GC.getTerrainInfo(q.getTerrainType()).getType() in DRY:
				q.setTerrainType(iGrass, True, True)
				nTerr += 1
	c = newCity(pl, iP, x, y, 30, False)
	c.setCulture(iP, 2000000, True)
	claim(c, iP)
	BK["plain"] = c.getID()
	BK["taken"].append((x, y))
	note("setup", "plain city %s at (%d,%d) on %s, area %d (the home city's area: %s): coastal %s, river %s, fresh water %s, power %s; in three plots "
		"round it %d hills / peaks flattened, %d dry plots turned to grassland, %d resources removed" % (cname(c), x, y,
		short(GC.getTerrainInfo(p.getTerrainType()).getType()), p.getArea(), p.getArea() == home.plot().getArea(), c.isCoastal(1), p.isRiver(),
		p.isFreshWater(), c.isPower(), nFlat, nTerr, nBon))


def makeMuseum():
	"""a third Earth city: holds the copies for the obsolete test, counts for the capstones, and stands in the home
	city's area for the free area building"""
	pl = GC.getPlayer(BK["p0"])
	iP = BK["p0"]
	MAP = GC.getMap()
	home = pl.getCity(BK["home"])
	found = None
	for sameArea in (True, False):
		for k in xrange(MAP.numPlots()):
			p = MAP.plotByIndex(k)
			if not isEarthLand(p) or p.isCity() or p.getOwner() != -1:
				continue
			if sameArea and p.getArea() != home.plot().getArea():
				continue
			if far((p.getX(), p.getY()), 4):
				found = p
				break
		if found is not None:
			break
	if found is None:
		bad("setup", "no Earth plot for the museum city")
		return
	c = newCity(pl, iP, found.getX(), found.getY(), 6, False)
	c.setCulture(iP, 2000000, True)
	BK["museum_city"] = c.getID()
	BK["taken"].append((found.getX(), found.getY()))
	note("setup", "museum city %s at (%d,%d), area %d (the home city's area: %s)" % (cname(c), found.getX(), found.getY(), found.getArea(),
		found.getArea() == home.plot().getArea()))


def spaceCity(key, terrains, iP=-1):
	"""a city of the test player (or of player iP) on one of these terrains (one per key, cached); None if the map has
	no such plot"""
	if iP < 0:
		iP = BK["p0"]
	else:
		key = "%d:%s" % (iP, key)
	if BK["cities"].has_key(key):
		cid = BK["cities"][key]
		if cid is None:
			return None
		return GC.getPlayer(iP).getCity(cid)
	MAP = GC.getMap()
	pl = GC.getPlayer(iP)
	want_ = [T(t) for t in terrains]
	res = None
	for ti in want_:
		if ti < 0:
			continue
		for k in xrange(MAP.numPlots()):
			p = MAP.plotByIndex(k)
			if p.getTerrainType() != ti or p.isCity() or p.isWater() or p.isPeak() or p.isImpassable() or p.getFeatureType() != -1 or p.getOwner() != -1:
				continue
			if not far((p.getX(), p.getY()), 3):
				continue
			c = newCity(pl, iP, p.getX(), p.getY(), 30, iP != BK["p0"])
			c.setCulture(iP, 2000000, True)
			claim(c, iP)
			BK["taken"].append((p.getX(), p.getY()))
			res = c
			note("setup", "city %s for %s at (%d,%d) on %s (categories %s)" % (cname(c), key, p.getX(), p.getY(), short(GC.getTerrainInfo(ti).getType()),
				",".join([short(s) for s in plotCats(p)])))
			break
		if res is not None:
			break
	if res is None:
		BK["cities"][key] = None
		note("setup", "no free plot of %s for a city (%s)" % (",".join([short(t) for t in terrains]), key))
		return None
	BK["cities"][key] = res.getID()
	return res


def catCity(cat):
	for c, terrs in CAT_TERR:
		if c == cat:
			return spaceCity("C:" + cat, terrs)
	return None


def neighbourWith(c, terrains, feature):
	"""a plot next to the city with one of the terrains / the feature - an existing one, else one is made"""
	MAP = GC.getMap()
	want_ = [T(t) for t in terrains]
	fi = -1
	if feature:
		fi = T(feature)
	best = None
	for q in fatCross(c.getX(), c.getY())[:8]:
		if q.isCity() or q.isWater():
			continue
		if (want_ and q.getTerrainType() in want_) or (fi >= 0 and q.getFeatureType() == fi):
			if q.getOwner() != c.getOwner():
				q.setOwner(c.getOwner())
			return q, False
		if best is None and q.getFeatureType() == -1:
			best = q
	if best is None:
		return None, False
	if want_:
		best.setTerrainType(want_[0], True, True)
	if fi >= 0:
		best.setFeatureType(fi, 0)
	if best.getOwner() != c.getOwner():
		best.setOwner(c.getOwner())
	return best, True


def cityFor(d):
	"""(city, words) where this building belongs: the home city for Earth, else a city of one of its map categories -
	on the terrain it asks for, next to the feature it asks for, on the body of the colony core it asks for"""
	pl = GC.getPlayer(BK["p0"])
	cats = lst(d, "cats")
	if not cats or EARTH in cats:
		return pl.getCity(BK["home"]), "home city"
	if GC.getMap().getMapScriptName().find("Sol") < 0:
		return None, "no space on this map"
	terr = [t for t in lst(d, "terr") if t != "TERRAIN_SUN"]
	for t in terr:
		if [k for k in BK["tcats"].get(t, []) if k in cats]:
			c = spaceCity("T:" + t, [t])
			if c is not None:
				return c, "city on %s" % short(t)
	cat = None
	for core, cc in CORE_CAT:
		if core in lst(d, "incity") and cc in cats:
			cat = cc
	if cat is None:
		for cc, terrs in CAT_TERR:
			if cc in cats:
				cat = cc
				break
	if cat is None:
		return None, "no terrain known for %s" % ",".join(cats)
	c = catCity(cat)
	if c is None:
		return None, "no city for %s" % short(cat)
	words = "%s city" % short(cat).lower()
	if terr or lst(d, "feat"):
		feat = ""
		if lst(d, "feat"):
			feat = lst(d, "feat")[0]
		q, made = neighbourWith(c, terr, feat)
		if q is None:
			words += " (no neighbour plot for %s)" % short((terr + [feat])[0])
		elif made:
			words += " with %s made on the plot next to it" % short((terr + [feat])[0])
		else:
			words += " with %s next to it" % short((terr + [feat])[0])
	return c, words


# ---------------------------------------------------------------------------------------------------- preparation
def support(city, j, undo, noFree=()):
	"""keep a required building alive: the engine switches a standing building off as soon as its own resource or
	power is missing (CvCity::checkBuildings - run by every population change and by every city turn)"""
	iP = city.getOwner()
	pl = GC.getPlayer(iP)
	team = GC.getTeam(pl.getTeam())
	cid = city.getID()
	info = GC.getBuildingInfo(j)
	ty = info.getType()
	r = rowOf("B", ty) or rowOf("X", ty)
	need = []
	b = info.getPrereqAndBonus()
	if b >= 0:
		need.append(b)
	ors = []
	if r is not None:
		ors = [T(x) for x in lst(r[3], "orbonus") if T(x) >= 0]
	else:
		try:
			ors = [int(x) for x in info.getPrereqOrBonuses()]
		except:
			ors = []
	if ors and not [x for x in ors if city.hasBonus(x)]:
		need.append(ors[0])
	for b in need:
		if GC.getBonusInfo(b).getType() in noFree:
			continue
		if not city.hasBonus(b):
			city.changeFreeBonus(b, 1)
			undo.append(("bonus", iP, cid, b))
			if not city.hasBonus(b):
				tt = GC.getBonusInfo(b).getTechCityTrade()
				if tt >= 0 and not team.isHasTech(tt):
					team.setHasTech(tt, True, iP, False, False)
					undo.append(("tech", iP, tt))
	if info.isPrereqPower() and not city.isPower():
		city.changePowerCount(1)
		undo.append(("power", iP, cid, 1))


def prepRow(city, i, d, undo, notes, noFree=()):
	"""give the city what the XML asks for; every change goes on the undo list.  noFree: resources that must come
	from the map / from the chain under test and are not handed out"""
	iP = city.getOwner()
	pl = GC.getPlayer(iP)
	team = GC.getTeam(pl.getTeam())
	cid = city.getID()
	need = num(d, "pop")
	for s in lst(d, "condn"):
		need = max(need, int(s) + 1)
	if need > city.getPopulation():
		undo.append(("pop", iP, cid, city.getPopulation()))
		city.setPopulation(need)
		notes.append("population %d" % need)
	if d.get("power") == "1" and not city.isPower():
		city.changePowerCount(1)
		undo.append(("power", iP, cid, 1))
		notes.append("power")
	for s in lst(d, "incity"):
		j = T(s)
		if j < 0:
			notes.append("%s MISSING" % short(s))
			continue
		if not city.hasBuilding(j):
			city.changeHasBuilding(j, True)
			undo.append(("b", iP, cid, j))
		support(city, j, undo, noFree)
		if city.isActiveBuilding(j):
			notes.append(short(s))
		elif team.isObsoleteBuilding(j):
			notes.append("%s (obsolete by now: the engine waives it)" % short(s))
		else:
			notes.append("%s NOT ACTIVE" % short(s))
	orb = lst(d, "orb")
	if orb:
		got = None
		waived = True
		for s in orb:
			j = T(s)
			if j < 0:
				continue
			if team.isObsoleteBuilding(j):
				continue		# the engine does not count an obsolete building of an or-list (the Harbor once the Compass is known)
			waived = False
			had = city.hasBuilding(j)
			if not had:
				city.changeHasBuilding(j, True)
			if city.isActiveBuilding(j):
				if not had:
					undo.append(("b", iP, cid, j))
				support(city, j, undo, noFree)
				got = s
				break
			if not had:
				city.changeHasBuilding(j, False)
		if got:
			notes.append("%s (one of %d)" % (short(got), len(orb)))
		elif waived:
			notes.append("every building of the or-list is obsolete by now (waived)")
		else:
			notes.append("NONE of %s is active here" % "/".join([short(s) for s in orb]))
	for s in [d.get("bonus", "")] + lst(d, "orbonus")[:1]:
		if not s:
			continue
		b = T(s)
		if b < 0:
			notes.append("%s MISSING" % short(s))
			continue
		if s in noFree:
			notes.append("%s (not handed out; counted %s)" % (short(s), city.hasBonus(b)))
			continue
		if not city.hasBonus(b):
			city.changeFreeBonus(b, 1)
			undo.append(("bonus", iP, cid, b))
		if city.hasBonus(b):
			notes.append(short(s))
			continue
		# a resource counts for nothing before its trade technology
		tt = GC.getBonusInfo(b).getTechCityTrade()
		if tt >= 0 and not team.isHasTech(tt):
			team.setHasTech(tt, True, iP, False, False)
			undo.append(("tech", iP, tt))
			x = GC.getTechInfo(tt).getGridX()
			BK["latebonus"].append((s, ttype(tt), x))
			if x > rowX(d):
				notes.append("%s (its trade technology %s, column %d, comes LATER than the building: given for the test)" % (short(s), tshort(tt), x))
			else:
				notes.append("%s (its trade technology %s is in the building's own column %d: given for the test)" % (short(s), tshort(tt), x))
		if not city.hasBonus(b):
			notes.append("%s IS NOT COUNTED" % short(s))
	for s in lst(d, "amount"):
		xs, n = s.split(":")
		j = T(xs)
		if j < 0:
			notes.append("%s MISSING" % short(xs))
			continue
		needN = pl.getBuildingPrereqBuilding(i, j, 0)
		others = [c for c in pl.cities() if c.getID() != cid]
		if xs in lst(d, "incity"):
			cs = [city] + others
		else:
			cs = others + [city]
		k = 0
		while pl.getBuildingCount(j) < needN and k < len(cs):
			c = cs[k]
			k += 1
			if not c.hasBuilding(j):
				c.changeHasBuilding(j, True)
				undo.append(("b", iP, c.getID(), j))
		notes.append("%d x %s in the empire (XML %s)" % (needN, short(xs), n))


def undoAll(undo):
	undo.reverse()
	for u in undo:
		pl = GC.getPlayer(u[1])
		if u[0] == "b":
			c = pl.getCity(u[2])
			if c.hasBuilding(u[3]):
				c.changeHasBuilding(u[3], False)
		elif u[0] == "bonus":
			pl.getCity(u[2]).changeFreeBonus(u[3], -1)
		elif u[0] == "power":
			pl.getCity(u[2]).changePowerCount(-u[3])
		elif u[0] == "pop":
			pl.getCity(u[2]).setPopulation(u[3])
		elif u[0] == "tech":
			team = GC.getTeam(pl.getTeam())
			if team.isHasTech(u[2]):
				team.setHasTech(u[2], False, u[1], False, False)
	del undo[:]


def whyNot(city, i, d, test):
	"""the facts behind a refused canConstruct"""
	pl = GC.getPlayer(city.getOwner())
	team = GC.getTeam(pl.getTeam())
	f = []
	f.append("city plot %s (categories %s; the building wants %s)" % (short(GC.getTerrainInfo(city.plot().getTerrainType()).getType()),
		",".join([short(s) for s in plotCats(city.plot())]), ",".join([short(s) for s in lst(d, "cats")]) or "-"))
	for t in rowTechs(d):
		f.append("%s known %s" % (short(t), T(t) >= 0 and team.isHasTech(T(t))))
	f.append("obsolete %s" % team.isObsoleteBuilding(i))
	f.append("listed (test visible) %s" % city.canConstruct(i, False, True, False))
	for s in lst(d, "incity") + lst(d, "orb"):
		j = T(s)
		f.append("%s has %s active %s" % (short(s), j >= 0 and city.hasBuilding(j), j >= 0 and city.isActiveBuilding(j)))
	for s in [d.get("bonus", "")] + lst(d, "orbonus"):
		if s:
			f.append("%s counted %s" % (short(s), T(s) >= 0 and city.hasBonus(T(s))))
	for s in lst(d, "raw"):
		b = T(s)
		n = 0
		for q in fatCross(city.getX(), city.getY()):
			if q.getBonusType(-1) == b and q.getOwner() == city.getOwner():
				n += 1
		f.append("%s on %d owned plots of the two inner rings" % (short(s), n))
	for s in lst(d, "amount"):
		xs, n = s.split(":")
		j = T(xs)
		if j >= 0:
			f.append("%s: %d in the empire, %d needed" % (short(xs), pl.getBuildingCount(j), pl.getBuildingPrereqBuilding(i, j, 0)))
	f.append("power %s, coastal %s, river %s, fresh water %s, population %d" % (city.isPower(), city.isCoastal(10), city.plot().isRiver(),
		city.plot().isFreshWater(), city.getPopulation()))
	f.append("world wonders %d of %d, national wonders %d of %d" % (city.getNumWorldWonders(), city.getMaxNumWorldWonders(),
		city.getNumNationalWonders(), city.getMaxNumNationalWonders()))
	try:
		f.append("created in the game %d, maxed out %s" % (GC.getGame().getBuildingCreatedCount(BuildingTypes(i)), GC.getGame().isBuildingMaxedOut(BuildingTypes(i))))
	except:
		pass
	note(test, "  why not: %s" % "; ".join(f))


# ---------------------------------------------------------------------------------------------------- measuring
def snap(city, pl):
	s = {}
	s["happy"] = city.happyLevel() - city.unhappyLevel(0)
	s["health"] = city.goodHealth() - city.badHealth(False)
	for k in (0, 1, 2):
		s["y%d" % k] = city.getYieldRate(k)
		s["bym%d" % k] = city.getBaseYieldRateModifier(k, 0)
	for k in (0, 1, 2, 3):
		s["c%d" % k] = city.getBaseCommerceRate(k)
	for tag, scope, fn in SC:
		try:
			if scope == "c":
				s["s_" + tag] = getattr(city, fn)()
			else:
				s["s_" + tag] = getattr(pl, fn)()
		except:
			pass
	for k in xrange(GC.getNumSpecialistInfos()):
		s["max%d" % k] = city.getMaxSpecialistCount(k)
		s["free%d" % k] = city.getFreeSpecialistCount(k)
	s["power"] = int(city.isPower())
	s["maint"] = city.getMaintenanceTimes100()
	return s


def effects(city, i, d, b, a):
	"""(problems, notes, confirmed) of the built building: the engine's info against the XML, the totals against the XML"""
	info = GC.getBuildingInfo(i)
	P = []
	N = []
	S = []
	extra = lst(d, "extra")

	def soft(names):
		return [t for t in names if t in extra or d.get(t) or d.get("e_" + t) or d.get("l_" + t)]

	def cmp_(label, got, wantv, why):
		if got == wantv:
			if wantv != 0:
				S.append("%s %+d" % (label, wantv))
		elif why:
			N.append("%s %+d (plain tag %+d; the building also has %s)" % (label, got, wantv, ",".join(why)))
		else:
			P.append("%s: the city shows %+d, the XML says %+d" % (label, got, wantv))

	# 1. what the engine read
	xi = [("iHappiness", num(d, "happy"), info.getHappiness()), ("iHealth", num(d, "health"), info.getHealth())]
	for k in (0, 1, 2):
		xi.append(("YieldChanges %s" % YN[k], num(d, "y%d" % k), info.getYieldChange(k)))
		xi.append(("YieldModifiers %s" % YN[k], num(d, "ym%d" % k), info.getYieldModifier(k)))
	for k in (0, 1, 2, 3):
		xi.append(("CommerceChanges %s" % CN[k], num(d, "c%d" % k), info.getCommerceChange(k)))
		xi.append(("CommerceModifiers %s" % CN[k], num(d, "cm%d" % k), info.getCommerceModifier(k)))
	for tag, w, g in xi:
		if w != g:
			P.append("%s: XML %d, the engine's info %d" % (tag, w, g))
	# 2. the totals
	spec = soft(["FreeSpecialistCounts", "iFreeSpecialist"])
	fbwhy = []
	if d.get("fb"):
		fbwhy = ["the free resource %s" % "/".join([short(x) for x in lst(d, "fb")])]
	trade = soft(["iTradeRoutes", "iCoastalTradeRoutes", "iTradeRouteModifier", "iForeignTradeRouteModifier"])
	cmp_("happiness", a["happy"] - b["happy"], num(d, "happy") + num(d, "e_iGlobalHappiness") + num(d, "e_iAreaHappiness"),
		soft(["BonusHappinessChanges", "BuildingHappinessChanges", "TechHappinessChanges"]) + spec + fbwhy)
	cmp_("health", a["health"] - b["health"], num(d, "health") + num(d, "e_iGlobalHealth") + num(d, "e_iAreaHealth"),
		soft(["BonusHealthChanges", "TechHealthChanges", "iHealthPercentPerPopulation"]) + spec + fbwhy)
	for k in (0, 1, 2):
		wm = num(d, "ym%d" % k) + num(d, "gym%d" % k)
		if a["power"]:
			wm += num(d, "pym%d" % k)
		dm = a["bym%d" % k] - b["bym%d" % k]
		cmp_("%s modifier" % YN[k], dm, wm, soft(["BonusYieldModifiers"]))
		why = soft(["TechYieldChanges", "BonusYieldChanges", "YieldPerPopChanges", "TerrainYieldChanges", "PlotYieldChanges", "VicinityBonusYieldChanges"]) + spec
		if dm != 0:
			why.append("a %s modifier" % YN[k])
		if k == 2:
			why += trade
		cmp_(YN[k], a["y%d" % k] - b["y%d" % k], num(d, "y%d" % k), why)
	for k in (0, 1, 2, 3):
		w = num(d, "c%d" % k)
		got = a["c%d" % k] - b["c%d" % k]
		why = soft(["TechCommerceChanges", "BonusCommercePercentChanges", "CommercePerPopChanges", "LocalSpecialistCommerceChanges", "GlobalBuildingExtraCommerces"]) + spec + trade
		if a["y2"] != b["y2"]:
			why.append("a change of the commerce yield")
		if k == 0 and w < 0 and got == 0:
			# negative gold of a building is city maintenance in this mod (TREAT_NEGATIVE_GOLD_AS_MAINTENANCE)
			S.append("gold %+d as maintenance (%+d/100)" % (w, a["maint"] - b["maint"]))
			continue
		cmp_(CN[k], got, w, why)
	for tag, scope, fn in SC:
		w = num(d, "e_" + tag)
		key = "s_" + tag
		if not b.has_key(key) or not a.has_key(key):
			if w != 0:
				BK["unmeasured"][tag] = BK["unmeasured"].get(tag, 0) + 1
			continue
		got = a[key] - b[key]
		why = []
		if tag in ("iGreatPeopleRateChange", "iFreeSpecialist"):
			why = spec[:]
			if tag == "iFreeSpecialist" and d.get("l_FreeSpecialistCounts"):
				why.append("FreeSpecialistCounts")
		if w == 0 and got != 0:
			N.append("%s moved by %+d although the XML has no such tag" % (tag, got))
		else:
			cmp_(tag, got, w, why)
	for key, pre in (("l_SpecialistCounts", "max"), ("l_FreeSpecialistCounts", "free")):
		for s in lst(d, key):
			st, n = s.split(":")
			si = T(st)
			if si < 0:
				P.append("%s unknown" % st)
				continue
			words = "%s slots" % short(st).lower()
			if pre == "free":
				words = "free %s" % short(st).lower()
			cmp_(words, a["%s%d" % (pre, si)] - b["%s%d" % (pre, si)], int(n), [])
	if d.get("e_bPower") == "1" and not a["power"]:
		P.append("bPower: the city has no power")
	for k in d.keys():
		if k.startswith("e_") and k[2:] not in [t[0] for t in SC] and k not in ("e_bPower", "e_iGlobalHealth", "e_iGlobalHappiness", "e_iAreaHealth", "e_iAreaHappiness"):
			BK["unmeasured"][k[2:]] = BK["unmeasured"].get(k[2:], 0) + 1
	return P, N, S


# ------------------------------------------------------------------------------------------------- special cases
def capstone(city, i, d, name, batch):
	"""B4, before the building exists: the engine's counts, one short, all met"""
	pl = GC.getPlayer(city.getOwner())
	mod = GC.getWorldInfo(GC.getMap().getWorldSize()).getBuildingPrereqModifier()
	parts = []
	okAll = True
	for s in lst(d, "amount"):
		xs, n = s.split(":")
		n = int(n)
		j = T(xs)
		if j < 0:
			okAll = False
			parts.append("%s MISSING" % short(xs))
			continue
		need = pl.getBuildingPrereqBuilding(i, j, 0)
		rx = rowOf("B", xs)
		limited = rx is not None and (rx[3].get("ww") == "1" or rx[3].get("nw") == "1")
		if d.get("noscale") == "1" or limited:
			exp = n
		elif mod > 0:
			exp = n * (100 + mod) / 100
		elif mod < 0:
			exp = n * 100 / (100 - mod)
		else:
			exp = n
		exp = max(1, exp)		# CvPlayer::getBuildingPrereqBuilding never asks for less than one
		have = pl.getBuildingCount(j)
		below = None
		words = ""
		if need >= 1:
			victim = None
			for c in pl.cities():
				if c.hasBuilding(j) and c.getID() != city.getID():
					victim = c
					break
			if victim is None and city.hasBuilding(j):
				victim = city
				if xs in lst(d, "incity"):
					words = " (the copy in the city itself, which the building also requires there)"
				else:
					words = " (the only copy stood in the city itself)"
			if victim is not None:
				victim.changeHasBuilding(j, False)
				below = city.canConstruct(i, True, False, False)
				victim.changeHasBuilding(j, True)
		good = need == exp and have >= need and (need < 1 or below is False)
		if not good:
			okAll = False
		if need >= 1:
			parts.append("%s: XML %d, engine %d (expected %d), in the empire %d; with %d: buildable %s%s" % (short(xs), n, need, exp, have, need - 1, below, words))
		else:
			parts.append("%s: XML %d, engine %d (expected %d) - no count asked on this map size" % (short(xs), n, need, exp))
	again = city.canConstruct(i, True, False, False)
	check("B4", okAll and again, "%s [%s] counts on %s (count modifier %d%s): %s; with all counts met: buildable %s" % (name, batch,
		GC.getWorldInfo(GC.getMap().getWorldSize()).getType(), mod, d.get("noscale") == "1" and ", bForceNoPrereqScaling" or "", "; ".join(parts), again))


def gate(city, i, d, name, batch):
	"""B3, before the building exists: not with N citizens, yes with N + 1"""
	n = int(lst(d, "condn")[0])
	pop0 = city.getPopulation()
	city.setPopulation(n)
	atN = city.canConstruct(i, True, False, False)
	city.setPopulation(n + 1)
	atN1 = city.canConstruct(i, True, False, False)
	city.setPopulation(pop0)
	check("B3", (not atN) and atN1, "%s [%s] population gate (ConstructCondition population > %d): with %d citizens buildable %s, with %d: %s" % (
		name, batch, n, n, atN, n + 1, atN1))
	BK["gates"].append((city.getID(), i, n, name))


def negative(city, i, d, name, batch):
	"""B5, before the building exists: the same preparation where the place is wrong"""
	pl = GC.getPlayer(BK["p0"])
	cats = lst(d, "cats")
	loc = []
	if cats and EARTH not in cats:
		other = pl.getCity(BK["home"])
		label = "the home city on Earth"
		loc.append("a plot of %s" % "/".join([short(s) for s in cats]))
	else:
		if not BK.has_key("plain"):
			return
		other = pl.getCity(BK["plain"])
		label = "the plain inland city"
		if d.get("river") == "1" and d.get("water") == "1":
			loc.append("a river or a coast")
		elif d.get("river") == "1":
			loc.append("a river")
		elif d.get("water") == "1":
			loc.append("a coast")
		if d.get("fresh") == "1":
			loc.append("fresh water")
		if lst(d, "raw"):
			loc.append("%s in the radius" % "/".join([short(s) for s in lst(d, "raw")]))
		if lst(d, "terr"):
			loc.append("a plot of %s in the radius" % "/".join([short(s) for s in lst(d, "terr")]))
		if lst(d, "feat"):
			loc.append("%s in the radius" % short(lst(d, "feat")[0]))
	if not loc:
		return
	undo = []
	notes = []
	try:
		prepRow(other, i, d, undo, notes)
		can = other.canConstruct(i, True, False, False)
	finally:
		undoAll(undo)
	check("B5", not can, "%s [%s] is not buildable in %s, which was given everything but %s (canConstruct %s)" % (name, batch, label, " and ".join(loc), can))
	if cats and EARTH not in cats and (lst(d, "raw") or lst(d, "terr") or lst(d, "feat")):
		negSpace(i, d, name, batch)


def radiusHas(c, terrs, feats, bonuses):
	"""what of these terrains / features / resources the city's work radius (city plot + two rings) holds"""
	out = []
	ti = [T(t) for t in terrs]
	fi = [T(f) for f in feats]
	bi = [T(b) for b in bonuses]
	for q in [c.plot()] + fatCross(c.getX(), c.getY()):
		if q.getTerrainType() in ti:
			out.append(short(GC.getTerrainInfo(q.getTerrainType()).getType()))
		if q.getFeatureType() >= 0 and q.getFeatureType() in fi:
			out.append(short(GC.getFeatureInfo(q.getFeatureType()).getType()))
		if q.getBonusType(-1) >= 0 and q.getBonusType(-1) in bi:
			out.append(short(GC.getBonusInfo(q.getBonusType(-1)).getType()))
	return out


def negSpace(i, d, name, batch):
	"""B5 for a gated space building: a BARE city of one of its categories, whose radius lacks the gate (terrain, feature,
	resource), given everything else: not buildable"""
	pl = GC.getPlayer(BK["p0"])
	terr = [t for t in lst(d, "terr") if t != "TERRAIN_SUN"]
	feat = lst(d, "feat")
	raw = lst(d, "raw")
	cand = []
	for key, cat in (("BARE:CIS", "MAPCATEGORY_CISLUNAR"), ("BARE:SOL", "MAPCATEGORY_SOLAR_SYSTEM"), ("BARE:OUT", "MAPCATEGORY_SOLAR_SYSTEM")):
		if cat in lst(d, "cats") and BK["cities"].get(key) is not None:
			cand.append((key, pl.getCity(BK["cities"][key])))
	tried = []
	for key, c in cand:
		has = radiusHas(c, terr, feat, raw)
		if has:
			tried.append("%s has %s" % (key, ",".join(has[:3])))
			continue
		undo = []
		notes = []
		try:
			prepRow(c, i, d, undo, notes)
			can = c.canConstruct(i, True, False, False)
		finally:
			undoAll(undo)
		check("B5", not can, "%s [%s] is not buildable in the bare %s city %s, whose radius has none of %s, given everything else (canConstruct %s)" % (name,
			batch, key, cname(c), "/".join([short(s) for s in terr + feat + raw]), can))
		return
	note("B5", "%s [%s]: no bare city without its gate %s in the radius (%s) - the space negative is not shown" % (name, batch,
		"/".join([short(s) for s in terr + feat + raw]), "; ".join(tried) or "no bare city of its categories"))


def freeState(city, d):
	"""B2: {key: (free building index, {city id: had it})} before the wonder is built"""
	pl = GC.getPlayer(BK["p0"])
	# cities on other bodies and in space, so that "every city where it is valid" has something to show
	for cat in ("MAPCATEGORY_MARTIAN", "MAPCATEGORY_SOLAR_SYSTEM", "MAPCATEGORY_LUNAR"):
		catCity(cat)
	st = {}
	for key in ("free", "freearea"):
		f = d.get(key)
		if not f:
			continue
		j = T(f)
		had = {}
		for c in pl.cities():
			had[c.getID()] = c.hasBuilding(j)
		st[key] = (j, had, f)
	return st


def freeCheck(city, i, d, name, batch, st, bBuilt):
	pl = GC.getPlayer(BK["p0"])
	for key in st.keys():
		j, had, f = st[key]
		rf = rowOf("B", f)
		fcats = []
		locTags = []
		if rf is not None:
			fcats = lst(rf[3], "cats")
			locTags = [t for t in ("river", "water", "fresh", "terr", "feat") if rf[3].get(t)]
		free = []
		there = []
		never = []
		wrong = []
		for c in pl.cities():
			valid = (not fcats) or len([k for k in plotCats(c.plot()) if k in fcats]) > 0
			if key == "freearea" and c.plot().getArea() != city.plot().getArea():
				valid = False
			has = c.hasBuilding(j)
			was = had.get(c.getID(), False)
			if bBuilt:
				expect = was or valid
			else:
				expect = was
			if has != expect:
				wrong.append("%s has it %s, expected %s" % (cname(c), has, expect))
			if bBuilt and c.isFreeBuilding(j) != (valid and not was):
				wrong.append("%s isFreeBuilding %s, expected %s" % (cname(c), c.isFreeBuilding(j), valid and not was))
			if was:
				there.append(cname(c))
			elif valid:
				free.append(cname(c))
			else:
				never.append(cname(c))
		if bBuilt:
			scope = "every city of the player"
			if key == "freearea":
				scope = "every city of the wonder's area"
			check("B2", not wrong and len(free) > 0, "%s [%s] gives %s to %s where it is valid (categories %s%s): free in %s; already there in %s; not valid / "
				"not in scope in %s %s" % (name, batch, short(f), scope, ",".join([short(s) for s in fcats]) or "any",
				locTags and "; the free building also has %s, not judged" % ",".join(locTags) or "", free or "-", there or "-", never or "-", wrong))
		else:
			check("B2", not wrong, "%s [%s] removed: the free %s is gone from %s and stays where it stood before (%s) %s" % (name, batch, short(f),
				free or "-", there or "-", wrong))


def replaced(city, i, d, name, batch):
	"""B7, with the building in the city: its replacement switches it off"""
	for s in lst(d, "repl"):
		j = T(s)
		if j < 0:
			bad("B7", "%s [%s]: replacement %s is not in the game" % (name, batch, s))
			continue
		had = city.hasBuilding(j)
		act0 = city.isActiveBuilding(i)
		if not had:
			city.changeHasBuilding(j, True)
		act1 = city.isActiveBuilding(i)
		has1 = city.hasBuilding(i)
		city.changeHasBuilding(i, False)
		can1 = city.canConstruct(i, True, False, False)
		if not had:
			city.changeHasBuilding(j, False)
		can2 = city.canConstruct(i, True, False, False)
		city.changeHasBuilding(i, True)
		act2 = city.isActiveBuilding(i)
		check("B7", act0 and has1 and (not act1) and (not can1) and can2 and act2, "%s [%s] and its replacement %s: active alone %s; with %s in the city: "
			"still there %s, active %s, buildable %s; without it again: buildable %s, active %s%s" % (name, batch, short(s), act0, short(s), has1, act1,
			can1, can2, act2, had and " (the replacement stood there before the test)" or ""))


def obsolete(i, d, name, batch):
	"""B6, after the building is gone from its test city: a copy in the museum city, its ObsoleteTech given for a moment"""
	pl = GC.getPlayer(BK["p0"])
	team = GC.getTeam(pl.getTeam())
	m = pl.getCity(BK["museum_city"])
	obs = T(d["obs"])
	if not m.hasBuilding(i):
		m.changeHasBuilding(i, True)
	stood = m.hasBuilding(i) and m.isActiveBuilding(i)
	j = -1
	if d.get("obsto"):
		j = T(d["obsto"])
	hadJ = j >= 0 and m.hasBuilding(j)
	team.setHasTech(obs, True, BK["p0"], False, False)
	isObs = team.isObsoleteBuilding(i)
	gone = not m.hasBuilding(i)
	toThere = j >= 0 and m.hasBuilding(j)
	jObs = j >= 0 and team.isObsoleteBuilding(j)
	team.setHasTech(obs, False, BK["p0"], False, False)
	back = not team.isObsoleteBuilding(i)
	if m.hasBuilding(i):
		m.changeHasBuilding(i, False)
	if j >= 0 and not hadJ and m.hasBuilding(j):
		m.changeHasBuilding(j, False)
	words = ""
	good = stood and isObs and gone and back
	if d.get("obsto"):
		if j < 0:
			good = False
			words = "; ObsoletesToBuilding %s is not in the game" % d["obsto"]
		elif jObs:
			words = "; its ObsoletesToBuilding %s is obsolete itself with that technology (in the city: %s)" % (short(d["obsto"]), toThere)
		else:
			words = "; %s stands in its place: %s" % (short(d["obsto"]), toThere)
			if not toThere:
				good = False
	BK["museum"].append((i, name, batch, d["obs"]))
	check("B6", good, "%s [%s] and its ObsoleteTech %s (column %d): a copy stood active in the museum city %s; with the technology: obsolete %s, taken away "
		"by the engine %s%s; technology taken back: no longer obsolete %s" % (name, batch, short(d["obs"]), techX(d["obs"]), stood, isObs, gone, words, back))


# ------------------------------------------------------------------------------------------------------------ B1
def testRow(r):
	undo = []
	try:
		rowBody(r, undo)
	finally:
		undoAll(undo)


def rowBody(r, undo):
	kind, ty, batch, d = r
	name = short(ty)
	i = T(ty)
	if i < 0:
		bad("B1", "%s [%s] is not in the game" % (name, batch))
		return
	pl = GC.getPlayer(BK["p0"])
	team = GC.getTeam(pl.getTeam())
	x = rowX(d)
	grantBelow(x)
	for t in rowTechs(d):
		ti = T(t)
		if ti >= 0 and not team.isHasTech(ti):
			team.setHasTech(ti, True, BK["p0"], False, False)
	city, where = cityFor(d)
	if city is None:
		bad("B1", "%s [%s]: no city to test it in (%s)" % (name, batch, where))
		return
	obs = -1
	if d.get("obs"):
		obs = T(d["obs"])
	if obs >= 0 and team.isHasTech(obs):
		bad("B1", "%s [%s]: its ObsoleteTech %s (column %d) is known as soon as every column before its own technology (%s, column %d) is" % (
			name, batch, short(d["obs"]), techX(d["obs"]), short(d.get("tech", "")), x))
		return
	if city.hasBuilding(i):
		city.changeHasBuilding(i, False)
		note("B1", "%s stood in %s before its test (built by the AI in the turn before): removed" % (name, cname(city)))
	notes = []
	prepRow(city, i, d, undo, notes)
	can = city.canConstruct(i, True, False, False)
	trouble = [s for s in notes if s.find("MISSING") >= 0 or s.find("NOT ACTIVE") >= 0 or s.find("NOT COUNTED") >= 0 or s.find("NONE of") >= 0]
	if not can:
		bad("B1", "%s [%s] is NOT buildable in the %s at column %d (prepared: %s)" % (name, batch, where, x, "; ".join(notes) or "-"))
		whyNot(city, i, d, "B1")
		return
	ok("B1", "%s [%s] is buildable in the %s at column %d (prepared: %s)" % (name, batch, where, x, "; ".join(notes) or "nothing needed"))
	if trouble:
		bad("B1", "%s [%s]: a requirement could not be set up as the XML asks: %s" % (name, batch, "; ".join(trouble)))
	late = [s for s in notes if s.find("comes LATER than the building") >= 0]
	if late:
		bad("B1", "%s [%s] at column %d needs a resource that cannot be used yet: %s" % (name, batch, x, "; ".join(late)))
	if lst(d, "incity") and want("B8"):
		run("B8", withoutPrereq, city, i, d, name, batch)
	# ---- the checks that need the building not to exist yet (a world wonder can be built once per game)
	if lst(d, "amount") and want("B4"):
		run("B4", capstone, city, i, d, name, batch)
	if d.get("condn") and want("B3"):
		run("B3", gate, city, i, d, name, batch)
	if want("B5"):
		run("B5", negative, city, i, d, name, batch)
	st = None
	if (d.get("free") or d.get("freearea")) and want("B2"):
		st = run("B2", freeState, city, d)
	# ---- build, measure, remove
	b = snap(city, pl)
	fb0 = [(s.split(":")[0], int(s.split(":")[1]), city.getNumBonuses(T(s.split(":")[0]))) for s in lst(d, "fbn") if T(s.split(":")[0]) >= 0]
	city.changeHasBuilding(i, True)
	undo.append(("b", BK["p0"], city.getID(), i))
	a = snap(city, pl)
	if fb0 and want("FB"):
		got = ["%s %+d (XML %d)" % (short(bt), city.getNumBonuses(T(bt)) - n0, n) for bt, n, n0 in fb0]
		check("FB", not [1 for bt, n, n0 in fb0 if city.getNumBonuses(T(bt)) - n0 != n], "%s [%s] built in %s: the resources it makes are counted in "
			"the city: %s" % (name, batch, cname(city), ", ".join(got)))
	P, N, S = effects(city, i, d, b, a)
	words = ", ".join(S) or "no plain effect to measure"
	if N:
		BK["soft"] += 1
		words += "; not judged: " + "; ".join(N)
	if P:
		bad("B1e", "%s [%s] built in %s: %s (as written: %s)" % (name, batch, cname(city), "; ".join(P), words))
	else:
		ok("B1e", "%s [%s] built in %s: the engine's info = the XML; totals moved as written: %s" % (name, batch, cname(city), words))
	if st:
		run("B2", freeCheck, city, i, d, name, batch, st, True)
	if d.get("repl") and want("B7"):
		run("B7", replaced, city, i, d, name, batch)
	city.changeHasBuilding(i, False)
	z = snap(city, pl)
	if st:
		run("B2", freeCheck, city, i, d, name, batch, st, False)
	left = ["%s %s -> %s" % (k, b[k], z[k]) for k in sorted(b.keys()) if b[k] != z.get(k)]
	if d.get("repl") and want("B7") and left:
		note("B1r", "%s [%s] removed again: totals not compared - taking the replacement away switches on every building it replaces, "
			"also those the engine had switched off before (%s)" % (name, batch, left[:6]))
	else:
		check("B1r", not left, "%s [%s] removed again: every total of the city and the player is back %s" % (name, batch, left[:8]))
	if obs >= 0 and want("B6") and BK.has_key("museum_city"):
		run("B6", obsolete, i, d, name, batch)


def b1():
	rs = rows("B")
	rs = [(rowX(r[3]), k, r) for k, r in enumerate(rs)]
	rs.sort()
	BK["nrows"] = len(rs)
	if not rs:
		bad("B1", "no building rows in the lists file")
		return
	note("B1", "%d buildings to test, in the order of their technology's column (%d..%d)" % (len(rs), rs[0][0], rs[-1][0]))
	t0 = time.clock()
	for x, k, r in rs:
		run("B1", testRow, r)
	note("B1", "all rows done in %.1f s; the test player now knows %d technologies; %d cities" % (time.clock() - t0,
		techCounts(GC.getPlayer(BK["p0"]).getTeam())[0], GC.getPlayer(BK["p0"]).getNumCities()))


def gatesKeep():
	"""B3, second part: five gate buildings are put up in the home city, then the city shrinks to one citizen"""
	pl = GC.getPlayer(BK["p0"])
	home = pl.getCity(BK["home"])
	keep = [g for g in BK["gates"] if g[0] == BK["home"]][:5]
	if not keep:
		return
	forever = []
	for cid, i, n, name in keep:
		if not home.hasBuilding(i):
			home.changeHasBuilding(i, True)
		support(home, i, forever)		# its own resource, so that only the population can switch it off
	home.setPopulation(1)
	now = ["%s active %s" % (name, home.isActiveBuilding(i)) for cid, i, n, name in keep]
	BK["kept"] = keep
	note("B3", "five gate buildings stand in %s, which now has %d citizen: %s" % (cname(home), home.getPopulation(), ", ".join(now)))


def gatesLater():
	pl = GC.getPlayer(BK["p0"])
	home = pl.getCity(BK["home"])
	for cid, i, n, name in BK["kept"]:
		check("B3", home.hasBuilding(i) and home.isActiveBuilding(i), "%s (gate: population > %d) one turn later in a city of %d: still there %s, active %s "
			"(the gate is asked once, at construction)" % (name, n, home.getPopulation(), home.hasBuilding(i), home.isActiveBuilding(i)))


def b6():
	"""every remaining technology (the victory technology never): every building with an ObsoleteTech is obsolete, no other"""
	pl = GC.getPlayer(BK["p0"])
	team = GC.getTeam(pl.getTeam())
	n = grantBelow(100000)
	note("B6", "%d more technologies given: the test player knows %d of %d" % (n, techCounts(pl.getTeam())[0], GC.getNumTechInfos()))
	notObs = [name for i, name, batch, obs in BK["museum"] if not team.isObsoleteBuilding(i)]
	check("B6", not notObs, "with every technology known all %d buildings that have an ObsoleteTech are obsolete %s" % (len(BK["museum"]), notObs[:8]))
	never = []
	for r in rows("B"):
		if not r[3].get("obs") and T(r[1]) >= 0 and team.isObsoleteBuilding(T(r[1])):
			never.append(short(r[1]))
	check("B6", not never, "no building without an ObsoleteTech is obsolete with every technology known %s" % never[:8])


# ------------------------------------------------------------------------------------------------------ re-homes
def readRehome():
	path = cfg.get("scn_rehome", "")
	out = []
	if not path or not os.path.exists(path):
		return out
	f = open(path, "r")
	lines = f.readlines()
	f.close()
	for line in lines[1:]:
		parts = line.rstrip("\r\n").split("\t")
		if len(parts) >= 4 and parts[0]:
			batch = ""
			if len(parts) > 5:
				batch = parts[5]
			out.append((parts[0], parts[1], parts[2], parts[3], batch))
	return out


def rh1():
	rs = readRehome()
	if not rs:
		bad("RH1", "the re-home table could not be read (%s)" % cfg.get("scn_rehome", "-"))
		return
	for ty, kind, old, new, batch in rs:
		i = T(ty)
		iNew = T(new)
		iOld = T(old)
		if i < 0 or iNew < 0:
			bad("RH1", "%s (%s) [%s]: the Type or its technology %s is not in the game" % (ty, kind, batch, new))
			continue
		if kind == "building":
			got = GC.getBuildingInfo(i).getPrereqAndTech()
		elif kind == "unit":
			got = GC.getUnitInfo(i).getPrereqAndTech()
		elif kind == "bonus-reveal":
			got = GC.getBonusInfo(i).getTechReveal()
		elif kind == "bonus-trade":
			got = GC.getBonusInfo(i).getTechCityTrade()
		else:
			bad("RH1", "%s: unknown kind %s" % (ty, kind))
			continue
		words = ""
		if got == iOld and iOld != iNew:
			words = " - still the OLD technology"
		check("RH1", got == iNew, "%s (%s) [%s]: the game has %s, the table says %s (was %s)%s" % (ty, kind, batch, tshort(got), tshort(iNew), tshort(iOld), words))
	note("RH1", "%d rows of the re-home table" % len(rs))


def tn(i):
	if i < 0:
		return "NONE"
	return GC.getTechInfo(i).getType()


def bn(i):
	if i < 0:
		return "NONE"
	return GC.getBuildingInfo(i).getType()


def fld(name, fn):
	try:
		return "%s=%s" % (name, fn())
	except:
		return "%s=ERR" % name


def bfields(i):
	info = GC.getBuildingInfo(i)
	f = []
	f.append(fld("prereq", lambda: tn(info.getPrereqAndTech())))
	f.append(fld("techs", lambda: ",".join([tn(int(t)) for t in info.getPrereqAndTechs()])))
	f.append(fld("obs", lambda: tn(info.getObsoleteTech())))
	f.append(fld("cost", lambda: info.getProductionCost()))
	f.append(fld("happy", lambda: info.getHappiness()))
	f.append(fld("health", lambda: info.getHealth()))
	f.append(fld("y", lambda: ",".join([str(info.getYieldChange(k)) for k in (0, 1, 2)])))
	f.append(fld("ym", lambda: ",".join([str(info.getYieldModifier(k)) for k in (0, 1, 2)])))
	f.append(fld("c", lambda: ",".join([str(info.getCommerceChange(k)) for k in (0, 1, 2, 3)])))
	f.append(fld("cm", lambda: ",".join([str(info.getCommerceModifier(k)) for k in (0, 1, 2, 3)])))

	def gp():
		u = info.getGreatPeopleUnitType()
		if u < 0:
			return "NONE"
		return GC.getUnitInfo(u).getType()

	def bon():
		b = info.getPrereqAndBonus()
		if b < 0:
			return "NONE"
		return GC.getBonusInfo(b).getType()
	f.append(fld("gp", gp))
	f.append(fld("gprate", lambda: info.getGreatPeopleRateChange()))
	f.append(fld("incity", lambda: ",".join([bn(info.getPrereqInCityBuilding(k)) for k in xrange(info.getNumPrereqInCityBuildings())])))
	f.append(fld("orb", lambda: ",".join([bn(info.getPrereqOrBuilding(k)) for k in xrange(info.getNumPrereqOrBuilding())])))
	f.append(fld("bonus", bon))
	f.append(fld("power", lambda: int(info.isPrereqPower())))
	f.append(fld("maxg", lambda: info.getMaxGlobalInstances()))
	f.append(fld("maxp", lambda: info.getMaxPlayerInstances()))
	f.append(fld("button", lambda: info.getButton()))
	f.append(fld("name", lambda: flat(info.getDescription())))
	return ";".join(f)


def ufields(i):
	info = GC.getUnitInfo(i)
	f = []
	f.append(fld("prereq", lambda: tn(info.getPrereqAndTech())))
	f.append(fld("techs", lambda: ",".join([tn(int(t)) for t in info.getPrereqAndTechs()])))
	f.append(fld("cost", lambda: info.getProductionCost()))
	f.append(fld("combat", lambda: info.getCombat()))
	f.append(fld("moves", lambda: info.getMoves()))
	f.append(fld("domain", lambda: int(info.getDomainType())))
	f.append(fld("andb", lambda: ",".join([bn(info.getPrereqAndBuilding(k)) for k in xrange(info.getNumPrereqAndBuildings())])))
	f.append(fld("button", lambda: info.getButton()))
	f.append(fld("name", lambda: flat(info.getDescription())))
	return ";".join(f)


def rfields(i):
	info = GC.getBonusInfo(i)
	f = []
	f.append(fld("reveal", lambda: tn(info.getTechReveal())))
	f.append(fld("trade", lambda: tn(info.getTechCityTrade())))
	f.append(fld("obsolete", lambda: tn(info.getTechObsolete())))
	f.append(fld("cls", lambda: GC.getBonusClassInfo(info.getBonusClassType()).getType()))
	f.append(fld("art", lambda: info.getArtDefineTag()))
	f.append(fld("health", lambda: info.getHealth()))
	f.append(fld("happy", lambda: info.getHappiness()))
	f.append(fld("y", lambda: ",".join([str(info.getYieldChange(k)) for k in (0, 1, 2)])))
	f.append(fld("order", lambda: info.getPlacementOrder()))
	f.append(fld("mapbonus", lambda: int(info.isMapBonus())))
	f.append(fld("lunar_highland", lambda: int(info.isTerrain(T("TERRAIN_LUNAR_HIGHLAND")))))
	f.append(fld("lunar_dome", lambda: int(info.isTerrain(T("TERRAIN_LUNAR_DOME")))))
	f.append(fld("name", lambda: flat(info.getDescription())))
	return ";".join(f)


def rh2():
	rs = readRehome()
	seen = {}
	lines = ["kind\ttype\tfields"]
	n = {"building": 0, "unit": 0, "bonus": 0}
	for ty, kind, old, new, batch in rs:
		k = kind.split("-")[0]
		if seen.has_key(ty):
			continue
		seen[ty] = 1
		i = T(ty)
		if i < 0:
			continue
		if k == "building":
			lines.append("building\t%s\t%s" % (ty, bfields(i)))
		elif k == "unit":
			lines.append("unit\t%s\t%s" % (ty, ufields(i)))
		elif k == "bonus":
			lines.append("bonus\t%s\t%s" % (ty, rfields(i)))
		n[k] = n.get(k, 0) + 1
	wfile("rehome_engine.tsv", lines)
	errs = len([1 for l in lines if l.find("=ERR") >= 0])
	check("RH2", errs == 0 and len(lines) > 1, "the engine's numbers of %d re-homed buildings, %d units and %d resources are written to rehome_engine.tsv "
		"(%d lines with a getter that failed); compared with the mod's XML by tapestry_offline.py rehome" % (n["building"], n["unit"], n["bonus"], errs))


def closure(names):
	"""{tech index: 1} of these technologies and everything they need (every member of an or-list too)"""
	seen = {}
	stack = [T(s) for s in names]
	while stack:
		k = stack.pop()
		if k < 0 or seen.has_key(k):
			continue
		seen[k] = 1
		stack += orList(k) + andList(k)
	return seen


def rhPlayer(tag, names, without):
	"""a new civilization that knows `names` and all their prerequisites, never the technologies of `without`"""
	iP = addCiv(False, "setup")
	if iP < 0:
		return -1
	pl = GC.getPlayer(iP)
	team = GC.getTeam(pl.getTeam())
	cl = closure(names)
	left = []
	n = 0
	for k in cl.keys():
		if ttype(k) in without:
			left.append(tshort(k))
			continue
		if GC.getTechInfo(k).isDisable():
			continue
		if not team.isHasTech(k):
			team.setHasTech(k, True, iP, False, False)
			n += 1
	BK["rh"][tag] = iP
	BK["rh"][tag + "_left"] = left
	note("setup", "%s: player %d (%s) is given %d technologies: %s with every prerequisite; left out although a prerequisite: %s; it knows %d now" % (tag,
		iP, civName(pl), n, ",".join([short(s) for s in names]), left or "none", techCounts(pl.getTeam())[0]))
	return iP


def earthSite(minLat):
	"""an unowned flat Earth plot with free land round it, at least minLat degrees from the equator"""
	MAP = GC.getMap()
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if not isEarthLand(p) or p.isHills() or p.isCity() or p.getOwner() != -1 or p.getLatitude() < minLat:
			continue
		if not far((p.getX(), p.getY()), 4):
			continue
		n = 0
		for q in fatCross(p.getX(), p.getY())[:8]:
			if isEarthLand(q) and not q.isCity() and q.getOwner() == -1:
				n += 1
		if n >= 3:
			return p
	return None


def rhCity(tag, minLat, plotPrep):
	"""an Earth city for the player of `tag`; plotPrep(q) is done to a free neighbour plot BEFORE the city exists"""
	iP = BK["rh"].get(tag, -1)
	if iP < 0:
		return
	pl = GC.getPlayer(iP)
	p = earthSite(minLat)
	if p is None:
		bad("setup", "%s: no Earth plot for its city (latitude %d or more)" % (tag, minLat))
		return
	q = None
	for z in fatCross(p.getX(), p.getY())[:8]:
		if isEarthLand(z) and not z.isCity() and z.getOwner() == -1:
			q = z
			break
	words = plotPrep(q)
	c = newCity(pl, iP, p.getX(), p.getY(), 30, True)
	c.setCulture(iP, 2000000, True)
	claim(c, iP)
	BK["taken"].append((p.getX(), p.getY()))
	BK["rhc"][tag] = (c.getID(), q.getX(), q.getY())
	note("setup", "%s: city %s at (%d,%d), latitude %d; the plot (%d,%d) next to it: %s" % (tag, cname(c), p.getX(), p.getY(), p.getLatitude(), q.getX(), q.getY(), words))
	return c


def bauxitePlot(q):
	iB = T("BONUS_BAUXITE_ORE")
	q.setFeatureType(-1, 0)
	q.setBonusType(iB)
	imp = T("IMPROVEMENT_MINE")
	if imp < 0 or not GC.getImprovementInfo(imp).isImprovementBonusTrade(iB):
		imp = -1
		for k in xrange(GC.getNumImprovementInfos()):
			if GC.getImprovementInfo(k).isImprovementBonusTrade(iB):
				imp = k
				break
	if imp >= 0:
		q.setImprovementType(imp)
	iR = T("ROUTE_ROAD")
	if iR < 0:
		iR = 0
	q.setRouteType(iR)
	BK["rh_route"] = iR
	impName = "NONE"
	if imp >= 0:
		impName = GC.getImprovementInfo(imp).getType()
	return "bauxite ore, %s, %s" % (impName, GC.getRouteInfo(iR).getType())


def tundraPlot(q):
	q.setTerrainType(T("TERRAIN_TUNDRA"), True, True)
	return "tundra"


def plainPlot(q):
	return "left as it is"


def rhSetup():
	if want("RH4"):
		rhPlayer("ALU", ["TECH_HZ_ALUMINUM_SMELTING", "TECH_TRADE"], ["TECH_INDUSTRIALISM"])
		rhPlayer("IND", ["TECH_INDUSTRIALISM"], ["TECH_HZ_ALUMINUM_SMELTING"])
		for tag in ("ALU", "IND"):
			c = rhCity(tag, 0, bauxitePlot)
			if c is not None:
				c.plot().setRouteType(BK["rh_route"])
	if want("RH5"):
		rhPlayer("CON", ["TECH_HZ_CONSERVATION_BIOLOGY"], [])
		rhCity("CON", 8, tundraPlot)
		rhPlayer("CAR", ["TECH_HZ_CARAVAN_TRADE", "TECH_TRADE"], [])
		rhCity("CAR", 0, plainPlot)
		iG = rhPlayer("GEN", ["TECH_HZ_GENERATION_SHIPS"], [])
		if iG >= 0:
			c = spaceCity("C:MAPCATEGORY_CISLUNAR", ["TERRAIN_CISLUNAR_SPACE"], iG)
			if c is not None:
				BK["rhc"]["GEN"] = (c.getID(), -1, -1)


def rhCityOf(tag):
	iP = BK["rh"].get(tag, -1)
	if iP < 0 or not BK["rhc"].has_key(tag):
		return None, None, None
	pl = GC.getPlayer(iP)
	return iP, pl, pl.getCity(BK["rhc"][tag][0])


def rh4():
	iB = T("BONUS_BAUXITE_ORE")
	# the third link is a resource provider the engine builds by itself in the city's turn (bAutoBuild: canConstruct
	# ignoring the cost, CvCity::doAutobuild); its only requirement is the smelter, which the chain must have put there
	chain = (("BUILDING_MINE_BAUXITE", "", False), ("BUILDING_SMELTER_ALUMINUM", "", False),
		("BUILDING_RESOURCES_ALUMINUM_INGOTS", "BONUS_ALUMINUM_INGOTS", True), ("BUILDING_SMITH_ALUMINUM", "BONUS_ALUMINUM_WARES", False))
	hold = ("BONUS_BAUXITE_ORE", "BONUS_ALUMINUM_INGOTS", "BONUS_ALUMINUM_WARES")
	left = BK["rh"].get("ALU_left", [])
	check("RH4", not left, "Aluminum Smelting does not need Industrialism: a player can own the first without the second %s" % left)
	if BK["rh"].get("IND_left"):
		note("RH4", "in the new tree Industrialism needs Aluminum Smelting (directly or not): a player with Industrialism and without Aluminum Smelting "
			"exists only in a save from before round 7 - the test gives that player every other prerequisite")
	for tag, bOpen in (("ALU", True), ("IND", False)):
		iP, pl, c = rhCityOf(tag)
		if c is None:
			bad("RH4", "%s: no test player / city" % tag)
			continue
		team = GC.getTeam(pl.getTeam())
		q = GC.getMap().plot(BK["rhc"][tag][1], BK["rhc"][tag][2])
		who = "player %d (Aluminum Smelting %s, Industrialism %s)" % (iP, team.isHasTech(T("TECH_HZ_ALUMINUM_SMELTING")), team.isHasTech(T("TECH_INDUSTRIALISM")))
		seen = q.getBonusType(pl.getTeam())
		check("RH4", (seen == iB) == bOpen, "%s: its bauxite plot answers getBonusType(team) = %d (bauxite is %d; without a team: %d)" % (who, seen, iB, q.getBonusType(-1)))
		has = c.hasBonus(iB)
		check("RH4", has == bOpen, "%s: %s with a mine and a road on the bauxite plot next to it: hasBonus(BAUXITE_ORE) %s (count %d; plot owner %d, "
			"improvement %d, route %d)" % (who, cname(c), has, c.getNumBonuses(iB), q.getOwner(), q.getImprovementType(), q.getRouteType()))
		undo = []
		try:
			for bt, gives, bAuto in chain:
				i = T(bt)
				r = rowOf("X", bt)
				if i < 0 or r is None:
					bad("RH4", "%s: not in the game / not in the lists" % bt)
					continue
				notes = []
				if bAuto:
					can = c.canConstruct(i, True, False, True)
					notes.append("nothing: built by the engine itself once a smelter stands - canConstruct ignoring the cost")
				else:
					prepRow(c, i, r[3], undo, notes, hold)
					can = c.canConstruct(i, True, False, False)
				check("RH4", can == bOpen, "%s: %s buildable %s (prepared: %s)" % (who, short(bt), can, "; ".join(notes) or "-"))
				if bOpen and not can:
					whyNot(c, i, r[3], "RH4")
				if can:
					c.changeHasBuilding(i, True)
					undo.append(("b", iP, c.getID(), i))
					if gives:
						check("RH4", c.hasBonus(T(gives)), "%s: with %s built the city has %s: %s (count %d)" % (who, short(bt), short(gives),
							c.hasBonus(T(gives)), c.getNumBonuses(T(gives))))
		finally:
			undoAll(undo)
	# the two other resources of the thread: counted with the new technology only
	iP, pl, c = rhCityOf("ALU")
	if c is not None:
		team = GC.getTeam(pl.getTeam())
		for bname_, tname_ in (("BONUS_VULCANIZED_RUBBER", "TECH_HZ_VULCANIZATION"), ("BONUS_CLAYTRONIC_ATOMS", "TECH_HZ_PROGRAMMABLE_MATTER")):
			b = T(bname_)
			t = T(tname_)
			if b < 0 or t < 0:
				bad("RH4", "%s / %s not in the game" % (bname_, tname_))
				continue
			had = team.isHasTech(t)
			if had:
				team.setHasTech(t, False, iP, False, False)
			c.changeFreeBonus(b, 1)
			no = c.hasBonus(b)
			team.setHasTech(t, True, iP, False, False)
			yes = c.hasBonus(b)
			if not had:
				team.setHasTech(t, False, iP, False, False)
			c.changeFreeBonus(b, -1)
			check("RH4", (not no) and yes, "%s handed to a city: counted without %s: %s, with it: %s" % (short(bname_), short(tname_), no, yes))


def rh5():
	# (a) Svalbard Global Seed Vault and the Conservation legacy, both at Conservation Biology
	iP, pl, c = rhCityOf("CON")
	if c is None:
		bad("RH5", "CON: no test player / city")
	else:
		team = GC.getTeam(pl.getTeam())
		t = T("TECH_HZ_CONSERVATION_BIOLOGY")
		for bt in ("BUILDING_SVALBARD_GLOBAL_SEED_VAULT", "BUILDING_HZ_LEGACY_CONSERVATION"):
			i = T(bt)
			r = rowOf("X", bt)
			if i < 0 or r is None:
				bad("RH5", "%s: not in the game / not in the lists" % bt)
				continue
			undo = []
			notes = []
			try:
				prepRow(c, i, r[3], undo, notes)
				yes = c.canConstruct(i, True, False, False)
				if not yes:
					whyNot(c, i, r[3], "RH5")
				team.setHasTech(t, False, iP, False, False)
				no = c.canConstruct(i, True, False, False)
				team.setHasTech(t, True, iP, False, False)
			finally:
				undoAll(undo)
			check("RH5", yes and not no, "%s for a player with Conservation Biology and its prerequisites (%d technologies): buildable %s; the same "
				"without that one technology: %s (prepared: %s)" % (short(bt), techCounts(pl.getTeam())[0], yes, no, "; ".join(notes) or "-"))
	# (b) the Worldship Yard and the two worldships, all at Generation Ships
	iP, pl, c = rhCityOf("GEN")
	if c is None:
		bad("RH5", "GEN: no test player / city in cislunar space")
	else:
		team = GC.getTeam(pl.getTeam())
		t = T("TECH_HZ_GENERATION_SHIPS")
		yi = T("BUILDING_HZ_WORLDSHIP_YARD")
		r = rowOf("X", "BUILDING_HZ_WORLDSHIP_YARD")
		undo = []
		notes = []
		try:
			prepRow(c, yi, r[3], undo, notes)
			yes = c.canConstruct(yi, True, False, False)
			if not yes:
				whyNot(c, yi, r[3], "RH5")
			team.setHasTech(t, False, iP, False, False)
			no = c.canConstruct(yi, True, False, False)
			team.setHasTech(t, True, iP, False, False)
			check("RH5", yes and not no, "WORLDSHIP_YARD for a player with Generation Ships and its prerequisites (%d technologies) in %s: buildable %s; "
				"without that one technology: %s (prepared: %s)" % (techCounts(pl.getTeam())[0], cname(c), yes, no, "; ".join(notes) or "-"))
			c.changeHasBuilding(yi, True)
			undo.append(("b", iP, c.getID(), yi))
			for ut in ("UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI", "UNIT_HZ_WORLDSHIP_BARNARDS_STAR"):
				ui = T(ut)
				if ui < 0:
					bad("RH5", "%s is not in the game" % ut)
					continue
				withAll = c.canTrain(UnitTypes(ui), False, False, False, False)
				c.changeHasBuilding(yi, False)
				noYard = c.canTrain(UnitTypes(ui), False, False, False, False)
				team.setHasTech(t, False, iP, False, False)
				c.changeHasBuilding(yi, True)		# a building change also empties the city's can-train cache
				noTech = c.canTrain(UnitTypes(ui), False, False, False, False)
				team.setHasTech(t, True, iP, False, False)
				c.changeHasBuilding(yi, False)
				c.changeHasBuilding(yi, True)
				again = c.canTrain(UnitTypes(ui), False, False, False, False)
				check("RH5", withAll and (not noYard) and (not noTech) and again, "%s: trainable with the yard and Generation Ships %s; without the yard %s; "
					"with the yard, without the technology %s; with both again %s" % (short(ut), withAll, noYard, noTech, again))
		finally:
			undoAll(undo)
	# (c) Food Caravan and Supply Caravan need the Caravan Post, which now comes with Caravan Trade
	iP, pl, c = rhCityOf("CAR")
	if c is None:
		bad("RH5", "CAR: no test player / city for the caravans")
		return
	team = GC.getTeam(pl.getTeam())
	tCar = T("TECH_HZ_CARAVAN_TRADE")
	iPost = T("BUILDING_CARAVAN_POST")
	r = rowOf("X", "BUILDING_CARAVAN_POST")
	units = [u for u in ("UNIT_FOOD_CARAVAN", "UNIT_TRADE_CARAVAN") if T(u) >= 0]
	had = team.isHasTech(tCar)
	if had:
		team.setHasTech(tCar, False, iP, False, False)
	undo = []
	notes = []
	try:
		prepRow(c, iPost, r[3], undo, notes)
		own = [team.isHasTech(GC.getUnitInfo(T(u)).getPrereqAndTech()) for u in units]
		obsK = []
		for u in units:
			ru = rowOf("XU", u)
			if ru is not None and ru[3].get("obs") and T(ru[3]["obs"]) >= 0 and team.isHasTech(T(ru[3]["obs"])):
				obsK.append("%s is obsolete with %s, which this player knows" % (short(u), short(ru[3]["obs"])))
		postNo = c.canConstruct(iPost, True, False, False)
		trainNo = [c.canTrain(UnitTypes(T(u)), False, False, False, False) for u in units]
		team.setHasTech(tCar, True, iP, False, False)
		postYes = c.canConstruct(iPost, True, False, False)
		if not postYes:
			whyNot(c, iPost, r[3], "RH5")
		c.changeHasBuilding(iPost, True)
		undo.append(("b", iP, c.getID(), iPost))
		trainYes = [c.canTrain(UnitTypes(T(u)), False, False, False, False) for u in units]
	finally:
		undoAll(undo)
		if not had and team.isHasTech(tCar):
			team.setHasTech(tCar, False, iP, False, False)
	good = len(units) == 2 and (not postNo) and postYes and not [x for x in own if not x] and not [x for x in trainNo if x] and not [x for x in trainYes if not x]
	check("RH5", good, "the caravans %s: their own technologies known %s; without Caravan Trade the Caravan Post is buildable %s and they are trainable %s; "
		"with Caravan Trade the post is buildable %s, and with the post standing they are trainable %s (prepared: %s) %s" % ([short(u) for u in units], own,
		postNo, trainNo, postYes, trainYes, "; ".join(notes) or "-", obsK))


execfile(os.path.join(os.path.dirname(cfg["scenario"]), "firmament_extra.py"), globals())
