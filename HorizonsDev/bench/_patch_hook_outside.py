# -*- coding: utf-8 -*-
"""One-off: "OUTSIDE" lines for the test hook - for the human player's units that stand outside the player's borders:
how many, how many are more than two plots out (those trigger AI_returnToBorders), and the sum of their distances to
the nearest plot of the player (looked for up to 12 plots away; farther counts as 13).  Written when autoset= has
switched the units (before they act), and together with the UNITSTATE line (one turn later).
Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if '_outsideStats' in t:
    raise SystemExit('already there')
NL = '\r\n' if '\r\n' in t else '\n'


def rep(a, b):
    global t
    a = a.replace('\r\n', '\n').replace('\n', NL)
    b = b.replace('\r\n', '\n').replace('\n', NL)
    assert t.count(a) == 1, (a[:70], t.count(a))
    t = t.replace(a, b)


rep('''def _unitFingerprint():
''', '''def _outsideStats(tag):
	from CvPythonExtensions import CyGlobalContext
	GC = CyGlobalContext()
	MAP = GC.getMap()
	iPlayer = GC.getGame().getActivePlayer()
	pl = GC.getPlayer(iPlayer)
	iW = MAP.getGridWidth()
	iH = MAP.getGridHeight()
	nOut = nFar = iSum = 0
	for unit in pl.units():
		if unit.plot().getOwner() == iPlayer:
			continue
		nOut += 1
		x0 = unit.getX()
		y0 = unit.getY()
		best = 13
		for d in xrange(1, 13):
			found = False
			for dx in xrange(-d, d + 1):
				for dy in xrange(-d, d + 1):
					if max(abs(dx), abs(dy)) != d:
						continue
					x = x0 + dx
					y = y0 + dy
					if x < 0 or y < 0 or x >= iW or y >= iH:
						continue
					if MAP.plot(x, y).getOwner() == iPlayer:
						found = True
						break
				if found:
					break
			if found:
				best = d
				break
		if best > 2:
			nFar += 1
		iSum += best
	_w("OUTSIDE %s: units_outside=%d more_than_2_out=%d sum_of_distances=%d" % (tag, nOut, nFar, iSum))


def _unitFingerprint():
''')
rep('''			_w("AUTOSET %s: %d units switched to automation" % (_cfg["autoset"], n))
''', '''			_w("AUTOSET %s: %d units switched to automation" % (_cfg["autoset"], n))
''')
rep('''	_w("UNITSTATE units=%d moved_since_turn_start=%d no_moves_left=%d with_mission_queued=%d outside_borders=%d" % (n, nMoved, nNoMoves, nQueued, nOutside))
''', '''	_w("UNITSTATE units=%d moved_since_turn_start=%d no_moves_left=%d with_mission_queued=%d outside_borders=%d" % (n, nMoved, nNoMoves, nQueued, nOutside))
	try:
		_outsideStats("one turn later")
	except:
		_fail("outside stats")
''')
# at load: after killhuman (so only the kept units are counted); the units have not acted yet
rep('''			_w("KILLHUMAN removed %d units of player %d; left %d" % (len(us), GAME.getActivePlayer(), pl.getNumUnits()))
''', '''			_w("KILLHUMAN removed %d units of player %d; left %d" % (len(us), GAME.getActivePlayer(), pl.getNumUnits()))
			if _cfg.get("unitfp"):
				try:
					_outsideStats("at load")
				except:
					_fail("outside stats at load")
''')
compile(t.replace('\r\n', '\n'), P, 'exec')
for i, line in enumerate(t.replace('\r\n', '\n').split('\n')):
    assert not line.startswith(' '), 'space-indented line %d' % (i + 1)
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok')
