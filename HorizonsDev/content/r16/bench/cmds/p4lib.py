# 16.1 bench part two, P4: records with content. Helpers (exec after wlib.py and w5lib.py).
# stack / snap after round 12's bench (content\r12\bench\runs\r12_D2_works.runB.py): real workers with MISSION_BUILD
# on the plot until it changes.
import SdToolKit


def snap(p):
    rv = 0
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            q = CyMap().plot(p.getX() + dx, p.getY() + dy)
            if q is not None and q.getX() >= 0:
                rv = rv * 4 + int(q.isNOfRiver()) * 2 + int(q.isWOfRiver())
    return (int(p.getPlotType()), p.getTerrainType(), p.getFeatureType(), p.getImprovementType(), rv)


def stack(sUnit, x, y, sBuild, nMax=150):
    p = P(x, y)
    b = T(sBuild)
    pl = GC.getPlayer(0)
    s0 = snap(p)
    ids = []
    n = 0
    while n < nMax:
        u = pl.initUnit(T(sUnit), x, y, UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
        ids.append(u.getID())
        n += 1
        u.getGroup().pushMission(MissionTypes.MISSION_BUILD, b, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, p, u)
        if snap(p) != s0:
            break
    for i in ids:
        u = pl.getUnit(i)
        if u is not None:
            u.kill(False, -1)
    return snap(p) != s0, n


def sites(sBuild, pred, cx, cy, r=7):
    b = T(sBuild)
    out = []
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            x = cx + dx
            y = cy + dy
            if not CyMap().isPlot(x, y) or (dx == 0 and dy == 0):
                continue
            q = P(x, y)
            if q.isCity() or q.isWater() or q.getNumUnits() > 0:
                continue
            if pred(q) and q.canBuild(b, 0, False):
                out.append((x, y))
    return out


def recDT():
    return SdToolKit.sdGetGlobal("Horizons", "deeptime")


def recWW():
    return SdToolKit.sdGetGlobal("Horizons", "worldwright")


def recSW():
    return SdToolKit.sdGetGlobal("Horizons", "sunward")


def dtLine():
    r = recDT()
    if not isinstance(r, dict):
        return "deeptime: %s" % str(r)[:80]
    return "deeptime: v %s ice %s ans %s lead %s q %d pulse %s ep %s base %d known %d fx %d hist %d" % (r.get("v"), r.get("ice"),
        r.get("ans"), r.get("lead"), len(r.get("q") or []), r.get("pulse") is not None and str(r["pulse"])[:60] or None,
        r.get("ep"), len(r.get("base") or {}), len(r.get("known") or {}), len(r.get("fx") or {}), len(r.get("hist") or []))


def wwLine():
    r = recWW()
    if not isinstance(r, dict):
        return "worldwright: %s" % str(r)[:80]
    w = r.get("w") or {}
    parts = []
    for k in w.keys():
        try:
            parts.append("%s:%d" % (k, len(w[k])))
        except:
            parts.append("%s:?" % k)
    return "worldwright: keys %s; w %s; sol %s" % (sorted(r.keys()), parts, str(r.get("sol"))[:80])


def swLine():
    r = recSW()
    if not isinstance(r, dict) or not r.get("v"):
        return "sunward: %s" % str(r)[:80]
    return "sunward: scan %s sun %d ring %d c %s fields %d q %d st %d places %s" % (r.get("scan"), len(r.get("sun") or []),
        len(r.get("ring") or []), r.get("c"), len(r.get("f") or {}), len(r.get("q") or {}), r.get("st"), r.get("n"))
