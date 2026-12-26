# Scenario for the bench hook (Python 2.4): round 8 "Crescendo" INSTALLED - Part 2, Stage 1.6: one of each new kind,
# new game (bench.py run, C2C_Sol Duel, AI play).  Results: bench\CRESCENDO_TESTS.md.
#   setup (turn 0): player 0 gets every technology but the capstone and one religion's founding technology; cities on
#   Earth (capital, earth2), in space (inner, cislunar) and on Mars; player 1 gets a city and the eight espionage
#   missions' technologies.
#   turn 1: every new unit combat (train / move / upgrade), every new promotion line (first two levels), a capstone's
#   tradition promotion on a unit trained in its city, a JA project, the specialists forced, a corporation founded
#   and spread, the religion founded by its technology, workers sent to build a new improvement and a new route,
#   spies of player 1 placed in a city of player 0.
#   turn 2: specialists counted, the religion spread by a missionary + its building, the corporation at 20 and 340
#   citizens, the espionage missions executed, Preparedness read (notes_YP P2) and walked through its levels
#   (P4, P5, P5b, P8) on the following turns; workers checked every turn.
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "tapestry_lib.py"), globals())
execfile(os.path.join(_D, "crescendo_lib.py"), globals())
import HzCrescendoData as DD
PK = {"turns": cfgInt("scn_turns", 14), "t0": None, "done": 0, "seen": [], "cities": {}, "rel": -1, "relTech": -1, "spies": [],
	"work": [], "prep": {}, "prepLog": [], "spec": {}, "corp": -1, "warden": None}
RELIGION = cfg.get("scn_religion", "RELIGION_HZ_MITHRAISM")
CORP = cfg.get("scn_corp", "CORPORATION_HZ_SUNWARD_POWER")
CORP_HQ = cfg.get("scn_corphq", "BUILDING_HZ_HQ_SUNWARD_POWER")
CORP_TGT = cfg.get("scn_corptgt", "earth2")
CAPSTONE = ("BUILDING_HZ_CAPSTONE_ARENA", "PROMOTION_HZ_TRADITION_ARENA")
LEVELS = ["BUILDING_HZ_PREPAREDNESS_EXPOSED", "BUILDING_HZ_PREPAREDNESS_UNREADY", "BUILDING_HZ_PREPAREDNESS_WATCHFUL",
	"BUILDING_HZ_PREPAREDNESS_PREPARED", "BUILDING_HZ_PREPAREDNESS_STEADFAST", "BUILDING_HZ_PREPAREDNESS_RESILIENT",
	"BUILDING_HZ_PREPAREDNESS_UNSHAKABLE"]
WALK = [350, -1000, 0, 150, 700, 1200, 2500, -200]


def plotOf(terrains, avoid):
	ids = [T(t) for t in terrains]
	MAP = GC.getMap()
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getTerrainType() in ids and not p.isCity() and not p.isWater() and p.getOwner() == -1:
			far = True
			for a in avoid:
				if max(abs(a[0] - p.getX()), abs(a[1] - p.getY())) < 4:
					far = False
			if far:
				return p
	return None


def mk(iP, p, pop, tag, bCap):
	c = newCity(GC.getPlayer(iP), iP, p.getX(), p.getY(), pop, bCap)
	c.setCulture(iP, 50000000, True)
	PK["cities"][tag] = (iP, p.getX(), p.getY())
	return c


def city(tag):
	"""the city on the plot the test founded it on (r8p2_kinds: CyPlayer.getCity(id) gave None for two of them in turn 2)"""
	if not PK["cities"].has_key(tag):
		return None
	iP, x, y = PK["cities"][tag]
	p = GC.getMap().plot(x, y)
	if not p.isCity():
		return None
	c = p.getPlotCity()
	if c.getOwner() != iP and not PK.has_key("owner_" + tag):
		PK["owner_" + tag] = 1
		note("CITY", "%s (%s) now belongs to player %d" % (tag, asc(c.getName()), c.getOwner()))
	return c


def canTrain(c, u):
	return c.canTrain(UnitTypes(u), False, False, False, False)


def plotUnits(p):
	out = {}
	for i in xrange(p.getNumUnits()):
		u = p.getUnit(i)
		out[u.getID()] = u
	return out


def train(c, iUnit):
	"""the city trains the unit through its queue (CvCity::popOrder: free promotions / experience as in play); the new unit or None"""
	p = c.plot()
	before = plotUnits(p)
	c.clearOrderQueue()
	c.pushOrder(OrderTypes.ORDER_TRAIN, iUnit, -1, False, False, False, True)
	c.popOrder(0, True, False)
	for k, u in plotUnits(p).items():
		if not before.has_key(k) and u.getUnitType() == iUnit:
			return u
	return None


def spawn(iP, iUnit, p):
	return GC.getPlayer(iP).initUnit(iUnit, p.getX(), p.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)


def ucUnits(uc):
	"""unit types that carry the unit combat, as their main one or as a sub-combat (the new ones are all sub-combats)"""
	e = UnitCombatTypes(uc)
	return [u for u in xrange(GC.getNumUnitInfos()) if GC.getUnitInfo(u).getUnitCombatType() == uc or GC.getUnitInfo(u).hasUnitCombat(e)]


def setup():
	pl = GC.getPlayer(0)
	team = GC.getTeam(pl.getTeam())
	iCap = T("TECH_KARDASHEV_ASCENSION")
	iRel = T(RELIGION)
	PK["rel"] = iRel
	PK["relTech"] = GC.getReligionInfo(iRel).getTechPrereq()
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		if i != iCap and i != PK["relTech"] and not GC.getTechInfo(i).isDisable() and not team.isHasTech(i):
			team.setHasTech(i, True, 0, False, False)
			n += 1
	taken = startCities()
	sp = pl.getStartingPlot()
	mk(0, sp, 40, "capital", True)
	taken.append((sp.getX(), sp.getY()))
	got = []
	for tag, terr, pop in (("earth2", ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH"), 20), ("inner", ("TERRAIN_INNER_SOLAR_SYSTEM",), 20),
			("cislunar", ("TERRAIN_CISLUNAR_SPACE",), 20), ("mars", DD.MARS_TERRAINS, 20)):
		p = plotOf(terr, taken)
		if p is not None:
			mk(0, p, pop, tag, False)
			taken.append((p.getX(), p.getY()))
			got.append("%s (%s)" % (tag, GC.getTerrainInfo(p.getTerrainType()).getType()))
	p1 = GC.getPlayer(1)
	if p1.getNumCities() == 0:
		p = plotOf(("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH", "TERRAIN_SCRUB"), taken)
		mk(1, p, 12, "p1", True)
	else:
		c1 = p1.getCapitalCity()
		PK["cities"]["p1"] = (1, c1.getX(), c1.getY())
	# three more small cities of player 1: the espionage targets (one city per mission)
	for tag in ("p1b", "p1c", "p1d", "p1e", "p1f", "p1g", "p1h"):	# one city per mission (r8p3_kinds2: Black Propaganda shared Sow Dissension's city)
		p = plotOf(("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH", "TERRAIN_SCRUB"), taken)
		if p is not None:
			mk(1, p, 6, tag, False)
			taken.append((p.getX(), p.getY()))
	t1 = GC.getTeam(p1.getTeam())
	mt = []
	for m in xrange(GC.getNumEspionageMissionInfos()):
		info = GC.getEspionageMissionInfo(m)
		if info.getType().startswith("ESPIONAGEMISSION_HZ_") and info.getTechPrereq() >= 0 and not t1.isHasTech(info.getTechPrereq()):
			t1.setHasTech(info.getTechPrereq(), True, 1, False, False)
			mt.append(GC.getTechInfo(info.getTechPrereq()).getType())
	team.meet(p1.getTeam(), False)
	pl.setGold(100000000)
	p1.setGold(100000000)
	note("SETUP", "player 0: %d technologies (not the capstone, not %s which founds %s); cities: capital + %s; player 1 city %s; player 1 given %s" % (n,
		PK["relTech"] >= 0 and GC.getTechInfo(PK["relTech"]).getType() or "-", RELIGION, got, asc(city("p1").getName()), mt))


# ---- unit combats, promotion lines, tradition ----
def unitCombats():
	pl = GC.getPlayer(0)
	cities = [city(t) for t in ("capital", "earth2", "inner", "cislunar", "mars") if city(t) is not None]
	rows = []
	PK["pool"] = []
	for uc in xrange(GC.getNumUnitCombatInfos()):
		ty = GC.getUnitCombatInfo(uc).getType()
		if not ty.startswith("UNITCOMBAT_HZ_"):
			continue
		units = ucUnits(uc)
		tr = None
		for u in units:
			for c in cities:
				if canTrain(c, u):
					tr = (u, c)
					break
			if tr is not None:
				break
		r = {"uc": ty, "n": len(units), "trained": None, "moved": None, "upgraded": None}
		unit = None
		if tr is not None:
			unit = train(tr[1], tr[0])
			if unit is not None:
				r["trained"] = "%s in %s, has the combat %s" % (GC.getUnitInfo(tr[0]).getType(), asc(tr[1].getName()), unit.isHasUnitCombat(uc))
		if unit is None and units:
			c = cities[0]
			if ty.find("SPACE") >= 0:
				c = city("inner") or c
			unit = spawn(0, units[-1], c.plot())
			r["trained"] = "NOT trainable in any city (%d unit types) - %s placed" % (len(units), GC.getUnitInfo(units[-1]).getType())
		if unit is not None:
			# moved later, in player 0's active turn (CvSelectionGroup::startMission refuses a mission when the owner's turn is not
			# active, CvSelectionGroup.cpp 1224 - BeginGameTurn is outside every player's turn)
			PK["pool"].append(unit)
			PK.setdefault("moveList", []).append((r, unit))
		# upgrade: a unit type of this combat with an upgrade target, placed in a city and upgraded
		for u in units:
			info = GC.getUnitInfo(u)
			if info.getNumUnitUpgrades() <= 0:
				continue
			c = cities[0]
			if ty.find("SPACE") >= 0:
				c = city("inner") or c
			v = spawn(0, u, c.plot())
			before = plotUnits(c.plot())
			done = None
			for i in xrange(info.getNumUnitUpgrades()):
				t = info.getUnitUpgrade(i)
				if v.canUpgrade(t, False):
					v.doCommand(CommandTypes.COMMAND_UPGRADE, t, -1)
					for kk, w in plotUnits(c.plot()).items():
						if not before.has_key(kk) and w.getUnitType() == t:
							done = "%s -> %s" % (info.getType(), GC.getUnitInfo(t).getType())
					break
			if done is None:
				done = "%s: no possible target now (%s)" % (info.getType(), [GC.getUnitInfo(info.getUnitUpgrade(i)).getType() for i in xrange(info.getNumUnitUpgrades())])
				if not v.isDead():
					v.kill(False, -1)
			r["upgraded"] = done
			break
		rows.append(r)
	PK["ucRows"] = rows


def moves():
	MAP = GC.getMap()
	for r, unit in PK.get("moveList", []):
		if unit.isDead():
			continue
		p0 = (unit.getX(), unit.getY())
		# r8p2_kinds5: two units did not move to any neighbour - plots two away too
		for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1), (2, 0), (0, 2), (-2, 0), (0, -2), (2, 2), (-2, -2)):
			q = MAP.plot(p0[0] + dx, p0[1] + dy)
			if q is None or q.isCity():
				continue
			unit.getGroup().pushMission(MissionTypes.MISSION_MOVE_TO, q.getX(), q.getY(), 0, False, True, MissionAITypes.NO_MISSIONAI, q, unit)
			if (unit.getX(), unit.getY()) != p0:
				r["moved"] = "to %d,%d (%s)" % (unit.getX(), unit.getY(), GC.getTerrainInfo(q.getTerrainType()).getType())
				break
	rows = PK.get("ucRows", [])
	for r in rows:
		note("UNITCOMBAT", "%s (%d unit types): trained %s; moved %s; upgrade %s" % (r["uc"], r["n"], r["trained"], r["moved"], r["upgraded"]))
	withUnits = [r for r in rows if r["n"] > 0]
	tr = [r for r in withUnits if r["trained"] and not r["trained"].startswith("NOT")]
	mv = [r for r in withUnits if r["moved"]]
	check("UNITCOMBAT", withUnits and len(mv) == len(withUnits), "%d new unit combats carried by unit types (%d carried by none: %s): %d trained in a "
		"test city, %d moved; not moved: %s" % (len(withUnits), len(rows) - len(withUnits), [r["uc"].replace("UNITCOMBAT_HZ_", "") for r in rows if
		r["n"] == 0], len(tr), len(mv), [r["uc"] for r in withUnits if not r["moved"]] or "none"))


def promotionLines():
	pl = GC.getPlayer(0)
	cap = city("capital")
	rows = []
	for line in xrange(GC.getNumPromotionLineInfos()):
		lty = GC.getPromotionLineInfo(line).getType()
		if not lty.startswith("PROMOTIONLINE_HZ_"):
			continue
		promos = [p for p in xrange(GC.getNumPromotionInfos()) if GC.getPromotionInfo(p).getPromotionLine() == line]
		promos.sort(lambda a, b: cmp(GC.getPromotionInfo(a).getType(), GC.getPromotionInfo(b).getType()))
		if not promos:
			rows.append([lty, "no promotion in the line", []])
			continue
		p1 = promos[0]
		unit = None
		for u in PK["pool"]:
			if not u.isDead() and u.canAcquirePromotion(p1):
				unit = u
				break
		if unit is None:
			# a unit of the first unit combat the promotion names
			for uc in xrange(GC.getNumUnitCombatInfos()):
				if GC.getPromotionInfo(p1).getUnitCombat(uc):
					us = ucUnits(uc)
					if us:
						c = cap
						if GC.getUnitCombatInfo(uc).getType().find("SPACE") >= 0:
							c = city("inner") or cap
						v = spawn(0, us[-1], c.plot())
						if v.canAcquirePromotion(p1):
							unit = v
							PK["pool"].append(v)
							break
						v.kill(False, -1)
		if unit is None:
			rows.append([lty, "no unit at hand can acquire %s" % GC.getPromotionInfo(p1).getType(), []])
			continue
		rows.append([lty, GC.getUnitInfo(unit.getUnitType()).getType(), [], unit, promos[:2]])
	PK["promoRows"] = rows


def promotions():
	"""in player 0's active turn: experience, then COMMAND_PROMOTION for the line's first two levels"""
	rows = []
	for r in PK.get("promoRows", []):
		if len(r) == 5:
			unit, promos = r[3], r[4]
			got = []
			for p in promos:
				if unit.isDead():
					break
				unit.changeExperience(100000, -1, False, False, False)
				# CvUnit::canPromote needs the promotion-ready flag (CvUnit.cpp 11311), which the engine sets only at certain moments
				unit.setPromotionReady(True)
				unit.doCommand(CommandTypes.COMMAND_PROMOTION, p, -1)
				got.append((GC.getPromotionInfo(p).getType().replace("PROMOTION_HZ_", ""), unit.isHasPromotion(p)))
			rows.append((r[0], r[1], got))
		else:
			rows.append(tuple(r))
	for r in rows:
		note("PROMOLINE", "%s: %s %s" % r)
	okRows = [r for r in rows if r[2] and r[2][0][1]]
	check("PROMOLINE", len(okRows) == len(rows), "%d new promotion lines: the first level taken by a unit in %d (second level too in %d); not: %s" % (
		len(rows), len(okRows), len([r for r in rows if len(r[2]) > 1 and r[2][1][1]]), [r[0] + ": " + r[1] for r in rows if r not in okRows] or "none"))


def tradition():
	b, pr = T(CAPSTONE[0]), T(CAPSTONE[1])
	cap = city("capital")
	other = city("earth2")
	cands = []
	for u in xrange(GC.getNumUnitInfos()):
		info = GC.getUnitInfo(u)
		if info.getUnitCombatType() >= 0 and GC.getPromotionInfo(pr).getUnitCombat(info.getUnitCombatType()) and canTrain(cap, u):
			cands.append(u)
	if not cands:
		bad("TRADITION", "no unit of the tradition's unit combats can be trained in the capital")
		return
	u0 = cands[-1]
	w = train(other, u0)
	cap.changeHasBuilding(b, True)
	v = train(cap, u0)
	check("TRADITION", v is not None and v.isHasPromotion(pr) and w is not None and not w.isHasPromotion(pr), "%s in the capital: a %s trained there "
		"has %s: %s; one trained in a city without it: %s" % (CAPSTONE[0], GC.getUnitInfo(u0).getType(), CAPSTONE[1], v is not None and v.isHasPromotion(pr),
		w is not None and w.isHasPromotion(pr)))


def project():
	pl = GC.getPlayer(0)
	team = GC.getTeam(pl.getTeam())
	ja = [p for p in xrange(GC.getNumProjectInfos()) if GC.getProjectInfo(p).getType() in JA]
	can = []
	for p in ja:
		for c in pl.cities():
			if c.canCreate(p, False, False):
				can.append((p, c))
				break
	note("PROJECT", "%d JA projects, %d creatable now: %s" % (len(ja), len(can), [GC.getProjectInfo(p).getType() for p, c in can]))
	if not can:
		bad("PROJECT", "no JA project can be created by player 0 (all technologies but the capstone)")
		return
	p, c = can[0]
	n0 = team.getProjectCount(p)
	c.clearOrderQueue()
	c.pushOrder(OrderTypes.ORDER_CREATE, p, -1, False, False, False, True)
	c.popOrder(0, True, False)
	check("PROJECT", team.getProjectCount(p) == n0 + 1, "%s completed in %s through the queue: project count %d -> %d" % (GC.getProjectInfo(p).getType(),
		asc(c.getName()), n0, team.getProjectCount(p)))


JA = ("PROJECT_HZ_ASTRONOMICAL_DIARIES", "PROJECT_HZ_CENSUS_OF_MARINE_LIFE", "PROJECT_HZ_CORPUS_JURIS_CIVILIS", "PROJECT_HZ_EVENT_HORIZON_TELESCOPE",
	"PROJECT_HZ_FISH_SCALE_REGISTERS", "PROJECT_HZ_GAIA_STAR_SURVEY", "PROJECT_HZ_JULIAN_CALENDAR", "PROJECT_HZ_LAW_OF_THE_SEA",
	"PROJECT_HZ_MEASURE_OF_THE_EARTH", "PROJECT_HZ_MONTREAL_PROTOCOL", "PROJECT_HZ_PARIS_AGREEMENT", "PROJECT_HZ_POLIO_ERADICATION",
	"PROJECT_HZ_SQUARE_KILOMETRE_ARRAY", "PROJECT_HZ_XIPING_STONE_CLASSICS")


# ---- specialists ----
def specialists1():
	c = city("capital")
	for s in ("SPECIALIST_HZ_ATHLETE", "SPECIALIST_HZ_ENVOY", "SPECIALIST_HZ_WARDEN"):
		i = T(s)
		gave = None
		if not c.isSpecialistValid(i, 1):
			for b in xrange(GC.getNumBuildingInfos()):
				if GC.getBuildingInfo(b).getSpecialistCount(i) > 0 and not c.hasBuilding(b):
					c.changeHasBuilding(b, True)
					gave = GC.getBuildingInfo(b).getType()
					if c.isSpecialistValid(i, 1):
						break
		# an AI-run city ignores forced specialists (r8p2_kinds): one free specialist of the kind shows that it works
		com0 = [c.getCommerceRate(k) for k in xrange(CommerceTypes.NUM_COMMERCE_TYPES)]
		y0 = [c.getYieldRate(k) for k in xrange(YieldTypes.NUM_YIELD_TYPES)]
		c.changeFreeSpecialistCount(i, 1)
		com1 = [c.getCommerceRate(k) for k in xrange(CommerceTypes.NUM_COMMERCE_TYPES)]
		y1 = [c.getYieldRate(k) for k in xrange(YieldTypes.NUM_YIELD_TYPES)]
		PK["spec"][s] = (c.isSpecialistValid(i, 1), c.getMaxSpecialistCount(i), gave, [b - a for a, b in zip(com0, com1)], [b - a for a, b in zip(y0, y1)],
			c.getFreeSpecialistCount(i))


def specialists2():
	c = city("capital")
	for s, (valid, mx, gave, dc, dy) in [(k, v[:5]) for k, v in PK["spec"].items()]:
		i = T(s)
		check("SPECIALIST", valid and mx >= 1 and c.getFreeSpecialistCount(i) >= 1, "%s in %s: assignable %s (slots %d%s); one free specialist of "
			"the kind: commerce change %s, yield change %s at once" % (s, asc(c.getName()), valid, mx, gave and ", after giving " + gave or "", dc, dy))


# ---- religion ----
def religion1():
	iRel = PK["rel"]
	team = GC.getTeam(GC.getPlayer(0).getTeam())
	if PK["relTech"] >= 0:
		team.setHasTech(PK["relTech"], True, 0, True, False)
	GAME = GC.getGame()
	h = GAME.getHolyCity(iRel)
	note("RELIGION", "%s founding technology %s researched first by player 0: founded %s, holy city %s" % (RELIGION, PK["relTech"] >= 0 and
		GC.getTechInfo(PK["relTech"]).getType(), GAME.isReligionFounded(iRel), h is not None and asc(h.getName()) or "none"))


def religion2():
	iRel = PK["rel"]
	GAME = GC.getGame()
	pl = GC.getPlayer(0)
	h = GAME.getHolyCity(iRel)
	if not GAME.isReligionFounded(iRel) or h is None:
		bad("RELIGION", "%s was not founded by its technology" % RELIGION)
		return
	tgt = None
	for c in pl.cities():
		if not c.isHasReligion(iRel):
			tgt = c
			break
	miss = [u for u in xrange(GC.getNumUnitInfos()) if GC.getUnitInfo(u).getReligionSpreads(iRel) > 0]
	own = [u for u in miss if GC.getUnitInfo(u).getPrereqReligion() == iRel]
	if own:
		miss = own
	temples = [b for b in xrange(GC.getNumBuildingInfos()) if GC.getBuildingInfo(b).getPrereqReligion() == iRel]
	before = [(GC.getBuildingInfo(b).getType(), tgt.canConstruct(b, False, False, False)) for b in temples[:3]]
	tries = 0
	while tgt is not None and miss and not tgt.isHasReligion(iRel) and tries < 4:
		tries += 1
		u = spawn(0, miss[0], tgt.plot())
		u.getGroup().pushMission(MissionTypes.MISSION_SPREAD, iRel, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, tgt.plot(), u)
	check("RELIGION", tgt is not None and tgt.isHasReligion(iRel), "%s (holy city %s): a missionary (%s) spread it to %s in %d tries" % (RELIGION,
		asc(h.getName()), miss and GC.getUnitInfo(miss[0]).getType() or "NO missionary unit", tgt is not None and asc(tgt.getName()), tries))
	if tgt is None or not temples:
		return
	after = [(GC.getBuildingInfo(b).getType(), tgt.canConstruct(b, False, False, False)) for b in temples[:3]]
	b = temples[0]
	cul0, hap0 = tgt.getCommerceRate(CommerceTypes.COMMERCE_CULTURE), tgt.happyLevel()
	tgt.changeHasBuilding(b, True)
	cul1, hap1 = tgt.getCommerceRate(CommerceTypes.COMMERCE_CULTURE), tgt.happyLevel()
	check("RELIGION", [1 for x in after if x[1]] and not [1 for x in before if x[1]], "its buildings (%d): buildable before the spread %s, after %s; %s "
		"built: culture %d -> %d, happy %d -> %d" % (len(temples), before, after, GC.getBuildingInfo(b).getType(), cul0, cul1, hap0, hap1))


# ---- corporation ----
CORP_BLOCK = ("CIVIC_NATIONALIST", "CIVIC_MARXIST", "CIVIC_IMMATERIAL", "CIVIC_COMMUNALISM", "CIVIC_MERCANTILISM", "CIVIC_PLANNED",
	"CIVIC_POST_SCARCITY", "CIVIC_UNORGANIZED", "CIVIC_COMMUNAL", "CIVIC_CLOSED_BORDERS")


def corpCivics(tag):
	"""r8p2_kinds4: the corporation was inactive for player 0 (no spread, no yield, no upkeep) - the AI runs civics with
	bNoCorporations / bNoForeignCorporations (core XML: Unorganized, Post-Scarcity, Planned ...): switch them off"""
	pl = GC.getPlayer(0)
	changed = []
	for o in xrange(GC.getNumCivicOptionInfos()):
		cur = pl.getCivics(o)
		if cur >= 0 and GC.getCivicInfo(cur).getType() in CORP_BLOCK:
			# chosen explicitly (coordinator, Part 3 E): ordinary civics with ordinary maintenance
			want = {"CIVICOPTION_SOCIETY": "CIVIC_BOURGEOIS", "CIVICOPTION_ECONOMY": "CIVIC_FREE_MARKET", "CIVICOPTION_WORKFORCE": "CIVIC_CAPITALIST",
				"CIVICOPTION_IMMIGRATION": "CIVIC_OPEN_BORDERS"}.get(GC.getCivicOptionInfo(o).getType())
			if want and T(want) >= 0:
				pl.setCivics(o, T(want))
				changed.append("%s -> %s" % (GC.getCivicInfo(cur).getType(), want))
				continue
			for c in xrange(GC.getNumCivicInfos()):
				if GC.getCivicInfo(c).getCivicOptionType() == o and GC.getCivicInfo(c).getType() not in CORP_BLOCK and pl.canDoCivics(c):
					pl.setCivics(o, c)
					changed.append("%s -> %s" % (GC.getCivicInfo(cur).getType(), GC.getCivicInfo(c).getType()))
					break
	if changed:
		note("CORP", "%s: player 0's civics changed so that corporations work: %s" % (tag, changed))


def corp1():
	corpCivics("founding")
	iC = T(CORP)
	PK["corp"] = iC
	GAME = GC.getGame()
	hq = city("capital")
	tgt = city(CORP_TGT)
	hq.changeHasBuilding(T(CORP_HQ), True)
	h = GAME.getHeadquarters(iC)
	check("CORP", GAME.isCorporationFounded(iC) and h is not None and h.getID() == hq.getID(), "%s founded by its headquarters "
		"%s in %s: founded %s, headquarters %s" % (CORP, CORP_HQ, asc(hq.getName()), GAME.isCorporationFounded(iC), h is not None and
		asc(h.getName()) or "none"))
	info = GC.getCorporationInfo(iC)
	try:
		bon = [int(b) for b in info.getPrereqBonuses()]
	except:
		bon = []
	PK["corpBon"] = bon
	for b in bon:
		tgt.changeFreeBonus(b, 1)


def corpSpread():
	"""in player 0's active turn"""
	corpCivics("spread")
	iC = PK["corp"]
	tgt = city(CORP_TGT)
	bon = PK["corpBon"]
	ex = [u for u in xrange(GC.getNumUnitInfos()) if GC.getUnitInfo(u).getCorporationSpreads(iC) > 0]
	tries = 0
	while ex and not tgt.isHasCorporation(iC) and tries < 3:
		tries += 1
		u = spawn(0, ex[0], tgt.plot())
		u.getGroup().pushMission(MissionTypes.MISSION_SPREAD_CORPORATION, iC, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, tgt.plot(), u)
	check("CORP", tgt.isHasCorporation(iC), "an executive (%s) spread it to %s (given its %d prerequisite resources %s) in %d tries" % (ex and
		GC.getUnitInfo(ex[0]).getType() or "NO executive unit", asc(tgt.getName()), len(bon), [GC.getBonusInfo(b).getType() for b in bon], tries))
	if not tgt.isHasCorporation(iC):
		tgt.setHasCorporation(iC, True, False, False)


def corpTurns(k):
	"""the city-maintenance term of a corporation (applied by CvCity::updateMaintenance during the turn): the city
	maintenance read one turn after each change - k3: with the corporation at 20 citizens, k4: without, k5: with at 340,
	k6: without at 340"""
	iC = PK["corp"]
	c = city(CORP_TGT)
	if c is None:
		return
	corpCivics("turns")
	if k == 3:
		# r8p3_kinds2: the city read 0 maintenance throughout - a city in disorder pays none (CvCity::updateMaintenance
		# 7637): enough happiness that 340 citizens stay content
		c.changeExtraHappiness(2000)
	m = c.getMaintenance()
	if k > 3:
		note("CORP", "turn +%d: city maintenance %d at %d citizens, corporation in the city %s (set one turn ago); disorder %s, maintenance "
			"modifier %d, distance %d, number of cities %d, corporate tax %d, city %s owner %d" % (k, m, c.getPopulation(), c.isHasCorporation(iC),
			c.isDisorder(), c.getMaintenanceModifier(), c.calculateDistanceMaintenance(), c.calculateNumCitiesMaintenance(), c.calcCorporateMaintenance(),
			asc(c.getName()), c.getOwner()))
		PK.setdefault("cm", []).append((k, m, c.getPopulation(), c.isHasCorporation(iC)))
	plan = {3: (20, True), 4: (20, False), 5: (340, True), 6: (340, False)}
	if plan.has_key(k):
		pop, has = plan[k]
		c.setPopulation(pop)
		if bool(c.isHasCorporation(iC)) != has:
			c.setHasCorporation(iC, has, False, False)
	if k == 7 and len(PK.get("cm", [])) >= 4:
		r = dict([(x[0], x[1]) for x in PK["cm"]])
		note("CORP", "the corporation's city-maintenance term (one turn after the change): at 20 citizens %d - %d = %d gold, at 340 citizens %d - %d = %d "
			"gold (facts doc: (2 x 100 + 20 x 3 x 500 %%) x (17 + pop) / 18 / 100 = %d and %d before modifiers)" % (r.get(4, 0), r.get(5, 0),
			r.get(4, 0) - r.get(5, 0), r.get(6, 0), r.get(7, 0), r.get(6, 0) - r.get(7, 0), 500 * 37 / 18 / 100, 500 * 357 / 18 / 100))


def corp2():
	iC = PK["corp"]
	GAME = GC.getGame()
	pl = GC.getPlayer(0)
	corpCivics("measure")
	tgt = city(CORP_TGT)
	info = GC.getCorporationInfo(iC)
	rows = []
	for pop in (20, 340):
		tgt.setPopulation(pop)
		nb = 0
		for b in PK["corpBon"]:
			nb += tgt.getNumBonuses(b)
		com = [tgt.getCorporationCommerceByCorporation(k, iC) for k in xrange(CommerceTypes.NUM_COMMERCE_TYPES)]
		yl = [tgt.getCorporationYieldByCorporation(k, iC) for k in xrange(YieldTypes.NUM_YIELD_TYPES)]
		m1 = tgt.getMaintenance()
		b1 = tgt.calcCorporateMaintenance()
		tgt.setHasCorporation(iC, False, False, False)
		m0 = tgt.getMaintenance()
		b0 = tgt.calcCorporateMaintenance()
		tgt.setHasCorporation(iC, True, False, False)
		rows.append((pop, nb, com, yl, m1, m0, b1, b0))
		note("CORP", "%s in %s at %d citizens: prerequisite resources in the city %d; commerce by it %s (hundredths: gold research culture espionage), yields %s; "
			"city maintenance with / without it %d / %d; corporate tax (calcCorporateMaintenance) with / without %d / %d; game: %d citizens in %d cities "
			"(average %d); iMaintenance %d, world %% %d, handicap %% %d, player corporation maintenance %d" % (CORP, asc(tgt.getName()), pop, nb, com, yl,
			m1, m0, b1, b0, GAME.getTotalPopulation(), GAME.getNumCivCities(), GAME.getTotalPopulation() / max(1, GAME.getNumCivCities()),
			info.getMaintenance(), GC.getWorldInfo(GC.getMap().getWorldSize()).getCorporationMaintenancePercent(),
			GC.getHandicapInfo(pl.getHandicapType()).getCorporationMaintenancePercent(), pl.getCorporateMaintenance()))
	PK["corpRows"] = rows
	tgt.setPopulation(20)


# ---- espionage (player 0's spies in player 1's cities) ----
# r8p2_kinds4: player 1's spies could not act in player 0's cities - CvUnit::canEspionage (CvUnit.cpp 10667) needs the spy
# to be invisible to the target team, and player 0 (every technology, police buildings) sees spies.  Now player 0's
# spies act, in player 0's active turn, against player 1's four bare cities; the engine allows one city-unhappiness,
# one city-revolt and one counter-espionage effect at a time (CvPlayer::getEspionageMissionBaseCost 16189-16208): one
# city per mission and the counter-espionage put back to none before each one.
def espionage1():
	iSpy = -1
	for u in xrange(GC.getNumUnitInfos()):
		if GC.getUnitInfo(u).isSpy() and GC.getUnitInfo(u).getType() == "UNIT_SPY":
			iSpy = u
	if iSpy < 0:
		for u in xrange(GC.getNumUnitInfos()):
			if GC.getUnitInfo(u).isSpy():
				iSpy = u
				break
	PK["spy"] = iSpy
	t0 = GC.getTeam(GC.getPlayer(0).getTeam())
	t0.changeEspionagePointsAgainstTeam(GC.getPlayer(1).getTeam(), 2000000)
	if cfg.get("scn_advesp") == "1" and not GC.getGame().isOption(T("GAMEOPTION_ADVANCED_ESPIONAGE")):
		# the player's game has Advanced Espionage on (r8s2_opt): switched on here for Black Propaganda and Cyberattack
		GC.getGame().setOption(T("GAMEOPTION_ADVANCED_ESPIONAGE"), True)
	PK["adv"] = GC.getGame().isOption(T("GAMEOPTION_ADVANCED_ESPIONAGE"))
	note("ESPIONAGE", "spy type %s; player 1 has %d cities; Advanced Espionage option %s" % (GC.getUnitInfo(iSpy).getType(),
		GC.getPlayer(1).getNumCities(), PK["adv"]))


def espionage2():
	pl0 = GC.getPlayer(0)
	t0 = pl0.getTeam()
	team0 = GC.getTeam(t0)
	t1 = GC.getPlayer(1).getTeam()
	team1 = GC.getTeam(t1)
	rows = {}
	targets = [c for c in GC.getPlayer(1).cities()]
	if not targets:
		bad("ESPIONAGE", "player 1 has no city")
		return
	if PK["adv"]:
		# r8p3_kinds2: Cyberattack (bDisablePower) needs a powered city, Black Propaganda (iWarWearinessCounter) a target
		# at war (CvPlayer.cpp 15886-15905): power for the targets, war between the two teams
		for c in targets:
			if not c.isPower():
				c.changePowerCount(1)
		if not team0.isAtWar(t1):
			team0.declareWar(t1, False, WarPlanTypes.NO_WARPLAN)
		note("ESPIONAGE", "for the Advanced Espionage missions: targets powered %s, at war %s" % ([c.isPower() for c in targets], team0.isAtWar(t1)))
	jobs = []
	i = 0
	for m in xrange(GC.getNumEspionageMissionInfos()):
		if GC.getEspionageMissionInfo(m).getType().startswith("ESPIONAGEMISSION_HZ_"):
			c = targets[i % len(targets)]
			i += 1
			for k in xrange(3):
				jobs.append((m, c, spawn(0, PK["spy"], c.plot())))
	for m, tgt, spy in jobs:
		p = tgt.plot()
		ty = GC.getEspionageMissionInfo(m).getType()
		if rows.has_key(ty) and rows[ty][0] == "done":
			continue
		if spy.isDead():
			continue
		n = team0.getCounterespionageTurnsLeftAgainstTeam(t1)
		if n:
			team0.changeCounterespionageTurnsLeftAgainstTeam(t1, -n)
			team0.changeCounterespionageModAgainstTeam(t1, -team0.getCounterespionageModAgainstTeam(t1))
		extra = -1
		if ty == "ESPIONAGEMISSION_HZ_RAID_DESIGN_BUREAU" or not pl0.canDoEspionageMission(m, 1, p, -1):
			for t in xrange(GC.getNumTechInfos()):
				if team1.isHasTech(t) and not team0.isHasTech(t) and pl0.canDoEspionageMission(m, 1, p, t):
					extra = t
					break
		can = pl0.canDoEspionageMission(m, 1, p, extra)
		cost = pl0.getEspionageMissionCost(m, 1, p, extra)
		try:
			inv = spy.isInvisible(t1, False)
		except:
			inv = "?"
		ep0 = team0.getEspionagePointsAgainstTeam(t1)
		h0 = tgt.getEspionageHappinessCounter()
		err = ""
		if can:
			log("R8 ESPIONAGE executing %s (extra %d) ..." % (ty, extra))
			try:
				spy.getGroup().pushMission(MissionTypes.MISSION_ESPIONAGE, m, extra, 0, False, True, MissionAITypes.NO_MISSIONAI, p, spy)
			except:
				import sys
				err = " EXCEPTION %s" % (sys.exc_info()[1],)
		ep1 = team0.getEspionagePointsAgainstTeam(t1)
		state = "cannot"
		if err:
			state = "raised" + err
		elif can and ep1 < ep0:
			state = "done"
		elif can:
			state = "tried"
		rows[ty] = (state, can, cost, ep0 - ep1, extra, tgt.getEspionageHappinessCounter() - h0, inv, spy.isDead(), asc(tgt.getName()))
	for ty, r in rows.items():
		note("ESPIONAGE", "%s: %s (possible %s, cost %d, points spent %d, extra data %d, unhappiness counter %+d, spy invisible %s, spy dead %s, "
			"target %s)" % ((ty,) + r))
	adv = ("ESPIONAGEMISSION_HZ_BLACK_PROPAGANDA", "ESPIONAGEMISSION_HZ_CYBERATTACK")
	notDone = [ty for ty, r in rows.items() if r[0] != "done" and (PK["adv"] or ty not in adv)]
	check("ESPIONAGE", len(rows) >= 6 and not notDone, "8 new missions, executed once each by player 0's spies in player 1's cities: %d done; "
		"not done: %s%s" % (len([1 for r in rows.values() if r[0] == "done"]), notDone or "none",
		[" (the two Advanced Espionage missions are not counted: the option is off in this game)", ""][int(PK["adv"])]))

# ---- worker: a new improvement and a new route ----
def work1():
	pl = GC.getPlayer(0)
	MAP = GC.getMap()
	# round 8's builds only (r8_types.tsv, batches WI / WT); an "improvement" build must make an improvement
	R8B = ("AEROSTAT_HABITAT", "BOREAL_WOODLAND", "CRATER_LAKE", "DEPOT_LANE", "DUNE_QUARRY", "FISH_WEIR", "FROST_HARDY_ORCHARD", "HOP_NETWORK",
		"ICE_BOREHOLE", "KELP_FARM", "MUSSEL_BOUCHOTS", "NORI_FARM", "OPEN_AIR_TOWNSHIP", "OPEN_SKY_FIELDS", "PIONEER_CRUST", "POLAR_STATION",
		"REGOLITH_BRICKWORKS", "REGOLITH_GARDENS", "REINDEER_CAMP", "REPLICATOR_MINE", "SALT_PANS", "SEAL_CAMP", "SHELLFISH_PARKS",
		"SOLAR_FUEL_ARRAY", "STEPPE_FARMSTEAD", "TETHER_RELAY", "TIDE_MILL", "TUNDRA_MEADOW")
	builds = [b for b in xrange(GC.getNumBuildInfos()) if GC.getBuildInfo(b).getType().replace("BUILD_HZ_", "") in R8B and
		(GC.getBuildInfo(b).getRoute() >= 0 or GC.getBuildInfo(b).getImprovement() >= 0)]
	found = {}
	can = {}
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getOwner() != 0 or p.isCity():
			continue
		for b in builds:
			if p.canBuild(b, 0, False):
				can[b] = can.get(b, 0) + 1
				kind = GC.getBuildInfo(b).getRoute() >= 0 and "route" or "improvement"
				used = [v[1].getX() * 1000 + v[1].getY() for v in found.values()]
				# r8p2_kinds5: the Aerostat Habitat was not finished in 11 turns - an Earth improvement first (Salt Pans,
				# Reindeer Camp), then any other
				pref = GC.getBuildInfo(b).getType() in ("BUILD_HZ_SALT_PANS", "BUILD_HZ_REINDEER_CAMP")
				if p.getNumUnits() == 0 and not p.isWater() and p.getX() * 1000 + p.getY() not in used and (not found.has_key(kind) or
						(kind == "improvement" and pref and not PK.get("workPref"))):
					found[kind] = (b, p)
					if kind == "improvement" and pref:
						PK["workPref"] = 1
	note("WORK", "new builds possible on player 0's plots: %s" % (sorted([(GC.getBuildInfo(b).getType().replace("BUILD_HZ_", ""), n) for b, n in can.items()]),))
	for kind, (b, p) in found.items():
		ws = [u for u in xrange(GC.getNumUnitInfos()) if GC.getUnitInfo(u).hasBuild(BuildTypes(b))]
		if not ws:
			bad("WORK", "%s: no unit type can build it" % GC.getBuildInfo(b).getType())
			continue
		w = ws[0]
		for u in ws:
			for c in pl.cities():
				if canTrain(c, u):
					w = u
		# the workers are made and given their order in player 0's active turn (workOrders), eight of them, so that a
		# build of several worker-turns is done before the AI can take them over (r8p2_kinds3: one worker, 11 turns, nothing)
		PK.setdefault("workOrders", []).append((kind, b, p.getX(), p.getY(), w))
		PK["work"].append([kind, b, p.getX(), p.getY(), GC.getUnitInfo(w).getType(), None, PK["seen"] and PK["seen"][-1] or 0])
		note("WORK", "%s %s to be ordered on %d,%d (%s) for %s" % (kind, GC.getBuildInfo(b).getType(), p.getX(), p.getY(),
			GC.getTerrainInfo(p.getTerrainType()).getType(), GC.getUnitInfo(w).getType()))
	if not found.has_key("route"):
		bad("WORK", "no new route can be built on any plot of player 0")
	if not found.has_key("improvement"):
		bad("WORK", "no new improvement can be built on any plot of player 0")


def workOrders():
	"""in player 0's active turn"""
	MAP = GC.getMap()
	for kind, b, x, y, w in PK.get("workOrders", []):
		p = MAP.plot(x, y)
		acts = []
		for i in xrange(kind == "route" and 1 or 8):
			v = spawn(0, w, p)
			v.getGroup().pushMission(MissionTypes.MISSION_BUILD, b, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, p, v)
			try:
				acts.append(v.getBuildType() == b)
			except:
				acts.append("?")
		note("WORK", "%s %s: %d %s on %d,%d, building it now: %s" % (kind, GC.getBuildInfo(b).getType(), len(acts), GC.getUnitInfo(w).getType(), x, y,
			acts))


def work2(iTurn):
	for r in PK["work"]:
		if r[5] is not None:
			continue
		kind, b, x, y = r[0], r[1], r[2], r[3]
		p = GC.getMap().plot(x, y)
		info = GC.getBuildInfo(b)
		if (kind == "route" and p.getRouteType() == info.getRoute()) or (kind == "improvement" and p.getImprovementType() == info.getImprovement()):
			r[5] = iTurn
			ok("WORK", "%s %s built by the %s on %d,%d in game turn %d (ordered in %d)" % (kind, info.getType(), r[4], x, y, iTurn, r[6]))


# ---- Preparedness ----
def prepRead(tag):
	c = city(tag)
	iP = T("PROPERTY_HZ_PREPAREDNESS")
	pr = c.getProperties()
	lv = [s.replace("BUILDING_HZ_PREPAREDNESS_", "") for s in LEVELS if c.hasBuilding(T(s))]
	return (pr.getValueByProperty(iP), pr.getChangeByProperty(iP), lv, c.getPopulation(), pr.getValueByProperty(T("PROPERTY_FLAMMABILITY")))


def prep(k, iTurn):
	iP = T("PROPERTY_HZ_PREPAREDNESS")
	if k == 1:
		city("inner").setPopulation(340)
		PK["prep"]["src"] = []
		for tag in ("capital", "earth2", "inner", "cislunar", "mars"):
			c = city(tag)
			PK["prep"]["src"].append((tag, [(s.replace("BUILDING_HZ_", ""), c.canConstruct(T(s), False, False, False)) for s in
				("BUILDING_HZ_LIFEBOAT_MOORINGS", "BUILDING_HZ_BULKHEAD_COMPARTMENTS", "BUILDING_HZ_DISTRICT_AIR_RESERVES")]))
		note("PREP", "P5b space sources buildable (city: [Lifeboat Moorings, Bulkhead Compartments, District Air Reserves]): %s" % (PK["prep"]["src"],))
		return
	if k == 2:
		for tag in ("capital", "inner"):
			v = prepRead(tag)
			note("PREP", "P2 after one turn: %s (%d citizens): value %d, change %d, level %s" % (tag, v[3], v[0], v[1], v[2]))
		# P8: a Warden in earth2
		c = city("earth2")
		PK["warden"] = c.getProperties().getChangeByProperty(iP)
		c.changeFreeSpecialistCount(T("SPECIALIST_HZ_WARDEN"), 1)
	if k == 3 and PK["warden"] is not None:
		c = city("earth2")
		ch = c.getProperties().getChangeByProperty(iP)
		check("PREP", ch - PK["warden"] == 2, "P8 one Warden in %s: change per turn %d -> %d (+2 expected)" % (asc(c.getName()), PK["warden"], ch))
	j = k - 2
	if j >= 1 and j - 1 < len(WALK):
		for tag in ("capital", "inner"):
			v = prepRead(tag)
			PK["prepLog"].append((tag, WALK[j - 1], v))
			note("PREP", "%s: set to %d one turn ago -> value %d, change %d, level %s, flammability %d" % (tag, WALK[j - 1], v[0], v[1], v[2], v[4]))
	if j < len(WALK):
		for tag in ("capital", "inner"):
			city(tag).getProperties().setValueByProperty(iP, WALK[j])


def prepEnd():
	E = [(w, v) for tag, w, v in PK["prepLog"] if tag == "capital"]
	S = [(w, v) for tag, w, v in PK["prepLog"] if tag == "inner"]
	neg = ("EXPOSED", "UNREADY")
	check("PREP", [1 for w, v in E if w < 0 and [x for x in v[2] if x in neg]] and [1 for w, v in E if w >= 350 and v[2] and v[2][0] not in neg],
		"Earth city: levels follow the value (negative -> %s, high -> %s): %s" % (neg, "good levels", [(w, v[0], v[2]) for w, v in E]))
	check("PREP", not [1 for w, v in S if [x for x in v[2] if x in neg]] and [1 for w, v in S if w >= 350 and v[2]], "space city (340 citizens): good "
		"levels appear, never a negative one: %s" % ([(w, v[0], v[2]) for w, v in S],))


def onStart():
	PK["t0"] = GC.getGame().getGameTurn()
	run("SETUP", setup)


def onUpdate():
	"""missions need the owner's turn to be active (CvSelectionGroup.cpp 1224): player 0's tests in its turn 1 / 2, the spies in
	player 1's turn 2"""
	if PK["done"] or PK["t0"] is None:
		return
	k = GC.getGame().getGameTurn() - PK["t0"]
	# r8p2_kinds3: player 0's turn can be active before the hook has delivered BeginGameTurn - each step waits for its
	# BeginGameTurn work (k1 / k2) and then for the owner's next active turn
	if PK.has_key("k1") and not PK.has_key("act1") and GC.getPlayer(0).isTurnActive():
		PK["act1"] = 1
		PK["act1turn"] = GC.getGame().getGameTurn()
		note("ACTIVE", "player 0's active turn, game turn %d: moves, promotions, corporation spread, workers" % GC.getGame().getGameTurn())
		for t, f in (("UNITCOMBAT", moves), ("PROMOLINE", promotions), ("CORP", corpSpread), ("WORK", workOrders)):
			run(t, f)
	if PK.has_key("k2") and PK.has_key("act1") and not PK.has_key("act2") and GC.getPlayer(0).isTurnActive() and \
			GC.getGame().getGameTurn() > PK["act1turn"]:
		PK["act2"] = 1
		run("RELIGION", religion2)
	if PK.has_key("k2") and not PK.has_key("esp") and GC.getPlayer(0).isTurnActive():
		PK["esp"] = 1
		note("ACTIVE", "player 0's active turn, game turn %d: the espionage missions" % GC.getGame().getGameTurn())
		run("ESPIONAGE", espionage2)


def onTurn(iTurn):
	if PK["done"] or PK["t0"] is None:
		return
	k = iTurn - PK["t0"]
	# a step whose active turn never came (not seen by onUpdate) is done here, so that its result is written
	if k == 5:
		for key, t, f in (("act1", "UNITCOMBAT", moves), ("act1", "PROMOLINE", promotions), ("act1", "CORP", corpSpread), ("act2", "RELIGION", religion2),
				("esp", "ESPIONAGE", espionage2)):
			if not PK.has_key(key):
				note("ACTIVE", "%s: the owner's active turn was not seen by onUpdate - done now, outside it" % f.__name__)
				run(t, f)
		PK["act1"] = PK["act2"] = PK["esp"] = 1
	PK["seen"].append(iTurn)
	k = iTurn - PK["t0"]
	if k == 1:
		for t, f in (("UNITCOMBAT", unitCombats), ("PROMOLINE", promotionLines), ("TRADITION", tradition), ("PROJECT", project),
				("SPECIALIST", specialists1), ("CORP", corp1), ("RELIGION", religion1), ("WORK", work1), ("ESPIONAGE", espionage1)):
			run(t, f)
		PK["k1"] = 1
	if k == 2:
		run("SPECIALIST", specialists2)
		PK["k2"] = 1
	if PK.has_key("corp2") and PK.has_key("corp") and 3 <= k <= 7:
		run("CORP", corpTurns, k)
	if k >= 2 and PK.has_key("act1") and not PK.has_key("corp2"):
		# measured at the first BeginGameTurn after the executive's spread (player 0's active turn)
		PK["corp2"] = 1
		run("CORP", corp2)
	if k >= 1:
		run("PREP", prep, k, iTurn)
		run("WORK", work2, iTurn)
	if len(PK["seen"]) >= PK["turns"]:
		PK["done"] = 1
		run("PREP", prepEnd)
		for r in PK["work"]:
			if r[5] is None:
				bad("WORK", "%s %s ordered in game turn %d on %d,%d: not built in %d turns" % (r[0], GC.getBuildInfo(r[1]).getType(), r[6], r[2], r[3],
					iTurn - r[6]))
		run("LOG", pyErrCheck, "LOG")
		summary()
		log("R8 P2K DONE")
		finish("crescendo_p2k done")
