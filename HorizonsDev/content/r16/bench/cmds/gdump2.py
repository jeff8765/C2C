# GROW load test (GROW_PLAN_R16 part T): dump the game state to R16\grow\dumps\<DUMPNAME>.txt
# set DUMPNAME before (a one-line command file); one line per item, keyed by (x, y) or ids, so dumps of different
# grid widths compare by coordinates
GC.getGame().setAIAutoPlay(0, 0)
_d = os.path.join(os.path.dirname(os.path.dirname(cfg["scenario"])), "grow", "dumps161")
if not os.path.isdir(_d):
    os.makedirs(_d)
_t0 = time.clock()
M = GC.getMap()
W = M.getGridWidth()
H = M.getGridHeight()
f = open(os.path.join(_d, DUMPNAME + ".txt"), "w")
f.write("MAP W %d H %d numPlots %d land %d areas %d turn %d\n" % (W, H, M.numPlots(), M.getLandPlots(), M.getNumAreas(), GC.getGame().getGameTurn()))
for (_k, _n, _g) in (("TT", GC.getNumTerrainInfos(), GC.getTerrainInfo), ("FT", GC.getNumFeatureInfos(), GC.getFeatureInfo), ("BT", GC.getNumBonusInfos(), GC.getBonusInfo), ("IT", GC.getNumImprovementInfos(), GC.getImprovementInfo)):
    for _i in range(_n):
        f.write("%s %d %s\n" % (_k, _i, _g(_i).getType()))
_areas = {}
for y in range(H):
    for x in range(W):
        p = M.plot(x, y)
        a = p.getArea()
        if not _areas.has_key(a):
            ar = M.getArea(a)
            n = -1
            if ar:
                n = ar.getNumTiles()
            _areas[a] = n
        f.write("P %d %d | pt %d te %d fe %d fv %d im %d ro %d ow %d bo %d | nr %d wr %d ns %d we %d | ar %d at %d | rv0 %d\n" % (
            x, y, p.getPlotType(), p.getTerrainType(), p.getFeatureType(), p.getFeatureVariety(), p.getImprovementType(),
            p.getRouteType(), p.getOwner(), p.getBonusType(-1), p.isNOfRiver(), p.isWOfRiver(), p.getRiverNSDirection(),
            p.getRiverWEDirection(), a, _areas[a], p.isRevealed(0, False)))
for a in _areas.keys():
    f.write("A %d tiles %d\n" % (a, _areas[a]))
_nT = GC.getNumTechInfos()
for i in range(GC.getMAX_PLAYERS()):
    pp = GC.getPlayer(i)
    if not pp.isAlive():
        continue
    tm = GC.getTeam(pp.getTeam())
    nt = 0
    for t in range(_nT):
        if tm.isHasTech(t):
            nt += 1
    f.write("Y %d | gold %d score %d techs %d cities %d units %d\n" % (i, pp.getGold(), GC.getGame().getPlayerScore(i), nt, pp.getNumCities(), pp.getNumUnits()))
    (c, it) = pp.firstCity(False)
    while c:
        f.write("C %d %d | %d %d | %s | pop %d\n" % (i, c.getID(), c.getX(), c.getY(), asc(c.getName()), c.getPopulation()))
        (c, it) = pp.nextCity(it, False)
    (u, it) = pp.firstUnit(False)
    while u:
        f.write("U %d %d | %s | %d %d\n" % (i, u.getID(), GC.getUnitInfo(u.getUnitType()).getType(), u.getX(), u.getY()))
        (u, it) = pp.nextUnit(it, False)
try:
    E = CyEngine()
    for i in range(E.getNumSigns()):
        s = E.getSignByIndex(i)
        sp = s.getPlot()
        f.write("S %d %d | player %d | %s\n" % (sp.getX(), sp.getY(), s.getPlayerType(), asc(s.getCaption())))
except:
    f.write("S ERR %s\n" % traceback.format_exc().split("\n")[-2])
f.close()
say("DUMP %s: grid %d x %d, plots %d, land %d, areas %d, turn %d, written in %.1f s" % (DUMPNAME, W, H, M.numPlots(), M.getLandPlots(), M.getNumAreas(), GC.getGame().getGameTurn(), time.clock() - _t0))
