# P4 set-up, turn 0 (rebuilt18, round 16 as installed, v4 Ice Age Giant game): capital, techs to column 188, the
# climate answer Living, two Earthworks (Cut and Fill = plot key, Dig Channel = edge key) by real stacked workers
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "wlib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w5lib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "p4lib.py"), globals())
G = GC.getGame()
say("options: map %d x %d, custom %s, NO_EVENTS %d" % (CyMap().getGridWidth(), CyMap().getGridHeight(),
    [int(CyMap().getCustomMapOption(i)) for i in range(CyMap().getNumCustomMapOptions())], G.isOption(GameOptionTypes.GAMEOPTION_NO_EVENTS)))
say("at start " + dtLine())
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
G.setAIAutoPlay(0, 0)
say("capital %s at (%d, %d); techs granted %d" % (asc(cap.getName()), cap.getX(), cap.getY(), n))
# the climate question: answered Living in the record (the bench cannot answer the event popup; under autoplay the
# AI might choose Still, which would stop every change)
r = recDT()
if isinstance(r, dict) and r.get("v"):
    r["ans"] = 0
    SdToolKit.sdSetGlobal("Horizons", "deeptime", r)
    import HzDeepTime
    HzDeepTime.resetCaches()
say("after grant " + dtLine())
# Earthworks
cx = cap.getX()
cy = cap.getY()
lv = sites("BUILD_HZ_CUT_AND_FILL", lambda q: q.isHills(), cx, cy)
ch = sites("BUILD_HZ_DIG_CHANNEL", lambda q: q.findRiverChannelEdge()[0] >= 0, cx, cy)
say("sites: cut and fill %d %s; dig channel %d %s" % (len(lv), lv[:3], len(ch), ch[:3]))
done = []
for (sB, lst) in (("BUILD_HZ_CUT_AND_FILL", lv), ("BUILD_HZ_DIG_CHANNEL", ch)):
    for xy in lst[:2]:
        ok, nU = stack("UNIT_WORKER_MODERN", xy[0], xy[1], sB)
        done.append((sB[9:], xy, ok, nU))
say("works: %s" % done)
say(wwLine())
say(swLine())
ST["P4"] = {"lv": lv[:2], "ch": ch[:2], "works": done}
