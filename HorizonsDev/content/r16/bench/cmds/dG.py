execfile(os.path.join(os.path.dirname(cfg['scenario']), 'cmds', 'dlib.py'), globals())
def winTurn(iTurn):
    try:
        g = GC.getGame()
        iC = T("BUILDING_DYSON_SWARM_COORDINATOR")
        iK = HzSunward._ids["key"]
        tm = GC.getTeam(0)
        wappend("w5.log", "WIN T %d: winner %d victory %d | team Coordinator %d Keystone %d | gameState %d" % (iTurn, g.getWinner(),
            g.getVictory(), tm.getBuildingCount(iC), tm.getBuildingCount(iK), int(g.getGameState())))
    except:
        wappend("w5.log", "WIN T %d: %s" % (iTurn, traceback.format_exc().split("\n")[-2]))
TURN[:] = [fn for fn in TURN if getattr(fn, '__name__', '') != 'winTurn'] + [winTurn]
cap = capital()
iC = T("BUILDING_DYSON_SWARM_COORDINATOR")
cap.changeHasBuilding(iC, True)
say("COORDINATOR ALONE turn %d: in %s %d; Keystone count %d; stage %d" % (GC.getGame().getGameTurn(), asc(cap.getName()), cap.hasBuilding(iC),
    GC.getTeam(0).getBuildingCount(HzSunward._ids["key"]), HzSunward._peek()["st"]))
autoplay(6)
