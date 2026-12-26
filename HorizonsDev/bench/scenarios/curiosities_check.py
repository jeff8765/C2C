# Scenario for the bench hook (Python 2.4, runs inside the game): functional test of round 4 "Curiosities".
# Needs cfg key scn_r4_lists = the file written by make_r4_lists.py (every round-4 building, unit and trigger with its
# era and the conditions to set up). Lines start with R4. Errors show as HOOKERROR + traceback.
#   Stage by stage (era by era), with the technologies of that era granted:
#     B  every building of that era: can the right city build it (after its in-city prerequisites are placed), and
#        what changes in the city when it is given
#     T  every event trigger of that era: conditions are set up (required building, population, plot), the trigger
#        is fired, and the chosen event (the AI player chooses) and its visible effects are reported
#   At the end (every technology but the last):
#     U  every unit: can it be trained; Perform at home; Perform abroad (another civilization's city); ceilings
from CvPythonExtensions import *
GC = CyGlobalContext()
ST = {}


def T(s):
	return GC.getInfoTypeForString(s)


def readLists():
	rows = []
	for line in open(cfg["scn_r4_lists"]).read().split("\n"):
		if not line.strip():
			continue
		parts = line.split("\t")
		d = {}
		if len(parts) > 3:
			for kv in parts[3].split(";"):
				if kv.find("=") > 0:
					k, v = kv.split("=", 1)
					d[k] = v
		rows.append((parts[0], parts[1], int(parts[2]), d))
	return rows


def lst(d, k):
	v = d.get(k, "")
	if not v:
		return []
	return v.split(",")


def num(d, k):
	try:
		return int(d.get(k, "0") or 0)
	except:
		return 0


KEYS = ("pop", "happy", "unhappy", "health", "sick", "food", "prod", "com", "gold", "res", "cul", "esp", "culture", "free", "htimer", "nb")


def snap(c, iPlayer):
	return {"pop": c.getPopulation(), "happy": c.happyLevel(), "unhappy": c.unhappyLevel(0), "health": c.goodHealth(),
		"sick": c.badHealth(False), "food": c.getYieldRate(0), "prod": c.getYieldRate(1), "com": c.getYieldRate(2),
		"gold": c.getCommerceRate(0), "res": c.getCommerceRate(1), "cul": c.getCommerceRate(2), "esp": c.getCommerceRate(3),
		"culture": c.getCulture(iPlayer), "free": c.totalFreeSpecialists(), "htimer": c.getHappinessTimer(), "nb": c.getNumBuildings()}


def diff(a, b):
	out = []
	for k in KEYS:
		if a[k] != b[k]:
			out.append("%s %+d" % (k, b[k] - a[k]))
	if not out:
		return "no visible change"
	return ", ".join(out)


def give(city, names):
	done = []
	for s in names:
		i = T(s)
		if i >= 0 and not city.hasBuilding(i):
			city.changeHasBuilding(i, True)
			done.append(s.replace("BUILDING_", ""))
	return done


def grantUpTo(team, iPlayer, E):
	iCap = T("TECH_KARDASHEV_ASCENSION")
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		info = GC.getTechInfo(i)
		if i == iCap or info.isDisable() or info.getEra() > E:
			continue
		if not team.isHasTech(i):
			team.setHasTech(i, True, iPlayer, False, False)
			n += 1
	return n


def earthPlot(avoid):
	MAP = GC.getMap()
	for i in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(i)
		if p.isWater() or p.isCity() or p.isPeak() or p.getOwner() != -1:
			continue
		if GC.getTerrainInfo(p.getTerrainType()).getType() not in ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH"):
			continue
		ok = 1
		for (x, y) in avoid:
			if abs(x - p.getX()) < 8 and abs(y - p.getY()) < 8:
				ok = 0
		near = 0
		for dx in xrange(-2, 3):
			for dy in xrange(-2, 3):
				q = MAP.plot(p.getX() + dx, p.getY() + dy)
				if q is not None and not q.isWater():
					near += 1
		if ok and near >= 20:
			return p
	return None


def spacePlot(terrain, avoid):
	MAP = GC.getMap()
	want = T(terrain)
	for i in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(i)
		if p.getTerrainType() != want or p.isCity() or p.getFeatureType() != -1:
			continue
		ok = 1
		for (x, y) in avoid:
			if abs(x - p.getX()) < 8 and abs(y - p.getY()) < 8:
				ok = 0
		if ok:
			return p
	return None


def preparePlot(cap, d):
	# a plot near the capital that meets the trigger's plot conditions
	MAP = GC.getMap()
	water = d.get("plottype", "") == "3"
	for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1), (2, 0), (0, 2), (-2, 0), (0, -2)):
		p = MAP.plot(cap.getX() + dx, cap.getY() + dy)
		if p is None or p.isCity() or p.isWater() != water:
			continue
		if d.get("plottype", "") == "1" and not p.isHills():
			try:
				p.setPlotType(PlotTypes.PLOT_HILLS, True, True)
			except:
				pass
		if lst(d, "terr"):
			p.setTerrainType(T(lst(d, "terr")[0]), True, True)
		if lst(d, "feat"):
			p.setFeatureType(T(lst(d, "feat")[0]), 0)
		if lst(d, "imp"):
			p.setImprovementType(T(lst(d, "imp")[0]))
		if lst(d, "bon"):
			p.setBonusType(T(lst(d, "bon")[0]))
		if lst(d, "route"):
			p.setRouteType(T(lst(d, "route")[0]))
		return p
	return None


def testBuilding(row, pl, iPlayer):
	kind, ty, era, d = row
	i = T(ty)
	if i < 0:
		log("R4 B %s: NOT IN THE GAME" % ty)
		return
	cats = lst(d, "cats")
	city = pl.getCity(ST["cap"])
	where = "Earth capital"
	if cats and "MAPCATEGORY_EARTH" not in cats and "orb" in ST:
		city = pl.getCity(ST["orb"])
		where = "cislunar city"
		if "MAPCATEGORY_CISLUNAR" not in cats and "deep" in ST:
			city = pl.getCity(ST["deep"])
			where = "deep-space city"
	if city.hasBuilding(i) and "second" in ST:
		# already placed as another building's prerequisite: test in the second Earth city
		city = pl.getCity(ST["second"])
		where = "second Earth city"
	prep = give(city, lst(d, "incity") + lst(d, "orb")[:1] + lst(d, "amount"))
	for bn in lst(d, "bonus"):
		j = T(bn)
		if j >= 0 and not city.hasBonus(j):
			try:
				city.changeFreeBonus(j, 1)
				prep.append(bn)
			except:
				pass
	can = city.canConstruct(i, True, False, False)
	vis = city.canConstruct(i, False, True, False)
	if not can and where == "Earth capital" and "second" in ST:
		c2 = pl.getCity(ST["second"])
		give(c2, lst(d, "incity") + lst(d, "orb")[:1])
		if c2.canConstruct(i, True, False, False):
			prep.append("buildable in the second Earth city, which has %d World Wonders against the capital's %d" % (c2.getNumWorldWonders(), city.getNumWorldWonders()))
			can = True
	s0 = snap(city, iPlayer)
	city.changeHasBuilding(i, True)
	s1 = snap(city, iPlayer)
	note = ""
	if d.get("nocost") == "1" and can:
		note = " !!! an event-only building is constructible"
	if d.get("nocost") != "1" and not can:
		note = " !!! not buildable"
	log("R4 B %s [%s %s, era %d, %s] in the %s: buildable %s, listed %s (prepared: %s); given: active %s; %s%s" % (
		ty.replace("BUILDING_HZ_", ""), d.get("batch"), d.get("cls"), era, d.get("tech", "-"), where, can, vis, ",".join(prep) or "-",
		city.isActiveBuilding(i), diff(s0, s1), note))


def bonuses(cap):
	# resource on every plot within three plots of the capital
	MAP = GC.getMap()
	out = {}
	for dx in xrange(-3, 4):
		for dy in xrange(-3, 4):
			q = MAP.plot(cap.getX() + dx, cap.getY() + dy)
			if q is not None:
				out[(q.getX(), q.getY())] = q.getBonusType(-1)
	return out


def attitudes(pl, iPlayer):
	# what every other living civilization thinks of us (the AI's attitude value)
	out = {}
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		other = GC.getPlayer(iP)
		if iP != iPlayer and other.isAlive():
			try:
				out[iP] = other.AI_getAttitudeVal(iPlayer)
			except:
				out[iP] = other.AI_getAttitude(iPlayer)
	return out


def neighbour(pl, iPlayer, team):
	# a city of another civilization four plots from our capital, met and at peace, so that triggers that need a
	# neighbour sharing a border can fire
	MAP = GC.getMap()
	cap = pl.getCity(ST["cap"])
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		other = GC.getPlayer(iP)
		if iP == iPlayer or not other.isAlive():
			continue
		for dx, dy in ((4, 0), (-4, 0), (0, 4), (0, -4), (4, 4), (-4, -4)):
			q = MAP.plot(cap.getX() + dx, cap.getY() + dy)
			if q is None or q.isWater() or q.isCity() or q.isPeak():
				continue
			c = other.initCity(q.getX(), q.getY())
			c.setCulture(iP, 50000, True)
			team.meet(other.getTeam(), False)
			ST["neighbour"] = iP
			log("R4 neighbour: player %d city at (%d,%d); met %s, at war %s" % (iP, q.getX(), q.getY(), team.isHasMet(other.getTeam()), team.isAtWarWith(other.getTeam())))
			return
	log("R4 neighbour: none could be placed")


def testTrigger(row, pl, iPlayer):
	kind, ty, era, d = row
	i = T(ty)
	if i < 0:
		log("R4 T %s: NOT IN THE GAME" % ty)
		return
	cap = pl.getCity(ST["cap"])
	evs = []
	for e in lst(d, "events"):
		if T(e) >= 0:
			evs.append(T(e))
	prep = give(cap, lst(d, "bld")[:1])
	if cap.getPopulation() <= num(d, "minpop"):
		cap.setPopulation(num(d, "minpop") + 1)
	if pl.getGold() < num(d, "treasury") + 1000:
		pl.changeGold(num(d, "treasury") + 1000)
	for u in lst(d, "units")[:1]:
		if T(u) >= 0:
			pl.initUnit(T(u), cap.getX(), cap.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
			prep.append(u)
	p = None
	if num(d, "plots"):
		p = preparePlot(cap, d)
		if p is not None:
			prep.append("plot %d,%d" % (p.getX(), p.getY()))
	before = {}
	for e in evs:
		before[e] = pl.getEventOccured(e) is not None
	g0 = pl.getGold()
	n0 = pl.getNumUnits()
	s0 = snap(cap, iPlayer)
	b0 = bonuses(cap)
	att0 = attitudes(pl, iPlayer)
	how = "trigger"
	try:
		pl.trigger(i)
	except:
		fail("trigger %s" % ty)
	fired = [e for e in evs if not before[e] and pl.getEventOccured(e) is not None]
	if not fired:
		how = "initTriggeredData"
		x, y = -1, -1
		if p is not None:
			x, y = p.getX(), p.getY()
		try:
			pl.initTriggeredData(i, True, cap.getID(), x, y, -1, -1, -1, -1, -1, -1)
		except:
			fail("initTriggeredData %s" % ty)
		fired = [e for e in evs if not before[e] and pl.getEventOccured(e) is not None]
	s1 = snap(cap, iPlayer)
	names = [GC.getEventInfo(e).getType().replace("EVENT_HZ_", "") for e in fired]
	extra = ""
	b1 = bonuses(cap)
	for k in b1.keys():
		if b0.get(k) != b1[k]:
			old = "none"
			if b0.get(k, -1) >= 0:
				old = GC.getBonusInfo(b0[k]).getType()
			new = "none"
			if b1[k] >= 0:
				new = GC.getBonusInfo(b1[k]).getType()
			extra += "; resource on plot %d,%d: %s -> %s" % (k[0], k[1], old, new)
	att1 = attitudes(pl, iPlayer)
	for k in att1.keys():
		if att0.get(k) != att1[k]:
			extra += "; player %d attitude %s -> %s" % (k, att0.get(k), att1[k])
	log("R4 T %s [%s, era %d] (prepared: %s): %s -> chosen %s; gold %+d, units %+d; capital: %s%s" % (
		ty.replace("EVENTTRIGGER_HZ_", ""), d.get("batch"), era, ",".join(prep) or "-", how, names or "NOTHING FIRED",
		pl.getGold() - g0, pl.getNumUnits() - n0, diff(s0, s1), extra))


def perform(pl, iPlayer, iUnit, city, iM, tag, clear=True):
	if clear and city.getHappinessTimer() > 0:
		city.changeHappinessTimer(-city.getHappinessTimer())
	n0 = pl.getNumUnits()
	u = pl.initUnit(iUnit, city.getX(), city.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
	owner = GC.getPlayer(city.getOwner())
	s0 = snap(city, iPlayer)
	h0 = city.getCulture(city.getOwner())
	g0 = pl.getGold()
	a0 = -9
	if city.getOwner() != iPlayer:
		try:
			a0 = owner.AI_getAttitudeExtra(iPlayer)
		except:
			a0 = owner.AI_getAttitude(iPlayer)
	ok = u.getGroup().canStartMission(iM, -1, -1, city.plot(), False)
	if ok:
		u.getGroup().pushMission(MissionTypes(iM), -1, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, city.plot(), u)
	alive = pl.getNumUnits() > n0
	s1 = snap(city, iPlayer)
	att = ""
	if city.getOwner() != iPlayer:
		a1 = -9
		try:
			a1 = owner.AI_getAttitudeExtra(iPlayer)
		except:
			a1 = owner.AI_getAttitude(iPlayer)
		att = "; host attitude extra %d -> %d; host's own culture in the city %+d" % (a0, a1, city.getCulture(city.getOwner()) - h0)
	log("R4 U %s %s: canStartMission %s, unit still alive %s; our gold %+d; city: %s%s" % (
		GC.getUnitInfo(iUnit).getType().replace("UNIT_HZ_", ""), tag, ok, alive, pl.getGold() - g0, diff(s0, s1), att))
	return ok


def testUnits(rows, pl, iPlayer, team, era=None):
	iM = -1
	for i in xrange(GC.getNumMissionInfos()):
		ty = GC.getMissionInfo(i).getType()
		if ty.find("_HZ_") >= 0 and ty.find("PERFORM") >= 0:
			iM = i
	log("R4 U mission: %s" % iM)
	cap = pl.getCity(ST["cap"])
	host = None
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		other = GC.getPlayer(iP)
		if iP == iPlayer or not other.isAlive() or other.getNumCities() == 0:
			continue
		c = other.getCapitalCity()
		if c is not None:
			oteam = other.getTeam()
			team.meet(oteam, False)
			try:
				team.signOpenBorders(oteam)
			except:
				pass
			host = c
			log("R4 U host city: %s of player %d; met %s, open borders %s, at war %s" % (c.getName(), iP, team.isHasMet(oteam), team.isOpenBorders(oteam), team.isAtWarWith(oteam)))
			break
	for kind, ty, uera, d in rows:
		if kind != "U" or (era is not None and uera != era):
			continue
		i = T(ty)
		if i < 0:
			log("R4 U %s: NOT IN THE GAME" % ty)
			continue
		cats = lst(d, "cats")
		city = cap
		if cats and "MAPCATEGORY_EARTH" not in cats and "orb" in ST:
			city = pl.getCity(ST["orb"])
		prep = give(city, lst(d, "bld")[:1])
		log("R4 U %s [era %d, %s]: canTrain in %s %s (prepared: %s)" % (ty.replace("UNIT_HZ_", ""), uera, d.get("tech"), city.getName(), city.canTrain(UnitTypes(i), False, False, False, False), ",".join(prep) or "-"))
		perform(pl, iPlayer, i, city, iM, "at home")
		perform(pl, iPlayer, i, city, iM, "at home again, same turn", False)
		if host is not None and "MAPCATEGORY_EARTH" in (cats or ["MAPCATEGORY_EARTH"]):
			perform(pl, iPlayer, i, host, iM, "abroad")


def onStart():
	GAME = GC.getGame()
	iPlayer = GAME.getActivePlayer()
	pl = GC.getPlayer(iPlayer)
	team = GC.getTeam(pl.getTeam())
	rows = readLists()
	ST["rows"] = rows
	n = {}
	for r in rows:
		n[r[0]] = n.get(r[0], 0) + 1
	log("R4 lists: %s" % n)
	p = earthPlot([])
	c = pl.initCity(p.getX(), p.getY())
	c.setCulture(iPlayer, 1000000, True)
	c.setPopulation(25)
	ST["cap"] = c.getID()
	log("R4 capital at (%d,%d) on %s" % (p.getX(), p.getY(), GC.getTerrainInfo(p.getTerrainType()).getType()))
	q = spacePlot("TERRAIN_CISLUNAR_SPACE", [(p.getX(), p.getY())])
	if q is not None:
		o = pl.initCity(q.getX(), q.getY())
		o.setCulture(iPlayer, 1000000, True)
		if T("BUILDING_SPACE_COLONY_CISLUNAR") >= 0:
			o.changeHasBuilding(T("BUILDING_SPACE_COLONY_CISLUNAR"), True)
		o.setPopulation(60)
		ST["orb"] = o.getID()
		q2 = spacePlot("TERRAIN_INNER_SOLAR_SYSTEM", [(p.getX(), p.getY()), (q.getX(), q.getY())])
		if q2 is not None:
			dsc = pl.initCity(q2.getX(), q2.getY())
			dsc.setCulture(iPlayer, 1000000, True)
			if T("BUILDING_SPACE_COLONY_DEEP_SPACE") >= 0:
				dsc.changeHasBuilding(T("BUILDING_SPACE_COLONY_DEEP_SPACE"), True)
			dsc.setPopulation(60)
			ST["deep"] = dsc.getID()
	p2 = earthPlot([(p.getX(), p.getY())])
	if p2 is not None:
		c2 = pl.initCity(p2.getX(), p2.getY())
		c2.setCulture(iPlayer, 100000, True)
		c2.setPopulation(15)
		ST["second"] = c2.getID()
	try:
		neighbour(pl, iPlayer, team)
	except:
		fail("neighbour")
	eras = []
	for r in rows:
		if r[2] not in eras:
			eras.append(r[2])
	eras.sort()
	for E in xrange(0, max(eras) + 1):
		k = grantUpTo(team, iPlayer, E)
		log("R4 stage: era %d (%s), %d techs granted" % (E, GC.getEraInfo(E).getType(), k))
		for row in rows:
			if row[0] == "B" and row[2] == E:
				try:
					testBuilding(row, pl, iPlayer)
				except:
					fail("B " + row[1])
		for row in rows:
			if row[0] == "T" and row[2] == E:
				try:
					testTrigger(row, pl, iPlayer)
				except:
					fail("T " + row[1])
		try:
			testUnits(rows, pl, iPlayer, team, E)
		except:
			fail("U era %d" % E)
	grantUpTo(team, iPlayer, 99)


def onTurn(iTurn):
	pass
