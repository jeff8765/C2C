# P8 pictures, part b (a stage game, set PFX): the swarm on the new Sun in fog-sight (no unit near, the fields' sight
# only), then in sight (a unit put beside the ring), near and far; the Swarm tab at this resolution
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "wlib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w5lib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w6lib.py"), globals())
GC.getGame().setAIAutoPlay(0, 0)
CyInterface().setPausedPopups(True)
sun, c = sunPlots()
ST["sun"] = sun
ST["c"] = c
r = HzSunward._peek()
near = 0
for u in GC.getPlayer(0).units():
    if abs(u.getX() - c[0]) <= 16 and abs(u.getY() - c[1]) <= 16:
        near += 1
say("P8b %s: %s; team-0 units within 16 of the centre %d; extra sight flags %d" % (PFX, recS()[:160], near, CyMap().hzNumExtraSight()))
do(clean)
look(c[0], c[1], 0.45)
wait(4)
shot(PFX + "_fogsight_045", False)
look(c[0], c[1], 1.0)
wait(4)
shot(PFX + "_fogsight_far", False)
u = GC.getPlayer(0).initUnit(T("UNIT_HZ_SW_COLLECTOR_COHORT"), c[0] + 16, c[1], UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
look(c[0], c[1], 0.45)
wait(4)
shot(PFX + "_sight_045", False)
u.kill(False, -1)
do(tabTimed, PFX + "_tab")
wait(3)
shot(PFX + "_tab", False)
do(tabClose)
