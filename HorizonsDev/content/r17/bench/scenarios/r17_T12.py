# Scenario for the bench hook (Python 2.4, tabs): round 17 T1 + T2 - load proof and content census in a NEW small game
# (r17-bench, 2026-12-19; paper content/r17/BENCH_R17.md). Runs without the stage (baseline: counts, load time; the
# round-17 Types are then absent) and with it. Lines "R17C".
#   logs: Xml_MissingTypes.log / PythonErr.log at the start and at the end
#   counts: buildings, BUILDING_HZ_, round-17 types present
#   bld_dump.tsv: every round-17 building of ref/r17_buildings.tsv as the engine holds it (prereq tech, obsolete tech,
#                 button + file exists, movie + file exists, cost, max global / player instances)
#   concepts / hints: the 18 Mosaic pages (text resolves, every [LINK=...] target resolves), the 12 hints
#   spot.tsv: ten items of different eras: city A gets the building (changeHasBuilding), every city number of A and of
#             the other city B before / after; Tyre Works without and with Rubber (changeFreeBonus); an FP building
#             before / after its ObsoleteTech is granted
#   space: player 0 gets every enabled technology; one Earth city + one city on each space terrain found; canConstruct
#          (cost ignored) of the 326 round-17 buildings in each: a building outside its map categories = FAIL
# ctl:scn_ref=<ref folder>  ctl:scn_assets=<mod>/Assets
from CvPythonExtensions import *
import os
import re
import time
GC = CyGlobalContext()
ST = {"pass": 0, "fail": 0, "bt": {}, "ref": []}
EARTH_LAND = ("TERRAIN_GRASSLAND", "TERRAIN_LUSH", "TERRAIN_PLAINS", "TERRAIN_BARREN", "TERRAIN_ROCKY", "TERRAIN_BADLAND",
	"TERRAIN_DESERT", "TERRAIN_SCRUB", "TERRAIN_TAIGA", "TERRAIN_TUNDRA", "TERRAIN_MARSH", "TERRAIN_MUDDY")
SPACE = (("LUNAR", ("TERRAIN_LUNAR_MARE", "TERRAIN_LUNAR_HIGHLAND", "TERRAIN_LUNAR_REGOLITH", "TERRAIN_LUNAR_RILLE", "TERRAIN_LUNAR_DOME")),
	("MARTIAN", ("TERRAIN_MARTIAN_PLAINS", "TERRAIN_MARTIAN_DESERT", "TERRAIN_MARTIAN_ROCKY", "TERRAIN_MARTIAN_BARREN", "TERRAIN_MARTIAN_DUNES",
		"TERRAIN_MARTIAN_PERMAFROST", "TERRAIN_MARTIAN_ICE")),
	("VENUSIAN", ("TERRAIN_VENUS_HIGHLANDS", "TERRAIN_VENUS_LOWLANDS", "TERRAIN_VENUS")),
	("CISLUNAR", ("TERRAIN_ORBIT", "TERRAIN_CISLUNAR_SPACE")),
	("SOLAR_SYSTEM", ("TERRAIN_INNER_SOLAR_SYSTEM",)))
# the spot items (T2): one per batch, of different kinds
SPOT = ("BUILDING_HZ_ROYAL_COUNTING_TABLE", "BUILDING_HZ_OSIREION", "BUILDING_HZ_GORTYN_CODE",
	"BUILDING_HZ_MAGISTRACY_OF_HEALTH", "BUILDING_HZ_WAR_SCHOOL", "BUILDING_HZ_TYRE_WORKS", "BUILDING_HZ_EINSTEIN_TOWER",
	"BUILDING_HZ_GAMING_CONTROL_BOARD", "BUILDING_HZ_HUMAN_BRAIN_PROJECT", "BUILDING_HZ_GOSSIP_CIRCLE")


def note(s):
	log("R17C " + s)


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


def tname(i):
	if i < 0 or i >= GC.getNumTechInfos():
		return "-"
	return GC.getTechInfo(i).getType()


def techIdx(ty):
	for i in xrange(GC.getNumTechInfos()):
		if GC.getTechInfo(i).getType() == ty:
			return i
	return -1


def logsDir():
	try:
		import SystemPaths
		return os.path.join(SystemPaths.userDir, "Logs")
	except:
		return None


def logState(tag):
	d = logsDir()
	if d is None:
		note("LOGS cannot be found from here")
		return
	for n in ("Xml_MissingTypes.log", "PythonErr.log"):
		p = os.path.join(d, n)
		if not os.path.isfile(p):
			note("LOG %s %s: no file" % (tag, n))
			continue
		lines = [l for l in open(p).read().replace("\r", "").split("\n") if l.strip()]
		note("LOG %s %s: %d lines %s" % (tag, n, len(lines), [l[:160] for l in lines[:8]]))


def counts():
	hz = [i for i in xrange(GC.getNumBuildingInfos()) if GC.getBuildingInfo(i).getType().startswith("BUILDING_HZ_")]
	n17 = len([r for r in ST["ref"] if B(r["type"]) >= 0])
	note("COUNTS buildings %d (BUILDING_HZ_ %d); round-17 present %d of %d; techs %d; units %d; concepts %d" % (GC.getNumBuildingInfos(), len(hz),
		n17, len(ST["ref"]), GC.getNumTechInfos(), GC.getNumUnitInfos(), GC.getNumNewConceptInfos()))
	return n17


def bldDump():
	base = cfg.get("scn_assets", "")
	lines = ["type\tindex\tdesc\tprereq_tech\tobsolete_tech\tbutton\tbutton_file\tmovie\tmovie_file\tcost\tmax_global\tmax_player\tmismatch"]
	bad = []
	nMov = 0
	for r in ST["ref"]:
		b = B(r["type"])
		if b < 0:
			lines.append("%s\t-1" % r["type"])
			bad.append((r["type"], "absent"))
			continue
		info = GC.getBuildingInfo(b)
		bt = info.getButton()
		bf = os.path.isfile(os.path.join(base, bt.replace("/", os.sep).replace("\\", os.sep)))
		mv = "-"
		try:
			mv = info.getMovie() or "-"
		except:
			mv = "?"
		mf = 0
		if mv not in ("-", "?"):
			mf = os.path.isfile(os.path.join(base, mv.replace("/", os.sep).replace("\\", os.sep)))
			nMov += 1
		mis = []
		if tname(info.getPrereqAndTech()) != r["prereq_tech"]:
			mis.append("tech")
		ot = tname(info.getObsoleteTech())
		if ot != r["obsolete_tech"]:
			mis.append("obsolete")
		if not bf:
			mis.append("button")
		if (r["movie"] != "-") != (mv not in ("-", "?")) or (r["movie"] != "-" and not mf):
			mis.append("movie")
		if str(info.getMaxGlobalInstances()) != r["max_global"].replace("-", "-1") or str(info.getMaxPlayerInstances()) != r["max_player"].replace("-", "-1"):
			mis.append("instances")
		desc = asc(info.getDescription())
		if desc.startswith("TXT_KEY") or desc.find(":") >= 0:
			mis.append("desc")
		if mis:
			bad.append((r["type"], " ".join(mis)))
		lines.append("%s\t%d\t%s\t%s\t%s\t%s\t%d\t%s\t%d\t%d\t%d\t%d\t%s" % (r["type"], b, desc, tname(info.getPrereqAndTech()), ot, bt, bf, mv, mf,
			info.getProductionCost(), info.getMaxGlobalInstances(), info.getMaxPlayerInstances(), " ".join(mis) or "-"))
	wfile("bld_dump.tsv", lines)
	chk("T2 every round-17 building resolvable, tech / obsolete tech / button file / movie file / instances / name as the staged XML",
		not bad, "%d listed, %d with movie, %d problems %s" % (len(ST["ref"]), nMov, len(bad), bad[:8]))


def conceptCheck():
	TR = CyTranslator()
	pages = []
	for i in xrange(GC.getNumNewConceptInfos()):
		ty = GC.getNewConceptInfo(i).getType()
		if ty.find("MOSAIC") >= 0:
			pages.append(i)
	bad = []
	nLinks = 0
	for i in pages:
		info = GC.getNewConceptInfo(i)
		t = info.getCivilopedia()
		d = asc(info.getDescription())
		if not t or t.find("TXT_KEY") >= 0 or d.startswith("TXT_KEY"):
			bad.append((info.getType(), "text"))
		if i == pages[0]:
			note("CONCEPT first page text starts: %s" % asc(t)[:300])
		for m in re.finditer(r"(?i)(?:\[LINK=|<link=)([A-Za-z0-9_]+)", asc(t)):
			nLinks += 1
			if GC.getInfoTypeForString(m.group(1).upper()) < 0:
				bad.append((info.getType(), m.group(1)))
	nh = 0
	nhOk = 0
	try:
		for k in xrange(1, 13):
			key = "TXT_KEY_HZ_MOSAIC_HINT_%d" % k
			t = TR.getText(key, ())
			nh += 1
			if t and t != key:
				nhOk += 1
		inGame = -1
		try:
			inGame = GC.getNumHints()
		except:
			pass
		note("HINTS mosaic hint texts resolved %d of %d; hints in the game %d" % (nhOk, nh, inGame))
	except:
		fail("hints")
	chk("T1 Mosaic pages: 18, texts resolve, every link target resolves", len(pages) == 18 and not bad and nLinks > 0, "%d pages, %d links, problems %s" % (len(pages), nLinks, bad[:6]))
	chk("T1 Mosaic hints: 12 texts resolve", nhOk == 12, "%d" % nhOk)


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


def tryv(fn, *a):
	try:
		return fn(*a)
	except:
		return None


def snap(c, b):
	d = {}
	for y in (0, 1, 2):
		d["yield%d" % y] = tryv(c.getYieldRate, y)
		d["yieldmod%d" % y] = tryv(c.getBaseYieldRateModifier, y, 0)
		d["yieldratemod%d" % y] = tryv(c.getYieldRateModifier, y)
		if b >= 0:
			d["yieldfromb100_%d" % y] = tryv(c.getBaseYieldRateFromBuilding100, y, b)
	for k in (0, 1, 2, 3):
		d["comm100_%d" % k] = tryv(c.getCommerceRateTimes100, k)
		d["commmod%d" % k] = tryv(c.getCommerceRateModifier, k)
		if b >= 0:
			d["commbyb%d" % k] = tryv(c.getBuildingCommerceByBuilding, k, b)
	d["happy"] = tryv(c.happyLevel)
	d["unhappy"] = tryv(c.unhappyLevel, 0)
	d["goodhealth"] = tryv(c.goodHealth)
	d["badhealth"] = tryv(c.badHealth, False)
	if b >= 0:
		d["bhappy"] = tryv(c.getBuildingHappiness, b)
		d["bhealth"] = tryv(c.getBuildingHealth, b)
		d["active"] = tryv(c.isActiveBuilding, b)
	d["gprate"] = tryv(c.getBaseGreatPeopleRate)
	d["gpmod"] = tryv(c.getGreatPeopleRateModifier)
	d["freexp"] = tryv(c.getFreeExperience)
	d["milprod"] = tryv(c.getMilitaryProductionModifier)
	d["bdefense"] = tryv(c.getBuildingDefense)
	d["maint100"] = tryv(c.getMaintenanceTimes100)
	for dm in xrange(DomainTypes.NUM_DOMAIN_TYPES):
		d["domprod%d" % dm] = tryv(c.getDomainProductionModifier, dm)
		d["domxp%d" % dm] = tryv(c.getDomainFreeExperience, dm)
	for s in xrange(GC.getNumSpecialistInfos()):
		v = tryv(c.getMaxSpecialistCount, s)
		if v:
			d["maxspec_%s" % GC.getSpecialistInfo(s).getType()] = v
		v = tryv(c.getFreeSpecialistCount, s)
		if v:
			d["freespec_%s" % GC.getSpecialistInfo(s).getType()] = v
	d["tradeRoutes"] = tryv(c.getTradeRoutes)
	return d


def delta(a, b):
	out = []
	ks = {}
	for k in a.keys() + b.keys():
		ks[k] = 1
	ks = ks.keys()
	ks.sort()
	for k in ks:
		x = a.get(k)
		y = b.get(k)
		if x != y:
			out.append("%s %s->%s" % (k, x, y))
	return out


def spotOne(rows, tag, cA, cB, b):
	a0 = snap(cA, b)
	b0 = snap(cB, b)
	cA.changeHasBuilding(b, True)
	a1 = snap(cA, b)
	b1 = snap(cB, b)
	dA = delta(a0, a1)
	dB = delta(b0, b1)
	rows.append("%s\tcity A\t%s" % (tag, "; ".join(dA)))
	rows.append("%s\tcity B\t%s" % (tag, "; ".join(dB)))
	note("SPOT %s A: %s | B: %s" % (tag, "; ".join(dA)[:700], "; ".join(dB)[:300]))
	return a1


def spotTest(cA, cB):
	rows = ["item\tcity\tchanges (before->after)"]
	P = GC.getPlayer(0)
	T = GC.getTeam(P.getTeam())
	for ty in SPOT:
		b = B(ty)
		if b < 0:
			chk("T2 spot %s" % ty, False, "absent")
			continue
		try:
			if ty == "BUILDING_HZ_TYRE_WORKS":
				rub = GC.getInfoTypeForString("BONUS_RUBBER")
				note("SPOT Tyre Works: Rubber in city A before %d" % cA.getNumBonuses(rub))
				spotOne(rows, ty + " (no Rubber)", cA, cB, b)
				x0 = snap(cA, b)
				cA.changeFreeBonus(rub, 1)
				x1 = snap(cA, b)
				d = delta(x0, x1)
				rows.append("%s (Rubber given to A, building in)\tcity A\t%s" % (ty, "; ".join(d)))
				note("SPOT Tyre Works + Rubber (has %d): %s" % (cA.getNumBonuses(rub), "; ".join(d)))
				cA.changeHasBuilding(b, False)
				y0 = snap(cA, b)
				cA.changeHasBuilding(b, True)
				y1 = snap(cA, b)
				d2 = delta(y0, y1)
				rows.append("%s (with Rubber)\tcity A\t%s" % (ty, "; ".join(d2)))
				note("SPOT Tyre Works with Rubber, building added: %s" % "; ".join(d2))
				cA.changeHasBuilding(b, False)
				cA.changeFreeBonus(rub, -1)
			elif ty == "BUILDING_HZ_GOSSIP_CIRCLE":
				spotOne(rows, ty, cA, cB, b)
				ob = techIdx("TECH_CITY_PLANNING")
				z0 = snap(cA, b)
				T.setHasTech(ob, True, 0, False, False)
				z1 = snap(cA, b)
				d = delta(z0, z1)
				rows.append("%s (ObsoleteTech City Planning granted)\tcity A\t%s" % (ty, "; ".join(d)))
				canB = cB.canConstruct(b, False, False, True)
				note("SPOT Gossip Circle after City Planning: %s; canConstruct in B %d" % ("; ".join(d), canB))
				chk("T2 FP Gossip Circle goes obsolete at City Planning (inactive, not buildable)", z1.get("active") in (0, False) and not canB,
					"active %s -> %s; canConstruct %d" % (z0.get("active"), z1.get("active"), canB))
				cA.changeHasBuilding(b, False)
			else:
				spotOne(rows, ty, cA, cB, b)
				cA.changeHasBuilding(b, False)
		except:
			fail("spot %s" % ty)
	wfile("spot.tsv", rows)
	note("SPOT done, %d rows" % (len(rows) - 1))


def grantAll(p):
	T = GC.getTeam(GC.getPlayer(p).getTeam())
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		ti = GC.getTechInfo(i)
		if ti.isDisable() or ti.getType() == "TECH_DUMMY":
			continue
		if not T.isHasTech(i):
			T.setHasTech(i, True, p, False, False)
			n += 1
	return n


def spaceTest(cA):
	pl = GC.getPlayer(0)
	n = grantAll(0)
	note("SPACE player 0 granted every enabled technology (%d)" % n)
	tests = [("EARTH", cA)]
	for cat, ters in SPACE:
		pp = landPlots(0, ters)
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
	# the colony base each space-only item asks for (PrereqInCityBuildings), given to its city as a player would build it
	base = {"LUNAR": "BUILDING_SPACE_COLONY_LUNAR_BASE", "MARTIAN": "BUILDING_SPACE_COLONY_MARTIAN", "VENUSIAN": "BUILDING_SPACE_COLONY_VENUS"}
	for cat, c in tests:
		if base.has_key(cat):
			lunar0 = B("BUILDING_HZ_LUNAR_AIR_COMMISSION")
			n0 = len([1 for r in ST["ref"] if B(r["type"]) >= 0 and c.canConstruct(B(r["type"]), False, False, True)])
			bb = B(base[cat])
			if bb >= 0:
				c.changeHasBuilding(bb, True)
			note("SPACE %s city: %d round-17 buildable before its colony base, base %s given (type %d)" % (cat, n0, base[cat], bb))
	bad = []
	rows = ["city\ttype\tmapcat\tcan"]
	for cat, c in tests:
		nE = 0
		nS = 0
		for r in ST["ref"]:
			b = B(r["type"])
			if b < 0:
				continue
			mc = r.get("mapcat", "")
			can = c.canConstruct(b, False, False, True)
			if mc != "MAPCATEGORY_EARTH":
				rows.append("%s\t%s\t%s\t%d" % (cat, r["type"], mc, can))
			if not can:
				continue
			if mc.find("EARTH") >= 0:
				nE += 1
			else:
				nS += 1
			if cat == "EARTH" and mc.find("EARTH") < 0:
				bad.append((cat, r["type"], mc))
			if cat != "EARTH" and mc.find(cat) < 0:
				bad.append((cat, r["type"], mc))
		note("SPACE %s: buildable now %d Earth-category + %d space-category round-17 buildings" % (cat, nE, nS))
	wfile("space.tsv", rows)
	lunar = B("BUILDING_HZ_LUNAR_AIR_COMMISSION")
	for cat, c in tests:
		if cat in ("EARTH", "LUNAR") and lunar >= 0:
			note("SPACE Lunar Air Commission canConstruct in %s city: %d" % (cat, c.canConstruct(lunar, False, False, True)))
	chk("T2 space rule: no round-17 building buildable outside its map categories", len(tests) >= 2 and not bad, "%d test cities; %s" % (len(tests), bad[:6]))
	# effects of the space item in its own city
	for cat, c in tests:
		if cat == "LUNAR" and lunar >= 0:
			rr = []
			spotOne(rr, "BUILDING_HZ_LUNAR_AIR_COMMISSION (Lunar city)", c, cA, lunar)
			c.changeHasBuilding(lunar, False)
			f = open(os.path.join(outdir, "spot.tsv"), "a")
			f.write("\n".join(rr) + "\n")
			f.close()


def onStart():
	t0 = time.clock()
	for b in xrange(GC.getNumBuildingInfos()):
		ST["bt"][GC.getBuildingInfo(b).getType()] = b
	ST["ref"] = refRows("r17_buildings.tsv")
	note("START turn %d map %dx%d" % (GC.getGame().getGameTurn(), CyMap().getGridWidth(), CyMap().getGridHeight()))
	logState("start")
	n17 = 0
	try:
		n17 = counts()
	except:
		fail("R17C counts")
	if n17 == 0:
		note("no round-17 type in the engine (no stage): baseline only")
		logState("end")
		finish("R17C done (baseline)")
		return
	for name, fn in (("bldDump", bldDump), ("concepts", conceptCheck)):
		try:
			fn()
		except:
			fail("R17C " + name)
	cA = None
	try:
		pl = GC.getPlayer(0)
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
		note("cities A %s (%d,%d) B %s (%d,%d)" % (asc(cA.getName()), cA.getX(), cA.getY(), asc(cB.getName()), cB.getX(), cB.getY()))
		spotTest(cA, cB)
	except:
		fail("R17C spot")
	try:
		if cA is not None:
			spaceTest(cA)
	except:
		fail("R17C space")
	logState("end")
	note("END passes %d fails %d (%.1f s)" % (ST["pass"], ST["fail"], time.clock() - t0))
	finish("R17C done")
