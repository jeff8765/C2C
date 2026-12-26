# patch 16.1 bench B10 / B11 part 2 (after End Turn): FOGSTEP = 'after' | 'off'
M = GC.getMap()
iTeam = GC.getPlayer(0).getTeam()
p = M.plot(170, 70)
q = tuple(map(int, open(os.path.join(os.path.dirname(os.path.dirname(cfg["scenario"])), "grow", "dumps161", "fogq.txt")).read().split()))
c = M.plot(q[0], q[1])
if FOGSTEP == "after":
    say("B10 after End Turn (turn %d): (170,70) visible %s, extra %s, hzNumExtraSight %d" % (GC.getGame().getGameTurn(), p.isVisible(iTeam, False), p.hzHasExtraSight(iTeam), M.hzNumExtraSight()))
    say("B11 after End Turn: %s visible %s" % (str(q), c.isVisible(iTeam, False)))
else:
    r = p.hzSetExtraSight(iTeam, False)
    say("B10 off -> %s: (170,70) visible %s, hzNumExtraSight %d" % (r, p.isVisible(iTeam, False), M.hzNumExtraSight()))
    r = p.hzSetExtraSight(iTeam, True)
    say("B10 on again for the save -> %s, hzNumExtraSight %d" % (r, M.hzNumExtraSight()))
