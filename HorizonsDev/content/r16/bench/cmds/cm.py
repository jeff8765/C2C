r = HzSunward._peek()
c = ST["c"]
f = r["f"]
openb = [HzSunward._xy(i) for i in r["ring"] if not f.has_key(i)]
say("CHART-MAP: Sun centre %s; open berths (dx, dy from centre; +dy = north on the map) %s; ring size %d; fields %d; cities on ring %s" % (c, [(x - c[0], y - c[1]) for (x, y) in openb], len(r["ring"]), len(f), [HzSunward._xy(i) for i in r["ring"] if P(*HzSunward._xy(i)).isCity()]))
