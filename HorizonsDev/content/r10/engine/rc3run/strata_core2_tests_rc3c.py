# COPY rc3c by r10-bench (2026-11-17, C2): + autoplay placement delayed by scn_delay turns.
# (based on) COPY rc3b by r10-bench (2026-11-17) for the C1 rerun: + landPlots nearest the capital, city grown to 6, a connected test resource, rules one turn later, R12 diagnostics.
# (based on the F1 copy: + scn_optionoff=1 (see onStart) + ensureCity() (player 0 founds its capital first).
# Scenario for the bench hook (Python 2.4): round 10 "Strata", step E2 - the game tests of ENGINE_MAP_CORE F rows
# 5-9 on a new game.  PREPARED, NOT RUN by its author.  Commands and pass criteria: R10\ENGINE_CORE2_BUILD.md 7.
# Needs DLL rebuilt8-e2, core1's XML (option entry, texts, schema) and core2's merge file (tagged layers).
# The hook predefines log, cfg, fail, finish, outdir.  Lines: "E2 OK <test> ..." / "E2 FAIL <test> ..." / "E2 ...".
#   scn_mode=rules     tests R1-R8, R10, R11 at once on player 0's land, then "E2 DONE" (option must be ON)
#   scn_mode=off       the same tile in a game with the option OFF: a tagged type replaces the primary (rebuilt7g play)
#   scn_mode=autoplay  layers on scn_n (default 40) plots of every player, validator; after scn_turns (default 50) game
#                      turns of autoplay the full validator with sight (R9), then "E2 DONE"
#   scn_seed           random seed of the mutation loop (default 1); scn_loop number of mutations (default 600)
from CvPythonExtensions import *
import random
GC = CyGlobalContext()
ST = {"ok": 0, "fail": 0, "t0": None}


def T(s):
	return GC.getInfoTypeForString(s)


def cfgInt(key, default):
	try:
		return int(cfg.get(key, default))
	except:
		return default


def ok(name, text):
	ST["ok"] += 1
	log("E2 OK %s %s" % (name, text))


def bad(name, text):
	ST["fail"] += 1
	log("E2 FAIL %s %s" % (name, text))


def check(name, cond, text):
	if cond:
		ok(name, text)
	else:
		bad(name, text)


def nm(e):
	if e < 0:
		return "NONE"
	return GC.getImprovementInfo(e).getType()


def layers(p):
	return "%s + [%s, %s]" % (nm(p.getImprovementType()), nm(p.getAdditionalImprovementType(0)), nm(p.getAdditionalImprovementType(1)))


def optionOn():
	try:
		return CyGame().isOption(GameOptionTypes.GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS)
	except:
		return False


def landPlots(iPlayer, n):
	# rc3b (r10-bench): nearest to the player's capital first (was: map index order), so that the test plots lie in
	# or near the capital's radius
	out = []
	m = GC.getMap()
	cap = GC.getPlayer(iPlayer).getCapitalCity()
	cx, cy = -1, -1
	try:
		if cap.getOwner() >= 0:
			cx, cy = cap.getX(), cap.getY()
	except:
		pass
	for i in range(m.numPlots()):
		p = m.plotByIndex(i)
		if p.getOwner() == iPlayer and not p.isWater() and not p.isCity() and not p.isPeak() and p.getBonusType(-1) < 0:
			d = 0
			if cx >= 0:
				d = max(abs(p.getX() - cx), abs(p.getY() - cy))
			out.append((d, i, p))
	out.sort()
	return [x[2] for x in out[:n]]


def reset(p):
	p.clearImprovements()
	return p


def techs(types):
	team = GC.getTeam(GC.getPlayer(0).getTeam())
	for t in types:
		if t < 0:
			continue
		tech = GC.getImprovementInfo(t).getPrereqTech()
		if tech >= 0 and not team.isHasTech(tech):
			team.setHasTech(tech, True, 0, False, False)


def validatorClean(text):
	return text.find("MISMATCH") < 0


def run(name, fn):
	try:
		fn()
	except:
		import traceback
		bad(name, "exception: " + traceback.format_exc().replace("\n", " | "))


def r12diag(tag, p, eBuild, eImp):
	# rc3b (r10-bench): why does canBuild refuse?  Walk the conditions and log them all.
	team = GC.getPlayer(0).getTeam()
	tm = GC.getTeam(team)
	bi = GC.getBuildInfo(eBuild)
	ii = GC.getImprovementInfo(eImp)
	t1 = bi.getTechPrereq()
	t2 = ii.getPrereqTech()
	tf = -1
	try:
		if p.getFeatureType() >= 0:
			tf = bi.getFeatureTech(p.getFeatureType())
	except:
		tf = -2
	workers = [GC.getUnitInfo(u).getType() for u in range(GC.getNumUnitInfos()) if GC.getUnitInfo(u).hasBuild(BuildTypes(eBuild))][:4]
	city = p.getWorkingCity()
	wc = "none"
	try:
		if city.getOwner() >= 0:
			wc = "(%d,%d)" % (city.getX(), city.getY())
	except:
		pass
	log("E2 R12diag %s at (%d,%d): plotType %d terrain %s feature %d owner %d team %d | build tech %d has %s, improvement tech %d has %s, feature tech %d has %s | canHaveImprovement %s (potential %s) | hillsMakesValid %s requiresFlatlands %s requiresRiverSide %s | river %s | working city %s | workers %s | canBuild %s (testVisible %s) | layers %s" % (
		tag, p.getX(), p.getY(), int(p.getPlotType()), GC.getTerrainInfo(p.getTerrainType()).getType(), p.getFeatureType(), p.getOwner(), team,
		t1, t1 < 0 or tm.isHasTech(t1), t2, t2 < 0 or tm.isHasTech(t2), tf, tf < 0 or tm.isHasTech(tf),
		p.canHaveImprovement(eImp, team, False), p.canHaveImprovement(eImp, team, True),
		ii.isHillsMakesValid(), ii.isRequiresFlatlands(), ii.isRequiresRiverSide(), p.isRiver(), wc, ",".join(workers),
		p.canBuild(eBuild, 0, False), p.canBuild(eBuild, 0, True), layers(p)))


def rules():
	FARM, MINE, WIND, TURBINE, TOWER, SOLAR, MILL = [T(s) for s in ("IMPROVEMENT_FARM", "IMPROVEMENT_MINE", "IMPROVEMENT_WINDMILL",
		"IMPROVEMENT_MODERN_WINDMILL", "IMPROVEMENT_WOODEN_WATCHTOWER", "IMPROVEMENT_SOLAR_PANELS", "IMPROVEMENT_WATERMILL")]
	techs([FARM, MINE, WIND, TURBINE, TOWER, SOLAR, MILL])
	log("E2 option %s; layer flags: turbine %d solar %d tower %d; families turbine %d windmill %d" % (optionOn(),
		GC.getImprovementInfo(TURBINE).isSecondaryLayer(), GC.getImprovementInfo(SOLAR).isSecondaryLayer(), GC.getImprovementInfo(TOWER).isSecondaryLayer(),
		GC.getImprovementInfo(TURBINE).getLayerFamily(), GC.getImprovementInfo(WIND).getLayerFamily()))
	plots = landPlots(0, 30)
	if len(plots) < 12:
		bad("SETUP", "player 0 owns only %d bonus-free land plots" % len(plots))
		return
	ST["plots"] = plots

	def r1():
		p = reset(plots[0])
		p.setImprovementType(FARM)
		before = [p.getYield(y) for y in range(3)]
		check("R1a turbine-allowed-on-farm", p.getPlacementRefusal(TURBINE) == 0, "refusal %d on %s" % (p.getPlacementRefusal(TURBINE), layers(p)))
		p.setImprovementType(TURBINE)
		check("R1b turbine-beside-farm", p.getImprovementType() == FARM and p.getAdditionalImprovementType(0) == TURBINE, layers(p))
		want = [before[y] + p.calculateImprovementYieldChange(TURBINE, y, 0, False) for y in range(3)]
		got = [p.getYield(y) for y in range(3)]
		check("R1c yields-add-up", got == want, "plot yields %s, farm alone %s + turbine = %s" % (got, before, want))
	run("R1", r1)

	def r2():
		p = reset(plots[1])
		p.setImprovementType(FARM)
		check("R2a solar-refused-on-farm", p.getPlacementRefusal(SOLAR) == 4, "refusal %d (4 = land use)" % p.getPlacementRefusal(SOLAR))
		p.setImprovementType(MINE)
		check("R2b solar-allowed-on-mine", p.getPlacementRefusal(SOLAR) == 0, "refusal %d on %s" % (p.getPlacementRefusal(SOLAR), layers(p)))
	run("R2", r2)

	def r3():
		p = reset(plots[2])
		p.setImprovementType(FARM)
		p.setImprovementType(WIND)
		p.setImprovementType(TOWER)
		check("R3a two-places-filled", p.getNumAdditionalImprovements() == 2, layers(p))
		check("R3b third-refused", p.getPlacementRefusal(MILL) == 3, "refusal %d (3 = no free place) on %s" % (p.getPlacementRefusal(MILL), layers(p)))
	run("R3", r3)

	def r4():
		p = reset(plots[3])
		p.setImprovementType(FARM)
		p.setImprovementType(WIND)
		p.setImprovementType(TOWER)
		p.setImprovementType(TURBINE)
		check("R4a family-upgrade-in-place", p.getAdditionalImprovementType(0) == TURBINE and p.getAdditionalImprovementType(1) == TOWER, layers(p))
		check("R4b no-downgrade-by-building", p.getPlacementRefusal(WIND) == 2, "refusal %d (2 = downgrade)" % p.getPlacementRefusal(WIND))
	run("R4", r4)

	def r5():
		p = reset(plots[4])
		p.setImprovementType(MINE)
		p.setImprovementType(SOLAR)
		has = p.getAdditionalImprovementType(0) == SOLAR
		p.setImprovementType(FARM)
		check("R5 primary-build-destroys-conflicting", has and p.getImprovementType() == FARM and p.getNumAdditionalImprovements() == 0, layers(p))
	run("R5", r5)

	def r6():
		pl = GC.getPlayer(0)
		city = pl.firstCity(False)[0]
		target = None
		for dx in range(-3, 4):
			for dy in range(-3, 4):
				q = GC.getMap().plot(city.getX() + dx, city.getY() + dy)
				if target is None and q is not None and (dx or dy) and not q.isWater() and not q.isCity() and city.isWorkingPlot(q):
					target = q
		if target is None:
			bad("R6", "no worked land plot in the first city")
			return
		reset(target)
		target.setImprovementType(FARM)
		p0 = [target.getYield(y) for y in range(3)]
		c0 = [city.getYieldRate(y) for y in range(3)]
		target.setImprovementType(TURBINE)
		p1 = [target.getYield(y) for y in range(3)]
		c1 = [city.getYieldRate(y) for y in range(3)]
		add = [target.calculateImprovementYieldChange(TURBINE, y, 0, False) for y in range(3)]
		# the city total includes its % modifiers: it must move in the same direction as the tile, by at least the tile's change
		same = True
		for y in range(3):
			d = p1[y] - p0[y]
			if d != add[y] or (d > 0 and c1[y] - c0[y] < d) or (d < 0 and c1[y] - c0[y] > d) or (d == 0 and c1[y] != c0[y]):
				same = False
		v = target.validateLayers()
		check("R6 worked-farm-plus-turbine", same and target.getAdditionalImprovementType(0) == TURBINE and validatorClean(v),
			"tile %s -> %s (turbine adds %s), city %s -> %s, tile %s %s" % (p0, p1, add, c0, c1, layers(target), v.replace("\n", " | ")))
	run("R6", r6)

	def r7():
		pl = GC.getPlayer(0)
		m = GC.getMap()
		p = None
		for i in range(m.numPlots()):
			q = m.plotByIndex(i)
			if q.getOwner() == 0 and not q.isCity() and q.getBonusType(pl.getTeam()) >= 0 and q.isConnectedToCapital(0):
				p = q
				break
		if p is None:
			bad("R7", "no owned resource plot connected to the capital")
			return
		b = p.getBonusType(pl.getTeam())
		traders = [e for e in range(GC.getNumImprovementInfos()) if GC.getImprovementInfo(e).isImprovementBonusTrade(b) and not GC.getImprovementInfo(e).isActsAsCity()]
		if len(traders) < 2:
			bad("R7", "fewer than two improvements trade %s" % GC.getBonusInfo(b).getType())
			return
		reset(p)
		base = pl.getNumAvailableBonuses(b)
		p.setImprovementType(traders[0])
		p.changeImprovementInLayer(1, traders[1])	# debug writer: a second provider
		two = pl.getNumAvailableBonuses(b)
		v1 = p.validateMapLayers(False)
		p.setImprovementType(-1)
		one = pl.getNumAvailableBonuses(b)
		v2 = p.validateMapLayers(False)
		p.clearImprovements()
		zero = pl.getNumAvailableBonuses(b)
		check("R7 resource-kept-by-the-other-provider", two == base + 1 and one == two and zero == base and validatorClean(v1 + v2),
			"%s: bare %d, two providers %d, one %d, none %d; validator %s" % (GC.getBonusInfo(b).getType(), base, two, one, zero, validatorClean(v1 + v2) and "clean" or "MISMATCH"))
	run("R7", r7)

	def r8():
		rnd = random.Random(cfgInt("scn_seed", 1))
		comp = [e for e in range(GC.getNumImprovementInfos()) if GC.getImprovementInfo(e).isSecondaryLayer()]
		prim = [FARM, MINE, T("IMPROVEMENT_COTTAGE"), T("IMPROVEMENT_PASTURE"), -1]
		pool = plots[10:30]
		n = cfgInt("scn_loop", 600)
		bads = 0
		for k in range(n):
			p = pool[rnd.randrange(len(pool))]
			op = rnd.randrange(7)
			if op == 0:
				p.setImprovementType(comp[rnd.randrange(len(comp))])
			elif op == 1:
				p.setImprovementType(prim[rnd.randrange(len(prim))])
			elif op == 2:
				p.removeAdditionalImprovementType(p.getAdditionalImprovementType(rnd.randrange(2)))
			elif op == 3:
				p.pillageImprovement()
			elif op == 4:
				p.clearImprovements()
			elif op == 5:
				p.changeImprovementInLayer(1 + rnd.randrange(2), comp[rnd.randrange(len(comp))])
			else:
				p.setImprovementType(-1)
			v = p.validateLayers()
			if not validatorClean(v):
				bads += 1
				if bads <= 5:
					log("E2 R8 mutation %d op %d: %s" % (k, op, v.replace("\n", " | ")))
			if k % 100 == 99:
				vm = p.validateMapLayers(False)
				if not validatorClean(vm):
					bads += 1
					log("E2 R8 map after %d mutations: %s" % (k + 1, vm.replace("\n", " | ")[:1500]))
		vm = p.validateMapLayers(True)
		check("R8 mutation-loop", bads == 0 and validatorClean(vm), "%d mutations, %d dirty checks; final %s" % (n, bads, vm.strip().split("\n")[-1]))
	run("R8", r8)

	def r10():
		p = reset(plots[5])
		p.setImprovementType(FARM)
		p.setImprovementType(WIND)
		p.setImprovementType(TOWER)
		if p.getRouteType() < 0:
			p.setRouteType(T("ROUTE_TRAIL"))
		order = []
		for k in range(12):
			t = p.getPillageImprovementType()
			if t < 0:
				break
			order.append(p.getLayerOfImprovement(t))
			p.pillageImprovement()
		mono = True
		for k in range(1, len(order)):
			if order[k] > order[k - 1]:
				mono = False
		check("R10 pillage-order", len(order) >= 3 and order[0] == 2 and mono and p.getRouteType() >= 0 and p.getPillageImprovementType() < 0,
			"layers hit %s, then the road %d" % (order, p.getRouteType()))
	run("R10", r10)

	def r12():
		# rc2, decision 24 item 2: a complementary build may not clear the feature its PRIMARY needs
		LUMBER, FOREST = T("IMPROVEMENT_LUMBERJACK"), T("FEATURE_FOREST")
		BWIND, BAIR = T("BUILD_WINDMILL"), T("BUILD_HZ_AIRBORNE_WIND")
		techs([LUMBER, WIND])
		team = GC.getTeam(GC.getPlayer(0).getTeam())
		for b in (BWIND, BAIR):
			if b < 0:
				continue
			# the build's own tech and the tech that lets it clear a forest (so that a refusal is the rule's, not a tech's)
			for getter in ("getTechPrereq", "getFeatureTech"):
				try:
					if getter == "getTechPrereq":
						tech = GC.getBuildInfo(b).getTechPrereq()
					else:
						tech = GC.getBuildInfo(b).getFeatureTech(FOREST)
				except:
					tech = -1
				if tech >= 0 and not team.isHasTech(tech):
					team.setHasTech(tech, True, 0, False, False)
		p = reset(plots[6])
		p.setPlotType(PlotTypes.PLOT_HILLS, True, True)
		p.setFeatureType(FOREST, 0)
		r12diag("before R12z (forest hill)", p, BWIND, WIND)
		# control: without the Lumberjack the Windmill may clear the forest (else R12a would prove nothing)
		check("R12z windmill-allowed-on-bare-forest-hill", p.getFeatureType() == FOREST and p.canBuild(BWIND, 0, False),
			"forest %d, canBuild(windmill) %d" % (p.getFeatureType() == FOREST, p.canBuild(BWIND, 0, False)))
		p.setImprovementType(LUMBER)
		ok12 = p.getImprovementType() == LUMBER and p.getFeatureType() == FOREST
		check("R12a windmill-refused-on-lumberjack-forest", ok12 and not p.canBuild(BWIND, 0, False),
			"tile %s, forest %d, canBuild(windmill) %d" % (layers(p), p.getFeatureType() == FOREST, p.canBuild(BWIND, 0, False)))
		if BAIR >= 0:
			techs([T("IMPROVEMENT_HZ_AIRBORNE_WIND")])
			check("R12c airborne-wind-allowed-on-the-forest", p.canBuild(BAIR, 0, False), "canBuild(airborne wind) on %s" % layers(p))
		else:
			log("E2 R12c SKIP: BUILD_HZ_AIRBORNE_WIND is not in this game (content batch GS)")
		p.setImprovementType(-1)
		p.setFeatureType(-1, -1)
		r12diag("before R12b (bare hill)", p, BWIND, WIND)
		check("R12b windmill-allowed-on-bare-hill", p.canBuild(BWIND, 0, False), "canBuild(windmill) on a bare hill %d" % p.canBuild(BWIND, 0, False))
	run("R12", r12)

	def r11():
		help = CyGameTextMgr().getImprovementHelp(SOLAR, True)
		check("R11 pedia-names-layer-and-refusals", help.find(CyTranslator().getText("TXT_KEY_LANDUSE_CROPLAND", ())) >= 0,
			"solar help mentions cropland (%d chars)" % len(help))
	run("R11", r11)


def off():
	FARM, WIND = T("IMPROVEMENT_FARM"), T("IMPROVEMENT_WINDMILL")
	techs([FARM, WIND])
	p = reset(landPlots(0, 1)[0])
	p.setImprovementType(FARM)
	p.setImprovementType(WIND)
	check("OFF tagged-type-replaces-primary", not optionOn() and p.getImprovementType() == WIND and p.getNumAdditionalImprovements() == 0, "option %s, %s" % (optionOn(), layers(p)))


def autoplayStart():
	rnd = random.Random(cfgInt("scn_seed", 1))
	comp = [e for e in range(GC.getNumImprovementInfos()) if GC.getImprovementInfo(e).isSecondaryLayer()]
	n = cfgInt("scn_n", 40)
	placed = 0
	for iP in range(GC.getMAX_PC_PLAYERS()):
		if not GC.getPlayer(iP).isAlive():
			continue
		for p in landPlots(iP, n):
			e = comp[rnd.randrange(len(comp))]
			if p.canPlaceImprovement(e, GC.getPlayer(iP).getTeam()):
				p.setImprovementType(e)
				placed += 1
	v = GC.getMap().plotByIndex(0).validateMapLayers(True)
	log("E2 R9 start: %d complementary improvements placed; %s" % (placed, v.strip().split("\n")[-1]))
	check("R9a validator-at-start", validatorClean(v), v.replace("\n", " | ")[:1500])


def setupResource(c):
	# rc3b (r10-bench): R7 needs an owned resource plot connected to the capital, traded by at least two improvements.
	# Pick the first bonus with >= 2 trading improvements, put it on the nearest owned land plot beside the capital,
	# give that plot a road and the team the bonus's reveal / trade techs.
	team = GC.getTeam(GC.getPlayer(0).getTeam())
	road = GC.getInfoTypeForString("ROUTE_ROAD")
	for b in range(GC.getNumBonusInfos()):
		info = GC.getBonusInfo(b)
		traders = [e for e in range(GC.getNumImprovementInfos()) if GC.getImprovementInfo(e).isImprovementBonusTrade(b) and not GC.getImprovementInfo(e).isActsAsCity()]
		if len(traders) < 2:
			continue
		for t in (info.getTechReveal(), info.getTechCityTrade()):
			if t >= 0 and not team.isHasTech(t):
				team.setHasTech(t, True, 0, False, False)
		for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
			p = GC.getMap().plot(c.getX() + dx, c.getY() + dy)
			if p is None or p.getX() < 0 or p.isWater() or p.isPeak() or p.isCity() or p.getOwner() != 0:
				continue
			if p.getBonusType(-1) >= 0:
				continue
			p.setBonusType(b)
			if road >= 0:
				p.setRouteType(road)
			log("E2 setup: resource %s at (%d,%d) with a road; traders %d; revealed %s" % (info.getType(), p.getX(), p.getY(), len(traders), p.getBonusType(team.getID()) >= 0))
			return
	log("E2 setup: no plot for a test resource")


def fillOwned(c):
	# run rc3_rules2: a coastal start owns only 1 bonus-free land plot after founding; rules() wants >= 12 of 30.
	# Give player 0 the bonus-free, unowned land plots nearest the capital (rings 1-8) until 30 are owned.
	# run rc3_rules6: the turn's culture pass takes that ownership away again, so rules() calls this once more first.
	m = GC.getMap()
	for d in range(1, 9):
		if len(landPlots(0, 30)) >= 30:
			break
		for dx in range(-d, d + 1):
			for dy in range(-d, d + 1):
				if max(abs(dx), abs(dy)) != d:
					continue
				p = m.plot(c.getX() + dx, c.getY() + dy)
				if p is None or p.getX() < 0 or p.isWater() or p.isPeak() or p.isCity() or (p.getOwner() >= 0 and p.getOwner() != 0) or p.getBonusType(-1) >= 0:
					continue
				p.setOwner(0)


def ensureCity():
	# r10-bench 2026-11-17 (copy for F1): at onStart of a quickstart game player 0 has no city and owns no plot, so
	# landPlots() finds nothing ("E2 FAIL SETUP player 0 owns only 0 bonus-free land plots" in run rc3_rules,
	# IndexError in rc3_off).  Found the capital on the starting plot (as the round-10 probe scenario did).
	pl = GC.getPlayer(0)
	if pl.getNumCities() > 0:
		return
	sp = pl.getStartingPlot()
	c = pl.initCity(sp.getX(), sp.getY())
	# run rc3_rules7: canBuild refuses (not testVisible) on a plot owned by script but outside the owner's culture range
	# (CvPlot::canBuild: "!isInCultureRangeOfCityByPlayer(getOwner())"); give the capital culture so that its range
	# covers the test plots after the first turn.
	c.changeCulture(0, 20000, True)
	fillOwned(c)
	c.setPopulation(6)
	setupResource(c)
	log("E2 setup: capital founded for player 0 at (%d,%d); owned bonus-free land plots now %d" % (c.getX(), c.getY(), len(landPlots(0, 99))))


def onStart():
	mode = cfg.get("scn_mode", "rules")
	if mode != "autoplay":
		ensureCity()
	# r10-bench 2026-11-17 (copy for test C7): scn_optionoff=1 switches the game option OFF through CyGame.setOption at the
	# start of the run, instead of editing the staged CIV4GameOptionInfos.xml
	if cfg.get("scn_optionoff") == "1":
		CyGame().setOption(GameOptionTypes.GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS, False)
		log("E2 option switched OFF by script: isOption now %s" % optionOn())
	log("E2 START mode %s, option %s" % (mode, optionOn()))
	if mode == "rules" and cfg.get("scn_wait", "1") == "1":
		ST["pending"] = mode
		log("E2 setup done; the rules run at the next game turn (the city has worked its plots by then)")
		return
	if mode == "rules":
		rules()
	elif mode == "off":
		run("OFF", off)
	elif mode == "autoplay":
		# rc3c (r10-bench): at onStart no AI player owns land yet (settlers only), so the placement waits scn_delay
		# (default 10) game turns; the scn_turns count starts after the placement.
		ST["delay_until"] = CyGame().getGameTurn() + cfgInt("scn_delay", 10)
		log("E2 R9: placement waits until game turn %d" % ST["delay_until"])
		return
	log("E2 SUMMARY ok %d fail %d" % (ST["ok"], ST["fail"]))
	log("E2 DONE")
	finish("e2 " + mode)


def onTurn(iTurn):
	if ST.get("pending") == "rules" and iTurn >= 1:
		ST["pending"] = None
		c = GC.getPlayer(0).getCapitalCity()
		worked = []
		for dx in range(-3, 4):
			for dy in range(-3, 4):
				q = GC.getMap().plot(c.getX() + dx, c.getY() + dy)
				try:
					if q is not None and q.getX() >= 0 and (dx or dy) and c.isWorkingPlot(q):
						worked.append("(%d,%d)" % (q.getX(), q.getY()))
				except:
					pass
		log("E2 turn %d: capital pop %d works %s; owned bonus-free land plots %d" % (iTurn, c.getPopulation(), " ".join(worked), len(landPlots(0, 99))))
		fillOwned(c)
		log("E2 turn %d: after re-filling, owned bonus-free land plots %d" % (iTurn, len(landPlots(0, 99))))
		rules()
		log("E2 SUMMARY ok %d fail %d" % (ST["ok"], ST["fail"]))
		log("E2 DONE")
		finish("e2 rules")
		return
	if ST.get("delay_until") is not None and iTurn >= ST["delay_until"]:
		ST["delay_until"] = None
		ST["t0"] = iTurn
		owned = [len(landPlots(i, 9999)) for i in range(GC.getMAX_PC_PLAYERS()) if GC.getPlayer(i).isAlive()]
		log("E2 R9 turn %d: owned bonus-free land plots per player %s" % (iTurn, owned))
		run("R9a", autoplayStart)
		return
	if ST["t0"] is None:
		return
	if iTurn - ST["t0"] >= cfgInt("scn_turns", 50):
		v = GC.getMap().plotByIndex(0).validateMapLayers(True)
		check("R9b counters-after-autoplay", validatorClean(v), v.replace("\n", " | ")[:3000])
		log("E2 SUMMARY ok %d fail %d" % (ST["ok"], ST["fail"]))
		log("E2 DONE")
		ST["t0"] = None
		finish("e2 autoplay")
