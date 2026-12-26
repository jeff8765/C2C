# Scenario for the bench hook (Python 2.4, tabs): round 14 T6 - AI soak on the player's save copy (turn 1887), every
# seat on AI autoplay (player 0 re-set at its turn start). r14-bench, 2026-12-06; paper content/r14/BENCH_R14.md.
# Lines "R14A". The same scenario runs with the stage (round-14 lists non-empty) and without it (turn-time baseline).
#   onStart   ctl:scn_recalc=1 -> recalculateModifiers(); then EVERY living civilization (not NPC) gets every enabled
#             technology of era <= ctl:scn_era (7 = Information = column 144 in round 14's grid); time of the grant
#   each turn civics of every civilization (round-14 civics: adoption / drop lines; the four ladder categories)
#   every ctl:scn_every turns and at the end: per civilization and city the round-14 buildings it HAS (first turn seen)
#             and the ones it CAN build right now (canConstruct(b, False, False, False)), the round-14 technologies known
#   the run ends after ctl:scn_max turns or when ctl:scn_wall seconds of turns have passed (the turn count is logged)
#   files: soak_built.tsv, soak_could.tsv, soak_civics.tsv, soak_tech.tsv, soak_cities.tsv
# ctl:scn_ref=<folder with r14_buildings.tsv, r14_civics.tsv, r14_techs.tsv>
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
SV = {"t0": None, "done": 0, "w0": None, "b": [], "space": {}, "civ14": {}, "built": {}, "could": {}, "civrows": [], "last": {},
	"switch": {}, "t14": [], "lad": {}}
LADDERS = ("CIVICOPTION_LANGUAGE", "CIVICOPTION_HZ_FAMILY", "CIVICOPTION_HZ_CITIES", "CIVICOPTION_HZ_DOCTRINE")


def note(s):
	log("R14A " + s)


def asc(s):
	try:
		if isinstance(s, unicode):
			return s.encode("ascii", "replace")
		return str(s)
	except:
		return "?"


def wfile(name, lines):
	p = os.path.join(outdir, name)
	f = open(p, "w")
	f.write("\n".join(lines) + "\n")
	f.close()
	return p


def refRows(name):
	p = os.path.join(cfg.get("scn_ref", ""), name)
	rows = open(p).read().replace("\r", "").split("\n")
	head = rows[0].split("\t")
	return [dict(zip(head, r.split("\t"))) for r in rows[1:] if r.strip()]


def tname(i):
	if i < 0:
		return "NONE"
	return GC.getTechInfo(i).getType()


def civs():
	out = []
	for p in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(p)
		if pl.isAlive() and not pl.isNPC():
			out.append(p)
	return out


def prepare():
	bid = {}
	for b in xrange(GC.getNumBuildingInfos()):
		bid[GC.getBuildingInfo(b).getType()] = b
	for r in refRows("r14_buildings.tsv"):
		if bid.has_key(r["type"]):
			b = bid[r["type"]]
			SV["b"].append(b)
			if r.get("mapcat", "").find("EARTH") < 0:
				SV["space"][b] = 1
	cid = {}
	for c in xrange(GC.getNumCivicInfos()):
		cid[GC.getCivicInfo(c).getType()] = c
	for r in refRows("r14_civics.tsv"):
		if cid.has_key(r["type"]):
			SV["civ14"][cid[r["type"]]] = 1
	tid = {}
	for t in xrange(GC.getNumTechInfos()):
		tid[GC.getTechInfo(t).getType()] = t
	for r in refRows("r14_techs.tsv"):
		if tid.has_key(r["type"]):
			SV["t14"].append(tid[r["type"]])
	note("PREPARE round-14 buildings %d (space-only %d), civics %d, techs %d" % (len(SV["b"]), len(SV["space"]), len(SV["civ14"]), len(SV["t14"])))


def grant(era):
	# by ERA (not column) so that the run with and the run without the stage get the same core technologies: era <= 7
	# (Information) = column 144 in round 14's grid = column 137 in round 12's grid (T2 dumps: 1,135 / 1,047 enabled)
	t0 = time.clock()
	nT = GC.getNumTechInfos()
	want = [i for i in xrange(nT) if not GC.getTechInfo(i).isDisable() and GC.getTechInfo(i).getEra() <= era and GC.getTechInfo(i).getType() != "TECH_DUMMY"]
	col = 0
	for i in want:
		if GC.getTechInfo(i).getGridX() > col:
			col = GC.getTechInfo(i).getGridX()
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
	note("GRANT every civilization (%d teams): every enabled technology of era <= %d = up to column %d (%d of them, %d round-14): %d grants in %.1f s" % (len(done), era, col, len(want), len([i for i in want if i in SV["t14"]]), n,
		time.clock() - t0))


def civicPass(iTurn):
	nO = GC.getNumCivicOptionInfos()
	for p in civs():
		pl = GC.getPlayer(p)
		cur = [pl.getCivics(o) for o in xrange(nO)]
		old = SV["last"].get(p)
		if old is not None:
			for o in xrange(nO):
				if cur[o] != old[o]:
					SV["switch"][(p, o)] = SV["switch"].get((p, o), 0) + 1
					if SV["civ14"].has_key(cur[o]) or SV["civ14"].has_key(old[o]):
						SV["civrows"].append("%d\t%d\t%s\t%s\t%s" % (iTurn, p, GC.getCivicOptionInfo(o).getType(), GC.getCivicInfo(old[o]).getType(),
							GC.getCivicInfo(cur[o]).getType()))
		else:
			for o in xrange(nO):
				if SV["civ14"].has_key(cur[o]):
					SV["civrows"].append("%d\t%d\t%s\tSTART\t%s" % (iTurn, p, GC.getCivicOptionInfo(o).getType(), GC.getCivicInfo(cur[o]).getType()))
		SV["last"][p] = cur
		for o in xrange(nO):
			ty = GC.getCivicOptionInfo(o).getType()
			if ty in LADDERS:
				SV["lad"].setdefault((p, ty), []).append(GC.getCivicInfo(cur[o]).getType())


def buildPass(iTurn):
	t0 = time.clock()
	nb = 0
	nc = 0
	for p in civs():
		pl = GC.getPlayer(p)
		c, it = pl.firstCity(False)
		while c:
			for b in SV["b"]:
				if c.hasBuilding(b):
					if not SV["built"].has_key((p, b)):
						SV["built"][(p, b)] = (iTurn, asc(c.getName()))
					nb += 1
				elif c.canConstruct(b, False, False, False):
					if not SV["could"].has_key((p, b)):
						SV["could"][(p, b)] = (iTurn, asc(c.getName()))
					nc += 1
			c, it = pl.nextCity(it, False)
	note("SCAN turn %d: round-14 buildings standing %d, (city, building) pairs buildable now %d; distinct built %d, distinct ever buildable %d (%.1f s)" % (
		iTurn, nb, nc, len(SV["built"]), len(SV["could"]), time.clock() - t0))


def endFiles(iTurn):
	bn = lambda b: GC.getBuildingInfo(b).getType()
	wfile("soak_built.tsv", ["player\tbuilding\tfirst_turn\tcity"] + ["%d\t%s\t%d\t%s" % (k[0], bn(k[1]), v[0], v[1]) for k, v in sorted(SV["built"].items())])
	wfile("soak_could.tsv", ["player\tbuilding\tfirst_turn\tcity"] + ["%d\t%s\t%d\t%s" % (k[0], bn(k[1]), v[0], v[1]) for k, v in sorted(SV["could"].items())])
	wfile("soak_civics.tsv", ["turn\tplayer\toption\tfrom\tto"] + SV["civrows"])
	lad = []
	for (p, ty), seq in sorted(SV["lad"].items()):
		ch = []
		for x in seq:
			if not ch or ch[-1] != x:
				ch.append(x)
		lad.append("%d\t%s\t%s" % (p, ty, " > ".join(ch)))
	wfile("soak_ladders.tsv", ["player\toption\tsequence"] + lad)
	sw = ["%d\t%s\t%d" % (k[0], GC.getCivicOptionInfo(k[1]).getType(), v) for k, v in sorted(SV["switch"].items())]
	wfile("soak_switches.tsv", ["player\toption\tswitches"] + sw)
	tl = []
	cl = []
	for p in civs():
		pl = GC.getPlayer(p)
		T = GC.getTeam(pl.getTeam())
		k = [GC.getTechInfo(t).getType() for t in SV["t14"] if T.isHasTech(t)]
		tl.append("%d\t%s\t%d\t%d\t%s\t%s" % (p, asc(GC.getCivilizationInfo(pl.getCivilizationType()).getType()), pl.getNumCities(), len(k),
			tname(pl.getCurrentResearch()), " ".join(k)))
		c, it = pl.firstCity(False)
		while c:
			cl.append("%d\t%s\t%d\t%s\t%d" % (p, asc(c.getName()), c.getPopulation(), GC.getTerrainInfo(c.plot().getTerrainType()).getType(),
				c.getYieldRate(YieldTypes.YIELD_PRODUCTION)))
			c, it = pl.nextCity(it, False)
	wfile("soak_tech.tsv", ["player\tciv\tcities\tr14_techs\tresearch\tknown_r14"] + tl)
	wfile("soak_cities.tsv", ["player\tcity\tpop\tterrain\thammers"] + cl)
	sp = [(k, v) for k, v in SV["built"].items() if SV["space"].has_key(k[1])] + [(k, v) for k, v in SV["could"].items() if SV["space"].has_key(k[1])]
	note("SPACE round-14 space-only buildings built or buildable in any city: %d %s" % (len(sp), [(k[0], bn(k[1]), v) for k, v in sp[:6]]))
	note("END turn %d after %d turns, %.0f s of turns: distinct (civ, building) built %d, ever buildable %d; round-14 civic changes %d" % (
		iTurn, iTurn - SV["t0"], time.clock() - SV["w0"], len(SV["built"]), len(SV["could"]), len(SV["civrows"])))


def onStart():
	G = GC.getGame()
	SV["t0"] = G.getGameTurn()
	note("START turn %d; recalc %s; era %s" % (SV["t0"], cfg.get("scn_recalc", "0"), cfg.get("scn_era", "7")))
	try:
		prepare()
		if cfg.get("scn_recalc", "0") == "1":
			t = time.clock()
			G.recalculateModifiers()
			note("RECALC %.2f s" % (time.clock() - t))
		grant(int(cfg.get("scn_era", "7")))
		civicPass(SV["t0"])
		buildPass(SV["t0"])
	except:
		fail("R14A start")
	SV["w0"] = time.clock()


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if SV["t0"] is None or SV["done"]:
		return
	k = iTurn - SV["t0"]
	try:
		civicPass(iTurn)
		if k % int(cfg.get("scn_every", "5")) == 0:
			buildPass(iTurn)
	except:
		fail("R14A turn")
	if k >= int(cfg.get("scn_max", "400")) or time.clock() - SV["w0"] >= float(cfg.get("scn_wall", "2400")):
		SV["done"] = 1
		try:
			buildPass(iTurn)
			endFiles(iTurn)
		except:
			fail("R14A end")
		finish("R14A done")
