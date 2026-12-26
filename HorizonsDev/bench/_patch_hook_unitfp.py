# -*- coding: utf-8 -*-
"""One-off: unitfp=<seconds> for the test hook.  That many seconds after the human player's turn processing ended
(after loading a save) it writes one "UNITFP" line: a digest of where every unit of that player stands, and of the
route and improvement on every plot the player owns.  Two runs from the same save must give the same line if
automated units (workers above all) behave the same.  Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if 'UNITFP' in t:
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
_ufpAt = [None]
''')
rep('''def onGameUpdate(argsList):
	global _qlTicks, _qlTries
''', '''def _unitFingerprint():
	from CvPythonExtensions import CyGlobalContext
	GC = CyGlobalContext()
	GAME = GC.getGame()
	MAP = GC.getMap()
	iPlayer = GAME.getActivePlayer()
	pl = GC.getPlayer(iPlayer)
	h = 17
	n = 0
	for unit in pl.units():
		for x in (unit.getID(), unit.getX(), unit.getY(), unit.getUnitType()):
			h = (h * 1000003 + x) & 0x3FFFFFFF
		n += 1
	hp = 17
	nRoute = nImp = nOwn = 0
	for i in xrange(MAP.numPlots()):
		plot = MAP.plotByIndex(i)
		if plot.getOwner() == iPlayer:
			nOwn += 1
			r = plot.getRouteType()
			m = plot.getImprovementType()
			if r >= 0:
				nRoute += 1
			if m >= 0:
				nImp += 1
			hp = (hp * 1000003 + (i * 7 + r) * 1009 + m) & 0x3FFFFFFF
	_w("UNITFP units=%d unithash=%08x plots=%d routes=%d improvements=%d plothash=%08x" % (n, h, nOwn, nRoute, nImp, hp))


def onGameUpdate(argsList):
	global _qlTicks, _qlTries
	if _ufpAt[0] is not None and time.clock() >= _ufpAt[0]:
		_ufpAt[0] = None
		try:
			_unitFingerprint()
		except:
			_fail("unit fingerprint")
''')
rep('''			_w("P %d end %.2f @%.2f" % (argsList[1], dt, time.clock()))
''', '''			_w("P %d end %.2f @%.2f" % (argsList[1], dt, time.clock()))
		if _loaded[0] and _cfg.get("unitfp") and argsList[1] == 0 and _ufpAt[0] is None:
			_ufpAt[0] = time.clock() + float(_cfg["unitfp"])
''')
compile(t.replace('\r\n', '\n'), P, 'exec')
for i, line in enumerate(t.replace('\r\n', '\n').split('\n')):
    assert not line.startswith(' '), 'space-indented line %d' % (i + 1)
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok')
