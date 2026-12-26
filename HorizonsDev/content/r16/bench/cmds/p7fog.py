# P7 fog probe: the engine calls, Sunward's fog log, the Sun + ring plots seen by each team (FOGTAG)
import HzSunward
M = GC.getMap()
ok, r = HzSunward._load()
p0 = M.plot(0, 0)
say("%s: turn %d, engine calls B %s A %s; fogLog %s" % (FOGTAG, GC.getGame().getGameTurn(), hasattr(p0, "hzSetExtraSight"),
    hasattr(p0, "changeVisibilityCount"), list(HzSunward.fogLog)[-6:]))
plots = []
try:
    plots = HzSunward._fogPlots(r)
except:
    say("fogPlots ERR " + traceback.format_exc().split("\n")[-2])
holders = {}
for e in (r.get("f") or {}).values():
    holders[e[0]] = holders.get(e[0], 0) + 1
say("fields by player %s; fog plots %d; extra sight flags %s" % (holders, len(plots), hasattr(M, "hzNumExtraSight") and M.hzNumExtraSight() or "n/a"))
teams = []
for ip in range(GC.getMAX_PC_PLAYERS()):
    pp = GC.getPlayer(ip)
    if pp.isAlive() and pp.getTeam() not in teams:
        teams.append(pp.getTeam())
rows = []
for t in teams[:6]:
    nv = 0
    nr = 0
    for i in plots:
        p = M.plotByIndex(i)
        if p.isVisible(t, False):
            nv += 1
        if p.isRevealed(t, False):
            nr += 1
    rows.append("team %d: visible %d revealed %d of %d" % (t, nv, nr, len(plots)))
say(" | ".join(rows))
# units of team 0 near the Sun (within 8 of the centre)
c = r.get("c") or [0, 0]
near = 0
for u in GC.getPlayer(0).units():
    if abs(u.getX() - c[0]) <= 8 and abs(u.getY() - c[1]) <= 8:
        near += 1
say("team-0 units within 8 of the Sun's centre %s: %d" % (c, near))
