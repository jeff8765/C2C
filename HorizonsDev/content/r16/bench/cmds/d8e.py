GC.getGame().setAIAutoPlay(0, 0)
HzSunward.D.AI_TOTAL_SHARE = 45
HzSunward.D.AI_MAX_SHARE = 15
HzSunward.D.AI_PERIOD = 6
cap = capital()
iC = T("BUILDING_DYSON_SWARM_COORDINATOR")
can = cap.canConstruct(iC, False, False, True)
cap.changeHasBuilding(iC, True)
say("defaults back; Coordinator set in the capital at turn %d (canConstruct %d); Keystone %d" % (GC.getGame().getGameTurn(), can, GC.getTeam(0).getBuildingCount(T("BUILDING_HZ_SW_KEYSTONE"))))
autoplay(6)
