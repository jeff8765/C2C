# Scenario for the bench hook (Python 2.4): round 9 "Firmament" in a COPY of the player's save - Stage 4 of
# content\r9\BENCH_BRIEF_R9.md.  Run with ab.py and "stop=^R9 SAVE DONE".  Results: bench\FIRMAMENT_TESTS.md.
# Lines "R9 OK" / "R9 FAIL" / "R9"; files in the run folder.
#   scn_mode=survey   the active player (player 0, on AI autoplay) counts as human for the two questions
#                     (HzFirmament.setTestMode / HzTapestry.setTestMode), scn_r7 = 1: round 7's question answered with
#                     choice 1, 2: with choice 2 ("the maps are full enough"); the AI takes choice 1 of round 9's
#                     question when it comes.  At load: what the player's orbital cities can reach (BZ's four lines,
#                     BR's resources: surveyReport); every turn: who got which question, BR / TR counts; after the
#                     placement: where every first copy landed, totals, P6 (buildings offered the turn after);
#                     scn_goods=1: a Carbonyl Refinery put into one orbital city - which of player 0's cities have the
#                     good a turn later (Earth / orbital); every scn_every turns: BR counts, round-9 buildings built /
#                     in production per player; scn_turns game turns, then the plots of player 0 (plots_end.tsv) and
#                     "R9 SAVE DONE"; scn_savefile + scn_savek: the game saved k turns after the load, then the end
#   scn_mode=reload   a save of the survey mode loaded: every BR copy of scn_ref (br_after.tsv of that run) still there
# Player 0's automated units are kept (run with ctl:killhuman=auto); player 0 stays on AI autoplay.
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "firmament_lib.py"), globals())
SV = {"mode": cfg.get("scn_mode", "survey"), "turns": cfgInt("scn_turns", 10), "every": cfgInt("scn_every", 10), "r7": cfgInt("scn_r7", 1),
	"t0": None, "done": 0, "seen": [], "placedTurn": None, "asked": [], "p6": None, "goods": None, "built": {}, "savek": cfgInt("scn_savek", 0)}
CAT = {}
HABITAT = ("IMPROVEMENT_HZ_HABITAT_OUTPOST", "IMPROVEMENT_HZ_HABITAT_CLUSTER", "IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO", "IMPROVEMENT_HZ_MIRROR_SWARM")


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
	SV["rows"] = rows
	for r in rows:
		if r[0] == "M":
			CAT[r[1]] = [x for x in r[3].get("cats", "").split(",") if x]
	SV["br"] = [T(r[1]) for r in rows if r[0] == "R9R" and r[2] == "BR"]
	SV["brb"] = dict([(T(r[1]), r) for r in rows if r[0] == "B" and r[2] == "BR"])
	SV["r9b"] = dict([(T(r[1]), r[2]) for r in rows if r[0] == "B"])


def lst(d, k):
	return [x for x in d.get(k, "").split(",") if x]


def sh(s):
	for p in ("BONUS_HZ_", "BUILDING_HZ_", "IMPROVEMENT_HZ_", "TERRAIN_", "FEATURE_", "IMPROVEMENT_", "BONUS_"):
		if s.startswith(p):
			return s[len(p):]
	return s


def tn(p):
	return GC.getTerrainInfo(p.getTerrainType()).getType()


def cats(p):
	return CAT.get(tn(p), [])


def isOrbital(c):
	cs = cats(c.plot())
	return "MAPCATEGORY_CISLUNAR" in cs or ("MAPCATEGORY_SOLAR_SYSTEM" in cs and len(cs) == 1)


def radius(c):
	n = 21
	for i in xrange(21, 37):
		q = c.getCityIndexPlot(i)
		if q is not None and q.getX() >= 0 and c.isWorkingPlot(q):		# CyCity.isWorkingPlot takes a CyPlot (not an index)
			n = 37
			break
	out = []
	for i in xrange(1, n):
		q = c.getCityIndexPlot(i)
		if q is not None and q.getX() >= 0:
			out.append(q)
	return out


def counts(ids):
	MAP = GC.getMap()
	return [MAP.getNumBonuses(b) for b in ids]


def trTypes():
	return [T(r) for r in ("BONUS_HZ_SALT_PANS",) if T(r) >= 0]


# ------------------------------------------------------------------------------------------------- at load: reach
def reach():
	pl = GC.getPlayer(0)
	orb = [c for c in pl.cities() if isOrbital(c)]
	byCat = {}
	for c in pl.cities():
		k = ",".join([sh(x).replace("MAPCATEGORY_", "") for x in cats(c.plot())]) or "?"
		byCat[k] = byCat.get(k, 0) + 1
	note("REACH", "player 0: %d cities by the categories of their plots: %s; orbital (free-flying habitat) %d" % (pl.getNumCities(), sorted(byCat.items()), len(orb)))
	lines = {"near-Earth (cislunar city)": 0, "sunward (inner solar system in the radius)": 0, "the belt and the giants (outer terrain / asteroids / ring / small moon)": 0,
		"the far dark (transneptunian / Oort / sednoid)": 0}
	ti = dict([(T(t), 1) for t in ("TERRAIN_INNER_SOLAR_SYSTEM",)])
	to = dict([(T(t), 1) for t in ("TERRAIN_OUTER_SOLAR_SYSTEM",)])
	tt = dict([(T(t), 1) for t in ("TERRAIN_TRANSNEPTUNIAN_SPACE",)])
	fo = dict([(T(f), 1) for f in ("FEATURE_ASTEROIDS", "FEATURE_PLANETARY_RING", "FEATURE_SMALL_MOON")])
	ft = dict([(T(f), 1) for f in ("FEATURE_OORT_CLOUD", "FEATURE_SEDNOID")])
	for c in orb:
		cs = cats(c.plot())
		rr = radius(c)
		if "MAPCATEGORY_CISLUNAR" in cs:
			lines["near-Earth (cislunar city)"] += 1
		if "MAPCATEGORY_SOLAR_SYSTEM" in cs:
			if [q for q in rr if ti.has_key(q.getTerrainType())] or ti.has_key(c.plot().getTerrainType()):
				lines["sunward (inner solar system in the radius)"] += 1
			if [q for q in rr if to.has_key(q.getTerrainType()) or fo.has_key(q.getFeatureType())]:
				lines["the belt and the giants (outer terrain / asteroids / ring / small moon)"] += 1
			if [q for q in rr if tt.has_key(q.getTerrainType()) or ft.has_key(q.getFeatureType())]:
				lines["the far dark (transneptunian / Oort / sednoid)"] += 1
	note("REACH", "BZ's four lines - orbital cities of player 0 whose plot / radius meets the gate: %s" % "; ".join(["%s %d" % kv for kv in lines.items()]))
	# every player
	allOrb = 0
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		p = GC.getPlayer(iP)
		if p.isAlive():
			allOrb += len([c for c in p.cities() if isOrbital(c)])
	note("REACH", "orbital cities of all players: %d" % allOrb)
	try:
		import HzFirmament
		rows = HzFirmament.surveyReport()
		note("REACH", "BR's resources (HzFirmament.surveyReport: Type, copies, plots that can have it, unimproved / improved candidates, orbital "
			"cities - any player - with such a plot in the radius): %s" % "; ".join(["%s %d %d %d/%d %d" % (sh(r[0]), r[1], r[2], r[3], r[4], r[5]) for r in rows]))
		SV["report"] = dict([(r[0], r) for r in rows])
	except:
		fail("surveyReport")


def reachBR():
	"""per BR resource: the orbital cities (any player) with a plot of one of its terrains (no city, no feature) in the
	radius - read here, not through HzFirmament (whose _cityPlots fails in this engine, see FIRMAMENT_TESTS.md)"""
	terr = {}
	for r in SV["rows"]:
		if r[0] == "R9R" and r[2] == "BR":
			terr[T(r[1])] = dict([(T(t), 1) for t in lst(r[3], "terr")])
	orb = []
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(iP)
		if pl.isAlive():
			orb += [c for c in pl.cities() if isOrbital(c)]
	words = []
	for b in SV["br"]:
		n = 0
		for c in orb:
			if [q for q in radius(c) if terr[b].has_key(q.getTerrainType()) and not q.isCity() and q.getFeatureType() < 0]:
				n += 1
		words.append("%s %d" % (sh(GC.getBonusInfo(b).getType()), n))
	note("REACH", "BR's resources - orbital cities (any player, %d) with a plot of the resource's terrain in the radius: %s" % (len(orb), ", ".join(words)))


# --------------------------------------------------------------------------------------------- the questions
def asked():
	"""[(player, event)] of the two questions' events occurred"""
	out = []
	evs = []
	for t in ("EVENT_HZ_LODES_SURVEY_1", "EVENT_HZ_LODES_SURVEY_2", "EVENT_HZ_PROSPECTORS_1", "EVENT_HZ_PROSPECTORS_2"):
		if T(t) >= 0:
			evs.append((t, T(t)))
	for iP in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(iP)
		if not pl.isAlive():
			continue
		for nm, e in evs:
			if pl.getEventOccured(e) is not None:
				out.append((iP, sh(nm.replace("EVENT_HZ_", ""))))
	return out


def brPlots():
	MAP = GC.getMap()
	ids = dict([(b, 1) for b in SV["br"]])
	out = []
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		b = p.getBonusType(-1)
		if ids.has_key(b):
			out.append((b, p.getX(), p.getY(), p.getOwner(), p.getImprovementType(), p.getFeatureType(), p.isCity()))
	return out


def nearOrbital(p):
	"""(city, owner) of an orbital city whose radius holds the plot, or None"""
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(iP)
		if not pl.isAlive():
			continue
		for c in pl.cities():
			if not isOrbital(c) or max(abs(c.getX() - p.getX()), abs(c.getY() - p.getY())) > 3:
				continue
			for q in radius(c):
				if q.getX() == p.getX() and q.getY() == p.getY():
					return c
	return None


def placement():
	import HzFirmament as F
	MAP = GC.getMap()
	ps = brPlots()
	per = {}
	for x in ps:
		per[x[0]] = per.get(x[0], 0) + 1
	lines = ["bonus\tx\ty\towner\timprovement\tfeature\tcity\tnear_orbital_city\tcity_owner"]
	first = {}
	if F.surveyLog:
		first = F.surveyLog[-1][7]
	words = []
	bad_ = []
	for b, x, y, o, im, f, isc in ps:
		p = MAP.plot(x, y)
		c = nearOrbital(p)
		lines.append("%s\t%d\t%d\t%d\t%s\t%s\t%d\t%s\t%d" % (GC.getBonusInfo(b).getType(), x, y, o, im >= 0 and GC.getImprovementInfo(im).getType() or "-",
			f >= 0 and GC.getFeatureInfo(f).getType() or "-", int(isc), c and asc(c.getName()) or "-", c and c.getOwner() or -1))
		if isc:
			bad_.append("%s on a city plot (%d,%d)" % (sh(GC.getBonusInfo(b).getType()), x, y))
	wfile("br_after.tsv", lines)
	# the first copy of each resource: from round 9's survey log, else (round 7's placement) the copy nearest a habitat
	rep = SV.get("report", {})
	for b in SV["br"]:
		ty = GC.getBonusInfo(b).getType()
		mine = [x for x in ps if x[0] == b]
		near = [(x, nearOrbital(MAP.plot(x[1], x[2]))) for x in mine]
		nearC = [(x, c) for x, c in near if c is not None]
		r = rep.get(ty)
		reachable = r is not None and r[5] > 0
		fc = first.get(ty)
		where = "-"
		if fc:
			p = MAP.plot(fc[0], fc[1])
			c = nearOrbital(p)
			where = "first copy (%d,%d) owner %d, %s, near %s (player %d)" % (fc[0], fc[1], p.getOwner(), p.getImprovementType() >= 0 and "improved" or "unimproved",
				c and asc(c.getName()) or "NO orbital city", c and c.getOwner() or -1)
		elif nearC:
			x, c = nearC[0]
			where = "a copy at (%d,%d) owner %d in the radius of %s (player %d)" % (x[1], x[2], x[3], asc(c.getName()), c.getOwner())
		words.append("%s: %d copies, %d in an orbital city's radius; %s" % (sh(ty), len(mine), len(nearC), where))
		if reachable and not nearC:
			bad_.append("%s reachable by %d orbital cities but no copy in any orbital radius" % (sh(ty), r[5]))
	tot = len(ps)
	note("PLACE", "BR copies on the map: %d; per resource: %s" % (tot, "; ".join(words)))
	check("PLACE", 24 <= tot <= 38 and not bad_, "%d BR copies in all (prospectors_BR.md: 24-38); every resource an orbital city can reach has a copy in such "
		"a radius; none on a city plot %s" % (tot, bad_[:6]))
	SV["placed"] = ps


def p6():
	"""the turn after the placement: each orbital city with a BR copy on one of its OWN radius plots offers the building"""
	MAP = GC.getMap()
	rawOf = {}
	for i, r in SV["brb"].items():
		for b in lst(r[3], "raw"):
			rawOf[T(b)] = i
	can = []
	no = []
	for b, x, y, o, im, f, isc in SV.get("placed", []):
		p = MAP.plot(x, y)
		c = nearOrbital(p)
		if c is None or p.getOwner() != c.getOwner():
			continue
		i = rawOf.get(b, -1)
		if i < 0 or c.hasBuilding(i):
			continue
		pl = GC.getPlayer(c.getOwner())
		t = GC.getBuildingInfo(i).getPrereqAndTech()
		if t >= 0 and not GC.getTeam(pl.getTeam()).isHasTech(t):
			continue
		cats_ = SV["brb"][i][3].get("cats", "")
		if [k for k in cats(c.plot()) if k in cats_.split(",")] == []:
			continue
		if c.canConstruct(i, True, False, False):
			can.append("%s in %s" % (sh(GC.getBuildingInfo(i).getType()), asc(c.getName())))
		else:
			no.append("%s in %s (player %d)" % (sh(GC.getBuildingInfo(i).getType()), asc(c.getName()), c.getOwner()))
	check("P6", not no, "the turn after the placement, every orbital city with a BR copy on its own plot (the building's technology known, its category "
		"right) offers the building: %d offers %s; refused %s" % (len(can), can[:12], no[:8]))


def goods():
	pl = GC.getPlayer(0)
	orb = [c for c in pl.cities() if isOrbital(c)]
	if not orb:
		note("TG", "player 0 has no orbital city")
		return
	c = orb[0]
	i = T("BUILDING_HZ_CARBONYL_REFINERY")
	c.changeHasBuilding(i, True)
	SV["goods"] = c.getID()
	note("TG", "a Carbonyl Refinery put into %s (orbital, %s); active %s" % (asc(c.getName()), tn(c.plot()), c.isActiveBuilding(i)))


def goodsLater():
	pl = GC.getPlayer(0)
	b = T("BONUS_HZ_CARBONYL_IRON")
	maker = pl.getCity(SV["goods"])
	earth = [c for c in pl.cities() if "MAPCATEGORY_EARTH" in cats(c.plot())]
	orb = [c for c in pl.cities() if isOrbital(c)]
	ids = dict([(c.getID(), 1) for c in earth + orb])
	other = [c for c in pl.cities() if not ids.has_key(c.getID())]
	he = [c for c in earth if c.hasBonus(b)]
	ho = [c for c in orb if c.hasBonus(b)]
	hx = [c for c in other if c.hasBonus(b)]
	note("TG", "a turn later Carbonyl Iron is in the maker %s: %s; in %d of player 0's %d Earth cities, %d of its %d orbital cities, %d of its %d other "
		"(Moon, Mars, Venus ...) cities; Earth cities connected to the maker's plot: %d" % (asc(maker.getName()), maker.hasBonus(b), len(he), len(earth),
		len(ho), len(orb), len(hx), len(other), len([c for c in earth if c.plot().isConnectedTo(maker)])))


def r9status(tag):
	"""round-9 buildings built and in production, per player"""
	parts = []
	tot = 0
	ch = 0
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(iP)
		if not pl.isAlive():
			continue
		nb = 0
		nq = 0
		nc = 0
		for c in pl.cities():
			for i in SV["r9b"].keys():
				if c.hasBuilding(i):
					nb += 1
					if SV["r9b"][i] == "BG":
						nc += 1
			for k in xrange(c.getOrderQueueLength()):
				o = c.getOrderFromQueue(k)
				if o.eOrderType == OrderTypes.ORDER_CONSTRUCT and SV["r9b"].has_key(o.iData1):
					nq += 1
		if nb or nq:
			parts.append("player %d: %d built (charter line %d), %d in production" % (iP, nb, nc, nq))
		tot += nb
		ch += nc
	note("AI9", "%s: round-9 buildings %s" % (tag, "; ".join(parts) or "none built, none in production"))
	return tot


def snapshot(name):
	lines = ["x\ty\tterrain\tfeature\tbonus\timprovement\troute\tcity"]
	MAP = GC.getMap()
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getOwner() != 0:
			continue
		ft = p.getFeatureType()
		bn = p.getBonusType(-1)
		im = p.getImprovementType()
		lines.append("%d\t%d\t%s\t%s\t%s\t%s\t%s\t%d" % (p.getX(), p.getY(), tn(p), ft >= 0 and GC.getFeatureInfo(ft).getType() or "NONE",
			bn >= 0 and GC.getBonusInfo(bn).getType() or "NONE", im >= 0 and GC.getImprovementInfo(im).getType() or "NONE",
			p.getRouteType() >= 0 and GC.getRouteInfo(p.getRouteType()).getType() or "NONE", int(p.isCity())))
	wfile(name, lines)


# ------------------------------------------------------------------------------------------------------ the driver
def watchBuilt(argsList):
	try:
		c, b = argsList[0], int(argsList[1])
		if SV["r9b"].has_key(b):
			SV["built"].setdefault(GC.getGame().getGameTurn(), []).append((c.getOwner(), sh(GC.getBuildingInfo(b).getType())))
	except:
		pass


def onStart():
	GAME = GC.getGame()
	SV["t0"] = GAME.getGameTurn()
	readLists()
	pl = GC.getPlayer(0)
	note("SAVE", "mode %s, game turn %d, player 0: %d cities, human %s, autoplay %d; BR copies %s, round-7 question answered by: %s" % (SV["mode"], SV["t0"],
		pl.getNumCities(), pl.isHuman(), GAME.getAIAutoPlay(0), sum(counts(SV["br"])), asked()))
	run("REACH", reachBR)
	if SV["mode"] == "reload":
		ref = cfg.get("scn_ref", "")
		rows = [l.split("\t") for l in open(ref).read().split("\n")[1:] if l.strip()]
		MAP = GC.getMap()
		miss = [r for r in rows if MAP.plot(int(r[1]), int(r[2])).getBonusType(-1) != T(r[0])]
		check("P5", rows and not miss, "the save reloaded: %d of %d BR copies of br_after.tsv on the same plots %s; BR copies on the map now %d" % (
			len(rows) - len(miss), len(rows), [(r[0], r[1], r[2]) for r in miss[:6]], sum(counts(SV["br"]))))
		run("LOG", pyErrCheck, "LOG")
		summary()
		log("R9 SAVE DONE")
		SV["done"] = 1
		return
	import HzFirmament
	import HzTapestry
	HzFirmament.setTestMode(True)
	HzTapestry.setTestMode(True, SV["r7"] == 2 and 2 or 0)
	note("SAVE", "test switches: round 9 - the active player counts as human; round 7 - the same, choice %d" % SV["r7"])
	run("REACH", reach)
	import CvEventInterface
	CvEventInterface.getEventManager().addEventHandler("buildingBuilt", watchBuilt)
	run("AI9", r9status, "at load")
	run("IMPR", snapshot, "plots_load.tsv")


def onPlayerBegin(iPlayer, iTurn):
	if SV["done"] or SV["t0"] is None:
		return
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if SV["done"] or SV["t0"] is None:
		return
	import HzFirmament as F
	SV["seen"].append(iTurn)
	n = len(SV["seen"])
	a = asked()
	newA = [x for x in a if x not in SV["asked"]]
	SV["asked"] = a
	br = counts(SV["br"])
	note("TURN", "BeginGameTurn %d (+%d): BR copies %d %s; questions answered so far %s (new %s); surveyLog %d; round-9 buildings completed this turn %s" % (
		iTurn, n, sum(br), br, a, newA, len(F.surveyLog), SV["built"].get(iTurn - 1, []) + SV["built"].get(iTurn, [])))
	if SV["placedTurn"] is None and sum(br) > 0:
		SV["placedTurn"] = iTurn
		run("PLACE", placement)
		if cfg.get("scn_goods") == "1":
			run("TG", goods)
	elif SV["placedTurn"] is not None and SV["p6"] is None:
		SV["p6"] = iTurn
		run("P6", p6)
		if SV["goods"] is not None:
			run("TG", goodsLater)
	if SV["every"] and n % SV["every"] == 0:
		run("AI9", r9status, "+%d" % n)
		note("TRICKLE", "+%d turns: BR copies per resource %s (sum %d)" % (n, br, sum(br)))
	if SV["savek"] and n >= SV["savek"] and SV["placedTurn"] is not None and SV["p6"] is not None:
		run("PLACE", placement)
		sp = cfg.get("scn_savefile")
		t0 = time.clock()
		GC.getGame().saveGame(sp)
		note("SAVE", "saved in %.1f s: %s" % (time.clock() - t0, sp))
		finishSave()
		return
	if n >= SV["turns"]:
		finishSave()


def finishSave():
	if SV["done"]:
		return
	SV["done"] = 1
	run("IMPR", snapshot, "plots_end.tsv")
	a = asked()
	r9q = [x for x in a if x[1].startswith("LODES")]
	r9ai = [x for x in r9q if x[0] != 0]
	check("P1", len([x for x in r9q if x[0] == 0]) <= 1 and not r9ai, "after %d turns round 9's question was answered by %s (player 0 at most once, no AI): "
		"%s; round 7's by %s" % (len(SV["seen"]), r9q or "nobody", not r9ai, [x for x in a if not x[1].startswith("LODES")]))
	tb = sum([len(v) for v in SV["built"].values()])
	note("AI9", "round-9 buildings completed in the run, by turn: %s" % sorted(SV["built"].items())[:30])
	run("AI9", r9status, "at the end")
	run("LOG", pyErrCheck, "LOG")
	summary()
	log("R9 SAVE DONE")
