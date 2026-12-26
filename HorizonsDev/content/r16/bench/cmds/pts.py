M = GC.getMap()
out = []
for (x, y) in ((0, 82), (82, 82), (117, 82), (158, 82), (163, 82), (164, 82), (175, 82), (187, 82)):
    p = M.plot(x, y)
    pt = p.getPoint()
    out.append(((x, y), int(pt.x), int(pt.y), p.getTerrainType(), p.isRevealed(0, False)))
say("POINTS %s; viewport? %s" % (out, [m for m in dir(M) if m.lower().find('view') >= 0 or m.lower().find('wrap') >= 0]))
say("WRAP x %d y %d" % (M.isWrapX(), M.isWrapY()))
