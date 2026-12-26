# Scenario for the bench hook (Python 2.4): round 8 "Crescendo" INSTALLED - Part 2, Stage 1.4: the Great Filters with
# the REAL Python (HzCrescendo + batch DF's events), new game (bench.py run, C2C_Sol Duel, AI play).  Results:
# bench\CRESCENDO_TESTS.md.
#   player 0 knows the Atomic gateway: the offer must come once (the AI accepts; declining is for humans only) and the
#   first warning / trial come at the paced turns (warning FILTER_GAP turns after the offer, trial TRIAL_DELAY after it).
#   Three added civilizations: U (accepted, unprepared, no gold - the price choice is greyed, "endure it" must be
#   possible and must not cost population), P (accepted, prepared: the technology alternative of every filter), D
#   (declined: nothing may ever fire for it).  In game turn 2 every one of the twelve trials is fired by script for U
#   and P (the record is set as if its warning had come TRIAL_DELAY turns ago, then CyPlayer.trigger: the trial's own
#   PythonCanDo decides) and for D (must not fire); the choice the AI took and what changed are written.
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "tapestry_lib.py"), globals())
execfile(os.path.join(_D, "crescendo_lib.py"), globals())
import HzCrescendo
import HzCrescendoData as DD
PF = {"turns": cfgInt("scn_turns", 35), "t0": None, "done": 0, "seen": [], "U": -1, "P": -1, "D": -1, "ev": {}, "rows": []}


def eraIdx(s):
	return T(s)


def techsUpTo(iP, sEra):
	team = GC.getTeam(GC.getPlayer(iP).getTeam())
	iE = eraIdx(sEra)
	iCap = T("TECH_KARDASHEV_ASCENSION")
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		info = GC.getTechInfo(i)
		if i != iCap and not info.isDisable() and info.getEra() <= iE and not team.isHasTech(i):
			team.setHasTech(i, True, iP, False, False)
			n += 1
	return n


def capitalFor(iP, taken):
	pl = GC.getPlayer(iP)
	c = pl.getCapitalCity()
	if c is not None:
		return c
	p = cityPlot(taken)
	c = newCity(pl, iP, p.getX(), p.getY(), 12, True)
	taken.append((p.getX(), p.getY()))
	return c


def pop(iP):
	n = 0
	for c in GC.getPlayer(iP).cities():
		n += c.getPopulation()
	return n


def dfEvents(iP):
	pl = GC.getPlayer(iP)
	out = []
	for e in xrange(GC.getNumEventInfos()):
		ty = GC.getEventInfo(e).getType()
		if ty.startswith("EVENT_HZ_DF_") and pl.getEventOccured(e) is not None:
			out.append(ty)
	return out


def lessons(iP):
	pl = GC.getPlayer(iP)
	return [s for s in DD.TRACKED if s.find("LESSON") >= 0 and T(s) >= 0 and pl.getBuildingCount(T(s)) > 0]


def setup():
	GAME = GC.getGame()
	taken = startCities()
	pl0 = GC.getPlayer(0)
	n0 = techsUpTo(0, "C2C_ERA_ATOMIC")
	c0 = capitalFor(0, taken)
	ids = {}
	for tag in ("U", "P", "D"):
		iX = addCiv(True, "SETUP")
		if iX < 0:
			iX = addCiv(False, "SETUP")
		if iX < 0:
			bad("SETUP", "no free slot for %s" % tag)
			continue
		PF[tag] = iX
		techsUpTo(iX, "C2C_ERA_ATOMIC")
		c = capitalFor(iX, taken)
		ids[tag] = (iX, asc(c.getName()))
	acc = T(DD.FILTER_ACCEPTED)
	dec = T(DD.FILTER_DECLINED)
	for tag in ("U", "P"):
		if PF[tag] >= 0:
			GC.getPlayer(PF[tag]).getCapitalCity().changeHasBuilding(acc, True)
	if PF["D"] >= 0:
		GC.getPlayer(PF["D"]).getCapitalCity().changeHasBuilding(dec, True)
	if PF["U"] >= 0:
		GC.getPlayer(PF["U"]).setGold(0)
	# P: the technology alternative of every filter; U: none of them (alternatives are ("tech", T) / ("building", B, n) / ("prep", v))
	given = []
	taken = []
	for tag in ("P", "U"):
		if PF[tag] < 0:
			continue
		team = GC.getTeam(GC.getPlayer(PF[tag]).getTeam())
		for row in DD.FILTERS:
			for alt in row[8]:
				if alt[0] != "tech":
					continue
				t = T(alt[1])
				if t < 0:
					continue
				if tag == "P" and not team.isHasTech(t):
					team.setHasTech(t, True, PF[tag], False, False)
					given.append(alt[1])
				elif tag == "U" and team.isHasTech(t):
					team.setHasTech(t, False, PF[tag], False, False)
					taken.append(alt[1])
	note("SETUP", "player 0: %d technologies up to the Atomic era, capital %s; U / P / D: %s; P given the technology alternatives of the filters: %s; "
		"U had to unlearn: %s" % (n0, asc(c0.getName()), ids, given, taken))


def fireAll():
	"""every trial by script for U and P (record: warning TRIAL_DELAY turns ago), and both triggers of every filter for D"""
	GAME = GC.getGame()
	iTurn = GAME.getGameTurn()
	rec = HzCrescendo._records()
	rows = []
	for row in DD.FILTERS:
		k, sEra, sWarn, sTrial, lWarnEv, sReady, sPrice, sEndure, alts = row
		for tag in ("U", "P"):
			iX = PF[tag]
			if iX < 0:
				continue
			pr = HzCrescendo._prec(rec, iX, True)
			pr["f"][k] = [iTurn - HzCrescendo.TRIAL_DELAY, None]
			HzCrescendo._store(rec)
			pl = GC.getPlayer(iX)
			p0, g0, l0, e0 = pop(iX), pl.getGold(), lessons(iX), dfEvents(iX)
			pl.trigger(T(sTrial))
			rec = HzCrescendo._records()
			p1, g1, l1, e1 = pop(iX), pl.getGold(), lessons(iX), dfEvents(iX)
			ch = [e for e in e1 if e not in e0]
			beat = "none"
			for sEv, b in ((sReady, "ready"), (sPrice, "price"), (sEndure, "endure")):
				if sEv in ch:
					beat = b
			r = HzCrescendo._rowRec(rec, iX, k)
			rows.append((k, tag, beat, p1 - p0, g1 - g0, [s.replace("BUILDING_HZ_LESSON_", "") for s in l1 if s not in l0], r[1]))
		iD = PF["D"]
		if iD >= 0:
			plD = GC.getPlayer(iD)
			e0 = dfEvents(iD)
			plD.trigger(T(sWarn))
			plD.trigger(T(sTrial))
			if dfEvents(iD) != e0:
				bad("DECLINED", "filter %d: an event fired for the declining player %d: %s" % (k, iD, [e for e in dfEvents(iD) if e not in e0]))
	PF["rows"] = rows
	for k, tag, beat, dp, dg, les, rt in rows:
		note("TRIAL", "filter %d, %s: choice %s, population %+d, gold %+d, lessons %s, trial recorded in turn %s" % (k, tag, beat, dp, dg, les, rt))
	u = [r for r in rows if r[1] == "U"]
	p = [r for r in rows if r[1] == "P"]
	check("TRIAL", len(u) == 12 and not [r for r in u if r[2] != "endure" or r[3] < 0], "unprepared and without gold (U): all 12 trials fired by "
		"script, 'endure it' taken every time and never cost population: %s" % ([(r[0], r[2], r[3]) for r in u if r[2] != "endure" or r[3] < 0] or "held"))
	check("TRIAL", len(p) == 12 and not [r for r in p if r[2] != "ready"], "prepared (P, the technology alternative): all 12 trials fired, the "
		"'we were ready' choice taken every time: %s" % ([(r[0], r[2]) for r in p if r[2] != "ready"] or "held"))
	check("TRIAL", not [r for r in rows if r[6] is None], "every fired trial is in the record (hzFilterRecord): missing %s" % ([(r[0], r[1]) for r in rows
		if r[6] is None] or "none"))


def onStart():
	PF["t0"] = GC.getGame().getGameTurn()
	run("SETUP", setup)


def onTurn(iTurn):
	if PF["done"] or PF["t0"] is None:
		return
	PF["seen"].append(iTurn)
	k = iTurn - PF["t0"]
	for iP in [0, PF["U"], PF["P"], PF["D"]]:
		if iP < 0:
			continue
		for ty in dfEvents(iP):
			if not PF["ev"].has_key((iP, ty)):
				PF["ev"][(iP, ty)] = iTurn
				note("EVENT", "game turn %d: player %d - %s" % (iTurn, iP, ty))
	if k == 2:
		run("TRIAL", fireAll)
	if len(PF["seen"]) >= PF["turns"]:
		end()


def end():
	PF["done"] = 1
	offer = sorted([(t, ty) for (iP, ty), t in PF["ev"].items() if iP == 0 and ty.startswith("EVENT_HZ_DF_OFFER")])
	pl0 = GC.getPlayer(0)
	check("OFFER", len(offer) == 1 and pl0.getBuildingCount(T(DD.FILTER_ACCEPTED)) == 1, "player 0 (AI, Atomic gateway): the offer came once and was "
		"accepted: %s; ACCEPTED marker %d" % (offer, pl0.getBuildingCount(T(DD.FILTER_ACCEPTED))))
	warn = sorted([(t, ty) for (iP, ty), t in PF["ev"].items() if iP == 0 and ty.find("_WARN_") >= 0])
	trial = sorted([(t, ty) for (iP, ty), t in PF["ev"].items() if iP == 0 and ty.find("_TRIAL_") >= 0])
	note("PACE", "player 0's own filters (natural pacing, %d turns watched): offer %s, warnings %s, trials %s (expected: the first warning %d turns "
		"after the offer, its trial %d after that)" % (len(PF["seen"]), offer, warn, trial, HzCrescendo.FILTER_GAP, HzCrescendo.TRIAL_DELAY))
	if offer and warn:
		check("PACE", warn[0][0] - offer[0][0] >= HzCrescendo.FILTER_GAP, "the first warning came %d turns after the offer (at least %d)" % (
			warn[0][0] - offer[0][0], HzCrescendo.FILTER_GAP))
	if warn and trial:
		check("PACE", trial[0][0] - warn[0][0] >= HzCrescendo.TRIAL_DELAY, "its trial came %d turns after the warning (at least %d)" % (
			trial[0][0] - warn[0][0], HzCrescendo.TRIAL_DELAY))
	if PF["D"] >= 0:
		d = [(ty, t) for (iP, ty), t in PF["ev"].items() if iP == PF["D"]]
		check("DECLINED", not d and not dfEvents(PF["D"]), "declined (player %d): nothing of the Filters ever fired in %d turns, also not when every "
			"warning and trial was triggered by script: %s" % (PF["D"], len(PF["seen"]), d or "none"))
	run("LOG", pyErrCheck, "LOG")
	summary()
	log("R8 P2F DONE")
	finish("crescendo_p2f done")
