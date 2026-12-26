GC.getGame().setAIAutoPlay(0, 0)
import HzSunward
say("PS0 turn %d: %s" % (GC.getGame().getGameTurn(), " || ".join(HzSunward.report())[:400]))
GC.getGame().setAIAutoPlay(0, 10)
