GC.getGame().setAIAutoPlay(0, 0)
g = GC.getGame()
g.setOption(GameOptionTypes.GAMEOPTION_NO_EVENTS, True)
NEWS = globals().setdefault("NEWS", [])
if not getattr(HzSunward, "_benchTell", None):
    HzSunward._benchTell = HzSunward._tell
    def _tell2(i, text, *a):
        NEWS.append((GC.getGame().getGameTurn(), i, asc(text)[:120]))
        return HzSunward._benchTell(i, text, *a)
    HzSunward._tell = _tell2
cap = capital()
iC = T("BUILDING_DYSON_SWARM_COORDINATOR")
iK = T("BUILDING_HZ_SW_KEYSTONE")
bi = GC.getBuildingInfo(iC)
for k in range(bi.getNumPrereqInCityBuildings()):
    cap.changeHasBuilding(bi.getPrereqInCityBuilding(k), True)
cap.setPopulation(110)
can = cap.canConstruct(iC, False, False, True)
cap.clearOrderQueue()
cap.pushOrder(OrderTypes.ORDER_CONSTRUCT, iC, -1, False, False, False, True)
need = cap.getProductionNeeded()
cap.setProductionProgress(need)
say("E5: NO_EVENTS %d record %s; Coordinator canConstruct %d, queued %s, needed %d, progress set; elapsed %d; Keystone %d" % (g.isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS), HzSunward._peek() is not None, can, asc(cap.getProductionName()), need, g.getElapsedGameTurns(), GC.getTeam(0).getBuildingCount(iK)))


def vicTurn(iTurn):
    try:
        wappend("vic.log", "T %d | coord %d keystone %d | winner %d victory %d state %d | news %s" % (iTurn, GC.getTeam(0).getBuildingCount(iC), GC.getTeam(0).getBuildingCount(iK), g.getWinner(), g.getVictory(), g.getGameState(), NEWS[-2:]))
    except:
        wappend("vic.log", "T %d ERR %s" % (iTurn, traceback.format_exc().split("\n")[-2]))


TURN[:] = [fn for fn in TURN if getattr(fn, "__name__", "") != "vicTurn"] + [vicTurn]
autoplay(2)
