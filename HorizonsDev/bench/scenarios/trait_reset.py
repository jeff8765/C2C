# Scenario for the bench hook (Python 2.4), 2026-11-21, user request (Developing Leaders game started WITHOUT Complex
# Traits): "Can you switch the game and also somehow remove all the traits so i can pick again?"
#   ctl:loadfile=<COPY of the save>   ctl:autoplay=0   ctl:scenario=<this file>
#   ctl:scn_mode=edit     clear the active player's traits (effects undone with the infos as loaded), level 0,
#                         switch GAMEOPTION_LEADER_COMPLEX_TRAITS on, recalculate modifiers (re-resolves the trait
#                         replacements and reprocesses every player's traits), save to scn_out
#   ctl:scn_mode=check    only report (use on the edited save)
#   ctl:scn_out=<path>    where the edited game is saved (outside the player's Saves folder)
# Needs engine rebuilt14 (CyPlayer.clearLeaderTraits / getLeaderHeadLevel, CyGame.recalculateModifiers).
# Lines "TR ..." in the log; "TRAITS DONE" at the end.
from CvPythonExtensions import *
import time
GC = CyGlobalContext()
SV = {"ticks": 0, "done": 0}


def note(s):
	log("TR " + s)


def opt(name):
	return GC.getGame().isOption(getattr(GameOptionTypes, name))


def traitsOf(pl):
	out = []
	for i in xrange(GC.getNumTraitInfos()):
		if pl.hasTrait(i):
			t = GC.getTraitInfo(i)
			out.append("%s=%s" % (t.getType(), t.getDescription()))
	return out


def thresholds(level):
	"""copy of CvPlayer::getLeaderLevelupNextCultureTotal for leader levels 0..level"""
	res = []
	iX = 1000
	iY = 10 * GC.getDefineINT("NEXT_TRAIT_CULTURE_REQ_PERCENT") / 100
	if opt("GAMEOPTION_LEADER_START_NO_POSITIVE_TRAITS"):
		iX = 10
		iY = 8 * GC.getDefineINT("NEXT_TRAIT_CULTURE_REQ_PERCENT") / 100
	speed = GC.getGameSpeedInfo(GC.getGame().getGameSpeedType()).getSpeedPercent()
	for lv in xrange(level + 1):
		iZ = iX * iY
		iX = iX + iZ
		iY = max(1, iY - 1)
		res.append(iX * speed / 25)
	return res


def report(tag):
	GAME = GC.getGame()
	ap = GAME.getActivePlayer()
	pl = GC.getPlayer(ap)
	note("%s: turn %d, active player %d (%s, leader %s) human %s autoplay %d" % (tag, GAME.getGameTurn(), ap, pl.getName(),
		GC.getLeaderHeadInfo(pl.getLeaderType()).getType(), pl.isHuman(), GAME.getAIAutoPlay(ap)))
	note("%s: options DEVELOPING %s COMPLEX %s START_NO_POSITIVE %s NO_NEGATIVE %s PURE %s" % (tag, opt("GAMEOPTION_LEADER_DEVELOPING"),
		opt("GAMEOPTION_LEADER_COMPLEX_TRAITS"), opt("GAMEOPTION_LEADER_START_NO_POSITIVE_TRAITS"),
		opt("GAMEOPTION_LEADER_NO_NEGATIVE_TRAITS"), opt("GAMEOPTION_LEADER_PURE_TRAITS")))
	lv = -1
	if hasattr(pl, "getLeaderHeadLevel"):
		lv = pl.getLeaderHeadLevel()
	cult = pl.getCulture()
	th = thresholds(12)
	earned = len([x for x in th if x <= cult])
	note("%s: leader level %d, national culture %d, next thresholds %s -> levels earned by this culture %d" % (tag, lv, cult,
		th[:8], earned))
	note("%s: player traits %s" % (tag, traitsOf(pl)))
	t = GC.getInfoTypeForString("TRAIT_PHILOSOPHICAL1")
	t2 = GC.getInfoTypeForString("TRAIT_PHILOSOPHICAL2")
	note("%s: TRAIT_PHILOSOPHICAL1 now reads '%s', TRAIT_PHILOSOPHICAL2 '%s'" % (tag, GC.getTraitInfo(t).getDescription(),
		GC.getTraitInfo(t2).getDescription()))
	for iP in xrange(GC.getMAX_PC_PLAYERS()):
		q = GC.getPlayer(iP)
		if q.isAlive() and iP != ap:
			lq = -1
			if hasattr(q, "getLeaderHeadLevel"):
				lq = q.getLeaderHeadLevel()
			note("%s: AI %d %s level %d traits %s" % (tag, iP, q.getCivilizationShortDescription(0), lq, traitsOf(q)))


def edit():
	GAME = GC.getGame()
	pl = GC.getPlayer(GAME.getActivePlayer())
	if not (hasattr(pl, "clearLeaderTraits") and hasattr(GAME, "recalculateModifiers")):
		note("FAIL the engine lacks the rebuilt14 calls - nothing changed")
		return False
	if not pl.isHuman() or GAME.getAIAutoPlay(GAME.getActivePlayer()) != 0:
		note("FAIL active player not human / autoplay on - nothing changed")
		return False
	t0 = time.clock()
	pl.clearLeaderTraits()
	note("cleared traits: %s, level %d" % (traitsOf(pl), pl.getLeaderHeadLevel()))
	GAME.setOption(GameOptionTypes.GAMEOPTION_LEADER_COMPLEX_TRAITS, True)
	note("complex traits option now %s" % opt("GAMEOPTION_LEADER_COMPLEX_TRAITS"))
	GAME.recalculateModifiers()
	note("recalculated modifiers in %.1f s" % (time.clock() - t0))
	return True


def onStart():
	try:
		report("BEFORE")
	except:
		fail("trait_reset report")


def onUpdate():
	if SV["done"]:
		return
	SV["ticks"] += 1
	if SV["ticks"] < 10:
		return
	SV["done"] = 1
	try:
		if cfg.get("scn_mode", "check") == "edit":
			if edit():
				report("AFTER")
				sp = cfg["scn_out"]
				t0 = time.clock()
				GC.getGame().saveGame(sp)
				note("saved in %.1f s: %s" % (time.clock() - t0, sp))
	except:
		fail("trait_reset edit")
	log("TRAITS DONE")
	finish("traits")
