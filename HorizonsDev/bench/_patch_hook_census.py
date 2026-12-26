# -*- coding: utf-8 -*-
"""One-off: two additions to the test hook for looking at automated units.

  census=1         after loading a save, list the human player's units by automation type and unit type
  killhuman=auto   remove only the human player's units that are NOT automated (killhuman=1 removes all), so that a
                   turn can be timed and profiled with the automated workers / patrols / hunters left in

Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if 'CENSUS' in t:
    raise SystemExit('already there')
NL = '\r\n' if '\r\n' in t else '\n'
old = t


def rep(a, b):
    global t
    a = a.replace('\r\n', '\n').replace('\n', NL)
    b = b.replace('\r\n', '\n').replace('\n', NL)
    assert t.count(a) == 1, (a[:70], t.count(a))
    t = t.replace(a, b)


rep('''		if kind == "LOAD" and _cfg.get("killhuman") == "1":
''', '''		if kind == "LOAD" and _cfg.get("census") == "1":
			pl = GC.getPlayer(GAME.getActivePlayer())
			byAuto = {}
			byType = {}
			for unit in pl.units():
				try:
					iAuto = unit.getGroup().getAutomateType()
				except:
					iAuto = -2
				sType = GC.getUnitInfo(unit.getUnitType()).getType().replace("UNIT_", "")
				try:
					sAI = GC.getUnitAIInfo(unit.getUnitAIType()).getType().replace("UNITAI_", "")
				except:
					sAI = str(unit.getUnitAIType())
				byAuto[iAuto] = byAuto.get(iAuto, 0) + 1
				k = (iAuto, sType, sAI)
				byType[k] = byType.get(k, 0) + 1
			_w("CENSUS player %d: %d units; by automation type (-1 = not automated): %s" % (GAME.getActivePlayer(), pl.getNumUnits(), sorted(byAuto.items())))
			rows = [(n, k) for k, n in byType.items()]
			rows.sort()
			rows.reverse()
			for n, k in rows[:60]:
				_w("CENSUS %4d  auto=%d  %s  (%s)" % (n, k[0], k[1], k[2]))
		if kind == "LOAD" and _cfg.get("killhuman") in ("1", "auto"):
''')
rep('''			us = []
			for unit in pl.units():
				us.append(unit)
			for unit in us:
				unit.kill(False, -1)
''', '''			us = []
			for unit in pl.units():
				if _cfg.get("killhuman") == "auto" and unit.isAutomated():
					continue
				us.append(unit)
			for unit in us:
				unit.kill(False, -1)
''')
compile(t.replace('\r\n', '\n'), P, 'exec')
for i, line in enumerate(t.replace('\r\n', '\n').split('\n')):
    assert not line.startswith(' '), 'space-indented line %d' % (i + 1)
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok, %d -> %d lines' % (old.count('\n'), t.count('\n')))
