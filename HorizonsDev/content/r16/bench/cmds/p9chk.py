# P9: a save on plain rebuilt18 + round 16 (no patch): grid, records, what the modules say (P9TAG)
execfile(os.path.join(os.path.dirname(cfg["scenario"]), "cmds", "p4lib.py"), globals())
M = GC.getMap()
mods = []
for m in ("HzGrow", "HzGrowRemap", "HzSolLayout"):
    try:
        __import__(m)
        mods.append(m + " present")
    except:
        mods.append(m + " absent")
p0 = M.plot(0, 0)
say("%s: grid %d x %d, turn %d; %s; engine sight call %s" % (P9TAG, M.getGridWidth(), M.getGridHeight(), GC.getGame().getGameTurn(),
    mods, hasattr(p0, "hzSetExtraSight")))
say(dtLine())
say(wwLine())
say(swLine())
try:
    import HzSunward
    r = HzSunward._peek()
    if r is not None:
        by, n = HzSunward._counts(r)
        say("Sunward: valid %s, st %s lk %s fields %d by %s; Sun plots with TERRAIN_SUN at their index %d of %d" % (HzSunward._valid(r),
            r.get("st"), r.get("lk"), n, by, len([i for i in r["sun"] if GC.getTerrainInfo(PI(i).getTerrainType()).getType() == "TERRAIN_SUN"]), len(r["sun"])))
except:
    say("Sunward ERR " + traceback.format_exc().split("\n")[-2])
sr = SdToolKit.sdGetGlobal("Horizons", "sunroom")
say("sunroom record: %s" % (isinstance(sr, dict) and sr.get("st") or sr))
