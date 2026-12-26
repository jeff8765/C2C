cap = capital()
cap.changeHasBuilding(T('BUILDING_DYSON_SWARM_COORDINATOR'), True)
say('BOTH turn %d: Coordinator %d Keystone %d; ships %s' % (GC.getGame().getGameTurn(), GC.getTeam(0).getBuildingCount(T('BUILDING_DYSON_SWARM_COORDINATOR')), GC.getTeam(0).getBuildingCount(HzSunward._ids['key']), ship15()))
autoplay(1)
