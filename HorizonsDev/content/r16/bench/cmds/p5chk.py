# P5: a new v5 game - its corner against HzSolLayout.Room (the shared rule), the starts, HzGrow's record (P5TAG)
import HzSolLayout as L
import SdToolKit
M = GC.getMap()
W = M.getGridWidth()
H = M.getGridHeight()
opts = [int(M.getCustomMapOption(i)) for i in range(M.getNumCustomMapOptions())]
lines = ["%s: grid %d x %d, options %s, turn %d" % (P5TAG, W, H, opts, GC.getGame().getGameTurn())]


def tset(pred):
    out = {}
    for i in range(M.numPlots()):
        p = M.plotByIndex(i)
        if pred(GC.getTerrainInfo(p.getTerrainType()).getType()):
            out[(p.getX(), p.getY())] = 1
    return out


sun = tset(lambda t: t == "TERRAIN_SUN")
mer = tset(lambda t: t == "TERRAIN_MERCURY")
ven = tset(lambda t: t.find("VENUS") >= 0)
if W > H:
    room = L.Room(H, W - H, opts[0])
    want = {"SUN": {}, "MERCURY": {}, "VENUS": {}}
    for i, b in room.body.items():
        if b in want:
            want[b][(i % W, i // W)] = 1
    for (nm, have) in (("SUN", sun), ("MERCURY", mer), ("VENUS", ven)):
        w = want[nm]
        lines.append("%s: map %d plots, rule %d; only map %d, only rule %d" % (nm, len(have), len(w),
            len([k for k in have if k not in w]), len([k for k in w if k not in have])))
    cx = sum([x for (x, y) in sun.keys()]) / float(max(1, len(sun)))
    cy = sum([y for (x, y) in sun.keys()]) / float(max(1, len(sun)))
    lines.append("Sun centre of mass (%.1f, %.1f)" % (cx, cy))
else:
    lines.append("square map (no Sun room): Sun %d plots, Mercury %d, Venus %d" % (len(sun), len(mer), len(ven)))
SPACE = ("SOLAR_SYSTEM", "SUN", "MERCURY", "VENUS", "MOON", "MARS", "TRANSNEPTUNIAN", "ASTEROID", "KUIPER", "JUPITER",
         "SATURN", "URANUS", "NEPTUNE", "CERES", "LUNAR", "PLUTO", "CISLUNAR", "OORT", "IO", "EUROPA", "GANYMEDE", "CALLISTO", "TITAN")
bad = []
n = 0
for ip in range(GC.getMAX_PC_PLAYERS()):
    pp = GC.getPlayer(ip)
    if not pp.isAlive():
        continue
    sp = pp.getStartingPlot()
    if sp is None or sp.getX() < 0:
        bad.append((ip, "no start"))
        continue
    n += 1
    t = GC.getTerrainInfo(sp.getTerrainType()).getType()
    if sp.isWater() or [s for s in SPACE if t.find(s) >= 0] or sp.getX() >= H:
        bad.append((ip, sp.getX(), sp.getY(), t))
lines.append("starts: %d players, bad %d %s" % (n, len(bad), bad[:5]))
sr = SdToolKit.sdGetGlobal("Horizons", "sunroom")
lines.append("HzGrow record: %s" % (isinstance(sr, dict) and dict([(k, sr[k]) for k in sr.keys() if k != "log"]) or sr))
for l in lines:
    say(l)
