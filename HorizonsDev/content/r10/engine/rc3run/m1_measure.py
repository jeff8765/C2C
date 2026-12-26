# Scenario for the bench hook (Python 2.4): r10-bench 2026-11-17, measure M1 (CONTENT_PLAN_R10 section 6 / 3.3).
# Run with bench\ab.py on a COPY of the player's big save under rebuilt8-rc3 with the round-10 content staged:
#   ab.py m1 <save copy> dll=rebuilt8-rc3 ctl:scenario=<this> "stop=^M1 DONE" maxwait=3600
# onStart (the save is loaded): player 0's land city with the most worked land tiles; every technology to player 0's
# team; then (a) the city's yields as it stands, (b) after a Wind Turbine (IMPROVEMENT_MODERN_WINDMILL) and the
# Tandem-Cell Solar Park (IMPROVEMENT_HZ_TANDEM_SOLAR_PARK) were placed through the real rules on every worked land
# tile that takes them (same worked tiles), (c) after one more turn (onPlayerEnd of player 0).
# Lines "M1 ..." in bench.log.
from CvPythonExtensions import *
GC = CyGlobalContext()
ST = {"city": None, "done": False}
YN = ("food", "production", "commerce")


def T(s):
	return GC.getInfoTypeForString(s)


def worked(c):
	out = []
	for dx in range(-4, 5):
		for dy in range(-4, 5):
			q = GC.getMap().plot(c.getX() + dx, c.getY() + dy)
			try:
				if q is not None and q.getX() >= 0 and (dx or dy) and not q.isWater() and c.isWorkingPlot(q):
					out.append(q)
			except:
				pass
	return out


def figures(c, tag):
	tiles = worked(c)
	tileSum = [0, 0, 0]
	for q in tiles:
		for y in range(3):
			tileSum[y] += q.getYield(y)
	parts = []
	for y in range(3):
		parts.append("%s: worked land tiles %d, city base (getPlotYield) %d, base modifier %d%%, city rate %d" % (YN[y], tileSum[y], c.getPlotYield(y), c.getBaseYieldRateModifier(y, 0), c.getYieldRate(y)))
	com = [c.getCommerceRate(i) for i in range(4)]
	log("M1 %s %s pop %d, %d worked land tiles | %s | commerce rates gold/research/culture/espionage %s" % (tag, c.getName().encode("ascii", "replace"), c.getPopulation(), len(tiles), " | ".join(parts), com))
	return tileSum, [c.getYieldRate(y) for y in range(3)], tiles


def nm(e):
	if e < 0:
		return "-"
	return GC.getImprovementInfo(e).getType().replace("IMPROVEMENT_", "")


def onStart():
	# run m1_rc3c: the player's save predates the game option, so it loads with the option OFF (core1 D1) and every
	# tagged type REPLACED the primary (C7's rule). M1 asks for the stack, so the option is switched ON here first.
	try:
		CyGame().setOption(GameOptionTypes.GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS, True)
		log("M1 option MAP_MULTIPLE_IMPROVEMENTS switched ON by script: %s" % CyGame().isOption(GameOptionTypes.GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS))
	except:
		log("M1 option could not be switched")
	pl = GC.getPlayer(0)
	team = GC.getTeam(pl.getTeam())
	best = None
	for c in pl.cities():
		n = len(worked(c))
		if best is None or n > best[0]:
			best = (n, c)
	if best is None:
		log("M1 no city")
		log("M1 DONE")
		return
	c = best[1]
	ST["city"] = (c.getX(), c.getY())
	log("M1 city %s at (%d,%d): %d worked land tiles" % (c.getName().encode("ascii", "replace"), c.getX(), c.getY(), best[0]))
	figures(c, "before techs")
	n = 0
	for t in range(GC.getNumTechInfos()):
		if not team.isHasTech(t):
			team.setHasTech(t, True, 0, False, False)
			n += 1
	log("M1 granted %d technologies (now every one)" % n)
	ta, ca, tiles = figures(c, "(a) as it stands, every technology")
	TURB, SOLAR = T("IMPROVEMENT_MODERN_WINDMILL"), T("IMPROVEMENT_HZ_TANDEM_SOLAR_PARK")
	before = set([(q.getX(), q.getY()) for q in tiles])
	cnt = {"turbine": 0, "solar": 0, "both": 0, "neither": 0}
	why = {}
	for q in tiles:
		y0 = [q.getYield(y) for y in range(3)]
		p0 = nm(q.getImprovementType())
		got = []
		for e, name in ((TURB, "turbine"), (SOLAR, "solar")):
			r = q.getPlacementRefusal(e)
			if r == 0:
				q.setImprovementType(e)
				if q.hasImprovement(e):
					got.append(name)
				else:
					why[(name, "placed but not on the tile")] = why.get((name, "placed but not on the tile"), 0) + 1
			else:
				key = (name, "refusal %d on %s" % (r, nm(q.getImprovementType())))
				why[key] = why.get(key, 0) + 1
		log("M1 tile (%d,%d) %s %s yields %s -> %s + [%s, %s] yields %s" % (q.getX(), q.getY(), GC.getTerrainInfo(q.getTerrainType()).getType().replace("TERRAIN_", ""),
			p0, y0, nm(q.getImprovementType()), nm(q.getAdditionalImprovementType(0)), nm(q.getAdditionalImprovementType(1)), [q.getYield(y) for y in range(3)]))
		hasT = q.hasImprovement(TURB)
		hasS = q.hasImprovement(SOLAR)
		if hasT and hasS:
			cnt["both"] += 1
		elif hasT:
			cnt["turbine"] += 1
		elif hasS:
			cnt["solar"] += 1
		else:
			cnt["neither"] += 1
		if nm(q.getImprovementType()) != p0:
			why[("primary", "changed %s -> %s" % (p0, nm(q.getImprovementType())))] = why.get(("primary", "changed %s -> %s" % (p0, nm(q.getImprovementType()))), 0) + 1
	log("M1 placement on %d worked land tiles: turbine only %d, solar only %d, both %d, neither %d" % (len(tiles), cnt["turbine"], cnt["solar"], cnt["both"], cnt["neither"]))
	for k in sorted(why.keys()):
		log("M1   not placed: %s %s x%d" % (k[0], k[1], why[k]))
	tb, cb, tiles2 = figures(c, "(b) same worked tiles, turbine + solar placed")
	after = set([(q.getX(), q.getY()) for q in tiles2])
	log("M1 worked tiles unchanged by the placement: %s (%d before, %d after)" % (before == after, len(before), len(after)))
	for y in (1, 2):
		if ta[y] and ca[y]:
			log("M1 %s: worked land tiles %d -> %d (%+.1f%%), city rate %d -> %d (%+.1f%%)" % (YN[y], ta[y], tb[y], 100.0 * (tb[y] - ta[y]) / ta[y], ca[y], cb[y], 100.0 * (cb[y] - ca[y]) / ca[y]))
	ST["a"] = (ta, ca)


def onPlayerEnd(iPlayer, iTurn):
	if iPlayer != 0 or ST["city"] is None or ST["done"]:
		return
	ST["done"] = True
	c = GC.getMap().plot(ST["city"][0], ST["city"][1]).getPlotCity()
	tc, cc, tiles = figures(c, "(c) after one turn (the governor may have reassigned tiles)")
	ta, ca = ST["a"]
	for y in (1, 2):
		if ca[y]:
			log("M1 %s after one turn: city rate %d -> %d (%+.1f%% against (a))" % (YN[y], ca[y], cc[y], 100.0 * (cc[y] - ca[y]) / ca[y]))
	log("M1 DONE")
