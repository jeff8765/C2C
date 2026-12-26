execfile(os.path.join(os.path.dirname(cfg['scenario']), 'cmds', 'dlib.py'), globals())
n = dialTo([2, 2, 2, 2])
cap = capital()
a = snap()
say("DIAL E turn %d -> [2,2,2,2] (%d calls): %s | markers %s | research %d | rect %s" % (GC.getGame().getGameTurn(), n, a["beam"], a["markers"], a["research"], a["rect"]))
t0 = time.clock()
GC.getGame().recalculateModifiers()
dt = time.clock() - t0
b = snap()
same = []
for k in ("markers", "research", "industry", "rect", "beam"):
    same.append("%s %s" % (k, a[k] == b[k] and "same" or ("CHANGED %s -> %s" % (a[k], b[k]))))
say("RECALC (%.1f s): %s" % (dt, "; ".join(same)))
ST["recalcA"] = a
autoplay(1)
