# Scenario for the bench hook (Python 2.4, picture run): r10-bench 2026-11-16, run B's look at the new game option.
# A new game (quickstart, autorun=0) under rebuilt8-e1 with the option entry installed: logs the option's index, type,
# texts, bDefault / bVisible and whether the new game has it ON; then shows the in-game Settings page (victory screen,
# tab 1: the list of the game's options that are ON) and takes a picture.  The custom-game screen itself (the list
# with tick boxes) belongs to the main menu and cannot be opened from a scenario.
from CvPythonExtensions import *
GC = CyGlobalContext()


def _info():
	n = GC.getNumGameOptionInfos()
	log("E1OPT %d game options in the XML" % n)
	try:
		e = int(GameOptionTypes.GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS)
	except:
		log("E1OPT this DLL has no GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS")
		return
	if e >= n:
		log("E1OPT index %d is not in the XML" % e)
		return
	inf = GC.getGameOptionInfo(e)
	log("E1OPT index %d type %s default %d visible %d isOption %d" % (e, inf.getType(), int(inf.getDefault()), int(inf.getVisible()),
		int(GC.getGame().isOption(GameOptionTypes(e)))))
	log("E1OPT description: %s" % inf.getDescription().encode("ascii", "replace"))
	log("E1OPT help: %s" % inf.getHelp().encode("ascii", "replace"))
	log("E1OPT last entry: %s" % (e == n - 1))


def _settings():
	import CvScreensInterface
	import CvScreenEnums
	CvScreensInterface.screenMap[CvScreenEnums.VICTORY_SCREEN].iTab = 1
	CvScreensInterface.showVictoryScreen()
	log("E1OPT settings page opened")


def _close():
	import CvScreenEnums
	CyGInterfaceScreen("VictoryScreen", CvScreenEnums.VICTORY_SCREEN).hideScreen()


def onStart():
	try:
		_info()
		wait(float(cfg.get("scn_toastwait", "12")))
		do(_settings)
		wait(3)
		shot("e1_settings_page", differ=False)
		do(_close)
	except:
		fail("e1_optpic")
	then_finish("e1 option picture")
