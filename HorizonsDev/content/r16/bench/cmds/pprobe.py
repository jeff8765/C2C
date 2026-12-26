# patch 16.1 bench: plot properties behind canHaveBonus, old side vs strip
M = GC.getMap()
for (x, y) in ((150, 20), (163, 20), (164, 20), (175, 20), (186, 20), (150, 140), (180, 140)):
    p = M.plot(x, y)
    s = "(%d,%d) %s" % (x, y, GC.getTerrainInfo(p.getTerrainType()).getType())
    for nm in ("isPotentialCityWork", "getLatitude", "isFlatlands", "isHills", "isCoastal", "isRiverSide", "getArea", "isWater"):
        try:
            s += " %s=%s" % (nm, getattr(p, nm)())
        except:
            s += " %s=ERR" % nm
    try:
        s += " areaTiles=%d" % p.area().getNumTiles()
    except:
        s += " areaTiles=ERR"
    for nm in ("getMapCategories", "getMapType", "isMapCategoryType"):
        if hasattr(p, nm):
            try:
                s += " %s=%s" % (nm, str(getattr(p, nm)()))
            except:
                s += " %s=ERR(args?)" % nm
    say(s)
