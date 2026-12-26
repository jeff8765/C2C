# Scenario for the bench hook (Python 2.4, runs inside the game): functional test of round 6 "Atlas".
# Needs cfg key scn_r6_lists = the file written by make_r6_lists.py.  Optional: scn_tests=T1,T2,... (default: every
# test but T7), ctl:dump=<file> for T9.  Commands: bench\ATLAS_TESTS.md.
#
# Every result is ONE line:  "R6 OK <test> ..." | "R6 FAIL <test> ..." | "R6 <test> ..." (information);
# an exception in a test shows as HOOKERROR + traceback and "R6 FAIL <test> exception"; each test is independent.
# The run ends with "R6 SUMMARY ok=N fail=M" and then ends itself (finish), once the turn-based tests are done.
#   T1 load          every Type of the lists resolves; counts against the design; names are not raw TXT_KEYs
#   T2 placement     the map as generated: copies, spacing, Earth quota of the world size, space wonders on C2C_Sol
#   T3 features      every feature by hand on a plot of the test city: canHaveFeature, yields, workable, passability,
#                    refused on an unlisted terrain; then every "Wonder of Nature" / landmark building near / not near
#   T4 stories       every AV / AW story fires for the owner of the wonder's plot, never for a civilization without one
#   T5 spirits       a test civilization walks up the era gateways, one per turn; one spirit per era; skipped era
#   T6 survey        HzAtlas.placeMissing() on a map stripped of the new wonders; the volcano guard; the survey event
#   T7 peoples       (separate run) every new civilization with every leader joins the game and survives a few turns
#   T8 outbound      AO wonders and reports; AX yard, worldships, Depart, world limit, letters
#   T9 help text     the dump of ctl:dump has every new building / unit, without raw TXT_KEYs
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
ST = {"ok": 0, "fail": 0, "per": {}, "pending": {}, "bodies": {}}
DEFAULT_TESTS = "T1,T2,T3,T4,T5,T6,T8,T9,T10"
R6B = ("AN", "AS", "AB", "AV", "AW", "AY", "AP", "AQ", "AA", "AO", "AX")
# T10 (review B, 2026-11-13): the event-lottery denominator and great people in space - r6_measure.py
try:
	execfile(os.path.join(os.path.dirname(cfg["scenario"]), "r6_measure.py"), globals())
except:
	fail("loading r6_measure.py")


# ------------------------------------------------------------------------------------------------------ basics
def T(s):
	return GC.getInfoTypeForString(s)


def lst(d, k):
	v = d.get(k, "")
	if not v:
		return []
	return v.split(",")


def num(d, k, default=0):
	try:
		return int(d.get(k, "") or default)
	except:
		return default


def short(s):
	for p in ("FEATURE_PLATY_HZ_NW_", "FEATURE_PLATY_", "EVENTTRIGGER_HZ_", "EVENT_HZ_", "BUILDING_HZ_", "UNIT_HZ_",
			"CIVILIZATION_HZ_", "LEADER_HZ_", "BUILDING_", "TERRAIN_", "TECH_"):
		if s.startswith(p):
			return s[len(p):]
	return s


def _count(test, key):
	r = ST["per"].setdefault(test, [0, 0])
	if key == "ok":
		r[0] += 1
	else:
		r[1] += 1
	ST[key] += 1


def ok(test, msg):
	_count(test, "ok")
	log("R6 OK %s %s" % (test, msg))


def bad(test, msg):
	_count(test, "fail")
	log("R6 FAIL %s %s" % (test, msg))


def note(test, msg):
	log("R6 %s %s" % (test, msg))


def check(test, cond, msg):
	if cond:
		ok(test, msg)
	else:
		bad(test, msg)
	return cond


def want(t):
	return t in ST["tests"]


def run(t, fn, *args):
	"""run one test (or one part); an exception is reported and the next test goes on"""
	try:
		return fn(*args)
	except:
		fail("R6 %s %s" % (t, getattr(fn, "__name__", "")))
		bad(t, "exception in %s (traceback above)" % getattr(fn, "__name__", ""))
	return None


def readLists():
	rows = []
	for line in open(cfg["scn_r6_lists"]).read().split("\n"):
		if not line.strip():
			continue
		parts = line.split("\t")
		d = {}
		if len(parts) > 3:
			for kv in parts[3].split(";"):
				if kv.find("=") > 0:
					k, v = kv.split("=", 1)
					d[k] = v
		rows.append((parts[0], parts[1], int(parts[2]), d))
	return rows


def rows(kind, batch=None):
	out = []
	for r in ST["rows"]:
		if r[0] == kind and (batch is None or r[3].get("batch") in batch):
			out.append(r)
	return out


def rowOf(kind, ty):
	for r in ST["rows"]:
		if r[0] == kind and r[1] == ty:
			return r
	return None


def asc(s):
	try:
		if isinstance(s, unicode):
			return s.encode("ascii", "replace")
		return str(s)
	except:
		return "?"


def isText(s):
	"""a display text, not a missing key"""
	try:
		s = u"%s" % s
	except:
		return False
	return len(s) > 0 and s.find(u"TXT_KEY") < 0


def ylds(p):
	return [p.getYield(YieldTypes(k)) for k in (0, 1, 2)]


def dist(a, b):
	return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def grantAll(pl, iPlayer):
	team = GC.getTeam(pl.getTeam())
	iCap = T("TECH_KARDASHEV_ASCENSION")
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		if i != iCap and not GC.getTechInfo(i).isDisable() and not team.isHasTech(i):
			team.setHasTech(i, True, iPlayer, False, False)
			n += 1
	return n


def grantUpTo(pl, iPlayer, E):
	team = GC.getTeam(pl.getTeam())
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		info = GC.getTechInfo(i)
		if not info.isDisable() and info.getEra() <= E and not team.isHasTech(i):
			team.setHasTech(i, True, iPlayer, False, False)
			n += 1
	return n


def grant(pl, iPlayer, techs):
	team = GC.getTeam(pl.getTeam())
	for t in techs:
		i = T(t)
		if i >= 0 and not team.isHasTech(i):
			team.setHasTech(i, True, iPlayer, False, False)


def give(city, names):
	done = []
	for s in names:
		i = T(s)
		if i >= 0 and not city.hasBuilding(i):
			city.changeHasBuilding(i, True)
			done.append(short(s))
	return done


def isSol():
	return GC.getMap().getMapScriptName().find("Sol") >= 0


# --------------------------------------------------------------------------------------------- map helpers
def platyPlots():
	"""{feature index: [(x, y), ...]} for every _PLATY_ feature on the map"""
	MAP = GC.getMap()
	plat = {}
	for i in xrange(GC.getNumFeatureInfos()):
		if GC.getFeatureInfo(i).getType().find("_PLATY_") >= 0:
			plat[i] = []
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		f = p.getFeatureType()
		if f in plat:
			plat[f].append((p.getX(), p.getY()))
	return plat


def landPlot(avoid, gap, ring=None, center=None):
	"""an unowned flat Earth land plot (grass / plains / lush ...), at least `gap` from every plot of avoid"""
	MAP = GC.getMap()
	good = ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH", "TERRAIN_SCRUB", "TERRAIN_DESERT", "TERRAIN_TAIGA")
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.isWater() or p.isCity() or p.isPeak() or p.getOwner() != -1 or p.getFeatureType() >= 0 and GC.getFeatureInfo(p.getFeatureType()).getType().find("_PLATY_") >= 0:
			continue
		if GC.getTerrainInfo(p.getTerrainType()).getType() not in good:
			continue
		xy = (p.getX(), p.getY())
		far = True
		for a in avoid:
			if dist(a, xy) < gap:
				far = False
				break
		if not far:
			continue
		if center is not None and ring is not None and not (ring[0] <= dist(center, xy) <= ring[1]):
			continue
		# room round it: at least 15 land plots in the 5x5 square
		n = 0
		for dx in xrange(-2, 3):
			for dy in xrange(-2, 3):
				q = MAP.plot(p.getX() + dx, p.getY() + dy)
				if q is not None and not q.isWater():
					n += 1
		if n >= 15:
			return p
	return None


def anyPlot(avoid, gap):
	"""fallback for new test civilizations when Earth is full (run A3, Sol Duel): any unowned flat land plot without a
	feature or resource - on C2C_Sol that is mostly space (every body and all space is flat land)"""
	MAP = GC.getMap()
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.isWater() or p.isCity() or p.isPeak() or p.isImpassable() or p.getOwner() != -1 or p.getFeatureType() >= 0 or p.getBonusType(-1) >= 0:
			continue
		xy = (p.getX(), p.getY())
		far = True
		for a in avoid:
			if dist(a, xy) < gap:
				far = False
				break
		if far:
			return p
	return None


def findPlots(terrains, n, gap, taken):
	MAP = GC.getMap()
	want_ = [T(t) for t in terrains]
	spots = []
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getTerrainType() not in want_ or p.isCity() or p.getFeatureType() != -1:
			continue
		far = True
		for xy in taken + spots:
			if dist(xy, (p.getX(), p.getY())) < gap:
				far = False
				break
		if far:
			spots.append((p.getX(), p.getY()))
			if len(spots) >= n:
				break
	return spots


def coreFor(terrain):
	for key, core in (("LUNAR", "BUILDING_SPACE_COLONY_LUNAR_BASE"), ("MARTIAN", "BUILDING_SPACE_COLONY_MARTIAN"),
			("VENUS", "BUILDING_SPACE_COLONY_VENUS"), ("TITAN", "BUILDING_SPACE_COLONY_TITAN_BASE"),
			("CISLUNAR", "BUILDING_SPACE_COLONY_CISLUNAR")):
		if terrain.find(key) >= 0:
			return core
	return "BUILDING_SPACE_COLONY_DEEP_SPACE"


def newCity(pl, iPlayer, x, y, pop, core=None):
	c = pl.initCity(x, y)
	c.setCulture(iPlayer, 2000000, True)
	c.setPopulation(pop)
	if core is not None and T(core) >= 0:
		c.changeHasBuilding(T(core), True)
	return c


def bodyCity(body, terrains):
	"""a city of player 0 on a space body (one per body, cached) and a free neighbour plot on the body"""
	if ST["bodies"].has_key(body):
		return ST["bodies"][body]
	res = None
	pl = GC.getPlayer(ST["p0"])
	sp = findPlots(terrains, 1, 3, ST["taken"])
	if sp:
		x, y = sp[0]
		ST["taken"].append((x, y))
		c = newCity(pl, ST["p0"], x, y, 30, coreFor(terrains[0]))
		res = (c.getID(), x, y)
		note("setup", "city on %s at (%d,%d) on %s, core %s" % (body, x, y, terrains[0], short(coreFor(terrains[0]))))
	else:
		note("setup", "no free plot of %s for a city on %s" % (",".join([short(t) for t in terrains]), body))
	ST["bodies"][body] = res
	return res


def neighbourPlot(x0, y0, terrains):
	"""a plot next to (x0, y0) without city or feature; its terrain is set to the first of terrains if needed"""
	MAP = GC.getMap()
	want_ = [T(t) for t in terrains]
	best = None
	for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
		q = MAP.plot(x0 + dx, y0 + dy)
		if q is None or q.isCity() or q.getFeatureType() != -1 or q.isWater():
			continue
		if q.getTerrainType() in want_:
			return q
		if best is None:
			best = q
	if best is not None:
		best.setTerrainType(want_[0], True, True)
	return best


def freeSlot():
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		p = GC.getPlayer(i)
		if not p.isEverAlive() and not p.isAlive():
			return i
	return -1


def usedCivLeaders():
	civs, leaders = {}, {}
	for i in xrange(GC.getMAX_PLAYERS()):
		p = GC.getPlayer(i)
		if p.isAlive():
			civs[p.getCivilizationType()] = 1
			leaders[p.getLeaderType()] = 1
	return civs, leaders


def someCivLeader():
	"""an ordinary playable civilization and one of its leaders that nobody in the game uses (not round 6)"""
	civs, leaders = usedCivLeaders()
	for c in xrange(GC.getNumCivilizationInfos()):
		info = GC.getCivilizationInfo(c)
		if civs.has_key(c) or not info.isPlayable() or info.getType().find("_HZ_") >= 0:
			continue
		for l in xrange(GC.getNumLeaderHeadInfos()):
			if not leaders.has_key(l) and info.isLeaders(l):
				return c, l
	return -1, -1


def newPlayer(iCiv, iLeader, tag, pop=6):
	"""a new civilization in a free slot (CyGame.addPlayer, as Revolution does) with one city on free Earth land"""
	slot = freeSlot()
	if slot < 0 or iCiv < 0 or iLeader < 0:
		note(tag, "no free player slot / civilization (slot %d civ %d leader %d)" % (slot, iCiv, iLeader))
		return None
	p = landPlot(ST["taken"], 6) or landPlot(ST["taken"], 4) or anyPlot(ST["taken"], 3)
	if p is None:
		note(tag, "no free land for a new civilization")
		return None
	GAME = GC.getGame()
	GAME.addPlayer(slot, iLeader, iCiv, False)
	pl = GC.getPlayer(slot)
	pl.setAlive(True, False)
	c = pl.initCity(p.getX(), p.getY())
	c.setCulture(slot, 5000, True)
	c.setPopulation(pop)
	if T("BUILDING_PALACE") >= 0 and not c.hasBuilding(T("BUILDING_PALACE")):
		c.changeHasBuilding(T("BUILDING_PALACE"), True)
	ST["taken"].append((p.getX(), p.getY()))
	note(tag, "new player %d: %s / %s, city %s at (%d,%d), alive %s" % (slot, GC.getCivilizationInfo(iCiv).getType(),
		GC.getLeaderHeadInfo(iLeader).getType(), c.getName(), p.getX(), p.getY(), pl.isAlive()))
	return slot


# ------------------------------------------------------------------------------------------------------ T1
def kindInfo(kind, i):
	if kind in ("F", "W"):
		return GC.getFeatureInfo(i)
	if kind == "B":
		return GC.getBuildingInfo(i)
	if kind == "U":
		return GC.getUnitInfo(i)
	if kind == "T":
		return GC.getEventTriggerInfo(i)
	if kind == "E":
		return GC.getEventInfo(i)
	if kind == "C":
		return GC.getCivilizationInfo(i)
	if kind == "L":
		return GC.getLeaderHeadInfo(i)
	return None


def t1():
	names = {"W": "fixed natural wonders", "F": "features", "B": "buildings", "T": "event triggers", "E": "events",
		"U": "units", "C": "civilizations", "L": "leaders"}
	for kind in ("W", "F", "B", "T", "E", "U", "C", "L"):
		rs = rows(kind)
		if not rs:
			note("T1", "%s: none in the lists (batch not staged)" % names[kind])
			continue
		miss = []
		raw = []
		for r in rs:
			i = T(r[1])
			if i < 0:
				miss.append(short(r[1]))
				continue
			if kind in ("W", "F", "B", "U", "C", "L"):
				if not isText(kindInfo(kind, i).getDescription()):
					raw.append(short(r[1]))
		check("T1", not miss, "%s: %d of %d in the game%s" % (names[kind], len(rs) - len(miss), len(rs),
			(miss and "; MISSING: " + " ".join(miss)) or ""))
		if kind != "T" and kind != "E":
			check("T1", not raw, "%s: display names%s" % (names[kind], (raw and " are raw TXT_KEYs: " + " ".join(raw)) or " all resolve"))
	# features of the lists that are not among the 46 fixed names, and the other way round
	fixed = {}
	for r in rows("W"):
		fixed[r[1]] = 1
	extra = [short(r[1]) for r in rows("F") if not fixed.has_key(r[1])]
	if extra:
		bad("T1", "features outside the 46 fixed names of ROUND6_GUIDE: %s" % " ".join(extra))
	staged = {}
	for r in rows("F"):
		staged[r[1]] = 1
	notyet = [short(r[1]) for r in rows("W") if not staged.has_key(r[1])]
	if notyet:
		note("T1", "fixed wonders not in the staged lists (yet): %s" % " ".join(notyet))
	nw = 0
	for i in xrange(GC.getNumFeatureInfos()):
		if GC.getFeatureInfo(i).getType().startswith("FEATURE_PLATY_HZ_NW_"):
			nw += 1
	check("T1", nw == len(rows("W")), "FEATURE_PLATY_HZ_NW_* features in the game: %d (fixed list %d)" % (nw, len(rows("W"))))
	# counts against the design
	got = {"F_earth": len([r for r in rows("F") if r[3].get("batch") == "AN"]),
		"F_space": len([r for r in rows("F") if r[3].get("batch") == "AS"]),
		"B_wonder_of_nature": len([r for r in rows("B") if r[3].get("role") == "won"]),
		"B_landmark_line": len([r for r in rows("B") if r[3].get("role") == "line"]),
		"T_AV": len(rows("T", ("AV",))), "T_AW": len(rows("T", ("AW",))), "T_AGE": len(rows("A")),
		"B_spirit": len([r for r in rows("B") if r[3].get("role") == "spirit"]),
		"C": len(rows("C")), "L": len(rows("L")),
		"B_AO_wonder": len([r for r in rows("B", ("AO",)) if r[3].get("cls") == "WW"]),
		"U_worldship": len([r for r in rows("U", ("AX",)) if r[3].get("maxglobal") == "1"])}
	parts = []
	for r in rows("X"):
		parts.append("%s %d/%d" % (r[1], got.get(r[1], 0), num(r[3], "n")))
	note("T1", "counts (lists / design): %s" % ", ".join(parts))


# ------------------------------------------------------------------------------------------------------ T2
QUOTA = {"WORLDSIZE_DUEL": 8, "WORLDSIZE_TINY": 12, "WORLDSIZE_SMALL": 16, "WORLDSIZE_STANDARD": 20, "WORLDSIZE_LARGE": 24}


def spacingErrors(plat, only=None):
	"""pairs of _PLATY_ plots within 2 plots of each other where one of them is a new wonder"""
	pts = []
	for f, xys in plat.items():
		for xy in xys:
			pts.append((f, xy))
	errs = []
	for k in xrange(len(pts)):
		fa, a = pts[k]
		ta = GC.getFeatureInfo(fa).getType()
		for j in xrange(k + 1, len(pts)):
			fb, b = pts[j]
			tb = GC.getFeatureInfo(fb).getType()
			if ta.find("_HZ_NW_") < 0 and tb.find("_HZ_NW_") < 0:
				continue
			if only is not None and not (only.has_key(a) or only.has_key(b)):
				continue
			if fa == fb and dist(a, b) <= 1 and ta.find("GREAT_BARRIER") >= 0:
				continue
			if dist(a, b) <= 2:
				errs.append("%s(%d,%d)-%s(%d,%d)" % (short(ta), a[0], a[1], short(tb), b[0], b[1]))
	return errs


def candidates(i):
	MAP = GC.getMap()
	n = 0
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getBonusType(-1) < 0 and p.canHaveFeature(i):
			n += 1
	return n


def terrainCount(terrains):
	MAP = GC.getMap()
	want_ = [T(t) for t in terrains]
	n = 0
	for k in xrange(MAP.numPlots()):
		if MAP.plotByIndex(k).getTerrainType() in want_:
			n += 1
	return n


def t2():
	MAP = GC.getMap()
	ws = GC.getWorldInfo(MAP.getWorldSize()).getType()
	plat = platyPlots()
	note("T2", "map %s, %s, %dx%d" % (MAP.getMapScriptName(), ws, MAP.getGridWidth(), MAP.getGridHeight()))
	dups = []
	earth, space, missingE, missingS = [], [], [], []
	for kind, ty, era, d in rows("W"):
		i = T(ty)
		if i < 0:
			continue
		xys = plat.get(i, [])
		if len(xys) > 1:
			dups.append("%s x%d" % (short(ty), len(xys)))
		if d.get("space") == "1":
			if xys:
				space.append("%s(%d,%d)" % (short(ty), xys[0][0], xys[0][1]))
			else:
				missingS.append((ty, lst(d, "terr"), i))
		else:
			if xys:
				p = MAP.plot(xys[0][0], xys[0][1])
				earth.append("%s(%d,%d %s)" % (short(ty), xys[0][0], xys[0][1], short(GC.getTerrainInfo(p.getTerrainType()).getType())))
			else:
				missingE.append(ty)
	check("T2", not dups, "one copy of each new wonder%s" % ((dups and ": DUPLICATES " + " ".join(dups)) or ""))
	errs = spacingErrors(plat)
	check("T2", not errs, "no new wonder within 2 plots of another natural wonder%s" % ((errs and ": " + " ".join(errs)) or ""))
	q = QUOTA.get(ws, 28)
	nE = len(earth)
	note("T2", "seeds: map %s, sync %s" % (cfg.get("maprandseed", "?"), cfg.get("syncrandseed", "?")))
	check("T2", nE <= q, "Earth wonders placed %d, quota of %s %d" % (nE, ws, q))
	note("T2", "Earth wonders placed: %s" % (" ".join(earth) or "none"))
	if nE < q:
		parts = []
		room = 0
		for ty in missingE:
			n = candidates(T(ty))
			if n > 0:
				room += 1
			parts.append("%s(%d candidate plots)" % (short(ty), n))
		# HzAtlas v3: the quota counts SUCCESSFUL placements, so fewer than the quota is a failure whenever wonders that
		# were not placed still have room (candidate plots now, with every other wonder already in place)
		check("T2", room == 0, "quota reached whenever room is left: %d of the %d unplaced Earth wonders still have candidate plots - %s" % (
			room, len(missingE), " ".join(parts)))
	# water wonders on water of a zone they list (TESTPLAN 1b): the terrain is listed, and polar / tropical matches the
	# water next to it in the same row
	wrong = []
	for kind, ty, era, d in rows("W"):
		i = T(ty)
		for xy in plat.get(i, []):
			p = MAP.plot(xy[0], xy[1])
			if not p.isWater():
				continue
			ter = GC.getTerrainInfo(p.getTerrainType()).getType()
			if not GC.getFeatureInfo(i).isTerrain(p.getTerrainType()):
				wrong.append("%s(%d,%d) on unlisted %s" % (short(ty), xy[0], xy[1], short(ter)))
			zone = None
			for dx in (-2, -1, 1, 2):
				qq = MAP.plot(xy[0] + dx, xy[1])
				if qq is not None and qq.isWater() and qq.getFeatureType() < 0:
					zone = GC.getTerrainInfo(qq.getTerrainType()).getType()
					break
			if zone is not None and (zone.endswith("_POLAR") != ter.endswith("_POLAR") or zone.endswith("_TROPICAL") != ter.endswith("_TROPICAL")):
				wrong.append("%s(%d,%d) %s in a row of %s" % (short(ty), xy[0], xy[1], short(ter), short(zone)))
	check("T2", not wrong, "every water wonder on water of a zone it lists%s" % ((wrong and ": " + " ".join(wrong)) or ""))
	try:
		import HzAtlas
		check("T2", getattr(HzAtlas, "_defer", 0) == 0 and not HzAtlas._errors, "HzAtlas after map generation: defer switch %s, errors %s" % (
			getattr(HzAtlas, "_defer", "-"), HzAtlas._errors))
		# author-AY: HzAtlas's own copy of canHaveFeature must agree with the engine's on this map before choice 3
		# ("reserves") can be trusted - read-only, [] = good
		if hasattr(HzAtlas, "selfCheck"):
			import time
			t = time.clock()
			res = HzAtlas.selfCheck()
			# (mismatches listed (at most 50), comparisons, mismatches) - must be ([], n > 0, 0)
			if isinstance(res, tuple):
				mism, nCmp, nMis = res
			else:
				mism, nCmp, nMis = res, -1, len(res)
			check("T2", not mism and nMis == 0 and nCmp != 0, "HzAtlas.selfCheck() on this map: %d comparisons, %d mismatches %s (%.2f s)" % (
				nCmp, nMis, mism[:8], time.clock() - t))
	except:
		note("T2", "HzAtlas not importable - no quota patch installed?")
	if isSol():
		note("T2", "space wonders placed %d of %d: %s" % (len(space), len(space) + len(missingS), " ".join(space) or "none"))
		for ty, terrs, i in missingS:
			bad("T2", "space wonder %s NOT placed: %d plots of %s on the map, %d candidate plots now" % (
				short(ty), terrainCount(terrs), ",".join([short(t) for t in terrs]), candidates(i)))
		if not missingS and space:
			ok("T2", "all %d space wonders placed on C2C_Sol" % len(space))
	else:
		check("T2", not space, "no space wonder on a map without space (%s)" % (" ".join(space) or "none"))
	old = []
	for f, xys in plat.items():
		ty = GC.getFeatureInfo(f).getType()
		if ty.find("_HZ_NW_") < 0:
			for xy in xys:
				p = MAP.plot(xy[0], xy[1])
				old.append("%s(%d,%d %s)" % (short(ty), xy[0], xy[1], short(GC.getTerrainInfo(p.getTerrainType()).getType())))
	note("T2", "old natural wonders on this map (%d): %s" % (len(old), " ".join(old) or "none"))


# ------------------------------------------------------------------------------------------------------ T3
LAND_ALT = ("TERRAIN_GRASSLAND", "TERRAIN_DESERT", "TERRAIN_TUNDRA", "TERRAIN_PLAINS", "TERRAIN_SNOW")
WATER_ALT = ("TERRAIN_OCEAN", "TERRAIN_COAST", "TERRAIN_SEA", "TERRAIN_LAKE")


def featureRows():
	"""F rows (staged data); a W row stands in when its feature exists in the game but not in the lists"""
	out = []
	have = {}
	for r in rows("F"):
		out.append(r)
		have[r[1]] = 1
	for r in rows("W"):
		if not have.has_key(r[1]) and T(r[1]) >= 0:
			out.append(r)
	return out


def prepPlot(p, water, terrain):
	p.setFeatureType(-1, 0)
	p.setBonusType(-1)
	p.setImprovementType(-1)
	if water and not p.isWater():
		p.setPlotType(PlotTypes.PLOT_OCEAN, True, True)
	elif not water and (p.isWater() or p.isHills() or p.isPeak()):
		p.setPlotType(PlotTypes.PLOT_LAND, True, True)
	p.setTerrainType(T(terrain), True, True)


def restorePlot(p):
	p.setFeatureType(-1, 0)
	if p.isWater() or p.isHills():
		p.setPlotType(PlotTypes.PLOT_LAND, True, True)
	p.setTerrainType(T("TERRAIN_GRASSLAND"), True, True)


def testPlot():
	if ST.has_key("tp"):
		return GC.getMap().plot(ST["tp"][0], ST["tp"][1])
	cap = GC.getPlayer(ST["p0"]).getCity(ST["cap"])
	MAP = GC.getMap()
	for dx, dy in ((2, 0), (0, 2), (-2, 0), (0, -2), (2, 1), (1, 2), (-2, -1), (-1, -2), (2, 2), (-2, 2), (2, -2), (-2, -2)):
		p = MAP.plot(cap.getX() + dx, cap.getY() + dy)
		if p is None or p.isCity() or p.isWater() or p.isRiver() or p.getOwner() != ST["p0"]:
			continue
		ST["tp"] = (p.getX(), p.getY())
		note("setup", "feature test plot (%d,%d), 2 plots from the capital" % (p.getX(), p.getY()))
		return p
	return None


def inlandPlot():
	"""a plot of the capital's radius with no water next to it (for bNoCoast wonders; run A 2026-11-13: the test
	plot two plots from a coastal capital is coastal)"""
	if ST.has_key("tpin"):
		return GC.getMap().plot(ST["tpin"][0], ST["tpin"][1])
	cap = GC.getPlayer(ST["p0"]).getCity(ST["cap"])
	MAP = GC.getMap()
	for dx in xrange(-2, 3):
		for dy in xrange(-2, 3):
			# inside the capital's working radius (fat cross: not the 2/2 corners) - run A2 picked a plot outside it
			if max(abs(dx), abs(dy)) < 1 or (abs(dx) == 2 and abs(dy) == 2):
				continue
			p = MAP.plot(cap.getX() + dx, cap.getY() + dy)
			if p is None or p.isCity() or p.isWater() or p.isRiver() or p.getOwner() != ST["p0"]:
				continue
			wet = False
			for ex in (-1, 0, 1):
				for ey in (-1, 0, 1):
					q = MAP.plot(p.getX() + ex, p.getY() + ey)
					if q is not None and q.isWater():
						wet = True
			if not wet:
				ST["tpin"] = (p.getX(), p.getY())
				note("setup", "inland test plot (%d,%d) for bNoCoast wonders" % (p.getX(), p.getY()))
				return p
	# run A3: no plot of the capital's radius is free of water neighbours - take one anywhere (canHaveFeature and the
	# yields do not depend on the owner; the "workable" check is then skipped and said so)
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.isCity() or p.isWater() or p.isRiver() or p.isPeak() or p.getFeatureType() >= 0 or p.getImprovementType() >= 0:
			continue
		wet = False
		for ex in (-1, 0, 1):
			for ey in (-1, 0, 1):
				q = MAP.plot(p.getX() + ex, p.getY() + ey)
				if q is not None and q.isWater():
					wet = True
		if not wet:
			ST["tpin"] = (p.getX(), p.getY())
			ST["tpinFar"] = 1
			note("setup", "inland test plot (%d,%d) for bNoCoast wonders - OUTSIDE the capital's radius (no inland plot there)" % (p.getX(), p.getY()))
			return p
	return None


def featureOnce(r, phase):
	kind, ty, era, d = r
	i = T(ty)
	info = GC.getFeatureInfo(i)
	p = testPlot()
	if d.get("nocoast") == "1" and inlandPlot() is not None:
		p = inlandPlot()
	if p is None:
		bad("T3", "%s: no test plot near the capital" % short(ty))
		return
	cap = GC.getPlayer(ST["p0"]).getCity(ST["cap"])
	terrs = lst(d, "terr")
	water = d.get("water") == "1"
	peak = d.get("peak") == "1"
	if not terrs:
		bad("T3", "%s: no terrain listed" % short(ty))
		return
	# written (and flushed) before the feature first touches a plot: if a bad model kills the game, this names it
	note("T3", "placing %s on the test plot (%s, model %s)" % (short(ty), phase, d.get("model", "?")))
	# every listed terrain must accept the feature
	refused = []
	for t in terrs:
		if T(t) < 0:
			refused.append(short(t) + "(unknown terrain)")
			continue
		prepPlot(p, water, t)
		if not p.canHaveFeature(i):
			refused.append(short(t))
	check("T3", not refused, "%s: canHaveFeature on every listed terrain%s" % (short(ty), (refused and " - REFUSED on " + ",".join(refused)) or ""))
	prepPlot(p, water, terrs[0])
	base = ylds(p)
	p.setFeatureType(i, 0)
	got = ylds(p)
	fy = [info.getYieldChange(k) for k in (0, 1, 2)]
	ly = [int(x) for x in (lst(d, "y") or ["0", "0", "0"])]
	if kind == "F" and fy != ly:
		bad("T3", "%s: game yields %s differ from the XML %s" % (short(ty), fy, ly))
	delta = [got[k] - base[k] for k in (0, 1, 2)]
	if peak and phase == "before":
		check("T3", got == [0, 0, 0] and p.isImpassable(), "%s (counts as peak) without Mountaineering: plot yield %s (want 0/0/0), impassable %s" % (short(ty), got, p.isImpassable()))
		check("T3", not cap.canWork(p), "%s without Mountaineering: not workable (canWork %s)" % (short(ty), cap.canWork(p)))
	else:
		check("T3", delta == fy, "%s%s on %s: yield %s -> %s, change %s, feature gives %s" % (short(ty),
			(peak and " with Mountaineering") or "", short(terrs[0]), base, got, delta, fy))
		team = GC.getTeam(GC.getPlayer(ST["p0"]).getTeam())
		farInland = ST.get("tpinFar") and ST.get("tpin") == (p.getX(), p.getY())
		if farInland:
			note("T3", "%s: tested on an inland plot outside the capital's radius - workability not tested" % short(ty))
		elif p.isWater() and not team.isWaterWork():
			note("T3", "%s: water plot not workable yet - the team has no water-work tech (tested again after all techs)" % short(ty))
		elif got[0] + got[1] + got[2] > 0:
			check("T3", cap.canWork(p), "%s: workable by the capital (canWork %s)" % (short(ty), cap.canWork(p)))
		else:
			note("T3", "%s: plot yields nothing - not workable by design" % short(ty))
		if not peak:
			check("T3", not p.isImpassable(), "%s: passable (isImpassable %s)" % (short(ty), p.isImpassable()))
	if phase == "before":
		alt = None
		pool = (water and WATER_ALT) or LAND_ALT
		for t in pool:
			if t not in terrs and T(t) >= 0:
				alt = t
				break
		if alt is not None:
			prepPlot(p, water, alt)
			check("T3", not p.canHaveFeature(i), "%s: refused on unlisted %s" % (short(ty), short(alt)))
	restorePlot(p)


def t3features(phase):
	for r in featureRows():
		if phase == "after" and r[3].get("peak") != "1" and r[3].get("water") != "1":
			continue
		run("T3", featureOnce, r, phase)


def wonderCityFor(ty):
	"""(city, plot) where the feature can be put into the city's radius: Earth capital or a city on the body"""
	w = rowOf("W", ty)
	f = rowOf("F", ty)
	d = (f and f[3]) or (w and w[3]) or {}
	space = (w and w[3].get("space") == "1") or d.get("space") == "1"
	terrs = lst(d, "terr") or (w and lst(w[3], "terr")) or []
	pl = GC.getPlayer(ST["p0"])
	if not space:
		return pl.getCity(ST["cap"]), testPlot(), terrs, d.get("water") == "1"
	if not isSol():
		return None, None, terrs, False
	body = (w and w[3].get("body")) or terrs[0]
	bc = bodyCity(body, terrs)
	if bc is None:
		return None, None, terrs, False
	c = pl.getCity(bc[0])
	return c, neighbourPlot(bc[1], bc[2], terrs), terrs, False


def prepBuilding(city, d):
	prep = give(city, lst(d, "incity") + lst(d, "orb")[:1] + lst(d, "amount"))
	for bn in lst(d, "bonus"):
		j = T(bn)
		if j >= 0 and not city.hasBonus(j):
			try:
				city.changeFreeBonus(j, 1)
				prep.append(short(bn))
			except:
				pass
	return prep


def buildingNear(r, fty):
	kind, ty, era, d = r
	i = T(ty)
	fi = T(fty)
	if i < 0 or fi < 0:
		bad("T3", "%s / %s: not in the game" % (short(ty), short(fty)))
		return
	city, p, terrs, water = wonderCityFor(fty)
	if city is None or p is None:
		note("T3", "%s: no city / plot for %s on this map - skipped" % (short(ty), short(fty)))
		return
	prep = prepBuilding(city, d)
	ok_t =(terrs and terrs[0]) or "TERRAIN_GRASSLAND"
	if p.isWater() != water or p.getTerrainType() != T(ok_t):
		prepPlot(p, water, ok_t)
	p.setFeatureType(fi, 0)
	if p.getOwner() != city.getOwner():
		p.setOwner(city.getOwner())
	# player 0 knows every tech at this point: a building with an ObsoleteTech (Scenic Railway: Skyroads) is tested
	# with that one tech taken away for the moment (run A 2026-11-13 reported it as "not buildable")
	team = GC.getTeam(GC.getPlayer(ST["p0"]).getTeam())
	obs = -1
	if d.get("obs"):
		obs = T(d["obs"])
	tookObs = obs >= 0 and team.isHasTech(obs)
	if tookObs:
		team.setHasTech(obs, False, ST["p0"], False, False)
	near = city.canConstruct(i, True, False, False)
	p.setFeatureType(-1, 0)
	away = GC.getPlayer(ST["p0"]).getCity(ST["second"])
	prepBuilding(away, d)
	far = away.canConstruct(i, True, False, False)
	if tookObs:
		team.setHasTech(obs, True, ST["p0"], False, False)
		ty = ty + " (obsolete tech %s taken away for the test)" % short(d["obs"])
	if near and not far:
		ok("T3", "%s with %s in %s's radius: buildable; in %s (no wonder near): not" % (short(ty), short(fty), city.getName(), away.getName()))
	else:
		vis = city.canConstruct(i, False, True, False)
		bad("T3", "%s with %s near %s: canConstruct %s (listed %s); in %s without it: %s (prepared: %s)" % (
			short(ty), short(fty), city.getName(), near, vis, away.getName(), far, ",".join(prep) or "-"))
	if city.getID() == ST["cap"]:
		restorePlot(p)


def t3buildings():
	for r in rows("B"):
		role = r[3].get("role")
		feats = lst(r[3], "feat")
		if role == "won" and feats:
			run("T3", buildingNear, r, feats[0])
		elif role == "line" and feats:
			old = [f for f in feats if f.find("_HZ_NW_") < 0]
			new = [f for f in feats if f.find("_HZ_NW_") >= 0]
			if old:
				run("T3", buildingNear, r, old[0])
			if new:
				run("T3", buildingNear, r, new[0])
			if not old and not new:
				bad("T3", "%s: landmark line without features" % short(r[1]))


# ------------------------------------------------------------------------------- T3 models (load proof)
# Proven 2026-11-13 (bench\out\s3dA..C2): even in a locked session the engine loads a feature's model and textures
# when the feature is put on a plot, and resmgr.log names every file it cannot load; a truncated .nif kills the game
# without a log line.  So: every wonder goes on its own plot and STAYS there (the camera visits each), a line
# "R6 T3 placing <NAME> ..." is written (and flushed) before each placement - if the game dies, the last such line
# names the culprit - and resmgr.log is scanned afterwards for any line naming our art.
def logsDir():
	try:
		import SystemPaths
		return os.path.join(SystemPaths.userDir, "Logs")
	except:
		fail("SystemPaths")
		return None


def modelPlots(n):
	MAP = GC.getMap()
	cities = []
	for iP in xrange(GC.getMAX_PLAYERS()):
		for c in GC.getPlayer(iP).cities():
			cities.append((c.getX(), c.getY()))
	out = []
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.isCity() or p.getOwner() != -1 or p.getBonusType(-1) >= 0:
			continue
		f = p.getFeatureType()
		if f >= 0 and GC.getFeatureInfo(f).getType().find("_PLATY_") >= 0:
			continue
		xy = (p.getX(), p.getY())
		near = False
		for c in cities + ST["taken"]:
			if dist(c, xy) < 4:
				near = True
				break
		for o in out:
			if dist(o, xy) < 2:
				near = True
				break
		if near:
			continue
		out.append(xy)
		if len(out) >= n:
			break
	return out


def t3models():
	frs = featureRows()
	spots = modelPlots(len(frs))
	if len(spots) < len(frs):
		bad("T3", "models: only %d free plots for %d wonders" % (len(spots), len(frs)))
	MAP = GC.getMap()
	ST["modelplots"] = []
	nNew = 0
	for k in xrange(min(len(frs), len(spots))):
		kind, ty, era, d = frs[k]
		i = T(ty)
		x, y = spots[k]
		terrs = lst(d, "terr") or ["TERRAIN_GRASSLAND"]
		if d.get("newmodel") == "1":
			nNew += 1
		note("T3", "placing %s at (%d,%d) on %s, art %s, model %s [%s, %s]" % (short(ty), x, y, short(terrs[0]), d.get("art", "?"),
			d.get("model", "?"), (d.get("newmodel") == "1" and "NEW model") or "existing model", d.get("modelstate", "?")))
		p = MAP.plot(x, y)
		prepPlot(p, d.get("water") == "1", terrs[0])
		p.setFeatureType(i, 0)
		ST["modelplots"].append((ty, x, y))
	ST["modelsnew"] = nNew
	note("T3", "models: %d wonders placed and left on their plots (%d with a NEW model); the camera visits each" % (len(ST["modelplots"]), nNew))
	revealAll()
	for ty, x, y in ST["modelplots"]:
		do(lookNow, x, y, 0.4)
		wait(0.5)
	wait(3)
	do(t3modelScan)


def t3modelScan():
	d = logsDir()
	lines = []
	if d is not None:
		for nm in ("resmgr.log", "PythonErr.log"):
			p = os.path.join(d, nm)
			if not os.path.isfile(p):
				continue
			for line in open(p).read().split("\n"):
				low = line.lower()
				if low.find("terrain/horizons") >= 0 or low.find("terrain\\horizons") >= 0 or low.find("hz_nw_") >= 0 or (nm == "resmgr.log" and low.find("horizons") >= 0):
					lines.append("%s: %s" % (nm, line.strip()))
	gone = [short(ty) for ty, x, y in ST.get("modelplots", []) if GC.getMap().plot(x, y).getFeatureType() != T(ty)]
	if gone:
		note("T3", "models: no longer on their plots: %s" % " ".join(gone))
	for l in lines:
		bad("T3", "models: load failure line - %s" % l)
	if not lines:
		ok("T3", "models: %d placed (%d NEW models), 0 named load failures in resmgr.log / PythonErr.log (%s)" % (
			len(ST.get("modelplots", [])), ST.get("modelsnew", 0), d))


# ------------------------------------------------------------------------------------------------------ T4
KEYS =("pop", "happy", "health", "food", "prod", "com", "gold", "res", "cul", "culture", "nb")


def snap(c, iPlayer):
	return {"pop": c.getPopulation(), "happy": c.happyLevel() - c.unhappyLevel(0), "health": c.goodHealth() - c.badHealth(False),
		"food": c.getYieldRate(0), "prod": c.getYieldRate(1), "com": c.getYieldRate(2), "gold": c.getCommerceRate(0),
		"res": c.getCommerceRate(1), "cul": c.getCommerceRate(2), "culture": c.getCulture(iPlayer), "nb": c.getNumBuildings()}


def diff(a, b):
	out = []
	for k in KEYS:
		if a[k] != b[k]:
			out.append("%s %+d" % (k, b[k] - a[k]))
	return ", ".join(out) or "no visible change"


def firedEvents(pl, evs, before):
	return [e for e in evs if not before[e] and pl.getEventOccured(e) is not None]


def fire(pl, i, evs, city, p):
	before = {}
	for e in evs:
		before[e] = pl.getEventOccured(e) is not None
	try:
		pl.trigger(i)
	except:
		fail("trigger %s" % GC.getEventTriggerInfo(i).getType())
	got = firedEvents(pl, evs, before)
	how = "trigger"
	if not got and city is not None:
		how = "initTriggeredData"
		x, y = -1, -1
		if p is not None:
			x, y = p.getX(), p.getY()
		try:
			pl.initTriggeredData(i, True, city.getID(), x, y, -1, -1, -1, -1, -1, -1)
		except:
			fail("initTriggeredData %s" % GC.getEventTriggerInfo(i).getType())
		got = firedEvents(pl, evs, before)
	return got, how


def story(r):
	kind, ty, era, d = r
	i = T(ty)
	if i < 0:
		bad("T4", "%s: not in the game" % short(ty))
		return
	feats = lst(d, "feat")
	if len(feats) != 1:
		bad("T4", "%s: FeaturesRequired has %d features (one wonder per story expected)" % (short(ty), len(feats)))
		if not feats:
			return
	fty = feats[0]
	fi = T(fty)
	city, p, terrs, water = wonderCityFor(fty)
	if city is None or p is None:
		note("T4", "%s: no city / plot for %s on this map - skipped" % (short(ty), short(fty)))
		return
	evs = [T(e) for e in lst(d, "events") if T(e) >= 0]
	if d.get("ownplot") != "1" or num(d, "plots") < 1:
		bad("T4", "%s: not a plot-picking trigger (bOwnPlot %s, iNumPlotsRequired %s)" % (short(ty), d.get("ownplot", "0"), d.get("plots", "0")))
	if d.get("city") == "1":
		bad("T4", "%s: bPickCity set (the guide says leave it out for wonder stories)" % short(ty))
	t0 = (terrs and terrs[0]) or "TERRAIN_GRASSLAND"
	prepPlot(p, water, t0)
	p.setFeatureType(fi, 0)
	if p.getOwner() != city.getOwner():
		p.setOwner(city.getOwner())
	# the negative case first: a civilization that has the techs but no plot with the wonder
	neg = ST.get("pneg")
	if neg is not None:
		pn = GC.getPlayer(neg)
		grant(pn, neg, lst(d, "andt") + lst(d, "ort")[:1])
		before = {}
		for e in evs:
			before[e] = pn.getEventOccured(e) is not None
		try:
			pn.trigger(i)
		except:
			fail("negative trigger %s" % ty)
		got = firedEvents(pn, evs, before)
		check("T4", not got, "%s: not for a civilization without the wonder (fired: %s)" % (short(ty), [short(GC.getEventInfo(e).getType()) for e in got] or "nothing"))
	pl = GC.getPlayer(ST["p0"])
	s0 = snap(city, ST["p0"])
	y0 = ylds(p)
	g0 = pl.getGold()
	got, how = fire(pl, i, evs, city, p)
	s1 = snap(city, ST["p0"])
	y1 = ylds(p)
	names = [short(GC.getEventInfo(e).getType()) for e in got]
	if check("T4", len(got) == 1, "%s: fired for the owner of %s (%s) -> chosen %s; gold %+d; wonder plot yield %s -> %s; %s: %s" % (
			short(ty), short(fty), how, names or "NOTHING", pl.getGold() - g0, y0, y1, city.getName(), diff(s0, s1))):
		if p.getFeatureType() != fi:
			bad("T4", "%s: the wonder is gone from its plot after the event" % short(ty))
	p.setFeatureType(-1, 0)
	if city.getID() == ST["cap"]:
		restorePlot(p)


def t4():
	old, new = [], []
	for r in rows("T", ("AV", "AW")):
		if r[3].get("city") == "1" and lst(r[3], "bld"):
			new.append(r)
		else:
			old.append(r)
	for r in old:
		run("T4", story, r)
	if new:
		run("T4", t4v2setup, new)


# ---- T4, second shape (coordinator 2026-11-13): each story is a CITY trigger - bPickCity + BuildingsRequired = the
# wonder's own WONDER_OF_NATURE building (iNumBuildings 1) + the feature as plot condition, iWeight -1, PythonCanDo
# hzAtlasStoryTurn (a pacer: one slot in 12 turns).  So the engine's own per-turn pass must fire it, within 12 turns,
# for a civilization whose city has the building and the wonder in its radius - and never for one that owns the
# wonder plot without the building, nor for one with the techs only.  The trigger's techs decide WHO can test it:
# a story with ObsoleteTechs needs a civilization that is inside its tech window, so one test civilization is made per
# era level that the stories need (techs = every tech up to that era), each with a city per story group.
def _eraOf(t):
	i = T(t)
	if i < 0:
		return -1
	return GC.getTechInfo(i).getEra()


def _storyEra(d):
	"""lowest era E at which every prerequisite is known and no obsolete tech is (techs granted = all of era <= E);
	-1 if there is none"""
	need = [_eraOf(t) for t in lst(d, "andt")]
	ors = [_eraOf(t) for t in lst(d, "ort")]
	E = max(need + [min(ors or [0]), 0])
	for t in lst(d, "obs"):
		if _eraOf(t) <= E:
			return -1
	return E


def _radiusPlots(city, n, used):
	MAP = GC.getMap()
	out = []
	for r_ in (1, 2, 3):
		for dx in xrange(-r_, r_ + 1):
			for dy in xrange(-r_, r_ + 1):
				if max(abs(dx), abs(dy)) != r_ or (abs(dx) == 3 and abs(dy) >= 2) or (abs(dy) == 3 and abs(dx) >= 2):
					continue
				q = MAP.plot(city.getX() + dx, city.getY() + dy)
				if q is None or q.isCity() or used.has_key((q.getX(), q.getY())):
					continue
				out.append(q)
				if len(out) >= n:
					return out
	return out


def t4v2setup(stories):
	groups = {}
	for r in stories:
		E = _storyEra(r[3])
		if E < 0:
			bad("T4", "%s: no tech level satisfies its prerequisites without an obsolete tech (andt %s, ort %s, obs %s)" % (
				short(r[1]), lst(r[3], "andt"), lst(r[3], "ort"), lst(r[3], "obs")))
			continue
		groups.setdefault(E, []).append(r)
	ST["t4v2"] = []
	used = {}
	common = None
	for E, rs in groups.items():
		if common is None or len(rs) > len(groups[common]):
			common = E
	for E, rs in sorted(groups.items()):
		c, l = someCivLeader()
		px = newPlayer(c, l, "T4", 8)
		if px is None:
			for r in rs:
				bad("T4", "%s: no test civilization for era %d" % (short(r[1]), E))
			continue
		plx = GC.getPlayer(px)
		note("T4", "era %d (%s): test civilization %d with every tech up to that era (%d techs) for %d stories" % (
			E, GC.getEraInfo(E).getType(), px, grantUpTo(plx, px, E), len(rs)))
		cityX = plx.getCapitalCity()
		cityX.setCulture(px, 200000, True)
		spots = _radiusPlots(cityX, len(rs), used)
		for k in xrange(len(rs)):
			r = rs[k]
			fty = lst(r[3], "feat")[0]
			b = lst(r[3], "bld")[0]
			if k >= len(spots):
				bad("T4", "%s: no room in the test city's radius" % short(r[1]))
				continue
			q = spots[k]
			used[(q.getX(), q.getY())] = 1
			q.setFeatureType(T(fty), 0)
			if q.getOwner() != px:
				q.setOwner(px)
			cityX.changeHasBuilding(T(b), True)
			ST["t4v2"].append({"ty": r[1], "d": r[3], "x": px, "rank": k, "act": cityX.isActiveBuilding(T(b)),
				"evs": [T(e) for e in lst(r[3], "events") if T(e) >= 0]})
		# free great specialists granted by the chosen events (revision 2): the city's total before
		ST.setdefault("t4fs", {})[px] = (cityX.getID(), cityX.totalFreeSpecialists())
		fsNow = {}
		for si in xrange(GC.getNumSpecialistInfos()):
			if cityX.getFreeSpecialistCount(si):
				fsNow[si] = cityX.getFreeSpecialistCount(si)
		ST.setdefault("t4fsPrev", {})[px] = fsNow
		ST.setdefault("t4fsStart", {})[px] = fsNow
		if E == common:
			# negatives for the biggest group: Y owns the wonder plots but has no building, Z has the techs only
			c, l = someCivLeader()
			py = newPlayer(c, l, "T4", 8)
			c, l = someCivLeader()
			pz = newPlayer(c, l, "T4", 8)
			if py is not None:
				ply = GC.getPlayer(py)
				grantUpTo(ply, py, E)
				cy = ply.getCapitalCity()
				cy.setCulture(py, 200000, True)
				for k, q in enumerate(_radiusPlots(cy, len(rs), used)):
					used[(q.getX(), q.getY())] = 1
					q.setFeatureType(T(lst(rs[k][3], "feat")[0]), 0)
					if q.getOwner() != py:
						q.setOwner(py)
			if pz is not None:
				grantUpTo(GC.getPlayer(pz), pz, E)
			ST["t4neg"] = (py, pz, [r[1] for r in rs])
	inactive = [short(s["ty"]) for s in ST["t4v2"] if not s["act"]]
	if inactive:
		note("T4", "WONDER_OF_NATURE buildings NOT active in the test cities (map category?): %s" % " ".join(inactive))
	ST["t4turn0"] = None
	ST["pending"]["T4"] = 1


def t4v2turn(iTurn):
	if ST.get("t4turn0") is None:
		ST["t4turn0"] = iTurn
	firedNow = {}
	for s in ST["t4v2"]:
		if s.get("fired") is None:
			pl = GC.getPlayer(s["x"])
			got = [e for e in s["evs"] if pl.getEventOccured(e) is not None]
			if got:
				s["fired"] = (iTurn, short(GC.getEventInfo(got[0]).getType()))
				firedNow.setdefault(s["x"], []).append(s["fired"][1])
	# run A3: free specialists per type and turn, so a rise can be put down to a story (fired this turn) or to
	# something else (a great person joining the city, which the AI does)
	t4fsLog = ST.setdefault("t4fsLog", {})
	for px, (cid, fs0) in ST.get("t4fs", {}).items():
		c = GC.getPlayer(px).getCity(cid)
		if c is None:
			continue
		now = {}
		for si in xrange(GC.getNumSpecialistInfos()):
			n = c.getFreeSpecialistCount(si)
			if n:
				now[si] = n
		prev = ST.setdefault("t4fsPrev", {}).get(px)
		ST["t4fsPrev"][px] = now
		if prev is None:
			ST.setdefault("t4fsStart", {})[px] = now
			continue
		for si in now.keys() + prev.keys():
			d = now.get(si, 0) - prev.get(si, 0)
			if d and not t4fsLog.has_key((px, iTurn, si)):
				t4fsLog[(px, iTurn, si)] = d
				note("T4", "civ %d turn %d: free %s %+d (%s)" % (px, iTurn, short(GC.getSpecialistInfo(si).getType()), d,
					(firedNow.get(px) and "story fired this turn: " + " ".join(firedNow[px])) or "no story fired this turn"))
	if iTurn - ST["t4turn0"] < int(cfg.get("scn_t4turns", "13")):
		return
	pace = _paceTable()
	expect = {}
	for s in ST["t4v2"]:
		f = s.get("fired")
		p = pace.get(T(s["ty"]))
		inSlot = f is None or p is None or p[0] != "cycle" or f[0] % p[1] == p[2]
		check("T4", f is not None and inSlot, "%s: fired by the engine's own pass for the civilization whose city has the building%s (pacer %s)" % (
			short(s["ty"]), (f and " - turn %d (turn mod 12 = %d), chose %s" % (f[0], f[0] % 12, f[1])) or " - NOT within %s turns" % cfg.get("scn_t4turns", "13"), p))
		if f is not None:
			er = rowOf("E", "EVENT_HZ_" + f[1])
			for fs in (er and lst(er[3], "freespec")) or []:
				expect[s["x"]] = expect.get(s["x"], 0) + int(fs.split(":")[1])
				si = T(fs.split(":")[0])
				ST.setdefault("t4fsExpT", {})
				ST["t4fsExpT"][(s["x"], si, f[0])] = ST["t4fsExpT"].get((s["x"], si, f[0]), 0) + int(fs.split(":")[1])
	expT = ST.get("t4fsExpT", {})
	log = ST.get("t4fsLog", {})
	for px, (cid, fs0) in ST.get("t4fs", {}).items():
		c = GC.getPlayer(px).getCity(cid)
		if c is None:
			continue
		got = c.totalFreeSpecialists() - fs0
		# per story: its type must have risen by at least the grant on the turn it fired (or the turn after, when
		# the event resolves at the end of the turn)
		allIn = True
		for (qx, si, ft), n in expT.items():
			if qx != px:
				continue
			rise = log.get((px, ft, si), 0) + log.get((px, ft + 1, si), 0)
			if rise < n:
				allIn = False
				bad("T4", "civ %d: story granted %d free %s on turn %d, the city's count rose by %d" % (px, n, short(GC.getSpecialistInfo(si).getType()), ft, rise))
		other = got - expect.get(px, 0)
		if allIn:
			ok("T4", "free specialists from the chosen story events in test civilization %d's city: %d granted, all arrived%s" % (
				px, expect.get(px, 0), (other and " (%+d more from other causes, see the per-turn notes - e.g. great people joining)" % other) or ""))
	neg = ST.get("t4neg")
	if neg is not None:
		py, pz, tys = neg
		for who, tag in ((py, "owns the wonder plot but has no building"), (pz, "has the techs only")):
			if who is None:
				continue
			pl = GC.getPlayer(who)
			got = []
			for ty in tys:
				r = rowOf("T", ty)
				for e in lst(r[3], "events"):
					if T(e) >= 0 and pl.getEventOccured(T(e)) is not None:
						got.append(short(ty))
						break
			check("T4", not got, "no story for a civilization that %s (player %d; fired: %s)" % (tag, who, got or "none"))
	ST["pending"].pop("T4", None)


# ------------------------------------------------------------------------------------------------------ T5
def spirits(row):
	return [T(s) for s in lst(row[3], "spirits") if T(s) >= 0]


def capitalOf(iP):
	pl = GC.getPlayer(iP)
	c = pl.getCapitalCity()
	if c is None or c.getID() < 0:
		return None
	return c


def countSpirits(iP, row):
	c = capitalOf(iP)
	if c is None:
		return -1
	n = 0
	for b in spirits(row):
		if c.hasBuilding(b):
			n += 1
	return n


def allSpiritsHeld(iP):
	c = capitalOf(iP)
	out = []
	if c is None:
		return out
	for r in ST["ages"]:
		for b in spirits(r):
			if c.hasBuilding(b):
				out.append(short(GC.getBuildingInfo(b).getType()))
	return out


def t5setup():
	ages = rows("A")
	ages.sort(lambda a, b: cmp(a[2], b[2]))
	ST["ages"] = ages
	if not ages:
		note("T5", "no Spirit of the Age triggers in the lists - skipped")
		return
	for k in xrange(len(ages)):
		ty, d = ages[k][1], ages[k][3]
		gate = d.get("gate", "")
		check("T5", gate != "" and T(gate) >= 0, "%s: one gateway tech %s" % (short(ty), gate or lst(d, "ort")))
		sp = spirits(ages[k])
		check("T5", len(sp) == 3, "%s: three spirits (%s)" % (short(ty), " ".join([short(GC.getBuildingInfo(b).getType()) for b in sp])))
		nxt = ""
		if k + 1 < len(ages):
			nxt = ages[k + 1][3].get("gate", "")
		check("T5", lst(d, "next") == ((nxt and [nxt]) or []), "%s: ObsoleteTechs %s = next gateway %s" % (short(ty), lst(d, "next") or "-", nxt or "-"))
		obs = ""
		if k + 2 < len(ages):
			obs = ages[k + 2][3].get("gate", "")
		for b in sp:
			o = GC.getBuildingInfo(b).getObsoleteTech()
			oname = "-"
			if o >= 0:
				oname = GC.getTechInfo(o).getType()
			check("T5", (obs and o == T(obs)) or (not obs and o < 0), "%s obsolete with %s (want %s)" % (
				short(GC.getBuildingInfo(b).getType()), oname, obs or "never"))
	c, l = someCivLeader()
	ST["pwalk"] = newPlayer(c, l, "T5")
	c, l = someCivLeader()
	ST["pskip"] = newPlayer(c, l, "T5")
	if ST["pskip"] is not None and len(ages) >= 3:
		pl = GC.getPlayer(ST["pskip"])
		grant(pl, ST["pskip"], [ages[1][3].get("gate"), ages[2][3].get("gate")])
		note("T5", "skip test: player %d got %s and %s in the same turn" % (ST["pskip"], short(ages[1][3].get("gate")), short(ages[2][3].get("gate"))))
	ST["t5k"] = 0
	ST["pending"]["T5"] = 1


def t5turn(iTurn):
	ages = ST["ages"]
	k = ST["t5k"]
	pw = ST.get("pwalk")
	if ST.get("t5first") is None:
		ST["t5first"] = iTurn
	elif ST.get("t5p0") is None:
		# player 0 knows every tech but the capstone: only the last era's spirit can fire (all earlier are blocked)
		ST["t5p0"] = 1
		held = allSpiritsHeld(ST["p0"])
		last = ages[-1]
		check("T5", countSpirits(ST["p0"], last) == 1 and len(held) == 1, "player 0 with every tech holds only the last era's spirit: %s" % (held or "none"))
		ps = ST.get("pskip")
		if ps is not None and len(ages) >= 3:
			a, b = countSpirits(ps, ages[1]), countSpirits(ps, ages[2])
			check("T5", a == 0 and b == 1, "skip test: %s spirits %d (want 0, its next gateway was known), %s spirits %d (want 1)" % (
				short(ages[1][1]), a, short(ages[2][1]), b))
	if pw is None:
		ST["pending"].pop("T5", None)
		return
	pl = GC.getPlayer(pw)
	if not pl.isAlive():
		bad("T5", "the walking test civilization (player %d) is dead" % pw)
		ST["pending"].pop("T5", None)
		return
	if k > 0:
		row = ages[k - 1]
		n = countSpirits(pw, row)
		check("T5", n == 1, "%s: the capital holds %d of the era's spirits (want 1): %s" % (short(row[1]), n, allSpiritsHeld(pw)))
		if k - 3 >= 0:
			old = ages[k - 3]
			c = capitalOf(pw)
			act = [short(GC.getBuildingInfo(b).getType()) + (c.isActiveBuilding(b) and " active" or " inactive") for b in spirits(old) if c.hasBuilding(b)]
			# review B: an obsolete spirit is REMOVED (event-only building), not merely deactivated
			check("T5", not act, "%s spirit removed once the gateway two eras later is known (still held: %s)" % (short(old[1]), act or "none"))
	if k < len(ages):
		gate = ages[k][3].get("gate")
		grant(pl, pw, [gate])
		note("T5", "turn %d: player %d enters era %d with %s" % (iTurn, pw, ages[k][2], short(gate)))
		ST["t5k"] = k + 1
	else:
		ST["pending"].pop("T5", None)


# ------------------------------------------------------------------------------------------------------ T6
class _Data:
	pass


def nwState():
	"""(count of new wonders on the map, {xy: 1}, duplicates, on improved / resource / route / city plots)"""
	MAP = GC.getMap()
	plat = platyPlots()
	placed = {}
	dups, onImp = [], []
	n = 0
	for i, xys in plat.items():
		if GC.getFeatureInfo(i).getType().startswith("FEATURE_PLATY_HZ_NW_"):
			if len(xys) > 1:
				dups.append(short(GC.getFeatureInfo(i).getType()))
			for xy in xys:
				placed[xy] = 1
				n += 1
				p = MAP.plot(xy[0], xy[1])
				if p.getImprovementType() >= 0 or p.getBonusType(-1) >= 0 or p.isCity() or p.getRouteType() >= 0:
					onImp.append("%s(%d,%d)" % (short(GC.getFeatureInfo(i).getType()), xy[0], xy[1]))
	return n, placed, dups, onImp, plat


def stripNW():
	MAP = GC.getMap()
	n = 0
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		f = p.getFeatureType()
		if f >= 0 and GC.getFeatureInfo(f).getType().startswith("FEATURE_PLATY_HZ_NW_"):
			p.setFeatureType(-1, 0)
			n += 1
	return n


def surveyData():
	d = _Data()
	d.ePlayer = ST["p0"]
	d.iPlotX, d.iPlotY = -1, -1
	d.iCityId = ST.get("cap", -1)
	d.iId = -1
	d.eTrigger = T("EVENTTRIGGER_HZ_GREAT_SURVEY")
	return d


def checkPlaced(tag):
	n, placed, dups, onImp, plat = nwState()
	check("T6", n > 0, "%s: new wonders on the map %d" % (tag, n))
	check("T6", not dups, "%s: no duplicates%s" % (tag, (dups and ": " + " ".join(dups)) or ""))
	errs = spacingErrors(plat, placed)
	check("T6", not errs, "%s: spacing kept%s" % (tag, (errs and ": " + " ".join(errs)) or ""))
	check("T6", not onImp, "%s: nothing on improved / resource / route / city plots%s" % (tag, (onImp and ": " + " ".join(onImp)) or ""))
	earth = 0
	for xy in placed.keys():
		f = GC.getMap().plot(xy[0], xy[1]).getFeatureType()
		w = rowOf("W", GC.getFeatureInfo(f).getType())
		if w is not None and w[3].get("space") != "1":
			earth += 1
	ws = GC.getWorldInfo(GC.getMap().getWorldSize()).getType()
	check("T6", earth <= QUOTA.get(ws, 28), "%s: Earth wonders %d, quota of %s %d" % (tag, earth, ws, QUOTA.get(ws, 28)))
	return n, placed


def surveyFire(tag, force, wantEvent):
	"""fire the survey trigger for player 0 with HzAtlas's test switch (the active player counts as human; the AI
	answers: choice 1 'Commission' unless force=2 makes it impossible); returns the events that fired"""
	import HzAtlas
	HzAtlas.setTestMode(True, force)
	HzAtlas.resetCaches()
	i = T("EVENTTRIGGER_HZ_GREAT_SURVEY")
	r = rowOf("T", "EVENTTRIGGER_HZ_GREAT_SURVEY")
	pl = GC.getPlayer(ST["p0"])
	evs = [T(e) for e in ((r and lst(r[3], "events")) or ["EVENT_HZ_GREAT_SURVEY_1", "EVENT_HZ_GREAT_SURVEY_2"]) if T(e) >= 0]
	before = {}
	for e in evs:
		before[e] = pl.getEventOccured(e) is not None
		if before[e]:
			pl.resetEventOccured(e)
			before[e] = False
	try:
		pl.trigger(i)
	except:
		fail("survey trigger")
	got = [GC.getEventInfo(e).getType() for e in evs if pl.getEventOccured(e) is not None]
	check("T6", got == [wantEvent], "%s: survey trigger for the active player (test mode, force %d) -> %s (want %s)" % (
		tag, force, [short(e) for e in got] or "nothing", short(wantEvent)))
	return got


def t6():
	try:
		import HzAtlas
	except:
		fail("import HzAtlas")
		bad("T6", "module HzAtlas cannot be imported (install AY's Python: staging\\AY\\_work\\apply_core_patch_ay.py)")
		return
	if T("EVENTTRIGGER_HZ_GREAT_SURVEY") < 0:
		bad("T6", "EVENTTRIGGER_HZ_GREAT_SURVEY not in the game")
		return
	plan = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(cfg["scn_r6_lists"]))), "staging", "AY", "TESTPLAN.md")
	note("T6", "staging\\AY\\TESTPLAN.md %s" % ((os.path.isfile(plan) and "present - compare with this test") or "not written; test follows HzAtlas.py's own notes"))
	note("T6", "stripped %d new wonders from the map" % stripNW())
	# 1. on a map without new wonders the survey is possible; "leave the maps" (forced) places nothing
	try:
		HzAtlas.setTestMode(True, 0)
		HzAtlas.resetCaches()
		can = HzAtlas.canDoSurvey((surveyData(),))
		check("T6", can, "canDoSurvey on a map without new wonders (test mode): %s" % can)
	except:
		fail("canDoSurvey")
		bad("T6", "canDoSurvey raised")
	surveyFire("decline", 2, "EVENT_HZ_GREAT_SURVEY_2")
	n = nwState()[0]
	check("T6", n == 0, "decline: nothing placed (%d new wonders on the map)" % n)
	# the help line on the stripped map (TESTPLAN 3c)
	try:
		HzAtlas.setTestMode(True, 0)
		HzAtlas.resetCaches()
		hl = HzAtlas.getSurveyHelp((T("EVENT_HZ_GREAT_SURVEY_1"), surveyData()))
		check("T6", isText(hl), "survey help line: %s" % asc(hl))
	except:
		fail("survey help")
		bad("T6", "getSurveyHelp raised")
	# 2. commission: the AI's first possible choice
	surveyFire("commission", 0, "EVENT_HZ_GREAT_SURVEY_1")
	n1, placed = checkPlaced("commission")
	e1 = T("EVENT_HZ_GREAT_SURVEY_1")
	miss = [i for i in xrange(GC.getMAX_PC_PLAYERS()) if GC.getPlayer(i).isAlive() and GC.getPlayer(i).getNumCities() > 0
		and GC.getPlayer(i).getEventOccured(e1) is None]
	check("T6", not miss, "every living civilization holds EVENT_HZ_GREAT_SURVEY_1 (bGlobal)%s" % ((miss and ": missing for players %s" % miss) or ""))
	# 3. afterwards: no second survey, a direct second placeMissing() adds nothing
	try:
		HzAtlas.resetCaches()
		can = HzAtlas.canDoSurvey((surveyData(),))
		check("T6", not can, "canDoSurvey once new wonders exist: %s (want False)" % can)
	except:
		fail("canDoSurvey after")
		bad("T6", "canDoSurvey raised")
	HzAtlas.resetCaches()
	res = HzAtlas.placeMissing()
	n2 = nwState()[0]
	check("T6", n2 == n1 and not res, "a second placeMissing() adds nothing (%d -> %d, returned %s)" % (n1, n2, res))
	# 4. direct placeMissing on a stripped map (the Python path without the event)
	stripNW()
	HzAtlas.resetCaches()
	res = HzAtlas.placeMissing()
	note("T6", "direct placeMissing() placed %d" % len(res or []))
	checkPlaced("direct placeMissing")
	# 5. volcano guard
	try:
		import CvRandomEventInterface
		n, placed, dups, onImp, plat = nwState()
		if placed:
			xy = placed.keys()[0]
			d = _Data()
			d.iPlotX, d.iPlotY = xy
			d.ePlayer = ST["p0"]
			r = CvRandomEventInterface.canDoNewVolcano((d,))
			check("T6", not r, "canDoNewVolcano on a new wonder's plot (%d,%d): %s (want False)" % (xy[0], xy[1], r))
			check("T6", HzAtlas.isNaturalWonderPlot(GC.getMap().plot(xy[0], xy[1])), "isNaturalWonderPlot on (%d,%d)" % xy)
		# an OLD wonder stays protected as before the patch
		for f, xys in plat.items():
			if xys and GC.getFeatureInfo(f).getType().find("_HZ_NW_") < 0:
				d = _Data()
				d.iPlotX, d.iPlotY = xys[0]
				d.ePlayer = ST["p0"]
				r = CvRandomEventInterface.canDoNewVolcano((d,))
				check("T6", not r, "canDoNewVolcano on old wonder %s (%d,%d): %s (want False)" % (short(GC.getFeatureInfo(f).getType()), xys[0][0], xys[0][1], r))
				break
	except:
		fail("volcano guard")
		bad("T6", "volcano guard test raised")
	HzAtlas.setTestMode(False, 0)
	HzAtlas.resetCaches()


# ------------------------------------------------------------------------------------------------------ T7
def t7setup():
	cs = rows("C")
	if not cs:
		note("T7", "no civilizations in the lists - skipped")
		return
	TR = CyTranslator()
	attached = {}
	ST["t7"] = []
	for kind, ty, era, d in cs:
		ic = T(ty)
		if ic < 0:
			bad("T7", "%s not in the game" % short(ty))
			continue
		info = GC.getCivilizationInfo(ic)
		raw = [k for k in (d.get("desc"), d.get("short"), d.get("adj")) if k and not isText(TR.getText(k, ()))]
		nc = info.getNumCityNames()
		rawc = []
		for j in xrange(nc):
			k = info.getCityNames(j)
			if not isText(TR.getText(k, ())):
				rawc.append(k)
		check("T7", not raw and not rawc and nc >= 30, "%s: texts resolve, %d city names%s" % (short(ty), nc,
			((raw or rawc) and "; RAW: " + " ".join((raw + rawc)[:8])) or ""))
		for lt in lst(d, "leaders"):
			attached[lt] = 1
			il = T(lt)
			if il < 0:
				bad("T7", "%s: leader %s not in the game" % (short(ty), lt))
				continue
			check("T7", info.isLeaders(il), "%s lists %s" % (short(ty), short(lt)))
			slot = newPlayer(ic, il, "T7", 4)
			if slot is None:
				bad("T7", "%s / %s: could not be added to the game" % (short(ty), short(lt)))
				continue
			pl = GC.getPlayer(slot)
			c = pl.getCapitalCity()
			names = [pl.getName(), pl.getCivilizationDescription(0), pl.getCivilizationShortDescription(0), pl.getCivilizationAdjective(0)]
			if c is not None:
				names.append(c.getName())
			rawn = [n for n in names if not isText(n)]
			check("T7", not rawn, "%s / %s in slot %d: %s" % (short(ty), short(lt), slot, " | ".join([asc(n) for n in names])))
			ST["t7"].append((slot, ty, lt))
	for kind, ty, era, d in rows("L"):
		if not attached.has_key(ty):
			note("T7", "leader %s is not listed by any round-6 civilization" % short(ty))
	if ST["t7"]:
		ST["t7end"] = num(cfg, "scn_t7turns", 3)
		ST["pending"]["T7"] = 1


def t7turn(iTurn):
	if ST.get("t7start") is None:
		ST["t7start"] = iTurn
	if iTurn - ST["t7start"] < ST["t7end"]:
		return
	for slot, ty, lt in ST["t7"]:
		pl = GC.getPlayer(slot)
		check("T7", pl.isAlive() and pl.getNumCities() > 0, "%s / %s alive after %d turns: %s, cities %d, units %d" % (
			short(ty), short(lt), ST["t7end"], pl.isAlive(), pl.getNumCities(), pl.getNumUnits()))
	ST["pending"].pop("T7", None)


# ------------------------------------------------------------------------------------------------------ T8
def cityForCats(cats):
	"""the Earth capital for Earth / uncategorised items, else a city on the first space category's terrain"""
	pl = GC.getPlayer(ST["p0"])
	if not cats or "MAPCATEGORY_EARTH" in cats:
		return pl.getCity(ST["cap"]), "Earth capital"
	if not isSol():
		return None, "no space on this map"
	order = (("MAPCATEGORY_CISLUNAR", ["TERRAIN_CISLUNAR_SPACE"]), ("MAPCATEGORY_LUNAR", ["TERRAIN_LUNAR_REGOLITH", "TERRAIN_LUNAR_HIGHLAND"]),
		("MAPCATEGORY_MARTIAN", ["TERRAIN_MARTIAN_PLAINS", "TERRAIN_MARTIAN_BARREN"]), ("MAPCATEGORY_VENUSIAN", ["TERRAIN_VENUS"]),
		("MAPCATEGORY_TITANIC", ["TERRAIN_TITAN"]), ("MAPCATEGORY_SOLAR_SYSTEM", ["TERRAIN_INNER_SOLAR_SYSTEM"]))
	for cat, terrs in order:
		if cat in cats:
			bc = bodyCity(cat, terrs)
			if bc is not None:
				return pl.getCity(bc[0]), "city for %s" % short(cat)
	bc = bodyCity("MAPCATEGORY_SOLAR_SYSTEM", ["TERRAIN_INNER_SOLAR_SYSTEM"])
	if bc is not None:
		return pl.getCity(bc[0]), "deep-space city"
	return None, "no city"


def otherCity(city):
	pl = GC.getPlayer(ST["p0"])
	if city.getID() != ST["cap"]:
		return pl.getCity(ST["cap"])
	bc = None
	if isSol():
		bc = bodyCity("MAPCATEGORY_SOLAR_SYSTEM", ["TERRAIN_INNER_SOLAR_SYSTEM"])
	if bc is not None:
		return pl.getCity(bc[0])
	return None


def terrCats(iTerrain):
	"""map categories of a terrain (M rows of the lists file - no Python API reads them)"""
	if not ST.has_key("tcats"):
		tc = {}
		for r in ST["rows"]:
			if r[0] == "M":
				tc[T(r[1])] = lst(r[3], "cats")
		ST["tcats"] = tc
	return ST["tcats"].get(iTerrain, [])


def cityWithTerrain(terrs, cats=None):
	"""a city of player 0 that owns a plot of one of these terrains within 2 plots (run A2: the Moon and Mercury
	already had a test city, so no new city fitted there) - else a new city on that terrain.  With cats, the city's own
	plot must be of one of those map categories (run A3: the Titan city was taken for the lens, a wrong category)"""
	want_ = [T(t) for t in terrs]
	MAP = GC.getMap()
	pl = GC.getPlayer(ST["p0"])
	for c in pl.cities():
		if cats and not [k for k in terrCats(c.plot().getTerrainType()) if k in cats]:
			continue
		for dx in xrange(-2, 3):
			for dy in xrange(-2, 3):
				if abs(dx) == 2 and abs(dy) == 2:
					continue
				q = MAP.plot(c.getX() + dx, c.getY() + dy)
				if q is not None and q.getTerrainType() in want_ and q.getOwner() == ST["p0"]:
					return c
	bc = bodyCity("T:" + terrs[0], terrs)
	if bc is not None:
		return pl.getCity(bc[0])
	return None


def whyNot(city, i, d):
	"""the facts behind a refused canConstruct (coordinator 2026-11-13, the lens in run A3)"""
	pl = GC.getPlayer(city.getOwner())
	team = GC.getTeam(pl.getTeam())
	MAP = GC.getMap()
	tech = T(d.get("tech", ""))
	cats = terrCats(city.plot().getTerrainType())
	terr = [T(t) for t in lst(d, "terrain")]
	nTerr = 0
	for dx in xrange(-3, 4):
		for dy in xrange(-3, 4):
			q = MAP.plot(city.getX() + dx, city.getY() + dy)
			if q is not None and q.getTerrainType() in terr:
				nTerr += 1
	cores = [b for b in lst(d, "incity") if T(b) >= 0 and not city.hasBuilding(T(b))]
	note("T8", "  why not in %s: plot %s (categories %s, building wants %s); tech %s known %s; cores missing %s; terrain %s plots within 3: %d; created in the world %d (max %d, maxed out %s); visible in the build list %s; culture level %d; world wonders in the city %d" % (
		city.getName(), short(GC.getTerrainInfo(city.plot().getTerrainType()).getType()), cats, lst(d, "cats"), d.get("tech", "-"),
		tech >= 0 and team.isHasTech(tech), cores or "none", ",".join([short(t) for t in lst(d, "terrain")]) or "-", nTerr,
		GC.getGame().getBuildingCreatedCount(BuildingTypes(i)), GC.getBuildingInfo(i).getMaxGlobalInstances(), GC.getGame().isBuildingMaxedOut(BuildingTypes(i)),
		city.canConstruct(i, False, True, False), city.getCultureLevel(), city.getNumWorldWonders()))


def cityNearFeature(fty):
	"""a city of player 0 founded next to a plot that has the feature (one per feature, cached)"""
	key = "F:" + fty
	if ST["bodies"].has_key(key):
		bc = ST["bodies"][key]
		return (bc is not None and GC.getPlayer(ST["p0"]).getCity(bc[0])) or None
	fi = T(fty)
	MAP = GC.getMap()
	res = None
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getFeatureType() != fi:
			continue
		for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
			q = MAP.plot(p.getX() + dx, p.getY() + dy)
			if q is None or q.isCity() or q.isWater() or q.getFeatureType() >= 0 or q.isImpassable():
				continue
			far = True
			for xy in ST["taken"]:
				if dist(xy, (q.getX(), q.getY())) < 3:
					far = False
			if not far:
				continue
			c = newCity(GC.getPlayer(ST["p0"]), ST["p0"], q.getX(), q.getY(), 30, "BUILDING_SPACE_COLONY_DEEP_SPACE")
			ST["taken"].append((q.getX(), q.getY()))
			res = (c.getID(), q.getX(), q.getY())
			note("setup", "city next to %s at (%d,%d)" % (short(fty), q.getX(), q.getY()))
			break
		if res is not None:
			break
	ST["bodies"][key] = res
	if res is None:
		note("setup", "no city could be founded next to %s" % short(fty))
		return None
	return GC.getPlayer(ST["p0"]).getCity(res[0])


def t8wonders():
	for kind, ty, era, d in rows("B", ("AO",)):
		i = T(ty)
		if i < 0:
			bad("T8", "%s not in the game" % short(ty))
			continue
		if d.get("nocost") == "1":
			continue
		city, where = cityForCats(lst(d, "cats"))
		# PrereqOrTerrain / PrereqOrFeature (run A 2026-11-13: Lunar Ark needs a lunar rille, Sailbeam Mercury,
		# Daedalus Jupiter, the lens trans-Neptunian space, the Oort relay the Oort cloud): a city on that terrain /
		# next to that feature
		if lst(d, "terrain") and isSol():
			c2 = cityWithTerrain(lst(d, "terrain"), lst(d, "cats"))
			if c2 is not None:
				city, where = c2, "city with %s in its radius" % short(lst(d, "terrain")[0])
		if lst(d, "feat") and isSol():
			c2 = cityNearFeature(lst(d, "feat")[0])
			if c2 is not None:
				city, where = c2, "city next to %s" % short(lst(d, "feat")[0])
		if city is None:
			note("T8", "%s: %s - skipped" % (short(ty), where))
			continue
		prep = prepBuilding(city, d)
		can = city.canConstruct(i, True, False, False)
		check("T8", can, "%s buildable in the %s (prepared: %s)" % (short(ty), where, ",".join(prep) or "-"))
		if not can:
			whyNot(city, i, d)
		o = otherCity(city)
		if o is not None and lst(d, "cats"):
			prepBuilding(o, d)
			check("T8", not o.canConstruct(i, True, False, False), "%s not buildable in %s (other map category)" % (short(ty), o.getName()))
		# revision 2: free great specialists when built (Solar Gravitational Lens, Project Daedalus: 2 each)
		for fs in lst(d, "freespec"):
			s, n = fs.split(":")
			si = T(s)
			if si < 0 or not can:
				continue
			f0 = city.getFreeSpecialistCount(si)
			city.changeHasBuilding(i, True)
			f1 = city.getFreeSpecialistCount(si)
			check("T8", f1 - f0 == int(n), "%s gives %s free %s when built: free count %d -> %d" % (short(ty), n, short(s).replace("SPECIALIST_", ""), f0, f1))


def reportEvent(test, r):
	kind, ty, era, d = r
	i = T(ty)
	if i < 0:
		bad(test, "%s not in the game" % short(ty))
		return
	pl = GC.getPlayer(ST["p0"])
	evs = [T(e) for e in lst(d, "events") if T(e) >= 0]
	blds = lst(d, "bld")
	city = pl.getCity(ST["cap"])
	if blds:
		br = rowOf("B", blds[0])
		cats = (br and lst(br[3], "cats")) or []
		if not br:
			bi = T(blds[0])
			if bi >= 0:
				cats = []
		c2, where = cityForCats(cats)
		if c2 is not None:
			city = c2
		held = [b for b in blds if T(b) >= 0 and pl.getBuildingCount(T(b)) > 0]
		if not held:
			got, how = fire(pl, i, evs, None, None)
			check(test, not got, "%s: nothing without %s (fired: %s)" % (short(ty), short(blds[0]), [short(GC.getEventInfo(e).getType()) for e in got] or "nothing"))
			give(city, blds[:1])
	g0 = pl.getGold()
	got, how = fire(pl, i, evs, city, None)
	check(test, len(got) == 1, "%s: fires with %s (%s) -> chosen %s; gold %+d" % (short(ty), (blds and short(blds[0])) or "no building condition", how,
		[short(GC.getEventInfo(e).getType()) for e in got] or "NOTHING", pl.getGold() - g0))


def t8reports():
	for r in rows("T", ("AO",)):
		if r[3].get("pycan") == "hzAtlasStoryTurn":
			run("T8", pacedSetup, r)
		else:
			run("T8", reportEvent, "T8", r)


# ---- revision 2: AO reports and AX letters are iWeight -1 triggers paced by HzAtlas.storyTurn (hzAtlasStoryTurn):
# AO on game turn % 30 == (rank * 2) % 30; AX letter r once 12 * (r + 1) turns have passed since the player's first
# departure.  Firing by hand would be refused by the pacer outside the slot, so the engine's own per-turn pass is
# watched: the required building is given at the start, and each trigger's first event is recorded with its turn.
def _paceTable():
	try:
		import HzAtlas
		return HzAtlas._stories()
	except:
		fail("HzAtlas._stories")
		return {}


def pacedSetup(r):
	kind, ty, era, d = r
	i = T(ty)
	if i < 0:
		bad("T8", "%s not in the game" % short(ty))
		return
	pl = GC.getPlayer(ST["p0"])
	blds = lst(d, "bld")
	city = pl.getCity(ST["cap"])
	if blds and r[3].get("batch") == "AO":
		br = rowOf("B", blds[0])
		cats = (br and lst(br[3], "cats")) or []
		c2, where = cityForCats(cats)
		if c2 is not None:
			city = c2
		if not [b for b in blds if T(b) >= 0 and pl.getBuildingCount(T(b)) > 0]:
			give(city, blds[:1])
	ST.setdefault("paced", []).append({"ty": ty, "i": i, "batch": d.get("batch"),
		"evs": [T(e) for e in lst(d, "events") if T(e) >= 0], "fired": None,
		"blds": [T(b) for b in blds if T(b) >= 0], "andt": T(d.get("andt", "")), "diag": 0})
	if not ST.has_key("p0cities0"):
		ST["p0cities0"] = [(c.getID(), c.getName()) for c in pl.cities()]
	ST["pending"]["T8"] = 1


def pacedDiag(s, iTurn, why):
	"""run A3b: six AO reports (all on wonders in SPACE cities) and all eight AX letters (halls in a space city) never
	fired in 110 turns - the facts the engine's own city pick looks at, on the trigger's own slot turns"""
	pl = GC.getPlayer(ST["p0"])
	team = GC.getTeam(pl.getTeam())
	have = []
	for c in pl.cities():
		for b in s["blds"]:
			if c.hasBuilding(b):
				have.append("%s in %s (id %d, pop %d, food %d, active %s, terrain %s)" % (short(GC.getBuildingInfo(b).getType()), c.getName(),
					c.getID(), c.getPopulation(), c.getFood(), c.isActiveBuilding(b), short(GC.getTerrainInfo(c.plot().getTerrainType()).getType())))
	cnt = 0
	for b in s["blds"]:
		cnt += pl.getBuildingCount(b)
	tech = (s["andt"] < 0 and "-") or team.isHasTech(s["andt"])
	ids = [c.getID() for c in pl.cities()]
	lost = [n for (cid, n) in ST.get("p0cities0", []) if cid not in ids]
	pace = "-"
	try:
		import HzAtlas
		p = HzAtlas._stories().get(s["i"])
		if p is not None and p[0] == "ax":
			pace = "letterAllowed %s (departure year %s, game year %d)" % (HzAtlas._letterAllowed(ST["p0"], p[1]),
				HzAtlas._departureYear(ST["p0"], iTurn), GC.getGame().getGameTurnYear())
		elif p is not None:
			pace = "slot ok %s" % (iTurn % p[1] == p[2])
	except:
		fail("pacedDiag HzAtlas")
	note("T8", "DIAG %s turn %d (%s): building count %d; tech %s; pacer %s; cities with it: %s; player 0 cities lost since setup: %s" % (
		short(s["ty"]), iTurn, why, cnt, tech, pace, have or "NONE", lost or "none"))
	if cfg.get("scn_t8hand") == "1" and s.get("diag") == 1:
		# diagnostic runs only: fire it by hand on the allowed turn - if this works, the engine's own pass is the problem
		pl.trigger(s["i"])
		got = [short(GC.getEventInfo(e).getType()) for e in s["evs"] if pl.getEventOccured(e) is not None]
		note("T8", "DIAG %s turn %d: fired BY HAND -> %s" % (short(s["ty"]), iTurn, got or "nothing"))


def pacedTurn(iTurn):
	if ST.get("t8turn0") is None:
		ST["t8turn0"] = iTurn
	pl = GC.getPlayer(ST["p0"])
	for s in ST.get("paced", []):
		if s["fired"] is None:
			got = [e for e in s["evs"] if pl.getEventOccured(e) is not None]
			if got:
				s["fired"] = (iTurn, short(GC.getEventInfo(got[0]).getType()))
			elif s.get("diag", 0) < 2:
				p = _paceTable().get(s["i"])
				dep = ST.get("departTurn")
				# a diagnostic line once a trigger has let an allowed turn pass (every allowed turn in diagnostic runs)
				hand = cfg.get("scn_t8hand") == "1"
				if p is not None and p[0] == "cycle" and iTurn % p[1] == p[2]:
					s["slots"] = s.get("slots", 0) + 1
					if hand or s["slots"] >= 2:
						s["diag"] = s.get("diag", 0) + 1
						run("T8", pacedDiag, s, iTurn, "its slot turn")
				elif p is not None and p[0] == "ax" and dep is not None and iTurn == dep + 12 * (p[1] + 1) + 1 + 3 * s.get("slots", 0):
					s["slots"] = s.get("slots", 0) + 1
					if hand or s["slots"] >= 2:
						s["diag"] = s.get("diag", 0) + 1
						run("T8", pacedDiag, s, iTurn, "a turn after its earliest turn")
	if iTurn - ST["t8turn0"] < int(cfg.get("scn_t8turns", "110")):
		return
	pace = _paceTable()
	letters = []
	for s in ST.get("paced", []):
		p = pace.get(s["i"])
		f = s["fired"]
		if s["batch"] == "AO":
			ok_ = f is not None and (p is None or p[0] != "cycle" or f[0] % p[1] == p[2])
			check("T8", ok_, "%s (paced %s): %s" % (short(s["ty"]), p, (f and "fired turn %d (turn mod %s = %s), chose %s" % (
				f[0], (p and p[1]) or "-", (p and p[1] and str(f[0] % p[1])) or "-", f[1])) or "NOT fired within %s turns" % cfg.get("scn_t8turns", "110")))
		else:
			letters.append((s, p, f))
	if letters:
		dep = ST.get("departTurn")
		order = []
		for s, p, f in letters:
			rank = -1
			if p is not None and p[0] == "ax":
				rank = p[1]
			order.append((rank, s, f))
		order.sort()
		last = None
		for rank, s, f in order:
			if f is None:
				bad("T8", "letter %s (rank %d): NOT fired within %s turns of the departure" % (short(s["ty"]), rank, cfg.get("scn_t8turns", "110")))
				continue
			early = dep is not None and f[0] < dep + 12 * (rank + 1)
			outOfOrder = last is not None and f[0] < last
			check("T8", not early and not outOfOrder, "letter %s (rank %d): turn %d = departure %s + %s (earliest allowed + %d)%s, chose %s" % (
				short(s["ty"]), rank, f[0], dep, (dep is not None and f[0] - dep) or "?", 12 * (rank + 1), (outOfOrder and " - OUT OF ORDER") or "", f[1]))
			last = f[0]
	ST["pending"].pop("T8", None)


def t8worldships():
	ax = rows("B", ("AX",))
	ships = [r for r in rows("U", ("AX",))]
	if not ax and not ships:
		note("T8", "batch AX not in the lists - skipped")
		return
	yard = None
	memorials = []
	for r in ax:
		if r[3].get("nocost") == "1":
			memorials.append(T(r[1]))
		elif yard is None:
			yard = r
	pl = GC.getPlayer(ST["p0"])
	city = None
	if yard is not None:
		yi = T(yard[1])
		city, where = cityForCats(lst(yard[3], "cats"))
		if city is None or yi < 0:
			bad("T8", "yard %s: no city (%s) or not in the game" % (short(yard[1]), where))
			return
		prepBuilding(city, yard[3])
		gate = num(yard[3], "pop")
		if gate <= 0:
			gate = GC.getBuildingInfo(yi).getPrereqPopulation()
		if gate > 1:
			city.setPopulation(gate - 1)
			lo = city.canConstruct(yi, True, False, False)
			city.setPopulation(gate)
			hi = city.canConstruct(yi, True, False, False)
			check("T8", not lo and hi, "%s population gate %d in the %s: at %d %s, at %d %s" % (short(yard[1]), gate, where, gate - 1, lo, gate, hi))
		else:
			note("T8", "%s: no population gate found (PrereqPopulation %d)" % (short(yard[1]), gate))
			check("T8", city.canConstruct(yi, True, False, False), "%s buildable in the %s" % (short(yard[1]), where))
	else:
		city = pl.getCity(ST["cap"])
	city.setPopulation(max(city.getPopulation(), 60))
	o = otherCity(city)
	for kind, ty, era, d in ships:
		ui = T(ty)
		if ui < 0:
			bad("T8", "%s not in the game" % short(ty))
			continue
		if d.get("maxglobal") != "1":
			note("T8", "%s: not world-limited (iMaxGlobalInstances %s)" % (short(ty), d.get("maxglobal", "-")))
		if yard is not None and city.hasBuilding(T(yard[1])):
			city.changeHasBuilding(T(yard[1]), False)
		no = city.canTrain(UnitTypes(ui), False, False, False, False)
		if yard is not None:
			city.changeHasBuilding(T(yard[1]), True)
		yes = city.canTrain(UnitTypes(ui), False, False, False, False)
		check("T8", (yard is None or not no) and yes, "%s trainable only with the yard: without %s, with %s" % (short(ty), no, yes))
		if not ST.get("foodprobe") and yes:
			# review B AX-2: a bFood unit at the head of the queue - production per turn with and without it
			ST["foodprobe"] = 1
			try:
				city.clearOrderQueue()
				h0 = city.getCurrentProductionDifference(False, True)
				city.pushOrder(OrderTypes.ORDER_TRAIN, ui, -1, False, False, False, True)
				h1 = city.getCurrentProductionDifference(False, True)
				fp = city.isFoodProduction()
				# revision 2: worldships lost bFood - the production with a ship queued must equal the plain production
				# (the empty queue gives 0 here, so a building the city can make is the comparison)
				hb = h0
				for b in xrange(GC.getNumBuildingInfos()):
					if city.canConstruct(b, False, False, False):
						city.clearOrderQueue()
						city.pushOrder(OrderTypes.ORDER_CONSTRUCT, b, -1, False, False, False, True)
						hb = city.getCurrentProductionDifference(False, True)
						break
				check("T8", not fp and h1 == hb, "%s at the head of %s's queue (population %d, food surplus %d): food used for production %s; production per turn %d (a building at the head: %d, empty queue: %d)" % (
					short(ty), city.getName(), city.getPopulation(), city.foodDifference(True), fp, h1, hb, h0))
				city.clearOrderQueue()
			except:
				fail("bFood probe")
		ms = [T(m) for m in lst(d, "missions") if T(m) >= 0]
		if not ms:
			bad("T8", "%s: no Depart mission in its Actions" % short(ty))
			continue
		iM = ms[0]
		u = pl.initUnit(ui, city.getX(), city.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION)
		uid = u.getID()
		# outside a city
		MAP = GC.getMap()
		out = None
		for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, -1)):
			q = MAP.plot(city.getX() + dx, city.getY() + dy)
			if q is not None and not q.isCity() and not q.isImpassable():
				out = q
				break
		if out is not None:
			u.setXY(out.getX(), out.getY(), False, False, False)
			c1 = u.getGroup().canStartMission(iM, -1, -1, out, False)
			check("T8", not c1, "%s: Depart refused outside a city (canStartMission %s)" % (short(ty), c1))
		# the author's table (D rows): too small a city is refused, a big enough one gives up exactly `citizens`
		dr = rowOf("D", ty)
		minpop = (dr and num(dr[3], "minpop")) or 0
		citizens = (dr and num(dr[3], "citizens")) or 0
		u.setXY(city.getX(), city.getY(), False, False, False)
		if minpop > 1:
			city.setPopulation(minpop - 1)
			c2 = u.getGroup().canStartMission(iM, -1, -1, city.plot(), False)
			check("T8", not c2, "%s: Depart refused at population %d (table: minimum %d) - canStartMission %s" % (short(ty), minpop - 1, minpop, c2))
			city.setPopulation(minpop)
		elif o is not None:
			o.setPopulation(2)
			u.setXY(o.getX(), o.getY(), False, False, False)
			c2 = u.getGroup().canStartMission(iM, -1, -1, o.plot(), False)
			note("T8", "%s: no table row; Depart in %s with population 2: canStartMission %s" % (short(ty), o.getName(), c2))
			u.setXY(city.getX(), city.getY(), False, False, False)
		p0 = city.getPopulation()
		hz0 = [b for b in memorials if b >= 0 and city.hasBuilding(b)]
		c3 = u.getGroup().canStartMission(iM, -1, -1, city.plot(), False)
		check("T8", c3, "%s: Depart possible in %s (population %d)" % (short(ty), city.getName(), p0))
		if c3:
			u.getGroup().pushMission(MissionTypes(iM), -1, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, city.plot(), u)
		gu = pl.getUnit(uid)
		gone = gu is None or gu.getID() < 0
		hz1 = [b for b in memorials if b >= 0 and city.hasBuilding(b)]
		newm = [short(GC.getBuildingInfo(b).getType()) for b in hz1 if b not in hz0]
		check("T8", gone, "%s: the worldship is consumed (unit gone %s)" % (short(ty), gone))
		if citizens:
			check("T8", city.getPopulation() == p0 - citizens, "%s: %d citizens left (population %d -> %d)" % (short(ty), citizens, p0, city.getPopulation()))
		else:
			check("T8", city.getPopulation() < p0, "%s: citizens left (population %d -> %d)" % (short(ty), p0, city.getPopulation()))
		want_m = (dr and dr[3].get("memorial")) or ""
		if want_m:
			check("T8", T(want_m) >= 0 and city.hasBuilding(T(want_m)), "%s: memorial %s granted (new: %s)" % (short(ty), short(want_m), newm or "none"))
		else:
			check("T8", len(newm) >= 1, "%s: memorial granted: %s" % (short(ty), newm or "none"))
		mx = GC.getGame().isUnitMaxedOut(UnitTypes(ui), 0)
		again = city.canTrain(UnitTypes(ui), False, False, False, False)
		check("T8", mx and not again, "%s: world limit - maxed out %s, trainable again %s" % (short(ty), mx, again))
	# letters: AX triggers that need a memorial
	ST["departTurn"] = GC.getGame().getGameTurn()
	for r in rows("T", ("AX",)):
		if r[3].get("pycan") == "hzAtlasStoryTurn":
			run("T8", pacedSetup, r)
		else:
			run("T8", reportEvent, "T8", r)


# ------------------------------------------------------------------------------------------------------ T9
def t9():
	path = cfg.get("dump")
	if not path or not os.path.isfile(path):
		note("T9", "no dump (run with ctl:dump=<file>) - skipped")
		return
	seen = {}
	raw = []
	for line in open(path).read().split("\n"):
		parts = line.split("\t")
		if len(parts) < 4 or parts[0] == "symbol":
			continue
		seen[parts[1]] = 1
		if parts[2].find("TXT_KEY") >= 0 or parts[3].find("TXT_KEY_") >= 0:
			raw.append(parts[1])
	r6 = [r[1] for r in ST["rows"] if r[0] in ("B", "U", "C", "L")]
	miss = [short(t) for t in r6 if T(t) >= 0 and not seen.has_key(t)]
	check("T9", not miss, "help text written for %d round-6 items%s" % (len(r6) - len(miss), (miss and "; MISSING: " + " ".join(miss)) or ""))
	mine = {}
	for t in r6:
		mine[t] = 1
	rawr6 = [short(t) for t in raw if mine.has_key(t)]
	check("T9", not rawr6, "no raw TXT_KEY in the help text of round-6 items%s" % ((rawr6 and ": " + " ".join(rawr6)) or ""))


# ------------------------------------------------------------------------------------------------------ driver
def summary():
	parts = ["%s %d/%d" % (t, v[0], v[0] + v[1]) for t, v in sorted(ST["per"].items())]
	log("R6 per test (ok/all): %s" % ", ".join(parts))
	log("R6 SUMMARY ok=%d fail=%d" % (ST["ok"], ST["fail"]))


def setup():
	GAME = GC.getGame()
	iPlayer = GAME.getActivePlayer()
	pl = GC.getPlayer(iPlayer)
	ST["p0"] = iPlayer
	ST["taken"] = []
	# run A3d 2026-11-13: player 0 is AI-autoplayed, and CvPlayerAI::AI_doSplit gave all six test cities in space (each
	# on its own area, negative city value) to a new colony civilization on turn 0 - so every trigger whose building
	# sat there could never fire.  No vassal states = canSplitEmpire() false.
	if not GAME.isOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES):
		GAME.setOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES, True)
		note("setup", "game option NO_VASSAL_STATES switched on (stops the autoplay AI from splitting the test cities off as a colony)")
	p = landPlot([], 0)
	cap = newCity(pl, iPlayer, p.getX(), p.getY(), 12)
	ST["cap"] = cap.getID()
	ST["taken"].append((p.getX(), p.getY()))
	p2 = landPlot(ST["taken"], 8) or landPlot(ST["taken"], 5)
	c2 = newCity(pl, iPlayer, p2.getX(), p2.getY(), 8)
	ST["second"] = c2.getID()
	ST["taken"].append((p2.getX(), p2.getY()))
	note("setup", "player %d capital %s at (%d,%d) on %s; second city %s at (%d,%d)" % (iPlayer, cap.getName(), p.getX(), p.getY(),
		short(GC.getTerrainInfo(p.getTerrainType()).getType()), c2.getName(), p2.getX(), p2.getY()))


def onStart():
	ST["tests"] = cfg.get("scn_tests", DEFAULT_TESTS).split(",")
	ST["rows"] = readLists()
	n = {}
	for r in ST["rows"]:
		n[r[0]] = n.get(r[0], 0) + 1
	note("lists", "%s rows: %s; tests %s" % (cfg["scn_r6_lists"], n, ",".join(ST["tests"])))
	if want("T1"):
		run("T1", t1)
	if want("T2"):
		run("T2", t2)          # before anything is put on the map
	if want("T9"):
		run("T9", t9)
	if want("T7"):
		ST["taken"] = []
		ST["p0"] = GC.getGame().getActivePlayer()
		run("T7", t7setup)
	if not (want("T3") or want("T4") or want("T5") or want("T6") or want("T8") or want("T10")):
		return finishIfDone()
	run("setup", setup)
	if want("T3"):
		run("T3", t3features, "before")
	pl = GC.getPlayer(ST["p0"])
	if want("T10"):
		run("T10", lottery, "start (capital and second city, starting techs)", ST["p0"], R6B)
		note("setup", "granted %d techs (every tech up to the Renaissance era) to player %d" % (grantUpTo(pl, ST["p0"], 4), ST["p0"]))
		run("T10", lottery, "mid (every tech up to the Renaissance era)", ST["p0"], R6B)
	note("setup", "granted %d techs to player %d" % (grantAll(pl, ST["p0"]), ST["p0"]))
	if want("T10"):
		run("T10", lottery, "all techs but the capstone", ST["p0"], R6B)
	if want("T3"):
		run("T3", t3features, "after")
		run("T3", t3buildings)
	if want("T4"):
		if [r for r in rows("T", ("AV", "AW")) if not (r[3].get("city") == "1" and lst(r[3], "bld"))]:
			# only the old plot-picking story shape uses this negative civilization (saves land on small maps)
			c, l = someCivLeader()
			ST["pneg"] = newPlayer(c, l, "T4")
		run("T4", t4)
	if want("T8"):
		run("T8", t8wonders)
		run("T8", t8reports)
		run("T8", t8worldships)
	if want("T10"):
		# cost of a -1 wonder-story trigger per turn (plot scan); the T3 model wonders are on the map but unowned,
		# the T4 test copies are gone again - player 0 owns none here, which is the expensive (failing) case
		run("T10", scanCost, "test game, all techs", int(cfg.get("scn_costreps", "5")))
	if want("T10") and isSol():
		c, where = cityForCats(["MAPCATEGORY_CISLUNAR"])
		if c is not None:
			run("T10", gpInSpace, c, ST["p0"])
	if want("T3"):
		# the model-load proof: all wonders on their own plots, camera visits (queued), then the log scan; T6 strips
		# the new wonders from the map, so it waits in the queue until the scan is done
		run("T3", t3models)
		do(finishIfDone)
	if want("T6"):
		# T6 strips every new wonder from the map: it waits until the T4 story window is closed and the model scan
		# is done (run A3 2026-11-13: run earlier, it took the T4 test wonders away and 22 stories could not fire)
		ST["t6due"] = 1
		ST["pending"]["T6"] = 1
	if want("T5"):
		run("T5", t5setup)
	finishIfDone()


def finishIfDone():
	if ST["pending"] or ST.get("finished") or _shotsBusy():
		return
	ST["finished"] = 1
	summary()
	if cfg.get("scn_finish", "1") == "1":
		finish("atlas_check done")


def onTurn(iTurn):
	if ST.get("finished"):
		return
	if ST["pending"].has_key("T5"):
		run("T5", t5turn, iTurn)
	if ST["pending"].has_key("T4"):
		run("T4", t4v2turn, iTurn)
	if ST["pending"].has_key("T8"):
		run("T8", pacedTurn, iTurn)
	if ST.get("t6due") and not ST["pending"].has_key("T4") and not _shotsBusy():
		ST["t6due"] = 0
		note("T6", "turn %d: the story window is closed - the survey test starts" % iTurn)
		run("T6", t6)
		ST["pending"].pop("T6", None)
	if ST["pending"].has_key("T7"):
		run("T7", t7turn, iTurn)
	pl = GC.getPlayer(ST.get("p0", 0))
	if pl.getGold() < 50000:
		pl.changeGold(100000)
	finishIfDone()
