GC.getGame().setAIAutoPlay(0, 0)
cap = capital()
iC = T("BUILDING_DYSON_SWARM_COORDINATOR")
bi = GC.getBuildingInfo(iC)
tt = bi.getPrereqAndTech()
ti = GC.getTechInfo(tt)
n = grant(0, ti.getGridX())
info = []
for m in ("getNumPrereqAndTechs", "getNumPrereqOrBuildings", "getPrereqNumOfBuilding", "getHolyCity", "getReligionType", "getPrereqCorporation", "getFoundsCorporation", "getVictoryPrereq", "getMaxGlobalInstances", "getMaxTeamInstances", "getMaxPlayerInstances", "getProductionCost", "getPrereqProject", "getNumPrereqOrBonuses", "getNumPrereqOrCivics", "getNumPrereqAndCivics"):
    if hasattr(bi, m):
        try:
            info.append((m, getattr(bi, m)()))
        except:
            info.append((m, 'arg'))
say("COORD tech %s col %d has %d (granted %d more); canConstruct now %d; info %s; project methods %s" % (ti.getType(), ti.getGridX(), GC.getTeam(0).isHasTech(tt), n, cap.canConstruct(iC, False, False, True), info, [m for m in dir(bi) if m.find('Project') >= 0 or m.find('Victory') >= 0]))
