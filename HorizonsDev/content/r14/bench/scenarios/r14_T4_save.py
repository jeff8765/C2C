# Scenario for the bench hook (Python 2.4, tabs): round 14 T4 - the player's save copy (turn 1887) with / without the
# round-14 test stage (r14-bench, 2026-12-06; paper content/r14/BENCH_R14.md). Every seat on AI autoplay (player 0 re-set
# at its turn start), ctl:scn_max turns (10), then the run ends. Lines "R14S".
#   at load: state file state_load.tsv (player 0: cities + their buildings, civics, current research + progress, research
#            queue, tech count, gold; every player: techs / cities / civics), the 97 re-linked technologies (has / can
#            research now), every technology player 0 can research now
#   ctl:scn_recalc=1  then GC.getGame().recalculateModifiers() (what the "recalculate modifiers?" answer Yes / Ctrl+Shift+R
#            runs; Python binding of rebuilt14+) and the same state again -> state_recalc.tsv
#   at the end: state_end.tsv; round-14 buildings anywhere in the world (count)
# ctl:scn_ref=<folder with r14_buildings.tsv, relinked.tsv>
from CvPythonExtensions import *
import os
import time
GC = CyGlobalContext()
SV = {"t0": None, "done": 0}


def note(s):
	log("R14S " + s)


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


def refLines(name):
	p = os.path.join(cfg.get("scn_ref", ""), name)
	rows = open(p).read().replace("\r", "").split("\n")
	return [r.split("\t") for r in rows[1:] if r.strip()]


def tname(i):
	if i < 0 or i >= GC.getNumTechInfos():
		return "NONE"
	return GC.getTechInfo(i).getType()


def state(tag):
	t0 = time.clock()
	lines = []
	nT = GC.getNumTechInfos()
	nB = GC.getNumBuildingInfos()
	P = GC.getPlayer(0)
	TM = GC.getTeam(P.getTeam())
	cur = P.getCurrentResearch()
	lines.append("P0\tturn\t%d" % GC.getGame().getGameTurn())
	lines.append("P0\tcurrent_research\t%s\tprogress %d\tqueue length %d" % (tname(cur), cur >= 0 and TM.getResearchProgress(cur) or 0,
		P.getLengthResearchQueue()))
	q = []
	for i in xrange(nT):
		if P.isResearchingTech(i):
			q.append((P.getQueuePosition(i), tname(i)))
	q.sort()
	lines.append("P0\tqueue\t%s" % " ".join(["%d:%s" % x for x in q]))
	known = [i for i in xrange(nT) if TM.isHasTech(i)]
	lines.append("P0\ttechs\t%d" % len(known))
	prog = [(tname(i), TM.getResearchProgress(i)) for i in xrange(nT) if not TM.isHasTech(i) and TM.getResearchProgress(i) > 0]
	lines.append("P0\tprogress_unknown\t%s" % prog)
	lines.append("P0\tgold\t%d" % P.getGold())
	lines.append("P0\tcivics\t%s" % " ".join([GC.getCivicInfo(P.getCivics(o)).getType() for o in xrange(GC.getNumCivicOptionInfos()) if P.getCivics(o) >= 0]))
	can = [tname(i) for i in xrange(nT) if not TM.isHasTech(i) and P.canResearch(i, True, False)]
	lines.append("P0\tcan_research\t%d\t%s" % (len(can), " ".join(can)))
	nbt = 0
	c, it = P.firstCity(False)
	while c:
		bl = [GC.getBuildingInfo(b).getType() for b in xrange(nB) if c.hasBuilding(b)]
		nbt += len(bl)
		lines.append("CITY\t%s\tpop %d\t%d buildings\t%s" % (asc(c.getName()), c.getPopulation(), len(bl), " ".join(bl)))
		c, it = P.nextCity(it, False)
	lines.append("P0\tbuildings_total\t%d" % nbt)
	for p in xrange(GC.getMAX_PC_PLAYERS()):
		pl = GC.getPlayer(p)
		if not pl.isAlive():
			continue
		tm = GC.getTeam(pl.getTeam())
		lines.append("PLAYER\t%d\tcities %d\ttechs %d\tresearch %s\tcivics %s" % (p, pl.getNumCities(), len([i for i in xrange(nT) if tm.isHasTech(i)]),
			tname(pl.getCurrentResearch()), " ".join([str(pl.getCivics(o)) for o in xrange(GC.getNumCivicOptionInfos())])))
	# the re-linked technologies
	rl = []
	for r in refLines("relinked.tsv"):
		i = -1
		for j in xrange(nT):
			if GC.getTechInfo(j).getType() == r[0]:
				i = j
				break
		if i < 0:
			rl.append("%s ABSENT" % r[0])
			continue
		if TM.isHasTech(i) or P.canResearch(i, True, False) or P.isResearchingTech(i) or TM.getResearchProgress(i) > 0:
			rl.append("%s has %d can %d queued %d progress %d" % (r[0], TM.isHasTech(i), P.canResearch(i, True, False), P.isResearchingTech(i),
				TM.getResearchProgress(i)))
	lines.append("RELINKED\t%d listed\tnot plain unknown: %d\t%s" % (len(refLines("relinked.tsv")), len(rl), " | ".join(rl)))
	# round-14 buildings anywhere
	ids = {}
	for b in xrange(nB):
		ids[GC.getBuildingInfo(b).getType()] = b
	r14 = [ids[r[0]] for r in refLines("r14_buildings.tsv") if ids.has_key(r[0])]
	n14 = 0
	for p in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(p)
		if not pl.isAlive():
			continue
		c, it = pl.firstCity(False)
		while c:
			for b in r14:
				if c.hasBuilding(b):
					n14 += 1
			c, it = pl.nextCity(it, False)
	lines.append("R14\tround-14 buildings in the engine %d; in any city %d" % (len(r14), n14))
	wfile("state_%s.tsv" % tag, lines)
	note("STATE %s turn %d: P0 research %s (progress %d, queue %d: %s), techs %d, cities %d, buildings %d, can research %d; relinked not plain unknown %d; r14 in cities %d (%.1f s)" % (
		tag, GC.getGame().getGameTurn(), tname(cur), cur >= 0 and TM.getResearchProgress(cur) or 0, P.getLengthResearchQueue(), q[:4], len(known), P.getNumCities(),
		nbt, len(can), len(rl), n14, time.clock() - t0))


def onStart():
	G = GC.getGame()
	SV["t0"] = G.getGameTurn()
	note("START turn %d; recalc %s" % (SV["t0"], cfg.get("scn_recalc", "0")))
	try:
		state("load")
	except:
		fail("R14S state load")
	if cfg.get("scn_recalc", "0") == "1":
		try:
			t = time.clock()
			G.recalculateModifiers()
			note("RECALC recalculateModifiers() done in %.2f s" % (time.clock() - t))
			state("recalc")
		except:
			fail("R14S recalc")


def onPlayerBegin(iPlayer, iTurn):
	if iPlayer == 0:
		GC.getGame().setAIAutoPlay(0, 50)


def onTurn(iTurn):
	if SV["t0"] is None or SV["done"]:
		return
	k = iTurn - SV["t0"]
	if k >= int(cfg.get("scn_max", "10")):
		SV["done"] = 1
		try:
			state("end")
		except:
			fail("R14S state end")
		finish("R14S done")
