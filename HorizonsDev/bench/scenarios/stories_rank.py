# Scenario for the bench hook (Python 2.4): round-6 step 0 (2026-11-13) - runs with ctl:dump in the help-dump run.
#   1. writes the story order as the GAME has it: every trigger HzAtlas._stories() knows, with its Type, trigger index,
#      kind (cycle / ax), period, slot and rank, into cfg scn_stories (default HorizonsDev\catalog\stories_rank.tsv);
#      rank of a cyclic story = its position in trigger-index order among the triggers of its prefix (HzAtlas's rule),
#      rank of an AX letter = HzAtlas's own value;
#   2. smoke checks of the real install, lines "R6 OK SMOKE ..." / "R6 FAIL SMOKE ...":
#      46 FEATURE_PLATY_HZ_NW_* features, HzAtlas imports, the four patched Python files carry their blocks.
import os
GC = CyGlobalContext()


def ok_(cond, msg):
	if cond:
		log("R6 OK SMOKE %s" % msg)
	else:
		log("R6 FAIL SMOKE %s" % msg)


MODPY = {"CvRandomEventInterface": "EntryPoints", "NaturalWonders": "Platyping", "CvCultureLinkInterface": "EntryPoints",
	"DynamicCivNames": "Contrib"}


def src(modname):
	# step 0 (2026-11-13): a module's __file__ is RELATIVE ("assets/python\..."), which from the exe's folder opens the
	# BASE game's copy or nothing - so the mod's file is read by its full path
	import sys
	try:
		p = os.path.join(os.path.dirname(sys.executable), "Mods", "Caveman2Cosmos", "Assets", "Python", MODPY[modname], modname + ".py")
		return open(p).read()
	except:
		fail("source of %s" % modname)
		return ""


def onStart():
	n = 0
	for i in xrange(GC.getNumFeatureInfos()):
		if GC.getFeatureInfo(i).getType().startswith("FEATURE_PLATY_HZ_NW_"):
			n += 1
	ok_(n == 46, "FEATURE_PLATY_HZ_NW_* features known to the game: %d (want 46)" % n)
	try:
		import HzAtlas
		ok_(True, "HzAtlas imports (from %s)" % HzAtlas.__file__)
	except:
		fail("import HzAtlas")
		ok_(False, "HzAtlas does not import")
		return
	try:
		import CvRandomEventInterface
		w = [x for x in ("hzAtlasCanDoSurvey", "hzAtlasCanCommission", "hzAtlasDoSurvey", "hzAtlasSurveyHelp", "hzAtlasStoryTurn")
			if not hasattr(CvRandomEventInterface, x)]
		ok_(not w, "CvRandomEventInterface wrappers present%s" % ((w and ", MISSING " + " ".join(w)) or ""))
	except:
		fail("CvRandomEventInterface")
	ok_(src("CvRandomEventInterface").find("horizons-atlas") >= 0, "CvRandomEventInterface.py carries the horizons-atlas blocks")
	ok_(src("NaturalWonders").find("horizons-atlas") >= 0, "NaturalWonders.py carries the horizons-atlas block (Earth quota)")
	s = src("CvCultureLinkInterface")
	ok_(s.find("Horizons (batch AP)") >= 0 and s.find("Horizons (batch AQ)") >= 0, "CvCultureLinkInterface.py carries the AP / AQ blocks")
	s = src("DynamicCivNames")
	ok_(s.find("Horizons (batch AP)") >= 0 or s.find("LEADER_HZ_TRUNG_TRAC") >= 0, "DynamicCivNames.py carries the AP / AQ female leaders")
	# the story order
	tab = {}
	try:
		tab = HzAtlas._stories()
	except:
		fail("HzAtlas._stories")
	rows = []
	byPrefix = {}
	for i, p in tab.items():
		ty = GC.getEventTriggerInfo(i).getType()
		rows.append((i, ty, p))
		if p[0] == "cycle":
			pre = None
			for pref, period, step in HzAtlas.STORY_PACE:
				if ty.startswith(pref):
					pre = pref
			byPrefix.setdefault(pre, []).append(i)
	rank = {}
	for pre, idxs in byPrefix.items():
		idxs.sort()
		for k in xrange(len(idxs)):
			rank[idxs[k]] = k
	rows.sort()
	# format agreed with r6-catalog (2026-11-13): no header, trigger-index order,
	#   Type <TAB> cycle <TAB> period <TAB> slot <TAB> trigger index      (stories and reports)
	#   Type <TAB> ax <TAB> rank <TAB> (empty) <TAB> trigger index        (letters)
	path = cfg.get("scn_stories") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(cfg["scenario"]))), "catalog", "story_order.tsv")
	f = open(path, "w")
	for i, ty, p in rows:
		if p[0] == "cycle":
			f.write("%s\tcycle\t%d\t%d\t%d\n" % (ty, p[1], p[2], i))
		else:
			f.write("%s\t%s\t%s\t\t%d\n" % (ty, p[0], p[1], i))
	f.close()
	ok_(len(rows) > 0, "story order written: %d triggers to %s" % (len(rows), path))
	finish("step 0 done")
