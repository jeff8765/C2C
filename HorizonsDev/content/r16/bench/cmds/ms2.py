iMS = GC.getInfoTypeForString("IMPROVEMENT_HZ_MIRROR_SWARM")
M = GC.getMap()
MS = []
for (j, a, b, c) in ST["ms"]:
    q = M.plotByIndex(j)
    q.setImprovementType(iMS)
    MS.append((j, q.getImprovementType(), q.getFeatureType(), q.getOwner()))
ST["ms"] = MS
r = HzSunward._peek()
say("MS2 at turn %d: %s; record t0 %s old %s scan %s sd %s n %s" % (GC.getGame().getGameTurn(), MS, r and r["t0"], r and r["old"], r and r["scan"], r and r["sd"], r and r["n"]))
