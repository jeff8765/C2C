# Scenario for the bench hook (Python 2.4, tabs): engine rebuilt20 A/B soak (audit-ai, 2026-12-13). Lines "R20S".
# A new game played by the AI (autorun). Optional: at turn ctl:scn_grant every civilization gets every enabled
# technology of era <= ctl:scn_era (an era jump, to reach the content of later eras in a short run).
# Every ctl:scn_every turns: per civilization cities, population, technologies, score, gold, era; per city the
# buildings it HAS (first turn seen, per Type of ctl:scn_ref = ref_buildings.tsv); crime / disease / education per city.
# Every ctl:scn_could turns: the (civ, building) pairs some city of the civ could build now (canConstruct).
# The run ends after ctl:scn_max turns. Files in the run folder: r20_built.tsv, r20_could.tsv, r20_progress.tsv,
# r20_props.tsv.
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
SV = {"t0": None, "done": 0, "w0": None, "b": [], "info": {}, "built": {}, "could": {}, "prog": [], "props": [],
	"granted": 0, "pid": {}}


def note(s):
	log("R20S " + s)


def wfile(name, lines):
	f = open(os.path.join(outdir, name), "w")
	f.write("\n".join(lines) + "\n")
	f.close()


def civs():
	out = []
	for p in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(p)
		if pl.isAlive() and not pl.isNPC() and not pl.isMinorCiv() and not (p == 0 and pl.isHuman()):
			out.append(p)		# the human seat (ctl:endturn=1, it only carries the difficulty) is left out
	return out


def prepare():
	bid = {}
	for b in xrange(GC.getNumBuildingInfos()):
		bid[GC.getBuildingInfo(b).getType()] = b
	rows = open(cfg.get("scn_ref", "")).read().replace("\r", "").split("\n")
	head = rows[0].split("\t")
	for r in rows[1:]:
		if not r.strip():
			continue
		d = dict(zip(head, r.split("\t")))
		b = bid.get(d["type"], -1)
		if b < 0:
			continue
		info = GC.getBuildingInfo(b)
		if info.getProductionCost() <= 0:
			continue
		SV["b"].append(b)
		SV["info"][b] = d
	for name in ("PROPERTY_CRIME", "PROPERTY_DISEASE", "PROPERTY_EDUCATION"):
		for i in xrange(GC.getNumPropertyInfos()):
			if GC.getPropertyInfo(i).getType() == name:
				SV["pid"][name] = i
	note("PREPARE %d buildings of the reference list in this game; properties %s" % (len(SV["b"]), SV["pid"]))


def grant(era):
	t0 = time.clock()
	nT = GC.getNumTechInfos()
	want = [i for i in xrange(nT) if not GC.getTechInfo(i).isDisable() and GC.getTechInfo(i).getEra() <= era]
	done = {}
	n = 0
	for p in civs():
		tm = GC.getPlayer(p).getTeam()
		if done.has_key(tm):
			continue
		done[tm] = 1
		T = GC.getTeam(tm)
		for i in want:
			if not T.isHasTech(i):
				T.setHasTech(i, True, p, False, False)
				n += 1
	note("GRANT era <= %d to %d teams: %d grants in %.1f s" % (era, len(done), n, time.clock() - t0))


def progress(iTurn):
	nT = GC.getNumTechInfos()
	for p in civs():
		pl = GC.getPlayer(p)
		T = GC.getTeam(pl.getTeam())
		nTech = 0
		for i in xrange(nT):
			if T.isHasTech(i):
				nTech += 1
		pop = 0
		ham = 0
		c, it = pl.firstCity(False)
		while c:
			pop += c.getPopulation()
			ham += c.getYieldRate(YieldTypes.YIELD_PRODUCTION)
			c, it = pl.nextCity(it, False)
		SV["prog"].append("%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d" % (iTurn, p, pl.getNumCities(), pop, nTech, GC.getGame().getPlayerScore(p),
			pl.getGold(), pl.getCurrentEra(), ham, int(pl.isAnarchy())))


def buildPass(iTurn, bCould):
	t0 = time.clock()
	nb = 0
	nc = 0
	pid = SV["pid"]
	for p in civs():
		pl = GC.getPlayer(p)
		c, it = pl.firstCity(False)
		while c:
			for b in SV["b"]:
				if c.hasBuilding(b):
					if not SV["built"].has_key((p, b)):
						SV["built"][(p, b)] = iTurn
					nb += 1
				elif bCould and not SV["could"].has_key((p, b)) and c.canConstruct(b, False, False, False):
					SV["could"][(p, b)] = iTurn
					nc += 1
			try:
				pr = c.getProperties()
				vals = []
				for name in ("PROPERTY_CRIME", "PROPERTY_DISEASE", "PROPERTY_EDUCATION"):
					if pid.has_key(name):
						vals.append(str(pr.getValueByProperty(pid[name])))
					else:
						vals.append("")
				SV["props"].append("%d\t%d\t%d\t%s" % (iTurn, p, c.getPopulation(), "\t".join(vals)))
			except:
				pass
			c, it = pl.nextCity(it, False)
	note("SCAN turn %d: standing %d, new could %d, distinct built %d, distinct could %d (%.1f s)" % (iTurn, nb, nc,
		len(SV["built"]), len(SV["could"]), time.clock() - t0))


def endFiles(iTurn):
	bn = lambda b: GC.getBuildingInfo(b).getType()

	def era(b):
		t = GC.getBuildingInfo(b).getPrereqAndTech()
		if t < 0:
			return -1
		return GC.getTechInfo(t).getEra()
	wfile("r20_built.tsv", ["player\tbuilding\tfirst_turn\torigin\tkind\tbucket\tprop\tera"] + ["%d\t%s\t%d\t%s\t%s\t%s\t%s\t%d" % (
		k[0], bn(k[1]), v, SV["info"][k[1]]["origin"], SV["info"][k[1]]["kind"], SV["info"][k[1]]["bucket"],
		SV["info"][k[1]]["prop"], era(k[1])) for k, v in sorted(SV["built"].items())])
	wfile("r20_could.tsv", ["player\tbuilding\tfirst_turn\torigin\tkind\tbucket\tprop\tera"] + ["%d\t%s\t%d\t%s\t%s\t%s\t%s\t%d" % (
		k[0], bn(k[1]), v, SV["info"][k[1]]["origin"], SV["info"][k[1]]["kind"], SV["info"][k[1]]["bucket"],
		SV["info"][k[1]]["prop"], era(k[1])) for k, v in sorted(SV["could"].items())])
	wfile("r20_progress.tsv", ["turn\tplayer\tcities\tpop\ttechs\tscore\tgold\tera\thammers\tanarchy"] + SV["prog"])
	wfile("r20_props.tsv", ["turn\tplayer\tpop\tcrime\tdisease\teducation"] + SV["props"])
	note("END turn %d after %d turns, %.0f s: distinct built %d, distinct could %d" % (iTurn, iTurn - SV["t0"],
		time.clock() - SV["w0"], len(SV["built"]), len(SV["could"])))


def onStart():
	G = GC.getGame()
	SV["t0"] = G.getGameTurn()
	# the difficulty: the game's handicap is the average of the human seats' (CvGame::averageHandicaps) and sets the
	# AI's cost percentages; quickstart ignores QuickHandicap, so the human seat's handicap is set here
	# (autorun: no seat is human; a seat on AI autoplay counts as a disabled human - isHumanPlayer(true) - so seat 0 is
	# put on autoplay first; it plays as an AI either way)
	G.setAIAutoPlay(0, 5000)
	want = cfg.get("scn_handicap", "HANDICAP_MONARCH")
	for h in xrange(GC.getNumHandicapInfos()):
		if GC.getHandicapInfo(h).getType() == want:
			GC.getPlayer(0).setHandicap(h, True)
	note("START turn %d handicap %s speed %s map %s" % (SV["t0"], GC.getHandicapInfo(G.getHandicapType()).getType(),
		GC.getGameSpeedInfo(G.getGameSpeedType()).getType(), cfg.get("Map", "?")))
	try:
		prepare()
		progress(SV["t0"])
		buildPass(SV["t0"], True)
	except:
		fail("R20S start")
	SV["w0"] = time.clock()


def onTurn(iTurn):
	if SV["t0"] is None or SV["done"]:
		return
	k = iTurn - SV["t0"]
	try:
		g = int(cfg.get("scn_grant", "-1"))
		if g >= 0 and k >= g and not SV["granted"]:
			SV["granted"] = 1
			grant(int(cfg.get("scn_era", "4")))
		if k % int(cfg.get("scn_every", "10")) == 0:
			progress(iTurn)
			buildPass(iTurn, k % int(cfg.get("scn_could", "30")) == 0)
	except:
		fail("R20S turn")
	if k >= int(cfg.get("scn_max", "150")):
		SV["done"] = 1
		try:
			progress(iTurn)
			buildPass(iTurn, True)
			endFiles(iTurn)
		except:
			fail("R20S end")
		finish("R20S done")
