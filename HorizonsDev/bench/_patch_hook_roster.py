# -*- coding: utf-8 -*-
"""One-off: "ROSTER" line for the test hook (with unitfp=).  It remembers which units the human player has right
after loading (after autoset / killhuman) and, at the time of the UNITFP digest, reports how many of those are still
there, which types were lost, and which types were gained (e.g. animals subdued by patrol units).
Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if 'ROSTER' in t:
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
_rosterAtLoad = {}
''')
rep('''					_outsideStats("at load")
''', '''					_outsideStats("at load")
					_rosterAtLoad.clear()
					for unit in pl.units():
						_rosterAtLoad[unit.getID()] = GC.getUnitInfo(unit.getUnitType()).getType().replace("UNIT_", "")
''')
rep('''		_outsideStats("one turn later")
''', '''		_outsideStats("one turn later")
		now = {}
		for unit in pl.units():
			now[unit.getID()] = GC.getUnitInfo(unit.getUnitType()).getType().replace("UNIT_", "")
		lost = {}
		gained = {}
		nKept = 0
		for k, v in _rosterAtLoad.items():
			if k in now:
				nKept += 1
			else:
				lost[v] = lost.get(v, 0) + 1
		for k, v in now.items():
			if k not in _rosterAtLoad:
				gained[v] = gained.get(v, 0) + 1
		_w("ROSTER at_load=%d still_there=%d lost=%s gained=%s" % (len(_rosterAtLoad), nKept, sorted(lost.items()), sorted(gained.items())))
''')
compile(t.replace('\r\n', '\n'), P, 'exec')
for i, line in enumerate(t.replace('\r\n', '\n').split('\n')):
    assert not line.startswith(' '), 'space-indented line %d' % (i + 1)
print('compiles; writing')
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok')
