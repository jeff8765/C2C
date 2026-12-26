GC.getGame().setAIAutoPlay(0, 0)
HzSunward.D.AI_TOTAL_SHARE = 100
HzSunward.D.AI_MAX_SHARE = 7
iTrig = T("EVENTTRIGGER_HZ_DS_EPILOGUE")


def epiTurn(iTurn):
    try:
        p0 = GC.getPlayer(0)
        r = HzSunward._peek()
        wappend("epi.log", "T %d | trigger fired %d | coord %d keystone %d (AI teams with Keystone %d) | st %d | countdown %d" % (iTurn,
            p0.isTriggerFired(iTrig), GC.getTeam(0).getBuildingCount(T("BUILDING_DYSON_SWARM_COORDINATOR")),
            GC.getTeam(0).getBuildingCount(T("BUILDING_HZ_SW_KEYSTONE")),
            len([i for i in MAJ if i != 0 and GC.getTeam(GC.getPlayer(i).getTeam()).getBuildingCount(T("BUILDING_HZ_SW_KEYSTONE")) > 0]),
            r["st"], GC.getTeam(0).getVictoryCountdown(T("VICTORY_DYSON_SWARM"))))
    except:
        wappend("epi.log", "T %d ERR %s" % (iTurn, traceback.format_exc().split("\n")[-2]))


TURN[:] = [fn for fn in TURN if getattr(fn, "__name__", "") != "epiTurn"] + [epiTurn]
say("per-AI cap test: AI_TOTAL_SHARE 100, AI_MAX_SHARE 7 (= at most 6 of 97), AI_PERIOD 1, from turn %d; trigger %d" % (GC.getGame().getGameTurn(), iTrig))
autoplay(5)
