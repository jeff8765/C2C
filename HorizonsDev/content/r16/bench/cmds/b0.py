cap = capital()
iP = GC.getInfoTypeForString("PROCESS_RESEARCH")
cap.clearOrderQueue()
cap.pushOrder(OrderTypes.ORDER_MAINTAIN, iP, -1, False, False, False, True)
ST['xres'] = XR
HzSunward.D.FEATURES_PER_TURN = 12
iC = T("BUILDING_DYSON_SWARM_COORDINATOR")
bi = GC.getBuildingInfo(iC)
for k in range(bi.getNumPrereqInCityBuildings()):
    cap.changeHasBuilding(bi.getPrereqInCityBuilding(k), True)
cap.setPopulation(110)
cap.changeHasBuilding(iC, True)
iTrig = T("EVENTTRIGGER_HZ_DS_EPILOGUE")


def epiB(iTurn):
    try:
        wappend("epi.log", "T %d | trigger fired %d | coordinator active %d | keystone %d | KEPT_SUN %d | st %d | countdown %d" % (iTurn,
            GC.getPlayer(0).isTriggerFired(iTrig), capital().isActiveBuilding(iC), GC.getTeam(0).getBuildingCount(T("BUILDING_HZ_SW_KEYSTONE")),
            GC.getTeam(0).getBuildingCount(T("BUILDING_HZ_KEPT_SUN")), HzSunward._peek()["st"], GC.getTeam(0).getVictoryCountdown(T("VICTORY_DYSON_SWARM"))))
    except:
        wappend("epi.log", "T %d ERR %s" % (iTurn, traceback.format_exc().split("\n")[-2]))


TURN[:] = [fn for fn in TURN if getattr(fn, "__name__", "") != "epiB"] + [epiB]
say("B SETUP: Coordinator active %s at turn %d (Dyson Sphere + population 110 given); Mastery %d" % (cap.isActiveBuilding(iC), GC.getGame().getGameTurn(), GC.getGame().isVictoryValid(T("VICTORY_TOTAL"))))
autoplay(9)
