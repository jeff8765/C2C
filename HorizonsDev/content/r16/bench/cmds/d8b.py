GC.getGame().setAIAutoPlay(0, 0)
t0 = GC.getTeam(GC.getPlayer(0).getTeam())
for i in MAJ:
    if i != 0:
        t0.meet(GC.getPlayer(i).getTeam(), False)
GL = globals().setdefault("GL", {})


def goldTurn(iTurn):
    try:
        r = HzSunward._peek()
        by = HzSunward._counts(r)[0]
        line = []
        for i in (1, 2, 3):
            g = GC.getPlayer(i).getGold()
            f = by.get(i, 0)
            if GL.has_key(i):
                line.append("%d: gold %+d fields %+d" % (i, g - GL[i][0], f - GL[i][1]))
            GL[i] = (g, f)
        wappend("gold.log", "T %d | %s" % (iTurn, "; ".join(line)))
    except:
        wappend("gold.log", "T %d ERR %s" % (iTurn, traceback.format_exc().split("\n")[-2]))


TURN[:] = [fn for fn in TURN if getattr(fn, "__name__", "") != "goldTurn"] + [goldTurn]
say("met %s; cost per AI field %d; flog ai %s" % ([t0.isHasMet(GC.getPlayer(i).getTeam()) for i in MAJ], HzSunward.sp(HzSunward.D.COHORT_COST * HzSunward.D.AI_GOLD_PERCENT // 100, GC.getGameSpeedInfo(GC.getGame().getGameSpeedType()).getSpeedPercent()), [(t, p) for (t, p, i, k) in HzSunward.fieldLog if k == "ai"][:20]))
autoplay(14)
