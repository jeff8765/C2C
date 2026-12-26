# Scenario for the bench hook (Python 2.4, runs inside the game): THE 17 NEW MAP RESOURCES of round 7 "Tapestry"
# (batch TR) in a new game on the real install (Stage 2, step 4; ENGINE_FACTS_R7_BONUS (d)).  Commands and results:
# bench\TAPESTRY_TESTS.md.  Uses the helpers of tapestry_buildings.py and the rows of r7_lists.tsv.
#   G1   every BONUS_HZ_* of the batch is in the game; its font character is the cell the glyph table names
#   G3   the copies on this new map: all on Earth plots, the sea resources on water, counts beside the simulated
#        range (bonus_counts.tsv; the comparison with the simulation and with a baseline map of the same seed is
#        tapestry_offline.py g3)
#   G9   none of the 17 is a start "sweetener" (isNormalize false); what lies round the starting plots
#   G5   the improvement merge entries: every improvement of the chains still knows its old resources (trade,
#        makes-valid, yields as the mod's XML has them) and knows the new ones as written; on a plot with the
#        resource every chain stage can be built, the plot's yield with the stage = without the resource + the
#        resource's own yield + the stage's yield for it, the city next to it counts the resource; a stage left on
#        the plot with its upgrade time used up grows into the next stage within a turn
#   G6   a building that needs the resource in the radius: built with it; with the resource taken off the plot it
#        is switched off after the city's next turn
# ctl keys: scn_tests (default G1,G3,G9,G5,G6)
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "tapestry_buildings.py"), globals())
RS = {"tests": cfg.get("scn_tests", "G1,G3,G9,G5,G6").split(","), "done": 0, "stage": 0, "plots": {}, "up": [], "g6": None}


def wantR(t):
	return t in RS["tests"]


def sizeKey():
	s = GC.getWorldInfo(GC.getMap().getWorldSize()).getType()
	if s.find("DUEL") >= 0:
		return "duel"
	if s.find("STANDARD") >= 0:
		return "std"
	return ""


# ------------------------------------------------------------------------------------------------------------ G1
def g1():
	bads = []
	chars = []
	# the engine gives a resource the character (base + FontButtonIndex of its art define); the base is read from a
	# live resource (wheat) - it is 675 in the running game, not the 8900 of ENGINE_FACTS_R7_BONUS 3.2 / glyphs_TR.tsv
	base = -1
	iWheat = T("BONUS_WHEAT")
	if iWheat >= 0 and BK["counts"].has_key("FontIndexWheat"):
		base = GC.getBonusInfo(iWheat).getChar() - BK["counts"]["FontIndexWheat"]
	RS["fontbase"] = base
	for r in rows("R"):
		i = T(r[1])
		if i < 0:
			bads.append("%s is not in the game" % r[1])
			continue
		info = GC.getBonusInfo(i)
		ch = info.getChar()
		chars.append(ch)
		if base < 0 or not r[3].get("font") or ch != base + num(r[3], "font"):
			bads.append("%s: character %d, expected %d + cell %s" % (short(r[1]), ch, base, r[3].get("font", "?")))
		if num(r[3], "char") and num(r[3], "char") - 8900 != num(r[3], "font"):
			bads.append("%s: the glyph table's cell %d is not the art define's FontButtonIndex %s" % (short(r[1]), num(r[3], "char") - 8900, r[3].get("font", "?")))
		if not isText(info.getDescription()):
			bads.append("%s: no name" % short(r[1]))
		if T(r[3].get("reveal", "")) != info.getTechReveal() or T(r[3].get("trade", "")) != info.getTechCityTrade():
			bads.append("%s: reveal / trade technology differ from the XML" % short(r[1]))
	check("G1", not bads and len(chars) == 17, "the %d new map resources are in the game with name, reveal and trade technology as written; each font "
		"character is the engine's base (%d, read from wheat) + its cell of the glyph table: characters %d..%d = cells %d..%d %s" % (len(chars), base,
		min(chars or [0]), max(chars or [0]), min(chars or [0]) - base, max(chars or [0]) - base, bads[:6]))


# ------------------------------------------------------------------------------------------------------------ G3
def g3():
	MAP = GC.getMap()
	nB = GC.getNumBonusInfos()
	cnt = [0] * nB
	off = {}
	wet = {}
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		b = p.getBonusType(-1)
		if b < 0:
			continue
		cnt[b] += 1
		if GC.getBonusInfo(b).getType().startswith("BONUS_HZ_"):
			if EARTH not in plotCats(p):
				off[b] = off.get(b, 0) + 1
			if p.isWater():
				wet[b] = wet.get(b, 0) + 1
	lines = ["type\tcopies\tmap_count"]
	for b in xrange(nB):
		lines.append("%s\t%d\t%d" % (GC.getBonusInfo(b).getType(), cnt[b], MAP.getNumBonuses(b)))
	wfile("bonus_counts.tsv", lines)
	key = sizeKey()
	cells = []
	bads = []
	outside = []
	total = 0
	for r in rows("R"):
		b = T(r[1])
		if b < 0:
			continue
		n = cnt[b]
		total += n
		rng = r[3].get(key, "")
		words = "%s %d" % (short(r[1]).lower(), n)
		if rng:
			lo, hi = [int(x) for x in rng.split(":")]
			words += " (%d-%d)" % (lo, hi)
			if n < lo or n > hi:
				outside.append("%s %d" % (short(r[1]), n))
		cells.append(words)
		if off.get(b):
			bads.append("%s: %d copies on plots that are not Earth" % (short(r[1]), off[b]))
		sea = r[3].get("sea") == "1"
		if sea and wet.get(b, 0) != n:
			bads.append("%s: %d of %d copies are not on water" % (short(r[1]), n - wet.get(b, 0), n))
		if not sea and wet.get(b, 0):
			bads.append("%s: %d copies on water" % (short(r[1]), wet[b]))
		if MAP.getNumBonuses(b) != n:
			bads.append("%s: the map counts %d, the plots hold %d" % (short(r[1]), MAP.getNumBonuses(b), n))
	check("G3", not bads, "new map %s (%s, %d x %d plots): %d copies of the new resources, all on Earth plots, sea resources on water, land resources "
		"on land; copies (simulated range): %s; outside the simulated range: %s %s" % (GC.getMap().getMapScriptName(),
		GC.getWorldInfo(GC.getMap().getWorldSize()).getType(), MAP.getGridWidth(), MAP.getGridHeight(), total, ", ".join(cells), outside or "none", bads[:6]))


# ------------------------------------------------------------------------------------------------------------ G9
def g9():
	norm = []
	for r in rows("R"):
		b = T(r[1])
		if b >= 0 and GC.getBonusInfo(b).isNormalize():
			norm.append(short(r[1]))
	near = []
	nStart = 0
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		sp = pl.getStartingPlot()
		if sp is None or sp.getX() < 0:
			continue
		nStart += 1
		got = []
		for q in [sp] + fatCross(sp.getX(), sp.getY()):
			b = q.getBonusType(-1)
			if b >= 0 and GC.getBonusInfo(b).getType().startswith("BONUS_HZ_") and rowOf("R", GC.getBonusInfo(b).getType()) is not None:
				got.append(short(GC.getBonusInfo(b).getType()))
		if got:
			near.append("player %d: %s" % (iP, ",".join(got)))
	check("G9", not norm, "none of the 17 new resources is a start sweetener (isNormalize false) %s; new resources within two plots of the %d starting "
		"plots (by the ordinary placement): %s" % (norm, nStart, near or "none"))


# ------------------------------------------------------------------------------------------------------ G5 / G6
def struct(s):
	b, mv, tr, y = s.split(":")
	return b, int(mv), int(tr), [int(v) for v in y.split("/")]


def g5info():
	"""what the engine holds for the 13 merged improvements, new and old entries"""
	for r in rows("I"):
		imp = T(r[1])
		if imp < 0:
			bad("G5", "%s is not in the game" % r[1])
			continue
		info = GC.getImprovementInfo(imp)
		for key, words in (("new", "new resources of round 7"), ("old", "resources of the mod itself")):
			wrong = []
			n = 0
			for s in lst(r[3], key):
				bt, mv, tr, y = struct(s)
				b = T(bt)
				if b < 0:
					wrong.append("%s unknown" % bt)
					continue
				n += 1
				got = (int(info.isImprovementBonusMakesValid(b)), int(info.isImprovementBonusTrade(b)), [info.getImprovementBonusYield(b, k) for k in (0, 1, 2)])
				if got != (mv, tr, y):
					wrong.append("%s: engine makes-valid %d trade %d yields %s, XML %d %d %s" % (short(bt), got[0], got[1], got[2], mv, tr, y))
			check("G5", not wrong and (n > 0 or key == "old"), "%s: the %d %s - makes valid, trade and yields in the engine as in the XML %s" % (
				short(r[1]).replace("IMPROVEMENT_", ""), n, words, wrong[:5]))
		up = r[3].get("up", "")
		if up:
			check("G5", info.getImprovementUpgrade() == T(up), "%s still upgrades to %s (engine: %d, XML: %d)" % (short(r[1]).replace("IMPROVEMENT_", ""),
				up.replace("IMPROVEMENT_", ""), info.getImprovementUpgrade(), T(up)))
		if r[3].get("pm"):
			check("G5", r[3].get("pmsame") == "1", "%s: the PropertyManipulators block of the merge entry (%s) is the mod's own block, character for "
				"character (read from the installed XML; Python has no reader for a plot's properties)" % (short(r[1]).replace("IMPROVEMENT_", ""), r[3]["pm"]))


def setupCity():
	"""a test civilization with every technology and a coastal Earth city; each new resource on its own plot of the
	two inner rings, with a road"""
	iP = addCiv(False, "setup")
	if iP < 0:
		bad("setup", "no test civilization")
		return
	pl = GC.getPlayer(iP)
	team = GC.getTeam(pl.getTeam())
	iCap = T("TECH_KARDASHEV_ASCENSION")
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		if i != iCap and not GC.getTechInfo(i).isDisable() and not team.isHasTech(i):
			team.setHasTech(i, True, iP, False, False)
			n += 1
	p, land, water = pickHome()
	if p is None:
		bad("setup", "no coastal Earth plot for the test city")
		return
	iR = T("ROUTE_ROAD")
	if iR < 0:
		iR = 0
	for q in land:
		q.setRouteType(iR)		# one road net over the land of the two inner rings: every resource plot is connected
	li = 0
	wi = 0
	nowhere = []
	for r in rows("R"):
		b = T(r[1])
		if r[3].get("sea") == "1":
			if wi < len(water):
				q = water[wi]
				wi += 1
			else:
				nowhere.append(short(r[1]))
				continue
		else:
			if li < len(land):
				q = land[li]
				li += 1
			else:
				nowhere.append(short(r[1]))
				continue
			q.setFeatureType(-1, 0)
			if q.isHills():
				q.setPlotType(PlotTypes.PLOT_LAND, True, True)
			q.setRouteType(iR)
		q.setImprovementType(-1)
		q.setBonusType(b)
		RS["plots"][r[1]] = (q.getX(), q.getY())
	c = newCity(pl, iP, p.getX(), p.getY(), 40, True)
	c.setCulture(iP, 2000000, True)
	claim(c, iP)
	c.plot().setRouteType(iR)
	c.changeExtraHappiness(300)
	c.changeExtraHealth(300)
	BK["taken"].append((p.getX(), p.getY()))
	RS["iP"] = iP
	RS["city"] = c.getID()
	note("setup", "test civilization: player %d (%s) with %d technologies; city %s at (%d,%d), coastal %s, population %d; each new resource on its own "
		"plot of the two inner rings (%d land, %d water); no plot for: %s" % (iP, civName(pl), techCounts(pl.getTeam())[0], cname(c), p.getX(), p.getY(),
		c.isCoastal(10), c.getPopulation(), li, wi, nowhere or "-"))


def g5plots():
	"""each chain stage on the plot of each resource: can be built, yields add up, the city counts the resource"""
	if not RS.has_key("city"):
		return
	iP = RS["iP"]
	pl = GC.getPlayer(iP)
	iTeam = pl.getTeam()
	c = pl.getCity(RS["city"])
	MAP = GC.getMap()
	k = 0
	for r in rows("R"):
		b = T(r[1])
		if not RS["plots"].has_key(r[1]):
			bad("G5", "%s: no test plot" % short(r[1]))
			continue
		x, y = RS["plots"][r[1]]
		q = MAP.plot(x, y)
		binfo = GC.getBonusInfo(b)
		seen = q.getBonusType(iTeam) == b
		wrong = []
		stages = []
		upgrades = []
		for s in lst(r[3], "chain"):
			imp = T(s)
			if imp < 0:
				wrong.append("%s unknown" % s)
				continue
			info = GC.getImprovementInfo(imp)
			name = s.replace("IMPROVEMENT_", "")
			can = q.canHaveImprovement(imp, iTeam, False)
			q.setImprovementType(imp)
			yw = [q.getYield(YieldTypes(j)) for j in (0, 1, 2)]
			has = c.hasBonus(b)
			q.setBonusType(-1)
			yn = [q.getYield(YieldTypes(j)) for j in (0, 1, 2)]
			q.setBonusType(b)
			q.setImprovementType(-1)
			exp = [binfo.getYieldChange(j) + info.getImprovementBonusYield(b, j) for j in (0, 1, 2)]
			dy = [yw[j] - yn[j] for j in (0, 1, 2)]
			stages.append("%s +%s" % (name, "/".join([str(v) for v in dy])))
			if not can:
				wrong.append("%s cannot be built on the resource" % name)
			if dy != exp:
				wrong.append("%s: the plot's yield with the resource is %s more than without, expected %s (resource %s + stage %s)" % (name, dy, exp,
					[binfo.getYieldChange(j) for j in (0, 1, 2)], [info.getImprovementBonusYield(b, j) for j in (0, 1, 2)]))
			if not has:
				wrong.append("%s on the plot: the city does not count the resource" % name)
			up = info.getImprovementUpgrade()
			if up >= 0 and GC.getImprovementInfo(up).isImprovementBonusMakesValid(b):
				upgrades.append((imp, up))
		check("G5", seen and not wrong and len(stages) > 0, "%s on its plot (%d,%d), seen by the owner %s: every stage of its chain can be built, the city "
			"counts the resource, and the plot yields resource + stage more (food/production/commerce): %s %s" % (short(r[1]), x, y, seen,
			"; ".join(stages), wrong[:4]))
		# leave one stage on the plot with its upgrade time used up (the stages rotate over the resources)
		if upgrades:
			imp, up = upgrades[k % len(upgrades)]
			k += 1
			q.setImprovementType(imp)
			# the progress is a 16-bit number of hundredths: add just what is missing to the last turn (run r7s4: a huge
			# number wrapped round and set the plot back)
			left = q.getUpgradeTimeLeft(imp, iP)
			n = 0
			while left > 1 and n < 5:
				q.changeImprovementUpgradeProgress((left - 1) * 100)
				left = q.getUpgradeTimeLeft(imp, iP)
				n += 1
			RS["up"].append((r[1], x, y, imp, up, c.isWorkingPlot(q)))
	note("G5", "%d plots left with a chain stage whose upgrade time is used up; worked by the city now: %d" % (len(RS["up"]), len([1 for u in RS["up"] if u[5]])))


def g5upgrades(bLast):
	"""the kept stages: grown into the next stage?  Looked at after every turn; the verdict falls when all have grown
	or on the last look.  True when nothing is left to wait for."""
	if not RS.has_key("city"):
		return True
	pl = GC.getPlayer(RS["iP"])
	c = pl.getCity(RS["city"])
	MAP = GC.getMap()
	RS["looks"] = RS.get("looks", 0) + 1
	left = []
	for u in RS["up"]:
		ty, x, y, imp, up, worked = u
		q = MAP.plot(x, y)
		now = q.getImprovementType()
		if now == up:
			ok("G5", "%s: %s on its plot grew into %s (seen after %d turns; worked by the city at set-up %s)" % (short(ty),
				GC.getImprovementInfo(imp).getType().replace("IMPROVEMENT_", ""), GC.getImprovementInfo(up).getType().replace("IMPROVEMENT_", ""), RS["looks"], worked))
			continue
		left.append(u)
		if bLast:
			nowName = "none"
			if now >= 0:
				nowName = GC.getImprovementInfo(now).getType().replace("IMPROVEMENT_", "")
			wc = q.getWorkingCity()
			bad("G5", "%s: %s on its plot did not grow into %s in %d turns (now: %s; worked now %s, the city can work the plot %s, the plot's working city is "
				"this city %s, upgrade turns left %d, resource still there %s)" % (short(ty), GC.getImprovementInfo(imp).getType().replace("IMPROVEMENT_", ""),
				GC.getImprovementInfo(up).getType().replace("IMPROVEMENT_", ""), RS["looks"], nowName, c.isWorkingPlot(q), c.canWork(q),
				wc is not None and wc.getID() == c.getID(), q.getUpgradeTimeLeft(imp, RS["iP"]), q.getBonusType(-1) == T(ty)))
	RS["up"] = left
	if left:
		nw = len([1 for u in left if c.isWorkingPlot(MAP.plot(u[1], u[2]))])
		note("G5", "after %d turns %d stages have not grown yet; the city: population %d, working plots %d, specialists %d, angry %d, disorder %s, "
			"occupation %s, citizens automated %s; of the waiting plots %d are worked" % (RS["looks"], len(left), c.getPopulation(), c.getWorkingPopulation(),
			c.getSpecialistPopulation(), c.angryPopulation(0), c.isDisorder(), c.isOccupation(), c.isCitizensAutomated(), nw))
	return not left


def g6build():
	"""a RawVicinityBonus building with the resource in the radius; then the resource leaves the plot"""
	if not RS.has_key("city"):
		return
	pl = GC.getPlayer(RS["iP"])
	c = pl.getCity(RS["city"])
	MAP = GC.getMap()
	for r in rows("B"):
		raw = lst(r[3], "raw")
		if r[2] != "TR" or not raw or not RS["plots"].has_key(raw[0]) or r[3].get("ww") == "1" or r[3].get("fb"):
			continue
		i = T(r[1])
		undo = []
		notes = []
		prepRow(c, i, r[3], undo, notes)
		can = c.canConstruct(i, True, False, False)
		if not can:
			whyNot(c, i, r[3], "G6")
		c.changeHasBuilding(i, True)
		act0 = c.isActiveBuilding(i)
		x, y = RS["plots"][raw[0]]
		q = MAP.plot(x, y)
		q.setBonusType(-1)
		RS["g6"] = (i, short(r[1]), raw[0], x, y, can, act0, c.isActiveBuilding(i))
		note("G6", "%s (needs %s in the radius): buildable %s, built, active %s; the resource is taken off the plot (%d,%d): still active in this "
			"same turn %s" % (short(r[1]), short(raw[0]), can, act0, x, y, c.isActiveBuilding(i)))
		return
	bad("G6", "no building of batch TR to test")


def g6later():
	if RS["g6"] is None:
		return
	pl = GC.getPlayer(RS["iP"])
	c = pl.getCity(RS["city"])
	i, name, raw, x, y, can, act0, actSame = RS["g6"]
	q = GC.getMap().plot(x, y)
	gone = c.hasBuilding(i) and not c.isActiveBuilding(i)
	canNow = c.canConstruct(i, True, False, True)
	q.setBonusType(T(raw))
	check("G6", can and act0 and gone, "%s: buildable and active with %s in the radius (%s, %s); one city turn after the resource left the plot: still "
		"standing %s, active %s (switched off by the engine)" % (name, short(raw), can, act0, c.hasBuilding(i), c.isActiveBuilding(i)))


# ------------------------------------------------------------------------------------------------------- driver
def onStart():
	GAME = GC.getGame()
	BK["p0"] = GAME.getActivePlayer()
	BK["t0"] = GAME.getGameTurn()
	n = readLists()
	log("R7 RES tests %s: game turn %d, map %s (%s), %d list rows; %d bonus infos" % (",".join(RS["tests"]), BK["t0"], GC.getMap().getMapScriptName(),
		GC.getWorldInfo(GC.getMap().getWorldSize()).getType(), n, GC.getNumBonusInfos()))
	if wantR("G1"):
		run("G1", g1)
	if wantR("G3"):
		run("G3", g3)
	if wantR("G9"):
		run("G9", g9)
	if wantR("G5"):
		run("G5", g5info)
	if wantR("G5") or wantR("G6"):
		if not GAME.isOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES):
			GAME.setOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES, True)
		BK["taken"] = startCities()
		run("setup", setupCity)
		if wantR("G5"):
			run("G5", g5plots)
		RS["stage"] = 1
	else:
		finishRes()


def onTurn(iTurn):
	if RS["done"] or not BK.has_key("t0"):
		return
	RS["stage"] += 1
	done5 = True
	if wantR("G5") and RS["up"]:
		done5 = run("G5", g5upgrades, RS["stage"] >= 6)
	if wantR("G6"):
		if RS["stage"] == 2:
			run("G6", g6build)
		elif RS["stage"] == 3:
			run("G6", g6later)
	if (done5 or RS["stage"] >= 6) and (not wantR("G6") or RS["stage"] >= 3):
		finishRes()


def finishRes():
	if RS["done"]:
		return
	RS["done"] = 1
	run("LOG", pyErrCheck, "LOG")
	summary()
	finish("tapestry_resources done")
