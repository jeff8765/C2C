# Scenario for the bench hook (Python 2.4, runs inside the game): the probe of round 7 "Tapestry" in a NEW game.
# Commands and results: bench\TAPESTRY_TESTS.md.  Every check is one line "R7 OK <test> ..." / "R7 FAIL <test> ...".
#   T1     load: counts, indices, every technology dumped to tech_dump.tsv (prerequisite lists, cell, era, cost - the
#          offline diff against the weave's files is bench\scenarios\tapestry_offline.py t1), texts and help text of
#          every new technology (tech_help.tsv), Xml_MissingTypes.log
#   G0     civics: counts, indices, categories, technologies (civic_dump.tsv), texts, the game's help text (civic_help.tsv)
#   G1     every player holds a civic in every category (the defaults in the two new ones); over the turns
#          canDoCivics follows the civic's technology
#   T3     research by the engine's own code: pushResearch of late technologies queues the new prerequisites; with a
#          research bonus on its palace player 0 (AI) finishes several technologies per turn, new ones among them
#   REACH  a test civilization (one of the pack's own) gives itself every technology canResearch allows, round after
#          round: all enabled technologies are reached, prerequisites first, each era behind its gateway (reach.tsv)
#   G3     that civilization (every technology, two cities) adopts every new civic by script and drops it again: the
#          totals return to the start (civics_g3.tsv, civic_ai.tsv); then a revolution by the real code, and anarchy
#   T4     the screens, without pictures: tech chooser scrolled through the whole tree, pedia pages, civics screen in
#          both display types, Foreign Advisor "Info" - no Python exception.  With scn_shots=1 (a picture run:
#          autorun=0, scn_tests=T4) every step is photographed.
# ctl keys: scn_tests (default all), scn_turns (turns of research to watch, default 8), scn_boost (research bonus,
# default 4000), scn_ntech / scn_nnew / scn_nenabled / scn_noptions / scn_ncivic (expected counts: 1085 / 141 / 965 /
# 17 / 253), scn_civicprefix (which civics G3 tries: default CIVIC_HZ_), scn_g3max, scn_cols (tree columns to visit).
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "tapestry_lib.py"), globals())
CK = {"tests": cfg.get("scn_tests", "T1,G0,G1,T3,REACH,G3,T4").split(","), "done": 0, "walker": -1, "mismatch": [], "t3": [],
	"acqSeen": 0, "t3turn0": None, "anarchy": [], "wchanges": [], "t4err": [], "turnsG1": 0, "boostMode": "palace"}
PREFIX = cfg.get("scn_civicprefix", "CIVIC_HZ_")


def want(t):
	return t in CK["tests"]


# ------------------------------------------------------------------------------------------------------------ T1
def t1():
	n = GC.getNumTechInfos()
	fl = newFlags()
	nNew = numNew()
	check("T1", n == cfgInt("scn_ntech", 1085) and nNew == cfgInt("scn_nnew", 141), "%d tech infos, %d of them TECH_HZ_" % (n, nNew))
	check("T1", T("TECH_CAVE_DWELLING") == 0 and T("TECH_DUMMY") == 942 and T("TECH_KARDASHEV_ASCENSION") == 943, "the core technologies keep "
		"their indices (TECH_CAVE_DWELLING %d, TECH_DUMMY %d, TECH_KARDASHEV_ASCENSION %d - as in the game without the stage)" % (
		T("TECH_CAVE_DWELLING"), T("TECH_DUMMY"), T("TECH_KARDASHEV_ASCENSION")))
	idx = [i for i in xrange(n) if fl[i]]
	check("T1", idx == range(944, 944 + nNew), "the new technologies have the indices 944..%d (appended after the core entries)" % (n - 1))
	nEn = len([1 for i in xrange(n) if not GC.getTechInfo(i).isDisable()])
	check("T1", nEn == cfgInt("scn_nenabled", 965), "%d enabled technologies" % nEn)
	lines = ["index\ttype\tnew\tdisabled\tera\tx\ty\tcost\tor\tand"]
	bads = []
	leads = []
	for i in xrange(n):
		info = GC.getTechInfo(i)
		lo = orList(i)
		la = andList(i)
		for j in lo + la:
			if j < 0 or j >= n:
				bads.append("%s: %d" % (tshort(i), j))
		leads.append([info.getLeadsToTech(k) for k in xrange(info.getNumLeadsToTechs())])
		lines.append("%d\t%s\t%d\t%d\t%s\t%d\t%d\t%d\t%s\t%s" % (i, info.getType(), int(fl[i]), int(info.isDisable()), eraType(info.getEra()),
			info.getGridX(), info.getGridY(), info.getResearchCost(), " ".join([ttype(j) for j in lo]), " ".join([ttype(j) for j in la])))
	wfile("tech_dump.tsv", lines)
	check("T1", not bads, "every prerequisite entry of every technology is a technology (no unresolved name); %d technologies "
		"written to tech_dump.tsv %s" % (n, bads[:8]))
	miss = []
	nPairs = 0
	for i in xrange(n):
		for j in orList(i) + andList(i):
			if 0 <= j < n:
				nPairs += 1
				if i not in leads[j]:
					miss.append("%s -> %s" % (tshort(j), tshort(i)))
	check("T1", not miss, "getLeadsToTech of every prerequisite lists the technology that names it (%d pairs) %s" % (nPairs, miss[:6]))
	# the new technologies: tags a tech needs, texts, the game's own help text
	TM = CyGameTextMgr()
	wrong = []
	out = []
	nErr = 0
	for i in idx:
		info = GC.getTechInfo(i)
		ty = info.getType()
		w = []
		if not isText(info.getDescription()):
			w.append("name")
		if not isText(info.getCivilopedia()):
			w.append("pedia text")
		if not isText(info.getQuote()):
			w.append("quote")
		if not info.getButton():
			w.append("button")
		if not info.getSound():
			w.append("sound")
		if info.getAdvisorType() < 0:
			w.append("advisor")
		if info.getEra() < 0 or info.getResearchCost() < 1 or info.getGridX() < 1 or info.getGridY() not in (1, 3, 5, 7, 9, 11, 13, 15, 17, 19):
			w.append("era / cost / cell")
		if not info.isTrade():
			w.append("bTrade")
		try:
			txt = TM.getTechHelp(i, True, False, False, False, -1)
			if txt.find(u"TXT_KEY") >= 0:
				w.append("raw key in the help text")
			out.append((u"tech\t%s\t%s\t%s" % (ty, info.getDescription(), txt.replace(u"\r", u"").replace(u"\n", u"\\n"))).encode("utf-8"))
		except:
			nErr += 1
			if nErr <= 3:
				fail("R7 T1 getTechHelp %s" % ty)
			w.append("help text raised an exception")
		if w:
			wrong.append("%s: %s" % (ty[len(HZT):], ", ".join(w)))
	if idx:
		wfile("tech_help.tsv", out)
		check("T1", not wrong, "all %d new technologies have name, pedia text, quote, button, sound, advisor, era, cost, an odd row, bTrade "
			"and a help text without raw keys (tech_help.tsv) %s" % (len(idx), wrong[:8]))
	ls, fresh = CK.get("missing0", (None, False))
	if ls is None:
		note("T1", "Xml_MissingTypes.log cannot be read from inside the game - see the copy in the run's logs folder")
	elif not fresh:
		ok("T1", "Xml_MissingTypes.log was not written during this game start (the file is older than the launch): no type was missing")
	else:
		check("T1", not ls, "Xml_MissingTypes.log was written during this game start: %d lines %s" % (len(ls), [l[:170] for l in ls[:6]]))


# ------------------------------------------------------------------------------------------------------------ G0
def g0():
	nO = GC.getNumCivicOptionInfos()
	nC = GC.getNumCivicInfos()
	check("G0", nO == cfgInt("scn_noptions", 17) and nC == cfgInt("scn_ncivic", 253), "%d civic options, %d civics" % (nO, nC))
	TM = CyGameTextMgr()
	TR = CyTranslator()
	lines = ["index\ttype\tnew\toption\ttech\ttech_x\tupkeep_type"]
	out = []
	wrong = []
	techless = {}
	nNewC = 0
	for c in xrange(nC):
		info = GC.getCivicInfo(c)
		o = info.getCivicOptionType()
		t = info.getTechPrereq()
		x = -1
		if t >= 0:
			x = GC.getTechInfo(t).getGridX()
		else:
			techless.setdefault(o, []).append(c)
		up = info.getUpkeep()
		upT = "NONE"
		if up >= 0:
			upT = GC.getUpkeepInfo(up).getType()
		lines.append("%d\t%s\t%d\t%s\t%s\t%d\t%s" % (c, info.getType(), int(isNewCivic(c)), otype(o), ttype(t), x, upT))
		if not isNewCivic(c):
			continue
		nNewC += 1
		w = []
		if c < 183:
			w.append("index %d below 183" % c)
		if o < 0 or o >= nO:
			w.append("no category")
		if t >= 0 and GC.getTechInfo(t).isDisable():
			w.append("its technology is disabled")
		if not isText(info.getDescription()):
			w.append("name")
		if not isText(info.getCivilopedia()):
			w.append("pedia text")
		if not isText(info.getStrategy()):
			w.append("strategy text")
		if not info.getButton():
			w.append("button")
		try:
			txt = TM.parseCivicInfo(c, False, True, True)
			txt2 = TM.parseCivicInfo(c, True, False, False)
			if txt.find(u"TXT_KEY") >= 0 or txt2.find(u"TXT_KEY") >= 0:
				w.append("raw key in the help text")
			if t >= 0 and len(txt.strip()) < 5:
				w.append("empty help text")
			out.append((u"civic\t%s\t%s\t%s" % (info.getType(), info.getDescription(), txt.replace(u"\r", u"").replace(u"\n", u"\\n"))).encode("utf-8"))
		except:
			fail("R7 G0 parseCivicInfo %s" % info.getType())
			w.append("help text raised an exception")
		if w:
			wrong.append("%s: %s" % (cshort(c), ", ".join(w)))
	wfile("civic_dump.tsv", lines)
	if nNewC:
		wfile("civic_help.tsv", out)
		check("G0", not wrong, "all %d new civics: index 183 or higher, a category, an enabled technology (or none), name, pedia and "
			"strategy text, button, help text without raw keys (civic_help.tsv; all civics in civic_dump.tsv) %s" % (nNewC, wrong[:8]))
	for optType, civType in NEW_OPTIONS:
		o = T(optType)
		c = T(civType)
		if o < 0:
			if nNewC:
				bad("G0", "%s is not loaded" % optType)
			continue
		mine = [k for k in xrange(nC) if GC.getCivicInfo(k).getCivicOptionType() == o]
		key = "TXT_KEY_CIVICOPTION_ABBR_" + optType[len("CIVICOPTION_"):]
		abbr = TR.getText(key, ())
		check("G0", techless.get(o) == [c] and mine and mine[0] == c and isText(GC.getCivicOptionInfo(o).getDescription()) and isText(abbr) and abbr != key,
			"%s (id %d, name '%s', column title '%s'): %d civics, exactly one without a technology and it is the first: %s" % (
			optType, o, asc(GC.getCivicOptionInfo(o).getDescription()), asc(abbr), len(mine), [cshort(k) for k in techless.get(o, [])]))
	extra = []
	for o, cs in techless.items():
		if o < 15:
			extra += [cshort(k) for k in cs if isNewCivic(k)]
	if nNewC:
		check("G0", not extra, "no new civic without a technology in an old category %s" % extra)


# ----------------------------------------------------------------------------------------------- T3 (a): the queue
def forced(i, memo):
	"""{technology: 1} of everything that must be owned before i: AND entries, a single OR entry, and theirs"""
	if memo.has_key(i):
		return memo[i]
	memo[i] = {}
	res = {}
	lo = [j for j in orList(i) if j >= 0]
	direct = [j for j in andList(i) if j >= 0 and not GC.getTechInfo(j).isDisable()]
	if len(lo) == 1:
		direct.append(lo[0])
	for j in direct:
		res[j] = 1
		for k in forced(j, memo).keys():
			res[k] = 1
	memo[i] = res
	return res


def t3queue():
	pl = GC.getPlayer(CK["p0"])
	team = GC.getTeam(pl.getTeam())
	fl = newFlags()
	n = len(fl)
	memo = {}
	cands = []
	for i in xrange(n):
		info = GC.getTechInfo(i)
		if fl[i] or info.isDisable() or team.isHasTech(i) or not pl.canResearch(i, False, True):
			continue
		nw = [j for j in forced(i, memo).keys() if fl[j]]
		if nw:
			cands.append((info.getGridX(), i, nw))
	cands.sort()
	if not cands:
		note("T3", "no existing technology has a new technology among its forced ancestors (baseline tree) - queue test skipped")
		return
	iCap = T("TECH_KARDASHEV_ASCENSION")
	late = [c for c in cands if c[1] != iCap]
	picks = [cands[0], cands[len(cands) / 3], cands[2 * len(cands) / 3], late[-1]]
	for x, i, nw in picks:
		r = pl.pushResearch(i, True)
		need = [j for j in forced(i, memo).keys() if not team.isHasTech(j)]
		missing = [tshort(j) for j in need if not pl.isResearchingTech(j)]
		pos = pl.getQueuePosition(i)
		order = [tshort(j) for j in need if pl.isResearchingTech(j) and pl.getQueuePosition(j) >= pos]
		check("T3", r and not missing and not order and pl.isResearchingTech(i), "pushResearch(%s, column %d) %s: queue length %d; all %d forced "
			"ancestors are queued before it, %d new ones among them (%s) %s %s" % (tshort(i), x, r, pl.getLengthResearchQueue(), len(need),
			len(nw), " ".join([tshort(j)[3:] for j in nw[:6]]), missing[:5], order[:5]))
		pl.clearResearchQueue()
	note("T3", "%d existing technologies now have a new technology among their forced ancestors" % len(cands))


# --------------------------------------------------------------------------------------------------------- REACH
def reach():
	iW = CK["walker"]
	pl = GC.getPlayer(iW)
	team = GC.getTeam(pl.getTeam())
	fl = newFlags()
	n = len(fl)
	iCap = T("TECH_KARDASHEV_ASCENSION")
	rnd = {}
	for i in xrange(n):
		if team.isHasTech(i):
			rnd[i] = 0
	nStart = len(rnd)
	eraAfter = [pl.getCurrentEra()]
	t0 = time.clock()
	r = 0
	capRound = -1
	while r < 600:
		# bSpecialRequirements False: a technology that needs a building (Waterproof Concrete, Lead Glass) counts as
		# reachable when its technology prerequisites are owned - the test civilization builds nothing
		L = [i for i in xrange(n) if not rnd.has_key(i) and pl.canResearch(i, True, False)]
		if not L:
			break
		r += 1
		for i in L:
			rnd[i] = r
			if i == iCap:
				capRound = r			# reached, but not given: the capstone stays out of the test game
			else:
				team.setHasTech(i, True, iW, False, False)
		eraAfter.append(pl.getCurrentEra())
	dt = time.clock() - t0
	enabled = [i for i in xrange(n) if not GC.getTechInfo(i).isDisable()]
	unreached = [tshort(i) for i in enabled if not rnd.has_key(i)]
	nNewR = len([i for i in enabled if fl[i] and rnd.has_key(i)])
	gated = [i for i in enabled if GC.getTechInfo(i).getNumPrereqBuildings() > 0 or GC.getTechInfo(i).getNumPrereqOrBuildings() > 0]
	note("REACH", "technologies that also need a building (not asked for in this walk): %d %s; new ones among them: %d" % (len(gated),
		[tshort(i) for i in gated[:6]], len([i for i in gated if fl[i]])))
	check("REACH", not unreached and len(enabled) == cfgInt("scn_nenabled", 965), "player %d (%s) started with %d technologies and gave itself "
		"everything canResearch allowed, %d rounds, %.1f s: %d of %d enabled technologies reached (%d new); not reached: %s; the capstone "
		"became researchable in round %d" % (iW, civName(pl), nStart, r, dt, len(enabled) - len(unreached), len(enabled), nNewR, unreached[:10], capRound))
	lines = ["type\tround\tera\tx\ty\tnew"]
	for i in xrange(n):
		info = GC.getTechInfo(i)
		lines.append("%s\t%d\t%s\t%d\t%d\t%d" % (info.getType(), rnd.get(i, -1), eraType(info.getEra()), info.getGridX(), info.getGridY(), int(fl[i])))
	wfile("reach.tsv", lines)
	# order: every technology after its AND prerequisites and after at least one OR prerequisite
	viol = []
	nNewPairs = 0
	for i in enabled:
		if not rnd.has_key(i) or rnd[i] == 0:
			continue
		for j in andList(i):
			if j >= 0 and not GC.getTechInfo(j).isDisable():
				if fl[j]:
					nNewPairs += 1
				if rnd.get(j, 9999) >= rnd[i]:
					viol.append("%s (round %d) before its AND prerequisite %s (%d)" % (tshort(i), rnd[i], tshort(j), rnd.get(j, -1)))
		lo = [j for j in orList(i) if j >= 0]
		if lo:
			if len(lo) == 1 and fl[lo[0]]:
				nNewPairs += 1
			if min([rnd.get(j, 9999) for j in lo]) >= rnd[i]:
				viol.append("%s (round %d) before any of its OR prerequisites" % (tshort(i), rnd[i]))
	check("REACH", not viol, "every technology was reached after its prerequisites; %d of these pairs have a NEW technology as the "
		"prerequisite %s" % (nNewPairs, viol[:6]))
	# gateways: the first column of each era holds one technology; nothing of the era comes before it
	byEra = {}
	for i in enabled:
		byEra.setdefault(GC.getTechInfo(i).getEra(), []).append((GC.getTechInfo(i).getGridX(), i))
	gw = {}
	early = []
	shape = []
	for e in sorted(byEra.keys()):
		if e < 1:
			continue
		ts = sorted(byEra[e])
		g = ts[0][1]
		gw[e] = g
		if len(ts) > 1 and ts[1][0] == ts[0][0]:
			shape.append("%s: column %d holds more than one technology" % (eraType(e), ts[0][0]))
		for x, i in ts[1:]:
			if rnd.get(i, 9999) <= rnd.get(g, 9999):
				early.append("%s (round %d) not after %s (%d)" % (tshort(i), rnd.get(i, -1), tshort(g), rnd.get(g, -1)))
		if gw.has_key(e - 1) and rnd.get(g, 9999) <= rnd.get(gw[e - 1], 9999):
			early.append("gateway %s not after gateway %s" % (tshort(g), tshort(gw[e - 1])))
	check("REACH", not early and not shape, "eras: %d gateways (%s); every technology of an era was reached after its gateway, each gateway "
		"after the one before %s %s" % (len(gw), " ".join(["%s@%d" % (tshort(gw[e]), rnd.get(gw[e], -1)) for e in sorted(gw.keys())]), early[:6], shape[:3]))
	# the player's era must follow the gateways and nothing else
	wrongEra = []
	for k in xrange(1, len(eraAfter)):
		exp = eraAfter[0]
		for e in gw.keys():
			if rnd.get(gw[e], 9999) <= k and e > exp:
				exp = e
		if eraAfter[k] != exp:
			wrongEra.append("after round %d: era %d, by the gateways %d" % (k, eraAfter[k], exp))
	check("REACH", not wrongEra, "the player's era rose exactly with the gateways (era %d at the start, %d at the end) %s" % (
		eraAfter[0], eraAfter[-1], wrongEra[:5]))


# ------------------------------------------------------------------------------------------------------------ G3
P_STRICT = ("getAnarchyModifier", "getGoldenAgeModifier", "getGreatPeopleRateModifier", "getGreatGeneralRateModifier", "getFreeExperience",
	"getFeatureProductionModifier", "getWorkerSpeedModifier", "getMilitaryProductionModifier", "getSpaceProductionModifier", "getExtraHealth",
	"getExtraHappiness", "getBuildingHappiness", "getWarWearinessModifier", "getCoastalTradeRoutes", "getTradeRoutes", "isStateReligion",
	"getStateReligionHappiness", "getStateReligionUnitProductionModifier", "getStateReligionBuildingProductionModifier",
	"getStateReligionFreeExperience", "getLevelExperienceModifier", "isBuildingOnlyHealthy", "getTotalMaintenance", "getRevIdxNational")
P_SOFT = ("calculateGoldRate", "calculateBaseNetResearch", "calculateTotalCityHappiness", "calculateTotalCityUnhappiness",
	"calculateTotalCityHealthiness", "calculateTotalCityUnhealthiness", "calculateUnitSupply")
C_STRICT = ("happyLevel", "goodHealth", "getMaintenanceModifier", "getMaintenanceTimes100", "getMaxTradeRoutes", "getFreeExperience",
	"getMilitaryProductionModifier", "getGreatPeopleRateModifier", "getWarWearinessModifier", "getTradeRouteModifier",
	"getForeignTradeRouteModifier", "getExtraTradeRoutes", "growthThreshold", "totalFreeSpecialists")
C_SOFT = ("getTradeRoutes", "getSpecialistPopulation")


def _get(out, key, fn, *args):
	try:
		out.append((key, fn(*args)))
	except:
		out.append((key, "ERR"))


def g3vector(pl, cities):
	"""(strict, soft): what a civic can change, read from the player and its cities.  strict = values that follow
	from the civics alone (modifiers, happiness, health, maintenance); soft = rates that also depend on which plots
	the citizens work"""
	s = []
	f = []
	for nm in P_STRICT:
		_get(s, "P." + nm, getattr(pl, nm))
	for nm in P_SOFT:
		_get(f, "P." + nm, getattr(pl, nm))
	_get(s, "P.civicUpkeep", pl.getCivicUpkeep, True)
	for y in (0, 1, 2):
		_get(s, "P.yieldMod%d" % y, pl.getYieldRateModifier, YieldTypes(y))
	for c in (0, 1, 2, 3):
		_get(s, "P.commerceMod%d" % c, pl.getCommerceRateModifier, CommerceTypes(c))
		_get(s, "P.capitalCommerceMod%d" % c, pl.getCapitalCommerceRateModifier, CommerceTypes(c))
		_get(s, "P.specialistCommerce%d" % c, pl.getSpecialistExtraCommerce, CommerceTypes(c))
		_get(f, "P.commerce%d" % c, pl.getCommerceRate, CommerceTypes(c))
	k = 0
	for city, blds in cities:
		k += 1
		p = "C%d." % k
		for nm in C_STRICT:
			_get(s, p + nm, getattr(city, nm))
		for nm in C_SOFT:
			_get(f, p + nm, getattr(city, nm))
		_get(s, p + "unhappyLevel", city.unhappyLevel, 0)
		_get(s, p + "badHealth", city.badHealth, False)
		_get(f, p + "foodDifference", city.foodDifference, False)
		for y in (0, 1, 2):
			_get(s, p + "yieldMod%d" % y, city.getBaseYieldRateModifier, y, 0)
			_get(f, p + "yield%d" % y, city.getYieldRate, y)
		for c in (0, 1, 2, 3):
			_get(s, p + "commerceMod%d" % c, city.getCommerceRateModifier, c)
			_get(f, p + "commerce%d" % c, city.getCommerceRate, c)
		try:
			hp = 0
			hl = 0
			for b in blds:
				hp += city.getBuildingHappiness(b)
				hl += city.getBuildingHealth(b)
			s.append((p + "buildingHappiness", hp))
			s.append((p + "buildingHealth", hl))
		except:
			s.append((p + "buildingHappiness", "ERR"))
		try:
			sv = []
			for sp in xrange(GC.getNumSpecialistInfos()):
				sv.append((city.isSpecialistValid(sp, 1), city.getMaxSpecialistCount(sp), city.getFreeSpecialistCount(sp)))
			s.append((p + "specialists", str(sv)))
		except:
			s.append((p + "specialists", "ERR"))
	return s, f


def vdiff(a, b):
	return ["%s:%s>%s" % (a[k][0], a[k][1], b[k][1]) for k in xrange(len(a)) if a[k][1] != b[k][1]]


def g3():
	iW = CK["walker"]
	pl = GC.getPlayer(iW)
	nC = GC.getNumCivicInfos()
	civs = [c for c in xrange(nC) if ctype(c).startswith(PREFIX) and GC.getCivicInfo(c).getTechPrereq() >= 0]
	civs = civs[:cfgInt("scn_g3max", 500)]
	if not civs:
		note("G3", "no civic with the prefix %s - nothing to adopt" % PREFIX)
		return
	# buildings that the civics' happiness / health lines name go into the capital, so that those lines show
	cap = pl.getCapitalCity()
	given = []
	t0 = time.clock()
	nB = GC.getNumBuildingInfos()
	for c in civs:
		info = GC.getCivicInfo(c)
		bh = info.isAnyBuildingHappinessChange()
		bl = info.isAnyBuildingHealthChange()
		if not (bh or bl) or cap is None:
			continue
		for b in xrange(nB):
			if (bh and info.getBuildingHappinessChanges(b) != 0) or (bl and info.getBuildingHealthChanges(b) != 0):
				bi = GC.getBuildingInfo(b)
				if not cap.hasBuilding(b) and bi.getMaxGlobalInstances() == -1 and bi.getMaxTeamInstances() == -1 and bi.getMaxPlayerInstances() == -1:
					cap.changeHasBuilding(b, True)
					given.append(b)
	cities = []
	for city in pl.cities():
		cities.append((city, [b for b in xrange(nB) if city.hasBuilding(b)]))
	note("G3", "player %d (%s): %d cities, %d technologies; %d buildings named by the civics' happiness / health lines put into the capital "
		"(%.1f s)" % (iW, civName(pl), len(cities), techCounts(pl.getTeam())[0], len(given), time.clock() - t0))
	liveUp = [pl.getSingleCivicUpkeep(c, True) for c in xrange(nC) if not isNewCivic(c)]
	start = civicsOf(pl)
	rows = ["type\toption\ttech\tcan\tanarchy\tupkeep\tai_value\tchanges\tsoft_changes"]
	drifts = []
	softs = 0
	cannot = []
	noeffect = []
	ans = []
	ups = []
	# one unmeasured switch first: the first setCivics makes every city check its buildings (CvCity::checkBuildings), which
	# switches off some of the buildings that were just put into the capital (dry run 2026-11-14: the first civic
	# "drifted" by exactly that, the other nine did not)
	o0 = GC.getCivicInfo(civs[0]).getCivicOptionType()
	old0 = pl.getCivics(o0)
	pl.setCivics(o0, civs[0])
	pl.setCivics(o0, old0)
	v0s, v0f = g3vector(pl, cities)
	for c in civs:
		info = GC.getCivicInfo(c)
		o = info.getCivicOptionType()
		old = pl.getCivics(o)
		can = pl.canDoCivics(c)
		if not can:
			cannot.append(cshort(c))
		lst = civicsOf(pl)
		lst[o] = c
		try:
			an = pl.getCivicAnarchyLength(lst)
		except:
			an = -99
		up = pl.getSingleCivicUpkeep(c, True)
		ai = pl.AI_civicValue(c)
		ans.append(an)
		ups.append(up)
		pl.setCivics(o, c)
		v1s, v1f = g3vector(pl, cities)
		pl.setCivics(o, old)
		v2s, v2f = g3vector(pl, cities)
		d = vdiff(v0s, v1s)
		df = vdiff(v0f, v1f)
		back = vdiff(v0s, v2s)
		if back:
			drifts.append("%s: %s" % (cshort(c), " ".join(back[:6])))
		if vdiff(v0f, v2f):
			softs += 1
		if not d and not df:
			noeffect.append(cshort(c))
		rows.append("%s\t%s\t%s\t%d\t%d\t%d\t%d\t%s\t%s" % (info.getType(), otype(o), ttype(info.getTechPrereq()), int(can), an, up, ai,
			" ".join(d), " ".join(df)))
		v0s, v0f = v2s, v2f
	wfile("civics_g3.tsv", rows)
	check("G3", not drifts and civicsOf(pl) == start, "%d civics adopted by script (setCivics) and dropped again: every total is back at its "
		"start value each time (%d values that follow from the civics alone; rates that depend on the worked plots differed %d times) %s" % (
		len(civs), len(v0s), softs, drifts[:5]))
	check("G3", not cannot, "canDoCivics is True for all of them with every technology owned %s" % cannot[:8])
	check("G3", not [a for a in ans if a < 0 or a > 20], "anarchy for a single switch (getCivicAnarchyLength): %d civics 0 turns, %d civics "
		"%d-%d turns" % (len([a for a in ans if a == 0]), len([a for a in ans if a > 0]), min([a for a in ans if a > 0] or [0]), max(ans)))
	check("G3", min(ups) >= 0 and max(ups) <= 2 * max(liveUp + [1]), "upkeep of one civic for this player (getSingleCivicUpkeep): %d..%d gold "
		"per turn; the old civics: %d..%d" % (min(ups), max(ups), min(liveUp), max(liveUp)))
	note("G3", "civics that changed no value of this test empire (their lines act on things it lacks): %d %s" % (len(noeffect), noeffect[:30]))
	rows = ["type\toption\tnew\ttech\ttech_x\tupkeep\tai_value"]
	for c in xrange(nC):
		info = GC.getCivicInfo(c)
		t = info.getTechPrereq()
		x = -1
		if t >= 0:
			x = GC.getTechInfo(t).getGridX()
		rows.append("%s\t%s\t%d\t%s\t%d\t%d\t%d" % (info.getType(), otype(info.getCivicOptionType()), int(isNewCivic(c)), ttype(t), x,
			pl.getSingleCivicUpkeep(c, True), pl.AI_civicValue(c)))
	wfile("civic_ai.tsv", rows)
	# a revolution by the engine's own code: the latest new civic of every category at once
	new = list(start)
	for c in civs:
		if pl.canDoCivics(c):
			new[GC.getCivicInfo(c).getCivicOptionType()] = c
	nCh = len([1 for o in xrange(len(new)) if new[o] != start[o]])
	canRev = pl.canRevolution()
	an = pl.getCivicAnarchyLength(new)
	up0 = pl.getCivicUpkeep(True)
	pl.doRevolution(new, False)
	check("G3", civicsOf(pl) == new and pl.getAnarchyTurns() == an and pl.isAnarchy() == (an > 0), "revolution by the engine's own code "
		"(CvPlayer::revolution): %d categories changed to new civics in one step (canRevolution before: %s); anarchy %d turns (the "
		"formula said %d), isAnarchy %s, revolution timer %d; civic upkeep %d -> %d" % (nCh, canRev, pl.getAnarchyTurns(), an,
		pl.isAnarchy(), pl.getRevolutionTimer(), up0, pl.getCivicUpkeep(True)))
	CK["revCivics"] = new
	CK["wciv"] = list(new)


def walkerTurn(iTurn):
	pl = GC.getPlayer(CK["walker"])
	CK["anarchy"].append(pl.getAnarchyTurns())
	cur = civicsOf(pl)
	old = CK.get("wciv")
	if old is not None:
		for o in xrange(len(cur)):
			if cur[o] != old[o]:
				CK["wchanges"].append((iTurn, o, old[o], cur[o]))
				note("G5", "turn %d: the AI of the test civilization (every technology) changed %s: %s -> %s" % (iTurn, oshort(o), cshort(old[o]), cshort(cur[o])))
	CK["wciv"] = cur


# ------------------------------------------------------------------------------------------- T3 (b): real research
def t3setup():
	iP = CK["p0"]
	pl = GC.getPlayer(iP)
	if pl.getNumCities() == 0:
		sp = pl.getStartingPlot()
		newCity(pl, iP, sp.getX(), sp.getY(), 6, True)
	amount = cfgInt("scn_boost", 4000)
	r0 = pl.calculateResearchRate(-1)
	done = boostResearch(pl, amount)
	r1 = pl.calculateResearchRate(-1)
	if not done or r1 - r0 < amount / 2:
		CK["boostMode"] = "progress"
	note("T3", "player %d (%s, AI): capital with %d research per turn on its palace: research rate %d -> %d (mode: %s)" % (iP, civName(pl),
		amount, r0, r1, CK["boostMode"]))
	CK["t3turn0"] = GC.getGame().getGameTurn()
	CK["acqSeen"] = len(R7["acq"])
	CK["owned0"] = techCounts(pl.getTeam())


def t3turn(iTurn):
	iP = CK["p0"]
	pl = GC.getPlayer(iP)
	team = GC.getTeam(pl.getTeam())
	fl = newFlags()
	part = [a for a in R7["acq"][CK["acqSeen"]:] if a[2] == pl.getTeam()]
	CK["acqSeen"] = len(R7["acq"])
	CK["t3"].append((iTurn, [a[1] for a in part]))
	note("T3", "turn %d: player %d acquired %d technologies %s; new: %s; research now %s; rate %d" % (iTurn, iP, len(part),
		[tshort(a[1]) for a in part][:12], [tshort(a[1]) for a in part if fl[a[1]]], tshort(pl.getCurrentResearch()), pl.calculateResearchRate(-1)))
	# canDoCivics of the new civics must follow their technology
	CK["turnsG1"] += 1
	for c in xrange(GC.getNumCivicInfos()):
		if isChoice(c):
			if pl.canDoCivics(c) != team.isHasTech(GC.getCivicInfo(c).getTechPrereq()):
				CK["mismatch"].append("turn %d %s" % (iTurn, cshort(c)))
	if CK["boostMode"] == "progress" and pl.getCurrentResearch() >= 0:
		team.changeResearchProgress(pl.getCurrentResearch(), cfgInt("scn_boost", 4000), iP)


def t3result():
	iP = CK["p0"]
	pl = GC.getPlayer(iP)
	team = GC.getTeam(pl.getTeam())
	fl = newFlags()
	best = (0, -1, [])
	allAcq = []
	for turn, ts in CK["t3"]:
		allAcq += ts
		if len(ts) > best[0]:
			best = (len(ts), turn, ts)
	newAcq = [i for i in allAcq if fl[i]]
	check("T3", best[0] >= 2, "research by the engine's own code: player %d finished up to %d technologies in one turn (turn %d: %s); "
		"%d technologies in %d turns" % (iP, best[0], best[1], [tshort(i) for i in best[2]][:10], len(allAcq), len(CK["t3"])))
	if numNew():
		check("T3", len(newAcq) > 0, "new technologies player %d researched in the ordinary way: %d %s" % (iP, len(newAcq), [tshort(i)[3:] for i in newAcq]))
	seen = {}
	viol = []
	k = 0
	for i in allAcq:
		for j in andList(i):
			if j >= 0 and not GC.getTechInfo(j).isDisable() and j in allAcq and not seen.has_key(j):
				viol.append("%s before %s" % (tshort(i), tshort(j)))
		seen[i] = 1
		k += 1
	check("T3", not viol, "every technology it researched came after its AND prerequisites (%d acquisitions) %s" % (k, viol[:5]))
	if numNew():
		nCh = len([c for c in xrange(GC.getNumCivicInfos()) if isChoice(c)])
		nNow = len([c for c in xrange(GC.getNumCivicInfos()) if isChoice(c) and pl.canDoCivics(c)])
		check("G1", not CK["mismatch"], "over %d turns canDoCivics of player %d agreed with the technology of each of the %d new civics "
			"(available at the end: %d) %s" % (CK["turnsG1"], iP, nCh, nNow, CK["mismatch"][:6]))


# ------------------------------------------------------------------------------------------------- T4: the screens
def tc():
	import CvScreensInterface
	import CvScreenEnums
	return CvScreensInterface.screenMap[CvScreenEnums.TECH_CHOOSER]


def t4targets():
	"""[(name, tech)]: first column, the columns of scn_cols, an era border, the last column"""
	fl = newFlags()
	byX = {}
	for i in xrange(len(fl)):
		info = GC.getTechInfo(i)
		if info.isDisable() or info.getGridX() < 1:
			continue
		x = info.getGridX()
		if not byX.has_key(x) or (fl[i] and not fl[byX[x]]):
			byX[x] = i
	xs = sorted(byX.keys())
	out = [("col%03d_first" % xs[0], byX[xs[0]])]
	for s in cfg.get("scn_cols", "26,60,103").split(","):
		if s.strip() and byX.has_key(int(s)):
			out.append(("col%03d" % int(s), byX[int(s)]))
	for x in xs:
		if GC.getTechInfo(byX[x]).getEra() == 2:
			out.append(("col%03d_era_border" % x, byX[x]))
			break
	out.append(("col%03d_last" % xs[-1], byX[xs[-1]]))
	return out


def t4call(what, fn, *args):
	try:
		fn(*args)
		return True
	except:
		fail("R7 T4 %s" % what)
		CK["t4err"].append(what)
		return False


def t4treeInfo():
	t = tc()
	if not getattr(t, "created", False):
		bad("T4", "the tech chooser was not created")
		CK["t4err"].append("tech chooser not created")
		return
	mx = t.maxX - t.xRes - t.minX
	ok("T4", "tech chooser opened: screen %dx%d, column pitch %d px, panel from %d to %d px (largest scroll offset %d), %d era backdrops for "
		"%d eras" % (t.xRes, t.yRes, t.xCellDist, t.minX, t.maxX, mx, len(t.backdropPanelPos), t.iNumEras))


def t4scroll(name, i):
	t4call("scroll to %s" % name, tc().scrollToTech, i)
	note("T4", "tree at %s (%s, column %d): scroll offset %s" % (name, tshort(i), GC.getTechInfo(i).getGridX(), getattr(tc(), "scrollOffs", "?")))


def t4sweep():
	t = tc()
	if not getattr(t, "created", False):
		return
	mx = t.maxX - t.xRes - t.minX
	steps = 80
	nErr = 0
	for s in xrange(steps + 1):
		if not t4call("scrollTo %d" % (mx * s / steps), t.scrollTo, mx * s / steps):
			nErr += 1
			if nErr > 3:
				break
	t4call("scrollTo beyond the end", t.scrollTo, mx + 5000)
	t4call("scrollTo before the start", t.scrollTo, -5000)
	check("T4", nErr == 0, "CvTechChooser.scroll(): the whole tree in %d steps (offsets 0..%d px) and past both ends without an exception" % (steps, mx))


def t4treeClose():
	t4call("close the tech chooser", tc().screen().hideScreen)


def civScreen():
	import CvScreensInterface
	import CvScreenEnums
	return CvScreensInterface.screenMap[CvScreenEnums.CIVICS_SCREEN]


def t4civicsOpen():
	import CvScreensInterface
	s = civScreen()
	CK["civ0"] = (s.iTab, s.iType)
	if t4call("open the civics screen", CvScreensInterface.showCivicsScreen):
		ok("T4", "civics screen opened in display type %d, tab %d (the player's setting)" % (s.iType, s.iTab))
	if tapestry() is not None:
		t4call("order of the civic lists", t4civicOrder)


def t4civicOrder():
	import CvCivicsScreen
	lists = CvCivicsScreen.CivicData.civicLists
	wrong = []
	between = 0
	for o in xrange(len(lists)):
		cols = []
		for entry in lists[o]:
			t = entry[0].getTechPrereq()
			x = -1
			if t >= 0:
				x = GC.getTechInfo(t).getGridX()
			cols.append((x, entry[1]))
		if [k for k in xrange(1, len(cols)) if cols[k][0] < cols[k - 1][0]]:
			wrong.append(oshort(o))
		newPos = [k for k in xrange(len(cols)) if isNewCivic(cols[k][1])]
		if newPos and newPos[0] < len(cols) - len(newPos):
			between += 1
	check("T4", not wrong and len(lists) == GC.getNumCivicOptionInfos(), "the civics screen shows %d categories, each in the order of the tech "
		"tree; in %d of them new civics stand between old ones %s" % (len(lists), between, wrong))


def t4civicsToggle():
	s = civScreen()
	s.iType = (s.iType + 1) % 2
	if t4call("civics screen, other display type", s.drawContents, s.getScreen()):
		ok("T4", "civics screen redrawn in display type %d" % s.iType)


def t4civicsText():
	s = civScreen()
	if s.iType != 1:
		return		# the text panel belongs to the list display (type 1); in the icon display setCivicText is never called
	shown = []
	tried = 0
	for c in xrange(GC.getNumCivicInfos() - 1, -1, -1):
		if isChoice(c) or (not numNew() and GC.getCivicInfo(c).getTechPrereq() >= 0):
			tried += 1
			if t4call("civic text of %s" % cshort(c), s.setCivicText, s.getScreen(), c):
				shown.append(cshort(c))
			if tried >= 3:
				break
	check("T4", len(shown) == tried and tried > 0, "civics screen, list display: text panel filled for %s" % shown)


def t4civicsClose():
	s = civScreen()
	if CK.has_key("civ0"):
		s.iTab, s.iType = CK["civ0"]		# the player's values again before onClose writes UserSettings\CivicScreen.txt
	t4call("close the civics screen", s.getScreen().hideScreen)


def t4foreignOpen():
	import CvScreensInterface
	import CvScreenEnums
	fa = CvScreensInterface.screenMap[CvScreenEnums.FOREIGN_ADVISOR]
	CK["fa0"] = fa.iTab
	hz = tapestry()
	if hz is not None and not CK.has_key("colsOrig"):
		CK["colsOrig"] = hz.civicColumns

		def rec(aColTuple, w, dx, iCivicOptions):
			res = CK["colsOrig"](aColTuple, w, dx, iCivicOptions)
			CK["cols"] = (len(aColTuple), w, dx, iCivicOptions, res)
			return res
		hz.civicColumns = rec
	fa.iTab = 4
	if t4call("open the Foreign Advisor, Info tab", CvScreensInterface.showForeignAdvisorScreen, [-1]):
		ok("T4", "Foreign Advisor opened on its Info tab")


def t4foreignClose():
	import CvScreensInterface
	import CvScreenEnums
	fa = CvScreensInterface.screenMap[CvScreenEnums.FOREIGN_ADVISOR]
	t4call("close the Foreign Advisor", fa.getScreen().hideScreen)
	fa.iTab = CK.get("fa0", 0)
	hz = tapestry()
	if hz is not None:
		if CK.has_key("colsOrig"):
			hz.civicColumns = CK["colsOrig"]
		c = CK.get("cols")
		if c is None:
			bad("T4", "the Foreign Advisor's Info tab did not ask HzTapestry.civicColumns for its column titles")
		else:
			titles = [asc(e[1]) for e in c[4][0]]
			check("T4", len(c[4][0]) == c[0] + (c[3] - 15) and c[4][1] == c[1] + (c[3] - 15) * c[2], "Foreign Advisor, Info tab: %d civic "
				"categories; header %d -> %d entries, row width %d -> %d px (dx %d); titles: %s" % (c[3], c[0], len(c[4][0]), c[1], c[4][1], c[2], titles))


def t4queue():
	shots = cfg.get("scn_shots") == "1"
	w = 1.0
	if shots:
		w = 2.5

	def snap(name):
		if shots:
			shot(name)
	import CvScreensInterface
	fl = newFlags()
	if shots:
		# picture runs use "ctl:frontwhen=SCENARIO loaded": bench.py brings the game window to the front only now (within
		# 3 s), so that it is in front for the pictures and not for the whole load - give the game time to draw again
		wait(float(cfg.get("scn_frontwait", "10")))
	do(t4call, "open the tech chooser", CvScreensInterface.showTechChooser)
	wait(w + 2)
	do(t4treeInfo)
	for name, i in t4targets():
		do(t4scroll, name, i)
		wait(w)
		snap("tree_" + name)
	do(t4sweep)
	wait(1)
	do(t4treeClose)
	wait(1)
	pt = None
	for i in xrange(len(fl)):
		if fl[i] and not GC.getTechInfo(i).isDisable():
			pt = GC.getTechInfo(i).getType()
			break
	if pt is None:
		pt = "TECH_SAILING"
	pc = None
	for c in xrange(GC.getNumCivicInfos() - 1, -1, -1):
		if isChoice(c):
			pc = ctype(c)
			break
	if pc is None:
		pc = ctype(GC.getNumCivicInfos() - 1)
	pedia("tech", pt)
	wait(w)
	snap("pedia_tech")
	pedia_close()
	wait(0.5)
	pedia("civic", pc)
	wait(w)
	snap("pedia_civic")
	pedia_close()
	wait(0.5)
	do(t4civicsOpen)
	wait(w)
	snap("civics_own_type")
	do(t4civicsText)
	wait(w)
	snap("civics_own_type_text")
	do(t4civicsToggle)
	wait(w)
	snap("civics_other_type")
	do(t4civicsText)
	wait(w)
	snap("civics_other_type_text")
	do(t4civicsClose)
	wait(1)
	do(t4foreignOpen)
	wait(w)
	snap("foreign_info")
	do(t4foreignClose)
	wait(1)
	do(t4done)
	note("T4", "screens queued (pictures: %s); pedia pages: %s, %s" % (shots, pt, pc))


def t4done():
	check("T4", not CK["t4err"], "screens: tech chooser, two pedia pages, civics screen in both display types, Foreign Advisor - calls that "
		"raised a Python exception: %d %s" % (len(CK["t4err"]), CK["t4err"][:6]))
	pyErrCheck("T4")
	CK["t4done"] = 1
	afterScreens()


# ------------------------------------------------------------------------------------------------------- the run
def afterScreens():
	CK["readyTurn"] = GC.getGame().getGameTurn()
	if want("T3") and CK["t3turn0"] is None:
		run("T3", t3setup)


def onStart():
	GAME = GC.getGame()
	CK["missing0"] = missingTypes()		# before any lookup of a type that may not exist
	CK["p0"] = GAME.getActivePlayer()
	CK["t0"] = GAME.getGameTurn()
	CK["turns"] = cfgInt("scn_turns", 8)
	pl = GC.getPlayer(CK["p0"])
	log("R7 CHECK tests %s: game turn %d, map %s, %d tech infos (%d new), %d civics in %d categories; player %d (%s) isHuman %s; batch TX "
		"installed: %s" % (",".join(CK["tests"]), CK["t0"], GC.getMap().getMapScriptName(), GC.getNumTechInfos(), numNew(), GC.getNumCivicInfos(),
		GC.getNumCivicOptionInfos(), CK["p0"], civName(pl), pl.isHuman(), tapestry() is not None))
	run("setup", watchTechs)
	if want("T1"):
		run("T1", t1)
	if want("G0"):
		run("G0", g0)
	if want("T3"):
		run("T3", t3queue)
	if want("REACH") or want("G3"):
		run("setup", setupWalker)
	if want("G1") and numNew():
		run("G1", defaultsHeld, "G1")		# after the test civilization (one of the pack's own) has joined
	if want("REACH") and CK["walker"] >= 0:
		run("REACH", reach)
	if want("G3") and CK["walker"] >= 0:
		run("G3", g3)
	if want("T4"):
		if cfg.get("scn_shots") == "1" and pl.isHuman() and pl.getCurrentResearch() == -1:
			# a picture run (player 0 human): choose a research now, so that the game's "what to research" popup does
			# not stand in front of the screens that are to be photographed
			for i in xrange(GC.getNumTechInfos()):
				if pl.canResearch(i, True, True):
					note("T4", "picture run: research set to %s for the human player (pushResearch %s)" % (tshort(i), pl.pushResearch(i, True)))
					break
		run("T4", t4queue)
		if cfg.get("scn_shots") == "1":
			then_finish("pictures done")
	else:
		afterScreens()


def setupWalker():
	GAME = GC.getGame()
	if not GAME.isOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES):
		GAME.setOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES, True)		# keeps the AI from splitting a lone test city off
	iW = addCiv(True, "setup")
	if iW < 0:
		iW = addCiv(False, "setup")
	if iW < 0:
		bad("setup", "no test civilization could be added")
		return
	pl = GC.getPlayer(iW)
	taken = startCities()
	p = cityPlot(taken)
	c1 = newCity(pl, iW, p.getX(), p.getY(), 12, True)
	taken.append((p.getX(), p.getY()))
	p2 = cityPlot(taken)
	c2 = newCity(pl, iW, p2.getX(), p2.getY(), 8, False)
	CK["walker"] = iW
	note("setup", "test civilization: player %d (%s), capital at (%d,%d) on %s, second city at (%d,%d) on %s; its civics: %s" % (iW, civName(pl),
		p.getX(), p.getY(), GC.getTerrainInfo(p.getTerrainType()).getType(), p2.getX(), p2.getY(),
		GC.getTerrainInfo(p2.getTerrainType()).getType(), [cshort(c) for c in civicsOf(pl)]))


def onTurn(iTurn):
	if CK["done"] or not CK.has_key("t0"):
		return
	if CK["walker"] >= 0 and want("G3"):
		run("G3", walkerTurn, iTurn)
	if CK["t3turn0"] is not None:
		run("T3", t3turn, iTurn)
	if not CK.has_key("readyTurn"):
		# the screens are still being worked off (the queue runs on the game's update event while the turns go on)
		if iTurn - CK["t0"] > 60:
			bad("T4", "the screens were not finished after 60 turns")
			finishAll()
		return
	need = 0
	if CK["t3turn0"] is not None:
		need = CK["turns"]
	elif CK["walker"] >= 0 and want("G3"):
		need = min(CK["turns"], 4)
	if iTurn - CK["readyTurn"] >= need and not _shotsBusy():
		finishAll()


def finishAll():
	if CK["done"]:
		return
	CK["done"] = 1
	if CK["t3turn0"] is not None:
		run("T3", t3result)
	if CK["walker"] >= 0 and want("G3") and CK.has_key("revCivics"):
		pl = GC.getPlayer(CK["walker"])
		an = CK["anarchy"]
		seq = []
		for a in an:
			seq.append(a)
			if a == 0:
				break
		falling = not [k for k in xrange(1, len(seq)) if seq[k] != seq[k - 1] - 1]
		kept = len([1 for o in xrange(len(CK["revCivics"])) if isNewCivic(CK["revCivics"][o]) and pl.getCivics(o) == CK["revCivics"][o]])
		nNewRev = len([1 for c in CK["revCivics"] if isNewCivic(c)])
		check("G3", falling, "anarchy of the test civilization counts down one turn at a time: %s; its gold %d; civic upkeep "
			"%d; after %d turns its AI still runs %d of the %d new civics of the revolution (changes it made: %d)" % (an, pl.getGold(),
			pl.getCivicUpkeep(True), len(an), kept, nNewRev, len(CK["wchanges"])))
	hz = tapestry()
	if hz is not None:
		check("TX", hz._errors == [] and hz.grantLog == [], "HzTapestry in a new game: no entry point failed (%s), nothing entered by the Old "
			"Books (%s)" % (hz._errors, hz.grantLog))
	run("LOG", pyErrCheck, "LOG")
	summary()
	finish("tapestry_check done")
