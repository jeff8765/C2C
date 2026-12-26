# Scenario for the bench hook (Python 2.4, tabs): round 11 "Grandeur" - BENCH_BRIEF_R11 B3, the Python batch LG
# (HzGrandeur.py: Ages of Glory, the surveyors' question and the prospectors, the story pacer), checklist G1-G12 of
# staging\LG\notes_LG.md section 9 and review_LG.md "Only the real game can show".  r11-bench, 2026-11-28.
# Lines "R11 OK <test>" / "R11 FAIL <test>" / "R11 <test>"; files in the run folder (lg_turns.tsv, lg_msgs.tsv, ...).
#
# Observation without changing LG: HzGrandeur.pulse / storyTurn / canAsk are wrapped (module attributes; the wrappers in
# CvRandomEventInterface look them up at every call) to count calls and time them; HzGrandeur.CyInterface is replaced
# by a recorder that forwards every call, so the messages LG sends can be read (to whom, which text, which icon).
#
# scn_mode=newgame   (a new C2C_Sol Duel game, autorun=1: every seat AI) G1 G2 G3 G4 G5 G6 G8 + no popup + pulse cost:
#    T1-T4 no column-25 technology: the pulse is never called, no "HzGrandeur:" line;  T5 TECH_TRADE to team 0;
#    T6 capstone KILN in player 0's capital -> T7 an Age of n turns (n = max(4, golden-age length // 3));
#    T9 capstone GUILD during the golden age -> lengthened by n;  T12 three capstones (TOMB, FEAST, NET) in one turn ->
#    three Ages on three consecutive turns;  T17 team 0 meets team 1 (not team 2); capstones for player 1 and player 2
#    -> both AIs' golden ages grow, player 0 is told of player 1's Age only;  scn_savefile: the game saved at T22
#    (G7's first half), then the end.  Never: an EVENT_HZ_LG_PULSE_1 / SURVEYORS event on record for anyone (= no popup).
# scn_mode=reload    (ctl:loadfile = the newgame save) G7: three turns: no Age repeated, agesReport keeps the turns.
# scn_mode=save      (a COPY of the player's save, ab.py / ctl:loadfile, player 0 kept on AI autoplay) G9 / G9b / G9c:
#    scn_choice=yes|no: HzGrandeur.setTestMode(True, 0 | 2) (the active player is asked although on autoplay; with 2
#    the AI must take choice 2); scn_choice=auto: no test switch (review B5: under autoplay nothing is ever asked and
#    nothing placed).  At load: a column-25 technology (scn_gate, default TECH_HZ_LIME_MORTAR) for team 0.  Every turn:
#    pulse time of player 0 (the prospecting step), the reading, the question (EVENT_HZ_LG_SURVEYORS_1 / _2 on record),
#    every deposit checked on the map (its plot: our resource, no city, no improvement, not touching another copy of
#    it); scn_turns turns, scn_savefile saved at the end (for a reload run).
# scn_mode=savereload (ctl:loadfile = a save of mode save) G9b's reload: no second question, no deposit in the reload
#    turn, the reading again, the record unchanged.
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "grandeur_lib.py"), globals())
LG = {"mode": cfg.get("scn_mode", "newgame"), "t0": None, "done": 0, "calls": {}, "times": {}, "msgs": [], "turns": [],
	"start": None, "ga": {}, "plan": {}, "ages0": 0, "placed": [], "seen": 0, "prevAsk": None}
CAP = "BUILDING_HZ_CAPSTONE_"


def HZ():
	try:
		import HzGrandeur
		return HzGrandeur
	except:
		fail("import HzGrandeur")
		return None


# ------------------------------------------------------------------------------------------------ instruments
def _wrap(mod, name):
	orig = getattr(mod, name)
	if getattr(orig, "_r11", None):
		return

	def timed(argsList):
		t = time.clock()
		r = orig(argsList)
		dt = time.clock() - t
		try:
			who = int(argsList[0].ePlayer)
		except:
			who = -1
		k = (name, who)
		LG["calls"][k] = LG["calls"].get(k, 0) + 1
		turn = GC.getGame().getGameTurn()
		tk = (name, turn)
		LG["times"][tk] = LG["times"].get(tk, 0.0) + dt
		if who == 0:
			LG["times"][(name + "0", turn)] = LG["times"].get((name + "0", turn), 0.0) + dt
		return r
	timed._r11 = 1
	setattr(mod, name, timed)


class _Recorder:
	"""stands in for CyInterface inside HzGrandeur: records addMessage, forwards everything"""
	def __init__(self, real):
		self.real = real

	def addMessage(self, *a):
		try:
			LG["msgs"].append((GC.getGame().getGameTurn(), int(a[0]), flat(a[3]), a[6] is not None and str(a[6]) or "", int(a[8]), int(a[9])))
		except:
			LG["msgs"].append((GC.getGame().getGameTurn(), -1, "?", "", -1, -1))
		return self.real.addMessage(*a)

	def __getattr__(self, n):
		return getattr(self.real, n)


def instrument():
	m = HZ()
	if m is None:
		return False
	for n in ("pulse", "storyTurn", "canAsk"):
		_wrap(m, n)
	real = CyInterface()
	m.CyInterface = lambda: _Recorder(real)
	note("INSTR", "HzGrandeur.pulse / storyTurn / canAsk wrapped (count + time); HzGrandeur.CyInterface records addMessage")
	return True


def pyDbgLines():
	txt = liveLog("PythonDbg.log")
	if txt is None:
		return None
	return [l for l in txt.replace("\r", "").split("\n") if l.find("HzGrandeur") >= 0]


def eventsOnRecord():
	"""[(player, event Type)] of every LG event any player has on record (a fired trigger = a popup for a human)"""
	out = []
	evs = []
	for ty in ("EVENT_HZ_LG_PULSE_1", "EVENT_HZ_LG_SURVEYORS_1", "EVENT_HZ_LG_SURVEYORS_2"):
		e = T(ty)
		if e >= 0:
			evs.append((e, ty))
	for i in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive():
			continue
		for e, ty in evs:
			if pl.getEventOccured(e) is not None:
				out.append((i, ty))
	return out


def ageN(pl):
	return max(4, pl.getGoldenAgeLength() // 3)


def capital(iPlayer):
	pl = GC.getPlayer(iPlayer)
	c = pl.getCapitalCity()
	if c is None or c.getID() < 0:
		for x in pl.cities():
			return x
		return None
	return c


def give(iPlayer, word):
	b = T(CAP + word)
	c = capital(iPlayer)
	if b < 0 or c is None:
		bad("AGE", "cannot give %s%s to player %d (building %d, city %s)" % (CAP, word, iPlayer, b, c))
		return False
	c.changeHasBuilding(b, True)
	note("AGE", "turn %d: %s%s put into %s of player %d (golden-age turns now %d, length %d, n %d)" % (GC.getGame().getGameTurn(), CAP, word,
		asc(c.getName()), iPlayer, GC.getPlayer(iPlayer).getGoldenAgeTurns(), GC.getPlayer(iPlayer).getGoldenAgeLength(), ageN(GC.getPlayer(iPlayer))))
	return True


def newAges(m, iPlayer):
	return [a for a in m.ageLog[LG["ages0"]:] if a[1] == iPlayer]


# ------------------------------------------------------------------------------------------------ mode newgame
def farCity(iPlayer):
	"""a city as far as possible from player 0's capital (so that team 0 does not meet the new civilization)"""
	MAP = GC.getMap()
	c0 = capital(0)
	best = None
	bd = -1
	good = ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH", "TERRAIN_SCRUB", "TERRAIN_DESERT", "TERRAIN_TAIGA")
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.isWater() or p.isCity() or p.isPeak() or p.getOwner() != -1 or p.getNumUnits() > 0:
			continue
		if GC.getTerrainInfo(p.getTerrainType()).getType() not in good:
			continue
		d = 0
		if c0 is not None:
			d = dist((c0.getX(), c0.getY()), (p.getX(), p.getY()))
		if d > bd:
			bd = d
			best = p
	if best is None:
		return None
	note("G8", "the new civilization's city at (%d, %d), %d plots from player 0's capital" % (best.getX(), best.getY(), bd))
	return newCity(GC.getPlayer(iPlayer), iPlayer, best.getX(), best.getY(), 4, True)


def ensureCity(iPlayer):
	pl = GC.getPlayer(iPlayer)
	if pl.getNumCities() > 0:
		return capital(iPlayer)
	p = cityPlot(startCities())
	if p is None:
		return None
	return newCity(pl, iPlayer, p.getX(), p.getY(), 6, True)


def ngStart():
	m = HZ()
	sc = m.selfCheck()
	check("G1", sc == [], "HzGrandeur.selfCheck(): %d problems %s" % (len(sc), sc[:8]))
	check("G1", len(m.D.CAPSTONES) == 69 and len(m.D.STORIES) == 60 and len(m.D.PROSPECT) == 14,
		"HzGrandeurData: %d capstones (want 69), %d stories (want 60), %d prospect resources (want 14)" % (len(m.D.CAPSTONES), len(m.D.STORIES), len(m.D.PROSPECT)))
	pyErrCheck("G1")
	instrument()
	for i in (0, 1):
		ensureCity(i)
	LG["ages0"] = len(m.ageLog)


def ngTurn(n):
	m = HZ()
	G = GC.getGame()
	p0 = GC.getPlayer(0)
	t = G.getGameTurn()
	calls = 0
	for k in LG["calls"].keys():
		if k[0] == "pulse":
			calls += LG["calls"][k]
	LG["turns"].append("%d\t%d\t%d\t%d\t%.2f" % (t, calls, p0.getGoldenAgeTurns(), len(m.ageLog), 1000.0 * LG["times"].get(("pulse", t - 1), 0.0)))
	if n <= 4:
		lines = pyDbgLines() or []
		check("G2", calls == 0 and not [l for l in lines if l.startswith("HzGrandeur:")],
			"turn %d, no column-25 technology yet: pulse calls %d (want 0), 'HzGrandeur:' lines %d" % (t, calls, len([l for l in lines if l.startswith("HzGrandeur:")])))
	if n == 5:
		iT = T("TECH_TRADE")
		GC.getTeam(p0.getTeam()).setHasTech(iT, True, 0, False, False)
		note("G3", "turn %d: TECH_TRADE (column %d) given to team 0" % (t, GC.getTechInfo(iT).getGridX()))
	if n == 7:
		st, rep = m.prospectReport()
		# a new map: the engine has placed WM's resources (a small map can lack ground for some); in this all-AI game a
		# missing one is placed WITHOUT a question (record ask = 2, "a game without a human seat")
		check("G3", calls > 0 and st is not None and len(st.get("seen", [])) == 14 and (not st.get("set") or st.get("ask") in (None, 2)),
			"the pulse runs (%d calls); the prospectors looked at %s resources on this NEW map, missing %s, ask %s, deposits %d" % (
			calls, st and len(st.get("seen", [])), st and st.get("set"), st and st.get("ask"), len(m.prospectLog)))
	if n == 22:
		st, rep = m.prospectReport()
		note("G3", "turn 22 (all-AI game): record ask %s, deposits %s, map counts %s" % (st and st.get("ask"), m.prospectLog, [(r[0].replace("BONUS_HZ_", ""), r[1]) for r in rep]))
	if n == 6:
		LG["ga"]["k0"] = p0.getGoldenAgeTurns()
		give(0, "KILN")
	if n == 7:
		a = newAges(m, 0)
		g = p0.getGoldenAgeTurns()
		check("G4", len(a) == 1 and a[0][2] == CAP + "KILN" and a[0][3] == ageN(p0) and g in (ageN(p0), ageN(p0) - 1),
			"Age of the Kiln for player 0: ageLog %s, golden-age turns now %d (n %d, length %d)" % (a, g, ageN(p0), p0.getGoldenAgeLength()))
		rep = [r for r in m.agesReport(0) if r[0] == CAP + "KILN"]
		check("G4", rep and rep[0][1] == 1 and rep[0][2] is not None, "agesReport(0) KILN: %s" % rep)
	if n == 9:
		LG["ga"]["g0"] = p0.getGoldenAgeTurns()
		give(0, "GUILD")
	if n == 10:
		a = newAges(m, 0)
		g = p0.getGoldenAgeTurns()
		want = LG["ga"]["g0"] - 1 + ageN(p0)
		check("G5", len(a) == 2 and a[1][2] == CAP + "GUILD" and a[1][4] and abs(g - want) <= 1,
			"Age of the Guild during the golden age: ageLog %s; golden-age turns %d before, %d now (want about %d = remaining + n)" % (a[1:], LG["ga"]["g0"], g, want))
	if n == 12:
		for w in ("TOMB", "FEAST", "NET"):
			give(0, w)
		LG["ga"]["t12"] = t
	if n in (13, 14, 15, 16):
		a = newAges(m, 0)
		LG["ga"]["n%d" % n] = len(a)
	if n == 16:
		got = [LG["ga"].get("n%d" % k) for k in (13, 14, 15, 16)]
		turns = [x[0] for x in newAges(m, 0)[2:]]
		check("G6", got == [3, 4, 5, 5] and len(turns) == 3 and turns[1] == turns[0] + 1 and turns[2] == turns[1] + 1,
			"three capstones in one turn: Ages so far after turns 13-16 %s (want 3 4 5 5), turns of the three Ages %s (consecutive)" % (got, turns))
	if n == 17:
		t0, t1 = GC.getPlayer(0).getTeam(), GC.getPlayer(1).getTeam()
		GC.getTeam(t0).meet(t1, False)
		p2 = addCiv(False, "G8")
		LG["ga"]["p2"] = p2
		if p2 >= 0:
			farCity(p2)
		LG["ga"]["ai"] = {}
		for i in (1, p2):
			if i >= 0 and GC.getPlayer(i).isAlive():
				ensureCity(i)
				# the pulse runs only for a player whose team knows a column-25 technology (its OrPreReqs) - an AI
				# that builds a capstone always does (the capstone's own technology lies beyond)
				GC.getTeam(GC.getPlayer(i).getTeam()).setHasTech(T("TECH_TRADE"), True, i, False, False)
				LG["ga"]["ai"][i] = GC.getPlayer(i).getGoldenAgeTurns()
				give(i, "KILN")
		note("G8", "team 0 met team %d: %s; team %d met: %s" % (t1, GC.getTeam(t0).isHasMet(t1), p2 >= 0 and GC.getPlayer(p2).getTeam() or -1,
			p2 >= 0 and GC.getTeam(t0).isHasMet(GC.getPlayer(p2).getTeam())))
		LG["ga"]["m17"] = len(LG["msgs"])
	if n == 19:
		res = []
		okAll = True
		for i in LG["ga"].get("ai", {}).keys():
			a = newAges(m, i)
			g = GC.getPlayer(i).getGoldenAgeTurns()
			res.append("player %d: Ages %d, golden-age turns %d -> %d" % (i, len(a), LG["ga"]["ai"][i], g))
			if len(a) != 1 or g <= LG["ga"]["ai"][i]:
				okAll = False
		check("G8", okAll and len(res) == 2, "capstones of two AIs: %s" % "; ".join(res))
		msgs = LG["msgs"][LG["ga"]["m17"]:]
		to0 = [x for x in msgs if x[1] == 0]
		met = GC.getPlayer(1).getCivilizationShortDescription(0)
		p2 = LG["ga"].get("p2", -1)
		unmet = p2 >= 0 and GC.getPlayer(p2).getCivilizationShortDescription(0) or u"-"
		a1 = [x for x in to0 if x[2].find(asc(met)) >= 0]
		a2 = [x for x in to0 if x[2].find(asc(unmet)) >= 0]
		check("G8", len(a1) == 1 and a1[0][4] == -1 and not a2,
			"player 0 told of the met civilization's Age once, without an arrow (x %s); of the unmet one %d times: %s" % (
			a1 and a1[0][4], len(a2), [x[2][:90] for x in to0]))
	if n == 22:
		ev = eventsOnRecord()
		check("POPUP", not ev, "no LG event on record for any player (a fired trigger would be a popup for a human): %s" % ev)
		own = [x for x in LG["msgs"] if x[1] == 0]
		note("MSG", "%d messages of HzGrandeur, %d to player 0: %s" % (len(LG["msgs"]), len(own), " | ".join([x[2][:80] for x in own[:8]])))
		wfile("lg_msgs.tsv", ["%d\t%d\t%s\t%s\t%d\t%d" % x for x in LG["msgs"]])
		costs = [1000.0 * v for k, v in LG["times"].items() if k[0] == "pulse"]
		if costs:
			note("COST", "pulse time per game turn (all players): mean %.2f ms, max %.2f ms over %d turns" % (sum(costs) / len(costs), max(costs), len(costs)))
		sp = cfg.get("scn_savefile")
		if sp:
			GC.getGame().saveGame(sp)
			rep = [r for r in m.agesReport(0) if r[2] is not None]
			wfile("lg_ages_saved.tsv", ["%s\t%d\t%s" % r for r in rep])
			note("G7", "saved at turn %d to %s (%d bytes): player 0's proclaimed Ages %s" % (t, sp, os.path.isfile(sp) and os.path.getsize(sp) or -1, rep))
		wfile("lg_turns.tsv", ["turn\tpulse_calls_total\tgolden_age_turns_p0\tageLog\tpulse_ms_prev_turn"] + LG["turns"])
		pyErrCheck("END")
		summary()
		log("R11 LG DONE")
		finish("grandeur_lg newgame")
		LG["done"] = 1


# ------------------------------------------------------------------------------------------------ mode reload (G7)
def rlStart():
	m = HZ()
	instrument()
	LG["ages0"] = len(m.ageLog)
	rep = [r for r in m.agesReport(0) if r[2] is not None]
	LG["plan"]["rep"] = rep
	note("G7", "loaded at turn %d: player 0's proclaimed Ages from the record %s" % (GC.getGame().getGameTurn(), rep))
	check("G7", len(rep) >= 5, "the record survived the save: %d proclaimed capstones of player 0 (want 5)" % len(rep))


def rlTurn(n):
	m = HZ()
	if n >= 3:
		rep = [r for r in m.agesReport(0) if r[2] is not None]
		again = newAges(m, 0)
		check("G7", not again and rep == LG["plan"]["rep"], "three turns after the reload: no Age repeated (%s), the record unchanged (%s)" % (again, rep == LG["plan"]["rep"]))
		pyErrCheck("END")
		summary()
		log("R11 LG DONE")
		finish("grandeur_lg reload")
		LG["done"] = 1


# ------------------------------------------------------------------------------------------------ mode save (G9)
def svStart():
	m = HZ()
	G = GC.getGame()
	instrument()
	ch = cfg.get("scn_choice", "yes")
	if ch == "yes":
		m.setTestMode(True, 0)
	elif ch == "no":
		m.setTestMode(True, 2)
	gate = cfg.get("scn_gate", "TECH_HZ_LIME_MORTAR")
	g = T(gate)
	tm = GC.getTeam(GC.getPlayer(0).getTeam())
	if g >= 0 and not tm.isHasTech(g):
		tm.setHasTech(g, True, 0, False, False)
	note("G9", "turn %d: mode save, choice %s, gate %s (column %d) given to team 0; WM resources on the map: %s" % (G.getGameTurn(), ch, gate,
		g >= 0 and GC.getTechInfo(g).getGridX() or -1, [(r[0].replace("BONUS_HZ_", ""), r[1]) for r in m.prospectReport()[1]]))
	LG["start"] = G.getGameTurn()
	LG["ages0"] = len(m.ageLog)
	LG["placed0"] = len(m.prospectLog)


def checkPlot(m, entry):
	"""a deposit: (turn, Type, x, y, kind, owner) - its plot now: our resource, no city, no improvement, no other copy
	of the same resource touching it"""
	MAP = GC.getMap()
	turn, ty, x, y, kind, owner = entry
	p = MAP.plot(x, y)
	b = T(ty)
	why = []
	if p.getBonusType(-1) != b:
		why.append("resource on the plot is %d" % p.getBonusType(-1))
	if p.isCity():
		why.append("a city")
	if p.getImprovementType() >= 0:
		why.append("improvement %d" % p.getImprovementType())
	try:
		if p.hasAnyImprovement():
			why.append("a complementary improvement")
	except:
		pass
	for dx in (-1, 0, 1):
		for dy in (-1, 0, 1):
			if dx or dy:
				q = MAP.plot(x + dx, y + dy)
				if q is not None and q.getBonusType(-1) == b and q.getX() >= 0:
					why.append("touches another copy at (%d, %d)" % (q.getX(), q.getY()))
	return why


def svTurn(n):
	m = HZ()
	G = GC.getGame()
	t = G.getGameTurn()
	st, rep = m.prospectReport()
	ask = None
	if st is not None and st.has_key("ask"):
		ask = st["ask"]
	ev = [x for x in eventsOnRecord() if x[1].find("SURVEYORS") >= 0]
	scan = m._scan
	read = scan is not None and "%s" % scan.get("done") or "-"
	new = m.prospectLog[LG["placed0"] + len(LG["placed"]):]
	for e in new:
		why = checkPlot(m, e)
		LG["placed"].append(e)
		if why:
			bad("G9P", "deposit %s at (%d, %d) turn %d (%s): %s" % (e[1], e[2], e[3], e[0], e[4], why))
	ms0 = 1000.0 * LG["times"].get(("pulse0", t - 1), 0.0)
	msAll = 1000.0 * LG["times"].get(("pulse", t - 1), 0.0)
	LG["turns"].append("%d\t%s\t%s\t%s\t%d\t%d\t%.2f\t%.2f\t%s" % (t, read, ask, ",".join(["%d:%s" % x for x in ev]), len(new), len(LG["placed"]), ms0, msAll,
		";".join(["%s@%d,%d/%s" % (e[1].replace("BONUS_HZ_", ""), e[2], e[3], e[4]) for e in new])))
	if LG["prevAsk"] is None and ask is not None:
		note("G9", "turn %d: the question was answered %s; LG events on record %s; deposits before the answer: %d" % (t, ask, ev, len(LG["placed"]) - len(new)))
		LG["askTurn"] = t
		check("G9", len(LG["placed"]) - len(new) == 0, "nothing placed before the answer (deposits before: %d)" % (len(LG["placed"]) - len(new)))
	LG["prevAsk"] = ask
	# one deposit per game turn at most
	if len(new) > 1:
		bad("G9P", "turn %d: %d deposits in one turn %s" % (t, len(new), new))
	if n >= cfgInt("scn_turns", 30):
		svEnd(m, st, rep, ev)


def svEnd(m, st, rep, ev):
	G = GC.getGame()
	ch = cfg.get("scn_choice", "yes")
	# the question was asked once = ONE "answered" line (the bGlobal event stays on record only a few turns - seen in
	# run r11b3_sy: on record for every player in turns 1514-1516, then gone)
	nEv = len([l for l in (pyDbgLines() or []) if l.find("the question was answered") >= 0])
	if ch == "yes":
		check("G9", st is not None and st.get("ask") == 1 and nEv == 1, "choice yes: record ask %s, answered lines %d (want ask 1, ONE)" % (st and st.get("ask"), nEv))
		check("G9b", len(LG["placed"]) > 0, "deposits after yes: %d %s" % (len(LG["placed"]), [(e[1].replace("BONUS_HZ_", ""), e[0], e[4]) for e in LG["placed"][:20]]))
		g = [e for e in LG["placed"] if e[4] == "guarantee"]
		note("G9b", "guarantee copies %d (owner of the plot: %s)" % (len(g), [e[5] for e in g]))
	elif ch == "no":
		check("G9c", st is not None and st.get("ask") == 0 and not LG["placed"] and nEv == 1,
			"choice no: record ask %s, deposits %d, answered lines %d (want 0 / 0 / one)" % (st and st.get("ask"), len(LG["placed"]), nEv))
		try:
			import HzTapestry
			lNew = [GC.getBonusInfo(b).getType() for b in HzTapestry._newMapBonuses()]
			wm = [x for x in lNew if x in [p[0] for p in m.D.PROSPECT]]
			check("G9c", not wm, "round 7's prospector set (%d resources) holds none of WM's 14: %s" % (len(lNew), wm))
		except:
			fail("G9c round 7 set")
	else:
		check("G9a", st is None or not st.has_key("ask"), "under AI autoplay without the test switch: no answer on record (record %s)" % (st and dict([(k, st[k]) for k in st.keys() if k in ("ask", "done", "gall")])))
		check("G9a", not LG["placed"] and nEv == 0, "under AI autoplay: deposits %d, answered lines %d, events on record %s (want none)" % (len(LG["placed"]), nEv, ev))
		lines = pyDbgLines() or []
		check("G9a", not [l for l in lines if l.find("without a human seat") >= 0], "no 'a game without a human seat' line (%d HzGrandeur lines)" % len(lines))
	byRes = {}
	for e in LG["placed"]:
		byRes[e[1]] = byRes.get(e[1], 0) + 1
	note("G9", "deposits by resource: %s; map counts now: %s" % (sorted(byRes.items()), [(r[0].replace("BONUS_HZ_", ""), r[1], r[2]) for r in rep]))
	read = [l.split("\t") for l in LG["turns"]]
	ms = [float(r[6]) for r in read if r[6] != "0.00"]
	if ms:
		note("COST", "player 0's pulse (the prospecting step) on the Giant map: mean %.1f ms, max %.1f ms over %d turns; per turn: %s" % (
			sum(ms) / len(ms), max(ms), len(ms), " ".join([r[6] for r in read])))
	wfile("lg_save_turns.tsv", ["turn\treading_done\task\tquestion_events\tnew_deposits\tdeposits\tpulse_p0_ms\tpulse_all_ms\twhat"] + LG["turns"])
	wfile("lg_deposits.tsv", ["%d\t%s\t%d\t%d\t%s\t%d" % e for e in LG["placed"]])
	sp = cfg.get("scn_savefile")
	if sp:
		G.saveGame(sp)
		note("G9", "saved at turn %d to %s (%d bytes); record %s" % (G.getGameTurn(), sp, os.path.isfile(sp) and os.path.getsize(sp) or -1,
			st and dict([(k, st[k]) for k in st.keys() if k in ("ask", "done", "gall", "t", "last")])))
	pyErrCheck("END")
	summary()
	log("R11 LG DONE")
	finish("grandeur_lg save")
	LG["done"] = 1


def srStart():
	m = HZ()
	instrument()
	st, rep = m.prospectReport()
	LG["plan"]["st"] = st and dict([(k, st[k]) for k in st.keys() if k in ("ask", "t", "done", "gall")])
	LG["placed0"] = len(m.prospectLog)
	LG["start"] = GC.getGame().getGameTurn()
	note("G9b", "reloaded at turn %d: record %s" % (LG["start"], LG["plan"]["st"]))


def srTurn(n):
	m = HZ()
	t = GC.getGame().getGameTurn()
	new = m.prospectLog[LG["placed0"]:]
	ev = [x for x in eventsOnRecord() if x[1].find("SURVEYORS") >= 0]
	if n == 1:
		check("G9b", not [e for e in new if e[0] == LG["start"]], "no deposit in the reload turn (%s)" % [e for e in new if e[0] == LG["start"]])
	if n >= cfgInt("scn_turns", 18):
		st, rep = m.prospectReport()
		cur = st and dict([(k, st[k]) for k in st.keys() if k in ("ask", "t", "done", "gall")])
		nA = len([l for l in (pyDbgLines() or []) if l.find("the question was answered") >= 0])
		check("G9b", nA == 0 and cur.get("ask") == LG["plan"]["st"].get("ask") and cur.get("t") == LG["plan"]["st"].get("t"),
			"after the reload: no second answer (answered lines in this session %d), events on record %s, answer and wanted counts unchanged (%s / %s)" % (nA, ev, cur.get("ask"), cur.get("t") == LG["plan"]["st"].get("t")))
		note("G9b", "deposits after the reload: %d (first at turn %s)" % (len(new), new and new[0][0]))
		pyErrCheck("END")
		summary()
		log("R11 LG DONE")
		finish("grandeur_lg savereload")
		LG["done"] = 1


# ------------------------------------------------------------------------------------------------ hook entry points
def onStart():
	LG["t0"] = GC.getGame().getGameTurn()
	try:
		mode = LG["mode"]
		if HZ() is None:
			bad("G1", "HzGrandeur cannot be imported")
			finish("no HzGrandeur")
			return
		if mode == "newgame":
			run("G1", ngStart)
		elif mode == "reload":
			run("G7", rlStart)
		elif mode == "save":
			run("G9", svStart)
		elif mode == "savereload":
			run("G9b", srStart)
	except:
		fail("grandeur_lg onStart")


def onTurn(iTurn):
	if LG["done"] or LG["t0"] is None:
		return
	n = iTurn - LG["t0"]
	mode = LG["mode"]
	try:
		if mode == "newgame":
			ngTurn(n)
		elif mode == "reload":
			rlTurn(n)
		elif mode == "save":
			svTurn(n)
		elif mode == "savereload":
			srTurn(n)
	except:
		fail("grandeur_lg onTurn %d" % iTurn)


def onPlayerBegin(iPlayer, iTurn):
	# loaded saves: keep player 0 on AI autoplay (the hook's autoplay is reset at player 0's turn start)
	if not LG["done"] and iPlayer == 0 and LG["mode"] in ("save", "savereload", "reload"):
		GC.getGame().setAIAutoPlay(0, 50)
