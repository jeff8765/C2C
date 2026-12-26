# Scenario for the bench hook (Python 2.4, tabs): round 11 "Grandeur" - BENCH_BRIEF_R11 B1 (load checks of a new game)
# and B2 (data probes, no pictures).  r11-bench, 2026-11-28.  Results: bench\GRANDEUR_TESTS.md, content\r11\BENCH_R11.md.
# Every check is one line "R11 OK <test> ..." / "R11 FAIL <test> ..."; "R11 <test> ..." is information.
#   LOAD  Xml_MissingTypes.log not written at this start; PythonErr.log empty (again at the end)
#   DUMP  the game's own data -> <outdir>\r11_game_dump.tsv (TECH rows for r11tools\techgraph_r11.py, TYPE rows of every
#         kind, unit / building / civic / project details) - compared offline with staging by r11tools\compare_r11.py
#   OPT   the three new civic categories: their display names (Family, Urbanism, Doctrine), 11 civics each, every
#         living player holds the effect-free default (KIN_BAND, ORGANIC_GROWTH, CUSTOMARY_WAR)
#   SWEEP player 0's team gets every enabled technology column by column (1 .. last); after each column the capital
#         (on a coast) is asked, for every round-11 unit, every unit a round-11 merge entry touches, every round-11
#         Earth building, the 26 projects and the Crowdfunding Platform (ruling 29 b): visible / trainable now?
#         -> born / hidden / obsolete columns (r11_sweep.tsv) and the checks:
#           UHIDE  no round-11 unit is hidden by its upgrades in the column where it becomes trainable (upgrade-hiding
#                  rule, CvCity.cpp 2301) - window = columns between born and hidden
#           UEDGE  the 19 merge edges into earlier-pack units: the source is not hidden before its new target is born
#           R29B   the Crowdfunding Platform is constructible in at least one column (else the round-7 re-home of
#                  BUILDING_BLOCKCHAIN_FINANCIAL_SERVICES must be withdrawn)
#   UM    every round-11 unit with FreePromotions gets them when it is created (initUnit)
#   TRAD  each of the 30 capstones gives its tradition (FreePromoTypes) to a unit the tradition is valid for, through
#         the engine's own path for a unit trained in that city (CyCity.addProductionExperience)
#   JB    the AnyonePrereqProject chains: a project cannot be started before anyone has its prerequisite project, and can
#         after (CvPlayer.cpp 7008); in order
#   ALL   every round-11 project visible / creatable at the end; every round-11 Earth building born in some column
# ctl keys: scn_lists (r11_lists.tsv), scn_parts (LOAD,DUMP,OPT,SWEEP,UM,TRAD,JB - default all), scn_every (log a
# progress line every N columns, 20)
# Run (stage on): bench.py run r11b2_data turns=3 timeout=3600 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL autorun=1 "ctl:scenario=<this>"
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "grandeur_lib.py"), globals())
GD = {"rows": [], "done": 0}
CROWD = "BUILDING_HZ_CROWDFUNDING_PLATFORM"
BLOCK = "BUILDING_BLOCKCHAIN_FINANCIAL_SERVICES"


def readLists():
	path = cfg.get("scn_lists", os.path.join(_D, "r11_lists.tsv"))
	out = []
	for line in open(path, "r").readlines():
		parts = line.rstrip("\r\n").split("\t")
		if len(parts) < 3:
			continue
		d = {}
		if len(parts) > 3:
			for kv in parts[3].split(";"):
				if kv.find("=") > 0:
					k, v = kv.split("=", 1)
					d[k] = v
		out.append((parts[0], parts[1], parts[2], d))
	GD["rows"] = out
	return out


def rows(kind):
	return [r for r in GD["rows"] if r[0] == kind]


def lst(d, k):
	return [x for x in d.get(k, "").split(",") if x]


def parts():
	p = cfg.get("scn_parts", "LOAD,DUMP,OPT,SWEEP,UM,TRAD,JB")
	return [x.strip() for x in p.split(",") if x.strip()]


# ------------------------------------------------------------------------------------------------ indexes by Type
_IDX = {}


def kindIndex(kind):
	"""{Type: index} of one info kind, built from the engine's own lists (no getInfoTypeForString of a name that may
	not exist: that would write Xml_MissingTypes.log)"""
	if _IDX.has_key(kind):
		return _IDX[kind]
	num, get = KINDS[kind]
	d = {}
	for i in xrange(getattr(GC, num)()):
		d[getattr(GC, get)(i).getType()] = i
	_IDX[kind] = d
	return d


KINDS = {"tech": ("getNumTechInfos", "getTechInfo"), "building": ("getNumBuildingInfos", "getBuildingInfo"),
	"unit": ("getNumUnitInfos", "getUnitInfo"), "promotion": ("getNumPromotionInfos", "getPromotionInfo"),
	"civic": ("getNumCivicInfos", "getCivicInfo"), "civicoption": ("getNumCivicOptionInfos", "getCivicOptionInfo"),
	"project": ("getNumProjectInfos", "getProjectInfo"), "corporation": ("getNumCorporationInfos", "getCorporationInfo"),
	"bonus": ("getNumBonusInfos", "getBonusInfo"), "improvement": ("getNumImprovementInfos", "getImprovementInfo"),
	"build": ("getNumBuildInfos", "getBuildInfo"), "trigger": ("getNumEventTriggerInfos", "getEventTriggerInfo"),
	"event": ("getNumEventInfos", "getEventInfo"), "concept": ("getNumNewConceptInfos", "getNewConceptInfo"),
	"promotionline": ("getNumPromotionLineInfos", "getPromotionLineInfo")}
LISTKIND = {"X": "tech", "B": "building", "U": "unit", "UM": "unit", "P": "promotion", "PL": "promotionline", "V": "civic",
	"O": "civicoption", "J": "project", "C": "corporation", "R": "bonus", "I": "improvement", "IM": "improvement",
	"D": "build", "T": "trigger", "E": "event", "K": "concept"}


def idx(kind, ty):
	return kindIndex(kind).get(ty, -1)


# --------------------------------------------------------------------------------------------------------- load
def logsAtStart():
	lines, fresh = missingTypes()
	if lines is None:
		note("LOAD", "Xml_MissingTypes.log cannot be read here")
	elif not lines:
		ok("LOAD", "Xml_MissingTypes.log: no file / empty - no type was missing at load")
	elif not fresh:
		ok("LOAD", "Xml_MissingTypes.log is older than this run (a left-over, %d lines): no type was missing at load" % len(lines))
	else:
		bad("LOAD", "Xml_MissingTypes.log was written during this game start: %d lines %s" % (len(lines), [l[:140] for l in lines[:8]]))
	pyErrCheck("LOAD")


# --------------------------------------------------------------------------------------------------------- dump
def dumpAll():
	out = []
	t0 = time.clock()
	nt = GC.getNumTechInfos()
	for i in xrange(nt):
		ti = GC.getTechInfo(i)
		out.append("TECH\t%s\t%d\t%d\t%s\t%d\t%d\t%s\t%s" % (ti.getType(), ti.getGridX(), ti.getGridY(), eraType(ti.getEra()),
			int(ti.isDisable()), int(ti.isGlobal()), ",".join([ttype(j) for j in orList(i)]), ",".join([ttype(j) for j in andList(i)])))
	for kind in KINDS.keys():
		num, get = KINDS[kind]
		n = getattr(GC, num)()
		for i in xrange(n):
			info = getattr(GC, get)(i)
			try:
				txt = isText(info.getDescription())
			except:
				txt = False
			out.append("TYPE\t%s\t%s\t%d\t%d" % (kind, info.getType(), i, int(txt)))
		out.append("COUNT\t%s\t%d" % (kind, n))
	# details of the listed items
	want = {}
	for r in GD["rows"]:
		want[(LISTKIND.get(r[0]), r[1])] = 1
	nPromo = GC.getNumPromotionInfos()
	for (kind, ty) in want.keys():
		if kind is None:
			continue
		i = kindIndex(kind).get(ty, -1)
		if i < 0:
			continue
		if kind == "unit":
			u = GC.getUnitInfo(i)
			ups = [GC.getUnitInfo(u.getUnitUpgrade(k)).getType() for k in xrange(u.getNumUnitUpgrades())]
			fps = [GC.getPromotionInfo(p).getType() for p in xrange(nPromo) if u.getFreePromotions(p)]
			bl = []
			for b in rows("D"):
				ib = idx("build", b[1])
				if ib >= 0 and u.hasBuild(BuildTypes(ib)):
					bl.append(b[1])
			out.append("UNIT\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%d\t%d" % (ty, ttype(u.getPrereqAndTech()), ",".join([ttype(int(t)) for t in u.getPrereqAndTechs()]),
				ttype(u.getObsoleteTech()), ",".join(ups), ",".join(fps), ",".join(bl), u.getDomainType(), u.getProductionCost()))
		elif kind == "building":
			b = GC.getBuildingInfo(i)
			try:
				fpt = ",".join([GC.getPromotionInfo(int(getattr(x, "ePromotion", x))).getType() for x in b.getFreePromoTypes()])
			except:
				fpt = "?"
			out.append("BLD\t%s\t%s\t%s\t%d\t%d\t%d\t%s\t%d" % (ty, ttype(b.getPrereqAndTech()), ttype(b.getObsoleteTech()), b.getMaxGlobalInstances(),
				b.getMaxPlayerInstances(), int(b.isWater()), fpt, b.getProductionCost()))
		elif kind == "civic":
			c = GC.getCivicInfo(i)
			out.append("CIVIC\t%s\t%s\t%s" % (ty, otype(c.getCivicOptionType()), ttype(c.getTechPrereq())))
		elif kind == "civicoption":
			out.append("OPTION\t%s\t%s" % (ty, flat(GC.getCivicOptionInfo(i).getDescription())))
		elif kind == "project":
			p = GC.getProjectInfo(i)
			out.append("PROJECT\t%s\t%s\t%d" % (ty, ttype(p.getTechPrereq()), p.getMaxGlobalInstances()))
		elif kind == "promotion":
			p = GC.getPromotionInfo(i)
			out.append("PROMO\t%s\t%s" % (ty, ttype(p.getTechPrereq())))
		elif kind == "corporation":
			c = GC.getCorporationInfo(i)
			out.append("CORP\t%s\t%s" % (ty, ttype(c.getTechPrereq())))
		elif kind == "bonus":
			bi = GC.getBonusInfo(i)
			out.append("BONUS\t%s\t%s\t%s" % (ty, ttype(bi.getTechReveal()), ttype(bi.getTechCityTrade())))
	p = wfile("r11_game_dump.tsv", out)
	ok("DUMP", "%d rows in %.1f s -> %s" % (len(out), time.clock() - t0, p))
	# the listed Types: present?
	miss = {}
	nAll = 0
	for r in GD["rows"]:
		kind = LISTKIND.get(r[0])
		if kind is None:
			continue
		nAll += 1
		if kindIndex(kind).get(r[1], -1) < 0:
			miss.setdefault(r[0], []).append(r[1])
	nMiss = 0
	for k in miss.keys():
		nMiss += len(miss[k])
	check("TYPES", nMiss == 0, "%d listed round-11 Types (lists rows X B U UM P PL V O J C R I IM D T E K): %d missing %s" % (
		nAll, nMiss, ["%s %d %s" % (k, len(v), v[:4]) for k, v in miss.items()]))


# ---------------------------------------------------------------------------------------------- civic categories
def options():
	want = {"CIVICOPTION_HZ_FAMILY": u"Family", "CIVICOPTION_HZ_CITIES": u"Urbanism", "CIVICOPTION_HZ_DOCTRINE": u"Doctrine"}
	for oty in want.keys():
		o = idx("civicoption", oty)
		if o < 0:
			bad("OPT", "%s does not exist" % oty)
			continue
		d = GC.getCivicOptionInfo(o).getDescription()
		n = len([1 for c in xrange(GC.getNumCivicInfos()) if GC.getCivicInfo(c).getCivicOptionType() == o])
		check("OPT", d == want[oty] and n == 11, "%s (index %d) is displayed %r (want %r), %d civics (want 11)" % (oty, o, asc(d), asc(want[oty]), n))
	if idx("civicoption", "CIVICOPTION_HZ_FAMILY") >= 0:
		defaultsHeld("OPT")
	check("OPT", GC.getNumCivicOptionInfos() == 21, "civic categories in the game: %d (want 21 = 18 + 3)" % GC.getNumCivicOptionInfos())


# ------------------------------------------------------------------------------------------------------- sweep
def coastalCapital(pl, iPlayer):
	"""player 0's capital on a coastal Earth plot (a new one if the start has none)"""
	MAP = GC.getMap()
	c = pl.getCapitalCity()
	if c is not None and c.isCoastal(10):
		return c
	avoid = startCities()
	good = ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH")
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.isWater() or p.isCity() or p.isPeak() or p.getOwner() != -1 or p.getBonusType(-1) >= 0:
			continue
		if GC.getTerrainInfo(p.getTerrainType()).getType() not in good:
			continue
		if not p.isCoastal():
			continue
		far = True
		for a in avoid:
			if dist(a, (p.getX(), p.getY())) < 4:
				far = False
				break
		if not far:
			continue
		nc = newCity(pl, iPlayer, p.getX(), p.getY(), 12, True)
		note("SWEEP", "coastal test capital founded at (%d, %d): %s" % (p.getX(), p.getY(), asc(nc.getName())))
		return nc
	return c


def sweep():
	G = GC.getGame()
	iPlayer = 0
	pl = GC.getPlayer(iPlayer)
	team = GC.getTeam(pl.getTeam())
	city = coastalCapital(pl, iPlayer)
	if city is None:
		bad("SWEEP", "no capital for player 0 - sweep not run")
		return None
	city.setPopulation(30)
	city.changePowerCount(1)		# power (bPrereqPower buildings, e.g. the Crowdfunding Platform)
	note("SWEEP", "test city %s at (%d, %d), coastal %s, population %d" % (asc(city.getName()), city.getX(), city.getY(), city.isCoastal(10), city.getPopulation()))
	# what is asked
	units = {}
	for r in rows("U"):
		u = idx("unit", r[1])
		if u >= 0 and not r[3].get("space"):
			units[r[1]] = u
	edgeSrc = {}
	for r in rows("UM"):
		if lst(r[3], "up"):
			u = idx("unit", r[1])
			if u >= 0:
				units[r[1]] = u
				edgeSrc[r[1]] = lst(r[3], "up")
	if cfg.get("scn_allunits", "1") == "1":
		# every unit of the game too: r11_sweep.tsv then lets r11tools\sweepcmp_r11.py compare the stage with the game
		# without it (a unit hidden in its birth column, or never visible, that was not so before)
		for u in xrange(GC.getNumUnitInfos()):
			uty = GC.getUnitInfo(u).getType()
			if not units.has_key(uty):
				units[uty] = u
	blds = {}
	for r in rows("B"):
		b = idx("building", r[1])
		if b >= 0 and not r[3].get("space"):
			blds[r[1]] = b
	for ty in (CROWD, BLOCK):
		b = idx("building", ty)
		if b >= 0:
			blds[ty] = b
	projs = {}
	for r in rows("J"):
		j = idx("project", r[1])
		if j >= 0:
			projs[r[1]] = j
	# columns
	byCol = {}
	last = 0
	for i in xrange(GC.getNumTechInfos()):
		ti = GC.getTechInfo(i)
		if ti.isDisable() or ti.getType() == "TECH_DUMMY":
			continue
		x = ti.getGridX()
		byCol.setdefault(x, []).append(i)
		if x > last:
			last = x
	st = {}
	for ty in units.keys():
		st[("U", ty)] = {"born": None, "hidden": None, "gone": None, "full": None}
	for ty in blds.keys():
		st[("B", ty)] = {"born": None, "gone": None, "full": None, "cols": []}
	for ty in projs.keys():
		st[("J", ty)] = {"born": None, "gone": None, "full": None}
	t0 = time.clock()
	nTech = 0
	every = cfgInt("scn_every", 20)
	for col in xrange(0, last + 1):
		for i in byCol.get(col, []):
			if not team.isHasTech(i):
				team.setHasTech(i, True, iPlayer, False, False)
				nTech += 1
		for ty in units.keys():
			u = units[ty]
			s = st[("U", ty)]
			vis = city.canTrain(UnitTypes(u), False, True, True, True)
			shown = city.canTrain(UnitTypes(u), False, True, True, False)
			full = city.canTrain(UnitTypes(u), False, False, True, False)
			if vis and s["born"] is None:
				s["born"] = col
			if s["born"] is not None and s["hidden"] is None and vis and not shown:
				s["hidden"] = col
			if s["born"] is not None and s["gone"] is None and not vis:
				s["gone"] = col
			if full and s["full"] is None:
				s["full"] = col
		for ty in blds.keys():
			b = blds[ty]
			s = st[("B", ty)]
			vis = city.canConstruct(b, False, True, False)
			full = city.canConstruct(b, False, False, True)
			if vis and s["born"] is None:
				s["born"] = col
			if s["born"] is not None and s["gone"] is None and not vis:
				s["gone"] = col
			if full and s["full"] is None:
				s["full"] = col
			if ty in (CROWD, BLOCK) and (vis or full):
				s["cols"].append("%d%s" % (col, ["v", "V"][int(full)]))
			if ty == CROWD and full and not s.has_key("repl") and blds.has_key(BLOCK):
				# ruling 29 b: the same city WITH its replacement (CvCity.cpp 2956: a replaced building cannot be built)
				city.changeHasBuilding(blds[BLOCK], True)
				s["repl"] = (col, city.canConstruct(b, False, False, True))
				city.changeHasBuilding(blds[BLOCK], False)
		for ty in projs.keys():
			j = projs[ty]
			s = st[("J", ty)]
			vis = city.canCreate(j, False, True)
			full = city.canCreate(j, False, False)
			if vis and s["born"] is None:
				s["born"] = col
			if s["born"] is not None and s["gone"] is None and not vis:
				s["gone"] = col
			if full and s["full"] is None:
				s["full"] = col
		if every > 0 and col % every == 0:
			note("SWEEP", "column %d done: %d technologies granted so far, %.1f s" % (col, nTech, time.clock() - t0))
	note("SWEEP", "all %d columns: %d technologies granted in %.1f s (team has %d)" % (last, nTech, time.clock() - t0, techCounts(pl.getTeam())[0]))
	# results
	out = []
	for (k, ty) in st.keys():
		s = st[(k, ty)]
		out.append("%s\t%s\t%s\t%s\t%s\t%s\t%s" % (k, ty, s.get("born"), s.get("hidden"), s.get("gone"), s.get("full"), ",".join(s.get("cols", []))))
	out.sort()
	wfile("r11_sweep.tsv", ["kind\tType\tborn\thidden\tgone\tfull\tcols"] + out)
	techCol = {}
	for i in xrange(GC.getNumTechInfos()):
		techCol[GC.getTechInfo(i).getType()] = GC.getTechInfo(i).getGridX()
	# UHIDE: no round-11 unit hidden in its birth column; the window of each
	atBirth = []
	never = []
	wins = []
	for r in rows("U"):
		ty = r[1]
		if not st.has_key(("U", ty)):
			continue
		s = st[("U", ty)]
		if s["born"] is None:
			never.append(ty)
			continue
		if s["hidden"] is not None and s["hidden"] <= s["born"]:
			atBirth.append("%s (born %d, hidden %d)" % (ty, s["born"], s["hidden"]))
		end = s["hidden"]
		if end is None or (s["gone"] is not None and s["gone"] < end):
			end = s["gone"]
		if end is not None:
			wins.append((end - s["born"], ty))
	wins.sort()
	check("UHIDE", not atBirth, "%d round-11 Earth units asked: none hidden by its upgrades in the column it is born %s" % (
		len([r for r in rows("U") if st.has_key(("U", r[1]))]), atBirth[:10]))
	check("UHIDE", not never, "every round-11 Earth unit is visible in the build list in some column (never: %d %s)" % (len(never), never[:12]))
	allAt = [ty for (k, ty) in st.keys() if k == "U" and st[(k, ty)]["born"] is not None and st[(k, ty)]["hidden"] is not None and st[(k, ty)]["hidden"] <= st[(k, ty)]["born"]]
	note("UHIDE", "all units of the game asked: %d; hidden in their birth column: %d %s" % (len([1 for (k, ty) in st.keys() if k == "U"]), len(allAt), allAt[:20]))
	note("UHIDE", "shortest windows (columns from born to hidden / obsolete): %s" % ", ".join(["%s %d" % (t, w) for w, t in wins[:12]]))
	# UEDGE: the merge edges.  A unit is hidden only while ALL its upgrade targets are available (CvCity.cpp 2026-2130),
	# so a new edge can only DELAY the hiding of a unit that has other targets; it can hide a unit only when the new
	# target is its ONLY upgrade.  Those sources are listed (born / hidden / the new target's birth); a FAIL is a source
	# that is never trainable (hidden in its birth column).
	never2 = []
	only = []
	for ty in edgeSrc.keys():
		s = st[("U", ty)]
		u = units[ty]
		ui = GC.getUnitInfo(u)
		allT = [GC.getUnitInfo(ui.getUnitUpgrade(k)).getType() for k in xrange(ui.getNumUnitUpgrades())]
		old = [x for x in allT if x not in edgeSrc[ty]]
		nb = [st[("U", t2)]["born"] for t2 in edgeSrc[ty] if st.has_key(("U", t2))]
		if s["born"] is not None and s["hidden"] is not None and s["hidden"] <= s["born"]:
			never2.append("%s born %d hidden %d" % (ty, s["born"], s["hidden"]))
		if not old:
			only.append("%s (born %s, hidden %s, new target %s born %s)" % (ty, s["born"], s["hidden"], ",".join(edgeSrc[ty]), nb))
	pk = [r[1] for r in rows("UM") if r[3].get("pack") and lst(r[3], "up")]
	check("UEDGE", not never2, "%d merge-edge sources (%d into earlier-pack units): none hidden in its birth column %s" % (len(edgeSrc), len(pk), never2[:10]))
	note("UEDGE", "sources whose ONLY upgrade is a new round-11 target (hidden once it is trainable - by design, roles checked by the unit reviews): %d: %s" % (len(only), "; ".join(only)))
	info = ["%s born %s hidden %s" % (ty, st[("U", ty)]["born"], st[("U", ty)]["hidden"]) for ty in pk if st.has_key(("U", ty))]
	note("UEDGE", "the earlier-pack sources: %s" % "; ".join(info))	# R29B
	if st.has_key(("B", CROWD)):
		sc = st[("B", CROWD)]
		sb = st.get(("B", BLOCK), {})
		bc = GC.getBuildingInfo(blds[CROWD])
		check("R29B", sc["full"] is not None, "%s (tech %s column %s, obsolete %s column %s): columns %s (v visible, V constructible in a powered city without its replacement); with %s in the city: %s; %s visible from column %s, constructible from %s" % (
			CROWD, ttype(bc.getPrereqAndTech()), techCol.get(ttype(bc.getPrereqAndTech())), ttype(bc.getObsoleteTech()), techCol.get(ttype(bc.getObsoleteTech())),
			",".join(sc["cols"][:40]) or "NONE", BLOCK, sc.get("repl", "not tested"), BLOCK, sb.get("born"), sb.get("full")))
	else:
		note("R29B", "%s does not exist in this game" % CROWD)
	# ALL: buildings and projects
	nb = [r[1] for r in rows("B") if st.has_key(("B", r[1])) and st[("B", r[1])]["born"] is None]
	check("ALLB", not nb, "%d round-11 Earth buildings: visible in some column (never: %d %s)" % (
		len([r for r in rows("B") if st.has_key(("B", r[1]))]), len(nb), nb[:15]))
	nj = [r[1] for r in rows("J") if st.has_key(("J", r[1])) and st[("J", r[1])]["born"] is None]
	check("ALLJ", not nj, "%d round-11 projects: visible in some column (never: %d %s)" % (len(projs), len(nj), nj))
	return city


# --------------------------------------------------------------------------------------------- free promotions
def umPromos(city):
	pl = GC.getPlayer(city.getOwner())
	n = 0
	wrong = []
	for r in rows("U"):
		fps = lst(r[3], "fp")
		u = idx("unit", r[1])
		if not fps or u < 0:
			continue
		unit = pl.initUnit(u, city.getX(), city.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
		if unit is None:
			wrong.append("%s: initUnit failed" % r[1])
			continue
		n += 1
		lack = [p for p in fps if idx("promotion", p) < 0 or not unit.isHasPromotion(idx("promotion", p))]
		if lack:
			wrong.append("%s lacks %s" % (r[1], lack))
		unit.kill(False, -1)
	check("UM", not wrong, "%d round-11 units with FreePromotions created: every one holds all of its free promotions %s" % (n, wrong[:10]))
	# control: the same promotions as free promotions of a CORE unit - does the engine keep them there?
	lacking = {}
	for w in wrong:
		if w.find(" lacks ") > 0:
			for p in eval(w.split(" lacks ")[1]):
				lacking[p] = 1
	ctl = []
	for p in lacking.keys():
		ip = idx("promotion", p)
		for iU in xrange(GC.getNumUnitInfos()):
			ui = GC.getUnitInfo(iU)
			if ui.getType().find("_HZ_") < 0 and ui.getFreePromotions(ip):
				unit = pl.initUnit(iU, city.getX(), city.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
				if unit is not None:
					ctl.append("%s on core %s: %s" % (p, ui.getType(), unit.isHasPromotion(ip)))
					unit.kill(False, -1)
				break
	if ctl:
		note("UM", "control - the lacking promotions as free promotions of a core unit (False = the engine drops them there too): %s" % "; ".join(ctl))


def traditions(city):
	pl = GC.getPlayer(city.getOwner())
	got = []
	wrong = []
	for r in rows("B"):
		if not r[3].get("cap"):
			continue
		b = idx("building", r[1])
		promos = lst(r[3], "fpt")
		if b < 0 or not promos:
			wrong.append("%s: building %d, FreePromoTypes %s" % (r[1], b, promos))
			continue
		p = idx("promotion", promos[0])
		if p < 0:
			wrong.append("%s: promotion %s does not exist" % (r[1], promos[0]))
			continue
		had = city.hasBuilding(b)
		if not had:
			city.changeHasBuilding(b, True)
		# a unit the tradition is valid for: the first unit type whose new unit says isPromotionValid
		combats = []
		pr = [x for x in rows("P") if x[1] == promos[0]]
		if pr:
			combats = lst(pr[0][3], "combats")
		tried = 0
		done = None
		for iU in xrange(GC.getNumUnitInfos()):
			ui = GC.getUnitInfo(iU)
			if ui.getProductionCost() <= 0 or ui.getUnitCombatType() < 0:
				continue
			if combats and GC.getUnitCombatInfo(ui.getUnitCombatType()).getType() not in combats:
				continue
			if ui.getDomainType() == DomainTypes.DOMAIN_SEA and not city.isCoastal(10):
				continue
			unit = pl.initUnit(iU, city.getX(), city.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
			if unit is None:
				continue
			tried += 1
			if not unit.isHasPromotion(p):
				# the engine's path for a unit trained here (CvCity::addProductionExperience ->
				# assignPromotionsFromBuildingChecked: canAcquirePromotion(Promote | ForFree), CvCity.cpp 3278 / 23239)
				city.addProductionExperience(unit, False)
				if unit.isHasPromotion(p):
					done = (ui.getType(), True)
					unit.kill(False, -1)
					break
			unit.kill(False, -1)
			if tried >= 40:
				break
		if not had:
			city.changeHasBuilding(b, False)
		if done is None:
			wrong.append("%s: none of %d units of its combat classes %s trained there got %s" % (r[1], tried, combats, promos[0]))
		elif not done[1]:
			wrong.append("%s: %s trained there did NOT get %s" % (r[1], done[0], promos[0]))
		else:
			got.append("%s->%s" % (r[1].replace("BUILDING_HZ_CAPSTONE_", ""), done[0].replace("UNIT_", "")))
	check("TRAD", not wrong and len(got) == 30, "capstones giving their tradition to a unit trained in the city: %d of 30 %s; %s" % (len(got), wrong[:8], ", ".join(got)))


def chains(city):
	G = GC.getGame()
	team = GC.getTeam(city.getTeam())
	res = []
	wrong = []
	for r in rows("J"):
		pre = r[3].get("anyone")
		if not pre:
			continue
		j = idx("project", r[1])
		q = idx("project", pre)
		if j < 0 or q < 0:
			wrong.append("%s / %s missing" % (r[1], pre))
			continue
		n0 = G.getProjectCreatedCount(q)
		before = city.canCreate(j, False, False)
		team.changeProjectCount(q, 1)
		n1 = G.getProjectCreatedCount(q)
		after = city.canCreate(j, False, False)
		res.append("%s: before %s (prereq created %d) after %s (created %d)" % (r[1].replace("PROJECT_HZ_", ""), before, n0, after, n1))
		if (n0 == 0 and before) or not after:
			wrong.append(res[-1])
	check("JB", not wrong and len(res) == 3, "AnyonePrereqProject chains: %s %s" % ("; ".join(res), wrong))


# --------------------------------------------------------------------------------------------------------- run
def onStart():
	try:
		readLists()
		note("START", "lists: %d rows from %s" % (len(GD["rows"]), cfg.get("scn_lists", "r11_lists.tsv")))
	except:
		fail("grandeur_data lists")
		finish("no lists")
		return
	p = parts()
	if "LOAD" in p:
		run("LOAD", logsAtStart)
	if "DUMP" in p:
		run("DUMP", dumpAll)
	if "OPT" in p:
		run("OPT", options)
	city = None
	if "SWEEP" in p:
		city = run("SWEEP", sweep)
	if city is None:
		pl = GC.getPlayer(0)
		city = coastalCapital(pl, 0)
	if city is not None:
		if "UM" in p:
			run("UM", umPromos, city)
		if "TRAD" in p:
			run("TRAD", traditions, city)
		if "JB" in p:
			run("JB", chains, city)
	run("LOAD", pyErrCheck, "END")
	summary()
	log("R11 DATA DONE")
	finish("grandeur_data")
