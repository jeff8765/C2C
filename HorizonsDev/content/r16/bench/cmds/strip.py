# 16.1 bench sitting 2 (decision 40 item 3): the strip x >= 164 against the old side, per (terrain, feature, bonus)
# set STRIPTAG first. Writes grow\dumps161\strip_<STRIPTAG>.txt
M = GC.getMap()
W = M.getGridWidth()
H = M.getGridHeight()
NY = 3  # food, production, commerce
nPCW = 0
nNew = 0
yNew = {}
yOld = {}
sdNew = {}
sdOld = {}
bonusStrip = []
for y in range(H):
    for x in range(W):
        p = M.plot(x, y)
        key = (p.getTerrainType(), p.getFeatureType(), p.getBonusType(-1))
        ys = tuple([p.getYield(i) for i in range(NY)])
        sd = -1  # getMinOriginalStartDist is not exported to Python: see the GROW derived line
        if x >= 164:
            nNew += 1
            if p.isPotentialCityWork():
                nPCW += 1
            yNew.setdefault(key, {})
            yNew[key][ys] = yNew[key].get(ys, 0) + 1
            sdNew.setdefault(p.getArea(), [0, 0])
            sdNew[p.getArea()][0] += 1
            if sd >= 0:
                sdNew[p.getArea()][1] += 1
            if key[2] >= 0:
                bonusStrip.append((x, y, GC.getBonusInfo(key[2]).getType(), GC.getTerrainInfo(key[0]).getType(), ys))
        else:
            yOld.setdefault(key, {})
            yOld[key][ys] = yOld[key].get(ys, 0) + 1
            sdOld.setdefault(p.getArea(), [0, 0])
            sdOld[p.getArea()][0] += 1
            if sd >= 0:
                sdOld[p.getArea()][1] += 1
lines = []
lines.append("grid %d x %d, turn %d: potential city work on %d of %d strip plots" % (W, H, GC.getGame().getGameTurn(), nPCW, nNew))
nSame = 0
nDiff = 0
nNoRef = 0
nZero = 0
for key in yNew.keys():
    tn = GC.getTerrainInfo(key[0]).getType()
    fn = "-"
    if key[1] >= 0:
        fn = GC.getFeatureInfo(key[1]).getType()
    bn = "-"
    if key[2] >= 0:
        bn = GC.getBonusInfo(key[2]).getType()
    n = 0
    for v in yNew[key].values():
        n += v
    for ys in yNew[key].keys():
        if ys == (0, 0, 0):
            nZero += yNew[key][ys]
    ref = yOld.get(key)
    if ref is None:
        nNoRef += n
        verdict = "no old-side plot of this kind"
    elif yNew[key].keys() == ref.keys() or [k for k in yNew[key].keys() if not ref.has_key(k)] == []:
        nSame += n
        verdict = "yields as on the old side"
    else:
        nDiff += n
        verdict = "DIFFERENT from the old side"
    lines.append("Y %s / %s / %s: %d plots, strip %s, old %s -> %s" % (tn, fn, bn, n, str(yNew[key]), str(ref), verdict))
lines.append("yields: %d strip plots as on the old side, %d different, %d with no old-side reference; %d strip plots with yield (0,0,0)" % (nSame, nDiff, nNoRef, nZero))
for a in []:
    lines.append("start distance, area %d: strip %d of %d plots >= 0; old side %s" % (a, sdNew[a][1], sdNew[a][0], str(sdOld.get(a))))
lines.append("resources in the strip: %d" % len(bonusStrip))
for b in bonusStrip:
    lines.append("B (%d, %d) %s on %s, yields %s" % b)
_f = os.path.join(os.path.dirname(os.path.dirname(cfg["scenario"])), "grow", "dumps161", "strip_%s.txt" % STRIPTAG)
fo = open(_f, "w")
for l in lines:
    fo.write(l + "\n")
fo.close()
say("STRIP %s: %s" % (STRIPTAG, lines[0]))
for l in lines:
    if l.startswith("yields") or l.startswith("start") or l.startswith("resources"):
        say("  " + l)
