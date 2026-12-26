# Scenario for the bench hook (Python 2.4): round 8 "Crescendo", test F0 / F1 / F1b of NOTES_REBUILT7 4 - PICTURES of
# the religion and corporation font signs.  A picture run (needs the unlocked session, the display awake and the game
# window in front - bench\SHOTS.md):
#   python bench.py run <name> turns=50 timeout=700 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_DUEL autorun=0
#     screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded"
#     "ctl:scenario=<this file>" "ctl:scn_tag=r6"
# One city of the human player with four religions (holy city of Judaism) and the headquarters of the first
# corporation; pictures: the city bar on the map, the religion and corporation advisors, the pedia pages of a building
# that requires Judaism and of the corporation's headquarters building, the city screen.  Run once per DLL and compare.
from CvPythonExtensions import *
import os
GC = CyGlobalContext()
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "crescendo_lib.py"), globals())
TAG = cfg.get("scn_tag", "x")


def quietUnits():
	"""settlers asleep (not killed: a player without city and settler is defeated at once)"""
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	n = 0
	for u in list(pl.units()):
		if GC.getUnitInfo(u.getUnitType()).isFound():
			u.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
			n += 1
	CyInterface().clearSelectionList()
	note("PIC", "%d settler(s) asleep" % n)


def setResearch():
	pl = GC.getPlayer(GC.getGame().getActivePlayer())
	if pl.getCurrentResearch() >= 0:
		return
	for i in xrange(GC.getNumTechInfos()):
		if pl.canResearch(i, False, False):
			pl.pushResearch(i, True)
			return


def quietCity(x, y, pop):
	"""a city for the HUMAN player without the "name this settlement" popup (as tapestry_pictures.py)"""
	GAME = GC.getGame()
	iP = GAME.getActivePlayer()
	pl = GC.getPlayer(iP)
	GAME.setAIAutoPlay(iP, 1)
	c = pl.initCity(x, y)
	GAME.setAIAutoPlay(iP, 0)
	c.setCulture(iP, 200000, True)
	c.setPopulation(pop)
	return c


def hideSplashes():
	import CvScreenEnums
	for e in xrange(GC.getNumEraInfos()):
		try:
			CyGInterfaceScreen("EraMovieScreen" + str(e), CvScreenEnums.ERA_MOVIE_SCREEN).hideScreen()
		except:
			pass


def wonderClose():
	import CvScreensInterface
	import CvScreenEnums
	s = CvScreensInterface.screenMap.get(CvScreenEnums.WONDER_MOVIE_SCREEN)
	if s is not None and hasattr(s, "screenId"):
		CyGInterfaceScreen("WonderMovieScreen", CvScreenEnums.WONDER_MOVIE_SCREEN).hideScreen()


def showReligion():
	import CvScreensInterface
	CvScreensInterface.showReligionScreen()


def closeReligion():
	import CvScreenEnums
	CyGInterfaceScreen("ReligionScreen", CvScreenEnums.RELIGION_SCREEN).hideScreen()


def showCorporation():
	import CvScreensInterface
	CvScreensInterface.showCorporationScreen()


def closeCorporation():
	import CvScreenEnums
	CyGInterfaceScreen("CorporationScreen", CvScreenEnums.CORPORATION_SCREEN).hideScreen()


def onStart():
	try:
		GAME = GC.getGame()
		iP = GAME.getActivePlayer()
		pl = GC.getPlayer(iP)
		sp = pl.getStartingPlot()
		quietUnits()
		setResearch()
		# nothing within seven plots that the new borders would pop up in front of the city bar: natural wonders
		# (their discovery popup, run r8s0_f0p_r6) and tribal villages (their technology splash)
		MAP = GC.getMap()
		nW = nG = 0
		for dx in xrange(-7, 8):
			for dy in xrange(-7, 8):
				q = MAP.plot(sp.getX() + dx, sp.getY() + dy)
				if q is None or q.getX() < 0:
					continue
				if q.getFeatureType() >= 0 and GC.getFeatureInfo(q.getFeatureType()).getType().find("_PLATY_") >= 0:
					q.setFeatureType(-1, 0)
					nW += 1
				if q.getImprovementType() >= 0 and GC.getImprovementInfo(q.getImprovementType()).isGoody():
					q.setImprovementType(-1)
					nG += 1
		note("F0P", "taken off the map within seven plots: %d natural wonders, %d tribal villages" % (nW, nG))
		c = quietCity(sp.getX(), sp.getY(), 12)
		rels = []
		# while the AI holds the seat the founding popups / movies of the religions and the corporation are not queued
		# for the human (run r8s0_f0p_r6, 15:16: "You have founded Islam" stood in front of the city bar)
		GAME.setAIAutoPlay(iP, 1)
		for r in xrange(4):
			c.setHasReligion(r, True, False, False)
			rels.append(GC.getReligionInfo(r).getType())
		GAME.setHolyCity(0, c, False)
		c.setHasCorporation(0, True, False, False)
		GAME.setHeadquarters(0, c, False)
		GAME.setAIAutoPlay(iP, 0)
		note("F0P", "%s: city %s at (%d, %d): religions %s (holy city of %s: %s), corporation %s (headquarters: %s); chars: religion 0 %d / %d, "
			"corporation 0 %d / %d" % (TAG, asc(c.getName()), c.getX(), c.getY(), rels, rels[0], c.isHolyCityByType(0),
			GC.getCorporationInfo(0).getType(), c.isHeadquartersByType(0), GC.getReligionInfo(0).getChar(), GC.getReligionInfo(0).getHolyCityChar(),
			GC.getCorporationInfo(0).getChar(), GC.getCorporationInfo(0).getHeadquarterChar()))
		wait(float(cfg.get("scn_frontwait", "10")))
		for k in (1, 2):
			do(wonderClose)
			do(hideSplashes)
			wait(1)
		look(c.getX(), c.getY(), 0.3)
		wait(3)
		shot("f0_citybar_%s" % TAG)
		look(c.getX(), c.getY(), 0.18)
		wait(2)
		shot("f0_citybar_close_%s" % TAG)
		do(showReligion)
		wait(3)
		shot("f0_religion_advisor_%s" % TAG)
		do(closeReligion)
		wait(1)
		do(showCorporation)
		wait(3)
		shot("f0_corporation_advisor_%s" % TAG)
		do(closeCorporation)
		wait(1)
		pedia("building", "BUILDING_ARK_OF_THE_COVENANT")
		wait(3)
		shot("f0_pedia_religion_building_%s" % TAG)
		pedia_close()
		wait(1)
		pedia("building", "BUILDING_HQ_CEREAL_MILLS")
		wait(3)
		shot("f0_pedia_corporation_building_%s" % TAG)
		pedia_close()
		wait(1)
		city_screen(c)
		wait(3)
		shot("f0_city_screen_%s" % TAG)
		city_close()
	except:
		fail("crescendo_f0pic")
	then_finish("f0 pictures done")
