# -*- coding: utf-8 -*-
"""One-off: autoset=<unit type prefix>:<automation number>[,<prefix>:<number>...] for the test hook.  After loading a
save (in memory only) it switches the human player's units whose type starts with the prefix (without "UNIT_") to
that automation, e.g. autoset=POLICE_DOG:7,SWAT:7 (0 build, 3 explore, 5 pillage, 6 hunt, 7 city defense,
8 border patrol).  Applied before killhuman, so killhuman=auto keeps them.  Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if 'AUTOSET' in t:
    raise SystemExit('already there')
NL = '\r\n' if '\r\n' in t else '\n'
a = '''		if kind == "LOAD" and _cfg.get("census") == "1":
'''
b = '''		if kind == "LOAD" and _cfg.get("autoset"):
			pl = GC.getPlayer(GAME.getActivePlayer())
			rules = []
			for part in _cfg["autoset"].split(","):
				if ":" in part:
					rules.append((part.split(":")[0].strip(), int(part.split(":")[1])))
			n = 0
			for unit in pl.units():
				sType = GC.getUnitInfo(unit.getUnitType()).getType().replace("UNIT_", "")
				for sPrefix, iAuto in rules:
					if sType.startswith(sPrefix):
						unit.getGroup().setAutomateType(iAuto)
						n += 1
						break
			_w("AUTOSET %s: %d units switched to automation" % (_cfg["autoset"], n))
''' + a
a = a.replace('\n', NL)
b = b.replace('\n', NL)
assert t.count(a) == 1
t = t.replace(a, b)
compile(t.replace('\r\n', '\n'), P, 'exec')
for i, line in enumerate(t.replace('\r\n', '\n').split('\n')):
    assert not line.startswith(' '), 'space-indented line %d' % (i + 1)
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok')
