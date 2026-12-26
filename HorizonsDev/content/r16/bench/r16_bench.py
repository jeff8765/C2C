# Scenario for the bench hook (Python 2.4): round 16 BENCH driver (r16-look, 2026-12-08; paper content/r16/BENCH_R16.md).
# An INTERACTIVE driver (as look/bench/r16_models.py): every 0.4 s onUpdate() runs the newest command files
# <outdir>\cmd\NNN.py (exec in this namespace) and writes NNN.out (OK / ERR + traceback, then say() lines). Turn hooks:
# onTurn / onPlayerBegin call the functions registered in TURN / BEGIN (commands add to them). Lines "R16B" in bench.log.
# Nothing of round 16 is changed by the helpers; the module is called only through its own public functions unless a
# command says otherwise.
from CvPythonExtensions import *
import os
import sys
import time
import math
import traceback
execfile(cfg.get("scn_lib", ""), globals())
GC = CyGlobalContext()
CMD = os.path.join(outdir, "cmd")
PC = {"t": 0.0, "say": []}
TURN = []		# functions f(iTurn) run at every game turn's start (onTurn)
BEGIN = []		# functions f(iPlayer, iTurn) run at every player's turn begin
ST = {}


def note(s):
    log("R16B " + s)


def say(s):
    PC["say"].append(str(s))
    note("SAY " + str(s)[:400])


def asc(s):
    try:
        if isinstance(s, unicode):
            return s.encode("ascii", "replace")
        return str(s)
    except:
        return "?"


def onStart():
    try:
        if not os.path.isdir(CMD):
            os.makedirs(CMD)
        pl = GC.getPlayer(0)
        note("START turn %d cities %d map %dx%d speed %s human %d" % (GC.getGame().getGameTurn(), pl.getNumCities(),
            CyMap().getGridWidth(), CyMap().getGridHeight(), GC.getGameSpeedInfo(GC.getGame().getGameSpeedType()).getType(),
            int(pl.isHuman())))
    except:
        fail("R16B start")
    note("BENCH READY")


def onUpdate():
    t = time.clock()
    if t - PC["t"] < 0.4:
        return
    PC["t"] = t
    try:
        names = [f for f in os.listdir(CMD) if f.endswith(".py")]
    except:
        return
    names.sort()
    for f in names:
        p = os.path.join(CMD, f)
        try:
            src = open(p).read().replace("\r\n", "\n")
            os.rename(p, p + ".run")
        except:
            continue
        PC["say"] = []
        st = "OK"
        try:
            exec compile(src + "\n", f, "exec") in globals()
        except:
            st = "ERR\n" + traceback.format_exc()
        o = open(p[:-3] + ".out", "w")
        o.write(st + "\n" + "\n".join(PC["say"]) + "\n")
        o.close()
        note("CMD %s %s" % (f, st.split("\n")[0]))


def onTurn(iTurn):
    for fn in TURN[:]:
        try:
            fn(iTurn)
        except:
            fail("R16B turn hook %s" % getattr(fn, "__name__", "?"))


def onPlayerBegin(iPlayer, iTurn):
    for fn in BEGIN[:]:
        try:
            fn(iPlayer, iTurn)
        except:
            fail("R16B begin hook %s" % getattr(fn, "__name__", "?"))


# ------------------------------------------------------------------------------------------------ helpers
_T = {}


def T(s):
    if s not in _T:
        _T[s] = GC.getInfoTypeForString(s)
    return _T[s]


def P(x, y):
    return CyMap().plot(x, y)


def PI(i):
    return CyMap().plotByIndex(i)


def tn(i, kind):
    if i is None or i < 0:
        return "-"
    try:
        return getattr(GC, "get%sInfo" % kind)(i).getType()
    except:
        return str(i)


def logsDir():
    import SystemPaths
    return os.path.join(SystemPaths.userDir, "Logs")


def logState(names=("Xml_MissingTypes.log", "PythonErr.log", "resmgr.log")):
    d = logsDir()
    out = []
    for n in names:
        p = os.path.join(d, n)
        if not os.path.isfile(p):
            out.append("%s: no file" % n)
            continue
        lines = [l for l in open(p).read().replace("\r", "").split("\n") if l.strip()]
        out.append("%s: %d bytes %d lines %s" % (n, os.path.getsize(p), len(lines), [l[:200] for l in lines[:12]]))
    return out


def wfile(name, lines):
    p = os.path.join(outdir, name)
    f = open(p, "w")
    f.write("\n".join(lines) + "\n")
    f.close()
    return p


def wappend(name, line):
    f = open(os.path.join(outdir, name), "a")
    f.write(line + "\n")
    f.close()


def grant(iPlayer, col, extra=()):
    """every enabled technology up to column col (and the Types in extra) to the player's team; number granted"""
    team = GC.getTeam(GC.getPlayer(iPlayer).getTeam())
    n = 0
    for i in xrange(GC.getNumTechInfos()):
        ti = GC.getTechInfo(i)
        if ti.isDisable() or ti.getType() == "TECH_DUMMY" or team.isHasTech(i):
            continue
        if ti.getGridX() <= col or ti.getType() in extra:
            team.setHasTech(i, True, iPlayer, False, False)
            n += 1
    return n


def calm(iPlayer=0):
    pl = GC.getPlayer(iPlayer)
    if pl.getAnarchyTurns() > 0:
        pl.changeAnarchyTurns(-pl.getAnarchyTurns())
    if pl.getRevolutionTimer() < 500:
        pl.changeRevolutionTimer(1000)


def sleepAll(iPlayer=0):
    for u in GC.getPlayer(iPlayer).units():
        try:
            u.getGroup().setActivityType(ActivityTypes.ACTIVITY_SLEEP)
        except:
            pass
    CyInterface().clearSelectionList()


def SW():
    import HzSunward
    return HzSunward


def rec():
    return SW()._peek()


def isNear(x, y, r, pred):
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if not CyMap().isPlot(x + dx, y + dy):
                continue
            if pred(P(x + dx, y + dy)):
                return 1
    return 0


GETTER_SKIP = ("getArtInfo", "getUnitArtStylesArtInfo", "getButtonArtInfo")


def dumpInfo(info, nCom=4, nYld=3):
    """every zero-argument get / is getter, and the one-argument Commerce / Yield getters over their ranges"""
    rows = []
    for name in dir(info):
        if not (name.startswith("get") or name.startswith("is") or name.startswith("has")) or name in GETTER_SKIP:
            continue
        f = getattr(info, name)
        try:
            v = f()
            rows.append("%s()\t%s" % (name, asc(repr(v))[:300]))
            continue
        except TypeError:
            pass
        except:
            rows.append("%s()\tEXC" % name)
            continue
        rng = None
        if name.find("Commerce") >= 0:
            rng = nCom
        elif name.find("Yield") >= 0:
            rng = nYld
        if rng is None:
            rows.append("%s(i)\tnot called" % name)
            continue
        vals = []
        for i in range(rng):
            try:
                vals.append(asc(repr(f(i))))
            except:
                vals.append("x")
        rows.append("%s(i)\t%s" % (name, ",".join(vals)))
    rows.sort()
    return rows
