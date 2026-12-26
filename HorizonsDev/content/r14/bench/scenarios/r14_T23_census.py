# Scenario for the bench hook (Python 2.4, tabs): round 14 T2 + T3 - load proof and content census in a NEW game
# (r14-bench, 2026-12-06; paper content/r14/BENCH_R14.md). The same scenario runs without the stage (baseline: counts,
# tree dump; the round-14 Types are then absent) and with it. Lines "R14C". Files written into the run's out folder:
#   tech_dump.tsv  every technology as the engine holds it (cell, era, disabled, OR, AND, description)
#   bld_dump.tsv   every round-14 building of ref/r14_buildings.tsv as the engine holds it
#   civ_dump.tsv   every civic (option, tech, button, description)
#   reach.tsv      info-level reachability fixpoint (AND all known, OR one known) over the enabled technologies
# ctl:scn_ref=<folder with r14_buildings.tsv, r14_civics.tsv>
from CvPythonExtensions import *
import os
GC = CyGlobalContext()


def note(s):
	log("R14C " + s)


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


def readTsv(name):
	p = os.path.join(cfg.get("scn_ref", ""), name)
	rows = open(p).read().replace("\r", "").split("\n")
	head = rows[0].split("\t")
	out = []
	for r in rows[1:]:
		if r.strip():
			out.append(dict(zip(head, r.split("\t"))))
	return out


def logsDir():
	try:
		import SystemPaths
		return os.path.join(SystemPaths.userDir, "Logs")
	except:
		return None


def logState():
	d = logsDir()
	if d is None:
		note("LOGS cannot be found from here")
		return
	for n in ("Xml_MissingTypes.log", "PythonErr.log"):
		p = os.path.join(d, n)
		if not os.path.isfile(p):
			note("LOG %s: no file" % n)
			continue
		lines = [l for l in open(p).read().replace("\r", "").split("\n") if l.strip()]
		note("LOG %s: %d lines %s" % (n, len(lines), [l[:140] for l in lines[:8]]))


def tname(i):
	if i < 0 or i >= GC.getNumTechInfos():
		return "NONE"
	return GC.getTechInfo(i).getType()


def bname(i):
	if i < 0 or i >= GC.getNumBuildingInfos():
		return "NONE"
	return GC.getBuildingInfo(i).getType()


def counts():
	nT = GC.getNumTechInfos()
	en = [i for i in xrange(nT) if not GC.getTechInfo(i).isDisable() and GC.getTechInfo(i).getType() != "TECH_DUMMY"]
	hz = [i for i in xrange(GC.getNumBuildingInfos()) if GC.getBuildingInfo(i).getType().startswith("BUILDING_HZ_")]
	note("COUNTS techs %d (enabled, not TECH_DUMMY: %d); buildings %d (BUILDING_HZ_ %d); civics %d; civic options %d; units %d; max grid x %d" % (
		nT, len(en), GC.getNumBuildingInfos(), len(hz), GC.getNumCivicInfos(), GC.getNumCivicOptionInfos(), GC.getNumUnitInfos(),
		max([GC.getTechInfo(i).getGridX() for i in xrange(nT)])))
	per = {}
	for c in xrange(GC.getNumCivicInfos()):
		o = GC.getCivicInfo(c).getCivicOptionType()
		per[o] = per.get(o, 0) + 1
	parts = []
	for o in xrange(GC.getNumCivicOptionInfos()):
		parts.append("%s=%d" % (GC.getCivicOptionInfo(o).getType().replace("CIVICOPTION_", ""), per.get(o, 0)))
	note("CIVICS PER CATEGORY (max %d): %s" % (max(per.values()), ", ".join(parts)))


def techDump():
	nT = GC.getNumTechInfos()
	lines = ["index\ttype\tx\ty\tera\tdisabled\tor\tand\tdesc"]
	for i in xrange(nT):
		info = GC.getTechInfo(i)
		lines.append("%d\t%s\t%d\t%d\t%d\t%d\t%s\t%s\t%s" % (i, info.getType(), info.getGridX(), info.getGridY(), info.getEra(), int(info.isDisable()),
			" ".join([tname(int(j)) for j in info.getPrereqOrTechs()]), " ".join([tname(int(j)) for j in info.getPrereqAndTechs()]),
			asc(info.getDescription())))
	wfile("tech_dump.tsv", lines)
	# reachability on the info level
	en = {}
	for i in xrange(nT):
		info = GC.getTechInfo(i)
		if not info.isDisable() and info.getType() != "TECH_DUMMY":
			en[i] = ([int(j) for j in info.getPrereqOrTechs()], [int(j) for j in info.getPrereqAndTechs()])
	got = {}
	rnd = 0
	while 1:
		new = []
		for i, (o, a) in en.items():
			if got.has_key(i):
				continue
			if [j for j in a if not got.has_key(j)]:
				continue
			if o and not [j for j in o if got.has_key(j)]:
				continue
			new.append(i)
		if not new:
			break
		rnd += 1
		for i in new:
			got[i] = rnd
	un = [tname(i) for i in en.keys() if not got.has_key(i)]
	hzn = [i for i in en.keys() if GC.getTechInfo(i).getType().startswith("TECH_HZ_")]
	note("REACH enabled %d, reached %d in %d rounds; unreached %d %s" % (len(en), len(got), rnd, len(un), un[:10]))
	wfile("reach.tsv", ["%s\t%d" % (tname(i), got.get(i, -1)) for i in xrange(nT)])


def bldDump():
	idx = {}
	for i in xrange(GC.getNumBuildingInfos()):
		idx[GC.getBuildingInfo(i).getType()] = i
	tidx = {}
	for i in xrange(GC.getNumTerrainInfos()):
		tidx[GC.getTerrainInfo(i).getType()] = i
	rows = readTsv("r14_buildings.tsv")
	lines = ["type\tindex\tdesc\tbutton\tprereq_tech\tobsoletes_to\treplacements\tgate\tor_terrain\tmovie\tart\tcost\tmax_global\tmax_player\tspecial"]
	nAbs = 0
	for r in rows:
		ty = r["type"]
		i = idx.get(ty, -1)
		if i < 0:
			nAbs += 1
			lines.append("%s\t-1" % ty)
			continue
		info = GC.getBuildingInfo(i)
		gate = []
		if r["gate"] != "-":
			g = info.getPrereqNumOfBuildings()
			for part in r["gate"].split(" "):
				bt = part.split("=")[0]
				v = "ABSENT"
				if idx.has_key(bt):
					v = g.getValue(idx[bt])
				gate.append("%s=%s" % (bt, v))
			try:
				gate.append("n=%d" % len([x for x in g]))
			except:
				gate.append("n=?")
		ter = []
		for tt, ti in tidx.items():
			if info.isPrereqOrTerrain(ti):
				ter.append(tt)
		ter.sort()
		rep = []
		try:
			for k in xrange(info.getNumReplacementBuilding()):
				rep.append(bname(info.getReplacementBuilding(k)))
		except:
			rep.append("?")
		mv = "?"
		try:
			mv = info.getMovie()
		except:
			pass
		sp = "-"
		try:
			s = info.getSpecialBuildingType()
			sp = s >= 0 and GC.getSpecialBuildingInfo(s).getType() or "-"
		except:
			pass
		lines.append("%s\t%d\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%d\t%d\t%d\t%s" % (ty, i, asc(info.getDescription()), info.getButton(),
			tname(info.getPrereqAndTech()), bname(info.getObsoletesToBuilding()), " ".join(rep) or "-", " ".join(gate) or "-", " ".join(ter) or "-",
			asc(mv) or "-", info.getArtDefineTag() or "-", info.getProductionCost(), info.getMaxGlobalInstances(), info.getMaxPlayerInstances(), sp))
	wfile("bld_dump.tsv", lines)
	note("BUILDINGS round 14: %d listed, %d absent in the engine" % (len(rows), nAbs))


def civDump():
	lines = ["type\toption\ttech\tbutton\tdesc"]
	for c in xrange(GC.getNumCivicInfos()):
		info = GC.getCivicInfo(c)
		tp = -1
		try:
			tp = info.getTechPrereq()
		except:
			pass
		lines.append("%s\t%s\t%s\t%s\t%s" % (info.getType(), GC.getCivicOptionInfo(info.getCivicOptionType()).getType(), tname(tp), info.getButton(),
			asc(info.getDescription())))
	wfile("civ_dump.tsv", lines)
	have = {}
	for c in xrange(GC.getNumCivicInfos()):
		have[GC.getCivicInfo(c).getType()] = 1
	rows = readTsv("r14_civics.tsv")
	ab = [r["type"] for r in rows if not have.has_key(r["type"])]
	note("CIVICS round 14: %d listed, %d absent %s" % (len(rows), len(ab), ab[:5]))


def onStart():
	G = GC.getGame()
	note("START turn %d map %dx%d" % (G.getGameTurn(), GC.getMap().getGridWidth(), GC.getMap().getGridHeight()))
	logState()
	for name, fn in (("counts", counts), ("techDump", techDump), ("bldDump", bldDump), ("civDump", civDump)):
		try:
			fn()
		except:
			fail("R14C " + name)
	logState()
	finish("R14C done")
