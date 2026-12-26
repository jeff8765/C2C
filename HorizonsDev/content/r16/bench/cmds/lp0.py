# LIVE LOAD PROOF (run lp1): the INSTALLED round 16, nothing staged, no constant changed. Every major player gets the
# technologies to column 188, AIs gold, the human meets everyone; per-turn cost log and rival log from turn 0.
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "wlib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w5lib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w6lib.py"), globals())
import CvAdvisorUtils
CvAdvisorUtils.cityAdvise = lambda c, p: None
NOYARD = 1
CyInterface().setPausedPopups(True)
GC.getGame().setAIAutoPlay(0, 1)
pl = GC.getPlayer(0)
if pl.getNumCities() == 0:
    sp0 = pl.getStartingPlot()
    pl.initCity(sp0.getX(), sp0.getY())
MAJ = [i for i in range(GC.getMAX_PC_PLAYERS()) if GC.getPlayer(i).isAlive() and not GC.getPlayer(i).isMinorCiv() and GC.getPlayer(i).getNumCities() + GC.getPlayer(i).getNumUnits() > 0]
nt = 0
for i in MAJ:
    nt += grant(i, 188)
    if i != 0:
        GC.getPlayer(i).changeGold(200000)
GC.getGame().setAIAutoPlay(0, 0)
calmGold()
t0 = GC.getTeam(GC.getPlayer(0).getTeam())
for i in MAJ:
    if i != 0:
        t0.meet(GC.getPlayer(i).getTeam(), False)
sun, c = sunPlots()
ST["sun"] = sun
ST["c"] = c
NEWS = globals().setdefault("NEWS", [])
if not getattr(HzSunward, "_benchTell", None):
    HzSunward._benchTell = HzSunward._tell
    def _tell2(i, text, *a):
        NEWS.append((GC.getGame().getGameTurn(), i, asc(text)[:110]))
        return HzSunward._benchTell(i, text, *a)
    HzSunward._tell = _tell2


def rivalTurn(iTurn):
    try:
        r = HzSunward._peek()
        if r is None:
            return
        by, tot = HzSunward._counts(r)
        ai = [(i, by.get(i, 0)) for i in MAJ if i != 0 and by.get(i, 0)]
        ks = [i for i in MAJ if GC.getTeam(GC.getPlayer(i).getTeam()).getBuildingCount(HzSunward._ids["key"]) > 0]
        news = [x for x in NEWS if x[0] == iTurn or x[0] == iTurn + 1]
        wappend("rival.log", "T %d | scan %s sd %s n %d total %d human %d | per AI %s | keystone %s | st %d stT %s | news %s" % (
            iTurn, r["scan"], r["sd"], r["n"], tot, by.get(0, 0), ai, ks, r["st"], r["stT"], news[:2]))
    except:
        wappend("rival.log", "T %d ERR %s" % (iTurn, traceback.format_exc().split("\n")[-2]))


hookCost()
TURN[:] = [fn for fn in TURN if getattr(fn, "__name__", "") not in ("rivalTurn",)] + [rivalTurn]
sleepAll(0)
D = HzSunward.D
say("LP SETUP: majors %s; techs %d; gate %d; Mastery %d; Sun %d plots centre %s; FEATURES_PER_TURN %d SCAN %d AI %s; met %s" % (
    MAJ, nt, GC.getTeam(0).isHasTech(T("TECH_HZ_SWARM_ORCHESTRATION")), GC.getGame().isVictoryValid(T("VICTORY_TOTAL")), len(sun), c,
    D.FEATURES_PER_TURN, D.SCAN_PER_TURN, (D.AI_LAG, D.AI_PERIOD, D.AI_GOLD_PERCENT, D.AI_MAX_SHARE, D.AI_TOTAL_SHARE),
    [t0.isHasMet(GC.getPlayer(i).getTeam()) for i in MAJ]))
