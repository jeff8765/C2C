# Scenario for the bench hook (Python 2.4): round 8 "Crescendo" INSTALLED - Part 2, Stage 1.3 / 1.5: the destinies
# walked with the REAL Python (HzCrescendo's pulse grants every marker), in a new game (bench.py run, C2C_Sol Duel,
# AI play).  Results: bench\CRESCENDO_TESTS.md.  ctl keys:
#   scn_mode=destiny    (Mastery on, the default victories) player 0 gets every technology but the capstone, a capital
#                       on Earth and cities in space and on Mars, a team mate (a second player joined to its team, with
#                       a capital); turn 1: the built stations of the four roads and every marker's condition (four
#                       Departure Halls, three Terraformed worlds, green Mars owned, 20 capstones, 40 World Wonders over
#                       ten eras, open borders, the General Assembly of Sol); then the pulse does the rest: each marker
#                       once, only after its condition, at most one per team and game turn, on both members; every finale
#                       NOT buildable before its stations and buildable after - then built: no winner (Mastery), the
#                       victory's countdown set, the Epilogue once with its reward; rule a (a marker taken from the
#                       capital comes back; capital destroyed -> everything back in the new capital); the Swarm (round
#                       1's event on the Coordinator's turn, the Epilogue 5 x speed turns later); the Assembly's elections.
#   scn_mode=garden     (run with VictoryConditions = Mastery off) the Garden road only: the game must END with
#                       VICTORY_HZ_GARDEN for team 0 at the end of the finale's turn.
#   scn_turns=N         turns to watch (destiny 55, garden 20)
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "tapestry_lib.py"), globals())
execfile(os.path.join(_D, "crescendo_lib.py"), globals())
import HzCrescendo
import HzCrescendoData as DD
P2 = {"mode": cfg.get("scn_mode", "destiny"), "turns": cfgInt("scn_turns", 55), "t0": None, "done": 0, "seen": [], "gl": 0,
	"own": {}, "byTurn": {}, "cities": {}, "mate": -1, "fin": {}, "ev": {}, "removed": None, "captured": None, "swarm": None,
	"win": [], "lost": {}, "asm": None, "asmLog": [], "peace": 0, "capAt": cfgInt("scn_capture", 47), "forced": None}
ROADS = {}
for _k, _v, _st in DD.DESTINIES:
	ROADS[_k] = (_v, [s for n, s, kind in _st if kind != "finale"], [s for n, s, kind in _st if kind == "finale"][0],
		[s for n, s, kind in _st if kind == "built"], [s for n, s, kind in _st if kind == "marker"])
REWARD = {"VOYAGE": "BUILDING_HZ_VOYAGE_LONG_CONVERSATION", "GARDEN": "BUILDING_HZ_GARDENERS_COVENANT", "CONCORD": "BUILDING_HZ_LONG_PEACE",
	"CHRONICLE": "BUILDING_HZ_POSSESSION_FOR_ALL_TIME", "SWARM": "BUILDING_HZ_KEPT_SUN"}


def give(c, names):
	n = 0
	for s in names:
		i = T(s)
		if i >= 0 and not c.hasBuilding(i):
			c.changeHasBuilding(i, True)
			n += 1
	return n


def plotOf(terrains, avoid):
	ids = [T(t) for t in terrains]
	MAP = GC.getMap()
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getTerrainType() in ids and not p.isCity() and not p.isWater() and p.getOwner() == -1:
			far = True
			for a in avoid:
				if max(abs(a[0] - p.getX()), abs(a[1] - p.getY())) < 4:
					far = False
			if far:
				return p
	return None


def city(pl, iP, p, pop, tag):
	c = pl.initCity(p.getX(), p.getY())
	c.setCulture(iP, 50000000, True)
	c.setPopulation(pop)
	P2["cities"][tag] = (iP, c.getID())
	return c


def getCity(tag):
	iP, cid = P2["cities"][tag]
	return GC.getPlayer(iP).getCity(cid)


def finalesBuildable():
	out = {}
	pl = GC.getPlayer(0)
	for k, v in ROADS.items():
		fi = T(v[2])
		where = []
		for c in pl.cities():
			if c.canConstruct(fi, False, False, False):
				where.append(asc(c.getName()))
		out[k] = where
	return out


def setup():
	GAME = GC.getGame()
	pl = GC.getPlayer(0)
	team = GC.getTeam(pl.getTeam())
	iCap = T("TECH_KARDASHEV_ASCENSION")
	n = 0
	for i in xrange(GC.getNumTechInfos()):
		if i != iCap and not GC.getTechInfo(i).isDisable() and not team.isHasTech(i):
			team.setHasTech(i, True, 0, False, False)
			n += 1
	sp = pl.getStartingPlot()
	taken = startCities()
	# the finales' ConstructCondition is population GREATER than 40 (Greater ATTRIBUTE_POPULATION 40)
	cap = city(pl, 0, sp, cfgInt("scn_cappop", 50), "capital")
	if not cap.hasBuilding(T("BUILDING_PALACE")):
		cap.changeHasBuilding(T("BUILDING_PALACE"), True)
	taken.append((sp.getX(), sp.getY()))
	got = ["capital (%s)" % GC.getTerrainInfo(sp.getTerrainType()).getType()]
	for tag, terr in (("inner", ("TERRAIN_INNER_SOLAR_SYSTEM",)), ("cislunar", ("TERRAIN_CISLUNAR_SPACE",)), ("mars", DD.MARS_TERRAINS),
			("earth2", ("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH"))):
		p = plotOf(terr, taken)
		if p is not None:
			city(pl, 0, p, 30, tag)
			taken.append((p.getX(), p.getY()))
			got.append("%s (%s)" % (tag, GC.getTerrainInfo(p.getTerrainType()).getType()))
	if P2["mode"] == "concord":
		# the Concord's long run: two more civilizations of their own teams, Atomic era, two small cities each - members
		# of the Assembly with far fewer votes than player 0 (who holds a clear majority and the Assembly)
		others = []
		iAtomic = T("C2C_ERA_ATOMIC")
		for j in xrange(cfgInt("scn_others", 2)):
			iX = addCiv(True, "SETUP")
			if iX < 0:
				iX = addCiv(False, "SETUP")
			if iX < 0:
				continue
			px = GC.getPlayer(iX)
			tx = GC.getTeam(px.getTeam())
			for i in xrange(GC.getNumTechInfos()):
				if GC.getTechInfo(i).getEra() <= iAtomic and not GC.getTechInfo(i).isDisable() and i != iCap and not tx.isHasTech(i):
					tx.setHasTech(i, True, iX, False, False)
			for tag in ("o%da" % j, "o%db" % j):
				p = plotOf(("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH", "TERRAIN_SCRUB"), taken)
				if p is not None:
					c = city(px, iX, p, 8, tag)
					if tag.endswith("a") and not c.hasBuilding(T("BUILDING_PALACE")):
						c.changeHasBuilding(T("BUILDING_PALACE"), True)
					taken.append((p.getX(), p.getY()))
			others.append(iX)
		P2["others"] = others
	iM = -1
	if P2["mode"] != "concord":
		# the team mate: a second player joined to player 0's team, with a capital of its own
		iM = addCiv(True, "TEAM")
		if iM < 0:
			iM = addCiv(False, "TEAM")
	if iM >= 0:
		pm = GC.getPlayer(iM)
		iMT = pm.getTeam()
		team.addTeam(iMT)
		p = plotOf(("TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_LUSH", "TERRAIN_SCRUB"), taken)
		if p is not None:
			c = city(pm, iM, p, 45, "mate")
			if not c.hasBuilding(T("BUILDING_PALACE")):
				c.changeHasBuilding(T("BUILDING_PALACE"), True)
			taken.append((p.getX(), p.getY()))
		p = plotOf(("TERRAIN_CISLUNAR_SPACE", "TERRAIN_INNER_SOLAR_SYSTEM"), taken)
		if p is not None:
			city(pm, iM, p, 45, "matesp")
			taken.append((p.getX(), p.getY()))
		P2["mate"] = iM
	note("SETUP", "player 0: %d technologies given (all but the capstone), cities %s; team mate player %d (now team %d: %s); other players %s" % (n,
		got, iM, iM >= 0 and GC.getPlayer(iM).getTeam() or -1, iM >= 0 and GC.getPlayer(iM).getTeam() == pl.getTeam(), P2.get("others")))
	for iT in xrange(GC.getMAX_PC_TEAMS()):
		t = GC.getTeam(iT)
		if t.isAlive() and iT != pl.getTeam():
			team.meet(iT, False)
	fb = finalesBuildable()
	check("FINALE", not [1 for k, v in fb.items() if v], "before any station: no finale is buildable in any of player 0's cities %s" % (
		[(k, v) for k, v in fb.items() if v] or ""))


def conditions():
	"""turn 1: the built stations of the four roads in the capital, and every marker's condition"""
	GAME = GC.getGame()
	pl = GC.getPlayer(0)
	team = GC.getTeam(pl.getTeam())
	cap = getCity("capital")
	if P2["mode"] == "concord":
		# the Concord's long run: Envoys in the capital, the Assembly in a city that stays; everything else by the AI's votes
		nb = give(cap, ["BUILDING_HZ_CONCORD_ENVOYS"])
		na = give(getCity("earth2"), [DD.ASSEMBLY_BUILDING])
		P2["cond"] = GAME.getGameTurn()
		note("COND", "game turn %d: Envoys %d, General Assembly of Sol %d (in %s); Assembly active %s" % (P2["cond"], nb, na,
			asc(getCity("earth2").getName()), GAME.isDiploVote(T(DD.ASSEMBLY_SOURCE))))
		return
	built = []
	for k, v in ROADS.items():
		if P2["mode"] == "garden" and k != "GARDEN":
			continue
		built += v[3]
	nb = give(cap, built)
	if P2["mate"] >= 0 and P2["mode"] == "destiny":
		# the built stations are national (iMaxPlayerInstances 1) and PrereqAmountBuildings counts the player's own: the mate builds its own
		for tag in ("mate", "matesp"):
			if P2["cities"].has_key(tag):
				give(getCity(tag), [s for s in built if tag == "mate" or s.find("VOYAGE") >= 0])
	fb = finalesBuildable()
	check("FINALE", not [1 for k, v in fb.items() if v], "with the built stations but no marker: still no finale buildable %s" % (
		[(k, v) for k, v in fb.items() if v] or ""))
	got = []
	if P2["mode"] == "destiny":
		got.append("halls %d" % give(cap, DD.DEPARTURE_HALLS[:4]))
		got.append("capstones %d" % give(cap, DD.CAPSTONES_R8))
		# World Wonders: four from each era (the era of their technology)
		per = {}
		for b in xrange(GC.getNumBuildingInfos()):
			info = GC.getBuildingInfo(b)
			if info.getMaxGlobalInstances() == -1 or info.isNoLimit() or info.getProductionCost() <= 0 or info.getVictoryPrereq() >= 0:
				continue
			if info.getType().find("TERRAFORMED") >= 0 or info.getType().startswith("BUILDING_HZ_VOYAGE") or info.getType().find("CHRONICLE") >= 0:
				continue
			t = info.getPrereqAndTech()
			if t < 0:
				continue
			e = GC.getTechInfo(t).getEra()
			if len(per.setdefault(e, [])) < 4:
				per[e].append(info.getType())
		ww = []
		for e in per.keys():
			ww += per[e]
		# into a city of their own: a city at its culture level's World Wonder limit can build no finale (CvCity::isWorldWondersMaxed)
		wwc = getCity(cfg.get("scn_wwcity", "mars"))
		got.append("World Wonders %d over %d eras (in %s)" % (give(wwc, ww), len(per.keys()), asc(wwc.getName())))
		for iT in xrange(GC.getMAX_PC_TEAMS()):
			t = GC.getTeam(iT)
			if t.isAlive() and iT != pl.getTeam() and not t.isNPC() and not t.isMinorCiv():
				if team.isAtWarWith(iT):
					team.makePeace(iT)
				team.signOpenBorders(iT)
		got.append("open borders with every met team")
		got.append("General Assembly of Sol %d" % give(cap, [DD.ASSEMBLY_BUILDING]))
	# the Garden: three Terraformed worlds and green Mars owned by player 0
	got.append("Terraformed worlds %d" % give(P2["mode"] == "destiny" and getCity(cfg.get("scn_wwcity", "mars")) or cap, DD.TERRAFORMED_WONDERS[:3]))
	iGreen = T(DD.GREEN_MARS)
	mars = [T(t) for t in DD.MARS_TERRAINS]
	MAP = GC.getMap()
	nG = 0
	for k in xrange(MAP.numPlots()):
		p = MAP.plotByIndex(k)
		if p.getTerrainType() in mars and not p.isWater():
			if p.getTerrainType() != iGreen:
				p.setTerrainType(TerrainTypes(iGreen), True, True)
			if p.getOwner() != 0:
				p.setOwner(0)
			nG += 1
	got.append("Martian land plots made green and owned %d" % nG)
	P2["cond"] = GAME.getGameTurn()
	note("COND", "game turn %d: built stations given %d (%s); conditions: %s; Assembly active: %s" % (P2["cond"], nb, [s.replace("BUILDING_HZ_", "")
		for s in built], got, GAME.isDiploVote(T(DD.ASSEMBLY_SOURCE))))


def grants(iTurn):
	"""new entries of HzCrescendo.grantLog: per team, the markers newly owned this turn (given-back ones excluded)"""
	gl = HzCrescendo.grantLog
	mk = dict([(m[0], 1) for m in DD.MARKERS])
	while P2["gl"] < len(gl):
		t, iP, iTeam, sType = gl[P2["gl"]]
		P2["gl"] += 1
		# a grant of something the script took away (rule a: marker removed, capital destroyed) is a give-back
		back = P2["lost"].has_key((iP, sType))
		if back:
			del P2["lost"][(iP, sType)]
		note("GRANT", "game turn %d: %s to player %d (team %d)%s" % (t, sType.replace("BUILDING_HZ_", ""), iP, iTeam, ["", " - GIVEN BACK"][int(back)]))
		if mk.has_key(sType) and not back:
			P2["byTurn"].setdefault((iTeam, t), {})[sType] = 1
			P2["own"].setdefault(sType, []).append((t, iP))


def roadState(k):
	team = GC.getTeam(GC.getPlayer(0).getTeam())
	v = ROADS[k]
	have = [s for s in v[1] if T(s) >= 0 and team.getBuildingCount(T(s)) > 0]
	return have, v[1]


def finaleStep(iTurn):
	GAME = GC.getGame()
	pl = GC.getPlayer(0)
	for k, v in ROADS.items():
		if (P2["mode"] == "garden" and k != "GARDEN") or (P2["mode"] == "concord" and k != "CONCORD"):
			continue
		have, need = roadState(k)
		fi = T(v[2])
		if P2["fin"].has_key(k):
			# CvGame::testVictory runs only after SpeedPercent / 10 elapsed turns (CvGame.cpp 7436): the countdown is
			# read every turn and the first turn it is >= 0 is kept
			f = P2["fin"][k]
			cd = GC.getTeam(pl.getTeam()).getVictoryCountdown(T(v[0]))
			if f.get("met") is None and cd >= 0:
				f["met"] = iTurn
				note("FINALE", "%s: the victory's countdown is %d in game turn %d (finale built in %d, elapsed turns %d), winner %d" % (k, cd, iTurn,
					f["turn"], GAME.getElapsedGameTurns(), GAME.getWinner()))
			continue
		if len(have) < len(need):
			continue
		where = []
		for c in pl.cities():
			if c.canConstruct(fi, False, False, False):
				where.append(c)
		check("FINALE", len(where) > 0, "%s: all %d stations held (game turn %d) - the finale %s is buildable in %s" % (k, len(need), iTurn,
			v[2].replace("BUILDING_HZ_", ""), [asc(c.getName()) for c in where] or "NO city"))
		if not where:
			for c in pl.cities():
				note("FINDIAG", cityDiag(c, [v[2]]))
		if P2["mate"] >= 0:
			mw = [asc(c.getName()) for c in GC.getPlayer(P2["mate"]).cities() if c.canConstruct(fi, False, False, False)]
			check("TEAM", len(mw) > 0, "rule b: %s - the team mate (player %d, given its own built stations) can build the finale too: %s" % (k,
				P2["mate"], mw or "NO city"))
			if not mw:
				for c in GC.getPlayer(P2["mate"]).cities():
					note("FINDIAG", cityDiag(c, [v[2]]))
		c = where and where[0] or getCity("capital")
		c.changeHasBuilding(fi, True)
		P2["fin"][k] = {"turn": iTurn, "city": asc(c.getName())}
		note("FINALE", "%s: finale built in %s, game turn %d" % (k, asc(c.getName()), iTurn))


def events(iTurn):
	"""every round-8 destiny / Swarm event chosen by player 0 or its mate, first seen"""
	for iP in (0, P2["mate"]):
		if iP < 0:
			continue
		pl = GC.getPlayer(iP)
		for e in xrange(GC.getNumEventInfos()):
			ty = GC.getEventInfo(e).getType()
			if not (ty.startswith("EVENT_HZ_D") or ty.find("DYSON") >= 0 or ty.find("SWARM") >= 0):
				continue
			if pl.getEventOccured(e) is not None and not P2["ev"].has_key((iP, ty)):
				P2["ev"][(iP, ty)] = iTurn
				note("EVENT", "game turn %d: player %d chose %s" % (iTurn, iP, ty))


def ruleA(iTurn):
	pl = GC.getPlayer(0)
	cap = pl.getCapitalCity()
	if P2["removed"] is None:
		held = [m[0] for m in DD.MARKERS if T(m[0]) >= 0 and cap is not None and cap.hasBuilding(T(m[0]))]
		if len(held) >= 2:
			cap.changeHasBuilding(T(held[0]), False)
			P2["lost"][(0, held[0])] = iTurn
			P2["removed"] = (held[0], iTurn)
			note("RULEA", "game turn %d: %s taken from the capital by script (player 0 owns %d)" % (iTurn, held[0], pl.getBuildingCount(T(held[0]))))
	elif len(P2["removed"]) == 2 and iTurn >= P2["removed"][1] + 2:
		s = P2["removed"][0]
		check("RULEA", pl.getBuildingCount(T(s)) > 0, "rule a: %s, taken away in game turn %d, is back in game turn %d (player 0 owns %d)" % (s,
			P2["removed"][1], iTurn, pl.getBuildingCount(T(s))))
		P2["removed"] = (s, P2["removed"][1], "done")


def capture(iTurn):
	pl = GC.getPlayer(0)
	if P2["captured"] is None:
		tracked = [s for s in DD.TRACKED if T(s) >= 0 and pl.getBuildingCount(T(s)) > 0]
		if len(tracked) < 3:
			return
		old = pl.getCapitalCity()
		for s in tracked:
			if old.hasBuilding(T(s)):
				P2["lost"][(0, s)] = iTurn
		new = getCity("earth2")
		pal = T("BUILDING_PALACE")
		new.changeHasBuilding(pal, True)
		old.changeHasBuilding(pal, False)
		oldName = asc(old.getName())
		old.kill()
		P2["captured"] = (iTurn, tracked, oldName)
		note("CAPITAL", "game turn %d: the capital %s destroyed (the palace moved to %s first); player 0 held %d tracked buildings: %s" % (iTurn,
			oldName, asc(new.getName()), len(tracked), [s.replace("BUILDING_HZ_", "") for s in tracked]))
	elif len(P2["captured"]) == 3 and iTurn >= P2["captured"][0] + 2:
		t, tracked, oldName = P2["captured"]
		cap = pl.getCapitalCity()
		lost = [s for s in tracked if pl.getBuildingCount(T(s)) <= 0]
		check("CAPITAL", cap is not None and not lost, "rule a: game turn %d, %d turns after the capital fell: everything recorded is back, in %s "
			"(missing: %s)" % (iTurn, iTurn - t, cap is not None and asc(cap.getName()) or "no capital", lost or "none"))
		P2["captured"] = (t, tracked, oldName, "done")


def keepPeace(iTurn):
	"""Open Skies' condition held by script: peace and open borders with every met major team (the AI may break them)"""
	team = GC.getTeam(GC.getPlayer(0).getTeam())
	fixed = []
	for iT in xrange(GC.getMAX_PC_TEAMS()):
		t = GC.getTeam(iT)
		if not t.isAlive() or iT == team.getID() or t.isNPC() or t.isMinorCiv() or not team.isHasMet(iT):
			continue
		if team.isAtWarWith(iT):
			team.makePeace(iT)
			fixed.append("peace with %d" % iT)
		if P2["mode"] == "concord":
			continue				# the long run leaves open borders to the AI and to the Charter's Navigation article
		if not team.isOpenBorders(iT):
			# signOpenBorders is a deal: both sides need a technology that allows open-borders trading
			given = []
			for x in xrange(GC.getNumTechInfos()):
				if GC.getTechInfo(x).isOpenBordersTrading() and not t.isHasTech(x) and team.isHasTech(x):
					t.setHasTech(x, True, t.getLeaderID(), False, False)
					given.append(GC.getTechInfo(x).getType())
					break
			team.signOpenBorders(iT)
			fixed.append("open borders with %d (%s; now %s)" % (iT, given and "gave it " + given[0] or "", team.isOpenBorders(iT)))
	if fixed:
		P2["peace"] += 1
		note("SKIES", "game turn %d: restored %s" % (iTurn, fixed))


def assembly(iTurn):
	"""the Assembly's state, written whenever it changes"""
	GAME = GC.getGame()
	src = T(DD.ASSEMBLY_SOURCE)
	passed = [GC.getVoteInfo(v).getType().replace("VOTE_HZ_", "") for v in xrange(GC.getNumVoteInfos()) if GAME.isVotePassed(v)]
	iCommons = T("CIVIC_HZ_SOL_COMMONS")
	members = [i for i in pcPlayers() if GC.getPlayer(i).getVotes(-1, src) > 0]
	st = (GAME.isDiploVote(src), GAME.getSecretaryGeneral(src), passed, GAME.isForceCivic(iCommons), members,
		[i for i in members if GC.getPlayer(i).isCivic(iCommons)])
	if st != P2["asm"]:
		P2["asm"] = st
		P2["asmLog"].append((iTurn, st))
		note("ASSEMBLY", "game turn %d: active %s, First Speaker team %d, passed %s, Commons forced %s, members (votes > 0) %s, members running the "
			"Commons %s; vote timer %d, secretary timer %d" % ((iTurn,) + st + (GAME.getVoteTimer(src), GAME.getSecretaryGeneralTimer(src))))
	if st[3] and P2["forced"] is None:
		P2["forced"] = iTurn


def swarm(iTurn):
	if P2["swarm"] is None:
		c = getCity("inner")
		c.changeHasBuilding(T(DD.SWARM_COORDINATOR), True)
		P2["swarm"] = iTurn
		note("SWARM", "game turn %d: the Dyson Swarm Coordinator given to %s" % (iTurn, asc(c.getName())))


def record():
	try:
		import SdToolKit
		return SdToolKit.sdGetGlobal("Horizons", "crescendo")
	except:
		return "SdToolKit failed"


def saveNow(iTurn):
	"""P16: the stored record of HzCrescendo is written to a file and the game saved (scn_savefile); the run "reload" compares"""
	sp = cfg.get("scn_savefile")
	rf = cfg.get("scn_record")
	if not sp or not rf:
		return
	f = open(rf, "w")
	f.write(repr(record()))
	f.close()
	GC.getGame().saveGame(sp)
	note("SAVE", "game turn %d: record (%d characters) written and the game saved to %s" % (iTurn, len(repr(record())), sp))


def cityDiag(c, fins):
	"""per finale: city (as played), city visible-only, city ignoring cost, player-level (CvPlayer::canConstruct)"""
	pl = GC.getPlayer(c.getOwner())
	out = []
	for f in fins:
		b = T(f)
		try:
			pv = pl.canConstruct(b, False, False, False)
		except:
			pv = "?"
		out.append((f.replace("BUILDING_HZ_", "").replace("_FINALE", ""), c.canConstruct(b, False, False, False), c.canConstruct(b, False, True, False),
			c.canConstruct(b, False, False, True), pv))
	return "%s (player %d, %s, %d citizens, culture level %s, world wonders %d of %d, production %d): [finale, city, city visible, city ignoring "\
		"cost, player] %s" % (asc(c.getName()), c.getOwner(), GC.getTerrainInfo(c.plot().getTerrainType()).getType().replace("TERRAIN_", ""),
		c.getPopulation(), c.getCultureLevel() >= 0 and GC.getCultureLevelInfo(c.getCultureLevel()).getType().replace("CULTURELEVEL_", "") or "-",
		c.getNumWorldWonders(), c.getMaxNumWorldWonders(), c.getCurrentProductionDifference(False, True), out)


def finDiag():
	"""why a finale is not buildable (r8p2_dest2: Voyage in NO city in t42; the mate in no city): the turn-30 save, the Voyage's last
	marker given by script; a space city for the mate with its own built Voyage stations (they are national: iMaxPlayerInstances 1)"""
	fins = ["BUILDING_HZ_VOYAGE_FINALE", "BUILDING_HZ_CONCORD_FINALE"]
	pl = GC.getPlayer(0)
	GAME = GC.getGame()
	note("FINDIAG", "No Wonder Limit option %s; Voyage finale's technology known %s" % (GAME.isOption(T("GAMEOPTION_NO_WONDER_LIMIT")),
		GC.getTeam(0).isHasTech(T("TECH_HZ_INTERSTELLAR_LASER_LINKS"))))
	pl.getCapitalCity().changeHasBuilding(T("BUILDING_HZ_VOYAGE_LANDFALL"), True)
	for c in pl.cities():
		note("FINDIAG", cityDiag(c, fins))
	iM = -1
	for i in pcPlayers():
		if i != 0 and GC.getPlayer(i).getTeam() == pl.getTeam():
			iM = i
	if iM < 0:
		return
	pm = GC.getPlayer(iM)
	taken = startCities()
	p = None
	MAP = GC.getMap()
	ids = [T("TERRAIN_CISLUNAR_SPACE"), T("TERRAIN_INNER_SOLAR_SYSTEM")]
	for k in xrange(MAP.numPlots()):
		q = MAP.plotByIndex(k)
		if q.getTerrainType() in ids and not q.isCity() and q.getOwner() == -1:
			far = True
			for a in taken:
				if max(abs(a[0] - q.getX()), abs(a[1] - q.getY())) < 4:
					far = False
			if far:
				p = q
				break
	if p is None:
		note("FINDIAG", "no free space plot for the mate")
		return
	c = pm.initCity(p.getX(), p.getY())
	c.setCulture(iM, 50000000, True)
	c.setPopulation(45)
	before = cityDiag(c, fins)
	c.changeHasBuilding(T("BUILDING_HZ_VOYAGE_CARTOGRAPHY"), True)
	c.changeHasBuilding(T("BUILDING_HZ_VOYAGE_PRECURSORS"), True)
	marks = [(s.replace("BUILDING_HZ_", ""), pm.getBuildingCount(T(s))) for s in ("BUILDING_HZ_VOYAGE_FLEET_AWAY", "BUILDING_HZ_VOYAGE_LANDFALL")]
	if pm.getBuildingCount(T("BUILDING_HZ_VOYAGE_LANDFALL")) <= 0:
		pm.getCapitalCity().changeHasBuilding(T("BUILDING_HZ_VOYAGE_LANDFALL"), True)
	check("TEAM", c.canConstruct(T("BUILDING_HZ_VOYAGE_FINALE"), False, False, False), "rule b: the mate (player %d) with its OWN built Voyage stations "
		"in a new space city and the team's markers (owned %s before the script added Landfall): %s; before the stations: %s" % (iM, marks,
		cityDiag(c, fins), before))


def reload():
	f = open(cfg["scn_record"], "r")
	want = f.read()
	f.close()
	rec = record()
	have = repr(rec)
	try:
		same = eval(want) == rec
	except:
		same = False
	check("P16", same and len(want) > 10, "SdToolKit record (\"Horizons\", \"crescendo\") after save / load: equal as data %s (text identical %s; %d / %d "
		"characters - a dictionary's order may differ): %s" % (same, have == want, len(have), len(want), have[:300]))
	import HzCrescendo
	note("P16", "selfCheck %s; grantLog after load %d entries" % (HzCrescendo.selfCheck(), len(HzCrescendo.grantLog)))
	run("FINDIAG", finDiag)
	run("LOG", pyErrCheck, "LOG")
	summary()
	log("R8 P2 DONE")
	finish("crescendo_p2 reload")


def onStart():
	GAME = GC.getGame()
	if P2["mode"] == "reload":
		P2["done"] = 1
		run("P16", reload)
		return
	P2["t0"] = GAME.getGameTurn()
	note("P2", "mode %s, map %s, Mastery valid %s, players %s" % (P2["mode"], GC.getMap().getMapScriptName(), GAME.isVictoryValid(T("VICTORY_TOTAL")),
		[(i, civName(GC.getPlayer(i))) for i in pcPlayers()]))
	run("SETUP", setup)
	import CvEventInterface
	CvEventInterface.getEventManager().addEventHandler("victory", _onVictory)


def _onVictory(argsList):
	P2["win"].append((GC.getGame().getGameTurn(), list(argsList)))
	note("WIN", "VICTORY EVENT %s" % (list(argsList),))


def onTurn(iTurn):
	if P2["done"] or P2["t0"] is None:
		return
	GAME = GC.getGame()
	P2["seen"].append(iTurn)
	k = iTurn - P2["t0"]
	run("GRANT", grants, iTurn)
	run("EVENT", events, iTurn)
	if k == 1:
		run("COND", conditions)
	if k >= 2:
		run("FINALE", finaleStep, iTurn)
	if P2["mode"] == "destiny":
		if k >= 2:
			run("SKIES", keepPeace, iTurn)
			run("ASSEMBLY", assembly, iTurn)
		if k >= 3:
			run("RULEA", ruleA, iTurn)
		if k >= P2["capAt"]:
			run("CAPITAL", capture, iTurn)
		if k == 20:
			run("SWARM", swarm, iTurn)
		if k == cfgInt("scn_savek", -1):
			run("SAVE", saveNow, iTurn)
	if P2["mode"] == "concord":
		if k >= 1 and cfgInt("scn_commons", 0):
			# variant: player 0 runs the Sol Commons (its AI then votes for Common Heritage, which forces it on everybody)
			iC = T("CIVIC_HZ_SOL_COMMONS")
			pl0 = GC.getPlayer(0)
			if iC >= 0 and not pl0.isCivic(iC) and not P2.get("asmEnd"):
				pl0.setCivics(GC.getCivicInfo(iC).getCivicOptionType(), iC)
				if not P2.has_key("commonsSet"):
					P2["commonsSet"] = iTurn
					note("ASSEMBLY", "game turn %d: player 0 set to the Sol Commons by script (running now %s)" % (iTurn, pl0.isCivic(iC)))
		if k >= 2:
			run("SKIES", keepPeace, iTurn)
			run("ASSEMBLY", assembly, iTurn)
		if k == P2["turns"] - cfgInt("scn_asmend", 8) and P2.get("asmEnd") is None:
			# "ends": the Assembly's wonder destroyed by script - the vote source goes inactive, a forced civic must be released
			c = getCity("earth2")
			c.changeHasBuilding(T(DD.ASSEMBLY_BUILDING), False)
			P2["asmEnd"] = iTurn
			note("ASSEMBLY", "game turn %d: the General Assembly of Sol taken out of %s by script; active now %s; Commons forced %s" % (iTurn,
				asc(c.getName()), GAME.isDiploVote(T(DD.ASSEMBLY_SOURCE)), GAME.isForceCivic(T("CIVIC_HZ_SOL_COMMONS"))))
	if P2["mode"] == "garden" and GAME.getWinner() != -1:
		vi = GAME.getVictory()
		check("WIN", GAME.getWinner() == GC.getPlayer(0).getTeam() and vi == T("VICTORY_HZ_GARDEN"), "Mastery off: game turn %d - winner team %d with %s "
			"(Garden finale built in game turn %s)" % (iTurn, GAME.getWinner(), vi >= 0 and GC.getVictoryInfo(vi).getType() or vi,
			P2["fin"].get("GARDEN", {}).get("turn")))
		end("the game was won")
		return
	if len(P2["seen"]) >= P2["turns"]:
		end("%d turns" % len(P2["seen"]))


def onUpdate():
	# a won game may stop sending BeginGameTurn: the Garden check is also made here
	if P2["done"] or P2["t0"] is None or P2["mode"] != "garden":
		return
	GAME = GC.getGame()
	if GAME.getWinner() != -1:
		vi = GAME.getVictory()
		check("WIN", GAME.getWinner() == GC.getPlayer(0).getTeam() and vi == T("VICTORY_HZ_GARDEN"), "Mastery off: winner team %d with %s (Garden "
			"finale built in game turn %s; now game turn %d, state %d)" % (GAME.getWinner(), vi >= 0 and GC.getVictoryInfo(vi).getType() or vi,
			P2["fin"].get("GARDEN", {}).get("turn"), GAME.getGameTurn(), GAME.getGameState()))
		end("the game was won")


def concordEnd():
	"""the Concord's long run: what the AI's Assembly did in P2["turns"] turns"""
	GAME = GC.getGame()
	pl = GC.getPlayer(0)
	first = {}
	for t, st in P2["asmLog"]:
		for v in st[2]:
			if not first.has_key(v):
				first[v] = t
	charters = [v.replace("VOTE_HZ_", "") for v in DD.CHARTER_VOTES]
	passed = [(v, first[v]) for v in charters if first.has_key(v)]
	note("CONCORD", "%d turns: Charter articles passed %d of 6 %s; First Speaker passed in %s; secretary team now %d" % (len(P2["seen"]), len(passed),
		passed, first.get("FIRST_SPEAKER"), GAME.getSecretaryGeneral(T(DD.ASSEMBLY_SOURCE))))
	for s in ("BUILDING_HZ_CONCORD_SPEAKER", "BUILDING_HZ_CONCORD_CHARTER", "BUILDING_HZ_CONCORD_OPEN_SKIES"):
		o = [x[0] for x in P2["own"].get(s, []) if x[1] == 0]
		note("CONCORD", "%s granted to player 0 in %s" % (s.replace("BUILDING_HZ_", ""), o or "never"))
	nCh = len(passed)
	ch = [x[0] for x in P2["own"].get("BUILDING_HZ_CONCORD_CHARTER", []) if x[1] == 0]
	if nCh >= 4:
		t4 = sorted([t for v, t in passed])[3]
		check("CONCORD", len(ch) == 1 and ch[0] >= t4, "the Charter marker came once (%s) after the fourth article (game turn %d)" % (ch, t4))
	else:
		check("CONCORD", not ch, "fewer than 4 articles passed (%d): no Charter marker (%s)" % (nCh, ch or "none"))
	f = P2["fin"].get("CONCORD")
	if f is not None:
		ep = [(ty, t) for (iP, ty), t in P2["ev"].items() if iP == 0 and ty.startswith("EVENT_HZ_DC") and ty.find("EPILOGUE") >= 0]
		check("CONCORD", f.get("met") is not None and pl.getBuildingCount(T(REWARD["CONCORD"])) >= 1 and len(ep) == 1, "Concord finale built in "
			"game turn %d: countdown >= 0 from %s, Epilogue %s, reward %s %d" % (f["turn"], f.get("met"), ep, REWARD["CONCORD"].replace("BUILDING_HZ_",
			""), pl.getBuildingCount(T(REWARD["CONCORD"]))))
	if P2["forced"] is not None:
		bound = [(t, st[4], st[5]) for t, st in P2["asmLog"] if st[3]]
		after = [(t, st[3]) for t, st in P2["asmLog"] if P2.get("asmEnd") is not None and t > P2["asmEnd"]]
		check("ASSEMBLY", not [1 for t, m, r in bound[1:] if m != r] and (P2.get("asmEnd") is None or (after and not after[-1][1])),
			"Common Heritage forced from game turn %d: every member runs the Commons while it is in force %s; after the Assembly was taken "
			"out (game turn %s): forced %s" % (P2["forced"], bound[:6], P2.get("asmEnd"), after or "-"))
	npc = [i for i in xrange(GC.getMAX_PLAYERS()) if GC.getPlayer(i).isAlive() and GC.getPlayer(i).isNPC() and
		GC.getPlayer(i).getVotes(-1, T(DD.ASSEMBLY_SOURCE)) > 0]
	check("ASSEMBLY", not npc, "no NPC player holds Assembly votes (%s); PythonErr is checked below" % (npc or "none"))
	check("WIN", GAME.getWinner() == -1 and not P2["win"], "Mastery on: nobody won in %d turns (no vote ends the game)" % len(P2["seen"]))


def end(reason):
	if P2["done"]:
		return
	P2["done"] = 1
	GAME = GC.getGame()
	pl = GC.getPlayer(0)
	team0 = pl.getTeam()
	mk = [m[0] for m in DD.MARKERS]
	if P2["mode"] == "concord":
		run("CONCORD", concordEnd)
	if P2["mode"] == "destiny":
		multi = [(key, sorted(v.keys())) for key, v in P2["byTurn"].items() if len(v) > 1]
		check("RULE8", not multi, "at most ONE new marker per team per game turn: %s" % (multi[:4] or "held"))
		for s in mk:
			o = P2["own"].get(s, [])
			firsts = [x for x in o if x[1] == 0]
			check("MARKER", len(firsts) == 1 and firsts[0][0] > P2.get("cond", 999), "%s: granted to player 0 %d time(s) (turns %s), after its condition "
				"(game turn %s)" % (s.replace("BUILDING_HZ_", ""), len(firsts), [x[0] for x in firsts], P2.get("cond")))
		if P2["mate"] >= 0:
			pm = GC.getPlayer(P2["mate"])
			miss = [s for s in mk if pl.getBuildingCount(T(s)) > 0 and pm.getBuildingCount(T(s)) <= 0]
			check("TEAM", pm.getTeam() == team0 and not miss, "rule b: the team mate (player %d, team %d) owns every marker player 0 owns; missing: %s" % (
				P2["mate"], pm.getTeam(), miss or "none"))
		for kk in P2["fin"].keys():
			rw = T(REWARD[kk])
			n = 0
			for iP in pcPlayers():
				n += GC.getPlayer(iP).getBuildingCount(rw)
			bat = {"VOYAGE": "DV", "GARDEN": "DG", "CONCORD": "DC", "CHRONICLE": "DK"}[kk]
			ep = [(iP, ty, t) for (iP, ty), t in P2["ev"].items() if ty.startswith("EVENT_HZ_%s" % bat) and ty.find("EPILOGUE") >= 0]
			check("EPILOGUE", n >= 1 and len([1 for x in ep if x[0] == 0]) <= 1, "%s: the Epilogue's reward %s exists %d time(s); Epilogue events chosen: %s" % (kk,
				REWARD[kk].replace("BUILDING_HZ_", ""), n, ep))
		if P2["swarm"] is not None:
			sw = sorted([(t, ty) for (iP, ty), t in P2["ev"].items() if iP == 0 and (ty.find("DYSON") >= 0 or ty.find("SWARM") >= 0 or ty.startswith("EVENT_HZ_DS"))])
			epi = [t for t, ty in sw if ty.startswith("EVENT_HZ_DS")]
			r1 = [t for t, ty in sw if not ty.startswith("EVENT_HZ_DS")]
			check("SWARM", epi and r1 and min(epi) - P2["swarm"] >= 5 and min(r1) <= P2["swarm"] + 1, "the Coordinator was given in game turn %d: round 1's event "
				"chosen in %s, the DS Epilogue in %s (5 x speed turns later expected; never on the same turn) %s" % (P2["swarm"], r1, epi, sw))
		for kk in P2["fin"].keys():
			f = P2["fin"][kk]
			check("FINALE", f.get("met") is not None, "%s: finale built in game turn %d; the victory's countdown >= 0 from game turn %s on (testVictory "
				"starts after %d elapsed turns); the game went on" % (kk, f["turn"], f.get("met"), GC.getGameSpeedInfo(GAME.getGameSpeedType()).getSpeedPercent() / 10))
		if P2["forced"] is not None:
			bound = [(t, st[4], st[5]) for t, st in P2["asmLog"] if st[3]]
			check("ASSEMBLY", not [1 for t, m, r in bound if m != r], "Common Heritage in force from game turn %d: every member runs the Commons while "
				"it is forced: %s; forced at the end: %s" % (P2["forced"], bound, P2["asm"] and P2["asm"][3]))
		src = T(DD.ASSEMBLY_SOURCE)
		note("ASSEMBLY", "vote source active %s; First Speaker (secretary) team %d; votes passed: %s; forced civic options: %s; secretary timer %d, vote timer %d" % (
			GAME.isDiploVote(src), GAME.getSecretaryGeneral(src), [GC.getVoteInfo(v).getType() for v in xrange(GC.getNumVoteInfos()) if GAME.isVotePassed(v)],
			[GC.getCivicOptionInfo(o).getType() for o in xrange(GC.getNumCivicOptionInfos()) if GAME.isForceCivicOption(o)], GAME.getSecretaryGeneralTimer(src),
			GAME.getVoteTimer(src)))
		check("WIN", GAME.getWinner() == -1 and not P2["win"], "Mastery on: nobody won in %d turns although %d finales were built (%s)" % (len(P2["seen"]),
			len(P2["fin"]), sorted(P2["fin"].keys())))
	run("LOG", pyErrCheck, "LOG")
	summary()
	log("R8 P2 DONE")
	finish("crescendo_p2 %s: %s" % (P2["mode"], reason))
