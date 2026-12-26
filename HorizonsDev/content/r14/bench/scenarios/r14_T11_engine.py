# Scenario for the bench hook (Python 2.4, tabs): round 14 T11 - engine rebuilt17 (content/r14/ENGINE_R17.md) against
# rebuilt16, in a NEW small C2C_Sol game (go14 kind NEW, every seat AI). r14-bench, 2026-12-06. Lines "R14E".
# The same scenario runs under both engines; t11_rows.tsv holds every number for a line-by-line comparison.
#   (g) three capstones (DEED, MEASURE, INDEX) and Index Medicus: five Earth cities of player 0, every listed building
#       (and every gate) in every city; per position of the source city in the city order (first, middle, last):
#       source added -> recalculateModifiers() -> again -> source removed; every listed building in every city:
#       delta = the XML value ONCE (0 where not active), recalc == after, recalc2 == recalc, removed == before
#   (k) a value written by Python (CyCity.setBuildingCommerceChange) before a recalculation: what the recalculation leaves
#   (c) ENGINE_R17.md section 5 (c): cities A, B, C of player 0 and D of player 1 with a Notary's Office (C gets its
#       Notary in step 3); Capstone Deed in A; steps 1-5 (build, lose, rebuild + C's Notary, player 1 takes B, then A),
#       6 recalc, 7 recalc again: Notary gold in A, B, C, D per step against the invariant
#       (base of the owner + 1 while the owner has an active deed)
# ctl:scn_tag=<engine name, for the log>
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
ST = {"pass": 0, "fail": 0, "bt": {}, "rows": [], "done": 0}
NC = 4
CAPS = (("BUILDING_HZ_CAPSTONE_DEED", ("BUILDING_HZ_NOTARYS_OFFICE", "BUILDING_HZ_CADASTRAL_OFFICE"),
		(("BUILDING_HZ_NOTARYS_OFFICE", (1, 0, 0, 0)), ("BUILDING_HZ_CADASTRAL_OFFICE", (1, 0, 0, 0)), ("BUILDING_HZ_PARCEL_MAP_OFFICE", (0, 1, 0, 0)))),
	("BUILDING_HZ_CAPSTONE_MEASURE", ("BUILDING_HZ_WEIGH_HOUSE", "BUILDING_HZ_SCALE_WORKS"),
		(("BUILDING_HZ_WEIGH_HOUSE", (1, 0, 0, 0)), ("BUILDING_HZ_SCALE_WORKS", (0, 1, 0, 0)), ("BUILDING_HZ_WEIGHTS_AND_MEASURES_OFFICE", (1, 0, 0, 0)),
		("BUILDING_HZ_HALLMARKING_HALL", (1, 0, 0, 0)))),
	("BUILDING_HZ_CAPSTONE_INDEX", ("BUILDING_HZ_CLASSIFIED_READING_ROOM", "BUILDING_HZ_LIBRARY_SCHOOL"),
		(("BUILDING_HZ_CLASSIFIED_READING_ROOM", (0, 4, 1, 0)), ("BUILDING_HZ_LIBRARY_SCHOOL", (0, 4, 0, 0)), ("BUILDING_HZ_DOCUMENTATION_CENTRE", (0, 4, 0, 0)))))
EARTH_LAND = ("TERRAIN_GRASSLAND", "TERRAIN_LUSH", "TERRAIN_PLAINS", "TERRAIN_BARREN", "TERRAIN_ROCKY", "TERRAIN_BADLAND",
	"TERRAIN_DESERT", "TERRAIN_SCRUB", "TERRAIN_TAIGA", "TERRAIN_TUNDRA", "TERRAIN_MARSH", "TERRAIN_MUDDY")


def note(s):
	log("R14E " + s)


def chk(name, ok, detail=""):
	if ok:
		ST["pass"] += 1
		note("PASS %s %s" % (name, detail))
	else:
		ST["fail"] += 1
		note("FAIL %s %s" % (name, detail))


def row(s):
	ST["rows"].append(s)


def B(ty):
	return ST["bt"].get(ty, -1)


def comm(c, b):
	return [c.getBuildingCommerceByBuilding(k, b) for k in xrange(NC)]


def recalc():
	t = time.clock()
	GC.getGame().recalculateModifiers()
	return time.clock() - t


def plotsFor(p, n, avoid):
	tid = {}
	for t in xrange(GC.getNumTerrainInfos()):
		tid[t] = GC.getTerrainInfo(t).getType()
	sp = GC.getPlayer(p).getStartingPlot()
	M = CyMap()
	cand = []
	for i in xrange(M.numPlots()):
		x = M.plotByIndex(i)
		if x.isWater() or x.isPeak() or x.isCity():
			continue
		if x.getOwner() != -1 and x.getOwner() != p:
			continue
		if tid.get(x.getTerrainType()) not in EARTH_LAND:
			continue
		cand.append((plotDistance(x.getX(), x.getY(), sp.getX(), sp.getY()), x.getX(), x.getY()))
	cand.sort()
	out = []
	for d, x, y in cand:
		ok = 1
		for (ax, ay) in out + avoid:
			if plotDistance(x, y, ax, ay) < 4:
				ok = 0
				break
		if ok:
			out.append((x, y))
			if len(out) >= n:
				break
	return out


def cityAt(xy):
	return CyMap().plot(xy[0], xy[1]).getPlotCity()


def order0():
	pl = GC.getPlayer(0)
	out = []
	c, it = pl.firstCity(False)
	while c:
		out.append((c.getX(), c.getY()))
		c, it = pl.nextCity(it, False)
	return out


def readAll(xys, lst):
	d = {}
	for xy in xys:
		c = cityAt(xy)
		for ty, w in lst:
			if c.hasBuilding(B(ty)):
				d[(xy, ty)] = (comm(c, B(ty)), c.isActiveBuilding(B(ty)))
	return d


def posTest(name, src, xys, lst, wantFn):
	# one source in one city: add, recalc, recalc, remove; every (city, building) checked
	bef = readAll(xys, lst)
	cs = cityAt(xys[src])
	cs.changeHasBuilding(B(name), True)
	aft = readAll(xys, lst)
	t1 = recalc()
	rec = readAll(xys, lst)
	t2 = recalc()
	rec2 = readAll(xys, lst)
	cs.changeHasBuilding(B(name), False)
	off = readAll(xys, lst)
	bad = []
	for k in sorted(bef.keys()):
		w = wantFn(k, aft)
		dl = [aft[k][0][i] - bef[k][0][i] for i in xrange(NC)]
		ok = dl == w and rec[k][0] == aft[k][0] and rec2[k][0] == rec[k][0] and off[k][0] == bef[k][0]
		r = "%s src=%d %s city%d,%d %s active=%d before=%s after=%s recalc=%s recalc2=%s removed=%s delta=%s want=%s %s" % (
			"g", src, name, k[0][0], k[0][1], k[1], aft[k][1], bef[k][0], aft[k][0], rec[k][0], rec2[k][0], off[k][0], dl, w, ok and "ok" or "BAD")
		row(r)
		if not ok:
			bad.append(r)
	return bad, t1, t2


def testG(xys):
	n = len(xys)
	pos = (("first", 0), ("middle", n / 2), ("last", n - 1))
	for cap, gate, lst in CAPS:
		for xy in xys:
			c = cityAt(xy)
			for g in gate:
				c.changeHasBuilding(B(g), True)
			for ty, d in lst:
				c.changeHasBuilding(B(ty), True)
		exp = {}
		for ty, d in lst:
			exp[ty] = list(d)

		def wantFn(k, aft, exp=exp):
			if not aft[k][1]:
				return [0] * NC
			return exp[k[1]]
		for pn, src in pos:
			bad, t1, t2 = posTest(cap, src, xys, lst, wantFn)
			chk("g %s source %s (city %d of %d)" % (cap, pn, src + 1, n), not bad, "recalc %.2f / %.2f s %s" % (t1, t2, bad[:2]))
	# Index Medicus: Hospital in every city; the middle city has Hospital + Medical Clinic + Healthcare Megacomplex
	im = "BUILDING_HZ_INDEX_MEDICUS"
	trio = ("BUILDING_HOSPITAL", "BUILDING_MEDICAL_CLINIC", "BUILDING_HEALTHCARE_MEGACOMPLEX")
	for i in xrange(n):
		c = cityAt(xys[i])
		c.changeHasBuilding(B(trio[0]), True)
		if i == n / 2:
			c.changeHasBuilding(B(trio[1]), True)
			c.changeHasBuilding(B(trio[2]), True)
	lst = [(t, (0, 0, 0, 0)) for t in trio]
	for pn, src in pos:
		bef = {}
		for xy in xys:
			bef[xy] = sum([cityAt(xy).getBuildingCommerceByBuilding(1, B(t)) for t in trio if cityAt(xy).hasBuilding(B(t))])
		cs = cityAt(xys[src])
		cs.changeHasBuilding(B(im), True)
		st = []
		for step in ("after", "recalc", "recalc2"):
			if step != "after":
				recalc()
			row("g src=%d %s step %s: source city has/active %d/%d, Hospital has/active per city %s" % (src, im, step, cs.hasBuilding(B(im)), cs.isActiveBuilding(B(im)),
				" ".join(["%d/%d" % (cityAt(x).hasBuilding(B(trio[0])), cityAt(x).isActiveBuilding(B(trio[0]))) for x in xys])))
			st.append(dict([(xy, sum([cityAt(xy).getBuildingCommerceByBuilding(1, B(t)) for t in trio if cityAt(xy).hasBuilding(B(t))])) for xy in xys]))
		cs.changeHasBuilding(B(im), False)
		off = dict([(xy, sum([cityAt(xy).getBuildingCommerceByBuilding(1, B(t)) for t in trio if cityAt(xy).hasBuilding(B(t))])) for xy in xys])
		bad = []
		for xy in xys:
			ok = st[0][xy] - bef[xy] == 2 and st[1][xy] == st[0][xy] and st[2][xy] == st[0][xy] and off[xy] == bef[xy]
			cx = cityAt(xy)
			act = " ".join(["%s:%d/%d" % (t[9:13], cx.hasBuilding(B(t)), cx.isActiveBuilding(B(t))) for t in trio])
			r = "g src=%d %s city%d,%d research(trio) before=%d after=%d recalc=%d recalc2=%d removed=%d [has/active %s; IM stored %s] %s" % (src, im, xy[0], xy[1], bef[xy], st[0][xy], st[1][xy], st[2][xy],
				off[xy], act, [cx.getBuildingCommerceChange(B(t), 1) for t in trio], ok and "ok" or "BAD")
			row(r)
			if not ok:
				bad.append(r)
		chk("g %s source %s: +2 research once in every city" % (im, pn), not bad, str(bad[:2]))


def testK(xy):
	c = cityAt(xy)
	b = B("BUILDING_HZ_NOTARYS_OFFICE")
	v0 = c.getBuildingCommerceChange(b, 0)
	g0 = comm(c, b)
	c.setBuildingCommerceChange(b, 0, v0 + 7)
	v1 = c.getBuildingCommerceChange(b, 0)
	g1 = comm(c, b)
	recalc()
	v2 = c.getBuildingCommerceChange(b, 0)
	g2 = comm(c, b)
	r = "k Notary city%d,%d stored change %d -> Python +7 -> %d -> recalc -> %d; commerce %s -> %s -> %s" % (xy[0], xy[1], v0, v1, v2, g0, g1, g2)
	row(r)
	note(r)
	c.setBuildingCommerceChange(b, 0, v0)
	recalc()


def notary(xy):
	c = cityAt(xy)
	b = B("BUILDING_HZ_NOTARYS_OFFICE")
	if not c or not c.hasBuilding(b):
		return None
	return c.getBuildingCommerceByBuilding(0, b)


def hasDeed(p):
	pl = GC.getPlayer(p)
	d = B("BUILDING_HZ_CAPSTONE_DEED")
	c, it = pl.firstCity(False)
	while c:
		if c.hasBuilding(d) and c.isActiveBuilding(d):
			return 1
		c, it = pl.nextCity(it, False)
	return 0


def testC(A, Bc, C, D):
	nb = B("BUILDING_HZ_NOTARYS_OFFICE")
	deed = B("BUILDING_HZ_CAPSTONE_DEED")
	for xy in (A, Bc, D):
		cityAt(xy).changeHasBuilding(nb, True)
	for g in ("BUILDING_HZ_NOTARYS_OFFICE", "BUILDING_HZ_CADASTRAL_OFFICE"):
		cityAt(A).changeHasBuilding(B(g), True)
	base = {0: notary(Bc), 1: notary(D)}
	note("c base Notary gold: player 0 %s (A %s), player 1 %s; Notary active in A %d" % (base[0], notary(A), base[1], cityAt(A).isActiveBuilding(nb)))
	baseA = notary(A)
	seq = []

	def rec(step):
		v = {}
		for nm, xy in (("A", A), ("B", Bc), ("C", C), ("D", D)):
			c = cityAt(xy)
			if c:
				v[nm] = (c.getOwner(), notary(xy), c.isActiveBuilding(nb), c.hasBuilding(deed))
		seq.append((step, v))
		bad = []
		for nm in ("A", "B", "C", "D"):
			if not v.has_key(nm) or v[nm][1] is None:
				continue
			o, g, act, hd = v[nm]
			b0 = base[o]
			if nm == "A" and o == 0:
				b0 = baseA
			w = b0
			if act and hasDeed(o):
				w = b0 + 1
			if not act:
				w = None
			if w is not None and g != w:
				bad.append("%s owner %d gold %d want %d" % (nm, o, g, w))
		r = "c step %s: %s %s" % (step, " ".join(["%s=(owner %d, gold %s, active %d, deed %d)" % (k, v[k][0], v[k][1], v[k][2], v[k][3]) for k in sorted(v.keys())]),
			bad and "BAD " + "; ".join(bad) or "ok")
		row(r)
		note(r)
		return not bad
	ok = []
	ok.append(rec("0 start"))
	cityAt(A).changeHasBuilding(deed, True)
	ok.append(rec("1 A builds the deed"))
	cityAt(A).changeHasBuilding(deed, False)
	ok.append(rec("2 A loses the deed"))
	cityAt(A).changeHasBuilding(deed, True)
	cityAt(C).changeHasBuilding(nb, True)
	ok.append(rec("3 A builds it again, C a Notary"))
	GC.getPlayer(1).acquireCity(cityAt(Bc), False, True)
	ok.append(rec("4 player 1 takes B"))
	GC.getPlayer(1).acquireCity(cityAt(A), False, True)
	ok.append(rec("5 player 1 takes A"))
	if not cityAt(A).hasBuilding(deed):
		# a national wonder does not change owner: give player 1 its own deed in A so that step 6 has a source to double
		cityAt(A).changeHasBuilding(deed, True)
		ok.append(rec("5b player 1's A gets a deed"))
		s5i = 6
	else:
		s5i = 5
	t = recalc()
	ok.append(rec("6 recalculation"))
	recalc()
	ok.append(rec("7 recalculation again"))
	s5 = seq[s5i][1]
	same6 = seq[s5i + 1][1] == s5
	same7 = seq[s5i + 2][1] == s5
	chk("c steps 1-5 follow the invariant (owner base + 1 while the owner has an active deed)", min(ok[:s5i + 1]), "")
	chk("c step 6 recalculation: every value of step 5 unchanged", same6, "%s vs %s (%.2f s)" % (seq[s5i + 1][1], s5, t))
	chk("d step 7 second recalculation: unchanged", same7, str(seq[s5i + 2][1]))


def onStart():
	t0 = time.clock()
	for b in xrange(GC.getNumBuildingInfos()):
		ST["bt"][GC.getBuildingInfo(b).getType()] = b
	note("START engine %s turn %d" % (cfg.get("scn_tag", "?"), GC.getGame().getGameTurn()))
	try:
		pl = GC.getPlayer(0)
		xs = plotsFor(0, 8, [])
		for xy in xs:
			pl.initCity(xy[0], xy[1])
		d1 = plotsFor(1, 1, xs)
		GC.getPlayer(1).initCity(d1[0][0], d1[0][1])
		order = order0()
		note("player 0 city order %s; (g) uses the first five, (c) A B C = cities 6-8, D = player 1 %s" % (order, d1))
		testG(order[:5])
		testK(order[0])
		testC(order[5], order[6], order[7], d1[0])
	except:
		fail("R14E")
	f = open(os.path.join(outdir, "t11_rows.tsv"), "w")
	f.write("\n".join(ST["rows"]) + "\n")
	f.close()
	note("END passes %d fails %d (%.1f s)" % (ST["pass"], ST["fail"], time.clock() - t0))
	finish("R14E done")
