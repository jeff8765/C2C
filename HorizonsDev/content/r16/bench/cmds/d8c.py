GC.getGame().setAIAutoPlay(0, 0)
say("NEWS %d lines, first %s; tell is wrapped %s" % (len(NEWS), NEWS[:3], HzSunward._tell.__name__))
HzSunward.D.AI_PERIOD = 1
say("AI_PERIOD set to 1 in memory at turn %d" % GC.getGame().getGameTurn())
autoplay(8)
