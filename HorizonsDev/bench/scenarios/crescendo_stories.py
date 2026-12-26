# GENERATED 2026-11-15 by r8-bench from tapestry_stories.py: the same sweep for round 8's stories (ZD ZE ZF ZG, pacer
# hzCrescendoStoryTurn, slots 8 r + 4). Run with ctl:scn_lists=<scenarios>\r8_lists.tsv.
# Scenario for the bench hook (Python 2.4, runs inside the game): THE 57 STORIES of round 7 "Tapestry" (batches ZA ZB
# ZC) in a new game on the real install (Stage 2, step 5).  Commands and results: bench\TAPESTRY_TESTS.md.  Uses the
# helpers of tapestry_buildings.py and the T / E rows of r7_lists.tsv (the installed XML).
#   Z1   the pacer hzCrescendoStoryTurn, called as the engine calls it, for every story trigger on every game turn of
#        two full cycles (the game turn is set for the sweep and put back): True exactly on the trigger's own slot
#        (turn % (8 x stories of its era) == 8 x its rank in the era), another trigger is never held back
#   Z2   every story in the engine: its three events as in the XML, the popup text, the news line and each choice's
#        text resolve (no raw key), its picture file is there
#   Z3   every story is fired by the engine's own code (CyPlayer.trigger) for a test civilization that has what the
#        trigger asks for (technology, city size, a coast plot, a colony building): one turn off its slot nothing
#        fires (the pacer holds it), on its slot it fires; the AI of the civilization takes one choice, and what that
#        choice states in the XML is found in the city / the treasury exactly once (gold range, culture, happiness,
#        health, happy turns, free specialists, plot yield).  Each story is fired in three situations (content city,
#        unhappy and unhealthy city, empty treasury) to see more than one of its choices.
#        Python cannot answer an event popup, so a choice cannot be forced and a human seat cannot be driven; the
#        popup itself is for a picture run.
# ctl keys: scn_tests (default Z1,Z2,Z3), scn_nstories (57)
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "tapestry_buildings.py"), globals())
SY = {"tests": cfg.get("scn_tests", "Z1,Z2,Z3").split(","), "done": 0, "tpos": 0, "taken": {}, "pace": {}, "nfire": 0}
BATCHES = ("ZD", "ZE", "ZF", "ZG")
YIELD_INDEX = {"YIELD_FOOD": 0, "YIELD_PRODUCTION": 1, "YIELD_COMMERCE": 2}


def wantS(t):
	return t in SY["tests"]


def stories():
	return [r for r in BK["rows"] if r[0] == "T" and r[2] in BATCHES]


def sname(ty):
	return ty.replace("EVENTTRIGGER_HZ_", "")


def pace():
	"""{trigger type: (period, slot)} and {era: [types]}, from the engine's trigger order and the guide's rule"""
	byEra = {}
	for i in xrange(GC.getNumEventTriggerInfos()):
		ty = GC.getEventTriggerInfo(i).getType()
		r = rowOf("T", ty)
		if r is None or r[2] not in BATCHES:
			continue
		byEra.setdefault(r[3].get("era", "?"), []).append(ty)
	out = {}
	for era in byEra.keys():
		tys = byEra[era]
		for k in xrange(len(tys)):
			out[tys[k]] = (8 * len(tys), (8 * k + 4) % (8 * len(tys)))	# round 8: slot 8 r + 4 (HzCrescendo._stories)
	return out, byEra


class Holder:
	pass


# ------------------------------------------------------------------------------------------------------------ Z1
def z1():
	import CvRandomEventInterface
	fn = getattr(CvRandomEventInterface, "hzCrescendoStoryTurn", None)
	p, byEra = pace()
	SY["pace"] = p
	check("Z1", fn is not None and len(p) == cfgInt("scn_nstories", 63) and len(p) == len(stories()), "the engine holds %d story triggers of ZD ZE ZF ZG "
		"(the lists: %d); CvRandomEventInterface.hzCrescendoStoryTurn exists: %s" % (len(p), len(stories()), fn is not None))
	if fn is None or not p:
		return
	GAME = GC.getGame()
	t0 = GAME.getGameTurn()
	maxP = max([v[0] for v in p.values()])
	wrong = []
	nWrong = 0
	passes = {}
	expected = {}
	held = 0
	iBooks = T("EVENTTRIGGER_HZ_DA_OLD_BOOKS_2")
	nCalls = 0
	try:
		for t in xrange(1, 2 * maxP + 1):
			GAME.setGameTurn(t)
			for ty in p.keys():
				h = Holder()
				h.eTrigger = T(ty)
				res = fn((h,))
				nCalls += 1
				exp = (t % p[ty][0]) == p[ty][1]
				if exp:
					expected[ty] = expected.get(ty, 0) + 1
				if res:
					passes[ty] = passes.get(ty, 0) + 1
				if bool(res) != exp:
					nWrong += 1
					if len(wrong) < 8:
						wrong.append("%s on turn %d: %s" % (sname(ty), t, res))
			if iBooks >= 0:
				h = Holder()
				h.eTrigger = iBooks
				if not fn((h,)):
					held += 1
	finally:
		GAME.setGameTurn(t0)
	never = [sname(ty) for ty in p.keys() if not passes.get(ty)]
	check("Z1", nWrong == 0 and not never and held == 0 and GAME.getGameTurn() == t0, "the pacer over the game turns 1..%d (%d calls): every story passes on "
		"its own slot and on no other turn (wrong answers: %d %s; stories that never pass: %s); a trigger that is no story was held back %d times; "
		"game turn put back to %d" % (2 * maxP, nCalls, nWrong, wrong, never, held, t0))
	eras = []
	for era in sorted(byEra.keys()):
		tys = byEra[era]
		eras.append("era %s: %d stories, one each 8 turns, cycle %d turns" % (era, len(tys), 8 * len(tys)))
	note("Z1", "; ".join(eras))


# ------------------------------------------------------------------------------------------------------------ Z2
def z2():
	tr = CyTranslator()
	bads = []
	nT = 0
	nE = 0
	nText = 0
	for r in stories():
		i = T(r[1])
		if i < 0:
			bads.append("%s is not in the game" % sname(r[1]))
			continue
		nT += 1
		info = GC.getEventTriggerInfo(i)
		for key in lst(r[3], "text") + lst(r[3], "news"):
			nText += 1
			if not isText(tr.getText(key, ())):
				bads.append("%s: text %s does not resolve" % (sname(r[1]), key))
		if not lst(r[3], "text") or not lst(r[3], "news"):
			bads.append("%s: no popup text / no news line" % sname(r[1]))
		if r[3].get("artok") != "1":
			bads.append("%s: picture %s is not on disk" % (sname(r[1]), r[3].get("art", "-")))
		if r[3].get("cando") != "hzCrescendoStoryTurn":
			bads.append("%s: PythonCanDo is %s" % (sname(r[1]), r[3].get("cando", "-")))
		if r[3].get("weight") != "-1" or r[3].get("pickcity") != "1":
			bads.append("%s: iWeight %s, bPickCity %s" % (sname(r[1]), r[3].get("weight"), r[3].get("pickcity")))
		evs = lst(r[3], "events")
		eng = []
		for k in xrange(len(evs)):		# the trigger info has no count getter in Python: its first len(XML list) events
			e = info.getEvent(k)
			if e >= 0:
				eng.append(GC.getEventInfo(e).getType())
		if eng != evs or len(evs) != 3:
			bads.append("%s: events in the engine %s, in the XML %s" % (sname(r[1]), eng, evs))
		for e in evs:
			er = rowOf("E", e)
			if T(e) < 0 or er is None:
				bads.append("%s is not in the game / the lists" % e)
				continue
			nE += 1
			nText += 1
			if not isText(tr.getText(er[3].get("desc", ""), ())):
				bads.append("%s: text %s does not resolve" % (e, er[3].get("desc", "-")))
			if er[3].get("other"):
				bads.append("%s: tags the test does not know: %s" % (e, er[3]["other"]))
	check("Z2", not bads and nT == cfgInt("scn_nstories", 63), "%d stories with %d choices: the engine's event lists are the XML's, all %d texts (popup, news "
		"line, choices) resolve, every picture file is on disk, every trigger is paced, city-bound and outside the random lottery (iWeight -1) %s" % (
		nT, nE, nText, bads[:8]))


# ------------------------------------------------------------------------------------------------------------ Z3
def setupStory():
	iP = addCiv(False, "setup")
	if iP < 0:
		bad("setup", "no test civilization")
		return
	pl = GC.getPlayer(iP)
	p, land, water = pickHome()
	if p is None:
		bad("setup", "no coastal Earth plot for the story city")
		return
	if water:
		water[0].setTerrainType(T("TERRAIN_COAST"), True, True)
	c = newCity(pl, iP, p.getX(), p.getY(), 20, True)
	c.setCulture(iP, 2000000, True)
	claim(c, iP)
	c.changeExtraHappiness(60)
	c.changeExtraHealth(60)
	pl.setGold(5000)
	BK["taken"].append((p.getX(), p.getY()))
	SY["iP"] = iP
	SY["city"] = c.getID()
	SY["speed"] = GC.getGameSpeedInfo(GC.getGame().getGameSpeedType()).getSpeedPercent()
	note("setup", "story civilization: player %d (%s), city %s at (%d,%d), coastal %s, population %d, %d water plots in the two inner rings (one set to "
		"TERRAIN_COAST), gold %d; game speed %s (%d%%)" % (iP, civName(pl), cname(c), p.getX(), p.getY(), c.isCoastal(10), c.getPopulation(), len(water),
		pl.getGold(), GC.getGameSpeedInfo(GC.getGame().getGameSpeedType()).getType(), SY["speed"]))


def grantTo(iP, x):
	team = GC.getTeam(GC.getPlayer(iP).getTeam())
	o = BK["tord"]
	while SY["tpos"] < len(o) and o[SY["tpos"]][0] < x:
		i = o[SY["tpos"]][1]
		if not team.isHasTech(i):
			team.setHasTech(i, True, iP, False, False)
		SY["tpos"] += 1


def ssnap(c, pl, iP):
	s = {"gold": pl.getGold(), "culture": c.getCulture(iP), "happy": c.getExtraHappiness(), "health": c.getExtraHealth(), "timer": c.getHappinessTimer()}
	for k in xrange(GC.getNumSpecialistInfos()):
		s["sp%d" % k] = c.getFreeSpecialistCount(k)
	plots = [c.plot()] + fatCross(c.getX(), c.getY())
	for k in (0, 1, 2):
		tot = 0
		for q in plots:
			tot += q.getYield(YieldTypes(k))
		s["py%d" % k] = tot
	return s


def verifyEvent(er, b, a):
	"""(problems, what was found) of one applied event against its XML"""
	d = er[3]
	P = []
	S = []
	sc = 100
	if d.get("speed") == "1":
		sc = SY["speed"]
	used = {}

	def one(label, key, wants):
		got = a[key] - b[key]
		used[key] = 1
		if got in wants:
			if got != 0:
				S.append("%s %+d" % (label, got))
		else:
			P.append("%s %+d, the XML states %s" % (label, got, "/".join([str(w) for w in wants])))
	g = num(d, "gold")
	rg = num(d, "rgold")
	lo = min(g * sc / 100, (g + rg) * sc / 100)
	hi = max(g * sc / 100, (g + rg) * sc / 100)
	dg = a["gold"] - b["gold"]
	used["gold"] = 1
	if lo <= dg <= hi:
		if dg != 0:
			S.append("gold %+d (stated %d..%d)" % (dg, lo, hi))
	else:
		P.append("gold %+d, the XML states %d..%d" % (dg, lo, hi))
	one("culture", "culture", [num(d, "culture"), num(d, "culture") * sc / 100])
	one("happiness", "happy", [num(d, "happy")])
	one("health", "health", [num(d, "health")])
	one("happy turns", "timer", [num(d, "happyturns"), num(d, "happyturns") * sc / 100])
	for s in lst(d, "spec"):
		st, n = s.split(":")
		si = T(st)
		if si < 0:
			P.append("%s unknown" % st)
			continue
		one("free %s" % short(st).lower(), "sp%d" % si, [int(n)])
	for s in lst(d, "plotyield"):
		yt, n = s.split(":")
		k = YIELD_INDEX.get(yt, -1)
		if k < 0:
			P.append("%s unknown" % yt)
			continue
		# the plot's own extra yield has no reader; the plot's yield can show one more than the event gave when the
		# gain lifts it over the owner's yield threshold (CvPlot::calculateYield: getExtraYieldThreshold -> EXTRA_YIELD)
		one("plot %s" % yt.replace("YIELD_", "").lower(), "py%d" % k, [int(n), int(n) + GC.getDefineINT("EXTRA_YIELD")])
	for key in sorted(b.keys()):
		if not used.has_key(key) and a[key] != b[key]:
			P.append("%s also moved by %+d" % (key, a[key] - b[key]))
	return P, S


def situation(k, c, pl, bOn):
	"""0 = as it is; 1 = an unhappy and unhealthy city; 2 = an empty treasury"""
	if k == 1:
		if bOn:
			c.changeExtraHappiness(-140)
			c.changeExtraHealth(-140)
		else:
			c.changeExtraHappiness(140)
			c.changeExtraHealth(140)
	elif k == 2:
		if bOn:
			pl.setGold(0)
		else:
			pl.setGold(5000)


SIT = ("content", "unhappy and unhealthy", "empty treasury")


def fireStory(r):
	ty = r[1]
	d = r[3]
	i = T(ty)
	name = sname(ty)
	iP = SY["iP"]
	pl = GC.getPlayer(iP)
	team = GC.getTeam(pl.getTeam())
	c = pl.getCity(SY["city"])
	techs = lst(d, "tech") + lst(d, "ortech")[:1]
	xs = [techX(t) for t in techs]
	x = 0
	if xs:
		x = max(xs)
	grantTo(iP, x)
	for t in techs:
		if T(t) >= 0 and not team.isHasTech(T(t)):
			team.setHasTech(T(t), True, iP, False, False)
	obsK = [short(t) for t in lst(d, "obs") if T(t) >= 0 and team.isHasTech(T(t))]
	if obsK:
		bad("Z3", "%s [%s]: its ObsoleteTech %s is known as soon as every column before its own technology (%s, column %d) is" % (name, r[2], obsK,
			",".join([short(t) for t in techs]), x))
		return
	given = []
	prep = []
	blds = lst(d, "bld")
	if blds:
		j = T(blds[0])
		if j >= 0 and not c.hasBuilding(j):
			c.changeHasBuilding(j, True)
			given.append(j)
		prep.append(short(blds[0]))
	if c.getPopulation() < num(d, "minpop"):
		c.setPopulation(num(d, "minpop"))
	if lst(d, "terr"):
		prep.append("a %s plot" % short(lst(d, "terr")[0]))
	evs = [T(e) for e in lst(d, "events") if T(e) >= 0]
	period, slot = SY["pace"].get(ty, (8, 0))
	tslot = slot
	if tslot == 0:
		tslot = period
	GAME = GC.getGame()
	t0 = GAME.getGameTurn()
	res = []
	off = []
	try:
		GAME.setGameTurn(tslot + 1)
		for e in evs:
			pl.resetEventOccured(e)
		pl.trigger(i)
		off = [e for e in evs if pl.getEventOccured(e) is not None]
		GAME.setGameTurn(tslot)
		for k in (0, 1, 2):
			for e in evs:
				pl.resetEventOccured(e)
			situation(k, c, pl, True)
			b = ssnap(c, pl, iP)
			pl.trigger(i)
			a = ssnap(c, pl, iP)
			got = [e for e in evs if pl.getEventOccured(e) is not None]
			situation(k, c, pl, False)
			res.append((k, got, b, a))
	finally:
		GAME.setGameTurn(t0)
		for j in given:
			if c.hasBuilding(j):
				c.changeHasBuilding(j, False)
	probs = []
	words = []
	taken = SY["taken"].setdefault(ty, {})
	if off:
		probs.append("fired one turn OFF its slot (turn %d): %s" % (tslot + 1, [GC.getEventInfo(e).getType()[-1:] for e in off]))
	for k, got, b, a in res:
		SY["nfire"] += 1
		if len(got) != 1:
			probs.append("%s: %d events applied %s" % (SIT[k], len(got), [GC.getEventInfo(e).getType()[-1:] for e in got]))
			continue
		ety = GC.getEventInfo(got[0]).getType()
		er = rowOf("E", ety)
		if er is None:
			probs.append("%s: %s is not in the lists" % (SIT[k], ety))
			continue
		P, S = verifyEvent(er, b, a)
		ch = ety[-1:]
		taken[ch] = taken.get(ch, 0) + 1
		if P:
			probs.append("%s: choice %s: %s" % (SIT[k], ch, "; ".join(P)))
		words.append("%s -> choice %s (%s)" % (SIT[k], ch, ", ".join(S) or "nothing to measure"))
	check("Z3", not probs and len(res) == 3, "%s [%s] at column %d, slot turn %d of %d%s: held one turn off the slot; fired on it three times, each time one "
		"choice applied once as the XML states: %s %s" % (name, r[2], x, tslot, period, prep and " (given: %s)" % ", ".join(prep) or "", "; ".join(words), probs))


def z3():
	if not SY.has_key("city"):
		return
	rs = []
	k = 0
	for r in stories():
		xs = [techX(t) for t in lst(r[3], "tech") + lst(r[3], "ortech")[:1]]
		rs.append((max(xs or [0]), k, r))
		k += 1
	rs.sort()
	for x, k, r in rs:
		run("Z3", fireStory, r)
	all3 = 0
	two = 0
	one_ = 0
	never = []
	for x, k, r in rs:
		t = SY["taken"].get(r[1], {})
		n = len(t.keys())
		if n >= 3:
			all3 += 1
		elif n == 2:
			two += 1
		elif n == 1:
			one_ += 1
		for ch in ("1", "2", "3"):
			if not t.has_key(ch) and n > 0:
				never.append("%s_%s" % (sname(r[1]), ch))
	note("Z3", "%d firings of %d stories; the AI's choices over the three situations: all three choices seen in %d stories, two in %d, one in %d; "
		"%d choices the AI never took here (a choice cannot be forced from Python): %s" % (SY["nfire"], len(rs), all3, two, one_, len(never), ", ".join(never[:60])))


# ------------------------------------------------------------------------------------------------------- driver
def onStart():
	GAME = GC.getGame()
	BK["p0"] = GAME.getActivePlayer()
	BK["t0"] = GAME.getGameTurn()
	n = readLists()
	log("R7 STORY tests %s: game turn %d, map %s (%s), %d list rows; %d event triggers, %d events" % (",".join(SY["tests"]), BK["t0"],
		GC.getMap().getMapScriptName(), GC.getWorldInfo(GC.getMap().getWorldSize()).getType(), n, GC.getNumEventTriggerInfos(), GC.getNumEventInfos()))
	run("setup", techOrder)
	SY["pace"] = pace()[0]
	if wantS("Z1"):
		run("Z1", z1)
	if wantS("Z2"):
		run("Z2", z2)
	if wantS("Z3"):
		if not GAME.isOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES):
			GAME.setOption(GameOptionTypes.GAMEOPTION_NO_VASSAL_STATES, True)
		BK["taken"] = startCities()
		run("setup", setupStory)
		run("Z3", z3)
	check("Z3", GAME.getGameTurn() == BK["t0"], "the game turn is back at %d after the tests" % BK["t0"])
	import HzCrescendo as hz
	if hz is not None:
		check("TX", hz._errors == [], "HzCrescendo: no entry point failed during the story tests (%s)" % hz._errors)
	run("LOG", pyErrCheck, "LOG")
	summary()
	finish("tapestry_stories done")


def onTurn(iTurn):
	return
