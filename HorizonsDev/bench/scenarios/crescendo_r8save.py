# Scenario for the bench hook (Python 2.4): round 8 "Crescendo" INSTALLED - Stage 1.7 on a COPY of the player's save.
# Run with ab.py and "stop=^R8 SAVE DONE"; results: bench\CRESCENDO_TESTS.md.  ctl keys:
#   scn_ref=<folder>   r8_types.tsv (every Type of a round-8 batch, from r8tools\r8_counts.py)
#   scn_mode=ai        player 0 stays on AI autoplay (the AI answers its popups): at load the state checks, then
#                      scn_turns BeginGameTurn events; every grant of "The Old Books" (second volume) and every answer to
#                      the Great Filters offer is recorded; at the end: each once, the six founding technologies never
#                      granted, no announced round-8 technology for the granted teams; T lines = turn times
#   scn_mode=human     the AI ends the loaded turn, then player 0 is HUMAN (from the first AI player's turn): the AIs must
#                      wait for the human's books; scn_wait s after player 0's turn the game is saved to scn_savefile (its
#                      popups: r8tools\savepopups.py); then the human's ACCEPT is emulated by calling the first choice's
#                      own callback HzCrescendo.doOldBooks for player 0 (Python cannot press a popup's button): technologies
#                      granted, splash screens, founders; then player 0 back on autoplay and one more game turn: the AIs
#                      take their books after the human
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "tapestry_lib.py"), globals())
execfile(os.path.join(_D, "crescendo_lib.py"), globals())
SV = {"mode": cfg.get("scn_mode", "ai"), "turns": cfgInt("scn_turns", 10), "t0": None, "seen": [], "done": 0, "human": 0, "p0end": None,
	"wait": None, "acq": [], "splash": [], "books": 0, "ev": {}, "emu": None, "after": None, "r8": {}}
DEFAULTS = (("CIVICOPTION_HZ_JUSTICE", "CIVIC_HZ_BLOOD_FEUD"), ("CIVICOPTION_HZ_FOREIGN", "CIVIC_HZ_ISOLATION"),
	("CIVICOPTION_HZ_PURPOSE", "CIVIC_HZ_ENDURANCE"))
EVENTS = ("EVENT_HZ_DA_OLD_BOOKS_2_1", "EVENT_HZ_DA_OLD_BOOKS_2_2", "EVENT_HZ_DF_OFFER_1", "EVENT_HZ_DF_OFFER_2")


class Fake:
	"""stands in for EventTriggeredData: doOldBooks reads only ePlayer"""
	def __init__(self, ePlayer):
		self.ePlayer = ePlayer


def readR8():
	p = os.path.join(cfg.get("scn_ref", ""), "r8_types.tsv")
	rows = open(p).read().replace("\r", "").split("\n")
	for r in rows[1:]:
		f = r.split("\t")
		if len(f) >= 4 and f[3] == "0":
			SV["r8"].setdefault(f[0], []).append(f[1])


def ids(kind):
	out = []
	for t in SV["r8"].get(kind, []):
		i = T(t)
		if i >= 0:
			out.append(i)
	return out


def founders():
	out = []
	for r in xrange(GC.getNumReligionInfos()):
		info = GC.getReligionInfo(r)
		if info.getType().startswith("RELIGION_HZ_"):
			out.append(info.getTechPrereq())
	return out


# ------------------------------------------------------------------------------------------------- at load
def nothingOwned(tag):
	GAME = GC.getGame()
	techs = ids("TechInfo")
	blds = ids("BuildingInfo")
	units = dict([(u, 1) for u in ids("UnitInfo")])
	projs = ids("ProjectInfo")
	civs = [c for c in ids("CivicInfo") if GC.getCivicInfo(c).getType() != "CIVIC_HZ_ENDURANCE"]
	tOwn = []
	for iTeam in xrange(GC.getMAX_TEAMS()):
		team = GC.getTeam(iTeam)
		if not team.isAlive():
			continue
		n = len([1 for t in techs if team.isHasTech(t)])
		if n:
			tOwn.append("team %d: %d" % (iTeam, n))
		for p in projs:
			if team.getProjectCount(p) > 0:
				tOwn.append("team %d project %s" % (iTeam, GC.getProjectInfo(p).getType()))
	bOwn = []
	uOwn = []
	cOwn = []
	for iP in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(iP)
		if not pl.isAlive():
			continue
		nb = 0
		for b in blds:
			nb += pl.getBuildingCount(b)
		if nb:
			bOwn.append("player %d: %d" % (iP, nb))
		nu = len([1 for u in pl.units() if units.has_key(u.getUnitType())])
		if nu:
			uOwn.append("player %d: %d" % (iP, nu))
		cc = [cname(pl.getCivics(o)) for o in xrange(GC.getNumCivicOptionInfos()) if pl.getCivics(o) in civs]
		if cc:
			cOwn.append("player %d: %s" % (iP, cc))
	rel = [GC.getReligionInfo(r).getType() for r in ids("ReligionInfo") if GAME.isReligionFounded(r)]
	cor = [GC.getCorporationInfo(c).getType() for c in ids("CorporationInfo") if GAME.isCorporationFounded(c)]
	check(tag, not (tOwn or bOwn or uOwn or cOwn or rel or cor), "nothing of round 8 is owned at load: technologies / projects %s, buildings %s, "
		"units %s, civics other than the Purpose default %s, religions founded %s, corporations founded %s (checked: %d techs, %d buildings, %d units, "
		"%d projects, %d civics, %d religions, %d corporations)" % (tOwn[:4], bOwn[:4], uOwn[:4], cOwn[:4], rel, cor, len(techs), len(blds), len(units),
		len(projs), len(civs), len(ids("ReligionInfo")), len(ids("CorporationInfo"))))


def defaultsHeld8(tag):
	for optType, civType in DEFAULTS:
		o = T(optType)
		c = T(civType)
		wrong = []
		nP = 0
		for iP in xrange(GC.getMAX_PLAYERS()):
			pl = GC.getPlayer(iP)
			if not pl.isAlive():
				continue
			nP += 1
			if pl.getCivics(o) != c:
				wrong.append("player %d: %s" % (iP, cname(pl.getCivics(o))))
		check(tag, o >= 0 and c >= 0 and not wrong, "every living player (%d, NPC included) holds %s in %s %s" % (nP, civType, optType, wrong[:5]))


def victories8(tag):
	GAME = GC.getGame()
	n = GC.getNumVictoryInfos()
	off = [GC.getVictoryInfo(v).getType() for v in xrange(n) if not GAME.isVictoryValid(v)]
	check(tag, n == 15 and not off, "%d victories, every one valid in the player's game (its save holds 10 switches; rebuilt7g's E1 adds the "
		"rest): %s; Mastery on: %s" % (n, off or "none off", GAME.isVictoryValid(T("VICTORY_TOTAL"))))
	import HzCrescendo
	check(tag, HzCrescendo.selfCheck() == 0, "HzCrescendo.selfCheck() = 0")


def booksAtLoad(tag):
	import HzCrescendo
	rep = HzCrescendo.booksReport()
	fd = dict([(GC.getTechInfo(t).getType(), 1) for t in founders() if t >= 0])
	rows = []
	bad8 = []
	for iP, iTeam, bHuman, lTypes in rep:
		rows.append("player %d (team %d, human %s): %d" % (iP, iTeam, bHuman, len(lTypes)))
		bad8 += [t for t in lTypes if fd.has_key(t)]
		SV.setdefault("grantable", {})[iP] = len(lTypes)
	note(tag, "Old Books 2 at load - what each living player would be granted (booksReport): %s; MIN_GAPS %s" % (rows, HzCrescendo.MIN_GAPS))
	check(tag, not bad8, "no founding technology of the six new religions is among anybody's books: %s" % (bad8[:6] or "none"))
	if rep:
		p0 = [r for r in rep if r[0] == 0]
		if p0:
			note(tag, "player 0 would be granted %d technologies; the first: %s" % (len(p0[0][3]), [t.replace("TECH_HZ_", "") for t in p0[0][3][:12]]))
			# why the others of the pool are not grantable now: the round-8 technologies (minus the six founders) the
			# team does not own and the books leave out, with the prerequisites the team lacks
			pl = GC.getPlayer(0)
			team = GC.getTeam(pl.getTeam())
			got = dict([(t, 1) for t in p0[0][3]])
			iStellar = T("C2C_ERA_GALACTIC")
			rows = []
			nSt = 0
			for t in ids("TechInfo"):
				ty = GC.getTechInfo(t).getType()
				if fd.has_key(ty) or team.isHasTech(t) or got.has_key(ty):
					continue
				if GC.getTechInfo(t).getEra() == iStellar:
					nSt += 1
					continue
				lack = [tname(j) for j in andList(t) if j >= 0 and not team.isHasTech(j)]
				lo = [j for j in orList(t) if j >= 0]
				if lo and not [j for j in lo if team.isHasTech(j)]:
					lack.append("one of " + "/".join([tname(j) for j in lo]))
				rows.append("%s (%s; lacks %s)" % (ty.replace("TECH_HZ_", ""), eraType(GC.getTechInfo(t).getEra()).replace("C2C_ERA_", ""),
					", ".join([x.replace("TECH_", "") for x in lack]) or "nothing - an ancestor chain"))
			note(tag, "round-8 technologies of the pool player 0 does NOT get now: %d of the Stellar era (only for a player in that era), %d "
				"others: %s" % (nSt, len(rows), rows[:60]))


# ------------------------------------------------------------------------------------------------- watching
def _onTechAcq(argsList):
	try:
		SV["acq"].append((GC.getGame().getGameTurn(), int(argsList[0]), int(argsList[1]), int(argsList[2]), bool(argsList[3]),
			bool(GC.getPlayer(0).isHuman())))
	except:
		pass


def watch():
	import CvEventInterface
	CvEventInterface.getEventManager().addEventHandler("techAcquired", _onTechAcq)
	# every grant of the books, real or emulated, goes through HzCrescendo.doOldBooks (the event wrapper looks it up at
	# call time): record the technologies each grant enters (runs r8p1_sa / _sh counted research of a founder as a grant)
	import HzCrescendo
	origBooks = HzCrescendo.doOldBooks

	def recordedBooks(argsList):
		n0 = len(SV["acq"])
		r = origBooks(argsList)
		try:
			SV.setdefault("granted", []).append((GC.getGame().getGameTurn(), int(argsList[1].ePlayer), [a[1] for a in SV["acq"][n0:]]))
		except:
			pass
		return r
	HzCrescendo.doOldBooks = recordedBooks
	import CvScreensInterface
	orig = CvScreensInterface.showTechSplash
	bOpen = SV["mode"] == "human"

	def counted(argsList):
		try:
			SV["splash"].append((GC.getGame().getGameTurn(), int(argsList[0])))
		except:
			pass
		if bOpen:
			return orig(argsList)
		return None
	CvScreensInterface.showTechSplash = counted


def record(where):
	"""new grants of the books, new event answers (books, filters) since the last call"""
	import HzCrescendo
	GAME = GC.getGame()
	while SV["books"] < len(HzCrescendo.booksLog):
		e = HzCrescendo.booksLog[SV["books"]]
		SV["books"] += 1
		note("BOOKS", "%s: game turn %d, player %d (team %d, human now %s) entered %d of %d technologies" % (where, e[0], e[1], e[2],
			GC.getPlayer(e[1]).isHuman(), e[3], e[4]))
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		for nm in EVENTS:
			e = T(nm)
			if e >= 0 and pl.getEventOccured(e) is not None and not SV["ev"].has_key((iP, nm)):
				SV["ev"][(iP, nm)] = GAME.getGameTurn()
				note("EVENT", "%s: player %d (human %s) - %s chosen (game turn %d)" % (where, iP, pl.isHuman(), nm, GAME.getGameTurn()))


def filterMarkers():
	out = {}
	for b in xrange(GC.getNumBuildingInfos()):
		t = GC.getBuildingInfo(b).getType()
		if t.startswith("BUILDING_HZ_FILTERS_"):
			out[t] = b
	return out


def finalChecks():
	import HzCrescendo
	GAME = GC.getGame()
	record("end")
	by = {}
	for e in HzCrescendo.booksLog:
		by.setdefault(e[1], []).append(e)
	twice = [(p, len(v)) for p, v in by.items() if len(v) > 1]
	check("BOOKS", not twice, "nobody entered the books twice: %d grants %s" % (len(HzCrescendo.booksLog), [(e[1], e[3]) for e in HzCrescendo.booksLog]))
	want = [p for p, n in SV.get("grantable", {}).items() if n >= HzCrescendo.MIN_GAPS]
	missing = [p for p in want if not by.has_key(p)]
	note("BOOKS", "players with at least MIN_GAPS grantable technologies at load: %s; granted: %s; not granted: %s" % (want, sorted(by.keys()), missing))
	fd = dict([(t, 1) for t in founders() if t >= 0])
	inBooks = [(g[1], tname(t)) for g in SV.get("granted", []) for t in g[2] if fd.has_key(t)]
	held = [(iTeam, tname(t)) for iTeam in xrange(GC.getMAX_TEAMS()) if GC.getTeam(iTeam).isAlive() for t in fd.keys() if GC.getTeam(iTeam).isHasTech(t)]
	check("BOOKS", not inBooks, "no grant of the books entered a founding technology (%d grants recorded, %d technologies): %s; owned by "
		"research meanwhile: %s" % (len(SV.get("granted", [])), sum([len(g[2]) for g in SV.get("granted", [])]), inBooks[:6] or "none", held[:6] or "none"))
	r8t = dict([(t, 1) for t in ids("TechInfo")])
	ann = [a for a in SV["acq"] if a[4] and r8t.has_key(a[1])]
	ann0 = [a for a in ann if a[2] == GC.getPlayer(0).getTeam()]
	note("BOOKS", "round-8 technologies acquired since the load: %d (announced %d; to team 0: %d, announced to team 0 %d); splash screens asked "
		"for %d %s" % (len([a for a in SV["acq"] if r8t.has_key(a[1])]), len(ann), len([a for a in SV["acq"] if r8t.has_key(a[1]) and a[2] == 0]),
		len(ann0), len(SV["splash"]), [tname(s[1]) for s in SV["splash"]][:10]))
	mk = filterMarkers()
	rows = []
	dbl = []
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		c = [(t.replace("BUILDING_HZ_FILTERS_", ""), pl.getBuildingCount(b)) for t, b in sorted(mk.items()) if pl.getBuildingCount(b)]
		rows.append("player %d: %s" % (iP, c or "-"))
		if sum([n for t, n in c]) > 1:
			dbl.append(iP)
	check("FILTERS", not dbl, "the Great Filters offer was answered at most once per player (markers %s): %s" % (sorted(mk.keys()), rows))
	run("LOG", pyErrCheck, "LOG")


def done(reason):
	if SV["done"]:
		return
	SV["done"] = 1
	run("END", finalChecks)
	summary()
	note("SAVE", "done: %s" % reason)
	log("R8 SAVE DONE")


# ------------------------------------------------------------------------------------------------- the hooks
def onStart():
	GAME = GC.getGame()
	SV["t0"] = GAME.getGameTurn()
	readR8()
	pl = GC.getPlayer(0)
	note("SAVE", "mode %s, game turn %d, player 0: %d cities, %d units, human %s, autoplay %d; tech infos %d" % (SV["mode"], SV["t0"],
		pl.getNumCities(), pl.getNumUnits(), pl.isHuman(), GAME.getAIAutoPlay(0), GC.getNumTechInfos()))
	run("LOAD", nothingOwned, "LOAD")
	run("LOAD", defaultsHeld8, "LOAD")
	run("LOAD", victories8, "LOAD")
	run("BOOKS", booksAtLoad, "BOOKS")
	opts = [GC.getGameOptionInfo(o).getType() for o in xrange(GC.getNumGameOptionInfos()) if GC.getGame().isOption(o)]
	note("OPTIONS", "the player's game: Advanced Espionage %s; options on (%d): %s" % (GC.getGame().isOption(T("GAMEOPTION_ADVANCED_ESPIONAGE")),
		len(opts), [o.replace("GAMEOPTION_", "") for o in opts]))
	run("LOAD", watch)
	if SV["mode"] == "rule8":
		# DA's probe for rule 8 (notes_DA 8b): the Hall of the Ages in the capital of the player's civilization, which owns
		# 20+ capstones and 30+ World Wonders already: The Crafts Remembered alone on its next fifth turn, The Wonders Kept
		# on the very next turn
		cap = pl.getCapitalCity()
		cap.changeHasBuilding(T("BUILDING_HZ_CHRONICLE_HALL"), True)
		import HzCrescendo
		import HzCrescendoData as DD
		team = GC.getTeam(pl.getTeam())
		n7 = len([1 for b, s in DD.CAPSTONES_R7 if T(s) >= 0 and team.getBuildingCount(T(s)) > 0])
		n8 = len([1 for s in DD.CAPSTONES_R8 if T(s) >= 0 and team.getBuildingCount(T(s)) > 0])
		given = []
		if cfgInt("scn_capstones", 0) and n7 + n8 < HzCrescendo.CRAFTS_NEEDED:
			for s in DD.CAPSTONES_R8:
				if n7 + n8 + len(given) >= HzCrescendo.CRAFTS_NEEDED:
					break
				if T(s) >= 0 and team.getBuildingCount(T(s)) <= 0:
					cap.changeHasBuilding(T(s), True)
					given.append(s)
		note("RULE8", "the player's team owns %d round-7 and %d round-8 capstones (Crafts needs %d); given now: %d" % (n7, n8, HzCrescendo.CRAFTS_NEEDED,
			len(given)))
		SV["gl0"] = len(HzCrescendo.grantLog)
		note("RULE8", "game turn %d: the Hall of the Ages given to the capital %s (player 0 owns %d); player 0's fifth turns: (turn + 0) %% 5 == 0" % (
			SV["t0"], asc(cap.getName()), pl.getBuildingCount(T("BUILDING_HZ_CHRONICLE_HALL"))))


def onPlayerBegin(iPlayer, iTurn):
	if SV["done"] or SV["t0"] is None:
		return
	GAME = GC.getGame()
	if SV["mode"] in ("ai", "rule8"):
		keepAutoplay(iPlayer, 50)
	elif SV["mode"] == "human" and not SV["human"] and iPlayer != 0:
		SV["human"] = 1
		GAME.setAIAutoPlay(0, 0)
		note("HUMAN", "player %d begins turn %d: player 0 is human again (isHuman %s, autoplay %d)" % (iPlayer, iTurn, GC.getPlayer(0).isHuman(),
			GAME.getAIAutoPlay(0)))
	elif SV["mode"] == "human" and SV["after"] is not None:
		keepAutoplay(iPlayer, 50)


def onPlayerEnd(iPlayer, iTurn):
	if SV["done"] or SV["t0"] is None:
		return
	run("REC", record, "after player %d's turn %d" % (iPlayer, iTurn))
	if SV["mode"] == "human" and iPlayer == 0 and iTurn > SV["t0"] and SV["p0end"] is None:
		SV["p0end"] = iTurn
		SV["wait"] = time.time() + float(cfg.get("scn_wait", "15"))
		import HzCrescendo
		note("HUMAN", "player 0's turn %d processed (human %s); books entered so far by: %s" % (iTurn, GC.getPlayer(0).isHuman(),
			[(e[1], e[3]) for e in HzCrescendo.booksLog]))


def onTurn(iTurn):
	if SV["done"] or SV["t0"] is None:
		return
	SV["seen"].append(iTurn)
	if SV["mode"] == "ai" and len(SV["seen"]) >= SV["turns"]:
		done("%d BeginGameTurn events" % len(SV["seen"]))
	elif SV["mode"] == "rule8":
		import HzCrescendo
		gl = [g for g in HzCrescendo.grantLog[SV.get("gl0", 0):] if g[1] == 0]
		cr = [g[0] for g in gl if g[3] == "BUILDING_HZ_CHRONICLE_CRAFTS"]
		wo = [g[0] for g in gl if g[3] == "BUILDING_HZ_CHRONICLE_WONDERS"]
		if (cr and wo) or len(SV["seen"]) >= SV["turns"]:
			byT = {}
			for g in gl:
				byT.setdefault(g[0], []).append(g[3])
			ev = []
			for e in xrange(GC.getNumEventInfos()):
				ty = GC.getEventInfo(e).getType()
				if (ty.startswith("EVENT_HZ_DK_CRAFTS") or ty.startswith("EVENT_HZ_DK_WONDERS")) and GC.getPlayer(0).getEventOccured(e) is not None:
					ev.append(ty)
			check("RULE8", cr and wo and wo[0] == cr[0] + 1 and cr[0] % 5 == 0 and len(byT.get(cr[0], [])) == 1, "the Hall of the Ages in the "
				"player's capital: The Crafts Remembered granted in game turn %s (a fifth turn of player 0) ALONE, The Wonders Kept in %s (the next "
				"turn); all of player 0's grants by turn: %s; their events chosen by player 0: %s" % (cr, wo, sorted(byT.items()), ev))
			done("rule 8")
	elif SV["mode"] == "human" and SV["after"] is not None and iTurn > SV["after"] + 1:
		done("one game turn after the emulated answer")


def emulateAccept():
	import HzCrescendo
	GAME = GC.getGame()
	pl = GC.getPlayer(0)
	team = GC.getTeam(pl.getTeam())
	ev = T("EVENT_HZ_DA_OLD_BOOKS_2_1")
	nAcq = len(SV["acq"])
	nSpl = len(SV["splash"])
	nBefore = len([1 for t in xrange(GC.getNumTechInfos()) if team.isHasTech(t)])
	lWould = HzCrescendo.booksReport()
	t0 = time.clock()
	HzCrescendo.doOldBooks((ev, Fake(0)))
	dt = time.clock() - t0
	nAfter = len([1 for t in xrange(GC.getNumTechInfos()) if team.isHasTech(t)])
	new = SV["acq"][nAcq:]
	annT = [a for a in new if a[4]]
	fd = [t for t in founders() if t >= 0]
	r8t = dict([(t, 1) for t in ids("TechInfo")])
	check("BOOKS", nAfter > nBefore and not annT and len(SV["splash"]) == nSpl, "the human's ACCEPT (emulated: the first choice's callback "
		"HzCrescendo.doOldBooks for player 0) entered %d technologies in %.1f s (team 0: %d -> %d; all round 8: %s), none announced (%d "
		"announced, %d splash screens)" % (nAfter - nBefore, dt, nBefore, nAfter, not [a for a in new if not r8t.has_key(a[1])], len(annT),
		len(SV["splash"]) - nSpl))
	check("BOOKS", not [t for t in fd if team.isHasTech(t)], "after the grant team 0 owns none of the six founding technologies")
	SV["after"] = GAME.getGameTurn()
	GAME.setAIAutoPlay(0, 50)
	note("HUMAN", "player 0 back on autoplay for one more game turn: the AIs may now take their books")


def onUpdate():
	if SV["done"] or SV["wait"] is None or time.time() < SV["wait"]:
		return
	SV["wait"] = None
	GAME = GC.getGame()
	import HzCrescendo
	ais = [(e[1], e[3]) for e in HzCrescendo.booksLog if e[1] != 0]
	check("BOOKS", not ais, "while the human had not chosen, no AI player entered its books (human first): grants so far %s" % (
		[(e[1], e[3]) for e in HzCrescendo.booksLog]))
	sp = cfg.get("scn_savefile")
	if sp:
		t0 = time.clock()
		GAME.saveGame(sp)
		note("HUMAN", "saved in %.1f s: %s (popups: r8tools\\savepopups.py)" % (time.clock() - t0, sp))
	run("BOOKS", emulateAccept)
