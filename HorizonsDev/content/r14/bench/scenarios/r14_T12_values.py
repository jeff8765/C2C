# Scenario for the bench hook (Python 2.4, tabs): round 14 T12 - engine rebuilt18 (content/r14/ENGINE_R18.md section 4
# (a) 3 and 4) against rebuilt17, in a NEW small C2C_Sol game (go14 kind NEW, every seat AI). r14-bench, 2026-12-06.
# Lines "R14W". The same scenario runs under both engines; the values come from the engine's city-AI log (BBAI.log
# "base value" / "final value"), cut into turns by the log's size written at every turn start (t12_marks.tsv).
#   onStart: player 0's team granted every technology up to the era of the five buildings (3 capstones, Madison Avenue,
#            E-ELT); 7 Earth cities A, B1-B5, C; every city 4 best defenders + 2 workers; revolution timer +1000 and
#            anarchy cleared every turn (CvCityAI::AI_chooseProduction returns at once in anarchy);
#            gates: Notary's / Cadastral / Weigh House / Scale Works / Classified Reading Room / Library School in A and
#            B5 (2 copies each = the capstones' PrereqAmountBuildings); Advertising Agency in A + B1-B5 (6 = Madison
#            Avenue's), Skyscraper + Observatory in A; A and C get every building they could finish in 3 turns
#            (T10f: "really easy production trumps everything", AI_chooseBuilding(BUILDINGFOCUS_PRODUCTION, 2))
#   turn t0+1 (stage 1): queues of A and C emptied, city-AI log on (level 3)
#   turn t0+2 (stage 2): the targets (Notary's, Cadastral, Parcel Map, Weigh House, Scale Works, Weights and Measures
#            Office, Hallmarking Hall, Classified Reading Room, Library School, Documentation Centre, Market, Bazaar,
#            Grocer, Observatory) given to B1-B3
#   turn t0+3 (stage 3): Capstone Deed BUILT in A (changeHasBuilding); C (no Notary's / Cadastral / Parcel Map / Market)
#   turn t0+4 (stage 4): Capstone Deed taken away
#   turn t0+5: log off, end. Every stage: queues of A and C emptied.
# ctl:scn_tag=<engine name>
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
ST = {"t0": None, "done": 0, "bt": {}, "A": None, "C": None, "B": [], "all": []}
BBAI = "C:/Users/jeffr/OneDrive/Documents/My Games/Beyond the Sword/Logs/BBAI.log"
EARTH_LAND = ("TERRAIN_GRASSLAND", "TERRAIN_LUSH", "TERRAIN_PLAINS", "TERRAIN_BARREN", "TERRAIN_ROCKY", "TERRAIN_BADLAND",
	"TERRAIN_DESERT", "TERRAIN_SCRUB", "TERRAIN_TAIGA", "TERRAIN_TUNDRA", "TERRAIN_MARSH", "TERRAIN_MUDDY")
FIVE = ("BUILDING_HZ_CAPSTONE_DEED", "BUILDING_HZ_CAPSTONE_MEASURE", "BUILDING_HZ_CAPSTONE_INDEX", "BUILDING_MADISON_AVENUE",
	"BUILDING_EUROPEAN_EXTREMELY_LARGE_TELESCOPE")
GATES = ("BUILDING_HZ_NOTARYS_OFFICE", "BUILDING_HZ_CADASTRAL_OFFICE", "BUILDING_HZ_WEIGH_HOUSE", "BUILDING_HZ_SCALE_WORKS",
	"BUILDING_HZ_CLASSIFIED_READING_ROOM", "BUILDING_HZ_LIBRARY_SCHOOL")
TARGETS = ("BUILDING_HZ_NOTARYS_OFFICE", "BUILDING_HZ_CADASTRAL_OFFICE", "BUILDING_HZ_PARCEL_MAP_OFFICE", "BUILDING_HZ_WEIGH_HOUSE",
	"BUILDING_HZ_SCALE_WORKS", "BUILDING_HZ_WEIGHTS_AND_MEASURES_OFFICE", "BUILDING_HZ_HALLMARKING_HALL",
	"BUILDING_HZ_CLASSIFIED_READING_ROOM", "BUILDING_HZ_LIBRARY_SCHOOL", "BUILDING_HZ_DOCUMENTATION_CENTRE", "BUILDING_MARKET",
	"BUILDING_BAZAAR", "BUILDING_GROCER", "BUILDING_OBSERVATORY")
WATCH_C = ("BUILDING_HZ_NOTARYS_OFFICE", "BUILDING_HZ_CADASTRAL_OFFICE", "BUILDING_HZ_PARCEL_MAP_OFFICE", "BUILDING_MARKET")


def asc(s):
	try:
		if isinstance(s, unicode):
			return s.encode("ascii", "replace")
		return str(s)
	except:
		return "?"


def note(s):
	log("R14W " + s)


def B(ty):
	return ST["bt"].get(ty, -1)


def setCityLog(v):
	import BugOptions
	o = BugOptions.getOption("Autolog__LogLevelCityBBAI")
	f = getattr(o, "file", None)
	wasDirty = 1
	if f is not None:
		wasDirty = f.isDirty()
	o.setValue(v)
	if f is not None and not wasDirty:
		f.dirty = False
	GC.refreshOptionsBUG()
	note("city AI log level now %s (option reads %s)" % (v, o.getValue()))


def plotsFor(p, n):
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
		for (ax, ay) in out:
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


def mark(tag):
	sz = -1
	try:
		sz = os.path.getsize(BBAI)
	except:
		pass
	f = open(os.path.join(outdir, "t12_marks.tsv"), "a")
	f.write("%s\t%d\t%d\n" % (tag, GC.getGame().getGameTurn(), sz))
	f.close()
	note("MARK %s turn %d BBAI.log %d bytes" % (tag, GC.getGame().getGameTurn(), sz))


def calm():
	# v2 (after r17_T12v: A chose only units - financial-difficulty gold call, city defence, 'Celebrity with UNITAI
	# property control' = the emergency property branch, CvCityAI.cpp 1677): gold kept >= 5,000,000; every bad property
	# (crime, disease, pollution, flammability) of player 0's cities set to 0 every turn
	pl = GC.getPlayer(0)
	if pl.getAnarchyTurns() > 0:
		pl.changeAnarchyTurns(-pl.getAnarchyTurns())
	if pl.getRevolutionTimer() < 500:
		pl.changeRevolutionTimer(1000)
	if pl.getGold() < 5000000:
		pl.changeGold(5000000 - pl.getGold())
	bad = []
	for i in xrange(GC.getNumPropertyInfos()):
		ty = GC.getPropertyInfo(i).getType()
		if ty.find("CRIME") >= 0 or ty.find("DISEASE") >= 0 or ty.find("POLLUTION") >= 0 or ty.find("FLAMMAB") >= 0:
			bad.append(i)
	c, it = pl.firstCity(False)
	while c:
		pr = c.getProperties()
		for i in bad:
			pr.setValueByProperty(i, 0)
		c, it = pl.nextCity(it, False)


def status(tag):
	A = cityAt(ST["A"])
	C = cityAt(ST["C"])
	pl = GC.getPlayer(0)
	s = []
	for ty in FIVE:
		b = B(ty)
		s.append("%s A can %d has %d count %d" % (ty[9:], A.canConstruct(b, False, False, False), A.hasBuilding(b), pl.getBuildingCount(b)))
	for ty in WATCH_C:
		b = B(ty)
		s.append("%s C can %d has %d count %d" % (ty[9:], C.canConstruct(b, False, False, False), C.hasBuilding(b), pl.getBuildingCount(b)))
	note("STATUS %s: %s" % (tag, "; ".join(s)))
	note("STATUS %s: A pop %d production %d commerce %s rank gold %d research %d; C pop %d; anarchy %d, revolution timer %d" % (tag,
		A.getPopulation(), A.getYieldRate(1), [A.getCommerceRate(k) for k in xrange(4)], A.findCommerceRateRank(CommerceTypes(0)),
		A.findCommerceRateRank(CommerceTypes(1)), C.getPopulation(), pl.getAnarchyTurns(), pl.getRevolutionTimer()))


def clearAC():
	for xy in (ST["A"], ST["C"]):
		cityAt(xy).clearOrderQueue()


def easy(c):
	# every building the city could finish in 3 turns, given (a few rounds: new ones open up)
	n = 0
	for r in xrange(4):
		got = 0
		for b in xrange(GC.getNumBuildingInfos()):
			if c.hasBuilding(b) or GC.getBuildingInfo(b).getType() in FIVE or GC.getBuildingInfo(b).getType() in TARGETS:
				continue
			if not c.canConstruct(b, False, False, False):
				continue
			if c.getBuildingProductionTurnsLeft(b, 0) <= 3:
				c.changeHasBuilding(b, True)
				got += 1
		n += got
		if not got:
			break
	return n


def onStart():
	t0 = time.clock()
	G = GC.getGame()
	ST["t0"] = G.getGameTurn()
	for b in xrange(GC.getNumBuildingInfos()):
		ST["bt"][GC.getBuildingInfo(b).getType()] = b
	note("START engine %s turn %d" % (cfg.get("scn_tag", "?"), ST["t0"]))
	try:
		pl = GC.getPlayer(0)
		era = 0
		for ty in FIVE + TARGETS + GATES + ("BUILDING_SKYSCRAPER", "BUILDING_ADVERTISING_AGENCY"):
			t = GC.getBuildingInfo(B(ty)).getPrereqAndTech()
			if t >= 0 and GC.getTechInfo(t).getEra() > era:
				era = GC.getTechInfo(t).getEra()
		T = GC.getTeam(pl.getTeam())
		n = 0
		for i in xrange(GC.getNumTechInfos()):
			ti = GC.getTechInfo(i)
			if ti.isDisable() or ti.getEra() > era or ti.getType() == "TECH_DUMMY" or T.isHasTech(i):
				continue
			T.setHasTech(i, True, 0, False, False)
			n += 1
		note("GRANT era <= %d: %d technologies (%.1f s)" % (era, n, time.clock() - t0))
		calm()
		xs = plotsFor(0, 7)
		for xy in xs:
			pl.initCity(xy[0], xy[1])
		ST["all"] = xs
		ST["A"] = xs[0]
		ST["B"] = xs[1:6]
		ST["C"] = xs[6]
		cityAt(ST["A"]).setPopulation(16)
		for xy in xs[1:]:
			cityAt(xy).setPopulation(8)
		A = cityAt(ST["A"])
		for ty in GATES:
			A.changeHasBuilding(B(ty), True)
			cityAt(ST["B"][4]).changeHasBuilding(B(ty), True)
		for xy in [ST["A"]] + ST["B"]:
			cityAt(xy).changeHasBuilding(B("BUILDING_ADVERTISING_AGENCY"), True)
		A.changeHasBuilding(B("BUILDING_SKYSCRAPER"), True)
		A.changeHasBuilding(B("BUILDING_OBSERVATORY"), True)
		nd = 0
		for xy in xs:
			c = cityAt(xy)
			u = c.AI_bestUnitAI(UnitAITypes.UNITAI_CITY_DEFENSE)
			if u >= 0:
				for j in xrange(4):
					pl.initUnit(u, xy[0], xy[1], UnitAITypes.UNITAI_CITY_DEFENSE, DirectionTypes.DIRECTION_SOUTH)
					nd += 1
			for ai, cnt in ((UnitAITypes.UNITAI_CITY_DEFENSE, 2), (UnitAITypes.UNITAI_CITY_COUNTER, 2), (UnitAITypes.UNITAI_WORKER, 3), (UnitAITypes.UNITAI_HUNTER, 2)):
				w = c.AI_bestUnitAI(ai)
				if w >= 0:
					for j in xrange(cnt):
						pl.initUnit(w, xy[0], xy[1], ai, DirectionTypes.DIRECTION_SOUTH)
						nd += 1
		ea = easy(A)
		ec = easy(cityAt(ST["C"]))
		calm()
		note("CITIES A %s %s B %s C %s %s; %d units; easy buildings given A %d C %d" % (ST["A"], asc(A.getName()), ST["B"], ST["C"], asc(cityAt(ST["C"]).getName()), nd, ea, ec))
		status("start")
	except:
		fail("R14W start")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)
		try:
			calm()
		except:
			pass


def onTurn(iTurn):
	if ST["t0"] is None or ST["done"]:
		return
	k = iTurn - ST["t0"]
	try:
		calm()
		if k == 1:
			setCityLog(3)
		elif k == 2:
			for xy in ST["B"][:3]:
				c = cityAt(xy)
				for ty in TARGETS:
					c.changeHasBuilding(B(ty), True)
		elif k == 3:
			cityAt(ST["A"]).changeHasBuilding(B("BUILDING_HZ_CAPSTONE_DEED"), True)
		elif k == 4:
			cityAt(ST["A"]).changeHasBuilding(B("BUILDING_HZ_CAPSTONE_DEED"), False)
		if k >= 1 and k <= 4:
			clearAC()
			mark("stage%d" % k)
			status("stage%d" % k)
		if k >= 5:
			mark("end")
			setCityLog(0)
			ST["done"] = 1
			finish("R14W done")
	except:
		fail("R14W turn")
