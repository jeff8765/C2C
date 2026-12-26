# W6 setup (run w6a, foreground 1920 x 1080, Large): capital (population 115, Worldship Yard), technologies to column
# 188 under autoplay (no era popups), popups paused; the round-15 Depart mission tried for real (DV's isPossible:
# the city keeps 100 citizens after the 10 leave)
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "wlib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w5lib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w6lib.py"), globals())
CyInterface().setPausedPopups(True)
GC.getGame().setAIAutoPlay(0, 1)
pl = GC.getPlayer(0)
if pl.getNumCities() == 0:
    sp0 = pl.getStartingPlot()
    pl.initCity(sp0.getX(), sp0.getY())
cap = capital()
n = grant(0, 188)
calmGold()
if not globals().get("NOYARD"):
    cap.changeHasBuilding(T("BUILDING_HZ_WORLDSHIP_YARD"), True)
    cap.setPopulation(115)
sun, c = sunPlots()
ST["sun"] = sun
ST["c"] = c
GC.getGame().setAIAutoPlay(0, 0)
say("W6 SETUP: capital %s %s pop %d; techs %d; Sun %d plots centre %s; Mastery valid %d; save methods %s" % (asc(cap.getName()),
    (cap.getX(), cap.getY()), cap.getPopulation(), n, len(sun), c, GC.getGame().isVictoryValid(T("VICTORY_TOTAL")),
    [m for m in dir(GC.getGame()) if m.lower().find("save") >= 0]))
TURN[:] = [fn for fn in TURN if getattr(fn, "__name__", "") not in ("turnLog", "w5turn")] + [turnLog, w5turn]
sleepAll(0)
