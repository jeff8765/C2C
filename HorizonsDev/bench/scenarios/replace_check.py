# Scenario for the bench hook (Python 2.4), 2026-11-18: after batch XR + the obsolete links of our buildings, load a
# COPY of the player's save and read back from the ENGINE
#   (a) scn_links: type, ObsoleteTech, ObsoletesToBuilding, replacement buildings (comma list) of our buildings
#   (b) scn_targets: type, happiness, health, yield0..2, commerce0..3 of the rewritten replacement buildings
# Lines "RC ..." in the log; "RC DONE" at the end.  Run with ctl:autoplay=0.
from CvPythonExtensions import *
GC = CyGlobalContext()
SV = {"ticks": 0, "done": 0}


def note(s):
	log("RC " + s)


def T(s):
	return GC.getInfoTypeForString(s)


def check():
	ok = 0
	bad = []
	for line in open(cfg["scn_links"]).readlines():
		p = line.rstrip("\r\n").split("\t")
		if len(p) < 4:
			continue
		b = T(p[0])
		if b < 0:
			bad.append("%s missing" % p[0])
			continue
		info = GC.getBuildingInfo(b)
		reps = [info.getReplacementBuilding(i) for i in xrange(info.getNumReplacementBuilding())]
		want = [T(x) for x in p[3].split(",") if x]
		if info.getObsoleteTech() == T(p[1]) and info.getObsoletesToBuilding() == T(p[2]) and not [w for w in want if w not in reps]:
			ok += 1
		else:
			bad.append("%s: tech %d/%d to %d/%d reps %s/%s" % (p[0], info.getObsoleteTech(), T(p[1]), info.getObsoletesToBuilding(), T(p[2]), reps, want))
	note("our buildings' obsolete links read back: %d equal, %d different %s" % (ok, len(bad), bad[:8]))
	ok = 0
	bad = []
	for line in open(cfg["scn_targets"]).readlines():
		p = line.rstrip("\r\n").split("\t")
		if len(p) < 10:
			continue
		b = T(p[0])
		if b < 0:
			bad.append("%s missing" % p[0])
			continue
		i = GC.getBuildingInfo(b)
		got = [i.getHappiness(), i.getHealth(), i.getYieldChange(0), i.getYieldChange(1), i.getYieldChange(2),
			i.getCommerceChange(0), i.getCommerceChange(1), i.getCommerceChange(2), i.getCommerceChange(3)]
		want = [int(x) for x in p[1:10]]
		if got == want:
			ok += 1
		else:
			bad.append("%s engine %s file %s" % (p[0], got, want))
	note("replacement buildings read back: %d equal, %d different %s" % (ok, len(bad), bad[:8]))
	a = GC.getBuildingInfo(T("BUILDING_ANCIENT_CUSTOMS"))
	note("Ancient Customs in the engine: happiness %d, health %d, food %d, production %d, culture %d" % (
		a.getHappiness(), a.getHealth(), a.getYieldChange(0), a.getYieldChange(1), a.getCommerceChange(2)))
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	note("game turn %d, player human %s, cities %d" % (GC.getGame().getGameTurn(), pl.isHuman(), pl.getNumCities()))


def onStart():
	try:
		check()
	except:
		fail("replace_check")


def onUpdate():
	SV["ticks"] += 1
	if SV["ticks"] == 20 and not SV["done"]:
		SV["done"] = 1
		log("RC DONE")
		finish("rc")
