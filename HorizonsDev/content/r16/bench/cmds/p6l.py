# P6: lay the human's fields to LAYN (ledger total), then report stage, beam and the share rule (P6N = turns to play)
r0 = HzSunward._peek()
res = layTo(LAYN)
r = HzSunward._peek()
by, tot = HzSunward._counts(r)
nPl = r["n"]
say("layTo(%d): laid %d failed %d; total %d by %s; places %d; stage %d (thresholds %s)" % (LAYN, res[0], res[1], tot, by, nPl,
    r["st"], HzSunward.thresholds(nPl)))
say("beam: %s" % beamLine())
for (nOwn, st) in ((nPl, 5), (104, 5), (1, 1), (35, 2), (by.get(0, 0), r["st"])):
    try:
        say("  beamPoints share rule: own %d of %d places at stage %d -> %s" % (nOwn, nPl, st, HzSunward.beamPoints(nOwn, st, nPl)))
    except:
        say("  beamPoints(%d, %d) ERR %s" % (nOwn, st, traceback.format_exc().split("\n")[-2]))
if P6N:
    autoplay(P6N)
