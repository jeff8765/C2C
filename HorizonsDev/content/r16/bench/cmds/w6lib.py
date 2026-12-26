# W6-W10 helpers (after wlib + w5lib). Per-turn cost log, look queue, popups, sight units, the Swarm tab.
import HzSunward
W6 = globals().setdefault("W6", {"prev": None, "fields": 0, "sight": [], "pics": {}})


def lookQueue():
    """Plots that still lack their stage look (fields + Sun plots from stage 4), as the module's _looks would see them."""
    r = HzSunward._peek()
    if r is None or r["st"] < 1:
        return 0
    D = HzSunward.D
    F = HzSunward._ids["F"]
    iField = F[D.FIELD_LOOK[r["st"]]]
    n = 0
    M = GC.getMap()
    ring = HzSunward._ringSet(r)
    for i in r["f"].keys():
        if i in ring and M.plotByIndex(i).getFeatureType() != iField:
            n += 1
    if D.VEIL_LOOK[r["st"]]:
        iVeil = F[D.VEIL_LOOK[r["st"]]]
        for i in r["sun"]:
            if M.plotByIndex(i).getFeatureType() != iVeil:
                n += 1
    return n


def statTot():
    out = {}
    for k, v in HzSunward.STATS.items():
        out[k] = (v[0], v[1])
    return out


def costTurn(iTurn):
    """TURN hook: one line per game turn in cost.log - module ms this turn by part, fields laid, writes, look queue."""
    try:
        r = HzSunward._peek()
        now = statTot()
        prev = W6["prev"] or {}
        parts = []
        for k in ("world", "pulse", "story", "event"):
            c1, t1 = now.get(k, (0, 0.0))
            c0, t0 = prev.get(k, (0, 0.0))
            parts.append("%s %d %.1f" % (k, c1 - c0, (t1 - t0) * 1000.0))
        W6["prev"] = now
        nf = 0
        if r is not None:
            nf = HzSunward._counts(r)[1]
        laid = nf - W6["fields"]
        W6["fields"] = nf
        n, kinds = writes()
        st = -9
        lk = -9
        scan = -9
        if r is not None:
            st, lk, scan = r["st"], r["lk"], r["scan"]
        wappend("cost.log", "T %d | %s | laid %d fields %d | writes %d %s | queue %d | st %d lk %d scan %d audit %d" % (
            iTurn, " | ".join(parts), laid, nf, n, kinds, lookQueue(), st, lk, scan, iTurn % HzSunward.D.AUDIT_EVERY == 0))
    except:
        wappend("cost.log", "T %d ERR %s" % (iTurn, traceback.format_exc().split("\n")[-2]))


def hookCost():
    global SNAP
    SNAP.update(snapLooks())
    W6["prev"] = statTot()
    TURN[:] = [fn for fn in TURN if getattr(fn, "__name__", "") != "costTurn"] + [costTurn]


def hideGP():
    for nm, i in (("Great People Screen", 40),):
        try:
            CyGInterfaceScreen(nm, i).hideScreen()
        except:
            pass


def sightOn(step=3):
    """Units on every step-th ring place: the ring IN SIGHT. Killed by sightOff."""
    r = HzSunward._peek()
    pl = GC.getPlayer(0)
    iU = T("UNIT_HZ_SW_COLLECTOR_COHORT")
    k = 0
    for i in r["ring"]:
        k += 1
        if k % step:
            continue
        x, y = HzSunward._xy(i)
        u = pl.initUnit(iU, x, y, UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
        W6["sight"].append(u.getID())
    return len(W6["sight"])


def sightOff():
    pl = GC.getPlayer(0)
    ids = W6["sight"]
    n = 0
    for u in list(pl.units()):
        if u.getID() in ids:
            u.kill(False, -1)
            n += 1
    W6["sight"] = []
    return n


def tabOpen():
    import HzHistory
    t0 = time.clock()
    HzHistory.show()
    s = HzHistory.screen()
    t1 = time.clock()
    s.tab = 4
    s.drawTabs()
    s.drawPage()
    t2 = time.clock()
    return (t1 - t0) * 1000.0, (t2 - t1) * 1000.0


def tabClose():
    try:
        import HzHistory
        HzHistory.screen().getScreen().hideScreen()
    except:
        pass


def tabWidgets():
    import HzSunwardScreen
    out = {}
    for e in HzSunwardScreen.LAST.get("texts", []):
        out[e[0]] = (e[1], e[2], e[4])
    return out


def tabCheck():
    """Boxes from the last drawing: name, rows, height (for the BOX_PAD check) and cut texts."""
    import HzSunwardScreen
    L = HzSunwardScreen.LAST
    cut = [(e[0], e[5]) for e in L.get("texts", []) if e[4] != e[5]]
    return "status %s | multi %s | cut %s" % (L.get("status"), [(m[0], m[3], m[4], m[5]) for m in L.get("multi", [])], cut)


def tabTimed(tag):
    a, b = tabOpen()
    say("TAB %s: History opened in %.0f ms, Swarm page drawn in %.0f ms; %s" % (tag, a, b, tabCheck()))


def dbg(on):
    g = CyGame()
    if bool(g.isDebugMode()) != bool(on):
        g.toggleDebugMode()


def clean():
    hideGP()
    try:
        CyInterface().clearQueuedPopups()
    except:
        pass
