# W7 stand-in (run w7, background): the state of an old game BEFORE the ledger activates - live Mirror Swarms on
# plots next to the Sun and an AI team holding an ACTIVE Coordinator - then the stage's first turns.
GC.getGame().setAIAutoPlay(0, 0)
iMS = T("IMPROVEMENT_HZ_MIRROR_SWARM")
iC = T("BUILDING_DYSON_SWARM_COORDINATOR")
iK = T("BUILDING_HZ_SW_KEYSTONE")
M = GC.getMap()
sunset = {}
SUNI = []
for xy in ST["sun"]:
    SUNI.append(M.plotNum(xy[0], xy[1]))
    sunset[SUNI[-1]] = 1
cand = []
for i in SUNI:
    p = M.plotByIndex(i)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if not M.isPlot(p.getX() + dx, p.getY() + dy):
                continue
            q = M.plot(p.getX() + dx, p.getY() + dy)
            j = M.plotNum(q.getX(), q.getY())
            if j in sunset or j in cand:
                continue
            if q.getImprovementType() < 0 and q.getFeatureType() < 0:
                cand.append(j)
cand.sort()
MS = []
step = max(1, len(cand) // 12)
for j in cand[::step][:12]:
    q = M.plotByIndex(j)
    q.setImprovementType(iMS)
    MS.append((j, q.getImprovementType(), q.getFeatureType(), q.getOwner()))
ST["ms"] = MS
pAI = None
for i in range(1, GC.getMAX_PC_PLAYERS()):
    pp = GC.getPlayer(i)
    if pp.isAlive() and pp.getNumCities() > 0:
        pAI = pp
        break
c1 = pAI.getCapitalCity()
bi = GC.getBuildingInfo(iC)
for k in range(bi.getNumPrereqInCityBuildings()):
    c1.changeHasBuilding(bi.getPrereqInCityBuilding(k), True)
c1.setPopulation(110)
c1.changeHasBuilding(iC, True)
ST["ai"] = pAI.getID()
say("W7A: %d ring candidates, %d Mirror Swarms set %s; AI player %d (team %d) Coordinator active %s; record now %s" % (
    len(cand), len(MS), MS[:3], pAI.getID(), pAI.getTeam(), c1.isActiveBuilding(iC), HzSunward._peek() is not None))


def w7turn(iTurn):
    try:
        r = HzSunward._peek()
        same = 0
        for (j, im, fe, ow) in ST["ms"]:
            q = M.plotByIndex(j)
            if q.getImprovementType() == im and q.getFeatureType() == fe and q.getOwner() == ow:
                same = same + 1
        near = 0
        if r is not None:
            msset = {}
            for (j, im, fe, ow) in ST["ms"]:
                msset[j] = 1
            for j in r["ring"]:
                if j in msset:
                    near = near + 1
        tA = GC.getPlayer(ST["ai"]).getTeam()
        line = "T %d | old %s | scan %s sd %s n %s ring %s | mirror plots unchanged %d of %d, in ring list %d | AI team %d Keystone %d Coordinator %d | human Keystone %d | key %s" % (
            iTurn, r and r.get("old"), r and r["scan"], r and r["sd"], r and r["n"], r and len(r["ring"]), same, len(ST["ms"]),
            near, tA, GC.getTeam(tA).getBuildingCount(iK), GC.getTeam(tA).getBuildingCount(iC), GC.getTeam(0).getBuildingCount(iK), r and r["key"])
        wappend("w7.log", line)
    except:
        wappend("w7.log", "T %d ERR %s" % (iTurn, traceback.format_exc().split("\n")[-2]))


TURN[:] = [fn for fn in TURN if getattr(fn, "__name__", "") != "w7turn"] + [w7turn]
autoplay(12)
