# Scenario for the bench hook (Python 2.4): r10-bench 2026-11-17, "Narrowing 2" split 2 - a random-stream probe.
# Run as det1's game for 2 turns (run\detdump.sh's command line with this scenario) under rebuilt7g and rebuilt8-e1.
# From Python events it draws ONE number from the game's synchronised random generator and logs it with a label:
#   N2 <seq> <label> r=<number>
# Events (this DLL reports no unit-move event to Python; plotRevealed is the closest: an exploring unit reveals plots
# as it walks): BeginGameTurn, PreEndGameTurn, EndGameTurn, BeginPlayerTurn, EndPlayerTurn, plotRevealed, unitCreated,
# cityDoTurn, combatResult, goodyReceived, improvementBuilt, unitKilled.  Only while the game turn is <= scn_lastturn
# (default 381 = the first two processed turns of det1).
# At BeginPlayerTurn and EndPlayerTurn it also writes that player's units (ID, type, plot, AI type, head mission,
# activity) to units.tsv and logs their md5, so that a decision that differs WITHOUT a stream shift shows up there.
# The draws change the game, but identically under both DLLs until the stream splits.
from CvPythonExtensions import *
import os
import md5
GC = CyGlobalContext()
ST = {"seq": 0, "on": True}
LAST = int(cfg.get("scn_lastturn", "381"))


def _draw(label):
	if not ST["on"]:
		return
	ST["seq"] += 1
	r = GC.getGame().getSorenRandNum(1000000, "N2 probe")
	log("N2 %05d %s r=%d" % (ST["seq"], label, r))


def _units(iPlayer, tag):
	pl = GC.getPlayer(iPlayer)
	rows = []
	for u in list(pl.units()):
		g = u.getGroup()
		m = -1
		try:
			if g.getLengthMissionQueue() > 0:
				m = int(g.getMissionType(0))
		except:
			m = -2
		rows.append("%d\t%d\t%s\t%d\t%d\tai%d\tm%d\tact%d" % (iPlayer, u.getID(), GC.getUnitInfo(u.getUnitType()).getType(),
			u.getX(), u.getY(), int(u.getUnitAIType()), m, int(g.getActivityType())))
	rows.sort()
	f = open(os.path.join(outdir, "units.tsv"), "a")
	for r in rows:
		f.write("%s\t%s\n" % (tag, r))
	f.close()
	log("N2 UNITS %s p%d n=%d md5=%s" % (tag, iPlayer, len(rows), md5.new("\n".join(rows)).hexdigest()))


def _turnOk(t):
	ST["on"] = t <= LAST
	return ST["on"]


def hBeginGameTurn(a):
	if _turnOk(a[0]):
		_draw("BeginGameTurn t%d" % a[0])


def hPreEndGameTurn(a):
	if _turnOk(a[0]):
		_draw("PreEndGameTurn t%d" % a[0])


def hEndGameTurn(a):
	if _turnOk(a[0]):
		_draw("EndGameTurn t%d" % a[0])


def hBeginPlayerTurn(a):
	t, p = a[0], a[1]
	if _turnOk(t):
		_units(p, "begin t%d" % t)
		_draw("BeginPlayerTurn t%d p%d" % (t, p))


def hEndPlayerTurn(a):
	t, p = a[0], a[1]
	if _turnOk(t):
		_units(p, "end t%d" % t)
		_draw("EndPlayerTurn t%d p%d" % (t, p))


def hPlotRevealed(a):
	p, eTeam = a[0], a[1]
	_draw("plotRevealed team%d (%d,%d)" % (eTeam, p.getX(), p.getY()))


def hUnitCreated(a):
	u = a[0]
	_draw("unitCreated p%d id%d %s (%d,%d)" % (u.getOwner(), u.getID(), GC.getUnitInfo(u.getUnitType()).getType(), u.getX(), u.getY()))


def hCityDoTurn(a):
	c, p = a[0], a[1]
	_draw("cityDoTurn p%d %s (%d,%d)" % (p, c.getName().encode("ascii", "replace"), c.getX(), c.getY()))


def hCombatResult(a):
	w, l = a[0], a[1]
	_draw("combatResult winner p%d id%d loser p%d id%d" % (w.getOwner(), w.getID(), l.getOwner(), l.getID()))


def hGoody(a):
	ip, pPlot, pUnit, eGoody = a[0], a[1], a[2], a[3]
	_draw("goodyReceived p%d (%d,%d) goody %d" % (ip, pPlot.getX(), pPlot.getY(), eGoody))


def hImpBuilt(a):
	_draw("improvementBuilt %d (%d,%d)" % (a[0], a[1], a[2]))


def hUnitKilled(a):
	u = a[0]
	_draw("unitKilled p%d id%d" % (u.getOwner(), u.getID()))


def onStart():
	import CvEventInterface
	em = CvEventInterface.getEventManager()
	for ev, fn in (("BeginGameTurn", hBeginGameTurn), ("PreEndGameTurn", hPreEndGameTurn), ("EndGameTurn", hEndGameTurn),
			("BeginPlayerTurn", hBeginPlayerTurn), ("EndPlayerTurn", hEndPlayerTurn), ("plotRevealed", hPlotRevealed),
			("unitCreated", hUnitCreated), ("cityDoTurn", hCityDoTurn), ("combatResult", hCombatResult),
			("goodyReceived", hGoody), ("improvementBuilt", hImpBuilt), ("unitKilled", hUnitKilled)):
		em.addEventHandler(ev, fn)
	log("N2 handlers registered; last turn %d; game turn now %d" % (LAST, GC.getGame().getGameTurn()))
	_draw("onStart")
