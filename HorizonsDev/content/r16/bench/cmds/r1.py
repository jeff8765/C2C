# W11 (stage ON again): the stage game's save loads; then the record is emptied (what a save made without the stage
# would carry if it could be loaded) and the next turns rebuild it from the map.
GC.getGame().setAIAutoPlay(0, 0)
import HzSunward, SdToolKit
iK = GC.getInfoTypeForString("BUILDING_HZ_SW_KEYSTONE")
say("R1 BEFORE turn %d: %s" % (GC.getGame().getGameTurn(), " || ".join(HzSunward.report())[:500]))
SdToolKit.sdSetGlobal(HzSunward.D.RECORD_MOD, HzSunward.D.RECORD_KEY, {})
HzSunward.resetCaches()


def r1turn(iTurn):
    try:
        wappend("r1.log", "T %d | Keystone team0 %d | %s" % (iTurn, GC.getTeam(0).getBuildingCount(iK), " || ".join(HzSunward.report())[:420]))
    except:
        wappend("r1.log", "T %d ERR %s" % (iTurn, traceback.format_exc().split("\n")[-2]))


TURN[:] = [fn for fn in TURN if getattr(fn, "__name__", "") != "r1turn"] + [r1turn]
GC.getGame().setAIAutoPlay(0, 12)
