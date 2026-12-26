execfile(os.path.join(os.path.dirname(cfg['scenario']), 'cmds', 'dlib.py'), globals())
cap = capital()
say("DIAL A turn %d: %s" % (GC.getGame().getGameTurn(), ship15()))
# a second flight for the sails (module path, as the Depart mission is refused on this seat): Luyten's Star
S2 = "LUYTENS_STAR"
if not cap.hasBuilding(hallOf(S2)):
    cap.changeHasBuilding(hallOf(S2), True)
    cap.changePopulation(-5)
say("hall %s %d" % (S2, cap.hasBuilding(hallOf(S2))))
s0 = snap()
say("BASE (all research): %s | research %d | %s | rect %s | M2 %s" % (s0["beam"], s0["research"], rmod(cap), s0["rect"], s0["M2"]))
say("BASE industry: %s" % s0["industry"])
n = dialTo([0, 8, 0, 0])
s1 = snap()
say("DIAL -> industry (%d calls): %s | markers %s | research %d | rect at once %s" % (n, s1["beam"], s1["markers"], s1["research"], s1["rect"]))
say("industry at once: %s" % s1["industry"])
ST["dial"] = {"A": s0, "I": s1}
autoplay(2)
