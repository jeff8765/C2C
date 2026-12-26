# P4: Deep Time's queue, pulse and counters in detail
r = recDT()
say("turn %d; q %s" % (GC.getGame().getGameTurn(), [tuple(e) for e in r.get("q", [])]))
pu = r.get("pulse")
if pu:
    say("pulse keys %s" % sorted(pu.keys()))
    for k in pu.keys():
        v = pu[k]
        if isinstance(v, (list, dict, tuple)) and len(v) > 8:
            say("  pulse %s: <%s of %d>" % (k, type(v).__name__, len(v)))
        else:
            say("  pulse %s: %s" % (k, str(v)[:160]))
say("hist %s" % r.get("hist"))
say("cnt %s; curve %s; cur %s; map %s" % (r.get("cnt"), str(r.get("curve"))[-200:], r.get("cur"), r.get("map")))
say("walk %d cut %d wet %d" % (len(r.get("walk") or []), len(r.get("cut") or []), len(r.get("wet") or [])))
