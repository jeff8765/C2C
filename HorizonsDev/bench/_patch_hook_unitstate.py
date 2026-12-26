# -*- coding: utf-8 -*-
"""One-off: with unitfp=<seconds> the test hook also writes a "UNITSTATE" line: how many of the human player's units
changed plot between the start of that player's turn processing and the moment of the digest, how many have no moves
left, how many groups still have a mission queued, and how many units stand outside the player's borders.
Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if 'UNITSTATE' in t:
    raise SystemExit('already there')
NL = '\r\n' if '\r\n' in t else '\n'


def rep(a, b):
    global t
    a = a.replace('\r\n', '\n').replace('\n', NL)
    b = b.replace('\r\n', '\n').replace('\n', NL)
    assert t.count(a) == 1, (a[:70], t.count(a))
    t = t.replace(a, b)


rep('''_ufpAt = [None]
''', '''_ufpAt = [None]
_posAtTurnStart = {}
''')
rep('''	_w("UNITFP units=%d unithash=%08x plots=%d routes=%d improvements=%d plothash=%08x" % (n, h, nOwn, nRoute, nImp, hp))
''', '''	_w("UNITFP units=%d unithash=%08x plots=%d routes=%d improvements=%d plothash=%08x" % (n, h, nOwn, nRoute, nImp, hp))
	nMoved = nNoMoves = nQueued = nOutside = 0
	for unit in pl.units():
		p0 = _posAtTurnStart.get(unit.getID())
		if p0 is not None and p0 != (unit.getX(), unit.getY()):
			nMoved += 1
		if unit.movesLeft() <= 0:
			nNoMoves += 1
		if unit.getGroup().getLengthMissionQueue() > 0:
			nQueued += 1
		if unit.plot().getOwner() != iPlayer:
			nOutside += 1
	_w("UNITSTATE units=%d moved_since_turn_start=%d no_moves_left=%d with_mission_queued=%d outside_borders=%d" % (n, nMoved, nNoMoves, nQueued, nOutside))
''')
rep('''def onBeginPlayerTurn(argsList):
	global _tPlayer
''', '''def onBeginPlayerTurn(argsList):
	global _tPlayer
	if _loaded[0] and _cfg.get("unitfp") and argsList[1] == 0:
		try:
			from CvPythonExtensions import CyGlobalContext
			_posAtTurnStart.clear()
			nOut = 0
			for unit in CyGlobalContext().getPlayer(0).units():
				_posAtTurnStart[unit.getID()] = (unit.getX(), unit.getY())
				if unit.plot().getOwner() != 0:
					nOut += 1
			_w("TURNSTART units=%d outside_borders=%d" % (len(_posAtTurnStart), nOut))
		except:
			_fail("turn start snapshot")
''')
compile(t.replace('\r\n', '\n'), P, 'exec')
for i, line in enumerate(t.replace('\r\n', '\n').split('\n')):
    assert not line.startswith(' '), 'space-indented line %d' % (i + 1)
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok')
