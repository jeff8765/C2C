# -*- coding: utf-8 -*-
"""One-off: killhuman=autoset for the test hook - remove every unit of the human player except those that the
autoset= option switched to an automation (so that one kind of automation can be timed on its own).
Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if '_autosetIds' in t:
    raise SystemExit('already there')
NL = '\r\n' if '\r\n' in t else '\n'


def rep(a, b):
    global t
    a = a.replace('\r\n', '\n').replace('\n', NL)
    b = b.replace('\r\n', '\n').replace('\n', NL)
    assert t.count(a) == 1, (a[:70], t.count(a))
    t = t.replace(a, b)


rep('''_guLast = [None]
''', '''_guLast = [None]
_autosetIds = {}
''')
rep('''						unit.getGroup().setAutomateType(iAuto)
						n += 1
''', '''						unit.getGroup().setAutomateType(iAuto)
						_autosetIds[unit.getID()] = 1
						n += 1
''')
rep('''		if kind == "LOAD" and _cfg.get("killhuman") in ("1", "auto"):
''', '''		if kind == "LOAD" and _cfg.get("killhuman") in ("1", "auto", "autoset"):
''')
rep('''				if _cfg.get("killhuman") == "auto" and unit.isAutomated():
					continue
''', '''				if _cfg.get("killhuman") == "auto" and unit.isAutomated():
					continue
				if _cfg.get("killhuman") == "autoset" and unit.getID() in _autosetIds:
					continue
''')
compile(t.replace('\r\n', '\n'), P, 'exec')
for i, line in enumerate(t.replace('\r\n', '\n').split('\n')):
    assert not line.startswith(' '), 'space-indented line %d' % (i + 1)
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok')
