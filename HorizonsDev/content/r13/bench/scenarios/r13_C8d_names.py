# Scenario for the bench hook (Python 2.4, tabs): round 13 Stage C8d - names as the game returns them (getDescription,
# the path that cuts a text at a ':'), read once at load, then the run ends (r13-bench, 2026-12-05). Lines "R13N".
# Read: the three climate answers, every DT marker building, the FD option, the two DT guide concepts, the concepts
# of DV / KX / OG, one era-choice option (AA) and one DC vote. A Type the game does not know is logged "absent".
from CvPythonExtensions import *
GC = CyGlobalContext()


def note(s):
	log("R13N " + s)


def show(kind, ty, getter):
	i = GC.getInfoTypeForString(ty)
	if i < 0:
		note("%s %s absent" % (kind, ty))
		return
	try:
		d = getter(i).getDescription()
		note("%s %s = '%s' (%d characters)" % (kind, ty, d.encode("ascii", "replace"), len(d)))
	except:
		fail("R13N " + ty)


def onStart():
	note("START turn %d" % GC.getGame().getGameTurn())
	for ty in ("EVENT_HZ_DT_LIVING", "EVENT_HZ_DT_GENTLE", "EVENT_HZ_DT_STILL", "EVENT_HZ_FD_T0_FOOTPRINTS_BY_LAKE_OTERO_2",
			"EVENT_HZ_AGE_ANCIENT_1"):
		show("EVENT", ty, GC.getEventInfo)
	n = 0
	for i in xrange(GC.getNumBuildingInfos()):
		ty = GC.getBuildingInfo(i).getType()
		if ty.startswith("BUILDING_HZ_MARK"):
			show("MARKER", ty, GC.getBuildingInfo)
			n += 1
	note("MARKERS %d" % n)
	for ty in ("CONCEPT_HZ_DEEPTIME_ICE_AGE", "CONCEPT_HZ_DEEPTIME_SEASONS", "CONCEPT_HZ_DV_VOYAGE", "CONCEPT_HZ_WORLDWRIGHT_WORLDS",
			"CONCEPT_HZ_ORBITAL_DISTRICTS"):
		show("CONCEPT", ty, GC.getNewConceptInfo)
	show("VOTE", "VOTE_HZ_CHARTER_NAVIGATION", GC.getVoteInfo)
	finish("R13N done")
