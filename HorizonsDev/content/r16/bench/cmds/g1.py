GC.getGame().setAIAutoPlay(0, 0)
cap = capital()
bi = GC.getBuildingInfo(iC)
for k in range(bi.getNumPrereqInCityBuildings()):
    cap.changeHasBuilding(bi.getPrereqInCityBuilding(k), True)
cap.setPopulation(110)
cap.changeHasBuilding(iC, True)
say("G1: Coordinator set at turn %d, active %s" % (GC.getGame().getGameTurn(), cap.isActiveBuilding(iC)))
autoplay(3)
