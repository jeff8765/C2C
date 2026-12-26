# Scenario for the bench hook (Python 2.4): round 8 "Crescendo", baseline 4c / Stage 2.7 - an AI game (bench.py run,
# new game, all AI).  Every game turn: civic changes of every civilization (civic_changes.tsv), anarchy, revolutions;
# at the turns in scn_marks (default 20,40,60 after the start) the civics each civilization holds (civics_at.tsv);
# after scn_turns turns the run ends itself ("R8 AI DONE").  The hook's T lines give the turn times.
# ctl: scn_turns=60, scn_marks=20,40,60, scn_out=<folder> (default: the run folder)
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "crescendo_lib.py"), globals())
AI = {"t0": None, "turns": cfgInt("scn_turns", 60), "marks": [int(x) for x in cfg.get("scn_marks", "20,40,60").split(",")],
	"prev": {}, "changes": [], "rev": {}, "anarchy": {}, "at": [], "done": 0}
OUTD = cfg.get("scn_out", outdir)


def wout(name, lines):
	p = os.path.join(OUTD, name)
	f = open(p, "w")
	f.write("\n".join(lines) + "\n")
	f.close()
	return p


def civicsOf(pl):
	return [pl.getCivics(o) for o in xrange(GC.getNumCivicOptionInfos())]


def r8sets():
	"""round 8's Types per kind (bench\out\r8p1_ref\r8_types.tsv), as engine indices"""
	if AI.has_key("r8"):
		return AI["r8"]
	out = {"TechInfo": [], "BuildingInfo": [], "UnitInfo": [], "ReligionInfo": [], "CorporationInfo": [], "CivicInfo": []}
	p = cfg.get("scn_types", os.path.join(os.path.dirname(os.path.dirname(cfg["scenario"])), "out", "r8p1_ref", "r8_types.tsv"))
	f = open(p, "r")
	for line in f.readlines()[1:]:
		parts = line.rstrip("\r\n").split("\t")
		if len(parts) >= 4 and out.has_key(parts[0]) and parts[3] == "0":
			i = T(parts[1])
			if i >= 0:
				out[parts[0]].append(i)
	f.close()
	AI["r8"] = out
	return out


def inventory(k):
	"""item 9 (round 8): per civilization the round-8 technologies, buildings, units, religions and corporations it has;
	who founded the six religions; the Purpose civic held"""
	GAME = GC.getGame()
	s = r8sets()
	iPurpose = T("CIVICOPTION_HZ_PURPOSE")
	rows = []
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		team = GC.getTeam(pl.getTeam())
		nT = len([1 for t in s["TechInfo"] if team.isHasTech(t)])
		nB = len([1 for b in s["BuildingInfo"] if pl.getBuildingCount(b) > 0])
		nU = len([1 for u in s["UnitInfo"] if pl.getUnitCount(u) > 0])
		rel = [GC.getReligionInfo(r).getType().replace("RELIGION_HZ_", "") for r in s["ReligionInfo"] if pl.getHasReligionCount(r) > 0]
		cor = [GC.getCorporationInfo(c).getType().replace("CORPORATION_HZ_", "") for c in s["CorporationInfo"] if pl.getHasCorporationCount(c) > 0]
		pur = iPurpose >= 0 and cname(pl.getCivics(iPurpose)).replace("CIVIC_HZ_", "") or "-"
		rows.append("%d %s: techs %d, buildings %d, units %d, religions %s, corporations %s, Purpose %s" % (iP, civName(pl), nT, nB, nU, rel, cor, pur))
	hol = []
	for r in s["ReligionInfo"]:
		if GAME.isReligionFounded(r):
			h = GAME.getHolyCity(r)
			hol.append("%s: founded turn %d, holy city %s" % (GC.getReligionInfo(r).getType().replace("RELIGION_HZ_", ""), GAME.getReligionGameTurnFounded(r),
				h is not None and "%s (player %d)" % (asc(h.getName()), h.getOwner()) or "-"))
		else:
			hol.append("%s: not founded" % GC.getReligionInfo(r).getType().replace("RELIGION_HZ_", ""))
	note("INV", "+%d round 8 per civilization: %s; religions: %s" % (k, " | ".join(rows), hol))


def onStart():
	GAME = GC.getGame()
	AI["t0"] = GAME.getGameTurn()
	ps = []
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		AI["prev"][iP] = civicsOf(pl)
		ps.append("%d %s/%s" % (iP, civName(pl), GC.getLeaderHeadInfo(pl.getLeaderType()).getType().replace("LEADER_", "")))
	note("AI", "start: game turn %d, map %s, era %s, %d civic options, %d civics, players %s" % (AI["t0"], GC.getMap().getMapScriptName(),
		GC.getEraInfo(GAME.getStartEra()).getType(), GC.getNumCivicOptionInfos(), GC.getNumCivicInfos(), ps))


def onTurn(iTurn):
	if AI["done"] or AI["t0"] is None:
		return
	k = iTurn - AI["t0"]
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		now = civicsOf(pl)
		old = AI["prev"].get(iP, now)
		ch = [(o, old[o], now[o]) for o in xrange(len(now)) if o < len(old) and old[o] != now[o]]
		if ch:
			AI["rev"][iP] = AI["rev"].get(iP, 0) + 1
			for o, a, b in ch:
				AI["changes"].append("%d\t%d\t%s\t%s\t%s\t%s" % (iTurn, iP, civName(pl), GC.getCivicOptionInfo(o).getType(), cname(a), cname(b)))
		if pl.getAnarchyTurns() > 0:
			AI["anarchy"][iP] = AI["anarchy"].get(iP, 0) + 1
		AI["prev"][iP] = now
		if k in AI["marks"]:
			for o in xrange(len(now)):
				AI["at"].append("%d\t%d\t%s\t%s\t%s" % (k, iP, civName(pl), GC.getCivicOptionInfo(o).getType(), cname(now[o])))
	if k in AI["marks"]:
		note("AI", "turn %d (+%d): civics recorded for %d civilizations" % (iTurn, k, len(pcPlayers())))
		# written at every mark (run r8b_ai, 2026-11-15: the game vanished at +50 and the tables were lost)
		wout("civic_changes.tsv", ["turn\tplayer\tciv\toption\tfrom\tto"] + AI["changes"])
		wout("civics_at.tsv", ["after\tplayer\tciv\toption\tcivic"] + AI["at"])
		for iP in pcPlayers():
			pl = GC.getPlayer(iP)
			note("AI", "+%d player %d %s: revolutions so far %d, anarchy turns %d, cities %d, era %s, civics %s" % (k, iP, civName(pl),
				AI["rev"].get(iP, 0), AI["anarchy"].get(iP, 0), pl.getNumCities(), GC.getEraInfo(pl.getCurrentEra()).getType(),
				" ".join([cname(c).replace("CIVIC_", "") for c in civicsOf(pl)])))
	if k in AI["marks"] and cfg.get("scn_inventory") == "1":
		run("INV", inventory, k)
	if k >= AI["turns"]:
		AI["done"] = 1
		wout("civic_changes.tsv", ["turn\tplayer\tciv\toption\tfrom\tto"] + AI["changes"])
		wout("civics_at.tsv", ["after\tplayer\tciv\toption\tcivic"] + AI["at"])
		for iP in pcPlayers():
			pl = GC.getPlayer(iP)
			team = GC.getTeam(pl.getTeam())
			nT = len([1 for t in xrange(GC.getNumTechInfos()) if team.isHasTech(t)])
			note("AI", "player %d %s: revolutions %d, turns in anarchy %d, cities %d, techs %d, era %s" % (iP, civName(pl), AI["rev"].get(iP, 0),
				AI["anarchy"].get(iP, 0), pl.getNumCities(), nT, GC.getEraInfo(pl.getCurrentEra()).getType()))
		run("LOG", pyErrCheck, "LOG")
		summary()
		log("R8 AI DONE")
		finish("crescendo_ai done")
