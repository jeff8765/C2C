# Scenario for the bench hook (Python 2.4): what round 6 "Atlas" does in a loaded save (a COPY of the player's game).
# Modelled on r5_save_probe.py.  At load and after player 0's first turn (hook callback onPlayerEnd) it reports:
#   - for every civilization: the round-6 events in its log (Spirit of the Age, Great Survey, wonder stories, Outbound)
#     and the round-6 buildings it holds;
#   - the natural wonders on the map (old _PLATY_ ones and new FEATURE_PLATY_HZ_NW_*), with duplicates;
#   - player 0's totals (cities, population, units, gold, buildings) at load and after its turn, and which changes
#     are round-6 ones.
# Then "R6S DONE" (the stop pattern for ab.py).  Lines start with R6S.  Optional cfg key scn_r6_lists (the lists file)
# for the exact round-6 types; without it the Type prefixes below are used.
# NOTE: the hook puts player 0 on AI autoplay after a load, so a "popup" of the human player is answered by the AI:
# what is reported is the event that fired and the choice taken, not a picture of the popup.
from CvPythonExtensions import *
GC = CyGlobalContext()
ST = {}
EV_PREFIX = ("EVENT_HZ_AGE_", "EVENT_HZ_GREAT_SURVEY", "EVENT_HZ_AV_", "EVENT_HZ_AW_", "EVENT_HZ_AO_", "EVENT_HZ_AX_")
B_PREFIX = ("BUILDING_HZ_SPIRIT_", "BUILDING_HZ_WONDER_OF_NATURE_", "BUILDING_HZ_AO_", "BUILDING_HZ_AX_")


def T(s):
	return GC.getInfoTypeForString(s)


def short(s):
	for p in ("EVENT_HZ_", "BUILDING_HZ_", "FEATURE_PLATY_HZ_NW_", "FEATURE_PLATY_"):
		if s.startswith(p):
			return s[len(p):]
	return s


def starts(s, prefixes):
	# str.startswith(tuple) needs Python 2.5
	for p in prefixes:
		if s.startswith(p):
			return True
	return False


def r6types():
	evs, blds = [], []
	listed = {}
	if cfg.get("scn_r6_lists"):
		try:
			for line in open(cfg["scn_r6_lists"]).read().split("\n"):
				parts = line.split("\t")
				if len(parts) > 3 and parts[0] in ("E", "B"):
					listed[parts[1]] = parts[0]
		except:
			fail("reading the lists")
	for i in xrange(GC.getNumEventInfos()):
		ty = GC.getEventInfo(i).getType()
		if listed.get(ty) == "E" or (not listed and starts(ty, EV_PREFIX)):
			evs.append(i)
	for i in xrange(GC.getNumBuildingInfos()):
		ty = GC.getBuildingInfo(i).getType()
		if listed.get(ty) == "B" or (not listed and starts(ty, B_PREFIX)):
			blds.append(i)
	return evs, blds


def held(pl):
	out = {}
	nAll = 0
	(c, it) = pl.firstCity(False)
	while c:
		nAll += c.getNumBuildings()
		for b in ST["r6b"]:
			if c.hasBuilding(b):
				out[b] = out.get(b, 0) + 1
		(c, it) = pl.nextCity(it, False)
	return out, nAll


def wonders():
	MAP = GC.getMap()
	plat = {}
	for i in xrange(GC.getNumFeatureInfos()):
		if GC.getFeatureInfo(i).getType().find("_PLATY_") >= 0:
			plat[i] = 0
	for k in xrange(MAP.numPlots()):
		f = MAP.plotByIndex(k).getFeatureType()
		if f in plat:
			plat[f] += 1
	old = [(GC.getFeatureInfo(f).getType(), n) for f, n in plat.items() if n and GC.getFeatureInfo(f).getType().find("_HZ_NW_") < 0]
	new = [(GC.getFeatureInfo(f).getType(), n) for f, n in plat.items() if n and GC.getFeatureInfo(f).getType().find("_HZ_NW_") >= 0]
	return old, new


def report(tag):
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(iP)
		if not pl.isAlive() or pl.getNumCities() == 0:
			continue
		ev = [short(GC.getEventInfo(e).getType()) for e in ST["ev"] if pl.getEventOccured(e) is not None]
		h, nAll = held(pl)
		names = ["%s%s" % (short(GC.getBuildingInfo(b).getType()), n > 1 and "x%d" % n or "") for b, n in h.items()]
		log("R6S %s player %d (%s, era %d, %d cities): round-6 events %d %s; round-6 buildings %d %s" % (
			tag, iP, pl.getCivilizationShortDescription(0), pl.getCurrentEra(), pl.getNumCities(), len(ev), ev, len(names), names))
	old, new = wonders()
	dup = [short(t) for t, n in old + new if n > 1]
	log("R6S %s natural wonders on the map: old %d, new %d %s; more than one copy: %s" % (tag, len(old), len(new),
		[short(t) for t, n in new], dup or "none"))
	pl = GC.getPlayer(0)
	h, nAll = held(pl)
	tot = (pl.getNumCities(), pl.getTotalPopulation(), pl.getNumUnits(), pl.getGold(), nAll, len(h))
	log("R6S %s player 0 totals: cities %d, population %d, units %d, gold %d, buildings %d (round-6 kinds %d)" % ((tag,) + tot))
	return tot, len(new)


def onStart():
	ev, b = r6types()
	ST["ev"], ST["r6b"] = ev, b
	ST["t0"] = GC.getGame().getGameTurn()
	pl = GC.getPlayer(0)
	log("R6S load: game turn %d; round-6 events %d, round-6 buildings %d; player 0 isHuman %s, humanDisabled %s, AI autoplay %d" % (
		ST["t0"], len(ev), len(b), pl.isHuman(), pl.isHumanDisabled(), GC.getGame().getAIAutoPlay(0)))
	ST["before"] = report("load")
	if cfg.get("scn_lean") == "1":
		# turn-time runs (round-5 comparison): nothing but the reports - no measurements, no survey switch, no
		# re-set autoplay, so that "P 0 end" measures the same work as the round-5 baseline
		log("R6S lean run: no measurements, survey switch off, autoplay not set again")
		ST["lean"] = 1
		return
	snapshotPlots()
	try:
		measures()
	except:
		fail("save probe measures")
	surveyOn()
	if cfg.get("scn_surveydirect") == "1":
		try:
			surveyDirect()
		except:
			fail("survey direct")
	try:
		diag0("at load")
		import HzAtlas
		class _D:
			pass
		dd = _D()
		dd.ePlayer = 0
		dd.iPlotX = -1
		dd.iPlotY = -1
		log("R6S DIAG at load HzAtlas.canDoSurvey for player 0 (test switch on): %s" % HzAtlas.canDoSurvey((dd,)))
	except:
		fail("diag at load")


def onPlayerEnd(iPlayer, iTurn):
	if not ST.has_key("t0") or iPlayer != 0 or ST.get("p0done"):
		return
	ST["p0done"] = 1
	pl = GC.getPlayer(0)
	after = report("after player 0's turn %d" % iTurn)
	evs = [GC.getEventInfo(e).getType() for e in ST["ev"] if pl.getEventOccured(e) is not None]
	age = [e for e in evs if e.startswith("EVENT_HZ_AGE_")]
	survey = [e for e in evs if e.startswith("EVENT_HZ_GREAT_SURVEY")]
	log("R6S player 0: Spirit of the Age events %s (expected: one, of the player's current era %d); Great Survey %s" % (
		[short(e) for e in age] or "none", pl.getCurrentEra(), [short(e) for e in survey] or "none"))
	b0, nw0 = ST["before"]
	b1, nw1 = after
	log("R6S player 0 changes over its turn: cities %+d, population %+d, units %+d, gold %+d, buildings %+d (round-6 kinds %+d); new wonders on the map %+d" % (
		b1[0] - b0[0], b1[1] - b0[1], b1[2] - b0[2], b1[3] - b0[3], b1[4] - b0[4], b1[5] - b0[5], nw1 - nw0))
	if ST.get("lean"):
		log("R6S DONE")
		return
	try:
		diag0("after player 0's turn")
		if cfg.get("scn_forceage", "1") == "1" and not age:
			# fire it by hand: does the trigger work for player 0 at all (then the engine's pass skipped it)?
			i = GC.getInfoTypeForString("EVENTTRIGGER_HZ_AGE_TRANSHUMAN")
			pl.trigger(i)
			got = [short(GC.getEventInfo(e).getType()) for e in ST["ev"] if GC.getEventInfo(e).getType().startswith("EVENT_HZ_AGE_TRANSHUMAN") and pl.getEventOccured(e) is not None]
			cap = pl.getCapitalCity()
			held = [short(GC.getBuildingInfo(b).getType()) for b in ST["r6b"] if cap is not None and cap.hasBuilding(b)]
			log("R6S DIAG CyPlayer.trigger(AGE_TRANSHUMAN) by hand for player 0: events now %s; round-6 buildings in the capital %s" % (got or "none", held or "none"))
	except:
		fail("diag after")
	try:
		surveyWorld(survey)
	except:
		fail("survey world")
	try:
		aoNeeds()
	except:
		fail("AO needs")
	log("R6S DONE")


def surveyDirect():
	"""TESTPLAN 3d (author-AY): fire the survey by hand at load with the forced choice, time the trigger call, then
	compare EVERY plot with the snapshot - only wonder plots may change; roads stay; no resource, city or unit plot"""
	import time
	import HzAtlas
	pl = GC.getPlayer(0)
	MAP = GC.getMap()
	if hasattr(HzAtlas, "selfCheck"):
		# author-AY: before choice 3 is trusted, HzAtlas's copy of canHaveFeature must agree with the engine's
		t = time.clock()
		res = HzAtlas.selfCheck()
		if isinstance(res, tuple):
			mism, nCmp, nMis = res
		else:
			mism, nCmp, nMis = res, -1, len(res)
		log("R6S DIRECT HzAtlas.selfCheck(): %d comparisons, %d mismatches %s (%.2f s) - must be ([], n > 0, 0)" % (
			nCmp, nMis, mism[:10], time.clock() - t))
		if (mism or nMis or not nCmp) and ST.get("choice") == 3:
			log("R6S DIRECT choice 3 NOT fired: selfCheck found mismatches")
			return
	units0 = {}
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getNumUnits() > 0:
			units0[(p.getX(), p.getY())] = 1
	eT = GC.getInfoTypeForString("EVENTTRIGGER_HZ_GREAT_SURVEY")
	t = time.clock()
	pl.trigger(eT)
	dt = time.clock() - t
	evs = [GC.getEventInfo(e).getType() for e in ST["ev"] if GC.getEventInfo(e).getType().startswith("EVENT_HZ_GREAT_SURVEY") and pl.getEventOccured(e) is not None]
	log("R6S DIRECT survey (forced choice %s) by CyPlayer.trigger at load: %.3f s; chosen %s; HzAtlas.lastStats %s; errors %s" % (
		ST.get("choice"), dt, [short(e) for e in evs] or "nothing", getattr(HzAtlas, "lastStats", "-"), HzAtlas._errors))
	snap = ST.get("plots0", {})
	other, onUnits = [], []
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		xy = (p.getX(), p.getY())
		s = snap.get(xy)
		if s is None:
			continue
		now = (p.getImprovementType(), p.getFeatureType(), p.getRouteType(), p.getOwner(), p.getBonusType(-1))
		f = p.getFeatureType()
		isNW = f >= 0 and GC.getFeatureInfo(f).getType().startswith("FEATURE_PLATY_HZ_NW_")
		if now != s and not isNW:
			other.append("(%d,%d) %s -> %s" % (xy[0], xy[1], s, now))
		if isNW and units0.has_key(xy):
			onUnits.append("%s(%d,%d)" % (short(GC.getFeatureInfo(f).getType()), xy[0], xy[1]))
	log("R6S DIRECT plots changed that are NOT wonder plots: %d %s" % (len(other), other[:10]))
	log("R6S DIRECT wonders on plots that held units: %s" % (onUnits or "none"))
	ST["direct"] = evs


# ------------------------------------------------------------- the plots before the survey (reserves choice, D2)
def snapshotPlots():
	MAP = GC.getMap()
	snap = {}
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		snap[(p.getX(), p.getY())] = (p.getImprovementType(), p.getFeatureType(), p.getRouteType(), p.getOwner(), p.getBonusType(-1))
	ST["plots0"] = snap
	log("R6S plots recorded at load: %d" % len(snap))


def _nm(getter, i, prefix):
	if i < 0:
		return "-"
	return getter(i).getType().replace(prefix, "")


# ------------------------------------------------- what the six outbound wonders need in player 0's game (D2)
def aoNeeds():
	pl = GC.getPlayer(0)
	team = GC.getTeam(pl.getTeam())
	cats = {}
	for line in open(cfg["scn_r6_lists"]).read().split("\n"):
		parts = line.split("\t")
		if len(parts) > 3 and parts[0] == "M":
			v = parts[3].replace("cats=", "")
			cats[GC.getInfoTypeForString(parts[1])] = (v and v.split(",")) or []
	cities = []
	(c, it) = pl.firstCity(False)
	while c:
		cities.append(c)
		(c, it) = pl.nextCity(it, False)
	byCat = {}
	for c in cities:
		for k in cats.get(c.plot().getTerrainType(), []):
			byCat[k] = byCat.get(k, 0) + 1
	log("R6S AO player 0's %d cities by map category of their plot: %s" % (len(cities), ", ".join(["%s %d" % (k.replace("MAPCATEGORY_", ""), v) for k, v in sorted(byCat.items())])))
	for kind, ty, era, d in ST.get("rows", []):
		if kind != "B" or d.get("batch") != "AO" or d.get("nocost") == "1":
			continue
		i = GC.getInfoTypeForString(ty)
		if i < 0:
			continue
		tech = GC.getInfoTypeForString(d.get("tech", ""))
		known = tech >= 0 and team.isHasTech(tech)
		want = (d.get("cats") and d["cats"].split(",")) or []
		inCat = [c for c in cities if [k for k in cats.get(c.plot().getTerrainType(), []) if k in want]]
		cores = (d.get("incity") and d["incity"].split(",")) or []
		withCore = [c for c in inCat if not [b for b in cores if GC.getInfoTypeForString(b) >= 0 and not c.hasBuilding(GC.getInfoTypeForString(b))]]
		# the test: the tech and the colony core granted for a moment (a save COPY), then taken back
		granted = False
		if tech >= 0 and not known:
			team.setHasTech(tech, True, 0, False, False)
			granted = True
		can = []
		for c in inCat:
			given = []
			for b in cores:
				bi = GC.getInfoTypeForString(b)
				if bi >= 0 and not c.hasBuilding(bi):
					c.changeHasBuilding(bi, True)
					given.append(bi)
			if c.canConstruct(i, True, False, False):
				can.append(asc(c.getName()))
			for bi in given:
				c.changeHasBuilding(bi, False)
		if granted:
			team.setHasTech(tech, False, 0, False, False)
		log("R6S AO %s: tech %s known %s; cities in %s: %d; with %s: %d; buildable with tech + core granted in %d %s%s" % (
			ty.replace("BUILDING_HZ_", ""), d.get("tech", "-"), known, "/".join([w.replace("MAPCATEGORY_", "") for w in want]) or "-", len(inCat),
			"+".join([b.replace("BUILDING_SPACE_COLONY_", "") for b in cores]) or "no core", len(withCore), len(can), can[:5],
			(d.get("terrain") and " (also needs terrain %s in the radius)" % d["terrain"]) or (d.get("feat") and " (also needs %s in the radius)" % d["feat"]) or ""))


# --------------------------------------------------------------------------- review B measurements (2026-11-13)
# The event-lottery denominator of player 0 at load (r6_measure.lottery) and the six AO wonders against player 0's own
# cities: which of them could start each wonder now (canConstruct, bContinue True), and why not in the others is not
# analysed - the count and the first city names are reported.
def readRows():
	out = []
	for line in open(cfg["scn_r6_lists"]).read().split("\n"):
		parts = line.split("\t")
		if len(parts) > 3 and parts[0] in ("T", "B"):
			d = {}
			for kv in parts[3].split(";"):
				if kv.find("=") > 0:
					k, v = kv.split("=", 1)
					d[k] = v
			out.append((parts[0], parts[1], int(parts[2]), d))
	return out


def measures():
	import os
	if not cfg.get("scn_r6_lists"):
		log("R6S measures skipped: no scn_r6_lists")
		return
	ST["rows"] = readRows()
	execfile(os.path.join(os.path.dirname(cfg["scenario"]), "r6_measure.py"), globals())
	lottery("save at load", 0, ("AN", "AS", "AB", "AV", "AW", "AY", "AP", "AQ", "AA", "AO", "AX"))
	scanCost("save at load", int(cfg.get("scn_costreps", "5")))
	pl = GC.getPlayer(0)
	cities = []
	(c, it) = pl.firstCity(False)
	while c:
		cities.append(c)
		(c, it) = pl.nextCity(it, False)
	for kind, ty, era, d in ST["rows"]:
		if kind != "B" or d.get("batch") != "AO" or d.get("nocost") == "1":
			continue
		i = GC.getInfoTypeForString(ty)
		if i < 0:
			log("R6S AO %s not in the game" % ty)
			continue
		can = [x for x in cities if x.canConstruct(i, True, False, False)]
		vis = [x for x in cities if x.canConstruct(i, False, True, False)]
		log("R6S AO %s (needs %s, %s%s): buildable now in %d of player 0's %d cities %s; shown in the build list in %d" % (
			ty.replace("BUILDING_HZ_", ""), d.get("tech", "-"), d.get("cats", "-"),
			(d.get("terrain") and ", terrain " + d["terrain"]) or (d.get("feat") and ", feature " + d["feat"]) or "",
			len(can), len(cities), [asc(x.getName()) for x in can[:6]], len(vis)))


# ------------------------------------------------------------------------------------------- the Great Survey
# The hook puts player 0 on AI autoplay, so canDoSurvey (human players only) would refuse it: HzAtlas's test switch
# makes the active player count as human; the AI then takes choice 1, "Commission" (staging\AY\TESTPLAN.md, run D).
# Off with ctl:scn_survey=0.  The report shows both worlds: the map at load (= "leave the maps as they are") and the
# map after the survey (how many of the 46 landed, where, on whose land, and which could not be placed).
def asc(s):
	try:
		if isinstance(s, unicode):
			return s.encode("ascii", "replace")
		return str(s)
	except:
		return "?"


def diag0(tag):
	"""why would (not) player 0 get its Spirit of the Age / the survey? (run D 2026-11-13: neither fired for player 0
	while every AI got its era's spirit)"""
	GAME = GC.getGame()
	pl = GC.getPlayer(0)
	team = GC.getTeam(pl.getTeam())
	cap = pl.getCapitalCity()
	iPal = GC.getInfoTypeForString("BUILDING_PALACE")
	log("R6S DIAG %s player 0 isHuman %s, humanDisabled %s, AI autoplay %d" % (tag, pl.isHuman(), pl.isHumanDisabled(), GAME.getAIAutoPlay(0)))
	if cap is None:
		log("R6S DIAG %s player 0 has NO capital city" % tag)
	else:
		log("R6S DIAG %s player 0 capital %s at (%d,%d) on %s: Palace held %s, active %s; active player %d; game option NO_EVENTS %s" % (
			tag, asc(cap.getName()), cap.getX(), cap.getY(), GC.getTerrainInfo(cap.plot().getTerrainType()).getType(),
			cap.hasBuilding(iPal), cap.isActiveBuilding(iPal), GAME.getActivePlayer(),
			GC.getInfoTypeForString("GAMEOPTION_NO_EVENTS") >= 0 and GAME.isOption(GC.getInfoTypeForString("GAMEOPTION_NO_EVENTS"))))
	for ty in ("EVENTTRIGGER_HZ_AGE_NANOTECH", "EVENTTRIGGER_HZ_AGE_TRANSHUMAN", "EVENTTRIGGER_HZ_AGE_STELLAR", "EVENTTRIGGER_HZ_GREAT_SURVEY"):
		i = GC.getInfoTypeForString(ty)
		if i < 0:
			continue
		# techs from the lists file (reading the trigger info by index past its end is not safe in this DLL)
		z = {}
		for zt, zd in _zrows():
			if zt == ty:
				z = zd
		ors = _l(z, "ort")
		known = [t for t in ors if GC.getInfoTypeForString(t) >= 0 and team.isHasTech(GC.getInfoTypeForString(t))]
		obs = _l(z, "obs")
		obsk = [t for t in obs if GC.getInfoTypeForString(t) >= 0 and team.isHasTech(GC.getInfoTypeForString(t))]
		d = None
		try:
			cid = -1
			if cap is not None:
				cid = cap.getID()
			d = pl.initTriggeredData(i, False, cid, -1, -1, -1, -1, -1, -1, -1, -1)
		except:
			fail("diag initTriggeredData")
		log("R6S DIAG %s %s: active in this game %s; OrPreReqs %s known %s; obsolete %s known %s; initTriggeredData with the capital: %s" % (
			tag, ty.replace("EVENTTRIGGER_HZ_", ""), GAME.isEventActive(i), ors, known, obs, obsk, (d is not None and "conditions met") or "None"))


def surveyOn():
	if cfg.get("scn_survey", "1") != "1":
		log("R6S survey test switch NOT set (scn_survey=0): the survey cannot fire for an autoplayed player 0")
		return
	try:
		import HzAtlas
		import time
		# the choice the AI must take: 0 = the first possible ("Commission"), 2 = "Leave the maps", 3 = "Commission,
		# and set worked land aside as reserves" (AY revision; TEST_FORCE_CHOICE = 3 per its author)
		choice = int(cfg.get("scn_surveychoice", "0"))
		HzAtlas.setTestMode(True, choice)
		HzAtlas.resetCaches()
		ST["hzatlas"] = 1
		ST["choice"] = choice
		log("R6S survey test switch set: HzAtlas.setTestMode(True, %d) - the active player counts as human, the AI answers" % choice)
		# timings: the placement (doSurvey, called by the event's PythonCallback through the CvRandomEventInterface
		# wrapper, which looks the function up on the module at each call) and the help text
		orig = HzAtlas.doSurvey

		def timedSurvey(argsList):
			t = time.clock()
			try:
				return orig(argsList)
			finally:
				ST["tsurvey"] = time.clock() - t
		HzAtlas.doSurvey = timedSurvey

		class _D:
			pass
		dd = _D()
		dd.ePlayer = 0
		dd.iPlotX = -1
		dd.iPlotY = -1
		t = time.clock()
		hl = HzAtlas.getSurveyHelp((GC.getInfoTypeForString("EVENT_HZ_GREAT_SURVEY_1"), dd))
		log("R6S survey help (choice 1) took %.3f s: %s" % (time.clock() - t, asc(hl)))
		e3 = GC.getInfoTypeForString("EVENT_HZ_GREAT_SURVEY_3")
		if e3 >= 0:
			t = time.clock()
			hl = HzAtlas.getSurveyHelp((e3, dd))
			log("R6S survey help (choice 3) took %.3f s: %s" % (time.clock() - t, asc(hl)))
		HzAtlas.resetCaches()
	except:
		fail("HzAtlas test switch")


def surveyWorld(survey):
	if not ST.get("hzatlas"):
		return
	import HzAtlas
	MAP = GC.getMap()
	ws = GC.getWorldInfo(MAP.getWorldSize()).getType()
	how = "the event (%s)" % ([short(e) for e in survey] or "did not fire")
	placed = []
	if not survey:
		# the event did not fire this turn: place directly, so that the commissioned world can still be reported
		HzAtlas.resetCaches()
		placed = HzAtlas.placeMissing() or []
		how = "a direct HzAtlas.placeMissing() call (the event did not fire: %d placed)" % len(placed)
	holders = [i for i in xrange(GC.getMAX_PC_PLAYERS()) if GC.getPlayer(i).isAlive() and
		[e for e in ST["ev"] if GC.getEventInfo(e).getType().startswith("EVENT_HZ_GREAT_SURVEY") and GC.getPlayer(i).getEventOccured(e) is not None]]
	log("R6S survey via %s; players holding a survey event: %s; HzAtlas errors %s" % (how, holders, HzAtlas._errors))
	team0 = GC.getPlayer(0).getTeam()
	byOwner = {}
	earth, space, rows_ = [], [], []
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		f = p.getFeatureType()
		if f < 0:
			continue
		ty = GC.getFeatureInfo(f).getType()
		if not ty.startswith("FEATURE_PLATY_HZ_NW_"):
			continue
		nm = ty[len("FEATURE_PLATY_HZ_NW_"):]
		o = p.getOwner()
		owner = "unowned"
		if o >= 0:
			owner = "p%d %s" % (o, asc(GC.getPlayer(o).getCivilizationShortDescription(0)))
		byOwner[owner] = byOwner.get(owner, 0) + 1
		if nm in HzAtlas.EARTH_NAMES:
			earth.append(nm)
		else:
			space.append(nm)
		rows_.append("%s(%d,%d %s, %s%s)" % (nm, p.getX(), p.getY(), GC.getTerrainInfo(p.getTerrainType()).getType().replace("TERRAIN_", ""),
			owner, (p.isRevealed(team0, False) and ", seen by p0") or ""))
	quota = {"WORLDSIZE_DUEL": 8, "WORLDSIZE_TINY": 12, "WORLDSIZE_SMALL": 16, "WORLDSIZE_STANDARD": 20, "WORLDSIZE_LARGE": 24}.get(ws, 28)
	log("R6S commissioned world: %d of 46 new wonders on the map - Earth %d (quota of %s %d), space %d" % (
		len(earth) + len(space), len(earth), ws, quota, len(space)))
	log("R6S by owner: %s" % ", ".join(["%s %d" % (k, v) for k, v in byOwner.items()]))
	log("R6S where: %s" % " ".join(rows_))
	missE = [n for n in HzAtlas.EARTH_NAMES if n not in earth]
	missS = [n for n in HzAtlas.SPACE_NAMES if n not in space]
	log("R6S not placed: Earth %d %s (%d of them by the quota), space %d %s" % (len(missE), missE, max(0, len(HzAtlas.EARTH_NAMES) - quota), len(missS), missS))
	if ST.has_key("tsurvey"):
		log("R6S survey placement (HzAtlas.doSurvey) took %.3f s" % ST["tsurvey"])
	log("R6S HzAtlas.lastStats %s (reserves / worked / wooded / roads / personalised); errors %s" % (getattr(HzAtlas, "lastStats", "-"), HzAtlas._errors))
	# what the new wonder plots held at load (the reserves choice may take worked or wooded land): improvement, feature,
	# route, resource; afterwards no improvement may remain on a wonder plot and roads must be kept
	snap = ST.get("plots0", {})
	lost = {}
	featLost = {}
	bad_ = []
	detail = []
	nTaken = 0
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		f = p.getFeatureType()
		if f < 0 or not GC.getFeatureInfo(f).getType().startswith("FEATURE_PLATY_HZ_NW_"):
			continue
		xy = (p.getX(), p.getY())
		s = snap.get(xy)
		if s is None:
			continue
		imp0, feat0, route0, owner0, bonus0 = s
		if imp0 >= 0 or feat0 >= 0:
			nTaken += 1
		if imp0 >= 0:
			n = _nm(GC.getImprovementInfo, imp0, "IMPROVEMENT_")
			lost[n] = lost.get(n, 0) + 1
		if feat0 >= 0 and feat0 != f:
			n = _nm(GC.getFeatureInfo, feat0, "FEATURE_")
			featLost[n] = featLost.get(n, 0) + 1
		if p.getImprovementType() >= 0:
			bad_.append("%s(%d,%d) still has %s" % (short(GC.getFeatureInfo(f).getType()), xy[0], xy[1], _nm(GC.getImprovementInfo, p.getImprovementType(), "IMPROVEMENT_")))
		if route0 >= 0 and p.getRouteType() != route0:
			bad_.append("%s(%d,%d) lost its %s" % (short(GC.getFeatureInfo(f).getType()), xy[0], xy[1], _nm(GC.getRouteInfo, route0, "ROUTE_")))
		if bonus0 >= 0 or p.isCity():
			bad_.append("%s(%d,%d) on a resource / city plot" % (short(GC.getFeatureInfo(f).getType()), xy[0], xy[1]))
		detail.append("%s(%d,%d owner p%d: before improvement %s, feature %s, route %s)" % (short(GC.getFeatureInfo(f).getType()), xy[0], xy[1], owner0,
			_nm(GC.getImprovementInfo, imp0, "IMPROVEMENT_"), _nm(GC.getFeatureInfo, feat0, "FEATURE_"), _nm(GC.getRouteInfo, route0, "ROUTE_")))
	log("R6S survey choice %s: %d wonder plots were worked or wooded land at load; improvements removed %s; vegetation replaced %s" % (
		ST.get("choice"), nTaken, lost or "none", featLost or "none"))
	log("R6S wonder plots before: %s" % " ".join(detail))
	log("R6S after the survey: %s" % ((bad_ and "PROBLEMS " + " ".join(bad_)) or "no wonder plot has an improvement, a resource or a city, and every road on them is kept"))
	extra = []
	for n in dir(HzAtlas):
		low = n.lower()
		if low.find("put") >= 0 or low.find("reserv") >= 0 or low.find("count") >= 0:
			v = getattr(HzAtlas, n)
			if isinstance(v, (int, long, list, tuple, dict)):
				extra.append("%s=%s" % (n, str(v)[:200]))
	if extra:
		log("R6S HzAtlas counters: %s" % " ".join(extra))
	HzAtlas.setTestMode(False, 0)
	HzAtlas.resetCaches()


def onPlayerBegin(iPlayer, iTurn):
	# hook callback at the start of a player's turn processing (before its events)
	if iPlayer == 0 and ST.has_key("t0"):
		_reauto(iTurn)


def _reauto(iTurn):
	pl0 = GC.getPlayer(0)
	if not ST.get("reauto") and not ST.get("lean") and pl0.isHuman() and cfg.get("scn_reauto", "1") == "1":
		# run D (2026-11-13): the hook's autoplay of player 0 is reset before player 0's next turn, so player 0 is HUMAN
		# again when its events fire - they become popups that nobody answers, and nothing is recorded.  Autoplay is
		# set again here (start of the game turn, before player 0's turn) so that the AI answers them instead.
		ST["reauto"] = 1
		GC.getGame().setAIAutoPlay(0, 3)
		log("R6S autoplay set again for player 0 at the start of turn %d (isHuman now %s): the AI answers its popups" % (iTurn, pl0.isHuman()))


def onTurn(iTurn):
	if not ST.has_key("t0"):
		return
	report("turn %d" % iTurn)
	if iTurn - ST["t0"] >= int(cfg.get("scn_r6s_turns", "3")) and not ST.get("done"):
		ST["done"] = 1
		log("R6S DONE")
