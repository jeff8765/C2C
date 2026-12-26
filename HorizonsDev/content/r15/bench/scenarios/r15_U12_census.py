# Scenario for the bench hook (Python 2.4, tabs): round 15 U1 + U2 - load proof and census in a NEW small game
# (r14-bench, 2026-12-06; paper content/r15/BENCH_R15.md). Lines "R15C". Files into the run's out folder:
#   tech_dump.tsv  every technology as the engine holds it;  reach.tsv  info-level reach fixpoint
#   item_dump.tsv  every round-15 item of ref/r15_items.tsv as the engine holds it
# ctl:scn_ref=<folder with r15_items.tsv, r15_techs.tsv>  ctl:scn_mod=<mod folder, forward slashes>
from CvPythonExtensions import *
import os
import sys
GC = CyGlobalContext()


def note(s):
	log("R15C " + s)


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


def logState():
	try:
		import SystemPaths
		d = os.path.join(SystemPaths.userDir, "Logs")
	except:
		note("LOGS cannot be found from here")
		return
	for n in ("Xml_MissingTypes.log", "PythonErr.log"):
		p = os.path.join(d, n)
		if not os.path.isfile(p):
			note("LOG %s: no file" % n)
			continue
		lines = [l for l in open(p).read().replace("\r", "").split("\n") if l.strip()]
		note("LOG %s: %d lines %s" % (n, len(lines), [l[:160] for l in lines[:8]]))


def tname(i):
	if i < 0 or i >= GC.getNumTechInfos():
		return "NONE"
	return GC.getTechInfo(i).getType()


def fileThere(rel):
	if not rel:
		return False
	rel = rel.split(",")[0].replace("\\", "/")
	return os.path.isfile(os.path.join(cfg.get("scn_mod", ""), "Assets", rel))


def modules():
	for m in ("HzVoyages", "HzVoyagesData", "HzVoyagesScreen", "HzCrescendo", "HzHistory", "HzDeepTime"):
		note("MODULE %s imported %s" % (m, sys.modules.has_key(m)))
	try:
		import HzHistory
		tabs = [(t[0], t[1], asc(t[2]), getattr(t[3], "__module__", "?")) for t in HzHistory.EXTRA_TABS]
		note("TABS %d %s; code 3 entries %d" % (len(tabs), tabs, len([t for t in tabs if t[0] == 3])))
	except:
		fail("R15C tabs")
	try:
		import HzCrescendo
		r = HzCrescendo._RULES.get("landfall")
		note("LANDFALL rule %s module %s" % (getattr(r, "__name__", "?"), getattr(r, "__module__", "?")))
	except:
		fail("R15C landfall")
	try:
		import HzVoyages
		note("REPORT %s" % HzVoyages.report())
		note("SHIPS %d %s" % (len(HzVoyages.ships()), [s["key"] for s in HzVoyages.ships()][:12]))
		import HzVoyagesData
		note("CONSTANTS AI_POP_MARGIN %d AI_GOLD_PERCENT %d AI_LAG %d AI_GAP %d AI_MAX_PER_TEAM %d AI_RESERVE %d AI_PERIOD %d" % (
			HzVoyagesData.AI_POP_MARGIN, HzVoyagesData.AI_GOLD_PERCENT, HzVoyagesData.AI_LAG, HzVoyagesData.AI_GAP,
			HzVoyagesData.AI_MAX_PER_TEAM, HzVoyagesData.AI_RESERVE, HzVoyagesData.AI_PERIOD))
	except:
		fail("R15C report")
	i = GC.getInfoTypeForString("EVENTTRIGGER_HZ_LV_PULSE")
	if i >= 0:
		info = GC.getEventTriggerInfo(i)
		note("PULSE trigger %d present (%s); its technologies read offline - getPrereqAndTechs(i) has no bound check" % (i, info.getType()))
	else:
		note("PULSE trigger ABSENT")


def counts():
	nT = GC.getNumTechInfos()
	en = [k for k in xrange(nT) if not GC.getTechInfo(k).isDisable() and GC.getTechInfo(k).getType() != "TECH_DUMMY"]
	cols = {}
	for k in en:
		cols[GC.getTechInfo(k).getGridX()] = 1
	note("COUNTS techs %d enabled %d columns(enabled) %d max x %d; buildings %d; projects %d; triggers %d; events %d" % (
		nT, len(en), len(cols), max(cols.keys()), GC.getNumBuildingInfos(), GC.getNumProjectInfos(), GC.getNumEventTriggerInfos(),
		GC.getNumEventInfos()))


def techs():
	nT = GC.getNumTechInfos()
	lines = ["index\ttype\tx\ty\tera\tdisabled\tor\tand"]
	idx = {}
	for k in xrange(nT):
		info = GC.getTechInfo(k)
		idx[info.getType()] = k
		lines.append("%d\t%s\t%d\t%d\t%d\t%d\t%s\t%s" % (k, info.getType(), info.getGridX(), info.getGridY(), info.getEra(), int(info.isDisable()),
			" ".join([tname(int(j)) for j in info.getPrereqOrTechs()]), " ".join([tname(int(j)) for j in info.getPrereqAndTechs()])))
	wfile("tech_dump.tsv", lines)
	en = {}
	for k in xrange(nT):
		info = GC.getTechInfo(k)
		if not info.isDisable() and info.getType() != "TECH_DUMMY":
			en[k] = ([int(j) for j in info.getPrereqOrTechs()], [int(j) for j in info.getPrereqAndTechs()])
	got = {}
	rnd = 0
	while 1:
		new = []
		for k, (o, a) in en.items():
			if got.has_key(k):
				continue
			if [j for j in a if not got.has_key(j)]:
				continue
			if o and not [j for j in o if got.has_key(j)]:
				continue
			new.append(k)
		if not new:
			break
		rnd += 1
		for k in new:
			got[k] = rnd
	un = [tname(k) for k in en.keys() if not got.has_key(k)]
	note("REACH enabled %d reached %d in %d rounds; unreached %d %s" % (len(en), len(got), rnd, len(un), un[:10]))
	wfile("reach.tsv", ["%s\t%d" % (tname(k), got.get(k, -1)) for k in xrange(nT)])
	bad = 0
	for r in readTsv("r15_techs.tsv"):
		k = idx.get(r["type"], -1)
		if k < 0:
			note("TECH %s ABSENT" % r["type"])
			bad += 1
			continue
		info = GC.getTechInfo(k)
		o = [tname(int(j)) for j in info.getPrereqOrTechs()]
		a = [tname(int(j)) for j in info.getPrereqAndTechs()]
		o.sort()
		a.sort()
		po = r["or"].split()
		pa = r["and"].split()
		po.sort()
		pa.sort()
		ok = info.getGridX() == int(r["x"]) and info.getGridY() == int(r["y"]) and o == po and a == pa and got.has_key(k) and not info.isDisable()
		if not ok:
			bad += 1
		note("TECH %s round %s cell %d,%d plan %s,%s or %s and %s reach %s %s" % (r["type"], r["round"], info.getGridX(), info.getGridY(),
			r["x"], r["y"], o == po, a == pa, got.get(k, -1), ok and "OK" or "FAIL"))
	note("TECHS against plan: %d failed" % bad)


def items():
	lines = ["kind\ttype\tindex\tbutton\tbutton_file\tprereq\tprereq_x\tmovie\tmovie_file\tdesc"]
	nAbs = 0
	nNoBtn = 0
	early = []
	per = {}
	for r in readTsv("r15_items.tsv"):
		ty = r["type"]
		kind = r["kind"]
		i = GC.getInfoTypeForString(ty)
		if i < 0:
			nAbs += 1
			lines.append("%s\t%s\t-1" % (kind, ty))
			continue
		per[kind] = per.get(kind, 0) + 1
		btn = "-"
		pre = -1
		mv = "-"
		desc = "-"
		if kind == "building":
			info = GC.getBuildingInfo(i)
			btn = info.getButton()
			pre = info.getPrereqAndTech()
			try:
				mv = info.getMovie() or "-"
			except:
				mv = "?"
			desc = asc(info.getDescription())
		elif kind == "project":
			info = GC.getProjectInfo(i)
			btn = info.getButton()
			pre = info.getTechPrereq()
			try:
				mv = info.getMovieArtDef() or "-"
			except:
				mv = "?"
			desc = asc(info.getDescription())
		elif kind == "event":
			info = GC.getEventInfo(i)
			btn = info.getButton()
			desc = asc(info.getDescription())[:60]
		elif kind == "trigger":
			btn = "-"			# trigger technologies: offline (no bounded getter in the DLL)
		bf = "-"
		if btn and btn != "-":
			bf = str(fileThere(btn))
			if bf != "True":
				nNoBtn += 1
		elif kind in ("building", "project"):
			nNoBtn += 1
		mf = "-"
		if mv not in ("-", "?"):
			mf = str(fileThere(mv))
		px = -1
		if pre >= 0:
			px = GC.getTechInfo(pre).getGridX()
			if px < 171:
				early.append("%s:%s(%d)" % (ty, tname(pre), px))
		lines.append("%s\t%s\t%d\t%s\t%s\t%s\t%d\t%s\t%s\t%s" % (kind, ty, i, btn, bf, tname(pre), px, mv, mf, desc))
	wfile("item_dump.tsv", lines)
	nMark = len([k for k in xrange(GC.getNumBuildingInfos()) if GC.getBuildingInfo(k).getType().startswith("BUILDING_HZ_LV_") and
		GC.getBuildingInfo(k).getType()[-3:-1] == "_S"])
	note("ITEMS resolved %s; absent %d; buttons missing / not a file %d; markers in the engine %d; before column 171: %d %s" % (
		per, nAbs, nNoBtn, nMark, len(early), early[:10]))


def onStart():
	G = GC.getGame()
	note("START turn %d map %dx%d speed %s" % (G.getGameTurn(), GC.getMap().getGridWidth(), GC.getMap().getGridHeight(),
		GC.getGameSpeedInfo(G.getGameSpeedType()).getType()))
	logState()
	for name, fn in (("modules", modules), ("counts", counts), ("techs", techs), ("items", items)):
		try:
			fn()
		except:
			fail("R15C " + name)
	logState()
	finish("R15C done")
