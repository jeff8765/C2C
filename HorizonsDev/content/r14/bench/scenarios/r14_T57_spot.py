# Scenario for the bench hook (Python 2.4, tabs): round 14 T7 spot checks + T5 tech screen, in a NEW small C2C_Sol game
# (go14 kind NEW, every seat AI, stage ON). r14-bench, 2026-12-06; paper content/r14/BENCH_R14.md. Lines "R14S".
#   onStart (turn 0)
#     T7a three capstones (JD DEED, JM MEASURE, NX INDEX): two Earth cities of player 0 with the gate buildings and the
#         listed buildings; per building and commerce getBuildingCommerceByBuilding before / after the capstone / after
#         recalculateModifiers() / after the capstone is taken away: delta = the XML value ONCE, in both cities
#     T7b Library of Congress: Library count of the player before / after (no free Library); research of the wonder
#         itself; the city's research modifier +10 in its city only (not the other city, not the player's)
#     T7c Index Medicus: Hospital / Medical Clinic / Healthcare Megacomplex research before / after, one city with all
#         three (decision 34: only the active one counts), one with a Hospital only
#     T7e the 126 splash movies: getMovie() of every round-14 building that has one -> a file under ctl:scn_assets
#     space rule: player 0 gets every enabled technology; one Earth city and one city on each space terrain found
#         (Lunar, Martian, Orbit / Cislunar, Inner Solar System); canConstruct(b, False, False, True) for the 510
#         round-14 buildings in each: an Earth-only building buildable off Earth, or a space building on Earth = FAIL
#     T7d ladder set-up: player A (first AI civilization) to 16 cities, player B (second) to as many as fit up to 160;
#         both get every technology of era <= 7
#   onTurn(1)  T7d AI_civicValue of every civic of the four ladder categories for A (16 cities) and B (160) - the AI's
#         cache was rebuilt in their turn 0, after the cities were made
#   onUpdate after that: T5 the tech chooser opened by CvScreensInterface.showTechChooser(), every cell drawn by
#         refresh(all, True) with the screen object counting the arrow pieces drawn, scroll to the end, hide, close
# ctl:scn_ref=<ref folder>  ctl:scn_assets=<mod>/Assets
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
ST = {"pass": 0, "fail": 0, "phase": 0, "wait": 0, "bt": {}, "ct": {}, "A": -1, "B": -1, "ref": [], "mapcat": {}, "t5": 0}
LADDERS = ("CIVICOPTION_LANGUAGE", "CIVICOPTION_HZ_FAMILY", "CIVICOPTION_HZ_CITIES", "CIVICOPTION_HZ_DOCTRINE")
EARTH_LAND = ("TERRAIN_GRASSLAND", "TERRAIN_LUSH", "TERRAIN_PLAINS", "TERRAIN_BARREN", "TERRAIN_ROCKY", "TERRAIN_BADLAND",
	"TERRAIN_DESERT", "TERRAIN_SCRUB", "TERRAIN_TAIGA", "TERRAIN_TUNDRA", "TERRAIN_MARSH", "TERRAIN_MUDDY")
SPACE = (("LUNAR", ("TERRAIN_LUNAR_MARE", "TERRAIN_LUNAR_HIGHLAND", "TERRAIN_LUNAR_REGOLITH", "TERRAIN_LUNAR_RILLE", "TERRAIN_LUNAR_DOME")),
	("MARTIAN", ("TERRAIN_MARTIAN_PLAINS", "TERRAIN_MARTIAN_DESERT", "TERRAIN_MARTIAN_ROCKY", "TERRAIN_MARTIAN_BARREN", "TERRAIN_MARTIAN_DUNES",
		"TERRAIN_MARTIAN_PERMAFROST", "TERRAIN_MARTIAN_ICE")),
	("CISLUNAR", ("TERRAIN_ORBIT", "TERRAIN_CISLUNAR_SPACE")),
	("SOLAR_SYSTEM", ("TERRAIN_INNER_SOLAR_SYSTEM",)))
CAPS = (("BUILDING_HZ_CAPSTONE_DEED", ("BUILDING_HZ_NOTARYS_OFFICE", "BUILDING_HZ_CADASTRAL_OFFICE"), (3, 0, 2),
		(("BUILDING_HZ_NOTARYS_OFFICE", (1, 0, 0)), ("BUILDING_HZ_CADASTRAL_OFFICE", (1, 0, 0)), ("BUILDING_HZ_PARCEL_MAP_OFFICE", (0, 1, 0)))),
	("BUILDING_HZ_CAPSTONE_MEASURE", ("BUILDING_HZ_WEIGH_HOUSE", "BUILDING_HZ_SCALE_WORKS"), (0, 3, 0),
		(("BUILDING_HZ_WEIGH_HOUSE", (1, 0, 0)), ("BUILDING_HZ_SCALE_WORKS", (0, 1, 0)), ("BUILDING_HZ_WEIGHTS_AND_MEASURES_OFFICE", (1, 0, 0)),
		("BUILDING_HZ_HALLMARKING_HALL", (1, 0, 0)))),
	("BUILDING_HZ_CAPSTONE_INDEX", ("BUILDING_HZ_CLASSIFIED_READING_ROOM", "BUILDING_HZ_LIBRARY_SCHOOL"), (0, 6, 3),
		(("BUILDING_HZ_CLASSIFIED_READING_ROOM", (0, 4, 1)), ("BUILDING_HZ_LIBRARY_SCHOOL", (0, 4, 0)), ("BUILDING_HZ_DOCUMENTATION_CENTRE", (0, 4, 0)))))


def note(s):
	log("R14S " + s)


def chk(name, ok, detail=""):
	if ok:
		ST["pass"] += 1
		note("PASS %s %s" % (name, detail))
	else:
		ST["fail"] += 1
		note("FAIL %s %s" % (name, detail))


def asc(s):
	try:
		if isinstance(s, unicode):
			return s.encode("ascii", "replace")
		return str(s)
	except:
		return "?"


def wfile(name, lines):
	f = open(os.path.join(outdir, name), "w")
	f.write("\n".join(lines) + "\n")
	f.close()


def B(ty):
	return ST["bt"].get(ty, -1)


def refRows(name):
	rows = open(os.path.join(cfg.get("scn_ref", ""), name)).read().replace("\r", "").split("\n")
	head = rows[0].split("\t")
	return [dict(zip(head, r.split("\t"))) for r in rows[1:] if r.strip()]


def landPlots(iOwnerOk, terrains):
	tid = {}
	for t in xrange(GC.getNumTerrainInfos()):
		tid[t] = GC.getTerrainInfo(t).getType()
	out = []
	M = CyMap()
	for i in xrange(M.numPlots()):
		p = M.plotByIndex(i)
		if p.isWater() or p.isPeak() or p.isCity():
			continue
		if p.getOwner() != -1 and p.getOwner() != iOwnerOk:
			continue
		if tid.get(p.getTerrainType()) in terrains:
			out.append(p)
	return out


def comm(c, b):
	return [c.getBuildingCommerceByBuilding(k, b) for k in (0, 1, 2)]


def grantEra(p, era, bAll):
	T = GC.getTeam(GC.getPlayer(p).getTeam())
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		ti = GC.getTechInfo(i)
		if ti.isDisable() or ti.getType() == "TECH_DUMMY":
			continue
		if bAll or ti.getEra() <= era:
			if not T.isHasTech(i):
				T.setHasTech(i, True, p, False, False)
				n += 1
	return n


def capTest(cA, cB):
	for cap, gate, own, lst in CAPS:
		bc = B(cap)
		if bc < 0:
			chk("T7a %s" % cap, False, "type missing")
			continue
		for g in gate:
			cA.changeHasBuilding(B(g), True)
		for ty, d in lst:
			cB.changeHasBuilding(B(ty), True)
		bef = {}
		for c in (cA, cB):
			for ty, d in lst:
				if c.hasBuilding(B(ty)):
					bef[(c.getID(), ty)] = comm(c, B(ty))
		cA.changeHasBuilding(bc, True)
		aft = {}
		for k in bef.keys():
			c = GC.getPlayer(0).getCity(k[0])
			aft[k] = comm(c, B(k[1]))
		capOwn = comm(cA, bc)
		t = time.clock()
		GC.getGame().recalculateModifiers()
		trc = time.clock() - t
		rec = {}
		for k in bef.keys():
			c = GC.getPlayer(0).getCity(k[0])
			rec[k] = comm(c, B(k[1]))
		capOwn2 = comm(cA, bc)
		cA.changeHasBuilding(bc, False)
		off = {}
		for k in bef.keys():
			c = GC.getPlayer(0).getCity(k[0])
			off[k] = comm(c, B(k[1]))
		exp = {}
		for ty, d in lst:
			exp[ty] = list(d)
		bad = []
		rows = []
		for k in sorted(bef.keys()):
			c = GC.getPlayer(0).getCity(k[0])
			act = c.isActiveBuilding(B(k[1]))
			want = exp[k[1]]
			if not act:
				want = [0, 0, 0]
			dl = [aft[k][i] - bef[k][i] for i in (0, 1, 2)]
			rows.append("%s city%d %s active=%d before=%s after=%s recalc=%s removed=%s delta=%s want=%s" % (cap, k[0], k[1], act, bef[k], aft[k], rec[k],
				off[k], dl, want))
			if dl != want or rec[k] != aft[k] or off[k] != bef[k]:
				bad.append(rows[-1])
		for r in rows:
			note("T7a " + r)
		chk("T7a %s per-building bonuses once, both cities, unchanged by recalc, gone when removed" % cap, not bad and len(rows) >= len(lst) + 2,
			"%d building-city pairs; recalc %.1f s %s" % (len(rows), trc, bad[:2]))
		chk("T7a %s own commerce" % cap, capOwn == list(own) and capOwn2 == capOwn, "own=%s after recalc=%s want=%s" % (capOwn, capOwn2, list(own)))


def libTest(cA, cB):
	pl = GC.getPlayer(0)
	lib = B("BUILDING_LIBRARY")
	loc = B("BUILDING_HZ_LIBRARY_OF_CONGRESS")

	def libs():
		n = 0
		c, it = pl.firstCity(False)
		while c:
			if lib >= 0 and c.hasBuilding(lib):
				n += 1
			c, it = pl.nextCity(it, False)
		return n
	l0 = libs()
	mA0 = cA.getCommerceRateModifier(1)
	mB0 = cB.getCommerceRateModifier(1)
	mP0 = pl.getCommerceRateModifier(CommerceTypes.COMMERCE_RESEARCH)
	cA.changeHasBuilding(loc, True)
	l1 = libs()
	mA1 = cA.getCommerceRateModifier(1)
	mB1 = cB.getCommerceRateModifier(1)
	mP1 = pl.getCommerceRateModifier(CommerceTypes.COMMERCE_RESEARCH)
	own = comm(cA, loc)
	note("T7b Library of Congress: Library type %d; libraries %d -> %d; city research modifier %d -> %d, other city %d -> %d, player %d -> %d; own commerce %s" % (
		lib, l0, l1, mA0, mA1, mB0, mB1, mP0, mP1, own))
	chk("T7b Library of Congress gives no free Library", lib >= 0 and l1 == l0, "%d -> %d" % (l0, l1))
	chk("T7b Library of Congress research +10 in its own city only", mA1 - mA0 == 10 and mB1 == mB0 and mP1 == mP0,
		"city %+d, other city %+d, player %+d" % (mA1 - mA0, mB1 - mB0, mP1 - mP0))
	chk("T7b Library of Congress own commerce 0/11/4", own == [0, 11, 4], str(own))
	cA.changeHasBuilding(loc, False)


def medTest(cA, cB):
	im = B("BUILDING_HZ_INDEX_MEDICUS")
	trio = [B("BUILDING_HOSPITAL"), B("BUILDING_MEDICAL_CLINIC"), B("BUILDING_HEALTHCARE_MEGACOMPLEX")]
	if min(trio) < 0 or im < 0:
		chk("T7c types", False, str(trio + [im]))
		return
	for b in trio:
		cA.changeHasBuilding(b, True)
	cB.changeHasBuilding(trio[0], True)

	def res():
		return [cA.getBuildingCommerceByBuilding(1, b) for b in trio], [cB.getBuildingCommerceByBuilding(1, b) for b in trio]
	actA = [cA.isActiveBuilding(b) for b in trio]
	r0 = res()
	cB.changeHasBuilding(im, True)
	r1 = res()
	note("T7c Index Medicus: city A (all three, active %s) research %s -> %s; city B (Hospital only) %s -> %s" % (actA, r0[0], r1[0], r0[1], r1[1]))
	dA = sum(r1[0]) - sum(r0[0])
	dB = sum(r1[1]) - sum(r0[1])
	chk("T7c Index Medicus with a Healthcare Megacomplex: +2 research once in the city with all three", dA == 2, "delta %d (active %s)" % (dA, actA))
	chk("T7c Index Medicus with a Hospital: +2 research", dB == 2, "delta %d" % dB)
	cB.changeHasBuilding(im, False)
	r2 = res()
	chk("T7c Index Medicus removed -> back", r2 == r0, str(r2))


def movieTest():
	base = cfg.get("scn_assets", "")
	n = 0
	miss = []
	one = None
	for r in ST["ref"]:
		if r.get("movie", "-") == "-":
			continue
		b = B(r["type"])
		if b < 0:
			continue
		mv = GC.getBuildingInfo(b).getMovie()
		n += 1
		p = os.path.join(base, mv.replace("/", os.sep).replace("\\", os.sep))
		if not mv or not os.path.isfile(p):
			miss.append((r["type"], mv))
		elif r["type"] == "BUILDING_HZ_LIBRARY_OF_CONGRESS":
			one = (mv, os.path.getsize(p))
	note("T7e movie of the Library of Congress (World Wonder): %s" % (one,))
	chk("T7e splash movie defines resolve to files", n == 126 and not miss and one is not None, "%d with movie, %d missing %s" % (n, len(miss), miss[:4]))


def spaceTest():
	pl = GC.getPlayer(0)
	n = grantEra(0, 99, True)
	note("SPACE player 0 granted every enabled technology (%d)" % n)
	tests = []
	e = landPlots(0, EARTH_LAND)
	A0 = pl.getCity(ST["cA"])
	best = None
	for p in e:
		d = plotDistance(p.getX(), p.getY(), A0.getX(), A0.getY())
		if d >= 6 and d <= 12:
			best = p
			break
	if best is not None:
		c = pl.initCity(best.getX(), best.getY())
		if c:
			tests.append(("EARTH", c))
	tnames = {}
	for t in xrange(GC.getNumTerrainInfos()):
		tnames[GC.getTerrainInfo(t).getType()] = t
	for cat, ters in SPACE:
		pp = [p for p in landPlots(0, ters)]
		if not pp:
			M = CyMap()
			for i in xrange(M.numPlots()):
				p = M.plotByIndex(i)
				if not p.isCity() and p.getOwner() in (-1, 0) and GC.getTerrainInfo(p.getTerrainType()).getType() in ters:
					pp.append(p)
					break
		if pp:
			c = pl.initCity(pp[0].getX(), pp[0].getY())
			if c:
				tests.append((cat, c))
				note("SPACE city on %s (%s) at %d,%d" % (cat, GC.getTerrainInfo(pp[0].getTerrainType()).getType(), pp[0].getX(), pp[0].getY()))
			else:
				note("SPACE initCity failed on %s" % cat)
		else:
			note("SPACE no plot of %s on this map" % cat)
	bad = []
	rows = []
	for cat, c in tests:
		nE = 0
		nS = 0
		for r in ST["ref"]:
			b = B(r["type"])
			if b < 0:
				continue
			mc = r.get("mapcat", "")
			if not c.canConstruct(b, False, False, True):
				continue
			if mc.find("EARTH") >= 0:
				nE += 1
			else:
				nS += 1
			if cat == "EARTH" and mc.find("EARTH") < 0:
				bad.append((cat, r["type"], mc))
			if cat != "EARTH" and mc.find(cat) < 0:
				bad.append((cat, r["type"], mc))
		rows.append("%s: buildable now %d Earth-category + %d space-category round-14 buildings" % (cat, nE, nS))
		note("SPACE " + rows[-1])
	chk("T6/T7 space rule: no round-14 building buildable outside its map categories", len(tests) >= 2 and not bad, "%d test cities; %s" % (len(tests), bad[:6]))


def ladderSetup():
	ai = []
	for p in xrange(1, GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(p)
		if pl.isAlive() and not pl.isNPC() and not pl.isHuman():
			ai.append(p)
	if len(ai) < 2:
		note("T7d fewer than two AI civilizations")
		return
	ST["A"] = ai[0]
	ST["B"] = ai[1]
	for p, want in ((ai[0], 16), (ai[1], 160)):
		g = grantEra(p, 7, False)
		pl = GC.getPlayer(p)
		sp = pl.getStartingPlot()
		pp = landPlots(p, EARTH_LAND)
		if sp:
			pp = [(plotDistance(x.getX(), x.getY(), sp.getX(), sp.getY()), x) for x in pp]
			pp.sort(lambda a, b: cmp(a[0], b[0]))
			pp = [x[1] for x in pp]
		t = time.clock()
		for x in pp:
			if pl.getNumCities() >= want:
				break
			if x.isCity() or (x.getOwner() != -1 and x.getOwner() != p):
				continue
			# keep one plot between cities (no adjacent cities)
			near = 0
			for dx in (-1, 0, 1):
				for dy in (-1, 0, 1):
					q = CyMap().plot(x.getX() + dx, x.getY() + dy)
					if q and q.isCity():
						near = 1
			if near:
				continue
			pl.initCity(x.getX(), x.getY())
		note("T7d player %d (%s): %d technologies granted (era <= 7), %d cities now (wanted %d), %.1f s" % (p,
			asc(GC.getCivilizationInfo(pl.getCivilizationType()).getType()), g, pl.getNumCities(), want, time.clock() - t))


def ladderRead():
	rows = ["player\tcities\toption\tcivic\tvalue\tcan_do\tcurrent"]
	for p in (ST["A"], ST["B"]):
		if p < 0:
			continue
		pl = GC.getPlayer(p)
		for o in xrange(GC.getNumCivicOptionInfos()):
			ot = GC.getCivicOptionInfo(o).getType()
			if ot not in LADDERS:
				continue
			for c in xrange(GC.getNumCivicInfos()):
				ci = GC.getCivicInfo(c)
				if ci.getCivicOptionType() != o:
					continue
				rows.append("%d\t%d\t%s\t%s\t%d\t%d\t%d" % (p, pl.getNumCities(), ot, ci.getType(), pl.AI_civicValue(c), pl.canDoCivics(c), pl.getCivics(o) == c))
	wfile("ladder_values.tsv", rows)
	note("T7d ladder values written (%d rows)" % (len(rows) - 1))


class Counting:
	def __init__(self, scr, arrows):
		self.scr = scr
		self.arrows = arrows
		self.n = {"arrow": 0, "calls": 0}

	def __getattr__(self, nm):
		f = getattr(self.scr, nm)
		if nm != "addDDSGFCAt":
			return f
		me = self

		def g(*a):
			me.n["calls"] += 1
			if len(a) > 2 and a[2] in me.arrows:
				me.n["arrow"] += 1
			return f(*a)
		return g


def t5Step():
	import CvScreensInterface
	k = ST["t5"]
	obj = CvScreensInterface.screenMap[CvScreensInterface.TECH_CHOOSER]
	if k == 1:
		note("T5 opening the tech chooser (active player %d)" % GC.getGame().getActivePlayer())
		CvScreensInterface.showTechChooser()
		chk("T5 tech chooser opened", obj.created, "maxX %d minX %d xCellDist %d xRes %d" % (obj.maxX, obj.minX, obj.xCellDist, obj.xRes))
		ST["t5"] = 2
		ST["wait"] = 0
		return
	if k == 2:
		ST["wait"] += 1
		if ST["wait"] < 20:
			return
		AFM = CyArtFileMgr()
		arrows = {}
		for nm in ("ARROW_X", "ARROW_Y", "ARROW_HEAD"):
			arrows[AFM.getInterfaceArtInfo(nm).getPath()] = 1
		real = obj.screen()
		cnt = Counting(real, arrows)
		obj.screen = lambda: cnt
		t = time.clock()
		err = ""
		try:
			try:
				techs = range(GC.getNumTechInfos())
				obj.refresh(techs, True)
			except:
				import traceback
				err = traceback.format_exc()[-400:]
		finally:
			del obj.screen
		drawn = len([1 for x in obj.cellDetails if x])
		vis = 0
		hz = 0
		hzArrows = 0
		for i in xrange(GC.getNumTechInfos()):
			ti = GC.getTechInfo(i)
			if ti.getGridX() > 0 and not obj.isHiddenTech(ti):
				vis += 1
				for j in ti.getPrereqOrTechs():
					if not obj.isHiddenTech(GC.getTechInfo(j)):
						hzArrows += 1
		note("T5 refresh(all, True) %.1f s: cells drawn %d of %d visible; addDDSGFCAt calls %d, arrow pieces %d for %d arrows; error %s" % (
			time.clock() - t, drawn, vis, cnt.n["calls"], cnt.n["arrow"], hzArrows, err or "none"))
		chk("T5 every visible technology cell drawn, no error", not err and drawn == vis, "%d / %d" % (drawn, vis))
		chk("T5 arrows drawn (>= 2 pieces per arrow)", cnt.n["arrow"] >= 2 * hzArrows, "%d pieces for %d arrows" % (cnt.n["arrow"], hzArrows))
		mx = obj.maxX - obj.xRes - obj.minX
		obj.scrollTo(10 ** 7)
		last = None
		for i in xrange(GC.getNumTechInfos()):
			ti = GC.getTechInfo(i)
			if ti.getGridX() > 0 and not obj.isHiddenTech(ti) and (last is None or ti.getGridX() > GC.getTechInfo(last).getGridX()):
				last = i
		lx = obj.getTechPos(last)
		chk("T5 scrolls to the end", obj.scrollOffs == mx and lx >= obj.scrollOffs and lx + obj.wCell <= obj.scrollOffs + obj.xRes,
			"scrollOffs %d = max %d; last tech %s at x %d (column %d) inside [%d, %d]" % (obj.scrollOffs, mx, GC.getTechInfo(last).getType(), lx,
			GC.getTechInfo(last).getGridX(), obj.scrollOffs, obj.scrollOffs + obj.xRes))
		ST["t5"] = 3
		ST["wait"] = 0
		return
	if k == 3:
		ST["wait"] += 1
		if ST["wait"] < 10:
			return
		try:
			obj.screen().hideScreen()
		except:
			fail("T5 hide")
		if obj.created:
			obj.onClose()
		chk("T5 tech chooser closed", not obj.created)
		ST["t5"] = 4
		note("END passes %d fails %d" % (ST["pass"], ST["fail"]))
		finish("R14S done")


def onStart():
	t0 = time.clock()
	for b in xrange(GC.getNumBuildingInfos()):
		ST["bt"][GC.getBuildingInfo(b).getType()] = b
	ST["ref"] = refRows("r14_buildings.tsv")
	pl = GC.getPlayer(0)
	note("START turn %d, players alive %d" % (GC.getGame().getGameTurn(), len([1 for p in xrange(GC.getMAX_PC_PLAYERS()) if GC.getPlayer(p).isAlive()])))
	try:
		e = landPlots(0, EARTH_LAND)
		sp = pl.getStartingPlot()
		e = [(plotDistance(x.getX(), x.getY(), sp.getX(), sp.getY()), x) for x in e]
		e.sort(lambda a, b: cmp(a[0], b[0]))
		cA = pl.initCity(e[0][1].getX(), e[0][1].getY())
		pB = None
		for d, x in e:
			if d >= 4:
				pB = x
				break
		cB = pl.initCity(pB.getX(), pB.getY())
		ST["cA"] = cA.getID()
		note("cities A %s (%d,%d) B %s (%d,%d)" % (asc(cA.getName()), cA.getX(), cA.getY(), asc(cB.getName()), cB.getX(), cB.getY()))
		capTest(cA, cB)
		libTest(cA, cB)
		medTest(cA, cB)
	except:
		fail("R14S T7abc")
	try:
		movieTest()
	except:
		fail("R14S T7e")
	try:
		spaceTest()
	except:
		fail("R14S space")
	try:
		ladderSetup()
	except:
		fail("R14S T7d setup")
	note("onStart checks %.1f s; passes %d fails %d so far" % (time.clock() - t0, ST["pass"], ST["fail"]))
	ST["phase"] = 1


def onTurn(iTurn):
	if ST["phase"] == 1 and iTurn >= 1:
		ST["phase"] = 2
		try:
			ladderRead()
		except:
			fail("R14S T7d read")
		ST["t5"] = 1


def onUpdate():
	if ST["t5"] in (1, 2, 3):
		try:
			t5Step()
		except:
			ST["t5"] = 4
			fail("R14S T5")
			note("END passes %d fails %d" % (ST["pass"], ST["fail"]))
			finish("R14S done (T5 error)")
