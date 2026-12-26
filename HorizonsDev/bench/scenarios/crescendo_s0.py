# Scenario for the bench hook (Python 2.4): round 8 "Crescendo", STAGE 0 - the engine variants on today's game
# (round 7 installed, nothing of round 8).  Run with ab.py on a COPY of the player's save; commands and results:
# bench\CRESCENDO_TESTS.md.  ctl keys:
#   scn_dll=rebuilt6|rebuilt7|rebuilt7g   the DLL of the run (the expectations depend on it)
#   scn_savevic=10|11   victories stored in the loaded save (offline: engine\save_victories.py)
#   scn_mode=e1    at load, READ-ONLY (after the hook's load digests): E1 victory switches, the Dyson Swarm
#                  Coordinator in the player's cities, F0 font characters of religions / corporations / the unchanged
#                  symbol classes and their glyph widths (CyInterface.determineWidth); "R8 S0 READY".
#                  scn_after=1: when player 0's first turn has been processed (the hook writes its FP line first, so
#                  the digests up to that line are untouched) the DESTRUCTIVE part: the Coordinator's conditions given
#                  by script, canConstruct; the F1 food test (a city of 1,000 / 1,100 citizens); then "R8 S0 DONE".
#   scn_mode=long  as e1, then scn_turns turns of AI autoplay (player 0 kept on autoplay); every game turn: no winner,
#                  game state ON, no victory event; then the destructive part and "R8 S0 DONE".
#   scn_sweep=1    glyph width of every character code 240-1100 and 8440-8800 -> glyph_widths.tsv in the run folder
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "crescendo_lib.py"), globals())
S0 = {"dll": cfg.get("scn_dll", "?"), "savevic": cfgInt("scn_savevic", 10), "mode": cfg.get("scn_mode", "e1"),
	"after": cfg.get("scn_after", "0") == "1", "turns": cfgInt("scn_turns", 10), "t0": None, "p0done": 0, "tail": 0,
	"done": 0, "victory": [], "seen": []}


# ------------------------------------------------------------------------------------------------- E1 victories
def victoryIndex(sType):
	for i in xrange(GC.getNumVictoryInfos()):
		if GC.getVictoryInfo(i).getType() == sType:
			return i
	return -1


def masteryIndex():
	for i in xrange(GC.getNumVictoryInfos()):
		if GC.getVictoryInfo(i).isTotalVictory():
			return i
	return -1


def e1():
	GAME = GC.getGame()
	n = GC.getNumVictoryInfos()
	rows = []
	for i in xrange(n):
		rows.append((i, GC.getVictoryInfo(i).getType().replace("VICTORY_", ""), GAME.isVictoryValid(i)))
	note("E1", "dll %s, save with %d victories: %s" % (S0["dll"], S0["savevic"], ", ".join(["%d %s %s" % (r[0], r[1], ["off", "ON"][int(r[2])]) for r in rows])))
	iDyson = victoryIndex("VICTORY_DYSON_SWARM")
	iTotal = masteryIndex()
	check("E1", n == 11 and iDyson == 10, "11 victory infos in the XML, VICTORY_DYSON_SWARM is index %d (%d infos)" % (iDyson, n))
	old = [r for r in rows if r[0] < 10]
	check("E1", len(old) == 10 and not [r for r in old if not r[2]], "the ten old switches (indices 0-9) are all ON, as stored in the save: %s" % (
		[r[1] for r in old if not r[2]] or "none off"))
	check("E1", iTotal >= 0 and GAME.isVictoryValid(iTotal), "Mastery (%s, index %d) is ON" % (GC.getVictoryInfo(iTotal).getType(), iTotal))
	bExp = not (S0["dll"] == "rebuilt6" and S0["savevic"] < 11)
	check("E1", GAME.isVictoryValid(iDyson) == bExp, "VICTORY_DYSON_SWARM valid = %s (expected %s: %s)" % (GAME.isVictoryValid(iDyson), bExp,
		["rebuilt6 keeps the 10 switches of the save (the defect)", "the save holds 11 switches or the DLL extends them (E1)"][int(bExp)]))
	note("E1", "game state %d, winner team %d, victory %d, game turn %d, max turns %d" % (GAME.getGameState(), GAME.getWinner(), GAME.getVictory(),
		GAME.getGameTurn(), GAME.getMaxTurns()))
	iCoord = T("BUILDING_DYSON_SWARM_COORDINATOR")
	info = GC.getBuildingInfo(iCoord)
	check("E1", info.getVictoryPrereq() == iDyson, "BUILDING_DYSON_SWARM_COORDINATOR (%d) has VictoryPrereq %d (Dyson Swarm)" % (iCoord, info.getVictoryPrereq()))
	pl = GC.getPlayer(0)
	n = 0
	nCan = 0
	for c in pl.cities():
		n += 1
		if c.canConstruct(iCoord, False, False, False):
			nCan += 1
	team = GC.getTeam(pl.getTeam())
	note("E1", "at load the Coordinator is buildable in %d of player 0's %d cities (team 0 owns TECH_KARDASHEV_ASCENSION: %s)" % (
		nCan, n, team.isHasTech(T("TECH_KARDASHEV_ASCENSION"))))


# --------------------------------------------------------------------------------------------------- F0 / G1 glyphs
def width(s):
	return CyInterface().determineWidth(u"<font=2>" + s)


def f0():
	GAME = GC.getGame()
	rel = [(GC.getReligionInfo(i).getType(), GC.getReligionInfo(i).getChar(), GC.getReligionInfo(i).getHolyCityChar()) for i in xrange(GC.getNumReligionInfos())]
	cor = [(GC.getCorporationInfo(i).getType(), GC.getCorporationInfo(i).getChar(), GC.getCorporationInfo(i).getHeadquarterChar()) for i in xrange(GC.getNumCorporationInfos())]
	note("F0", "%d religions: chars %s" % (len(rel), " ".join(["%s=%d/%d" % (r[0].replace("RELIGION_", ""), r[1], r[2]) for r in rel])))
	note("F0", "%d corporations: chars %s" % (len(cor), " ".join(["%s=%d/%d" % (r[0].replace("CORPORATION_", ""), r[1], r[2]) for r in cor])))
	if S0["dll"] == "rebuilt7g":
		relExp = [(325 + 2 * i, 326 + 2 * i) for i in xrange(len(rel))]
		corExp = [(425 + 2 * i, 426 + 2 * i) for i in xrange(len(cor))]
		why = "G1: the codes the exe passes (325 + 2 t, corporations 425 + 2 t)"
	else:
		relExp = [(8550 + 2 * i, 8551 + 2 * i) for i in xrange(len(rel))]
		corExp = [(8550 + 2 * (50 + i), 8551 + 2 * (50 + i)) for i in xrange(len(cor))]
		why = "the hard-wired vanilla codes (8550 + 2 t, corporations 8650 + 2 t)"
	wrongR = [r[0] for r, e in zip(rel, relExp) if (r[1], r[2]) != e]
	wrongC = [r[0] for r, e in zip(cor, corExp) if (r[1], r[2]) != e]
	check("F0", len(rel) == 29 and not wrongR, "the %d religions carry %s; differing: %s" % (len(rel), why, wrongR[:6] or "none"))
	check("F0", len(cor) == 23 and not wrongC, "the %d corporations carry %s; differing: %s" % (len(cor), why, wrongC[:6] or "none"))
	# the unchanged symbol classes (F1b): must be equal under every DLL
	ylds = [GC.getYieldInfo(k).getChar() for k in xrange(YieldTypes.NUM_YIELD_TYPES)]
	coms = [GC.getCommerceInfo(k).getChar() for k in xrange(CommerceTypes.NUM_COMMERCE_TYPES)]
	props = [GC.getPropertyInfo(k).getChar() for k in xrange(GC.getNumPropertyInfos())]
	happy = GAME.getSymbolID(FontSymbols.HAPPY_CHAR)
	wheat = GC.getBonusInfo(T("BONUS_WHEAT")).getChar()
	bon = [GC.getBonusInfo(b).getChar() for b in xrange(GC.getNumBonusInfos())]
	r7 = [c for c in bon if 908 <= c <= 924]
	note("F1b", "yields %s, commerce %s, properties %s, HAPPY_CHAR %d, wheat %d, bonus chars %d-%d (%d bonuses), round-7 cells 908-924 in use: %d" % (
		ylds, coms, props, happy, wheat, min(bon), max(bon), len(bon), len(r7)))
	check("F1b", ylds == [256, 257, 258] and coms == [275, 276, 277, 278] and props == [550, 551, 552, 553, 554, 562, 564] and happy == 625 and
		wheat == 694 and min(bon) == 675 and max(bon) == 924 and len(r7) == 17, "unchanged classes, as rebuilt6 numbers them (run r8s0_r0): yields "
		"256-258, commerce 275-278, properties 550-554 / 562 / 564, HAPPY_CHAR 625, bonuses 675-924 (wheat 694), 17 round-7 bonus cells 908-924")
	# glyph widths: a code the font does not map draws nothing - if the text engine measures it, its width shows it
	try:
		wA = width(u"A")
		w0 = width(u"")
	except:
		fail("determineWidth")
		note("F0", "CyInterface().determineWidth is not usable here - no width test")
		return
	known = {"gold": coms[0], "happy": happy, "wheat": wheat, "crime": props[0], "food": ylds[0], "r7first": 908}
	wKnown = dict([(k, width(unichr(v))) for k, v in known.items()])
	wEmpty = dict([(k, width(unichr(v))) for k, v in (("E000", 0xE000), ("FFF0", 0xFFF0), ("60000", 60000))])
	wPedia = [width(unichr(8483 + k)) for k in xrange(3)] + [width(unichr(8850 + k)) for k in xrange(4)]
	relW = [(width(unichr(r[1])), width(unichr(r[2]))) for r in rel]
	corW = [(width(unichr(r[1])), width(unichr(r[2]))) for r in cor]
	blockR = [(width(unichr(325 + 2 * i)), width(unichr(326 + 2 * i))) for i in xrange(len(rel))]
	blockC = [(width(unichr(425 + 2 * i)), width(unichr(426 + 2 * i))) for i in xrange(len(cor))]
	note("F0", "widths (font=2): empty string %d, 'A' %d; known glyphs %s; unmapped codes %s; Python's hard-wired pedia codes 8483-8485 / 8850-8853 %s" % (
		w0, wA, sorted(wKnown.items()), sorted(wEmpty.items()), wPedia))
	note("F0", "widths of the religions' OWN chars (char / holy city): %s" % relW)
	note("F0", "widths of the corporations' OWN chars (char / HQ): %s" % corW)
	note("F0", "widths of the cells 325 + 2t / 326 + 2t (religion block of this exe's numbering): %s" % blockR)
	note("F0", "widths of the cells 425 + 2t / 426 + 2t (corporation block): %s" % blockC)
	good = [v for v in wKnown.values()]
	empty = [v for v in wEmpty.values()]
	S0["glyph"] = {"good": good, "empty": empty, "rel": relW, "cor": corW, "blockR": blockR, "blockC": blockC, "pedia": wPedia}
	if min(good) > 0 and max(empty) < min(good):
		# the width tells a drawn icon from an unmapped code: judge the religions' and corporations' own codes
		visR = len([1 for a, b in relW if a >= min(good) and b >= min(good)])
		visC = len([1 for a, b in corW if a >= min(good) and b >= min(good)])
		note("F0", "the width test discriminates (known icons %d-%d px, unmapped codes %d-%d px): religions with both own codes drawn %d of %d, "
			"corporations %d of %d; cells 325-382 drawn %d of %d, 425-470 drawn %d of %d" % (min(good), max(good), min(empty), max(empty),
			visR, len(rel), visC, len(cor), len([1 for a, b in blockR if a >= min(good) and b >= min(good)]), len(blockR),
			len([1 for a, b in blockC if a >= min(good) and b >= min(good)]), len(blockC)))
		S0["glyph"]["visR"] = visR
		S0["glyph"]["visC"] = visC
	else:
		note("F0", "the width test does NOT discriminate here (known icons %s, unmapped codes %s) - no verdict from widths" % (good, empty))
	if cfg.get("scn_sweep") == "1":
		lines = ["code\twidth"]
		for c in range(240, 1101) + range(8440, 8801):
			lines.append("%d\t%d" % (c, width(unichr(c))))
		p = wfile("glyph_widths.tsv", lines)
		note("F0", "glyph width sweep written: %s" % p)


# ------------------------------------------------------------------------------------- the destructive part
def coordinator():
	"""give player 0 everything BUILDING_DYSON_SWARM_COORDINATOR asks for, then canConstruct in every city"""
	pl = GC.getPlayer(0)
	team = GC.getTeam(pl.getTeam())
	iCoord = T("BUILDING_DYSON_SWARM_COORDINATOR")
	iKard = T("TECH_KARDASHEV_ASCENSION")
	iSphere = T("BUILDING_SOLAR_DYSON_SPHERE")
	iBrain = T("BUILDING_SOLAR_MATRIOSHKA_BRAIN")
	iCyl = T("BUILDING_DEEP_SPACE_MCKENDREE_CYLINDER")
	t0 = time.clock()
	if not team.isHasTech(iKard):
		team.setHasTech(iKard, True, 0, False, False)
	cities = [c for c in pl.cities()]
	byPop = [(c.getPopulation(), c.getID(), c) for c in cities]
	byPop.sort()
	byPop.reverse()
	ordered = [x[2] for x in byPop]
	if not pl.countNumBuildings(iBrain):
		ordered[0].changeHasBuilding(iBrain, True)
	k = 1
	while pl.countNumBuildings(iCyl) < 5 and k < len(ordered):
		if not ordered[k].hasBuilding(iCyl):
			ordered[k].changeHasBuilding(iCyl, True)
		k += 1
	for c in ordered:
		if not c.hasBuilding(iSphere):
			c.changeHasBuilding(iSphere, True)
	nCan = 0
	nVis = 0
	nBig = 0
	nBigCan = 0
	sample = []
	terr = {}
	for c in ordered:
		can = c.canConstruct(iCoord, False, False, False)
		vis = c.canConstruct(iCoord, False, True, False)
		tn = GC.getTerrainInfo(c.plot().getTerrainType()).getType().replace("TERRAIN_", "")
		terr[tn] = terr.get(tn, 0) + 1
		if can:
			nCan += 1
		if vis:
			nVis += 1
		if c.getPopulation() >= 100:
			nBig += 1
			if can:
				nBigCan += 1
			if len(sample) < 6:
				sample.append("%s pop %d %s: %s / visible %s" % (asc(c.getName()), c.getPopulation(), tn, can, vis))
	note("E1C", "conditions given in %.1f s: TECH_KARDASHEV_ASCENSION %s, Matrioshka Brains %d, McKendree Cylinders %d, Dyson Spheres %d" % (
		time.clock() - t0, team.isHasTech(iKard), pl.countNumBuildings(iBrain), pl.countNumBuildings(iCyl), pl.countNumBuildings(iSphere)))
	note("E1C", "player 0's own cities: Coordinator buildable in %d of %d (canConstruct with bTestVisible: %d); 100+ citizens %d, buildable "
		"there %d; terrains of the cities %s; sample %s" % (nCan, len(ordered), nVis, nBig, nBigCan, sorted(terr.items()), sample))
	# the Coordinator stands only on MAPCATEGORY_SOLAR_SYSTEM terrain (P2K_CIV4BuildingInfos.xml; the terrains with that
	# category: P2K_CIV4TerrainInfos.xml): a test city of player 0 on such a plot, 120 citizens, with the Dyson Sphere
	solar = ("TERRAIN_INNER_SOLAR_SYSTEM", "TERRAIN_OUTER_SOLAR_SYSTEM", "TERRAIN_TRANSNEPTUNIAN_SPACE", "TERRAIN_ASTEROID_SURFACE",
		"TERRAIN_MERCURY", "TERRAIN_JUPITER", "TERRAIN_IO", "TERRAIN_GANYMEDE", "TERRAIN_EUROPA", "TERRAIN_CALLISTO", "TERRAIN_SATURN",
		"TERRAIN_ENCELADUS", "TERRAIN_URANUS", "TERRAIN_UMBRIEL", "TERRAIN_NEPTUNE", "TERRAIN_TRITON", "TERRAIN_KUIPER_BELT_OBJECT")
	ids = [T(s) for s in solar]
	MAP = GC.getMap()
	nSolar = 0
	spot = None
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getTerrainType() in ids:
			nSolar += 1
			if spot is None and not p.isCity() and p.getFeatureType() == -1 and not p.isWater():
				spot = p
	tCan = tVis = None
	if spot is not None:
		tc = pl.initCity(spot.getX(), spot.getY())
		tc.setPopulation(120)
		# culture: a new city's culture level allows no further world wonder (CvCity::isWorldWondersMaxed,
		# getMaxNumWorldWonders by culture level) - run r8s0_l1 showed "visible True, buildable False" without it
		tc.setCulture(0, 50000000, True)
		tc.changeHasBuilding(iSphere, True)
		tCan = tc.canConstruct(iCoord, False, False, False)
		tVis = tc.canConstruct(iCoord, False, True, False)
		extra = ""
		try:
			extra = "culture level %d, population employed %d" % (tc.getCultureLevel(), tc.getNumPopulationEmployed())
		except:
			extra = "culture level %d" % tc.getCultureLevel()
		note("E1C", "test city on %s at (%d, %d), 120 citizens, culture 50,000,000 (%s), Dyson Sphere: Coordinator buildable %s (bTestVisible %s)" % (
			GC.getTerrainInfo(spot.getTerrainType()).getType(), spot.getX(), spot.getY(), extra, tCan, tVis))
	else:
		note("E1C", "this map has %d plots of a solar-system terrain and none free of city, feature and water: no test city" % nSolar)
	bValid = GC.getGame().isVictoryValid(victoryIndex("VICTORY_DYSON_SWARM"))
	if not bValid:
		check("E1C", nCan == 0 and nVis == 0 and not tCan and not tVis, "victory not valid (%s): the Coordinator is buildable NOWHERE, not even "
			"as 'visible' (own cities %d / %d, test city %s / %s)" % (S0["dll"], nCan, nVis, tCan, tVis))
	elif spot is not None:
		check("E1C", tCan, "victory valid (%s): the Coordinator is buildable where its conditions hold (the test city on solar-system terrain: %s; "
			"player 0's own cities: %d)" % (S0["dll"], tCan, nCan))
	else:
		note("E1C", "victory valid (%s), but no plot of this map can hold the Coordinator (map category): own cities %d" % (S0["dll"], nCan))


def food():
	pl = GC.getPlayer(0)
	c = pl.getCapitalCity()
	res = {}
	for P in (1000, 1100):
		c.setFood(0)
		c.setPopulation(P)
		eaten = (100 * P) * (360 + 20 * P) / 10000
		fc = c.foodConsumption(False, 0)
		fd = c.foodDifference(True)
		res[P] = (fc, fd)
		note("F1", "%s: population %d, food box 0: foodConsumption(False, 0) %d, foodDifference(True) %d, healthRate %d, food yield %d; the eaten part "
			"by the formula (64 bits) %d" % (asc(c.getName()), c.getPopulation(), fc, fd, c.healthRate(False, 0), c.getYieldRate(0), eaten))
	if S0["dll"] == "rebuilt6":
		check("F1", res[1000][0] >= 203600 and res[1100][0] < 245960, "rebuilt6: 1,000 citizens eat at least 203,600 (%d); 1,100 citizens show the overflow (%d < 245,960)" % (
			res[1000][0], res[1100][0]))
	else:
		check("F1", res[1000][0] >= 203600 and res[1100][0] >= 245960 and res[1100][1] < 0, "%s: 1,000 citizens %d, 1,100 citizens %d (>= 245,960), the "
			"city of 1,100 cannot feed itself (foodDifference %d)" % (S0["dll"], res[1000][0], res[1100][0], res[1100][1]))


def tail():
	if S0["tail"]:
		return
	S0["tail"] = 1
	run("E1C", coordinator)
	run("F1", food)
	run("LOG", pyErrCheck, "LOG")
	summary()
	S0["done"] = 1
	log("R8 S0 DONE")


# ---------------------------------------------------------------------------------------------------- the hooks
def _onVictory(argsList):
	try:
		S0["victory"].append((GC.getGame().getGameTurn(), list(argsList)))
		note("E1L", "VICTORY EVENT %s" % (list(argsList),))
	except:
		pass


def onStart():
	GAME = GC.getGame()
	S0["t0"] = GAME.getGameTurn()
	note("S0", "mode %s, dll %s, game turn %d, player 0 cities %d, human %s, autoplay %d" % (S0["mode"], S0["dll"], S0["t0"],
		GC.getPlayer(0).getNumCities(), GC.getPlayer(0).isHuman(), GAME.getAIAutoPlay(0)))
	run("E1", e1)
	run("F0", f0)
	if S0["mode"] == "long":
		try:
			import CvEventInterface
			CvEventInterface.getEventManager().addEventHandler("victory", _onVictory)
		except:
			fail("victory handler")
	log("R8 S0 READY")


def onPlayerBegin(iPlayer, iTurn):
	if S0["mode"] == "long" and not S0["done"]:
		keepAutoplay(iPlayer, 50)


def onPlayerEnd(iPlayer, iTurn):
	if iPlayer == 0 and S0["t0"] is not None and iTurn > S0["t0"] and not S0["p0done"]:
		S0["p0done"] = iTurn


def onTurn(iTurn):
	if S0["mode"] != "long" or S0["t0"] is None or S0["done"]:
		return
	GAME = GC.getGame()
	k = iTurn - S0["t0"]
	cd = []
	iDyson = victoryIndex("VICTORY_DYSON_SWARM")
	for iTeam in xrange(GC.getMAX_TEAMS()):
		t = GC.getTeam(iTeam)
		if t.isAlive():
			for v in xrange(GC.getNumVictoryInfos()):
				if t.getVictoryCountdown(v) >= 0:
					cd.append((iTeam, v, t.getVictoryCountdown(v)))
	S0["seen"].append(iTurn)
	check("E1L", GAME.getWinner() == -1 and GAME.getGameState() == 0 and not S0["victory"], "game turn %d (%d after the load): no winner (%d), "
		"game state ON (%d), victory events %d, running countdowns %s, Dyson valid %s" % (iTurn, k, GAME.getWinner(), GAME.getGameState(),
		len(S0["victory"]), cd, GAME.isVictoryValid(iDyson)))


def onUpdate():
	if S0["done"] or S0["t0"] is None:
		return
	if S0["mode"] == "e1" and S0["after"] and S0["p0done"]:
		tail()
	elif S0["mode"] == "long" and len(S0["seen"]) >= S0["turns"]:
		check("E1L", not S0["victory"], "%d game turns of autoplay with %s: nobody won (victory events: %s)" % (len(S0["seen"]), S0["dll"], S0["victory"]))
		tail()
