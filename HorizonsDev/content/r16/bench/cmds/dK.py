say('after: winner %d victory %s state %d turn %d' % (GC.getGame().getWinner(), GC.getGame().getVictory() >= 0 and GC.getVictoryInfo(GC.getGame().getVictory()).getType() or '-', int(GC.getGame().getGameState()), GC.getGame().getGameTurn()))
wait(2)
shot('victory', False)
