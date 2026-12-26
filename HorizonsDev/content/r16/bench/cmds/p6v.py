# P6: the veil, per turn (TURN hook veilTurn -> veil.log): veiled Sun plots, their distance from the centre (min / max),
# and the distance band of the plots veiled THIS turn (rim first = large distances first)
ST["veilPrev"] = {}


def veilTurn(iTurn):
    try:
        c = ST["c"]
        now = {}
        for xy in ST["sun"]:
            p = P(xy[0], xy[1])
            f = p.getFeatureType()
            if f >= 0 and GC.getFeatureInfo(f).getType().find("VEIL") >= 0:
                now[xy] = GC.getFeatureInfo(f).getType()
        new = [xy for xy in now.keys() if ST["veilPrev"].get(xy) != now[xy]]
        d = lambda xy: math.sqrt((xy[0] - c[0]) ** 2 + (xy[1] - c[1]) ** 2)
        dn = [d(xy) for xy in new]
        da = [d(xy) for xy in now.keys()]
        kinds = {}
        for v in now.values():
            kinds[v] = kinds.get(v, 0) + 1
        line = "T %d veiled %d of %d %s; new this turn %d at distance %s; all veiled distance %s" % (iTurn, len(now), len(ST["sun"]),
            kinds, len(new), dn and "%.1f-%.1f" % (min(dn), max(dn)) or "-", da and "%.1f-%.1f" % (min(da), max(da)) or "-")
        ST["veilPrev"] = now
        wappend("veil.log", line)
    except:
        wappend("veil.log", "T %d ERR %s" % (iTurn, traceback.format_exc().split("\n")[-2]))


TURN[:] = [fn for fn in TURN if getattr(fn, "__name__", "") != "veilTurn"] + [veilTurn]
say("veil hook on")
