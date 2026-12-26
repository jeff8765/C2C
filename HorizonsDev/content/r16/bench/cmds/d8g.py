import HzCrescendo
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "dlib.py"), globals())
ti = GC.getEventTriggerInfo(iTrig)
evs = []
for k in range(20):
    try:
        e = ti.getEvent(k)
    except:
        break
    if e < 0:
        break
    evs.append((GC.getEventInfo(e).getType(), GC.getPlayer(0).getEventOccured(e)))
rec = HzCrescendo._records()
pr = rec is not None and HzCrescendo._prec(rec, 0, False) or None
info = [m for m in dir(ti) if m.startswith('get') or m.startswith('is')]
vals = []
for m in ("getPercentGamesActive", "getProbability", "getNumOccurrences", "isRecurring", "isGlobal", "isSinglePlayer", "isTeam", "getNumBuildingsRequired", "getMinTreasury", "isPickCity", "isPickPlayer", "getCivic", "getMinPopulation", "isProbabilityBuildingMultiply"):
    try:
        vals.append((m, getattr(ti, m)()))
    except:
        pass
say("EPI: candDo now %s; swarm record %s; events %s; trigger %s; weight %s; PythonCanDo %s" % (HzCrescendo.swarmEpilogue([FakeTD(0)]), pr and pr.get("swarm"), evs, vals, info, '-'))
