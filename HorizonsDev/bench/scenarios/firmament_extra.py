# Round 9 "Firmament" (r9-bench, 2026-11-16): the round-9 parts of firmament_buildings.py (Python 2.4, execfile'd into
# its namespace): the space cities made before the sweep, the tests CH CQ GD PB SH FL PR BR6 and the driver.
# The head of firmament_buildings.py describes each test.  Lines start "R9 OK" / "R9 FAIL" / "R9".

CIS = "MAPCATEGORY_CISLUNAR"
SOL = "MAPCATEGORY_SOLAR_SYSTEM"
TCIS = ["TERRAIN_CISLUNAR_SPACE"]
TINNER = ["TERRAIN_INNER_SOLAR_SYSTEM"]
TOUTER = ["TERRAIN_OUTER_SOLAR_SYSTEM"]
CHARTERS = ("BUILDING_HZ_CHARTER_ACADEMY", "BUILDING_HZ_CHARTER_SHIPYARD", "BUILDING_HZ_CHARTER_GRANARY", "BUILDING_HZ_CHARTER_FREE_PORT",
	"BUILDING_HZ_CHARTER_RETREAT", "BUILDING_HZ_CHARTER_BASTION", "BUILDING_HZ_CHARTER_FOUNDRY", "BUILDING_HZ_CHARTER_FORUM")
X9 = {"pbback": [], "stage": 0, "gd": [], "fl": None, "pr": None, "ch": [], "cq": None, "br6": [], "gdmakers": []}


def withoutPrereq(city, i, d, name, batch):
	"""B8, the building buildable now: each building it requires in the city, taken away for a moment -> not buildable"""
	team = GC.getTeam(GC.getPlayer(city.getOwner()).getTeam())
	parts = []
	good = True
	for s in lst(d, "incity"):
		j = T(s)
		if j < 0 or not city.hasBuilding(j) or team.isObsoleteBuilding(j):
			parts.append("%s not tested" % short(s))
			continue
		city.changeHasBuilding(j, False)
		can = city.canConstruct(i, True, False, False)
		city.changeHasBuilding(j, True)
		again = city.canConstruct(i, True, False, False)
		parts.append("without %s: buildable %s (again with it: %s)" % (short(s), can, again))
		if can or not again:
			good = False
	check("B8", good, "%s [%s] in %s: %s" % (name, batch, cname(city), "; ".join(parts)))


def site(terrains):
	"""the plot spaceCity() would take for these terrains (unowned, featureless, no city, 3 from every taken plot)"""
	MAP = GC.getMap()
	for t in terrains:
		ti = T(t)
		if ti < 0:
			continue
		for k in xrange(MAP.numPlots()):
			p = MAP.plotByIndex(k)
			if p.getTerrainType() != ti or p.isCity() or p.isWater() or p.isPeak() or p.isImpassable() or p.getFeatureType() != -1 or p.getOwner() != -1:
				continue
			if not far((p.getX(), p.getY()), 3):
				continue
			return p
	return None


def makeSpaceCity(key, terrains, bonuses, bare, pop):
	"""a city of the test player for `key` (registered in BK["cities"], so that catCity / spaceCity find it): BEFORE it is
	founded, `bonuses` are put on plots of its two inner rings (one each); with `bare` every resource and feature of the
	radius is taken away first"""
	pl = GC.getPlayer(BK["p0"])
	iP = BK["p0"]
	p = site(terrains)
	if p is None:
		BK["cities"][key] = None
		note("setup", "%s: no free plot of %s" % (key, ",".join([short(t) for t in terrains])))
		return None
	ring = fatCross(p.getX(), p.getY())
	nB = 0
	nF = 0
	if bare:
		for q in [p] + ring:
			if q.getBonusType(-1) >= 0:
				q.setBonusType(-1)
				nB += 1
			if q.getFeatureType() >= 0:
				q.setFeatureType(-1, 0)
				nF += 1
	placed = []
	k = 0
	for b in bonuses:
		while k < len(ring) and (ring[k].isCity() or ring[k].getOwner() not in (-1, iP)):
			k += 1
		if k >= len(ring):
			break
		q = ring[k]
		k += 1
		if q.getFeatureType() >= 0:
			q.setFeatureType(-1, 0)
		q.setBonusType(T(b))
		placed.append("%s (%d,%d) on %s" % (short(b), q.getX(), q.getY(), short(GC.getTerrainInfo(q.getTerrainType()).getType())))
	c = newCity(pl, iP, p.getX(), p.getY(), pop, False)
	c.setCulture(iP, 2000000, True)
	claim(c, iP)
	BK["taken"].append((p.getX(), p.getY()))
	BK["cities"][key] = c.getID()
	terrs = {}
	for q in ring:
		tn_ = short(GC.getTerrainInfo(q.getTerrainType()).getType())
		terrs[tn_] = terrs.get(tn_, 0) + 1
	note("setup", "%s: city %s at (%d,%d) on %s, %d citizens; radius terrains %s; %s%s" % (key, cname(c), p.getX(), p.getY(),
		short(GC.getTerrainInfo(p.getTerrainType()).getType()), c.getPopulation(), sorted(terrs.items()),
		bare and "bare (%d resources, %d features taken away); " % (nB, nF) or "", placed and "resources put into the radius before founding: %s" % "; ".join(placed) or "no resource placed"))
	if len(placed) < len(bonuses):
		bad("setup", "%s: only %d of %d resources found a plot in the radius" % (key, len(placed), len(bonuses)))
	return c


def rawFor(cat):
	out = []
	for r in rows("B"):
		if cat in lst(r[3], "cats"):
			for b in lst(r[3], "raw"):
				if b not in out:
					out.append(b)
	return out


def setupSpace():
	if GC.getMap().getMapScriptName().find("Sol") < 0:
		bad("setup", "not a Sol map: no space cities")
		return
	makeSpaceCity("C:" + CIS, TCIS, rawFor(CIS), False, 30)
	makeSpaceCity("C:" + SOL, TINNER, rawFor(SOL), False, 30)
	makeSpaceCity("BARE:CIS", TCIS, [], True, 30)
	makeSpaceCity("BARE:SOL", TINNER, [], True, 30)
	makeSpaceCity("BARE:OUT", TOUTER, [], True, 30)
	for key, terr in (("X:CH", TCIS), ("X:GA", TCIS), ("X:CQ", TINNER), ("X:CQ2", TINNER), ("X:FL1", TINNER), ("X:FL2", TINNER), ("X:PR1", TINNER),
			("X:PR2", TINNER)):
		makeSpaceCity(key, terr, [], False, 30)


def xcity(key):
	cid = BK["cities"].get(key)
	if cid is None:
		return None
	return GC.getPlayer(BK["p0"]).getCity(cid)


def build(c, ty, keep, notes):
	"""give the city what the XML of ty asks for (kept), then put ty up; (buildable before, active after)"""
	i = T(ty)
	r = rowOf("B", ty)
	if i < 0 or r is None:
		return False, False
	prepRow(c, i, r[3], keep, notes)
	can = c.canConstruct(i, True, False, False)
	if not c.hasBuilding(i):
		c.changeHasBuilding(i, True)
	return can, c.isActiveBuilding(i)


# --------------------------------------------------------------------------------------------------------- charters
def lineOf(charter):
	"""the charter and the steps of its line in order: each step requires the one before it in the city"""
	chain = [charter]
	bg = [r for r in rows("B") if r[2] == "BG"]
	while 1:
		nxt = [r[1] for r in bg if chain[-1] in lst(r[3], "incity") and r[1] not in chain]
		if not nxt:
			break
		chain.append(nxt[0])
	return chain


def chAll():
	c = xcity("X:CH")
	if c is None:
		bad("CH", "no city for the charters")
		return
	c.setPopulation(241)
	keep = []
	got = []
	refused = []
	for ch in CHARTERS:
		line = lineOf(ch)
		for ty in line:
			notes = []
			can, act = build(c, ty, keep, notes)
			if not can or not act:
				refused.append("%s (buildable %s, active %s; %s)" % (short(ty), can, act, "; ".join(notes)))
			got.append(T(ty))
		X9["ch"].append((ch, line))
	n = len(got)
	check("CH", n == 40 and not refused, "one cislunar city of %d citizens (%s) takes all eight charters and every step of their lines in order: %d "
		"buildings, each buildable when its turn came and active once built %s; lines: %s" % (c.getPopulation(), cname(c), n, refused[:4],
		"; ".join(["%s %d" % (short(ch), len(line)) for ch, line in X9["ch"]])))
	c.setPopulation(10)
	off = [GC.getBuildingInfo(i).getType() for i in got if not (c.hasBuilding(i) and c.isActiveBuilding(i))]
	check("CH", not off, "the same city shrunk to %d citizens: all %d charter buildings still stand and are active at once %s" % (c.getPopulation(), n, off[:6]))
	X9["chlist"] = got


def chLater():
	c = xcity("X:CH")
	if c is None or not X9.get("chlist"):
		return
	off = [GC.getBuildingInfo(i).getType() for i in X9["chlist"] if not (c.hasBuilding(i) and c.isActiveBuilding(i))]
	check("CH", not off, "one city turn later the city of %d citizens still has all %d charter buildings standing and active (the gates are asked "
		"once, at construction) %s" % (c.getPopulation(), len(X9["chlist"]), off[:6]))


def cqPush():
	step = lineOf("BUILDING_HZ_CHARTER_ACADEMY")[1]
	i = T(step)
	r = rowOf("B", step)
	res = []
	for key, popAfter in (("X:CQ", 35), ("X:CQ2", 45)):
		c = xcity(key)
		if c is None:
			bad("CQ", "no city %s" % key)
			return
		keep = []
		notes = []
		c.setPopulation(45)
		build(c, "BUILDING_HZ_CHARTER_ACADEMY", keep, notes)
		prepRow(c, i, r[3], keep, notes)
		can = c.canConstruct(i, True, False, False)
		c.clearOrderQueue()
		c.pushOrder(OrderTypes.ORDER_CONSTRUCT, i, -1, False, False, False, True)
		c.setPopulation(popAfter)
		inq = queued(c, i)
		res.append((key, c.getID(), can, inq, popAfter))
	X9["cq"] = (i, step, res)
	note("CQ", "%s queued: %s" % (short(step), "; ".join(["%s buildable at 45 citizens %s, in the queue %s, now %d citizens" % (k, can, inq, p) for k, cid, can, inq, p in res])))


def queued(c, i):
	for k in xrange(c.getOrderQueueLength()):
		o = c.getOrderFromQueue(k)
		if o.eOrderType == OrderTypes.ORDER_CONSTRUCT and o.iData1 == i:
			return True
	return False


def cqLater():
	if X9["cq"] is None:
		return
	i, step, res = X9["cq"]
	pl = GC.getPlayer(BK["p0"])
	words = []
	ok_ = True
	for key, cid, can, inq, popAfter in res:
		c = pl.getCity(cid)
		q = queued(c, i)
		words.append("%s (%d citizens now): in the queue %s, buildable %s, queue length %d" % (key, c.getPopulation(), q, c.canConstruct(i, True, False, False),
			c.getOrderQueueLength()))
		cont = c.canConstruct(i, True, False, False)
		if not can or not inq:
			ok_ = False
		if popAfter < 40 and (q or cont):
			ok_ = False
		if popAfter > 40 and not cont:
			ok_ = False
	check("CQ", ok_, "one city turn after %s (gate: more than 40 citizens) was queued: dropped where the city shrank to 35, and the engine's continue "
		"test (canConstruct bContinue, what CvCity::doCheckProduction pops by) refuses it there and allows it at 45 (the AI seat may re-plan the "
		"queue of the 45-citizen control city): %s" % (short(step), "; ".join(words)))


# ------------------------------------------------------------------------------------------------------------ goods
def goods():
	c = xcity("X:GA")
	if c is None:
		bad("GD", "no city for the goods")
		return
	c.setPopulation(100)
	gs = [r[1] for r in rows("R9R") if r[2] == "BI"]
	keep = []
	X9["gdkeep"] = keep
	for g in gs:
		makers = [r[1] for r in rows("B") if g in [s.split(":")[0] for s in lst(r[3], "fbn")]]
		users = [r[1] for r in rows("B") if g == r[3].get("bonus") or g in lst(r[3], "orbonus")]
		gi = T(g)
		had0 = c.hasBonus(gi)
		for m in makers:
			notes = []
			prepRow(c, T(m), rowOf("B", m)[3], keep, notes, gs)
			if not c.hasBuilding(T(m)):
				c.changeHasBuilding(T(m), True)
		has1 = c.hasBonus(gi)
		check("GD", (not had0) and has1 and makers, "%s: made by %s; the city had it before %s, with the maker(s) standing %s (count %d)" % (short(g),
			[short(m) for m in makers] or "NO MAKER", had0, has1, c.getNumBonuses(gi)))
		ub = []
		for u in users:
			notes = []
			ui = T(u)
			prepRow(c, ui, rowOf("B", u)[3], keep, notes, gs)
			can = c.canConstruct(ui, True, False, False)
			if not c.hasBuilding(ui):
				c.changeHasBuilding(ui, True)
			ub.append((u, can, c.isActiveBuilding(ui)))
		check("GD", users and not [1 for u, can, act in ub if not (can and act)], "%s: its users buildable through the made good (nothing handed out) and "
			"active: %s" % (short(g), ", ".join(["%s %s/%s" % (short(u), can, act) for u, can, act in ub]) or "NO USER"))
		X9["gd"].append((g, makers, [u for u, can, act in ub]))


def gdOff():
	c = xcity("X:GA")
	if c is None or not X9["gd"]:
		return
	still = []
	for g, makers, users in X9["gd"]:
		for u in users:
			if not c.isActiveBuilding(T(u)):
				still.append(short(u))
	check("GD", not still, "one city turn later every user is still active while its good is made %s" % still)
	gone = []
	for g, makers, users in X9["gd"]:
		for m in makers:
			if c.hasBuilding(T(m)):
				c.changeHasBuilding(T(m), False)
		gone.append("%s now %s" % (short(g), c.hasBonus(T(g))))
	note("GD", "the makers taken away: the city has the goods: %s" % ", ".join(gone))


def gdOn():
	c = xcity("X:GA")
	if c is None or not X9["gd"]:
		return
	words = []
	bad_ = []
	for g, makers, users in X9["gd"]:
		for u in users:
			act = c.isActiveBuilding(T(u))
			words.append("%s %s" % (short(u), act))
			if act:
				bad_.append(short(u))
	check("GD", not bad_, "one city turn after the makers went, every user is switched off (still standing): %s" % ", ".join(words))
	for g, makers, users in X9["gd"]:
		for m in makers:
			c.changeHasBuilding(T(m), True)


def gdBack():
	c = xcity("X:GA")
	if c is None or not X9["gd"]:
		return
	off = []
	for g, makers, users in X9["gd"]:
		for u in users:
			if not c.isActiveBuilding(T(u)):
				off.append(short(u))
	check("GD", not off, "one city turn after the makers came back, every user is active again %s" % off)


# --------------------------------------------------------------------------------------------------------- partners
def byb(h, j):
	return [h.getBuildingCommerceByBuilding(k, j) for k in (0, 1, 2, 3)]


def partners():
	"""PB: the wonder put into a city of its own categories; copies of the partner building in three other cities (the
	Earth home, the bare cislunar and the bare solar-system city): each active copy's commerce from that building
	(getBuildingCommerceByBuilding) rises by the stated amount; taken away again: back at once?  The copies in the bare
	solar-system city stay (no undo) so that the next turn can show whether a stale value has gone (pbLater)."""
	pl = GC.getPlayer(BK["p0"])
	hosts = [x for x in (pl.getCity(BK["home"]), xcity("BARE:CIS"), xcity("BARE:SOL")) if x is not None]
	keepHost = xcity("BARE:SOL")
	for r in [r for r in rows("B") if r[3].get("gbc")]:
		ty = r[1]
		i = T(ty)
		wc, where = cityFor(r[3])
		if wc is None or i < 0:
			bad("PB", "%s: no city (%s)" % (short(ty), where))
			continue
		undo = []
		try:
			for s in lst(r[3], "gbc"):
				pt, cc = s.split(":")
				cc = [int(v) for v in cc.split("/")]
				j = T(pt)
				if j < 0:
					bad("PB", "%s: partner %s not in the game" % (short(ty), pt))
					continue
				for h in hosts:
					if not h.hasBuilding(j):
						h.changeHasBuilding(j, True)
						if keepHost is None or h.getID() != keepHost.getID():
							undo.append(("b", BK["p0"], h.getID(), j))
					support(h, j, undo)
				before = [byb(h, j) for h in hosts]
				rb0 = [[h.getBaseCommerceRate(k) for k in (0, 1, 2, 3)] for h in hosts]
				had = wc.hasBuilding(i)
				if not had:
					wc.changeHasBuilding(i, True)
				after = [byb(h, j) for h in hosts]
				if not had:
					wc.changeHasBuilding(i, False)
				back = [byb(h, j) for h in hosts]
				rb1 = [[h.getBaseCommerceRate(k) for k in (0, 1, 2, 3)] for h in hosts]
				entry = [[h.getBuildingCommerceChange(j, k) for k in (0, 1, 2, 3)] for h in hosts]
				parts = []
				good = True
				nAct = 0
				for n in xrange(len(hosts)):
					h = hosts[n]
					d_ = [after[n][k] - before[n][k] for k in (0, 1, 2, 3)]
					act = h.isActiveBuilding(j)
					if act:
						nAct += 1
						if d_ != cc:
							good = False
					parts.append("%s: copy active %s, its commerce %s -> %s" % (cname(h), act, "/".join([str(v) for v in before[n]]), "/".join([str(v) for v in after[n]])))
				check("PB", good and nAct > 0, "%s [%s] standing in %s: every active copy of %s in another city yields %s more (XML) - %s" % (short(ty), r[2],
					cname(wc), short(pt), "/".join([str(v) for v in cc]), "; ".join(parts)))
				X9["pbback"].append((short(ty), short(pt), j, [h.getID() for h in hosts], before, back, entry, keepHost is not None and keepHost.getID() or -1, rb0, rb1))
		finally:
			undoAll(undo)


def pbLater():
	"""the wonders were taken away again last turn: the partner copies' commerce right after, and now (the copies in the
	bare solar-system city stood all the time)"""
	pl = GC.getPlayer(BK["p0"])
	if not X9["pbback"]:
		return
	stale = []
	words = []
	later = []
	staleRate = []
	for wty, pty, j, ids, before, back, entry, keepId, rb0, rb1 in X9["pbback"]:
		if rb0 != rb1:
			staleRate.append("%s (base commerce of the partner cities before %s, right after the removal %s)" % (wty, rb0, rb1))
		if back != before:
			stale.append("%s (%s: before %s, right after the removal %s, the city's change entry for it then %s)" % (wty, pty,
				["/".join([str(v) for v in b]) for b in before], ["/".join([str(v) for v in b]) for b in back], ["/".join([str(v) for v in e]) for e in entry]))
		if keepId >= 0:
			n = ids.index(keepId)
			now = byb(pl.getCity(keepId), j)
			later.append((wty, pty, before[n], now))
	check("PB", not stale, "taking a partner wonder away takes its bonus off the partner copies at once (getBuildingCommerceByBuilding) %s" % stale[:4])
	check("PB", not staleRate, "... and off the partner cities' base commerce (getBaseCommerceRate, the city's cached sum) at once %s" % staleRate[:3])
	off = [x for x in later if x[2] != x[3]]
	check("PB", not off, "one turn later the partner copies that stood all the time in %s yield what they yielded before the wonder: %s" % (
		cname(xcity("BARE:SOL")), "; ".join(["%s / %s: before %s, now %s" % (w, p, "/".join([str(v) for v in b]), "/".join([str(v) for v in a])) for w, p, b, a in later])))


# ------------------------------------------------------------------------------------------------------------ ships
def ships():
	for r in [r for r in rows("B") if r[3].get("ucp")]:
		ty = r[1]
		i = T(ty)
		c, where = cityFor(r[3])
		if c is None or i < 0:
			bad("SH", "%s: no city (%s)" % (short(ty), where))
			continue
		undo = []
		try:
			notes = []
			prepRow(c, i, r[3], undo, notes)
			for s in lst(r[3], "ucp"):
				uc, n = s.split(":")
				n = int(n)
				uci = T(uc)
				u = -1
				for k in xrange(GC.getNumUnitInfos()):
					if GC.getUnitInfo(k).getUnitCombatType() == uci and GC.getUnitInfo(k).getProductionCost() > 0:
						u = k
						break
				if u < 0:
					bad("SH", "%s: no unit of %s" % (short(ty), uc))
					continue
				c.clearOrderQueue()
				c.pushOrder(OrderTypes.ORDER_TRAIN, u, -1, False, False, False, True)
				need0 = c.getProductionNeeded()
				c.changeHasBuilding(i, True)
				need1 = c.getProductionNeeded()
				c.changeHasBuilding(i, False)
				need2 = c.getProductionNeeded()
				c.clearOrderQueue()
				base = GC.getPlayer(c.getOwner()).getUnitProductionNeeded(u)
				m0 = int(round(base * 100.0 / need0 - 100))
				m1 = int(round(base * 100.0 / need1 - 100))
				check("SH", m1 - m0 == n and need2 == need0, "%s [%s] in %s: %s (%s), base cost %d: needs %d production without it (city modifier %+d), %d with "
					"it (%+d): the building adds %+d percent (XML %+d); %d again without" % (short(ty), r[2], cname(c), GC.getUnitInfo(u).getType(), short(uc),
					base, need0, m0, need1, m1, m1 - m0, n, need2))
		finally:
			undoAll(undo)


# ------------------------------------------------------------------------------------------------- properties
def propVal(c, prop):
	return c.getProperties().getValueByProperty(T(prop))


def twins(key1, key2, rs, field):
	"""build the rows `rs` in key1 only, both prepared alike; {property: expected sum}"""
	c1_ = xcity(key1)
	c2_ = xcity(key2)
	if c1_ is None or c2_ is None:
		return None
	keep = []
	exp = {}
	built = []
	for r in rs:
		notes = []
		prepRow(c1_, T(r[1]), r[3], keep, notes)
		prepRow(c2_, T(r[1]), r[3], keep, notes)
		c1_.changeHasBuilding(T(r[1]), True)
		built.append(short(r[1]))
		for s in lst(r[3], field):
			p, v = s.split(":")
			exp[p] = exp.get(p, 0) + int(v)
	return (c1_.getID(), c2_.getID(), exp, built)


def diffs(t):
	pl = GC.getPlayer(BK["p0"])
	c1_ = pl.getCity(t[0])
	c2_ = pl.getCity(t[1])
	return dict([(p, (propVal(c1_, p) - propVal(c2_, p), propVal(c1_, p), propVal(c2_, p))) for p in t[2].keys()])


def flStart():
	rs = [r for r in rows("B") if r[3].get("sprop")]
	t = twins("X:FL1", "X:FL2", rs, "sprop")
	if t is None:
		bad("FL", "no twin cities")
		return
	X9["fl"] = t
	d0 = diffs(t)
	X9["fl0"] = d0
	check("FL", not [1 for p, v in t[2].items() if d0[p][0] != v], "%d buildings with static Properties (%s) built in one of two twin cities: the difference is "
		"the stated sum at once: %s" % (len(rs), ", ".join(t[3]), "; ".join(["%s %+d (XML %+d; values %d / %d)" % (short(p), d0[p][0], v, d0[p][1], d0[p][2])
		for p, v in t[2].items()])))


def flLater(n):
	t = X9["fl"]
	if t is None:
		return
	d = diffs(t)
	check("FL", not [1 for p, v in t[2].items() if d[p][0] != v], "%d city turn(s) later the twins still differ by exactly the stated sum - given once, "
		"not per turn: %s" % (n, "; ".join(["%s %+d (XML %+d; values %d / %d)" % (short(p), d[p][0], v, d[p][1], d[p][2]) for p, v in t[2].items()])))


def prStart():
	rs = [r for r in rows("B") if [s for s in lst(r[3], "pms") if s.startswith("PROPERTY_HZ_PREPAREDNESS")]]
	t = twins("X:PR1", "X:PR2", rs, "pms")
	if t is None:
		bad("PR", "no twin cities")
		return
	X9["pr"] = t
	X9["pr0"] = diffs(t)
	note("PR", "%d buildings with a Preparedness source (%s) built in one of two twin cities; per-turn sums of all their constant sources %s; "
		"difference now %s" % (len(rs), ", ".join(t[3]), t[2], X9["pr0"]))


def prLater(n):
	t = X9["pr"]
	if t is None:
		return
	d = diffs(t)
	p = "PROPERTY_HZ_PREPAREDNESS"
	exp = t[2].get(p, 0)
	check("PR", d.has_key(p) and d[p][0] > X9["pr0"][p][0], "%d city turn(s) after BM's Preparedness buildings went up in an orbital city: Preparedness %d "
		"there against %d in its twin (difference %+d; the sources give %+d a turn); the other properties of their sources: %s" % (n, d[p][1], d[p][2],
		d[p][0], exp, "; ".join(["%s %+d (sum of sources %+d)" % (short(q), d[q][0], t[2][q]) for q in t[2].keys() if q != p])))


# ---------------------------------------------------------------------------------------------------------- BR6
def br6Start():
	for r in [r for r in rows("B") if r[2] == "BR"]:
		ty = r[1]
		i = T(ty)
		c, where = cityFor(r[3])
		if c is None:
			bad("BR6", "%s: no city" % short(ty))
			continue
		keep = []
		notes = []
		prepRow(c, i, r[3], keep, notes)
		can = c.canConstruct(i, True, False, False)
		c.changeHasBuilding(i, True)
		act = c.isActiveBuilding(i)
		X9["br6"].append((ty, c.getID(), lst(r[3], "raw"), can, act))
	removed = []
	for ty, cid, raws, can, act in X9["br6"]:
		c = GC.getPlayer(BK["p0"]).getCity(cid)
		for q in [c.plot()] + fatCross(c.getX(), c.getY()):
			for b in raws:
				if q.getBonusType(-1) == T(b):
					q.setBonusType(-1)
					removed.append(short(b))
	note("BR6", "%d BR buildings put up (buildable / active first: %s); their resources taken off the map: %s" % (len(X9["br6"]),
		", ".join(["%s %s/%s" % (short(ty), can, act) for ty, cid, raws, can, act in X9["br6"]]), ", ".join(removed)))


def br6Later():
	pl = GC.getPlayer(BK["p0"])
	words = []
	bad_ = []
	for ty, cid, raws, can, act in X9["br6"]:
		c = pl.getCity(cid)
		i = T(ty)
		a = c.isActiveBuilding(i)
		c.changeHasBuilding(i, False)
		cc = c.canConstruct(i, True, False, False)
		words.append("%s active %s buildable %s" % (short(ty), a, cc))
		if a or cc or not can or not act:
			bad_.append(short(ty))
	check("BR6", not bad_, "one city turn after its resource left the radius, each BR building is switched off and cannot be built again: %s" % "; ".join(words))


# ------------------------------------------------------------------------------------------------------- driver
def onStart():
	GAME = GC.getGame()
	BK["p0"] = GAME.getActivePlayer()
	BK["t0"] = GAME.getGameTurn()
	pl = GC.getPlayer(BK["p0"])
	n = readLists()
	log("R9 BUILD tests %s: game turn %d, map %s (%s), %d list rows; player %d (%s) isHuman %s; negative gold as maintenance: %s" % (",".join(BK["tests"]),
		BK["t0"], GC.getMap().getMapScriptName(), GC.getWorldInfo(GC.getMap().getWorldSize()).getType(), n, BK["p0"], civName(pl), pl.isHuman(),
		GC.getDefineINT("TREAT_NEGATIVE_GOLD_AS_MAINTENANCE")))
	if want("C1"):
		run("C1", c1)
	if not GAME.isOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES):
		GAME.setOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES, True)
	BK["taken"] = startCities()
	run("setup", techOrder)
	if want("B1"):
		run("setup", makeHome)
	if BK.has_key("home"):
		run("setup", makePlain)
		run("setup", makeMuseum)
	run("setup", setupSpace)
	BK["stage"] = 1


def onTurn(iTurn):
	if BK["done"] or not BK.has_key("t0"):
		return
	st = BK["stage"]
	BK["stage"] = st + 1
	if st == 1:
		# one turn has passed since the cities were founded: their caches (resources in the radius) are the engine's own
		if BK.has_key("home") and want("B1"):
			run("B1", b1)
			if want("B3"):
				run("B3", gatesKeep)
		# everything the sweep gave is taken back; the techs of the last column stay known
		if want("CH"):
			run("CH", chAll)
		if want("CQ"):
			run("CQ", cqPush)
		if want("GD"):
			run("GD", goods)
		if want("PB"):
			run("PB", partners)
		if want("SH"):
			run("SH", ships)
		if want("FL"):
			run("FL", flStart)
		if want("PR"):
			run("PR", prStart)
		if want("BR6"):
			run("BR6", br6Start)
	elif st == 2:
		if BK["kept"]:
			run("B3", gatesLater)
		run("CH", chLater)
		run("CQ", cqLater)
		run("GD", gdOff)
		run("FL", flLater, 1)
		run("PR", prLater, 1)
		run("BR6", br6Later)
		run("PB", pbLater)
	elif st == 3:
		run("GD", gdOn)
		run("FL", flLater, 2)
		run("PR", prLater, 2)
	elif st == 4:
		run("GD", gdBack)
		if want("B6") and BK.has_key("museum_city") and BK["museum"]:
			run("B6", b6)
		finishAll()


def finishAll():
	if BK["done"]:
		return
	BK["done"] = 1
	if BK["unmeasured"]:
		note("B1e", "number tags with no getter in Python (stated in the XML, not measured): %s" % ", ".join(["%s (%d buildings)" % kv for kv in sorted(BK["unmeasured"].items())]))
	note("B1e", "%d of %d buildings have effects that depend on more than the plain tags (listed as 'not judged' in their lines)" % (BK["soft"], BK["nrows"]))
	run("LOG", pyErrCheck, "LOG")
	summary()
	finish("firmament_buildings done")
