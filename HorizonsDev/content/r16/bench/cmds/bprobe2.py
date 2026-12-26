# patch 16.1 bench: why were the strip's resources refused? canHaveBonus per old-space bonus type on old and new plots
M = GC.getMap()
W = M.getGridWidth()
H = M.getGridHeight()
spaceT = {}
for n in ("TERRAIN_INNER_SOLAR_SYSTEM", "TERRAIN_OUTER_SOLAR_SYSTEM", "TERRAIN_TRANSNEPTUNIAN_SPACE", "TERRAIN_ASTEROID_SURFACE", "TERRAIN_KUIPER_BELT_OBJECT"):
    spaceT[GC.getInfoTypeForString(n)] = n
old = {}
for y in range(H):
    for x in range(164):
        p = M.plot(x, y)
        b = p.getBonusType(-1)
        if b >= 0 and p.getTerrainType() in spaceT:
            k = (b, p.getTerrainType(), p.getFeatureType())
            old[k] = old.get(k, 0) + 1
keys = old.keys()
keys.sort()
out = []
for k in keys:
    (b, t, f) = k
    nTried = 0
    nOk = 0
    nOkOld = 0
    nTriedOld = 0
    for y in range(H):
        for x in range(164, W):
            p = M.plot(x, y)
            if p.getTerrainType() == t and p.getFeatureType() == f and p.getBonusType(-1) == -1:
                nTried += 1
                if p.canHaveBonus(b, False):
                    nOk += 1
        for x in range(0, 164):
            p = M.plot(x, y)
            if p.getTerrainType() == t and p.getFeatureType() == f and p.getBonusType(-1) == -1:
                nTriedOld += 1
                if p.canHaveBonus(b, False):
                    nOkOld += 1
    fn = "-"
    if f >= 0:
        fn = GC.getFeatureInfo(f).getType()
    out.append("%s on %s / %s: old %d; strip ok %d of %d; old-side empty plots ok %d of %d" % (
        GC.getBonusInfo(b).getType(), spaceT[t], fn, old[k], nOk, nTried, nOkOld, nTriedOld))
_f = os.path.join(os.path.dirname(os.path.dirname(cfg["scenario"])), "grow", "dumps161", "bprobe_s2c.txt")
fo = open(_f, "w")
for l in out:
    fo.write(l + "\n")
fo.close()
for l in out:
    say(l)

