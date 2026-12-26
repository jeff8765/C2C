# Scenario for the bench hook (Python 2.4): round 9 "Firmament" on the TEST STAGE - Stage 1.1 of
# content\r9\BENCH_BRIEF_R9.md: it loads, and the engine holds what the files say.  Results: bench\FIRMAMENT_TESTS.md.
# Every check is one line "R9 OK <test> ..." / "R9 FAIL <test> ..."; "R9 <test> ..." is information.
#   LOAD   Xml_MissingTypes.log not written at this start, PythonErr.log empty (again at the end)
#   KIND   every kind: the engine's count = the validator's total of the installed XML (scn_ref\kinds_expected.tsv,
#          from r8tools\r8_counts.py run with the stage in place)
#   C1     per kind: Types with _HZ_ in the engine = the Types the installed Horizons files define (r9_lists.tsv C rows)
#   TYPES  every Type of a round-9 batch resolves (buildings, resources, improvements, builds, trigger, events, pages);
#          buildings by class (ordinary / National / World Wonder) = the files
#   TEXT   every round-9 building, resource, improvement, page: name / pedia / strategy are texts, not TXT_KEY
#   ART    buttons, models, splash movies of every round-9 item resolve to a file on disk
#   RES    BR's 14: map bonuses (placement order, GC.getMapBonus), reveal / trade tech = XML; BI's 4: no map placement
#   IMP    BR's 11 improvements: valid and trading exactly for their resources (BonusTypeStructs), yields = XML; builds
#   WRK    the three space workers list every build any definition gives them (BR's 11, round 3's four, WI's, P2K's)
#   BA     the survey trigger and its two events; HzFirmament imports, its 14 LODES resolve; the 4 hzFirmament*
#          wrappers in CvRandomEventInterface
#   BK     the 25 concept pages exist with texts
# ctl keys: scn_lists (r9_lists.tsv), scn_ref (folder with kinds_expected.tsv), scn_turns (2: turns before the end)
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "firmament_lib.py"), globals())
FC = {"turns": cfgInt("scn_turns", 2), "t0": None, "done": 0}
MOD = os.path.dirname(os.path.dirname(os.path.dirname(_D)))
BTS_ASSETS = os.path.join(os.path.dirname(os.path.dirname(MOD)), "Assets")
WORKER_MUST = ("BUILD_HZ_HABITAT_OUTPOST", "BUILD_HZ_HABITAT_CLUSTER", "BUILD_HZ_HABITAT_ARCHIPELAGO", "BUILD_HZ_MIRROR_SWARM")


def short(s):
	for pre in ("BUILDING_HZ_", "BONUS_HZ_", "IMPROVEMENT_HZ_", "BUILD_HZ_"):
		if s.startswith(pre):
			return s[len(pre):]
	return s


def readLists():
	path = cfg.get("scn_lists", os.path.join(_D, "r9_lists.tsv"))
	out = []
	for line in open(path, "r").readlines():
		parts = line.rstrip("\r\n").split("\t")
		if len(parts) < 3:
			continue
		d = {}
		if len(parts) > 3:
			for kv in parts[3].split(";"):
				if kv.find("=") > 0:
					k, v = kv.split("=", 1)
					d[k] = v
		out.append((parts[0], parts[1], parts[2], d))
	FC["rows"] = out
	return out


def rows(kind):
	return [r for r in FC["rows"] if r[0] == kind]


def lst(d, k):
	return [x for x in d.get(k, "").split(",") if x]


def readTsv(name):
	p = os.path.join(cfg.get("scn_ref", ""), name)
	rs = open(p).read().replace("\r", "").split("\n")
	head = rs[0].split("\t")
	return [dict(zip(head, r.split("\t"))) for r in rs[1:] if r.strip()]


def artFile(path):
	"""True if an art path (Art/...) exists as a loose file in the mod's Assets or in the game's own Assets"""
	if not path:
		return False
	p = path.split(",")[0].replace("/", os.sep)
	for base in (os.path.join(MOD, "Assets"), BTS_ASSETS):
		if os.path.isfile(os.path.join(base, p)):
			return True
	return False


# --------------------------------------------------------------------------------------------------------- load
def logsAtStart():
	lines, fresh = missingTypes()
	if lines is None:
		note("LOAD", "Xml_MissingTypes.log cannot be read here")
	elif not lines:
		ok("LOAD", "Xml_MissingTypes.log: no file / empty - no type was missing at load")
	elif not fresh:
		ok("LOAD", "Xml_MissingTypes.log is older than this run (a left-over of an earlier run, %d lines): no type was missing at load" % len(lines))
	else:
		bad("LOAD", "Xml_MissingTypes.log was written during this game start: %d lines %s" % (len(lines), [l[:140] for l in lines[:8]]))
	pyErrCheck("LOAD")


def kinds():
	try:
		exp = readTsv("kinds_expected.tsv")
	except:
		bad("KIND", "kinds_expected.tsv cannot be read from %s" % cfg.get("scn_ref", "-"))
		return
	nOk = 0
	got = []
	for r in exp:
		kind = r["kind"]
		fn = getattr(GC, "getNum%ss" % kind, None)
		if fn is None:
			note("KIND", "%s: no GC.getNum%ss - not compared (validator total %s)" % (kind, kind, r["live_total"]))
			continue
		try:
			want = int(r["live_total"])
		except:
			note("KIND", "%s: validator total %r - not compared" % (kind, r["live_total"]))
			continue
		n = fn()
		got.append("%s %d" % (kind, n))
		if n == want:
			nOk += 1
		else:
			bad("KIND", "%s: the engine holds %d, the installed XML defines %d distinct Types" % (kind, n, want))
	check("KIND", nOk == len(got), "%d of %d kinds: the engine's count = the validator's total of the installed XML: %s" % (nOk, len(got), ", ".join(got)))


KINDS = (("BuildingInfos", "getNumBuildingInfos", "getBuildingInfo"), ("UnitInfos", "getNumUnitInfos", "getUnitInfo"),
	("BonusInfos", "getNumBonusInfos", "getBonusInfo"), ("EventTriggerInfos", "getNumEventTriggerInfos", "getEventTriggerInfo"),
	("EventInfos", "getNumEventInfos", "getEventInfo"), ("CivicInfos", "getNumCivicInfos", "getCivicInfo"),
	("CivicOptionInfos", "getNumCivicOptionInfos", "getCivicOptionInfo"), ("TechInfos", "getNumTechInfos", "getTechInfo"),
	("FeatureInfos", "getNumFeatureInfos", "getFeatureInfo"), ("ImprovementInfos", "getNumImprovementInfos", "getImprovementInfo"),
	("LeaderHeadInfos", "getNumLeaderHeadInfos", "getLeaderHeadInfo"), ("CivilizationInfos", "getNumCivilizationInfos", "getCivilizationInfo"),
	("ProjectInfo", "getNumProjectInfos", "getProjectInfo"), ("PromotionInfos", "getNumPromotionInfos", "getPromotionInfo"))


def c1():
	want = {}
	for r in rows("C"):
		try:
			want[r[1]] = int(r[3].get("n", "-1"))
		except:
			pass
	parts = []
	wrong = []
	for kind, fn, fi in KINDS:
		if not want.has_key(kind):
			continue
		n = getattr(GC, fn)()
		get = getattr(GC, fi)
		nh = 0
		for k in xrange(n):
			if get(k).getType().find("_HZ_") >= 0:
				nh += 1
		parts.append("%s %d of %d" % (kind.replace("Infos", "").replace("Info", ""), nh, n))
		if want[kind] != nh:
			wrong.append("%s: the files define %d, the engine holds %d" % (kind, want[kind], nh))
	check("C1", not wrong, "Types of the pack in the engine = Types the installed Horizons files define, per kind (pack / all): %s %s" % (", ".join(parts), wrong))


def types():
	miss = []
	n = 0
	for kind in ("B", "R9R", "R9I", "R9D"):
		for r in rows(kind):
			n += 1
			if T(r[1]) < 0:
				miss.append(r[1])
	for r in rows("R9T"):
		if r[3].get("kind") == "HintInfo":
			continue
		n += 1
		if T(r[1]) < 0:
			miss.append(r[1])
	check("TYPES", not miss, "every Type of a round-9 batch is in the engine: %d of %d %s" % (n - len(miss), n, miss[:10]))
	# buildings by class and batch
	byB = {}
	wrongCls = []
	for r in rows("B"):
		i = T(r[1])
		if i < 0:
			continue
		info = GC.getBuildingInfo(i)
		cls = "ordinary"
		if info.getMaxGlobalInstances() > 0:
			cls = "World Wonder"
		elif info.getMaxPlayerInstances() > 0:
			cls = "National Wonder"
		xcls = "ordinary"
		if r[3].get("ww") == "1":
			xcls = "World Wonder"
		elif r[3].get("nw") == "1":
			xcls = "National Wonder"
		if cls != xcls:
			wrongCls.append("%s: engine %s, XML %s" % (r[1], cls, xcls))
		byB.setdefault(r[2], {}).setdefault(cls, 0)
		byB[r[2]][cls] += 1
	tot = {"ordinary": 0, "National Wonder": 0, "World Wonder": 0}
	for b in byB.values():
		for k, v in b.items():
			tot[k] += v
	check("TYPES", not wrongCls and sum(tot.values()) == len(rows("B")), "%d round-9 buildings in the engine: %d ordinary, %d National Wonders, %d World "
		"Wonders - each in the class its XML gives (per batch: %s) %s" % (sum(tot.values()), tot["ordinary"], tot["National Wonder"], tot["World Wonder"],
		", ".join(["%s %s" % (b, "/".join([str(byB[b].get(k, 0)) for k in ("ordinary", "National Wonder", "World Wonder")])) for b in sorted(byB.keys())]),
		wrongCls[:6]))
	# engine numbers the sweep does not read: cost, technology, categories
	wrong = []
	for r in rows("B"):
		i = T(r[1])
		if i < 0:
			continue
		info = GC.getBuildingInfo(i)
		d = r[3]
		if d.get("tech") and info.getPrereqAndTech() != T(d["tech"]):
			wrong.append("%s tech %s" % (r[1], tshort(info.getPrereqAndTech())))
		if int(d.get("cost", "0")) != info.getProductionCost():
			wrong.append("%s cost %d (XML %s)" % (r[1], info.getProductionCost(), d.get("cost")))
	check("TYPES", not wrong, "every round-9 building has the technology and iCost of its XML in the engine %s" % wrong[:8])


def texts():
	bad_ = []
	n = 0
	for r in rows("B"):
		i = T(r[1])
		if i < 0:
			continue
		info = GC.getBuildingInfo(i)
		n += 1
		for what, fn in (("name", info.getDescription), ("pedia", info.getCivilopedia), ("strategy", info.getStrategy)):
			if not isText(fn()):
				bad_.append("%s %s" % (r[1], what))
	for r in rows("R9R"):
		i = T(r[1])
		if i >= 0:
			n += 1
			info = GC.getBonusInfo(i)
			for what, fn in (("name", info.getDescription), ("pedia", info.getCivilopedia)):
				if not isText(fn()):
					bad_.append("%s %s" % (r[1], what))
	for r in rows("R9I"):
		i = T(r[1])
		if i >= 0:
			n += 1
			info = GC.getImprovementInfo(i)
			for what, fn in (("name", info.getDescription), ("pedia", info.getCivilopedia)):
				if not isText(fn()):
					bad_.append("%s %s" % (r[1], what))
	for r in rows("R9D"):
		i = T(r[1])
		if i >= 0:
			n += 1
			if not isText(GC.getBuildInfo(i).getDescription()):
				bad_.append("%s name" % r[1])
	nc = 0
	for r in rows("R9T"):
		if r[3].get("kind") == "NewConceptInfo":
			i = T(r[1])
			if i >= 0:
				nc += 1
				n += 1
				info = GC.getNewConceptInfo(i)
				for what, fn in (("name", info.getDescription), ("pedia", info.getCivilopedia)):
					if not isText(fn()):
						bad_.append("%s %s" % (r[1], what))
	check("TEXT", not bad_, "%d round-9 items (374 buildings, resources, improvements, builds, %d concept pages): every name / pedia / strategy is a "
		"text, no raw TXT_KEY %s" % (n, nc, bad_[:8]))
	check("BK", nc == 25, "%d concept pages of batch BK in the engine (25 staged); concept infos in all %d" % (nc, GC.getNumNewConceptInfos()))


def art():
	AFM = CyArtFileMgr()
	miss = []
	n = 0
	for r in rows("B"):
		i = T(r[1])
		if i < 0:
			continue
		info = GC.getBuildingInfo(i)
		n += 1
		if not artFile(info.getButton()):
			miss.append("%s button %s" % (r[1], info.getButton()))
		mv = info.getMovie()
		if r[3].get("ww") == "1" or r[3].get("nw") == "1":
			if mv and not artFile(mv):
				miss.append("%s movie %s" % (r[1], mv))
			if r[3].get("ww") == "1" and not mv:
				miss.append("%s (World Wonder) has no movie" % r[1])
	for r in rows("R9R"):
		i = T(r[1])
		if i < 0:
			continue
		n += 1
		info = GC.getBonusInfo(i)
		if not artFile(info.getButton()):
			miss.append("%s button %s" % (r[1], info.getButton()))
		a = AFM.getBonusArtInfo(info.getArtDefineTag())
		if a is None:
			miss.append("%s art define %s" % (r[1], info.getArtDefineTag()))
		# the model (NIF) of a resource has no Python getter (CvArtInfoBonus.getPath is not the NIF): checked offline
	for r in rows("R9I"):
		i = T(r[1])
		if i < 0:
			continue
		n += 1
		info = GC.getImprovementInfo(i)
		a = AFM.getImprovementArtInfo(info.getArtDefineTag())
		if a is None:
			miss.append("%s art define %s" % (r[1], info.getArtDefineTag()))
		else:
			# the model (NIF): offline, as for the resources
			if not artFile(info.getButton()):
				miss.append("%s button %s" % (r[1], info.getButton()))
	check("ART", not miss, "%d round-9 items: every button and wonder movie resolves to a file on disk (models: offline) %s" % (n, miss[:10]))


def resources():
	maps = {}
	for k in xrange(GC.getNumMapBonuses()):
		maps[GC.getMapBonus(k)] = 1
	wrong = []
	chars = []
	for r in rows("R9R"):
		i = T(r[1])
		if i < 0:
			continue
		info = GC.getBonusInfo(i)
		d = r[3]
		order = int(d.get("order", "-1") or -1)
		if info.getPlacementOrder() != order:
			wrong.append("%s placement order %d (XML %d)" % (r[1], info.getPlacementOrder(), order))
		if (order > -1) != maps.has_key(i):
			wrong.append("%s map bonus %s (order %d)" % (r[1], maps.has_key(i), order))
		if d.get("reveal") and info.getTechReveal() != T(d["reveal"]):
			wrong.append("%s reveal %s" % (r[1], tshort(info.getTechReveal())))
		if d.get("trade") and info.getTechCityTrade() != T(d["trade"]):
			wrong.append("%s trade %s" % (r[1], tshort(info.getTechCityTrade())))
		for t in lst(d, "terr"):
			if not info.isTerrain(T(t)):
				wrong.append("%s not on %s" % (r[1], t))
		yc = [int(x) for x in lst(d, "yc")]
		for k in xrange(len(yc)):
			if info.getYieldChange(k) != yc[k]:
				wrong.append("%s yield %d = %d (XML %d)" % (r[1], k, info.getYieldChange(k), yc[k]))
		chars.append("%s %d" % (short(r[1]), info.getChar()))
	nBR = len([r for r in rows("R9R") if r[2] == "BR"])
	nBI = len([r for r in rows("R9R") if r[2] == "BI"])
	nMap = len([r for r in rows("R9R") if T(r[1]) >= 0 and maps.has_key(T(r[1]))])
	check("RES", not wrong and nBR == 14 and nBI == 4 and nMap == 14, "%d BR + %d BI resources; %d of them map bonuses (BR's 14; BI's goods none); placement "
		"order, reveal / trade technology, terrains and yields = XML %s" % (nBR, nBI, nMap, wrong[:8]))
	note("RES", "font characters (getChar) of the round-9 resources: %s" % ", ".join(chars))


def improvements():
	wrong = []
	for r in rows("R9I"):
		i = T(r[1])
		if i < 0:
			continue
		info = GC.getImprovementInfo(i)
		named = {}
		for st in lst(r[3], "structs"):
			b, mv, tr, y = st.split(":")
			bi = T(b)
			named[bi] = 1
			if bi < 0:
				wrong.append("%s: %s unknown" % (r[1], b))
				continue
			if info.isImprovementBonusMakesValid(bi) != (mv == "1"):
				wrong.append("%s makes valid %s: %s" % (r[1], b, info.isImprovementBonusMakesValid(bi)))
			if info.isImprovementBonusTrade(bi) != (tr == "1"):
				wrong.append("%s trades %s: %s" % (r[1], b, info.isImprovementBonusTrade(bi)))
			ys = [int(v) for v in y.split("/")]
			for k in xrange(3):
				if info.getImprovementBonusYield(bi, k) != ys[k]:
					wrong.append("%s yield %d on %s: %d (XML %d)" % (r[1], k, b, info.getImprovementBonusYield(bi, k), ys[k]))
		extra = [GC.getBonusInfo(b).getType() for b in xrange(GC.getNumBonusInfos()) if not named.has_key(b) and (info.isImprovementBonusMakesValid(b) or info.isImprovementBonusTrade(b))]
		if extra:
			wrong.append("%s also valid / trading for %s" % (r[1], extra[:4]))
		tv = [GC.getTerrainInfo(t).getType() for t in xrange(GC.getNumTerrainInfos()) if info.getTerrainMakesValid(t)]
		if tv:
			wrong.append("%s made valid by terrain %s" % (r[1], tv[:4]))
	n = len(rows("R9I"))
	check("IMP", n == 11 and not wrong, "%d BR improvements: valid and trading only for their own resources, yields = XML, no terrain makes them valid %s" % (n, wrong[:8]))
	wrong = []
	for r in rows("R9D"):
		i = T(r[1])
		if i < 0:
			continue
		info = GC.getBuildInfo(i)
		if info.getImprovement() != T(r[3].get("imp", "")):
			wrong.append("%s improvement %d" % (r[1], info.getImprovement()))
		if info.getTime() != int(r[3].get("time", "0")):
			wrong.append("%s time %d (XML %s)" % (r[1], info.getTime(), r[3].get("time")))
	check("IMP", len(rows("R9D")) == 11 and not wrong, "%d BR builds: improvement and time = XML %s" % (len(rows("R9D")), wrong[:8]))


def workers():
	br = [r[1] for r in rows("R9D")]
	for r in rows("R9W"):
		u = T(r[1])
		if u < 0:
			bad("WRK", "%s not in the game" % r[1])
			continue
		info = GC.getUnitInfo(u)
		want = lst(r[3], "builds")
		lacking = [b for b in want if T(b) < 0 or not info.hasBuild(BuildTypes(T(b)))]
		lackBR = [b for b in br if T(b) < 0 or not info.hasBuild(BuildTypes(T(b)))]
		lackOT = [b for b in WORKER_MUST if T(b) < 0 or not info.hasBuild(BuildTypes(T(b)))]
		check("WRK", not lacking and not lackBR and not lackOT, "%s lists %d builds (every definition together: %d; files %s): BR's %d all there %s, round 3's "
			"four all there %s, none of the union missing %s" % (r[1], info.getNumBuilds(), len(want), r[3].get("files", ""), len(br), lackBR or "", lackOT or "",
			lacking[:6]))


def ba():
	trig = T("EVENTTRIGGER_HZ_LODES_SURVEY")
	ev = [T("EVENT_HZ_LODES_SURVEY_1"), T("EVENT_HZ_LODES_SURVEY_2")]
	check("BA", trig >= 0 and min(ev) >= 0, "the survey trigger %d and its two events %s are in the engine" % (trig, ev))
	try:
		import HzFirmament
		lodes = [T(t) for t in HzFirmament.LODES]
		br = [r[1] for r in rows("R9R") if r[2] == "BR"]
		check("BA", len(lodes) == 14 and min(lodes) >= 0 and [t for t in HzFirmament.LODES] == br, "HzFirmament imports; its LODES = BR's 14 resources in "
			"file order %s" % ([t for t in HzFirmament.LODES if t not in br] or ""))
	except:
		fail("import HzFirmament")
		bad("BA", "HzFirmament cannot be imported or read (traceback above)")
	try:
		import CvRandomEventInterface
		fns = [n for n in dir(CvRandomEventInterface) if n.startswith("hzFirmament")]
		check("BA", len(fns) == 4, "CvRandomEventInterface holds %d hzFirmament* wrappers: %s" % (len(fns), fns))
	except:
		fail("CvRandomEventInterface")
		bad("BA", "CvRandomEventInterface cannot be read")


def onStart():
	FC["t0"] = GC.getGame().getGameTurn()
	n = len(readLists())
	log("R9 CHECK start: game turn %d, map %s (%s), %d list rows" % (FC["t0"], GC.getMap().getMapScriptName(),
		GC.getWorldInfo(GC.getMap().getWorldSize()).getType(), n))
	run("LOAD", logsAtStart)
	run("KIND", kinds)
	run("C1", c1)
	run("TYPES", types)
	run("TEXT", texts)
	run("ART", art)
	run("RES", resources)
	run("IMP", improvements)
	run("WRK", workers)
	run("BA", ba)


def onTurn(iTurn):
	if FC["done"] or FC["t0"] is None:
		return
	if iTurn - FC["t0"] >= FC["turns"]:
		FC["done"] = 1
		run("LOAD", pyErrCheck, "LOAD")
		lines, fresh = missingTypes()
		check("LOAD", not (lines and fresh), "Xml_MissingTypes.log after %d turns: %s" % (FC["turns"], (lines and fresh) and lines[:6] or "not written in this run"))
		summary()
		finish("firmament_check done")
