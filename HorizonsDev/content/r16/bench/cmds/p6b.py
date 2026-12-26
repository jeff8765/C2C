# P6: the ring - features on the ring and Sun plots, open berths by the module's own count, berths list helper
r = HzSunward._peek()
ring = list(r["ring"])
feats = {}
for i in ring:
    f = PI(i).getFeatureType()
    k = tn(f, "Feature")
    feats[k] = feats.get(k, 0) + 1
sunf = {}
for i in r["sun"]:
    k = tn(PI(i).getFeatureType(), "Feature")
    sunf[k] = sunf.get(k, 0) + 1
by, tot = HzSunward._counts(r)
say("ring %d plots, features %s; sun %d plots, features %s" % (len(ring), feats, len(r["sun"]), sunf))
say("places n %d, fields %d by %s, openBerths(module) %d, openBerthsList(bench) %d; seed %s sd %s" % (r["n"], tot, by,
    HzSunward.openBerths(r, tot), len(openBerthsList()), r["seed"], r["sd"]))
fl = [HzSunward._xy(i) for i in r["f"].keys()]
say("fields at %s" % fl[:8])
say("FT BERTH id %s" % FT("BERTH"))
