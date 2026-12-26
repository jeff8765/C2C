GC.getGame().setAIAutoPlay(0, 0)
say("pop now %d" % capital().getPopulation())


def keepPop(iTurn):
    c = capital()
    if c.getPopulation() < 110:
        c.setPopulation(110)


keepPop(0)
TURN[:] = [keepPop] + [fn for fn in TURN if getattr(fn, "__name__", "") != "keepPop"]
say("active again %s" % capital().isActiveBuilding(iC))
autoplay(3)
