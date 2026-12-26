# patch 16.1 bench: do the round-16 modules still wait on this map? (HzSunward / HzWorldwright / HzDeepTime grid waits)
for mn in ("HzSunward", "HzWorldwright", "HzDeepTime"):
    try:
        mod = __import__(mn)
        fn = None
        for cand in ("_gridWait", "_growWait", "_gridWaiting"):
            if hasattr(mod, cand):
                fn = cand
                break
        if fn is None:
            names = [n for n in dir(mod) if n.lower().find("wait") >= 0]
            say("GW %s: no grid-wait function (names with 'wait': %s)" % (mn, str(names)))
            continue
        memo = getattr(mod, "_gridMemo", None)
        say("GW %s.%s() -> %s (memo before %s)" % (mn, fn, getattr(mod, fn)(), str(memo)))
    except:
        say("GW %s: ERR %s" % (mn, traceback.format_exc().split("\n")[-2]))
