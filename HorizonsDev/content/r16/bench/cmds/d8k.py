GC.getGame().setAIAutoPlay(0, 0)
cap = capital()
iC = T("BUILDING_DYSON_SWARM_COORDINATOR")
bi = GC.getBuildingInfo(iC)
pre = []
for k in range(bi.getNumPrereqInCityBuildings()):
    b = bi.getPrereqInCityBuilding(k)
    pre.append(GC.getBuildingInfo(b).getType())
    cap.changeHasBuilding(b, True)
cap.setPopulation(110)
say("COORD2: prereqs %s set, population 110; active now %s; canConstruct-type check %s" % (pre, cap.isActiveBuilding(iC), cap.canConstruct(iC, False, False, True)))
autoplay(3)
