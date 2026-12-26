# W5 helpers (exec after wlib.py)
SNAP = {}
W5 = {"replay": 0, "fired": {}, "ev": {}, "writes": []}
SHIP = "LALANDE_21185"


def ringSun():
    r = HzSunward._peek()
    if r is None or r["scan"] != -1:
        return []
    return list(r["ring"]) + list(r["sun"])


def snapLooks():
    out = {}
    for i in ringSun():
        p = PI(i)
        out[i] = (p.getFeatureType(), p.getFeatureVariety())
    return out


def writes():
    global SNAP
    now = snapLooks()
    n = 0
    kinds = {}
    for i, v in now.items():
        if SNAP.get(i) != v:
            n += 1
            k = tn(v[0], "Feature")[14:] or "-"
            kinds[k] = kinds.get(k, 0) + 1
    SNAP = now
    return n, kinds


def replayNew():
    G = GC.getGame()
    out = []
    n = G.getNumReplayMessages()
    for i in range(W5["replay"], n):
        t = asc(G.getReplayMessageText(i))
        if t.lower().find("swarm") >= 0 or t.lower().find("field") >= 0 or t.lower().find("keystone") >= 0 or t.lower().find("sun") >= 0:
            out.append("t%d: %s" % (G.getReplayMessageTurn(i), t[:140]))
    W5["replay"] = n
    return out


def storiesNew():
    pl = GC.getPlayer(0)
    out = []
    for i in xrange(GC.getNumEventTriggerInfos()):
        ty = GC.getEventTriggerInfo(i).getType()
        if ty.startswith("EVENTTRIGGER_HZ_SW_") and pl.isTriggerFired(i) and not W5["fired"].has_key(ty):
            W5["fired"][ty] = GC.getGame().getGameTurn()
            out.append(ty[19:])
    for i in xrange(GC.getNumEventInfos()):
        ty = GC.getEventInfo(i).getType()
        if not ty.startswith("EVENT_HZ_SW_"):
            continue
        t = pl.getEventOccuredTurn(i)
        if t >= 0 and W5["ev"].get(ty) != t:
            again = W5["ev"].has_key(ty)
            W5["ev"][ty] = t
            out.append("%s@%d%s" % (ty[12:], t, again and " AGAIN" or ""))
    return out


def beamLine():
    r = HzSunward._peek()
    pr = r["p"].get(0)
    if pr is None:
        return "no part"
    nOwn = HzSunward._counts(r)[0].get(0, 0)
    P_, sh, want, S = HzSunward.beamOf(r, pr, nOwn)
    return "own %d st %d points %d dial %s shares %s markers-want %s mk %s sm %d" % (nOwn, r["st"], P_, pr["d"], sh, want,
        pr["mk"], pr["sm"])


def research():
    cap = capital()
    R = int(CommerceTypes.COMMERCE_RESEARCH)
    flat = 0
    for b in xrange(GC.getNumBuildingInfos()):
        t = GC.getBuildingInfo(b).getType()
        if t.startswith("BUILDING_HZ_SW_BEAM_R_") and cap.hasBuilding(b):
            flat += cap.getBuildingCommerceByBuilding(R, b)
    try:
        mod = cap.getTotalCommerceRateModifier(CommerceTypes.COMMERCE_RESEARCH)
    except:
        mod = -1
    return "capital %s research %d (from BEAM_R markers %d, research modifier %d%%); player research %d" % (
        asc(cap.getName()), cap.getCommerceRate(CommerceTypes.COMMERCE_RESEARCH), flat, mod,
        GC.getPlayer(0).getCommerceRate(CommerceTypes.COMMERCE_RESEARCH))


def industry():
    out = []
    for xy in ST.get("space", []):
        c = P(xy[0], xy[1]).getPlotCity()
        rect = [GC.getBuildingInfo(b).getType()[24:] for b in xrange(GC.getNumBuildingInfos())
            if GC.getBuildingInfo(b).getType().startswith("BUILDING_HZ_SW_RECTENNA_") and c.hasBuilding(b)]
        try:
            m = c.getBaseYieldRateModifier(YieldTypes.YIELD_PRODUCTION, 0)
        except:
            m = -1
        out.append("%s production %d (modifier %d%%) rectennas %s" % (asc(c.getName()),
            c.getYieldRate(YieldTypes.YIELD_PRODUCTION), m, rect))
    return " | ".join(out)


def sol12():
    try:
        import HzWorldwright
        st, sizes = HzWorldwright.solReport()
        return "sol %s bodies %s" % (dict([(k, v) for k, v in st.items() if k in ("M1", "M2", "V1", "V2")]), sizes)
    except:
        return "sol report failed"


def ship15():
    try:
        import HzVoyages
        res = HzVoyages._load()
        r15 = res
        if isinstance(res, tuple):
            r15 = res[1]
        p15 = r15.get("p", {}).get(0, {})
        out = []
        for k, e in p15.get("ships", {}).items():
            out.append("%s:%s" % (k, dict([(kk, e.get(kk)) for kk in ("L", "T", "st", "sw", "sc", "o", "key")])))
        return "ships %s" % out
    except:
        return "ship ledger failed: " + traceback.format_exc().split("\n")[-2]


def w5turn(iTurn):
    try:
        calmGold()
        n, kinds = writes()
        r = HzSunward._peek()
        line = "T %d | %s | writes %d %s | replay %s | stories %s | %s | %s | %s | %s | %s" % (iTurn,
            r is not None and "st %d lk %d n %d fields %d stT %s key %d" % (r["st"], r["lk"], r["n"], HzSunward._counts(r)[1],
                r["stT"], r["key"]) or "-", n, kinds, replayNew(), storiesNew(),
            r is not None and r["p"].get(0) is not None and beamLine() or "-", research(), industry(), sol12(), ship15())
        wappend("w5.log", line)
        note(line[:500])
    except:
        fail("w5turn")


def calmGold():
    pl = GC.getPlayer(0)
    if pl.getAnarchyTurns() > 0:
        pl.changeAnarchyTurns(-pl.getAnarchyTurns())
    if pl.getRevolutionTimer() < 500:
        pl.changeRevolutionTimer(1000)
    if pl.getGold() < 1000000:
        pl.changeGold(1000000 - pl.getGold())


def openBerthsList():
    r = HzSunward._peek()
    out = []
    for i in r["ring"]:
        if i not in r["f"] and PI(i).getFeatureType() == FT("BERTH"):
            out.append(HzSunward._xy(i))
    return out


def layTo(nTarget):
    """real Cohorts on open berths (ring order), one MISSION_BUILD each, until the ledger holds nTarget fields"""
    r = HzSunward._peek()
    done = 0
    fail_ = 0
    for xy in openBerthsList():
        if HzSunward._counts(r)[1] >= nTarget:
            break
        u = cohortAt(xy[0], xy[1])
        order(u, "BUILD_HZ_SW_LAY_FIELD", xy[0], xy[1])
        if alive(u):
            fail_ += 1
            u.kill(False, -1)
        else:
            done += 1
    return done, fail_, HzSunward._counts(r)[1]


def V(tag, close=True):
    c = ST["c"]
    look(c[0], c[1], 0.45)
    wait(3)
    shot("%s_z045" % tag)
    if close:
        e = ST.get("closeAt", c)
        look(e[0], e[1], 0.3)
        wait(3)
        shot("%s_close" % tag)
