# -*- coding: utf-8 -*-
"""One-off: wall-clock stamps on the "P n begin / end" lines of the test hook and, with gaps=1, a "GAP" line for every
stall of the game's main loop longer than 0.3 s after a save was loaded (the time between two game updates).  Together
they show everything the player waits for after ending a turn, not only the turn processing of each player.
Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if '_guLast' in t:
    raise SystemExit('already there')
NL = '\r\n' if '\r\n' in t else '\n'
old = t


def rep(a, b):
    global t
    a = a.replace('\r\n', '\n').replace('\n', NL)
    b = b.replace('\r\n', '\n').replace('\n', NL)
    assert t.count(a) == 1, (a[:70], t.count(a))
    t = t.replace(a, b)


rep('''_optAsked = [0]
''', '''_optAsked = [0]
_guLast = [None]
_loaded = [False]
''')
rep('''def onGameUpdate(argsList):
	global _qlTicks, _qlTries
''', '''def onGameUpdate(argsList):
	global _qlTicks, _qlTries
	if _loaded[0] and _cfg.get("gaps") == "1":
		now = time.clock()
		if _guLast[0] is not None and now - _guLast[0] > 0.3:
			_w("GAP %.2f @%.2f" % (now - _guLast[0], now))
		_guLast[0] = now
''')
rep('''def onLoad(argsList):
	global _qlTicks
	_qlTicks = -1
	_start("LOAD")
''', '''def onLoad(argsList):
	global _qlTicks
	_qlTicks = -1
	_start("LOAD")
	_guLast[0] = None
	_loaded[0] = True
	_w("LOADED @%.2f" % time.clock())
''')
rep('''		_w("P %d begin (turn %d)" % (argsList[1], argsList[0]))
''', '''		_w("P %d begin (turn %d) @%.2f" % (argsList[1], argsList[0], time.clock()))
''')
rep('''			_w("P %d end %.2f" % (argsList[1], dt))
''', '''			_w("P %d end %.2f @%.2f" % (argsList[1], dt, time.clock()))
''')
compile(t.replace('\r\n', '\n'), P, 'exec')
for i, line in enumerate(t.replace('\r\n', '\n').split('\n')):
    assert not line.startswith(' '), 'space-indented line %d' % (i + 1)
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok, %d -> %d lines' % (old.count('\n'), t.count('\n')))
