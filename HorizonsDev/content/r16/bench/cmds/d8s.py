# W8 / W9 run (background, Large): every major player knows the technologies to column 188 (Swarm Orchestration among
# them) from turn 0; AIs get gold; FEATURES_PER_TURN 12 in memory; per-turn cost log from turn 0 (scan turns included);
# per-turn rival log (fields per AI, gold paid, news lines to the human, Keystone holders).
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "wlib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w5lib.py"), globals())
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "w6lib.py"), globals())
import CvAdvisorUtils
CvAdvisorUtils.cityAdvise = lambda c, p: None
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
HzSunward.D.FEATURES_PER_TURN = 12
NEWS = globals().setdefault("NEWS", [])
if not getattr(HzSunward, "_benchTell", None):
    HzSunward._benchTell = HzSunward._tell
    def _tell2(i, text, *a):
        NEWS.append((GC.getGame().getGameTurn(), i, asc(text)[:80]))
        return HzSunward._benchTell(i, text, *a)
    HzSunward._tell = _tell2
GOLD0 = dict([(i, GC.getPlayer(i).getGold()) for i in MAJ])


def rivalTurn(iTurn):
    try:
        r = HzSunward._peek()
        if r is None:
            return
        by, tot = HzSunward._counts(r)
        ai = [(i, by.get(i, 0)) for i in MAJ if i != 0 and by.get(i, 0)]
        tk = dict([(i, (r["p"][i]["tk"], r["p"][i]["ai"])) for i in r["p"].keys() if i != 0])
        ks = [i for i in MAJ if GC.getTeam(GC.getPlayer(i).getTeam()).getBuildingCount(HzSunward._ids["key"]) > 0]
        nAI = 0
        for i, n in ai:
            nAI += n
        news = [x for x in NEWS if x[0] == iTurn or x[0] == iTurn + 1]
        wappend("rival.log", "T %d | n %d total %d human %d AI %d (max one AI %d) | per AI %s | tk/last %s | keystone %s | news this turn %d %s | st %d" % (
            iTurn, r["n"], tot, by.get(0, 0), nAI, max([0] + [n for i, n in ai]), ai, tk, ks, len(news), news[:2], r["st"]))
    except:
        wappend("rival.log", "T %d ERR %s" % (iTurn, traceback.format_exc().split("\n")[-2]))


hookCost()
TURN[:] = [fn for fn in TURN if getattr(fn, "__name__", "") not in ("rivalTurn",)] + [rivalTurn]
sleepAll(0)
say("D8 SETUP: majors %s; techs %d; human gate %d; Mastery %d; gold %s" % (MAJ, nt, GC.getTeam(0).isHasTech(T("TECH_HZ_SWARM_ORCHESTRATION")),
    GC.getGame().isVictoryValid(T("VICTORY_TOTAL")), GOLD0))
autoplay(32)
