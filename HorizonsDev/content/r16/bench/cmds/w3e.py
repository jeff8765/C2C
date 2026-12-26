# W3 part e: quarries by real orders - on a Mercury plot that holds a Mercury Solar Array, on a bare Mercury plot, on an
# asteroid surface plot; what else may be built there afterwards; the feature's help text
pl = GC.getPlayer(0)
M = CyMap()
qt = ids()["qter"]
merc = []
ast = []
for i in xrange(M.numPlots()):
    p = M.plotByIndex(i)
    if p.getTerrainType() in qt and not p.isCity() and p.getImprovementType() < 0 and p.getFeatureType() < 0:
        if tn(p.getTerrainType(), "Terrain") == "TERRAIN_MERCURY":
            merc.append((p.getX(), p.getY()))
        else:
            ast.append((p.getX(), p.getY()))
say("free quarry plots: Mercury %d, asteroid surface %d; first %s / %s" % (len(merc), len(ast), merc[:3], ast[:3]))


def yl(xy):
    p = P(xy[0], xy[1])
    return [p.getYield(YieldTypes(k)) for k in range(3)]


def stack(sUnit, xy, sBuild, nMax=80):
    p = P(xy[0], xy[1])
    s0 = pstate(xy[0], xy[1])
    b = T(sBuild)
    n = 0
    ids0 = []
    first = None
    while n < nMax:
        u = cohortAt(xy[0], xy[1], sUnit)
        if first is None:
            first = u.getGroup().canStartMission(int(MissionTypes.MISSION_BUILD), b, -1, p, False)
        ids0.append(u)
        n += 1
        order(u, sBuild, xy[0], xy[1])
        if pstate(xy[0], xy[1])[:3] != s0[:3]:
            break
    left = len([u for u in ids0 if alive(u)])
    for u in ids0:
        if alive(u):
            u.kill(False, -1)
    return "%s by %d x %s (first could %d; %d were left alive, removed): %s" % (sBuild, n, sUnit[5:], first, left, pS(*xy))


M1 = merc[0]
M2 = merc[len(merc) // 2]
A3 = ast[0]
say("M1 before: %s yields %s" % (pS(*M1), yl(M1)))
say("M1 improvement: " + stack("UNIT_HZ_ORBITAL_ASSEMBLY_SWARM", M1, "BUILD_MERCURY_SOLAR_ARRAY"))
y0 = yl(M1)
say("M1 with the array: yields %s" % y0)
ev0 = len(EV)
say("M1 quarry: " + stack("UNIT_HZ_SWARM_RIGGER", M1, "BUILD_HZ_SW_OPEN_QUARRY"))
say("M1 after the quarry: yields %s (before %s); events %s" % (yl(M1), y0, EV[ev0:]))
say("M2 quarry: " + stack("UNIT_HZ_BELT_PROSPECTOR", M2, "BUILD_HZ_SW_OPEN_QUARRY"))
say("A3 quarry: " + stack("UNIT_HZ_ORBITAL_ASSEMBLY_SWARM", A3, "BUILD_HZ_SW_OPEN_QUARRY"))
r = HzSunward._peek()
say("quarry ledger %s; mass income per turn now %d" % (dict([(HzSunward._xy(i), e) for i, e in r["q"].items()]),
    HzSunward.massIncome(r, 0, GC.getGame().getGameTurn(), HzSunward.speedPercent())))
# what may still be built on the quarried plots (every build the three work units carry)
for xy in (M1, M2, A3):
    legal = []
    for sU in ("UNIT_HZ_ORBITAL_ASSEMBLY_SWARM", "UNIT_HZ_BELT_PROSPECTOR", "UNIT_HZ_SWARM_RIGGER"):
        w = cohortAt(xy[0], xy[1], sU)
        ui = GC.getUnitInfo(T(sU))
        for k in range(ui.getNumBuilds()):
            b = ui.getBuild(k)
            if w.getGroup().canStartMission(int(MissionTypes.MISSION_BUILD), b, -1, P(xy[0], xy[1]), False):
                legal.append("%s:%s" % (sU[8:12], tn(b, "Build")[6:]))
        w.kill(False, -1)
    say("builds still legal on %s: %s" % (xy, legal))
for k in ("CUT_A", "CUT_B", "CUT_C", "BERTH", "FILMS_A"):
    fi = GC.getFeatureInfo(FT(k))
    say("HELP %s: %s" % (k, asc(fi.getHelp())[:400]))
ST["M1"] = M1
ST["M2"] = M2
ST["A3"] = A3
def qlog(iTurn):
    try:
        r = HzSunward._peek()
        pr = r["p"].get(0, {})
        wappend("quarry.log", "TURN %d m %s fd %s inc %d | %s" % (iTurn, pr.get("m"), pr.get("fd"),
            HzSunward.massIncome(r, 0, iTurn, HzSunward.speedPercent()),
            " ".join(["%s:%s/%d" % (xy, tn(P(xy[0], xy[1]).getFeatureType(), "Feature")[11:], P(xy[0], xy[1]).getFeatureVariety()) for xy in (ST["M1"], ST["M2"], ST["A3"])])))
    except:
        fail("qlog")


if qlog not in TURN:
    TURN.append(qlog)
