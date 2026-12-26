# Scenario for the bench hook (Python 2.4): r10-bench 2026-11-16, narrowing of run A's "save" FAIL (one city of player 0
# had 527 buildings it canConstruct under rebuilt7g and 528 under rebuilt8-e1 after player 0's turn 3310).
# Run with bench\ab.py <save> dll=<variant> ctl:fingerprint=2 ctl:scenario=<this> "stop=^E1CAN DONE".
# After player 0's turn processing (onPlayerEnd) it writes, for every city of player 0, the sorted list of buildings
# it canConstruct(b, False, False, False) to outdir\candump.tsv, logs the md5 of the file and of the watched city's list.
from CvPythonExtensions import *
import os
import md5
GC = CyGlobalContext()
WATCH = int(cfg.get("scn_city", "245878"))


def _dump(tag):
	pl = GC.getPlayer(0)
	lines = []
	for city in pl.cities():
		can = []
		for b in xrange(GC.getNumBuildingInfos()):
			if not city.hasBuilding(b) and city.canConstruct(b, False, False, False):
				can.append(GC.getBuildingInfo(b).getType())
		lines.append("%s\t%d\t%d\t%d\t%d\t%s" % (tag, city.getID(), city.getX(), city.getY(), len(can), ",".join(can)))
		if city.getID() == WATCH:
			log("E1CAN %s watched city %d (%d,%d) %s: %d buildings, md5 %s" % (tag, city.getID(), city.getX(), city.getY(),
				city.getName().encode("ascii", "replace"), len(can), md5.new(",".join(can)).hexdigest()))
	p = os.path.join(outdir, "candump.tsv")
	f = open(p, "a")
	f.write("\n".join(lines) + "\n")
	f.close()
	log("E1CAN %s %d cities, md5 %s" % (tag, len(lines), md5.new("\n".join(lines)).hexdigest()))


def onStart():
	log("E1CAN start (dump after player 0's turn only, so that nothing extra runs before it)")


def onPlayerEnd(iPlayer, iTurn):
	if iPlayer == 0:
		_dump("t%d" % iTurn)
		log("E1CAN DONE")
