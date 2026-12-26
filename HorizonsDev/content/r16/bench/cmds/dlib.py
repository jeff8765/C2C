# W5 dial helpers (after wlib + w5lib)
def rmod(c):
    R = CommerceTypes.COMMERCE_RESEARCH
    out = []
    for nm in ("getTotalCommerceRateModifier", "getCommerceRateModifier", "getCommerceHappiness"):
        f = getattr(c, nm, None)
        if f is None:
            continue
        try:
            out.append("%s %d" % (nm[3:], f(R)))
        except:
            out.append("%s err" % nm[3:])
    pct = 0
    for b in xrange(GC.getNumBuildingInfos()):
        bi = GC.getBuildingInfo(b)
        if bi.getType().startswith("BUILDING_HZ_SW_BEAM_R_") and c.hasBuilding(b):
            pct += bi.getCommerceModifier(int(R))
    out.append("markers' research pct %d" % pct)
    return ", ".join(out)


def rects():
    out = {}
    for c in GC.getPlayer(0).cities():
        n = 0
        for b in xrange(GC.getNumBuildingInfos()):
            if GC.getBuildingInfo(b).getType().startswith("BUILDING_HZ_SW_RECTENNA_") and c.hasBuilding(b):
                n += int(GC.getBuildingInfo(b).getType()[25:])
        if n:
            out[asc(c.getName())] = n
    return out


def mult(stage):
    try:
        import HzWorldwright
        st, sizes = HzWorldwright.solReport()
        return st.get(stage)
    except:
        return None


def snap():
    cap = capital()
    return {"markers": markers(cap), "research": cap.getCommerceRate(CommerceTypes.COMMERCE_RESEARCH),
        "industry": industry(), "rect": rects(), "M2": mult("M2"), "beam": beamLine()}


def dialTo(target):
    """setDial steps until the dial equals target; returns the number of calls that changed it."""
    n = 0
    for k in xrange(40):
        d = HzSunward._peek()["p"][0]["d"]
        if list(d) == list(target):
            break
        up = -1
        for i in range(4):
            if d[i] < target[i]:
                up = i
                break
        if up < 0:
            break
        # take from a use above its target: lower it ("-" gives to research or industry), else raise directly
        if HzSunward.setDial(0, up, 1):
            n += 1
        else:
            break
    return n


class FakeTD:
    def __init__(self, iPlayer):
        self.ePlayer = iPlayer
