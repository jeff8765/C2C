# GROW load test pictures (set PFX before): the Sun, the old east edge, the strip (if the grid is wider than 164,
# with and without a debug reveal), one Earth city, the first sign. The minimap is in every frame.
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "wlib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w6lib.py"), globals())
GC.getGame().setAIAutoPlay(0, 0)
CyInterface().setPausedPopups(True)
sun, c = sunPlots()
M = GC.getMap()
W = M.getGridWidth()
cap = GC.getPlayer(0).getCapitalCity()
sg = None
try:
    E = CyEngine()
    if E.getNumSigns() > 0:
        sp = E.getSignByIndex(0).getPlot()
        sg = (sp.getX(), sp.getY())
except:
    pass
say("GPIC %s: grid %d, Sun %d plots centre %s, capital %s, first sign %s" % (PFX, W, len(sun), c, (cap.getX(), cap.getY()), sg))
do(clean)
look(c[0], c[1], 0.45)
wait(4)
shot(PFX + "_sun", False)
look(158, 82, 0.45)
wait(4)
shot(PFX + "_edge", False)
if W > 164:
    look(175, 82, 0.45)
    wait(4)
    shot(PFX + "_strip", False)
    do(dbg, True)
    wait(4)
    shot(PFX + "_strip_dbg", False)
    look(163, 40, 0.45)
    wait(4)
    shot(PFX + "_seam_dbg", False)
    do(dbg, False)
look(cap.getX(), cap.getY(), 0.3)
wait(4)
shot(PFX + "_city", False)
if sg:
    look(sg[0], sg[1], 0.3)
    wait(4)
    shot(PFX + "_sign", False)
