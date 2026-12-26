# P4: borders for the capital (culture), then the two Earthworks by stacked real workers
cap = capital()
cap.changeCulture(0, 200000, True)
cx = cap.getX()
cy = cap.getY()
nOwn = 0
for dx in range(-9, 10):
    for dy in range(-9, 10):
        if CyMap().isPlot(cx + dx, cy + dy) and P(cx + dx, cy + dy).getOwner() == 0:
            nOwn += 1
lv = sites("BUILD_HZ_CUT_AND_FILL", lambda q: q.isHills(), cx, cy, 9)
ch = sites("BUILD_HZ_DIG_CHANNEL", lambda q: q.findRiverChannelEdge()[0] >= 0, cx, cy, 9)
say("culture %d, owned plots within 9: %d; sites: cut and fill %d %s; dig channel %d %s" % (cap.getCulture(0), nOwn, len(lv), lv[:3], len(ch), ch[:3]))
done = []
for (sB, lst) in (("BUILD_HZ_CUT_AND_FILL", lv), ("BUILD_HZ_DIG_CHANNEL", ch)):
    for xy in lst[:2]:
        ok, nU = stack("UNIT_WORKER_MODERN", xy[0], xy[1], sB)
        done.append((sB[9:], xy, ok, nU))
say("works: %s" % done)
say(wwLine())
ST["P4"] = {"lv": lv[:2], "ch": ch[:2], "works": done}
