# -*- coding: utf-8 -*-
"""One-off: control key fingerprint=1|2 for the test hook.

  fingerprint=1   every "T" line gets fp=<hash>: a digest of every city of every player (population, stored food and
                  production, culture, yields, commerce, happiness, health, building count, maintenance, connected
                  resources, what is being built) plus each player's gold, research and upkeep.
  fingerprint=2   as 1, and in addition one "FP" line per player right after loading a save and after each player's
                  turn, with a sweep over every building type per city (owned / active / can be built), and one line
                  per city in <log>.cities.tsv.

Two runs from the same save or the same seeds must give the same numbers if the game DLL behaves the same.
Not for timing runs (the sweep itself takes seconds and warms caches).  Run only while the game is not running."""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if '_fpPlayer' in t:
    raise SystemExit('already there')
NL = '\r\n' if '\r\n' in t else '\n'
old = t


def norm(s):
    s = s.replace('\r\n', '\n')
    for line in s.split('\n'):
        assert not line.startswith(' '), 'space-indented line in patch text: %r' % line
    return s.replace('\n', NL)


def rep(a, b):
    global t
    a, b = norm(a), norm(b)
    assert t.count(a) == 1, (a[:70], t.count(a))
    t = t.replace(a, b)


FUNCS = '''def _fpCity(GC, city, iPlayer, level):
	v = [city.getID(), city.getX(), city.getY(), city.getPopulation(), city.getFood(), city.getProductionProgress(),
		city.getCulture(iPlayer), city.getYieldRate(0), city.getYieldRate(1), city.getYieldRate(2),
		city.getCommerceRate(0), city.getCommerceRate(1), city.getCommerceRate(2), city.getCommerceRate(3),
		city.happyLevel(), city.unhappyLevel(0), city.goodHealth(), city.badHealth(False),
		city.getNumBuildings(), city.getMaintenance(), city.getGreatPeopleProgress()]
	try:
		nm = city.getProductionName().encode("ascii", "replace")
	except:
		nm = "?"
	s = 0
	for ch in nm:
		s = (s * 31 + ord(ch)) & 0x3FFFFFFF
	v.append(s)
	n = 0
	hb = 7
	for b in xrange(GC.getNumBonusInfos()):
		if city.hasBonus(b):
			n += 1
			hb = (hb * 31 + b) & 0x3FFFFFFF
	v.append(n)
	v.append(hb)
	if level == "2":
		nHas = nActive = nCan = 0
		h1 = h2 = 7
		for b in xrange(GC.getNumBuildingInfos()):
			if city.hasBuilding(b):
				nHas += 1
				if city.isActiveBuilding(b):
					nActive += 1
					h1 = (h1 * 31 + b) & 0x3FFFFFFF
			elif city.canConstruct(b, False, False, False):
				nCan += 1
				h2 = (h2 * 31 + b) & 0x3FFFFFFF
		v += [nHas, nActive, h1, nCan, h2]
	return v


def _fpPlayer(GC, iPlayer, level, rows):
	pl = GC.getPlayer(iPlayer)
	h = 17
	n = 0
	for city in pl.cities():
		v = _fpCity(GC, city, iPlayer, level)
		for x in v:
			h = (h * 1000003 + int(x)) & 0x3FFFFFFF
		n += 1
		if rows is not None:
			rows.append((iPlayer, v))
	x = [n, pl.getNumUnits(), pl.getGold(), pl.getTotalPopulation(), pl.getCurrentResearch()]
	try:
		x.append(pl.calculateGoldRate())
		x.append(pl.calculateBaseNetResearch())
		x.append(pl.getTotalMaintenance())
		x.append(pl.getCulture())
	except:
		x.append(-999)
	for y in x:
		h = (h * 1000003 + int(y)) & 0x3FFFFFFF
	return h, x


def _fpTurn():
	if _cfg.get("fingerprint") not in ("1", "2"):
		return ""
	try:
		from CvPythonExtensions import CyGlobalContext
		GC = CyGlobalContext()
		hAll = 17
		for i in xrange(GC.getMAX_PC_PLAYERS()):
			if GC.getPlayer(i).isAlive():
				h, x = _fpPlayer(GC, i, "1", None)
				hAll = (hAll * 1000003 + h) & 0x3FFFFFFF
		return " fp=%08x" % hAll
	except:
		_fail("fingerprint turn")
		return " fp=error"


def _fpReport(iPlayer, tag):
	from CvPythonExtensions import CyGlobalContext
	GC = CyGlobalContext()
	t0 = time.clock()
	rows = []
	h, x = _fpPlayer(GC, iPlayer, "2", rows)
	_w("FP %s player=%d hash=%08x cities=%d units=%d gold=%d pop=%d research=%d rates=%s (%.1f s)" % (
		tag, iPlayer, h, x[0], x[1], x[2], x[3], x[4], "/".join([str(y) for y in x[5:]]), time.clock() - t0))
	try:
		f = open(_logPath + ".cities.tsv", "a")
		for iP, v in rows:
			f.write("%s\\t%d\\t%s\\n" % (tag, iP, "\\t".join([str(y) for y in v])))
		f.close()
	except:
		_fail("fingerprint file")


def onBeginGameTurn(argsList):'''
assert '\t' in FUNCS
rep('def onBeginGameTurn(argsList):', FUNCS)

# the per-turn digest on the T line
rep('''pop=%d gold=%d score=%d" % (iTurn - 1, dt, nAlive, nCities, nUnits, nPop, nGold, nScore))''',
    '''pop=%d gold=%d score=%d%s" % (iTurn - 1, dt, nAlive, nCities, nUnits, nPop, nGold, nScore, _fpTurn()))''')

# per-player report after each player's turn
rep('''			if dt > r[2]:
				r[2] = dt
	_tPlayer = None
''', '''			if dt > r[2]:
				r[2] = dt
	_tPlayer = None
	if _cfg.get("fingerprint") == "2" and not _done and _qlTicks < 0:
		try:
			_fpReport(argsList[1], "t%d" % argsList[0])
		except:
			_fail("fingerprint player")
''')

# per-player report right after loading a save (before anything is changed)
rep('''		if kind == "LOAD" and _cfg.get("savetest"):''',
    '''		if kind == "LOAD" and _cfg.get("fingerprint") == "2":
			for i in xrange(GC.getMAX_PC_PLAYERS()):
				if GC.getPlayer(i).isAlive():
					_fpReport(i, "load")
		if kind == "LOAD" and _cfg.get("savetest"):''')


def compiles(src, what):
    try:
        compile(src.replace('\r\n', '\n'), P, 'exec')
        return True
    except SyntaxError as e:
        print('compile check (%s): %s line %s' % (what, e.msg, e.lineno))
        return False


if compiles(old, 'before'):
    if not compiles(t, 'after'):
        raise SystemExit('patched text does not compile - nothing written')
    print('compile check ok')
else:
    print('(the hook cannot be syntax-checked with this Python; skipped)')
for i, line in enumerate(t.replace('\r\n', '\n').split('\n')):
    assert not line.startswith(' '), 'space-indented line %d' % (i + 1)
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok, %d -> %d lines' % (old.count('\n'), t.count('\n')))
