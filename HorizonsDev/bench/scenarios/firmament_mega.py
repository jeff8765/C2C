# Scenario for the bench hook (Python 2.4): round 9 "Firmament" on the TEST STAGE - Stage 2 of
# content\r9\BENCH_BRIEF_R9.md: the megacity before and after.  Results: bench\FIRMAMENT_TESTS.md.
# Lines start "R9 OK" / "R9 FAIL" / "R9"; numbers also in <run>\mega_snapshots.tsv.
#
#   ERA   round 3's era stages again (end of Nanotech, end of Transhuman, late Stellar = every technology but the
#         capstone, the capstone): a cislunar city founded the normal way at the start, measured at the stage with
#         every LIVE building it can build by then (fixed point of canConstruct), then with every round-9 building
#         too: the food ceiling and the happiness ceiling (largest population with happy >= unhappy) before / after
#   MEGA  a cislunar city of 340 citizens (BR's cislunar resources in its radius) and a deep-space city of 340 on
#         inner-solar-system terrain (BR's solar-system resources), every technology: S0 = every live building of the
#         eras before Nanotech, S1 = + every live Nanotech-Stellar building ("before"), S2 = + every round-9 building
#         ("after"); food, production, commerce, happiness, health, maintenance, defence of each; food ceiling S1 / S2
#   ACAD  the Academy charter line (charter 20 + Stellar Lyceum 25 hundredths of research per citizen) in the 340 city:
#         its research with and without the five buildings
#   VENUS a deep-space city on solar-system terrain with a Venus plot of the map in its radius (none made): can it
#         build The Venus Spin Works?
# Rules of the build-out: canConstruct(i, bContinue=True) (bypasses the player's cache), every resource some building
# asks for handed to the city as a free resource (round-9 goods and BR resources excepted - those come from the
# makers / the map), culture 50,000,000, game option "no wonder limit" (every wonder counts), no religion, no
# corporation.  A world / national wonder can stand once: the 340 cislunar city is measured first, then its wonders
# are taken away before the deep-space city is built out.
# ctl keys: scn_lists (r9_lists.tsv), scn_pop (340), scn_mode = cis | sol | era1 ... era4 | r3era1 ... r3era4 (round 3's setup) (one measured city per game:
# a world wonder, once built, can never be built again in that game)
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "firmament_lib.py"), globals())
MG = {"done": 0, "t0": None, "cities": {}, "taken": [], "snaps": [], "pop": cfgInt("scn_pop", 340)}
CORE = {"CIS": "BUILDING_SPACE_COLONY_CISLUNAR", "SOL": "BUILDING_SPACE_COLONY_DEEP_SPACE"}
ACADEMY = ("BUILDING_HZ_CHARTER_ACADEMY", "BUILDING_HZ_BIOMIMETICS_ATELIER", "BUILDING_HZ_HELIX_SEMINARY",
	"BUILDING_HZ_LEARNING_SCIENCE_INSTITUTE", "BUILDING_HZ_STELLAR_LYCEUM")
CN = ("gold", "research", "culture", "espionage")


def readLists():
	path = cfg.get("scn_lists", os.path.join(_D, "r9_lists.tsv"))
	rows = []
	for line in open(path, "r").readlines():
		p = line.rstrip("\r\n").split("\t")
		if len(p) < 3:
			continue
		d = {}
		if len(p) > 3:
			for kv in p[3].split(";"):
				if kv.find("=") > 0:
					k, v = kv.split("=", 1)
					d[k] = v
		rows.append((p[0], p[1], p[2], d))
	MG["rows"] = rows
	MG["r9"] = [T(r[1]) for r in rows if r[0] == "B" and T(r[1]) >= 0]
	MG["r9set"] = dict([(i, 1) for i in MG["r9"]])
	MG["r9bon"] = dict([(T(r[1]), r[2]) for r in rows if r[0] == "R9R" and T(r[1]) >= 0])
	tc = {}
	for r in rows:
		if r[0] == "M":
			tc[r[1]] = [x for x in r[3].get("cats", "").split(",") if x]
	MG["tcats"] = tc
	return len(rows)


def lst(d, k):
	return [x for x in d.get(k, "").split(",") if x]


def bshort(i):
	return GC.getBuildingInfo(i).getType().replace("BUILDING_HZ_", "").replace("BUILDING_", "")


def ring(x, y):
	MAP = GC.getMap()
	out = []
	for dx in xrange(-2, 3):
		for dy in xrange(-2, 3):
			if (dx, dy) == (0, 0) or (abs(dx) == 2 and abs(dy) == 2):
				continue
			q = MAP.plot(x + dx, y + dy)
			if q is not None and q.getX() >= 0:
				out.append(q)
	return out


def far(xy, gap):
	for a in MG["taken"]:
		if max(abs(a[0] - xy[0]), abs(a[1] - xy[1])) < gap:
			return False
	return True


def site(terrains, test=None):
	MAP = GC.getMap()
	ts = [T(t) for t in terrains]
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getTerrainType() not in ts or p.isCity() or p.isWater() or p.isPeak() or p.getFeatureType() != -1 or p.getOwner() != -1:
			continue
		if not far((p.getX(), p.getY()), 4):
			continue
		if test is not None and not test(p):
			continue
		return p
	return None


def found(key, terrains, bonuses, pop, test=None):
	pl = GC.getPlayer(MG["p0"])
	p = site(terrains, test)
	if p is None:
		bad("setup", "%s: no free plot of %s" % (key, terrains))
		return None
	placed = []
	rg = ring(p.getX(), p.getY())
	k = 0
	for b in bonuses:
		while k < len(rg) and (rg[k].isCity() or rg[k].getOwner() not in (-1, MG["p0"])):
			k += 1
		if k >= len(rg):
			break
		rg[k].setFeatureType(-1, 0)
		rg[k].setBonusType(T(b))
		placed.append(b.replace("BONUS_HZ_", ""))
		k += 1
	c = pl.initCity(p.getX(), p.getY())		# no technology asked (the space technologies are granted later)
	if c is None:
		bad("setup", "%s: found failed at (%d,%d)" % (key, p.getX(), p.getY()))
		return None
	c.setCulture(MG["p0"], 50000000, True)
	for q in rg:
		if q.getOwner() != MG["p0"]:
			q.setOwner(MG["p0"])
	c.setPopulation(pop)
	MG["taken"].append((p.getX(), p.getY()))
	MG["cities"][key] = c.getID()
	note("setup", "%s: %s at (%d,%d) on %s, culture level %d; BR resources in the radius: %s" % (key, asc(c.getName()), p.getX(), p.getY(),
		GC.getTerrainInfo(p.getTerrainType()).getType().replace("TERRAIN_", ""), c.getCultureLevel(), ",".join(placed) or "-"))
	return c


def city(key):
	cid = MG["cities"].get(key)
	if cid is None:
		return None
	return GC.getPlayer(MG["p0"]).getCity(cid)


def rawFor(cat):
	out = []
	for r in MG["rows"]:
		if r[0] == "B" and cat in lst(r[3], "cats"):
			out += [b for b in lst(r[3], "raw") if b not in out]
	return out


# ------------------------------------------------------------------------------------------------------- build-out
def giveBonuses(c):
	"""every resource that some live building needs (PrereqAndBonus / PrereqOrBonuses), as a free resource"""
	need = {}
	for i in xrange(GC.getNumBuildingInfos()):
		if MG["r9set"].has_key(i):
			continue
		info = GC.getBuildingInfo(i)
		b = info.getPrereqAndBonus()
		if b >= 0:
			need[b] = 1
		try:
			for x in info.getPrereqOrBonuses():
				need[int(x)] = 1
		except:
			pass
	n = 0
	for b in need.keys():
		if MG["r9bon"].has_key(b):
			continue
		if not c.hasBonus(b):
			c.changeFreeBonus(b, 1)
			n += 1
	return n


def lateEra(i):
	t = GC.getBuildingInfo(i).getPrereqAndTech()
	if t < 0:
		return False
	return GC.getTechInfo(t).getEra() >= MG["eNano"]


def fixpoint(c, cands):
	"""build every candidate canConstruct allows, again and again until nothing more can be built"""
	added = []
	while 1:
		n0 = len(added)
		for i in cands:
			if not c.hasBuilding(i) and c.canConstruct(i, True, False, False):
				c.changeHasBuilding(i, True)
				added.append(i)
		if len(added) == n0:
			break
	return added


def settle(c, pop):
	"""population set again, so that the city assigns its citizens for the buildings it now has"""
	c.setPopulation(max(1, pop - 1))
	c.setPopulation(pop)


def snap(c, tag, nAdded):
	s = {"tag": tag, "pop": c.getPopulation(), "food": c.getYieldRate(0), "eaten": c.foodConsumption(False, 0), "prod": c.getYieldRate(1),
		"comm": c.getYieldRate(2), "happy": c.happyLevel(), "unhappy": c.unhappyLevel(0), "health": c.goodHealth(), "sick": c.badHealth(False),
		"maint": c.getMaintenanceTimes100(), "def": c.getBuildingDefense(), "espdef": c.getEspionageDefenseModifier(),
		"nb": c.getNumBuildings(), "added": nAdded, "prodmod": c.getBaseYieldRateModifier(1, 0), "disorder": int(c.isDisorder()),
		"spec": c.getSpecialistPopulation()}
	for k in xrange(4):
		s[CN[k]] = c.getCommerceRate(k)
		s["b" + CN[k]] = c.getBaseCommerceRate(k)
		s["m" + CN[k]] = c.getCommerceRateModifier(k)
	MG["snaps"].append(s)
	log("R9 SNAP %s | pop %d | food %d eaten %d | production %d (modifier %d) | gold %d research %d culture %d espionage %d (base %d/%d/%d/%d, modifiers %d/%d/%d/%d) | "
		"happy %d unhappy %d | health %d sick %d | maintenance %.2f | defence %d | buildings %d (+%d) | specialists %d | disorder %d" % (tag, s["pop"], s["food"],
		s["eaten"], s["prod"], s["prodmod"], s["gold"], s["research"], s["culture"], s["espionage"], s["bgold"], s["bresearch"], s["bculture"], s["bespionage"],
		s["mgold"], s["mresearch"], s["mculture"], s["mespionage"], s["happy"], s["unhappy"], s["health"], s["sick"], s["maint"] / 100.0, s["def"], s["nb"],
		nAdded, s["spec"], s["disorder"]))
	return s


def ceilings(c):
	"""(food ceiling, happiness ceiling): the largest population the city feeds / keeps happy >= unhappy"""
	pop0 = c.getPopulation()

	def search(fn):
		lo, hi = 0, 1000
		while lo < hi:
			mid = (lo + hi + 1) / 2
			c.setPopulation(mid)
			if fn():
				lo = mid
			else:
				hi = mid - 1
		return lo
	f = search(lambda: c.getYieldRate(0) >= c.foodConsumption(False, 0))
	h = search(lambda: c.happyLevel() >= c.unhappyLevel(0))
	c.setPopulation(pop0)
	return f, h


def grow(c, lists, pop=30):
	"""build at the city's size, find its food ceiling, grow to it, build what the new size allows ... until it stops
	growing: (buildings added, food ceiling, happiness ceiling, [(size, ceiling)])"""
	added = []
	steps = []
	f, h = pop, 0
	for k in xrange(8):
		c.setPopulation(max(pop, 1))
		for l in lists:
			added += fixpoint(c, l)
		f, h = ceilings(c)
		steps.append((pop, f))
		if f <= pop:
			break
		pop = f
	return added, f, h, steps


def compare(tag, a, b):
	keys = ("food", "eaten", "prod", "comm", "gold", "research", "culture", "espionage", "happy", "unhappy", "health", "sick", "maint", "def", "espdef", "nb")
	parts = []
	for k in keys:
		va, vb = a[k], b[k]
		r = "-"
		if va:
			r = "%.2f" % (float(vb) / va)
		if k == "maint":
			parts.append("%s %.0f -> %.0f (x%s)" % (k, va / 100.0, vb / 100.0, r))
		else:
			parts.append("%s %d -> %d (x%s)" % (k, va, vb, r))
	note("MEGA", "%s: %s" % (tag, "; ".join(parts)))


# ------------------------------------------------------------------------------------------------------- the tests
def grantUpTo(test):
	team = GC.getTeam(GC.getPlayer(MG["p0"]).getTeam())
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		info = GC.getTechInfo(i)
		if info.isDisable() or team.isHasTech(i) or not test(i, info):
			continue
		team.setHasTech(i, True, MG["p0"], False, False)
		n += 1
	return n


OH = ["BERNAL_SPHERE", "STANFORD_TORUS", "CYLINDER_ARCHIPELAGO", "HABITAT_CONSTELLATION", "HABITAT_BELT", "SUNWARD_HABITAT_SHELL",
	"SLAG_SHIELD_SHELL", "RADIATOR_VANE_ARRAY", "COMET_CISTERN", "WILDERNESS_CYLINDER", "ECOPOIESIS_CORE",
	"SPINDLE_WORKSHOPS", "ZERO_G_ASSEMBLY_HALLS", "SWARM_FABRICATION_COMMONS",
	"RING_COLLEGES", "FREEFALL_INSTITUTES", "SWARM_ACADEMY",
	"RING_BAZAAR", "INTER_HABITAT_EXCHANGE", "SWARM_BOURSE",
	"SUNWARD_PROMENADE", "AXIAL_PARK", "FESTIVAL_OF_A_THOUSAND_HULLS",
	"HABITAT_ASSEMBLY_HALL", "HULL_WARDEN_NETWORK", "HABITAT_LEAGUE_CHAMBER",
	"OPEN_WORKSHOPS", "VOCATION_EXCHANGE", "POSTHUMAN_GUILDS"]


def r3habitat(c):
	"""round 3's era setup (orbitals_eras.py): the colony core and every habitat building whose technology is known, put
	in directly (gates not asked), the Sunward Habitat Shell with its two live companions"""
	team = GC.getTeam(GC.getPlayer(MG["p0"]).getTeam())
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
		if not c.hasBuilding(i):
			c.changeHasBuilding(i, True)
		got.append(i)
	return got


def eraStage(key, label, r3=False):
	c = city(key)
	if c is None:
		return
	core = T(CORE["CIS"])
	if core >= 0 and not c.hasBuilding(core):
		c.changeHasBuilding(core, True)
	live = [i for i in xrange(GC.getNumBuildingInfos()) if not MG["r9set"].has_key(i)]
	if r3:
		# round 3's measurement: no resource handed out, no other live building; round 9 then built on top
		nb = 0
		a1 = r3habitat(c)
		f1, h1 = ceilings(c)
		steps1 = [("habitat buildings put in", f1)]
		label = label + " [round 3's setup: core + habitat buildings]"
		after = [MG["r9"]]
	else:
		nb = giveBonuses(c)
		a1, f1, h1, steps1 = grow(c, [live])
		after = [MG["r9"], live]
	c.setPopulation(max(f1, 1))
	s1 = snap(c, "%s before (live only), at its food ceiling" % label, len(a1))
	a2, f2, h2, steps2 = grow(c, after, f1)
	note("ERA", "%s: the city grown and built out step by step (a population gate opens only above its size): before %s, after %s" % (label, steps1, steps2))
	c.setPopulation(max(f2, 1))
	s2 = snap(c, "%s after (+ round 9), at its food ceiling" % label, len(a2))
	c.setPopulation(max(f1, 1))
	s2b = snap(c, "%s after, at the BEFORE food ceiling %d" % (label, f1), len(a2))
	note("ERA", "%s: %d live buildings, then %d of round 9 (%d resources handed out); food ceiling %d -> %d (%+d); happiness ceiling %d -> %d (%+d); "
		"binding: %s before, %s after; at %d citizens happy-unhappy %+d -> %+d" % (label, len(a1), len(a2), nb, f1, f2, f2 - f1, h1, h2, h2 - h1,
		h1 < f1 and "happiness" or "food", h2 < f2 and "happiness" or "food", f1, s1["happy"] - s1["unhappy"], s2b["happy"] - s2b["unhappy"]))
	check("ERA", f2 - f1 <= 15, "%s: round 9 raises the food ceiling by %d citizens (guide 5: at most 15)" % (label, f2 - f1))
	MG.setdefault("era", []).append((label, len(a1), len(a2), f1, f2, h1, h2, s1, s2))
	note("ERA", "%s: %d world / national wonders taken out of the era city again (each can stand once; the next cities need them)" % (label, freeWonders(c)))


def freeWonders(c):
	ww = [i for i in xrange(GC.getNumBuildingInfos()) if c.hasBuilding(i) and (GC.getBuildingInfo(i).getMaxGlobalInstances() > 0 or
		GC.getBuildingInfo(i).getMaxPlayerInstances() > 0)]
	for i in ww:
		c.changeHasBuilding(i, False)
	return len(ww)


def mega(key, label):
	c = city(key)
	if c is None:
		return
	P = MG["pop"]
	core = T(CORE[key])
	if core >= 0 and not c.hasBuilding(core):
		c.changeHasBuilding(core, True)
	nb = giveBonuses(c)
	c.setPopulation(P)
	live = [i for i in xrange(GC.getNumBuildingInfos()) if not MG["r9set"].has_key(i)]
	early = [i for i in live if not lateEra(i)]
	late = [i for i in live if lateEra(i)]
	t0 = time.clock()
	a0 = fixpoint(c, early)
	settle(c, P)
	s0 = snap(c, "%s S0 every live building of the eras before Nanotech" % label, len(a0))
	a1 = fixpoint(c, late) + fixpoint(c, early)
	settle(c, P)
	s1 = snap(c, "%s S1 BEFORE: + every live Nanotech-Stellar building" % label, len(a1))
	f1, h1 = ceilings(c)
	settle(c, P)
	a2 = fixpoint(c, MG["r9"])
	a2 += fixpoint(c, live)		# a live building a round-9 one unlocks (none expected)
	settle(c, P)
	s2 = snap(c, "%s S2 AFTER: + every round-9 building" % label, len(a2))
	f2, h2 = ceilings(c)
	settle(c, P)
	nr9 = len([i for i in a2 if MG["r9set"].has_key(i)])
	byCls = {}
	for i in a2:
		info = GC.getBuildingInfo(i)
		k = info.getMaxGlobalInstances() > 0 and "WW" or (info.getMaxPlayerInstances() > 0 and "NW" or "ordinary")
		byCls[k] = byCls.get(k, 0) + 1
	missing = [bshort(i) for i in MG["r9"] if not c.hasBuilding(i)]
	inactive = [bshort(i) for i in MG["r9"] if c.hasBuilding(i) and not c.isActiveBuilding(i)]
	note("MEGA", "%s: %d live buildings before Nanotech, %d live Nanotech-Stellar, %d round-9 (%s) built, %d resources handed out, %.1f s; round-9 "
		"buildings NOT built here (%d): %s; built but inactive: %s" % (label, len(a0), len(a1), nr9, byCls, nb, time.clock() - t0, len(missing),
		missing[:60], inactive))
	compare("%s live Nanotech-Stellar (S0 -> S1)" % label, s0, s1)
	compare("%s round 9 (S1 -> S2)" % label, s1, s2)
	note("MEGA", "%s food ceiling %d -> %d (%+d), happiness ceiling %d -> %d (%+d)" % (label, f1, f2, f2 - f1, h1, h2, h2 - h1))
	check("MEGA", f2 - f1 <= 15, "%s: round 9 raises the food ceiling by %d citizens (guide 5: at most 15)" % (label, f2 - f1))
	MG.setdefault("mega", []).append((label, s0, s1, s2, f1, f2, h1, h2))
	return c


def academy(c, label):
	ids = [T(t) for t in ACADEMY]
	if [1 for i in ids if i < 0 or not c.hasBuilding(i)]:
		bad("ACAD", "%s: the Academy line is not complete in the city: %s" % (label, [ACADEMY[k] for k in xrange(5) if ids[k] < 0 or not c.hasBuilding(ids[k])]))
		return
	P = c.getPopulation()
	w = [c.getCommerceRate(1), c.getBaseCommerceRate(1), c.getCommerceRateModifier(1)]
	per = [c.getBuildingCommerceByBuilding(1, i) for i in ids]
	for i in ids:
		c.changeHasBuilding(i, False)
	settle(c, P)
	wo = [c.getCommerceRate(1), c.getBaseCommerceRate(1), c.getCommerceRateModifier(1)]
	for i in ids:
		c.changeHasBuilding(i, True)
	settle(c, P)
	again = c.getCommerceRate(1)
	note("ACAD", "%s, %d citizens: research %d with the Academy line, %d without (%+d = %.1f percent of the city's research); base research %d / %d "
		"(%+d), research modifier %d / %d percent; research per building (getBuildingCommerceByBuilding): %s; back %d" % (label, P, w[0], wo[0],
		w[0] - wo[0], 100.0 * (w[0] - wo[0]) / max(1, w[0]), w[1], wo[1], w[1] - wo[1], w[2], wo[2], ", ".join(["%s %d" % (bshort(ids[k]), per[k])
		for k in xrange(5)]), again))
	check("ACAD", w[0] > wo[0] and again == w[0], "%s: the Academy line adds %d research at %d citizens (charter 20 + Lyceum 25 hundredths per "
		"citizen = %d base before modifiers, plus the flat research of the five)" % (label, w[0] - wo[0], P, 45 * P / 100))


def venus():
	vt = [GC.getTerrainInfo(t).getType() for t in xrange(GC.getNumTerrainInfos()) if GC.getTerrainInfo(t).getType().startswith("TERRAIN_VENUS")]
	vi = [T(t) for t in vt]
	sol = [t for t, cats in MG["tcats"].items() if "MAPCATEGORY_SOLAR_SYSTEM" in cats and t.find("VENUS") < 0]

	def nearVenus(p):
		return len([q for q in ring(p.getX(), p.getY()) if q.getTerrainType() in vi]) > 0
	MAP = GC.getMap()
	nV = len([1 for k in xrange(MAP.numPlots()) if MAP.plotByIndex(k).getTerrainType() in vi])
	c = found("VEN", ["TERRAIN_INNER_SOLAR_SYSTEM"] + [t for t in sol if t != "TERRAIN_INNER_SOLAR_SYSTEM"], [], 30, nearVenus)
	if c is None:
		bad("VENUS", "no solar-system plot of the map has a Venus plot in its radius (%d Venus plots on the map: %s)" % (nV, vt))
		return
	vs = [(q.getX(), q.getY(), GC.getTerrainInfo(q.getTerrainType()).getType().replace("TERRAIN_", "")) for q in ring(c.getX(), c.getY()) if q.getTerrainType() in vi]
	note("VENUS", "%s at (%d,%d) on %s; Venus plots of the map in its radius: %s (%d Venus plots on the map)" % (asc(c.getName()), c.getX(), c.getY(),
		GC.getTerrainInfo(c.plot().getTerrainType()).getType(), vs, nV))


def venusLater():
	c = city("VEN")
	if c is None:
		return
	i = T("BUILDING_HZ_VENUS_SPIN_WORKS")
	core = T(CORE["SOL"])
	if core >= 0 and not c.hasBuilding(core):
		c.changeHasBuilding(core, True)
	c.setPopulation(60)
	can = c.canConstruct(i, True, False, False)
	vis = c.canConstruct(i, False, True, False)
	r = [x for x in MG["rows"] if x[0] == "B" and x[1] == "BUILDING_HZ_VENUS_SPIN_WORKS"]
	check("VENUS", can, "a deep-space city beside the Venus disc (%s, categories of its plot %s) with every technology can build The Venus Spin Works: %s "
		"(visible %s; its XML: %s)" % (asc(c.getName()), MG["tcats"].get(GC.getTerrainInfo(c.plot().getTerrainType()).getType()), can, vis,
		r and ";".join(["%s=%s" % kv for kv in r[0][3].items() if kv[0] in ("cats", "terr", "incity", "tech")]) or "?"))


# ------------------------------------------------------------------------------------------------------- driver
def onStart():
	GAME = GC.getGame()
	MG["p0"] = GAME.getActivePlayer()
	MG["t0"] = GAME.getGameTurn()
	MG["mode"] = cfg.get("scn_mode", "cis")
	n = readLists()
	MG["eNano"] = T("C2C_ERA_NANOTECH")
	MG["eTrans"] = T("C2C_ERA_TRANSHUMAN")
	MG["eGal"] = T("C2C_ERA_GALACTIC")
	o = T("GAMEOPTION_NO_WONDER_LIMIT")
	if o >= 0:
		GAME.setOption(GameOptionTypes(o), True)
	if not GAME.isOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES):
		GAME.setOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES, True)
	pl = GC.getPlayer(MG["p0"])
	for c in pl.cities():
		MG["taken"].append((c.getX(), c.getY()))
	log("R9 MEGA start (mode %s): turn %d, map %s (%s), %d list rows, %d round-9 buildings; player %d; eras Nanotech %d Transhuman %d Galactic %d; "
		"no wonder limit %s; cities of the player %d" % (MG["mode"], MG["t0"], GC.getMap().getMapScriptName(), GC.getWorldInfo(GC.getMap().getWorldSize()).getType(), n,
		len(MG["r9"]), MG["p0"], MG["eNano"], MG["eTrans"], MG["eGal"], o >= 0 and GAME.isOption(GameOptionTypes(o)), pl.getNumCities()))
	# one part per game: a world wonder, once built, can never be built again in that game (CvCity::setupBuilding keeps its
	# created count when it is taken away), so each measured city needs a game of its own
	m = MG["mode"]
	if m == "cis":
		run("setup", found, "CIS", ["TERRAIN_CISLUNAR_SPACE"], rawFor("MAPCATEGORY_CISLUNAR"), 30)
	elif m == "sol":
		run("setup", found, "SOL", ["TERRAIN_INNER_SOLAR_SYSTEM"], rawFor("MAPCATEGORY_SOLAR_SYSTEM"), 30)
		run("VENUS", venus)
	elif m.startswith("era"):
		run("setup", found, "E" + m[3:], ["TERRAIN_CISLUNAR_SPACE"], [], 2)
	elif m.startswith("r3era"):
		run("setup", found, "E" + m[5:], ["TERRAIN_CISLUNAR_SPACE"], [], 2)


def onTurn(iTurn):
	if MG["done"] or MG["t0"] is None:
		return
	MG["done"] = 1
	pl = GC.getPlayer(MG["p0"])
	note("setup", "anarchy %s, cities %d" % (pl.isAnarchy(), pl.getNumCities()))
	iCap = T("TECH_KARDASHEV_ASCENSION")
	m = MG["mode"]
	stages = (("E1", "end of Nanotech", lambda i, info: info.getEra() <= MG["eNano"]),
		("E2", "end of Transhuman", lambda i, info: info.getEra() <= MG["eTrans"]),
		("E3", "late Stellar (all but the capstone)", lambda i, info: i != iCap),
		("E4", "with the capstone", lambda i, info: 1))
	if m.startswith("era") or m.startswith("r3era"):
		k = int(m[-1:])
		n = grantUpTo(stages[k - 1][2])
		note("ERA", "%s: %d technologies granted" % (stages[k - 1][1], n))
		run("ERA", eraStage, stages[k - 1][0], stages[k - 1][1], m.startswith("r3era"))
	else:
		grantUpTo(stages[3][2])
		if m == "cis":
			c = run("MEGA", mega, "CIS", "cislunar 340")
			if c is not None:
				run("ACAD", academy, c, "cislunar 340")
		elif m == "sol":
			run("MEGA", mega, "SOL", "deep space 340")
			run("VENUS", venusLater)
	lines = []
	if MG["snaps"]:
		lines.append("tag\t" + "\t".join(sorted([k for k in MG["snaps"][0].keys() if k != "tag"])))
	for s in MG["snaps"]:
		lines.append(s["tag"] + "\t" + "\t".join([str(s[k]) for k in sorted([k for k in s.keys() if k != "tag"])]))
	wfile("mega_snapshots.tsv", lines)
	run("LOG", pyErrCheck, "LOG")
	summary()
	finish("firmament_mega done")
