# P4: why no Earthworks site? hills / river plots near the capital and their canBuild answers; then the works
cap = capital()
cx = cap.getX()
cy = cap.getY()
nH = 0
nR = 0
res = {}
for (sB, pred) in (("BUILD_HZ_CUT_AND_FILL", lambda q: q.isHills()), ("BUILD_HZ_DIG_CHANNEL", lambda q: q.findRiverChannelEdge()[0] >= 0),
                   ("BUILD_HZ_LAND_FILL", lambda q: 1), ("BUILD_HZ_BARGE_CANAL", lambda q: 1)):
    b = T(sB)
    cand = 0
    ok = []
    own = 0
    for dx in range(-15, 16):
        for dy in range(-15, 16):
            x = cx + dx
            y = cy + dy
            if not CyMap().isPlot(x, y):
                continue
            q = P(x, y)
            if q.isCity() or not pred(q):
                continue
            cand += 1
            if q.getOwner() == 0:
                own += 1
            if q.canBuild(b, 0, False) and q.getNumUnits() == 0:
                ok.append((x, y, q.getOwner()))
    res[sB] = (cand, own, len(ok), ok[:4])
for k in res.keys():
    say("%s: candidates %d (owned by 0: %d), canBuild %d %s" % (k[9:], res[k][0], res[k][1], res[k][2], res[k][3]))
try:
    import HzWorldwright
    say("worldwright config builds %d" % len(HzWorldwright._config()["builds"]))
except:
    say("config ERR " + traceback.format_exc().split("\n")[-2])
