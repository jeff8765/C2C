# helpers for W3-W5 (exec once into the driver's namespace)
import HzSunward
import HzSunwardData
D16 = HzSunwardData
EV = []
WATCH = {}		# name -> list of plot (x, y) whose feature / variety / improvement must never change
WLOG = []


def evUnitBuildImp(argsList):
    try:
        if argsList[2]:
            EV.append(("bimp", GC.getGame().getGameTurn(), tn(argsList[1], "Build"), argsList[0].getX(), argsList[0].getY()))
    except:
        pass


def evUnitBuilt(argsList):
    try:
        u = argsList[1]
        EV.append(("built", GC.getGame().getGameTurn(), tn(u.getUnitType(), "Unit"), argsList[0].getName()))
    except:
        pass


def hookEvents():
    import CvEventInterface
    em = CvEventInterface.getEventManager()
    if not ST.get("evhooked"):
        em.addEventHandler("unitBuildImprovement", evUnitBuildImp)
        em.addEventHandler("unitBuilt", evUnitBuilt)
        ST["evhooked"] = 1


def ids():
    HzSunward._resolve()
    return HzSunward._ids


def sunTerr():
    return ids()["sun"]


def ringTerr():
    return ids()["ring"]


def FT(k):
    return ids()["F"][k]


def sunPlots():
    """(list of (x, y) Sun plots, centre) from the map itself"""
    M = CyMap()
    out = []
    s = sunTerr()
    for i in xrange(M.numPlots()):
        p = M.plotByIndex(i)
        if p.getTerrainType() == s:
            out.append((p.getX(), p.getY()))
    sx = 0
    sy = 0
    for x, y in out:
        sx += x
        sy += y
    n = max(1, len(out))
    return out, (sx // n, sy // n)


def cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def distSun(xy, sun):
    best = 999
    for s in sun:
        d = cheb(xy, s)
        if d < best:
            best = d
    return best


def pstate(x, y):
    p = P(x, y)
    return (p.getFeatureType(), p.getFeatureVariety(), p.getImprovementType(), p.getOwner(), int(p.isCity()))


def pS(x, y):
    p = P(x, y)
    return "(%d,%d) %s/%d imp %s owner %d city %d terr %s" % (x, y, tn(p.getFeatureType(), "Feature"),
        p.getFeatureVariety(), tn(p.getImprovementType(), "Improvement"), p.getOwner(), int(p.isCity()),
        tn(p.getTerrainType(), "Terrain"))


def nine(x, y):
    out = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if CyMap().isPlot(x + dx, y + dy):
                out.append((x + dx, y + dy))
    return out


def watch(name, plots):
    WATCH[name] = dict([(xy, pstate(xy[0], xy[1])) for xy in plots])


def checkWatch(tag=""):
    bad = []
    for name, d in WATCH.items():
        for xy, s0 in d.items():
            s = pstate(xy[0], xy[1])
            if s[:3] != s0[:3]:
                bad.append("%s %s %s -> %s" % (name, xy, s0, s))
    if bad:
        note("WATCH CHANGED %s %s" % (tag, bad))
    return bad


def recS():
    r = HzSunward._peek()
    if r is None:
        return "no record"
    by, n = HzSunward._counts(r)
    return "scan %d sd %d seed %d n %d fields %d by %s st %d stT %s lk %d key %d q %d parts %s" % (r["scan"], r["sd"],
        r["seed"], r["n"], n, by, r["st"], r["stT"], r["lk"], r["key"], len(r["q"]),
        dict([(k, dict([(kk, v.get(kk)) for kk in ("m", "d", "mk", "cap", "tk", "ff", "fd", "sm", "ks", "off", "chg")]))
            for k, v in r["p"].items()]))


def ringPlaces():
    r = HzSunward._peek()
    return [HzSunward._xy(i) for i in r["ring"]]


def turnLog(iTurn):
    try:
        bad = checkWatch("turn %d" % iTurn)
        st = HzSunward.STATS
        line = "TURN %d %s | stats %s | watch bad %d | ev %d" % (iTurn, recS(), dict([(k, (v[0], round(v[1], 1), round(v[2], 1))) for k, v in st.items()]), len(bad), len(EV))
        wappend("turns.log", line)
        note(line[:600])
    except:
        fail("turnLog")


def autoplay(n):
    GC.getGame().setAIAutoPlay(0, n)
    note("AUTOPLAY %d from turn %d" % (n, GC.getGame().getGameTurn()))


def cohortAt(x, y, sUnit="UNIT_HZ_SW_COLLECTOR_COHORT", iPlayer=0):
    return GC.getPlayer(iPlayer).initUnit(T(sUnit), x, y, UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)


def order(u, sBuild, x, y):
    p = P(x, y)
    u.getGroup().pushMission(MissionTypes.MISSION_BUILD, T(sBuild), -1, 0, False, True, MissionAITypes.NO_MISSIONAI, p, u)


def alive(u, iPlayer=0):
    try:
        i = u.getID()
    except:
        return False
    for w in GC.getPlayer(iPlayer).units():
        if w.getID() == i:
            return True
    return False


def capital():
    return GC.getPlayer(0).getCapitalCity()


def has(c, s):
    return int(c.hasBuilding(T(s)))


def markers(c):
    out = []
    for b in xrange(GC.getNumBuildingInfos()):
        t = GC.getBuildingInfo(b).getType()
        if t.startswith("BUILDING_HZ_SW_") and c.hasBuilding(b):
            out.append(t[15:])
    return out
