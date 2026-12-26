# W11 (stage OFF): what the game does with a save that holds fields, berths, a quarry and markers.
GC.getGame().setAIAutoPlay(0, 0)
g = GC.getGame()
M = GC.getMap()
feat = {}
imp = {}
for i in range(M.numPlots()):
    p = M.plotByIndex(i)
    f = p.getFeatureType()
    if f >= 0:
        s = GC.getFeatureInfo(f).getType()
        if s.find("HZ_SW") >= 0 or s.find("SWARM") >= 0 or s.find("BERTH") >= 0:
            feat[s] = feat.get(s, 0) + 1
    m = p.getImprovementType()
    if m >= 0:
        s = GC.getImprovementInfo(m).getType()
        if s.find("HZ_SW") >= 0 or s.find("QUARR") >= 0:
            imp[s] = imp.get(s, 0) + 1
blds = {}
for i in range(GC.getNumBuildingInfos()):
    s = GC.getBuildingInfo(i).getType()
    if s.find("HZ_SW") >= 0 or s.find("HZ_BEAM") >= 0 or s == "BUILDING_DYSON_SWARM_COORDINATOR" or s == "BUILDING_HZ_KEPT_SUN":
        n = 0
        for t in range(GC.getMAX_PC_TEAMS()):
            n = n + GC.getTeam(t).getBuildingCount(i)
        if n:
            blds[s] = n
try:
    import HzSunward
    sw = "HzSunward importable"
except:
    sw = "no HzSunward module"
iV = GC.getInfoTypeForString("VICTORY_DYSON_SWARM")
say("S0 turn %d: %s; features %s; improvements %s; buildings held %s; Dyson victory type %d valid %d; Mastery %d; state %d" % (
    g.getGameTurn(), sw, feat, imp, blds, iV, g.isVictoryValid(iV), g.isVictoryValid(GC.getInfoTypeForString("VICTORY_TOTAL")), g.getGameState()))
