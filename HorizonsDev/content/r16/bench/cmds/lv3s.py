# P6 set-up (the P5 Giant v5 game at turn 10, rebuilt19b + stage): techs to column 188 for the human and three AIs
# (rivals), capital, the per-turn logs (turns.log, w5.log, cost.log in the run's folder)
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "wlib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w5lib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w6lib.py"), globals())
G = GC.getGame()
CyInterface().setPausedPopups(True)
G.setAIAutoPlay(0, 1)
pl = GC.getPlayer(0)
if pl.getNumCities() == 0:
    sp0 = pl.getStartingPlot()
    pl.initCity(sp0.getX(), sp0.getY())
cap = capital()
n = grant(0, 188)
calmGold()
cap.setPopulation(30)
cap.changeHasBuilding(T("BUILDING_HZ_WORLDSHIP_YARD"), True)
ais = []
for ip in range(1, GC.getMAX_PC_PLAYERS()):
    pp = GC.getPlayer(ip)
    if pp.isAlive() and not pp.isHuman() and pp.getNumCities() > 0 and not pp.isNPC():
        ais.append(ip)
    if len(ais) >= 3:
        break
ais = []
for ip in ais:
    grant(ip, 188)
    GC.getPlayer(ip).changeGold(200000)
G.setAIAutoPlay(0, 0)
sun, c = sunPlots()
ST["sun"] = sun
ST["c"] = c
ST["ais"] = ais
hookCost()
TURN[:] = [fn for fn in TURN if getattr(fn, "__name__", "") not in ("turnLog", "w5turn", "costTurn")] + [turnLog, w5turn, costTurn]
sleepAll(0)
say("P6 SETUP: grid %d x %d; capital %s %s; techs %d; rival AIs %s; Sun %d plots centre %s; NO_EVENTS %d" % (CyMap().getGridWidth(),
    CyMap().getGridHeight(), asc(cap.getName()), (cap.getX(), cap.getY()), n, ais, len(sun), c, G.isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS)))
say(recS())
