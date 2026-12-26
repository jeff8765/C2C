VSTEP = 1
cap = GC.getPlayer(0).getCapitalCity()
tm = GC.getTeam(0)
if VSTEP == 1:
    cap.changeHasBuilding(ST["iC"], True)
elif VSTEP == 2:
    cap.changeHasBuilding(ST["iC"], False)
    cap.changeHasBuilding(ST["iK"], True)
elif VSTEP == 3:
    cap.changeHasBuilding(ST["iC"], True)
say("V STEP %d turn %d: Coordinator %d Keystone %d countdown %d" % (VSTEP, GC.getGame().getGameTurn(), tm.getBuildingCount(ST["iC"]),
    tm.getBuildingCount(ST["iK"]), tm.getVictoryCountdown(ST["iV"])))
GC.getGame().setAIAutoPlay(0, 2)
