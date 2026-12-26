# round-9 copy of catalog\dump_r8.py (r9-bench, 2026-11-16): the same kinds plus "concept" (concept pages: their pedia text)
# and "build" (the worker builds); written to cfg scn_more.  Run on the round-9 TEST STAGE: bench\FIRMAMENT_TESTS.md.
# Scenario for the bench hook (Python 2.4, runs IN the game): the catalogue's help dump for round 8 (2026-11-15).
# Run it together with the hook's own dump, which writes the kinds building, unit, project, bonus, leader, civ, feature:
#
#   python bench.py run dump8 turns=2 timeout=900 autorun=1 quickstart=1 WorldSize=WORLDSIZE_DUEL
#          "ctl:dump=<HZ>\catalog\help_dump.tsv" "ctl:scenario=<HZ>\catalog\dump_r8.py"
#
# onStart writes the kinds the hook does not know, for every Type with "_HZ_" (all rounds), into
# cfg scn_more (default: help_dump_more.tsv next to this file), one row per item as the hook writes them:
#   kind TAB Type TAB name TAB text   (newlines as \n)
# kinds: tech (getTechHelp, as round 7's tech_help.tsv), civic (parseCivicInfo, as round 7's civic_help.tsv), promotion,
# unitcombat, religion, corporation, specialist, improvement, route, heritage; plus "symbol" rows for the corporations'
# font characters (the hook's legend has religions and properties, not corporations).
# Log lines "CATALOG DUMP <kind>: n items, k with a raw TXT_KEY" and "CATALOG DUMP done ..." in bench.log.
import os
import time
from CvPythonExtensions import CyGlobalContext, CyGameTextMgr

_GC = CyGlobalContext()
_TM = CyGameTextMgr()


def _kinds():
	GC = _GC
	TM = _TM
	return [
		("tech", GC.getNumTechInfos, GC.getTechInfo, lambda i: TM.getTechHelp(i, True, False, False, False, -1)),
		("civic", GC.getNumCivicInfos, GC.getCivicInfo, lambda i: TM.parseCivicInfo(i, False, True, True)),
		("promotion", GC.getNumPromotionInfos, GC.getPromotionInfo, lambda i: TM.getPromotionHelp(i, True)),
		("unitcombat", GC.getNumUnitCombatInfos, GC.getUnitCombatInfo, lambda i: TM.getUnitCombatHelp(i, True)),
		("religion", GC.getNumReligionInfos, GC.getReligionInfo, lambda i: TM.parseReligionInfo(i, True)),
		("corporation", GC.getNumCorporationInfos, GC.getCorporationInfo, lambda i: TM.parseCorporationInfo(i, True)),
		("specialist", GC.getNumSpecialistInfos, GC.getSpecialistInfo, lambda i: TM.getSpecialistHelp(i, True)),
		("improvement", GC.getNumImprovementInfos, GC.getImprovementInfo, lambda i: TM.getImprovementHelp(i, True)),
		("route", GC.getNumRouteInfos, GC.getRouteInfo, lambda i: TM.getRouteHelp(i, True)),
		("heritage", GC.getNumHeritageInfos, GC.getHeritageInfo, lambda i: TM.getHeritageHelp(i, None, True, False, False)),
		("concept", GC.getNumNewConceptInfos, GC.getNewConceptInfo, lambda i: GC.getNewConceptInfo(i).getCivilopedia()),
		("build", GC.getNumBuildInfos, GC.getBuildInfo, lambda i: GC.getBuildInfo(i).getHelp()),
	]


def onStart():
	path = cfg.get("scn_more")
	if not path:
		path = os.path.join(os.path.dirname(cfg["scenario"]), "help_dump_more.tsv")
	t0 = time.clock()
	f = open(path, "w")
	nErr = 0
	total = 0
	for kind, num, get, helpFn in _kinds():
		n = 0
		raw = 0
		try:
			count = num()
		except:
			fail("CATALOG DUMP count of %s" % kind)
			continue
		for i in xrange(count):
			try:
				info = get(i)
				ty = info.getType()
			except:
				nErr += 1
				if nErr <= 10:
					fail("CATALOG DUMP %s %d" % (kind, i))
				continue
			if ty.find("_HZ_") < 0:
				continue
			try:
				txt = helpFn(i)
				if txt.find(u"TXT_KEY") >= 0:
					raw += 1
				line = u"%s\t%s\t%s\t%s" % (kind, ty, info.getDescription(), txt.replace(u"\r", u"").replace(u"\n", u"\\n"))
				f.write(line.encode("utf-8") + "\n")
				n += 1
			except:
				nErr += 1
				if nErr <= 10:
					fail("CATALOG DUMP %s %s" % (kind, ty))
		total += n
		log("CATALOG DUMP %s: %d items, %d with a raw TXT_KEY" % (kind, n, raw))
	nSym = 0
	try:
		for i in xrange(_GC.getNumCorporationInfos()):
			info = _GC.getCorporationInfo(i)
			c = info.getChar()
			if c > 0:
				f.write("symbol\t%d\t%s\n" % (c, info.getType()))
				nSym += 1
	except:
		fail("CATALOG DUMP corporation symbols")
	f.close()
	log("CATALOG DUMP done in %.1f s: %d items, %d corporation symbols, %d errors, file %s" % (time.clock() - t0, total, nSym, nErr, path))
