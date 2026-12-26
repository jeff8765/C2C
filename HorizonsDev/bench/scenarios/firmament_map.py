# Scenario for the bench hook (Python 2.4): round 9 "Firmament" on the TEST STAGE - Stage 3 of
# content\r9\BENCH_BRIEF_R9.md: the map, resources, signs, workers (the parts that need no picture).
# Lines "R9 OK" / "R9 FAIL" / "R9"; files map_bonuses.tsv, br_plots.tsv, glyph_widths.tsv in the run folder.
#   G3   (every run) BR's 14 on the new map: copies per resource, every copy on a terrain its XML allows and of an
#        open-space category - none on Earth or a body (Moon, Mars, Venus, Titan, Jovian, Mercury ...); feature plots
#        counted; every map bonus's count written (offline: against the simulator's ranges)
#   P9   (every run) BA's survey on a new map: HzFirmament.canSurvey for the active player made "human"
#        (setTestMode) is False; in scn_turns turns no player gets the survey event; surveyLog stays empty
#   with scn_work=1, every technology for the test player:
#   G2   glyph widths: every code 240-1100 at font sizes 1-4 (CyInterface.determineWidth); BR's 14 characters drawn
#   YLD  each BR resource on a plot of a habitat: the plot's yields with and without its improvement
#   G5   a Lagrange Point over a Space Solar Array in a habitat's radius (trajectory route on it): the Lagrange Depot is
#        offered there only (not on a plain array plot, no other BR build there); the AI's workers (three Solarsail
#        workers) replace the array within scn_turns; the city then has the resource; no BR improvement anywhere
#        on a plot without its resource
#   G6   a Geostationary Arc on a ring-2 plot of a city of culture 0: while the plot is not the city's own, the
#        Geostationary Power Relay cannot be built; culture given: owned, buildable the turn after
#   TG   a trade good (Carbonyl Iron) and Lightsail Film made in a cislunar city: a deep-space city joined to it by a
#        trajectory route has them (and can build the Lightsail Regatta Club); a habitat without a route and the Earth
#        capital have them not
# ctl keys: scn_lists (r9_lists.tsv), scn_turns (10), scn_work (0/1)
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "firmament_lib.py"), globals())
MP = {"done": 0, "t0": None, "turns": cfgInt("scn_turns", 10), "work": cfg.get("scn_work", "0") == "1", "taken": [], "c": {}, "hist": [], "stage": 0}
SPACE_CATS = ("MAPCATEGORY_CISLUNAR", "MAPCATEGORY_SOLAR_SYSTEM")
BODY_CATS = ("MAPCATEGORY_EARTH", "MAPCATEGORY_LUNAR", "MAPCATEGORY_MARTIAN", "MAPCATEGORY_VENUSIAN", "MAPCATEGORY_TITANIC", "MAPCATEGORY_JOVIAN")


def readLists():
	rows = []
	for line in open(cfg.get("scn_lists", os.path.join(_D, "r9_lists.tsv")), "r").readlines():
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
	MP["rows"] = rows
	MP["br"] = [r for r in rows if r[0] == "R9R" and r[2] == "BR"]
	tc = {}
	for r in rows:
		if r[0] == "M":
			tc[r[1]] = [x for x in r[3].get("cats", "").split(",") if x]
	MP["tcats"] = tc


def lst(d, k):
	return [x for x in d.get(k, "").split(",") if x]


def sh(s):
	for p in ("BONUS_HZ_", "IMPROVEMENT_HZ_", "BUILD_HZ_", "BUILDING_HZ_", "TERRAIN_", "FEATURE_", "MAPCATEGORY_", "IMPROVEMENT_", "BONUS_"):
		if s.startswith(p):
			return s[len(p):]
	return s


def tname(p):
	return GC.getTerrainInfo(p.getTerrainType()).getType()


# ----------------------------------------------------------------------------------------------------- G3 the map
def g3():
	MAP = GC.getMap()
	space = {}
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		b = p.getBonusType(-1)
		if b >= 0 and [c for c in MP["tcats"].get(tname(p), []) if c in SPACE_CATS]:
			space[b] = space.get(b, 0) + 1
	lines = ["bonus\tcount\tmapbonus\tspace"]
	for k in xrange(GC.getNumMapBonuses()):
		b = GC.getMapBonus(k)
		lines.append("%s\t%d\t1\t%d" % (GC.getBonusInfo(b).getType(), MAP.getNumBonuses(b), space.get(b, 0)))
	wfile("map_bonuses.tsv", lines)
	if MP.get("base"):
		note("G3", "baseline (no round 9): %d map resources written, %d copies on open-space plots" % (GC.getNumMapBonuses(), sum(space.values())))
		return
	br = dict([(T(r[1]), r) for r in MP["br"]])
	plots = ["bonus\tx\ty\tterrain\tfeature\tcategories\towner"]
	per = {}
	wrong = []
	feat = 0
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		b = p.getBonusType(-1)
		if b < 0 or not br.has_key(b):
			continue
		r = br[b]
		tn_ = tname(p)
		f = p.getFeatureType()
		fn = "-"
		if f >= 0:
			fn = GC.getFeatureInfo(f).getType()
			feat += 1
		cats = MP["tcats"].get(tn_, [])
		plots.append("%s\t%d\t%d\t%s\t%s\t%s\t%d" % (r[1], p.getX(), p.getY(), tn_, fn, ",".join(cats), p.getOwner()))
		per[r[1]] = per.get(r[1], 0) + 1
		if tn_ not in lst(r[3], "terr") and not (f >= 0 and tn_ in lst(r[3], "fterr")):
			wrong.append("%s on %s" % (sh(r[1]), sh(tn_)))
		if not [c for c in cats if c in SPACE_CATS] or [c for c in cats if c in BODY_CATS]:
			wrong.append("%s on %s (%s)" % (sh(r[1]), sh(tn_), ",".join(cats)))
	wfile("br_plots.tsv", plots)
	ws = GC.getWorldInfo(MAP.getWorldSize()).getType()
	lo, hi = 1, 3
	if ws.find("DUEL") < 0:
		lo, hi = 2, 4
	out = [(sh(r[1]), per.get(r[1], 0)) for r in MP["br"]]
	off = [x for x in out if x[1] < lo or x[1] > hi]
	note("G3", "%s seed: %d BR copies, %d of them on a feature plot; per resource %s" % (ws, sum(per.values()), feat, ", ".join(["%s %d" % x for x in out])))
	check("G3", not wrong, "every BR copy stands on a terrain its XML allows, in open space (cislunar / solar-system categories), none on Earth or a "
		"body %s" % wrong[:8])
	check("G3", not off, "copies per resource in the range %d-%d (REVIEW_BR G3 for %s) %s" % (lo, hi, ws, off))


# ------------------------------------------------------------------------------------------------------- P9 survey
class _TD:
	def __init__(self, ePlayer):
		self.ePlayer = ePlayer


def surveyEvents():
	return [T("EVENT_HZ_LODES_SURVEY_1"), T("EVENT_HZ_LODES_SURVEY_2")]


def p9start():
	import HzFirmament
	F = HzFirmament
	F.setTestMode(True)
	ap = GC.getGame().getActivePlayer()
	can = F.canSurvey((_TD(ap),))
	miss = len(F._missingLodes())
	check("P9", not can, "a new Sol map with round 9: canSurvey for the active player counted as human = %s (BR resources without a copy: %d of %d; the "
		"question needs two thirds missing)" % (can, miss, len(F._lodes())))


def p9turn():
	import HzFirmament
	got = []
	for iP in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(iP)
		if not pl.isAlive():
			continue
		for e in surveyEvents():
			if e >= 0 and pl.getEventOccured(e) is not None:
				got.append((iP, e))
	MP["p9"] = got
	MP["p9log"] = len(HzFirmament.surveyLog)


def p9end():
	check("P9", not MP.get("p9") and not MP.get("p9log"), "in %d turns no player received the survey (events occurred %s, HzFirmament.surveyLog %s entries)" % (
		MP["turns"], MP.get("p9"), MP.get("p9log")))


# --------------------------------------------------------------------------------------------------------- G2 glyphs
def sweepOnly():
	lines = ["code\tw1\tw2\tw3\tw4"]
	for c in xrange(240, 1101):
		lines.append("%d\t%s" % (c, "\t".join([str(CyInterface().determineWidth(u"<font=%d>" % sz + unichr(c))) for sz in (1, 2, 3, 4)])))
	wfile("glyph_widths.tsv", lines)
	note("G2", "baseline glyph widths 240-1100 at font sizes 1-4 written")


def g2():
	def width(sz, s):
		return CyInterface().determineWidth(u"<font=%d>" % sz + s)
	lines = ["code\tw1\tw2\tw3\tw4"]
	for c in xrange(240, 1101):
		lines.append("%d\t%s" % (c, "\t".join([str(width(sz, unichr(c))) for sz in (1, 2, 3, 4)])))
	wfile("glyph_widths.tsv", lines)
	chars = [(sh(r[1]), GC.getBonusInfo(T(r[1])).getChar()) for r in MP["br"]]
	ws = [(n, c, [width(sz, unichr(c)) for sz in (1, 2, 3, 4)]) for n, c in chars]
	wheat = GC.getBonusInfo(T("BONUS_WHEAT")).getChar()
	ref = [width(sz, unichr(wheat)) for sz in (1, 2, 3, 4)]
	empty = [width(sz, unichr(0xE000)) for sz in (1, 2, 3, 4)]
	bad_ = [x for x in ws if x[2] != ref]
	note("G2", "widths at font sizes 1-4: wheat (%d) %s, unmapped code %s; BR: %s" % (wheat, ref, empty, "; ".join(["%s %d %s" % x for x in ws])))
	check("G2", not bad_ and min([x[1] for x in ws]) == 575 and max([x[1] for x in ws]) == 588, "BR's 14 characters 575-588 (cells -100 ... -87) are drawn "
		"at all four font sizes with a resource glyph's width %s (the whole sweep 240-1100: glyph_widths.tsv; offline against round 8's)" % bad_[:4])


# ------------------------------------------------------------------------------------------------------- the cities
def far(xy, gap):
	for a in MP["taken"]:
		if max(abs(a[0] - xy[0]), abs(a[1] - xy[1])) < gap:
			return False
	return True


def ring(x, y, r1=1, r2=2):
	MAP = GC.getMap()
	out = []
	for dx in xrange(-r2, r2 + 1):
		for dy in xrange(-r2, r2 + 1):
			d = max(abs(dx), abs(dy))
			if d < r1 or (abs(dx) == 2 and abs(dy) == 2):
				continue
			q = MAP.plot(x + dx, y + dy)
			if q is not None and q.getX() >= 0:
				out.append(q)
	return out


def site(terr, test=None, gap=4):
	MAP = GC.getMap()
	ti = T(terr)
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getTerrainType() != ti or p.isCity() or p.getFeatureType() != -1 or p.getOwner() != -1 or p.getBonusType(-1) >= 0:
			continue
		if not far((p.getX(), p.getY()), gap):
			continue
		if test is not None and not test(p):
			continue
		return p
	return None


def found(key, p, culture):
	pl = GC.getPlayer(MP["p0"])
	c = pl.initCity(p.getX(), p.getY())
	c.setPopulation(30)
	if culture:
		c.setCulture(MP["p0"], culture, True)
	core = T(tname(p) == "TERRAIN_CISLUNAR_SPACE" and "BUILDING_SPACE_COLONY_CISLUNAR" or "BUILDING_SPACE_COLONY_DEEP_SPACE")
	if core >= 0:
		c.changeHasBuilding(core, True)
	MP["taken"].append((p.getX(), p.getY()))
	MP["c"][key] = c.getID()
	note("setup", "%s: %s at (%d,%d) on %s, culture %d" % (key, asc(c.getName()), p.getX(), p.getY(), sh(tname(p)), c.getCulture(MP["p0"])))
	return c


def city(key):
	if not MP["c"].has_key(key):
		return None
	return GC.getPlayer(MP["p0"]).getCity(MP["c"][key])


def route(p):
	r = "ROUTE_ORBITAL_TRAJECTORY"
	if "MAPCATEGORY_SOLAR_SYSTEM" in MP["tcats"].get(tname(p), []):
		r = "ROUTE_SOLAR_TRAJECTORY"
	p.setRouteType(T(r))


def path(a, b):
	"""every plot on a straight path from city a to city b (x first, then y), given a trajectory route"""
	MAP = GC.getMap()
	x, y = a.getX(), a.getY()
	out = []
	while (x, y) != (b.getX(), b.getY()):
		if x != b.getX():
			x += (b.getX() > x) and 1 or -1
		else:
			y += (b.getY() > y) and 1 or -1
		q = MAP.plot(x, y)
		route(q)
		out.append((x, y, sh(tname(q))))
	route(a.plot())
	return out


def grantAll():
	team = GC.getTeam(GC.getPlayer(MP["p0"]).getTeam())
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		if not GC.getTechInfo(i).isDisable() and not team.isHasTech(i):
			team.setHasTech(i, True, MP["p0"], False, False)
			n += 1
	return n


def setupWork():
	MAP = GC.getMap()
	n = grantAll()
	note("setup", "%d technologies granted to player %d" % (n, MP["p0"]))
	pl = GC.getPlayer(MP["p0"])
	for c in pl.cities():
		MP["taken"].append((c.getX(), c.getY()))
	# ---- G5: Lagrange Point over a Space Solar Array, a plain array plot, three workers
	cis = "TERRAIN_CISLUNAR_SPACE"

	def roomy(p):
		return len([q for q in ring(p.getX(), p.getY(), 1, 1) if tname(q) == cis and q.getFeatureType() < 0 and q.getBonusType(-1) < 0]) >= 3
	p = site(cis, roomy)
	W = found("W", p, 50000000)
	qs = [q for q in ring(p.getX(), p.getY(), 1, 1) if tname(q) == cis and q.getFeatureType() < 0 and q.getBonusType(-1) < 0]
	q, q2 = qs[0], qs[1]
	arr = T("IMPROVEMENT_SPACE_SOLAR_ARRAY")
	for z in (q, q2):
		z.setImprovementType(arr)
		route(z)
	q.setBonusType(T("BONUS_HZ_LAGRANGE_POINT"))
	route(p)
	MP["g5"] = (q.getX(), q.getY(), q2.getX(), q2.getY())
	dep = T("BUILD_HZ_LAGRANGE_DEPOT")
	brb = [r[1] for r in MP["rows"] if r[0] == "R9D"]
	onQ = [sh(b) for b in brb if q.canBuild(T(b), MP["p0"], False)]
	onQ2 = [sh(b) for b in brb if q2.canBuild(T(b), MP["p0"], False)]
	check("G5", onQ == ["LAGRANGE_DEPOT"] and not onQ2, "BR builds offered on the Lagrange Point plot (Space Solar Array standing): %s; on the plain array "
		"plot next to it: %s" % (onQ, onQ2 or "none"))
	u = T("UNIT_SOLARSAIL_WORKER")
	for k in xrange(3):
		pl.initUnit(u, p.getX(), p.getY(), UnitAITypes.UNITAI_WORKER, DirectionTypes.DIRECTION_SOUTH)
	note("G5", "%s: Lagrange Point + Space Solar Array + trajectory route at (%d,%d), plain array at (%d,%d), 3 Solarsail workers in the city; the city "
		"has the resource now: %s" % (asc(W.getName()), q.getX(), q.getY(), q2.getX(), q2.getY(), W.hasBonus(T("BONUS_HZ_LAGRANGE_POINT"))))
	# ---- YLD: each BR resource on q3, with and without its improvement
	q3 = qs[2]
	imps = {}
	for r in MP["rows"]:
		if r[0] == "R9I":
			for st in lst(r[3], "structs"):
				imps[st.split(":")[0]] = r[1]
	words = []
	bad_ = []
	for r in MP["br"]:
		q3.setImprovementType(-1)
		q3.setBonusType(T(r[1]))
		y0 = [q3.getYield(k) for k in (0, 1, 2)]
		im = imps.get(r[1])
		y1 = y0
		if im:
			q3.setImprovementType(T(im))
			y1 = [q3.getYield(k) for k in (0, 1, 2)]
		words.append("%s %s -> %s %s" % (sh(r[1]), "/".join([str(v) for v in y0]), sh(im or "-"), "/".join([str(v) for v in y1])))
		if not im or sum(y1) <= sum(y0):
			bad_.append(sh(r[1]))
	q3.setImprovementType(-1)
	q3.setBonusType(-1)
	check("YLD", not bad_, "each BR resource on a cislunar plot of %s (food/production/commerce), alone -> with its improvement: %s" % (asc(W.getName()), "; ".join(words)))
	# ---- G6: Geostationary Arc on a ring-2 plot of a city of culture 0, the plot claimed by another player's city of
	# great culture four plots away (a culture-0 city still owns its two rings - seen in run r9s3_d1)
	MAP = GC.getMap()

	def pairOk(p):
		z = MAP.plot(p.getX() + 2, p.getY())
		e = MAP.plot(p.getX() + 4, p.getY())
		for w in (z, e):
			if w is None or w.getX() < 0 or tname(w) != cis or w.isCity() or w.getOwner() != -1 or w.getFeatureType() >= 0 or w.getBonusType(-1) >= 0:
				return False
		return far((p.getX() + 4, p.getY()), 4)
	pv = site(cis, pairOk)
	r2 = MAP.plot(pv.getX() + 2, pv.getY())
	r2.setBonusType(T("BONUS_HZ_GEOSTATIONARY_ARC"))
	V = found("V", pv, 0)
	iOther = -1
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		if iP != MP["p0"] and GC.getPlayer(iP).isAlive() and GC.getPlayer(iP).getTeam() != GC.getPlayer(MP["p0"]).getTeam():
			iOther = iP
			break
	E = GC.getPlayer(iOther).initCity(pv.getX() + 4, pv.getY())
	E.setCulture(iOther, 50000000, True)
	MP["taken"].append((pv.getX() + 4, pv.getY()))
	MP["g6"] = (r2.getX(), r2.getY())
	MP["g6other"] = (iOther, E.getID())
	note("G6", "%s (culture %d, level %d): Geostationary Arc at its ring-2 plot (%d,%d), owner %d; %s of player %d (culture level %d) at (%d,%d)" % (
		asc(V.getName()), V.getCulture(MP["p0"]), V.getCultureLevel(), r2.getX(), r2.getY(), r2.getOwner(), asc(E.getName()), iOther, E.getCultureLevel(),
		E.getX(), E.getY()))
	# ---- TG: goods made in GA, reaching GB over a trajectory route
	sol = "TERRAIN_INNER_SOLAR_SYSTEM"

	def nearCis(p):
		return len([z for z in ring(p.getX(), p.getY(), 1, 2) if tname(z) == cis]) >= 1
	pb = site(sol, nearCis)
	pa = None
	for z in ring(pb.getX(), pb.getY(), 1, 2) + ring(pb.getX(), pb.getY(), 3, 4):
		if tname(z) == cis and not z.isCity() and z.getOwner() == -1 and z.getFeatureType() < 0 and max(abs(z.getX() - pb.getX()), abs(z.getY() - pb.getY())) >= 3:
			pa = z
			break
	if pa is None:
		bad("TG", "no cislunar plot 3-4 plots from a deep-space site")
		return
	MP["taken"].append((pb.getX(), pb.getY()))
	GA = found("GA", pa, 50000000)
	MP["taken"].remove((pb.getX(), pb.getY()))
	GB = found("GB", pb, 50000000)
	GC_ = found("GC", site(cis), 50000000)
	for t in ("BUILDING_HZ_CARBONYL_REFINERY", "BUILDING_HZ_LIGHTSAIL_FILM_WORKS"):
		GA.changeHasBuilding(T(t), True)
	pth = path(GA, GB)
	note("TG", "%s (cislunar) makes Carbonyl Iron and Lightsail Film (makers active %s / %s); %s (deep space) joined by a trajectory route over %s; %s "
		"(cislunar) not joined" % (asc(GA.getName()), GA.isActiveBuilding(T("BUILDING_HZ_CARBONYL_REFINERY")), GA.isActiveBuilding(T("BUILDING_HZ_LIGHTSAIL_FILM_WORKS")),
		asc(GB.getName()), pth, asc(GC_.getName())))


def g5turn():
	if not MP.get("g5"):
		return
	q = GC.getMap().plot(MP["g5"][0], MP["g5"][1])
	im = q.getImprovementType()
	nm = "-"
	if im >= 0:
		nm = sh(GC.getImprovementInfo(im).getType())
	MP["hist"].append("%d:%s" % (GC.getGame().getGameTurn(), nm))


def brElsewhere():
	"""plots with a BR improvement whose resource is not its own"""
	MAP = GC.getMap()
	own = {}
	for r in MP["rows"]:
		if r[0] == "R9I":
			own[T(r[1])] = [T(st.split(":")[0]) for st in lst(r[3], "structs")]
	wrong = []
	n = 0
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		im = p.getImprovementType()
		if own.has_key(im):
			n += 1
			if p.getBonusType(-1) not in own[im]:
				wrong.append("%s at (%d,%d)" % (sh(GC.getImprovementInfo(im).getType()), p.getX(), p.getY()))
	return n, wrong


def g5end():
	if not MP.get("g5"):
		return
	W = city("W")
	q = GC.getMap().plot(MP["g5"][0], MP["g5"][1])
	q2 = GC.getMap().plot(MP["g5"][2], MP["g5"][3])
	ok_ = q.getImprovementType() == T("IMPROVEMENT_HZ_LAGRANGE_DEPOT")
	check("G5", ok_, "in %d turns the AI's workers turned the Space Solar Array on the Lagrange Point into %s (by turn: %s); the plain array plot holds %s" % (
		MP["turns"], q.getImprovementType() >= 0 and GC.getImprovementInfo(q.getImprovementType()).getType() or "nothing", ", ".join(MP["hist"]),
		q2.getImprovementType() >= 0 and GC.getImprovementInfo(q2.getImprovementType()).getType() or "nothing"))
	check("G5", W.hasBonus(T("BONUS_HZ_LAGRANGE_POINT")), "with the depot and the trajectory route the city has the Lagrange Point: %s (count %d)" % (
		W.hasBonus(T("BONUS_HZ_LAGRANGE_POINT")), W.getNumBonuses(T("BONUS_HZ_LAGRANGE_POINT"))))
	n, wrong = brElsewhere()
	check("G5", not wrong, "%d plots of the map carry a BR improvement; none of them without its own resource %s" % (n, wrong[:6]))


def g6step(st):
	V = city("V")
	if V is None:
		return
	r2 = GC.getMap().plot(MP["g6"][0], MP["g6"][1])
	i = T("BUILDING_HZ_GEOSTATIONARY_POWER_RELAY")
	can = V.canConstruct(i, True, False, False)
	own = r2.getOwner()
	if st == 1:
		MP["g6a"] = (own, can, V.getCultureLevel())
		check("G6", own != MP["p0"] and not can, "the arc's plot is not the city's own (owner %d, culture level %d): the Geostationary Power Relay is "
			"buildable %s" % (own, V.getCultureLevel(), can))
		V.setCulture(MP["p0"], 50000000, True)
		if MP.get("g6other") is not None:
			iO, eid = MP["g6other"]
			E = GC.getPlayer(iO).getCity(eid)
			if E is not None:
				E.setCulture(iO, 0, True)
			r2.setCulture(iO, 0, True)
		if r2.getOwner() != MP["p0"]:
			r2.setOwner(MP["p0"])
		note("G6", "culture given (level %d); the plot's owner now %d" % (V.getCultureLevel(), r2.getOwner()))
	elif st == 2:
		check("G6", own == MP["p0"] and can, "one city turn after the plot became the city's own (owner %d): the Relay is buildable %s" % (own, can))


def tgCheck():
	if not MP["c"].has_key("GA"):
		return
	GA, GB, GC_ = city("GA"), city("GB"), city("GC")
	cap = None		# an Earth city of the test player (the AI founds its first one on turn 0; run r9s3_d1b took a habitat for it)
	for c in GC.getPlayer(MP["p0"]).cities():
		if "MAPCATEGORY_EARTH" in MP["tcats"].get(tname(c.plot()), []):
			cap = c
			break
	if cap is None:
		note("TG", "the test player has no city on Earth - the Earth part is not shown")
	b1, b2 = T("BONUS_HZ_CARBONYL_IRON"), T("BONUS_HZ_LIGHTSAIL_FILM")
	words = []
	for nm, c in (("maker", GA), ("joined deep-space city", GB), ("habitat without a route", GC_), ("Earth city", cap)):
		if c is None:
			continue
		words.append("%s %s: Carbonyl Iron %s, Lightsail Film %s, its plot connected to the maker %s" % (nm, asc(c.getName()), c.hasBonus(b1), c.hasBonus(b2),
			c.plot().isConnectedTo(GA)))
	reg = T("BUILDING_HZ_LIGHTSAIL_REGATTA_CLUB")
	canR = GB.canConstruct(reg, True, False, False)
	check("TG", GA.hasBonus(b1) and GB.hasBonus(b1) and GB.hasBonus(b2) and not GC_.hasBonus(b1), "a good made in one orbital city reaches another joined "
		"by a trajectory route, not one without: %s" % "; ".join(words))
	check("TG", canR, "the deep-space city can build the Lightsail Regatta Club with Lightsail Film from the cislunar city: %s" % canR)


# ------------------------------------------------------------------------------------------------------- driver
def onStart():
	GAME = GC.getGame()
	MP["p0"] = GAME.getActivePlayer()
	MP["t0"] = GAME.getGameTurn()
	readLists()
	MP["base"] = cfg.get("scn_base", "0") == "1"
	log("R9 MAP start: turn %d, map %s (%s), seed run, work %s, baseline %s, %d turns" % (MP["t0"], GC.getMap().getMapScriptName(),
		GC.getWorldInfo(GC.getMap().getWorldSize()).getType(), MP["work"], MP["base"], MP["turns"]))
	run("G3", g3)
	if MP["base"]:
		# the round-8 game without the stage: the map's resources and the glyph widths only (no round-9 Type is asked for)
		run("G2", sweepOnly)
		return
	run("P9", p9start)
	if MP["work"]:
		run("G2", g2)
		run("setup", setupWork)


def onTurn(iTurn):
	if MP["done"] or MP["t0"] is None:
		return
	if MP.get("base"):
		MP["done"] = 1
		run("LOG", pyErrCheck, "LOG")
		summary()
		finish("firmament_map baseline done")
		return
	MP["stage"] += 1
	st = MP["stage"]
	run("P9", p9turn)
	if MP["work"]:
		run("G5", g5turn)
		if st in (1, 2):
			run("G6", g6step, st)
		if st == 1:
			run("TG", tgCheck)
	if iTurn - MP["t0"] >= MP["turns"]:
		MP["done"] = 1
		run("P9", p9end)
		if MP["work"]:
			run("G5", g5end)
		run("LOG", pyErrCheck, "LOG")
		summary()
		finish("firmament_map done")
