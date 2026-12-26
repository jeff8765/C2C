# patch 16.1 bench B10 / B11 part 1 (before End Turn)
M = GC.getMap()
iTeam = GC.getPlayer(0).getTeam()
p = M.plot(170, 70)
say("B10 (170,70) %s visible before %s revealed %s" % (GC.getTerrainInfo(p.getTerrainType()).getType(), p.isVisible(iTeam, False), p.isRevealed(iTeam, False)))
r1 = p.hzSetExtraSight(iTeam, True)
r2 = p.hzSetExtraSight(iTeam, True)
say("B10 set -> %s, again -> %s, hzNumExtraSight %d, hzHasExtraSight %s, visible now %s" % (r1, r2, M.hzNumExtraSight(), p.hzHasExtraSight(iTeam), p.isVisible(iTeam, False)))
# B11: an unseen plot elsewhere in the strip
q = None
for y in range(0, 164, 3):
    for x in range(186, 164, -1):
        c = M.plot(x, y)
        if not c.isVisible(iTeam, False) and not c.hzHasExtraSight(iTeam) and abs(x - 170) + abs(y - 70) > 20:
            q = (x, y)
            break
    if q:
        break
FOGQ = q
c = M.plot(q[0], q[1])
v0 = c.isVisible(iTeam, False)
c.changeVisibilityCount(iTeam, 1, -1, True)
say("B11 %s visible before %s, after changeVisibilityCount(+1) %s" % (str(q), v0, c.isVisible(iTeam, False)))
f = open(os.path.join(os.path.dirname(os.path.dirname(cfg["scenario"])), "grow", "dumps161", "fogq.txt"), "w")
f.write("%d %d\n" % q)
f.close()
