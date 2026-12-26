execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "wlib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w5lib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w6lib.py"), globals())
CyInterface().setPausedPopups(True)
GC.getGame().setAIAutoPlay(0, 0)
pl = GC.getPlayer(0)
if pl.getNumCities() == 0:
    sp0 = pl.getStartingPlot()
    pl.initCity(sp0.getX(), sp0.getY())
n = grant(0, 188)
calmGold()
NEWS = globals().setdefault("NEWS", [])
if not getattr(HzSunward, "_benchTell", None):
    HzSunward._benchTell = HzSunward._tell
    def _tell2(i, text, *a):
        NEWS.append((GC.getGame().getGameTurn(), i, asc(text)[:120]))
        return HzSunward._benchTell(i, text, *a)
    HzSunward._tell = _tell2
iC = T("BUILDING_DYSON_SWARM_COORDINATOR")
iK = T("BUILDING_HZ_SW_KEYSTONE")


def gTurn(iTurn):
    try:
        r = HzSunward._peek()
        wappend("g.log", "T %d | record %s scan %s n %s | Coordinator %d Keystone %d | news %s | %s" % (iTurn, r is not None, r and r["scan"], r and r["n"],
            GC.getTeam(0).getBuildingCount(iC), GC.getTeam(0).getBuildingCount(iK), NEWS[-1:], " || ".join(HzSunward.report())[:200]))
    except:
        wappend("g.log", "T %d ERR %s" % (iTurn, traceback.format_exc().split("\n")[-2]))


TURN[:] = [fn for fn in TURN if getattr(fn, "__name__", "") != "gTurn"] + [gTurn]
say("G SETUP: map %s, techs %d, Sun plots %d" % (CyMap().getMapScriptName(), n, len(sunPlots()[0])))
autoplay(6)
