# Scenario for the bench hook (Python 2.4): round 7 "Tapestry" in a loaded save (a COPY of the player's game).
# Run with ab.py and "stop=^R7S DONE" (commands and results: bench\TAPESTRY_TESTS.md).  ctl keys:
#   scn_pass=base  the game WITHOUT round 7 (baseline): the state at load and after player 0's first turn
#   scn_pass=a     round 7 installed, player 0 on AI autoplay: T2 / G2 at load, then the Old Books as the engine fires
#                  them (the AI takes choice 1): who was granted what, in how many seconds, announced or not, splash
#                  screens.  scn_more=N watches N more turns (no second question, no player without research, civic
#                  changes of every AI).  scn_savefile=<path>: T6 on the big game - when the game turn after the
#                  grants begins, new civics are set by script, a new technology is queued, the state is written to
#                  state_at_save.tsv and the game is saved there (load it with tapestry_roundtrip.py and compare).
#                  The TX author's own probe (tapestry_probe.py) runs alongside, if it lies next to this file.
#   scn_pass=c     round 7 installed, player 0 HUMAN when its turn starts: the five cheapest new technologies, queued
#                  at load, must finish in ONE turn (the human research queue); the Old Books must be offered to the
#                  human (a popup that nobody answers; the calls the popup makes are recorded) and grant nothing
#   scn_names=1    list every gap Type at load
# Files written to the run's folder: state_load.tsv, state_after_p0.tsv, state_at_save.tsv (tapestry_lib.stateLines).
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "tapestry_lib.py"), globals())
SV = {"pass": cfg.get("scn_pass", "a"), "calls": {"can": [], "defer": [], "help": [], "do": []}, "seen": 0, "done": 0,
	"self": 0, "noresearch": {}, "wait": None, "civ": {}, "probe": None, "gaps": {}, "more": cfgInt("scn_more", 0)}


class D:
	"""stands in for EventTriggeredData: the hooks read only ePlayer"""
	def __init__(self, ePlayer):
		self.ePlayer = ePlayer


def players(tag):
	"""one line per living player; returns {player: (team, techs, new techs, era, research, queue)}"""
	rows = {}
	for iP in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(iP)
		if not pl.isAlive():
			continue
		n, nNew = techCounts(pl.getTeam())
		team = GC.getTeam(pl.getTeam())
		rows[iP] = (pl.getTeam(), n, nNew, pl.getCurrentEra(), pl.getCurrentResearch(), pl.getLengthResearchQueue())
		if pl.isNPC():
			continue
		log("R7 SAVE %s player %d team %d (%s, era %d, %d cities, human %s, disabled %s): techs %d (new %d), research %s, "
			"queue %d, adjacent %d, tech score %d, overflow %d, anarchy %d" % (tag, iP, pl.getTeam(), civName(pl), pl.getCurrentEra(),
			pl.getNumCities(), pl.isHuman(), pl.isHumanDisabled(), n, nNew, tshort(pl.getCurrentResearch()),
			pl.getLengthResearchQueue(), team.getNumAdjacentResearch(), pl.getTechScore(), pl.getOverflowResearch(), pl.getAnarchyTurns()))
	return rows


def civicWatch(iTurn):
	"""civic changes of every player that is no NPC since the last look (the AI plays all of them, player 0 too)"""
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		cur = civicsOf(pl)
		old = SV["civ"].get(iP)
		if old is not None and len(old) == len(cur):
			for o in xrange(len(cur)):
				if cur[o] != old[o]:
					tag = ""
					if isNewCivic(cur[o]):
						tag = " [a new civic]"
					log("R7 G5 SAVE turn %d player %d (%s, %d cities): %s: %s -> %s%s" % (iTurn, iP, civName(pl), pl.getNumCities(),
						oshort(o), cshort(old[o]), cshort(cur[o]), tag))
					SV.setdefault("civchanges", []).append((iTurn, iP, o, old[o], cur[o]))
		SV["civ"][iP] = cur


# ------------------------------------------------------------------------------------------------- T2 / G2 at load
def expectNow(team, i):
	"""researchable right now by the prerequisite lists alone (OR: any one owned, AND: every enabled one owned)"""
	lo = orList(i)
	if lo:
		got = False
		for j in lo:
			if j >= 0 and team.isHasTech(j):
				got = True
				break
		if not got:
			return False
	for j in andList(i):
		if j >= 0 and not GC.getTechInfo(j).isDisable() and not team.isHasTech(j):
			return False
	return True


def t2load():
	n = GC.getNumTechInfos()
	fl = newFlags()
	check("T2", n == cfgInt("scn_ntech", 1085), "the save loaded with %d tech infos (%d of them TECH_HZ_)" % (n, numNew()))
	bads = []
	nTeams = 0
	for iTeam in xrange(GC.getMAX_TEAMS()):
		team = GC.getTeam(iTeam)
		if not team.isAlive():
			continue
		nTeams += 1
		for i in xrange(n):
			if fl[i] and (team.isHasTech(i) or team.getResearchProgress(i) != 0):
				bads.append("team %d %s" % (iTeam, tshort(i)))
	check("T2", not bads, "no living team (%d teams, NPC included) owns a new technology or has progress on one %s" % (nTeams, bads[:6]))
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		team = GC.getTeam(pl.getTeam())
		adj = {}
		for k in xrange(team.getNumAdjacentResearch()):
			adj[team.getAdjacentResearch(k)] = 1
		nExp = 0
		wrong = []
		for i in xrange(n):
			if not fl[i] or GC.getTechInfo(i).isDisable():
				continue
			e = expectNow(team, i)
			c = pl.canResearch(i, True, True)
			if e:
				nExp += 1
			if e != c or (e and not adj.has_key(i)):
				wrong.append("%s lists %s canResearch %s adjacent %s" % (tshort(i), e, c, adj.has_key(i)))
		holes = []
		for i in xrange(n):
			if fl[i] or not team.isHasTech(i):
				continue
			miss = [j for j in andList(i) if j >= 0 and fl[j] and not team.isHasTech(j)]
			lo = orList(i)
			if lo and not [j for j in lo if j >= 0 and team.isHasTech(j)]:
				miss += [j for j in lo if j >= 0 and fl[j]]
			if miss:
				holes.append(i)
		check("T2", not wrong, "player %d (%s): %d new technologies are researchable now - canResearch(N, True, True) and the "
			"team's adjacency list (%d entries) agree with the prerequisite lists %s; it owns %d old technologies whose new "
			"prerequisite it lacks (e.g. %s)" % (iP, civName(pl), nExp, len(adj), wrong[:4], len(holes), [tshort(i) for i in holes[:4]]))


def g2load():
	nO = GC.getNumCivicOptionInfos()
	nC = GC.getNumCivicInfos()
	check("G2", nO == cfgInt("scn_noptions", 17) and nC == cfgInt("scn_ncivic", 253), "%d civic options, %d civics" % (nO, nC))
	defaultsHeld("G2")


# ------------------------------------------------------------------------------------------------- the Old Books
def _wrap(mod, nm, key):
	orig = getattr(mod, nm)

	def wrapped(argsList):
		a0 = len(R7["acq"])
		t = time.clock()
		res = orig(argsList)
		try:
			if not SV["self"]:
				iP = int(argsList[-1].ePlayer)
				SV["calls"][key].append((GC.getGame().getGameTurn(), iP, bool(GC.getPlayer(iP).isHuman()), res, time.clock() - t, a0, len(R7["acq"])))
		except:
			pass
		return res
	setattr(mod, nm, wrapped)


def wrapEntryPoints():
	"""pass-through recorders on the four entry points the engine calls (CvRandomEventInterface.hzTapestry*)"""
	import CvRandomEventInterface as REI
	for nm, key in (("hzTapestryCanOldBooks", "can"), ("hzTapestryCanDefer", "defer"), ("hzTapestryOldBooksHelp", "help"),
			("hzTapestryDoOldBooks", "do")):
		_wrap(REI, nm, key)


def oldBooksLoad():
	import HzTapestry
	import CvRandomEventInterface as REI
	SV["trigger"] = T("EVENTTRIGGER_HZ_OLD_BOOKS")
	SV["ev"] = (T("EVENT_HZ_OLD_BOOKS_1"), T("EVENT_HZ_OLD_BOOKS_2"))
	check("TX", SV["trigger"] >= 0 and SV["ev"][0] >= 0 and SV["ev"][1] >= 0, "the Old Books trigger and its two events are loaded (trigger id %d, event ids %s)" % (SV["trigger"], SV["ev"]))
	wrapEntryPoints()
	SV["self"] = 1
	t = time.clock()
	gaps = gapsNow()
	dt = time.clock() - t
	for iPlayer in sorted(gaps.keys()):
		lTypes = gaps[iPlayer]
		SV["gaps"][iPlayer] = len(lTypes)
		pl = GC.getPlayer(iPlayer)
		can = REI.hzTapestryCanOldBooks((D(iPlayer),))
		check("TX", bool(can) == (len(lTypes) >= HzTapestry.MIN_GAPS), "load: player %d team %d (%s, %d cities): %d gaps, canOldBooks %s" % (
			iPlayer, pl.getTeam(), civName(pl), pl.getNumCities(), len(lTypes), can))
		if cfg.get("scn_names") == "1" and lTypes:
			log("R7 TX load player %d gaps: %s" % (iPlayer, " ".join([s[len(HZT):] for s in lTypes])))
	note("TX", "gapReport for %d players took %.3f s" % (len(gaps), dt))
	for label in ("first", "again"):
		t = time.clock()
		nTrue = 0
		for iPlayer in xrange(GC.getMAX_PC_PLAYERS()):
			if REI.hzTapestryCanOldBooks((D(iPlayer),)):
				nTrue += 1
		note("TX", "trigger test for all %d player slots (%s): %.4f s, True for %d" % (GC.getMAX_PC_PLAYERS(), label, time.clock() - t, nTrue))
	txt = REI.hzTapestryOldBooksHelp((SV["ev"][0], D(0)))
	pl = GC.getPlayer(0)
	check("TX", isText(txt) and asc(txt).find("%d" % SV["gaps"].get(0, -1)) >= 0, "help text of choice 1 for player 0 names its %d gaps: '%s'" % (
		SV["gaps"].get(0, -1), flat(txt)[:420]))
	note("TX", "canDefer (choice 2) for player 0 at load (isHuman %s, humanDisabled %s): %s" % (pl.isHuman(), pl.isHumanDisabled(),
		REI.hzTapestryCanDefer((SV["ev"][1], D(0)))))
	SV["self"] = 0
	check("TX", HzTapestry._errors == [], "HzTapestry._errors at load: %s" % HzTapestry._errors)


def grants(iAfter):
	import HzTapestry
	while SV["seen"] < len(HzTapestry.grantLog):
		g = HzTapestry.grantLog[SV["seen"]]
		SV["seen"] += 1
		szTime = "not measured"
		if g[4] is not None:
			szTime = "%.2f s" % g[4]
		log("R7 TX GRANT game turn %d: player %d (team %d) - %d technologies entered, %s (seen after player %d's turn)" % (
			g[0], g[1], g[2], g[3], szTime, iAfter))


def oldBooksResult(iTurn):
	import HzTapestry
	fl = newFlags()
	granted = {}
	for g in HzTapestry.grantLog:
		granted[g[2]] = granted.get(g[2], 0) + g[3]
	gaps = gapsNow()
	for iP in sorted(SV["gaps"].keys()):
		pl = GC.getPlayer(iP)
		if not pl.isAlive():
			note("TX", "player %d is no longer alive" % iP)
			continue
		if SV["pass"] == "c" and iP == 0:
			continue
		g0 = SV["gaps"][iP]
		g1 = len(gaps.get(iP, []))
		n, nNew = techCounts(pl.getTeam())
		occ = oldBooksAsked(pl)
		nGr = granted.get(pl.getTeam(), 0)
		if g0 >= HzTapestry.MIN_GAPS:
			check("TX", g1 == 0 and occ == [1] and 0 < nGr <= g0 and nNew >= nGr, "player %d (%s): %d gaps at load -> %d now; %d technologies "
				"entered by the Old Books; the team owns %d new technologies; choices on record %s (1 = enter them in the records)" % (
				iP, civName(pl), g0, g1, nGr, nNew, occ))
		else:
			check("TX", nGr == 0 and not occ, "player %d (%s): %d gaps at load (fewer than %d): not asked, nothing entered (choices %s)" % (
				iP, civName(pl), g0, HzTapestry.MIN_GAPS, occ))
	# what the grants announced: every technology the callback gave must come without announcement
	# (run r7sa, 2026-11-14: while an AI team was granted, the player's team received technologies too - it shares every
	# technology two teams it has met know (CvTeam::updateTechShare -> setHasTech(tech, true, NO_PLAYER, true, true)), and
	# those come WITH announcement. They are counted apart here: the grant itself is judged by the granted team alone.)
	nAll = 0
	loud = []
	notNew = []
	slow = []
	others = {}
	for c in SV["calls"]["do"]:
		iTeam = GC.getPlayer(c[1]).getTeam()
		part = [a for a in R7["acq"][c[5]:c[6]] if a[2] == iTeam]
		for a in R7["acq"][c[5]:c[6]]:
			if a[2] != iTeam:
				o = others.setdefault((a[2], a[3], a[4]), [])
				o.append(tshort(a[1]))
		nAll += len(part)
		loud += [tshort(a[1]) for a in part if a[4]]
		notNew += [tshort(a[1]) for a in part if not fl[a[1]]]
		slow.append("player %d: %d techs in %.2f s" % (c[1], len(part), c[4]))
	if SV["pass"] != "c":
		check("TX", SV["calls"]["do"] and not loud and not notNew, "the engine called the grant %d times (%s): %d technologies for the granted "
			"teams, all TECH_HZ_ %s, all with bAnnounce False %s" % (len(SV["calls"]["do"]), "; ".join(slow), nAll, notNew[:4], loud[:4]))
	for key in sorted(others.keys()):
		note("TX", "DURING the grants of other teams, team %d acquired %d technologies through the engine (player %d, bAnnounce %s - tech "
			"sharing, CvTeam::updateTechShare): %s" % (key[0], len(others[key]), key[1], key[2], " ".join([t[3:] for t in others[key]])))
		sp = [tshort(s[1]) for s in R7["splash"] if fl[s[1]]]
		check("TX", not sp, "no splash screen for a technology entered by the Old Books (splash screens opened since load: %d %s)" % (
			len(R7["splash"]), [tshort(s[1]) for s in R7["splash"]][:8]))
	asked = SV["calls"]["defer"]
	note("TX", "engine calls: canOldBooks %d (True %d), canDefer %d %s, help %d, grant %d" % (len(SV["calls"]["can"]),
		len([c for c in SV["calls"]["can"] if c[3]]), len(asked), [(c[1], c[2], c[3]) for c in asked][:8], len(SV["calls"]["help"]),
		len(SV["calls"]["do"])))
	check("TX", HzTapestry._errors == [], "HzTapestry._errors after the turn: %s" % HzTapestry._errors)


# ------------------------------------------------------------------------------- pass c: the human research queue
def queueCheap():
	"""the five cheapest new technologies player 0 can research now go into its research queue (they must all finish
	in player 0's next turn: CvPlayer::doMultipleResearch works a human's queue while the overflow lasts)"""
	pl = GC.getPlayer(0)
	team = GC.getTeam(pl.getTeam())
	fl = newFlags()
	cands = []
	for i in xrange(len(fl)):
		if fl[i] and pl.canResearch(i, True, True):
			cands.append((team.getResearchCost(i), i))
	cands.sort()
	pick = cands[:5]
	SV["queued"] = [i for c, i in pick]
	oks = []
	first = True
	for c, i in pick:
		oks.append(pl.pushResearch(i, first))
		first = False
	tot = 0
	for c, i in pick:
		tot += c
	rate = -1
	if pick:
		rate = pl.calculateResearchRate(pick[0][1])
	check("T3", len(pick) == 5 and not [1 for x in oks if not x] and pl.getLengthResearchQueue() == 5 and pl.getCurrentResearch() == pick[0][1],
		"player 0's research queue replaced by the five cheapest new technologies %s: pushResearch %s, queue length %d, total cost %d, "
		"research rate %d per turn, overflow %d" % (["%s=%d" % (tshort(i), c) for c, i in pick], oks, pl.getLengthResearchQueue(), tot, rate,
		pl.getOverflowResearch()))


def humanResult(iTurn):
	import HzTapestry
	pl = GC.getPlayer(0)
	fl = newFlags()
	mine = [a for a in R7["acq"][SV.get("acq0", 0):] if a[2] == pl.getTeam()]
	got = [a[1] for a in mine]
	q = SV.get("queued", [])
	if cfg.get("scn_noqueue") == "1":
		# the popup picture run: nothing is queued, so that no splash screen and no change-civics popup of a
		# researched technology stands in front of the Old Books
		note("T3", "nothing queued (scn_noqueue): player 0 (human %s) acquired this turn %s" % (pl.isHuman(), [tshort(i) for i in got]))
	else:
		check("T3", len(q) == 5 and not [i for i in q if i not in got], "player 0 (human %s) finished all five queued new technologies in ONE turn "
		"(turn %d): acquired this turn %s; announced (bAnnounce) %s; research now %s, queue %d, overflow %d" % (pl.isHuman(), iTurn,
		[tshort(i) for i in got], [a[4] for a in mine], tshort(pl.getCurrentResearch()), pl.getLengthResearchQueue(), pl.getOverflowResearch()))
	nSplash = len([a for a in mine if a[4] and a[3] == GC.getGame().getActivePlayer()])
	note("T3", "technologies of this turn that raise a splash popup for the active player (bAnnounce, CvEventManager.onTechAcquired): %d" % nSplash)
	cans = [c for c in SV["calls"]["can"] if c[1] == 0 and c[0] == iTurn]
	okc = cans and cans[-1][2] and cans[-1][3]
	n, nNew = techCounts(pl.getTeam())
	occ = oldBooksAsked(pl)
	gr = [g for g in HzTapestry.grantLog if g[2] == pl.getTeam()]
	n0 = SV.get("newAtBegin", 0)
	check("TX", okc and not gr and not occ and nNew == n0 + len([i for i in got if fl[i]]), "the Old Books for the HUMAN player 0: the engine asked "
		"canOldBooks %d time(s) this turn, last answer %s with isHuman %s - CvPlayer::trigger then queues the popup (CvPlayer.cpp 22853-22858); "
		"nothing entered (grants %d), no choice on record %s; new technologies owned %d = %d when the turn began (tech sharing) + the "
		"researched ones; gaps left %d" % (len(cans), cans and cans[-1][3], cans and cans[-1][2], len(gr), occ, nNew, n0, len(gapsNow().get(0, []))))


# --------------------------------------------------------------------------------------------- T6 on the big game
def t6write():
	GAME = GC.getGame()
	fl = newFlags()
	SV["saved"] = 1
	own = []
	for iP in pcPlayers():
		n, nNew = techCounts(GC.getPlayer(iP).getTeam())
		own.append("player %d: %d" % (iP, nNew))
	pl = GC.getPlayer(0)
	sets = []
	for o in xrange(GC.getNumCivicOptionInfos()):
		best = -1
		for c in xrange(GC.getNumCivicInfos()):
			if GC.getCivicInfo(c).getCivicOptionType() == o and isChoice(c) and pl.canDoCivics(c):
				best = c
		if best >= 0 and (o >= 15 or len(sets) < 3) and pl.getCivics(o) != best:
			old = pl.getCivics(o)
			pl.setCivics(o, best)
			sets.append((o, old, best))
	inUse = len([1 for c in civicsOf(pl) if isChoice(c)])
	check("T6", inUse >= 2, "player 0 runs %d new civics (set by script now: %s)" % (inUse,
		["%s: %s -> %s" % (oshort(o), cshort(old), cshort(c)) for o, old, c in sets]))
	for iP in pcPlayers()[1:]:
		p2 = GC.getPlayer(iP)
		if p2.getNumCities() == 0 or [1 for c in civicsOf(p2) if isChoice(c)]:
			continue
		for c in xrange(GC.getNumCivicInfos()):
			if isChoice(c) and p2.canDoCivics(c):
				o = GC.getCivicInfo(c).getCivicOptionType()
				old = p2.getCivics(o)
				p2.setCivics(o, c)
				note("T6", "player %d: %s set by script in %s (was %s)" % (iP, cshort(c), oshort(o), cshort(old)))
				break
		break
	cand = [i for i in xrange(len(fl)) if fl[i] and pl.canResearch(i, False, True)]
	if cand:
		r = pl.pushResearch(cand[0], False)
		note("T6", "player 0: %s appended to the research queue (pushResearch %s); queue length %d" % (tshort(cand[0]), r, pl.getLengthResearchQueue()))
	else:
		note("T6", "player 0 has no new technology left to queue")
	SV["civ"] = {}
	nLines = dumpState("state_at_save.tsv")
	sp = cfg.get("scn_savefile")
	t = time.clock()
	GAME.saveGame(sp)
	dt = time.clock() - t
	try:
		sz = os.path.getsize(sp)
	except:
		sz = -1
	check("T6", sz > 100000, "game saved to %s at the start of game turn %d: %d bytes in %.2f s; new technologies owned: %s; state written (%d lines)" % (
		sp, GAME.getGameTurn(), sz, dt, ", ".join(own), nLines))


# ------------------------------------------------------------------------------------------------------- the run
def rh6count(tag):
	"""RH6: for every re-homed building of the table (ctl:scn_rehome) the cities of player 0 that have it / where it
	is active: {type: (has, active)}"""
	path = cfg.get("scn_rehome", "")
	if not path or not os.path.exists(path):
		return None
	f = open(path, "r")
	lines = f.readlines()
	f.close()
	types = []
	for line in lines[1:]:
		parts = line.rstrip("\r\n").split("\t")
		if len(parts) >= 4 and parts[1] == "building" and T(parts[0]) >= 0 and parts[0] not in types:
			types.append(parts[0])
	pl = GC.getPlayer(0)
	out = {}
	nH = 0
	nA = 0
	kinds = 0
	for ty in types:
		i = T(ty)
		has = 0
		act = 0
		for c in pl.cities():
			if c.hasBuilding(i):
				has += 1
				if c.isActiveBuilding(i):
					act += 1
		out[ty] = (has, act)
		nH += has
		nA += act
		if has:
			kinds += 1
	note("RH6", "%s (game turn %d): player 0 has %d cities; the %d re-homed buildings of the table stand %d times in them, %d of them active; "
		"%d kinds are present" % (tag, GC.getGame().getGameTurn(), pl.getNumCities(), len(types), nH, nA, kinds))
	return out


def rh6compare():
	a = SV.get("rh6")
	if a is None:
		return
	b = rh6count("at the end")
	team = GC.getTeam(GC.getPlayer(0).getTeam())
	lost = []
	explained = []
	off = []
	more = 0
	for ty in sorted(a.keys()):
		h0, a0 = a[ty]
		h1, a1 = b[ty]
		if h1 > h0:
			more += h1 - h0
		if h1 < h0:
			words = "%s %d -> %d" % (ty.replace("BUILDING_", ""), h0, h1)
			if team.isObsoleteBuilding(T(ty)):
				explained.append(words + " (obsolete for the team now)")
			else:
				lost.append(words)
		if (h1 - a1) > (h0 - a0):
			off.append("%s inactive in %d -> %d cities" % (ty.replace("BUILDING_", ""), h0 - a0, h1 - a1))
	check("RH6", not lost and not off, "the re-homed buildings in player 0's cities, load against the end of the run (%d cities -> %d): none vanished "
		"%s, none went inactive %s; taken away by an obsolete technology: %s; newly built copies: %d" % (SV.get("rh6cities", -1),
		GC.getPlayer(0).getNumCities(), lost[:10], off[:10], explained[:6] or "none", more))


def r7built(tag):
	"""round-7 buildings standing per civilization (Types from r7_lists.tsv next to this file)"""
	if not SV.has_key("r7b"):
		b = []
		path = cfg.get("scn_lists", os.path.join(os.path.dirname(cfg["scenario"]), "r7_lists.tsv"))
		try:
			f = open(path, "r")
			for line in f.readlines():
				parts = line.split("\t")
				if len(parts) >= 3 and parts[0] == "B" and T(parts[1]) >= 0:
					b.append(T(parts[1]))
			f.close()
		except:
			pass
		SV["r7b"] = b
	out = {}
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		n = 0
		kinds = {}
		for c in pl.cities():
			for i in SV["r7b"]:
				if c.hasBuilding(i):
					n += 1
					kinds[i] = 1
		out[iP] = (n, len(kinds.keys()), pl.getNumCities())
	note("R7OWN", "%s: round-7 buildings standing per civilization (player: buildings / kinds / cities): %s" % (tag,
		", ".join(["%d: %d / %d / %d" % (iP, v[0], v[1], v[2]) for iP, v in sorted(out.items())])))
	return out


def onStart():
	GAME = GC.getGame()
	SV["t0"] = GAME.getGameTurn()
	pl = GC.getPlayer(0)
	log("R7 SAVE pass %s: game turn %d, tech infos %d (TECH_HZ_ %d), civic infos %d, civic options %d, active player %d, player 0 isHuman %s "
		"humanDisabled %s autoplay %d, No Events option %s" % (SV["pass"], SV["t0"], GC.getNumTechInfos(), numNew(), GC.getNumCivicInfos(),
		GC.getNumCivicOptionInfos(), GAME.getActivePlayer(), pl.isHuman(), pl.isHumanDisabled(), GAME.getAIAutoPlay(0),
		GAME.isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS)))
	if (SV["pass"] == "base") != (numNew() == 0):
		bad("SAVE", "pass '%s' does not fit the game: it has %d TECH_HZ_ technologies (the baseline pass needs the game without the test "
			"stage, every other pass needs the stage)" % (SV["pass"], numNew()))
		done()
		return
	SV["load"] = run("SAVE", players, "load") or {}
	run("SAVE", dumpState, "state_load.tsv")
	SV["rh6"] = run("RH6", rh6count, "at load")
	SV["rh6cities"] = pl.getNumCities()
	SV["r7own0"] = run("R7OWN", r7built, "at load")
	for iP in pcPlayers():
		SV["civ"][iP] = civicsOf(GC.getPlayer(iP))
	if SV["pass"] == "base":
		check("T2", GC.getNumCivicOptionInfos() == 15, "baseline: no round-7 technology, %d tech infos, %d civics in 15 civic options" % (
			GC.getNumTechInfos(), GC.getNumCivicInfos()))
		return
	run("SAVE", watchTechs)
	run("SAVE", watchSplash, SV["pass"] != "c")
	run("T2", t2load)
	run("G2", g2load)
	run("TX", oldBooksLoad)
	if SV["pass"] == "a":
		SV["probe"] = probeLoad()
		probe("onStart")


def probe(name, *args):
	SV["self"] = 1
	probeCall(SV["probe"], name, *args)
	SV["self"] = 0


def done():
	if SV["done"]:
		return
	SV["done"] = 1
	if SV["pass"] != "base" and numNew() > 0:
		run("TXB", probeResult, SV["probe"])
		run("RH6", rh6compare)
		own = run("R7OWN", r7built, "at the end")
		if own and SV["more"] >= 5:
			builders = [iP for iP, v in own.items() if v[0] > 0]
			check("R7OWN", len(builders) > 0, "%d turns after the grants %d of %d civilizations have built round-7 buildings by themselves: %s" % (
				SV["more"], len(builders), len(own), builders))
		run("LOG", pyErrCheck, "LOG")
	summary()
	log("R7S DONE")
	if cfg.get("scn_finish") == "1":
		finish("tapestry_save done")		# under bench.py run (picture runs); ab.py stops at the line above


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer != 0 or SV["done"] or not SV.has_key("t0"):
		return
	GAME = GC.getGame()
	pl = GC.getPlayer(0)
	b = (pl.isHuman(), pl.isHumanDisabled(), GAME.getAIAutoPlay(0))
	if SV["pass"] == "c":
		# the human must be at the controls when the turn's research and events run
		GAME.setAIAutoPlay(0, 0)
	else:
		# keep the AI at the controls: it answers the popups of the human slot (as atlas_save_probe.py does)
		GAME.setAIAutoPlay(0, 50)
	log("R7 SAVE player 0 begins turn %d: isHuman %s humanDisabled %s autoplay %d -> isHuman %s humanDisabled %s autoplay %d" % (
		iTurn, b[0], b[1], b[2], pl.isHuman(), pl.isHumanDisabled(), GAME.getAIAutoPlay(0)))
	if not SV.get("acqSummary") and R7["acq"]:
		# what every team acquired between the load and player 0's next turn (the AI players' part of the loaded turn)
		SV["acqSummary"] = 1
		by = {}
		for a in R7["acq"]:
			by.setdefault((a[2], a[3], a[4]), []).append(a[1])
		for key in sorted(by.keys()):
			civ = []
			for i in by[key]:
				civ += [cshort(c) for c in xrange(GC.getNumCivicInfos()) if GC.getCivicInfo(c).getTechPrereq() == i]
			log("R7 TX before player 0's turn %d: team %d acquired %d technologies (player %d, bAnnounce %s), %d of them new; civics they open: %d %s" % (
				iTurn, key[0], len(by[key]), key[1], key[2], len([i for i in by[key] if isNew(i)]), len(civ), civ[:12]))
	SV["acq0"] = len(R7["acq"])
	if not SV.has_key("newAtBegin"):
		SV["newAtBegin"] = techCounts(pl.getTeam())[1]
	if SV["pass"] == "c" and not SV.has_key("queued") and cfg.get("scn_noqueue") != "1":
		# only now: during the AI players' part of the loaded turn the player's team may receive the cheapest new
		# technologies through tech sharing (run r7sa), and a technology it owns leaves the research queue
		run("T3", queueCheap)
	if SV["pass"] == "a":
		probe("onPlayerBegin", iPlayer, iTurn)


def onTurn(iTurn):
	if SV["done"] or not SV.has_key("t0"):
		return
	try:
		if SV["pass"] != "a":
			return
		probe("onTurn", iTurn)
		# onTurn(n) = the engine's BeginGameTurn event: every player has finished game turn n, the number has not gone up
		# yet.  After turn t0 + 1 every team has been through its Old Books (the AI players in turn t0, player 0 in t0 + 1).
		if iTurn >= SV["t0"] + 1 and cfg.get("scn_savefile") and not SV.get("saved"):
			run("T6", t6write)
			if SV.get("endAfterSave"):
				done()
	except:
		fail("R7 SAVE onTurn")
		bad("SAVE", "exception in onTurn")


def onPlayerEnd(iPlayer, iTurn):
	if SV["done"] or not SV.has_key("t0"):
		return
	try:
		staged = SV["pass"] != "base"
		if staged:
			grants(iPlayer)
			probe("onPlayerEnd", iPlayer, iTurn)
		if iPlayer != 0 or iTurn <= SV["t0"]:
			return
		k = iTurn - SV["t0"]
		rows = players("after player 0's turn %d" % iTurn)
		if k == 1:
			dumpState("state_after_p0.tsv")
			for iP, r in sorted(rows.items()):
				l = SV["load"].get(iP)
				if l is not None and not GC.getPlayer(iP).isNPC():
					note("SAVE", "player %d over the first turn: techs %d -> %d, new %d -> %d, era %d -> %d, research %s -> %s, queue %d -> %d" % (
						iP, l[1], r[1], l[2], r[2], l[3], r[3], tshort(l[4]), tshort(r[4]), l[5], r[5]))
		civicWatch(iTurn)
		if not staged:
			done()
			return
		import HzTapestry
		if k == 1:
			if SV["pass"] == "c":
				run("T3", humanResult, iTurn)
			run("TX", oldBooksResult, iTurn)
			SV["grants1"] = len(HzTapestry.grantLog)
		elif SV["pass"] == "a":
			check("TX", len(HzTapestry.grantLog) == SV.get("grants1", 0), "turn %d: nobody was asked a second time (grants so far %d)" % (
				iTurn, len(HzTapestry.grantLog)))
		if SV["pass"] == "c":
			# a human turn that nobody ends: give the popups a moment to open, then report what the engine asked for
			SV["wait"] = time.time() + float(cfg.get("scn_wait", "25"))
			return
		for iP in pcPlayers():
			pl = GC.getPlayer(iP)
			if pl.getCurrentResearch() == -1 and pl.getNumCities() > 0:
				SV["noresearch"][iP] = SV["noresearch"].get(iP, 0) + 1
				if SV["noresearch"][iP] == 2:
					bad("T5", "player %d has had no current research for 2 rounds in a row (turn %d)" % (iP, iTurn))
			else:
				SV["noresearch"][iP] = 0
		if k >= 1 + SV["more"]:
			if SV["more"] > 0:
				check("T5", not [1 for v in SV["noresearch"].values() if v >= 2], "%d more turns played after the grants: no player "
					"without research two rounds in a row; civic changes seen: %d" % (SV["more"], len(SV.get("civchanges", []))))
			if cfg.get("scn_savefile") and not SV.get("saved"):
				SV["endAfterSave"] = 1		# the save is written when the next game turn begins
				return
			done()
	except:
		fail("R7 SAVE onPlayerEnd")
		bad("SAVE", "exception in onPlayerEnd")
		done()


def onUpdate():
	if SV["done"] or SV["wait"] is None or time.time() < SV["wait"]:
		return
	SV["wait"] = None
	try:
		pl = GC.getPlayer(0)
		defer = [c for c in SV["calls"]["defer"] if c[1] == 0]		# the AI players' own calls (always False) do not count
		note("TX", "pass c, %s s after player 0's turn was processed (human %s): the popup's calls for player 0 - canDefer %s, help text %d %s; "
			"splash screens asked for %d %s" % (cfg.get("scn_wait", "25"), pl.isHuman(), [(c[1], c[2], c[3]) for c in defer],
			len([c for c in SV["calls"]["help"] if c[1] == 0]), [flat(c[3])[:200] for c in SV["calls"]["help"] if c[1] == 0][:1], len(R7["splash"]),
			[tshort(s[1]) for s in R7["splash"]][:8]))
		if defer:
			check("TX", not [1 for c in defer if not (c[2] and c[3])], "the popup was built for the human player 0 with choice 2 "
				"('let the scholars work through them') available: canDefer True in every call (%d)" % len(defer))
		else:
			note("TX", "the event popup was not opened within the wait (no canDefer call from the engine): the offer itself is proven "
				"by canOldBooks True for a human player, the popup's two buttons are not")
	except:
		fail("R7 SAVE onUpdate")
	if cfg.get("scn_shots") == "1":
		# a picture run (bench.py run ... ctl:loadfile=<copy> ctl:wake=1 ctl:front=1 ctl:scn_finish=1): the popup as it stands
		shot("oldbooks_popup")
		do(done)
		return
	done()
