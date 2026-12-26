# Scenario for the bench hook (Python 2.4): T6 of round 7 "Tapestry" - the second half of a save round trip.
# Load a save that another run wrote together with state_at_save.tsv (tapestry_ai.py with ctl:save, or tapestry_save.py
# scn_pass=t6w); this script writes the same listing as state_at_load.tsv into its own run folder and ends with
# "R7RT DONE" (the stop pattern for ab.py).  bench\scenarios\tapestry_offline.py roundtrip compares the two files.
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "tapestry_lib.py"), globals())


def loaded():
	GAME = GC.getGame()
	fl = newFlags()
	n = dumpState("state_at_load.tsv")
	nOwn = 0
	for iTeam in xrange(GC.getMAX_TEAMS()):
		team = GC.getTeam(iTeam)
		if team.isAlive():
			for i in xrange(len(fl)):
				if fl[i] and team.isHasTech(i):
					nOwn += 1
	nCiv = 0
	for iP in xrange(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(iP)
		if pl.isAlive():
			for c in civicsOf(pl):
				if isNewCivic(c) and GC.getCivicInfo(c).getTechPrereq() >= 0:
					nCiv += 1
	check("T6", n > 0, "the save loaded: game turn %d, %d tech infos, %d civic options; new technologies owned (team x tech) %d, new civics "
		"in use (other than the two defaults) %d; state written (%d lines)" % (GAME.getGameTurn(), len(fl), GC.getNumCivicOptionInfos(), nOwn, nCiv, n))


def onStart():
	run("T6", loaded)
	summary()
	log("R7RT DONE")
