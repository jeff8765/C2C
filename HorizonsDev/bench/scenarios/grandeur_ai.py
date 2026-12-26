# Scenario for the bench hook (Python 2.4, tabs): round 11 "Grandeur" - BENCH_BRIEF_R11 B5, moving games under AI
# autoplay (autorun=1).  r11-bench, 2026-11-28.  Lines "R11 OK <test>" / "R11 FAIL <test>" / "R11 <test>"; files in
# the run folder: ai_built.tsv (every round-11 building / unit / project / corporation anyone made, with turn and
# player), ai_civics.tsv (per AI and turn: the civic of the four ladders), ai_stories.tsv (round-11 story firings),
# ai_never.tsv (round-11 items nobody made), ai_progress.tsv (every scn_every turns).
#   MOVE   the game moves: scn_turns turns end (the bench's timeout catches a hang), no Python exception
#          (PythonErr.log), HzGrandeur._errors empty
#   RES    the AIs research round-11 technologies (count per AI)
#   MAKE   round-11 buildings / wonders / units / projects / corporations made (event handlers buildingBuilt,
#          unitBuilt, projectBuilt, corporationFounded - the engine's own events)
#   LADDER how far each AI climbed the four ladders (Language, Family, Urbanism, Doctrine; rung = the civic's place
#          in its category ordered by technology column)
#   G10    round-11 stories fire only on turns with turn % 48 in {2, 10, 18, 26, 34, 42}; never two of the same era
#          in one turn for one player
# ctl keys: scn_lists (r11_lists.tsv), scn_turns (stop after this many turns), scn_every (10)
# Runs: new game  bench.py run r11b5_new turns=152 timeout=... quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD autorun=1 ...
#       late game bench.py run r11b5_late turns=62 ... Era=C2C_ERA_INDUSTRIAL ...
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "grandeur_lib.py"), globals())
AI = {"allB": {}, "allU": {}, "t0": None, "done": 0, "built": [], "civ": [], "stories": [], "seenEv": {}, "prog": [], "r11": {}, "ladder": {},
	"rows": [], "maxRung": {}, "startRung": {}}
LADDERS = (("LANGUAGE", "CIVICOPTION_LANGUAGE"), ("FAMILY", "CIVICOPTION_HZ_FAMILY"), ("URBANISM", "CIVICOPTION_HZ_CITIES"),
	("DOCTRINE", "CIVICOPTION_HZ_DOCTRINE"))


def readLists():
	path = cfg.get("scn_lists", os.path.join(_D, "r11_lists.tsv"))
	for line in open(path, "r").readlines():
		parts = line.rstrip("\r\n").split("\t")
		if len(parts) >= 3:
			AI["rows"].append((parts[0], parts[1], parts[2]))
	kinds = {"X": "tech", "B": "building", "U": "unit", "J": "project", "C": "corporation", "V": "civic"}
	for k, ty, b in AI["rows"]:
		if kinds.has_key(k):
			AI["r11"].setdefault(kinds[k], {})[ty] = b


def isR11(kind, ty):
	return AI["r11"].get(kind, {}).has_key(ty)


def ladders():
	"""{ladder: [civic indexes ordered by technology column]}"""
	out = {}
	for name, oty in LADDERS:
		o = T(oty)
		if o < 0:
			continue
		cs = []
		for c in xrange(GC.getNumCivicInfos()):
			ci = GC.getCivicInfo(c)
			if ci.getCivicOptionType() == o:
				tp = ci.getTechPrereq()
				x = 0
				if tp >= 0:
					x = GC.getTechInfo(tp).getGridX()
				cs.append((x, ci.getType(), c))
		cs.sort()
		out[name] = (o, [c for x, ty, c in cs])
	AI["ladder"] = out
	note("LADDER", "; ".join(["%s %d rungs" % (n, len(v[1])) for n, v in out.items()]))


def rungs(iP):
	pl = GC.getPlayer(iP)
	out = {}
	for name in AI["ladder"].keys():
		o, cs = AI["ladder"][name]
		c = pl.getCivics(o)
		r = -1
		if c in cs:
			r = cs.index(c)
		out[name] = (r, c)
	return out


# ------------------------------------------------------------------------------------------------ event handlers
def _who(p):
	try:
		return int(p)
	except:
		return -1


def onBuildingBuilt(argsList):
	try:
		city, iB = argsList[0], argsList[1]
		ty = GC.getBuildingInfo(iB).getType()
		AI["allB"][ty] = AI["allB"].get(ty, 0) + 1
		if isR11("building", ty):
			AI["built"].append(("B", ty, city.getOwner(), GC.getGame().getGameTurn()))
	except:
		pass


def onUnitBuilt(argsList):
	try:
		city, unit = argsList[0], argsList[1]
		ty = GC.getUnitInfo(unit.getUnitType()).getType()
		AI["allU"][ty] = AI["allU"].get(ty, 0) + 1
		if isR11("unit", ty):
			AI["built"].append(("U", ty, city.getOwner(), GC.getGame().getGameTurn()))
	except:
		pass


def onProjectBuilt(argsList):
	try:
		city, iP = argsList[0], argsList[1]
		ty = GC.getProjectInfo(iP).getType()
		if isR11("project", ty):
			AI["built"].append(("J", ty, city.getOwner(), GC.getGame().getGameTurn()))
	except:
		pass


def onCorporationFounded(argsList):
	try:
		iC, iPlayer = argsList[0], argsList[1]
		ty = GC.getCorporationInfo(iC).getType()
		if isR11("corporation", ty):
			AI["built"].append(("C", ty, iPlayer, GC.getGame().getGameTurn()))
	except:
		pass


def hook():
	import CvEventInterface
	em = CvEventInterface.getEventManager()
	em.addEventHandler("buildingBuilt", onBuildingBuilt)
	em.addEventHandler("unitBuilt", onUnitBuilt)
	em.addEventHandler("projectBuilt", onProjectBuilt)
	em.addEventHandler("corporationFounded", onCorporationFounded)


# ------------------------------------------------------------------------------------------------ per turn
def storyEvents():
	"""[(event index, trigger Type, era)] of the round-11 stories"""
	if AI.has_key("sev"):
		return AI["sev"]
	out = []
	try:
		import HzGrandeur
		for ty in HzGrandeur.D.STORIES.keys():
			ti = T(ty)
			if ti < 0:
				continue
			e = GC.getEventTriggerInfo(ti).getEvent(0)
			if e >= 0:
				out.append((e, ty, HzGrandeur.D.STORIES[ty][0]))
	except:
		fail("story events")
	AI["sev"] = out
	return out


def scanStories(t):
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		for e, ty, era in storyEvents():
			k = (iP, e)
			if AI["seenEv"].has_key(k):
				continue
			if pl.getEventOccured(e) is not None:
				AI["seenEv"][k] = t
				AI["stories"].append((t, iP, ty, era))


def progress(t):
	tl = []
	for iP in pcPlayers():
		pl = GC.getPlayer(iP)
		team = GC.getTeam(pl.getTeam())
		n11 = 0
		for ty in AI["r11"].get("tech", {}).keys():
			i = T(ty)
			if i >= 0 and team.isHasTech(i):
				n11 += 1
		r = rungs(iP)
		for name in r.keys():
			k = (iP, name)
			if not AI["startRung"].has_key(k):
				AI["startRung"][k] = r[name][0]
			if r[name][0] > AI["maxRung"].get(k, -1):
				AI["maxRung"][k] = r[name][0]
		AI["civ"].append("%d\t%d\t%s" % (t, iP, "\t".join(["%s:%d:%s" % (n, r[n][0], cshort(r[n][1])) for n in sorted(r.keys())])))
		tl.append("%d\t%d\t%s\t%d\t%d\t%s\t%d" % (t, iP, civName(pl), pl.getNumCities(), techCounts(pl.getTeam())[0], eraType(pl.getCurrentEra()), n11))
	AI["prog"].extend(tl)


def onStart():
	AI["t0"] = GC.getGame().getGameTurn()
	try:
		readLists()
		hook()
		ladders()
		storyEvents()
		progress(AI["t0"])
		note("START", "turn %d, %d players; round-11 Types listed: %s" % (AI["t0"], len(pcPlayers()), ", ".join(["%s %d" % (k, len(v)) for k, v in AI["r11"].items()])))
	except:
		fail("grandeur_ai onStart")


def onTurn(iTurn):
	if AI["done"] or AI["t0"] is None:
		return
	try:
		scanStories(iTurn)
		n = iTurn - AI["t0"]
		if n % cfgInt("scn_every", 10) == 0:
			progress(iTurn)
			nB = len([1 for x in AI["built"] if x[0] == "B"])
			nU = len([1 for x in AI["built"] if x[0] == "U"])
			note("PROG", "turn %d: round-11 buildings %d, units %d, projects %d, corporations %d, story firings %d" % (iTurn, nB, nU,
				len([1 for x in AI["built"] if x[0] == "J"]), len([1 for x in AI["built"] if x[0] == "C"]), len(AI["stories"])))
		if n >= cfgInt("scn_turns", 60):
			end(iTurn)
	except:
		fail("grandeur_ai onTurn %d" % iTurn)


def end(t):
	AI["done"] = 1
	progress(t)
	G = GC.getGame()
	ok("MOVE", "%d turns played (turn %d -> %d)" % (t - AI["t0"], AI["t0"], t))
	try:
		import HzGrandeur
		check("MOVE", HzGrandeur._errors == [], "HzGrandeur._errors %s" % HzGrandeur._errors)
	except:
		fail("HzGrandeur errors")
	pyErrCheck("MOVE")
	# research
	res = []
	for iP in pcPlayers():
		team = GC.getTeam(GC.getPlayer(iP).getTeam())
		n11 = len([1 for ty in AI["r11"].get("tech", {}).keys() if T(ty) >= 0 and team.isHasTech(T(ty))])
		res.append("%d:%d" % (iP, n11))
	note("RES", "round-11 technologies known per player (of %d): %s" % (len(AI["r11"].get("tech", {})), " ".join(res)))
	# made
	made = {}
	for k, ty, iP, turn in AI["built"]:
		made.setdefault((k, ty), []).append((iP, turn))
	byK = {}
	for (k, ty) in made.keys():
		byK[k] = byK.get(k, 0) + 1
	note("MAKE", "distinct round-11 items made: buildings %d (of %d), units %d (of %d), projects %d (of %d), corporations %d (of %d)" % (
		byK.get("B", 0), len(AI["r11"].get("building", {})), byK.get("U", 0), len(AI["r11"].get("unit", {})), byK.get("J", 0),
		len(AI["r11"].get("project", {})), byK.get("C", 0), len(AI["r11"].get("corporation", {}))))
	tl = ["U\t%s\t%d" % (k, v) for k, v in AI["allU"].items()] + ["B\t%s\t%d" % (k, v) for k, v in AI["allB"].items()]
	wfile("ai_alltally.tsv", ["kind\tType\tmade"] + tl)
	tu = [(v, k) for k, v in AI["allU"].items()]
	tu.sort()
	tu.reverse()
	note("MAKE", "ALL units trained: %d (%d types); most: %s; ALL buildings built: %d (%d types)" % (sum(AI["allU"].values()), len(tu),
		", ".join(["%s %d" % (k.replace("UNIT_", ""), v) for v, k in tu[:12]]), sum(AI["allB"].values()), len(AI["allB"])))
	wfile("ai_built.tsv", ["kind\tType\tplayer\tturn"] + ["%s\t%s\t%d\t%d" % x for x in AI["built"]])
	never = []
	for kind, k in (("building", "B"), ("unit", "U"), ("project", "J"), ("corporation", "C")):
		for ty in AI["r11"].get(kind, {}).keys():
			if not made.has_key((k, ty)):
				# was it ever possible for anyone?  the technology known by some team at the end
				tp = -1
				if T(ty) < 0:
					never.append("%s\t%s\t%s\tNOT IN THE GAME\t0" % (k, ty, AI["r11"][kind][ty]))
					continue
				if kind == "building":
					tp = GC.getBuildingInfo(T(ty)).getPrereqAndTech()
				elif kind == "unit":
					tp = GC.getUnitInfo(T(ty)).getPrereqAndTech()
				elif kind == "project":
					tp = GC.getProjectInfo(T(ty)).getTechPrereq()
				elif kind == "corporation":
					tp = GC.getCorporationInfo(T(ty)).getTechPrereq()
				known = 0
				for iP in pcPlayers():
					if tp >= 0 and GC.getTeam(GC.getPlayer(iP).getTeam()).isHasTech(tp):
						known += 1
				never.append("%s\t%s\t%s\t%s\t%d" % (k, ty, AI["r11"][kind][ty], ttype(tp), known))
	wfile("ai_never.tsv", ["kind\tType\tbatch\ttech\tplayers_with_tech"] + never)
	avail = [x for x in never if not x.endswith("\t0")]
	note("MAKE", "round-11 items nobody made although some player had the technology: %d (ai_never.tsv; first %s)" % (len(avail), [x.split("\t")[1] for x in avail[:15]]))
	# ladders
	lines = []
	for iP in pcPlayers():
		parts = []
		for name, oty in LADDERS:
			k = (iP, name)
			if AI["startRung"].has_key(k):
				parts.append("%s %d->%d" % (name.lower(), AI["startRung"][k], AI["maxRung"].get(k, -1)))
		lines.append("player %d (%s): %s" % (iP, civName(GC.getPlayer(iP)), ", ".join(parts)))
	note("LADDER", "rung at the start -> highest rung held: " + "; ".join(lines))
	wfile("ai_civics.tsv", ["turn\tplayer\tladders"] + AI["civ"])
	wfile("ai_progress.tsv", ["turn\tplayer\tciv\tcities\ttechs\tera\tr11techs"] + AI["prog"])
	# G10
	slots = (2, 10, 18, 26, 34, 42)
	off = [x for x in AI["stories"] if (x[0] % 48) not in slots]
	same = {}
	for turn, iP, ty, era in AI["stories"]:
		same.setdefault((turn, iP, era), []).append(ty)
	two = [(k, v) for k, v in same.items() if len(v) > 1]
	wfile("ai_stories.tsv", ["turn\tplayer\ttrigger\tera"] + ["%d\t%d\t%s\t%s" % x for x in AI["stories"]])
	check("G10", not off and not two, "%d round-11 story firings: off the slots %d %s; two of one era in one turn for one player %d %s" % (
		len(AI["stories"]), len(off), off[:5], len(two), two[:3]))
	summary()
	log("R11 AI DONE")
	finish("grandeur_ai")
