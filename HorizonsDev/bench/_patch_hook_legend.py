# -*- coding: utf-8 -*-
"""One-off: the benchmark hook also logs each player's civilization / leader Type, and the help-text dump gets a
legend of the game's icon glyphs.  Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if 'DUMP symbols' in t:
    raise SystemExit('already there')


def rep(a, b):
    global t
    assert t.count(a) == 1, (a[:60], t.count(a))
    t = t.replace(a, b)


# 1. civilization and leader of every player
rep('''				_w("  player %2d %-22s cities %3d units %4d%s" % (i, nm, pl.getNumCities(), pl.getNumUnits(), ["", "  (human)"][pl.isHuman()]))''',
    '''				try:
					civ = GC.getCivilizationInfo(pl.getCivilizationType()).getType().replace("CIVILIZATION_", "")
					ldr = GC.getLeaderHeadInfo(pl.getLeaderType()).getType().replace("LEADER_", "")
				except:
					civ = ldr = "?"
				_w("  player %2d %-22s cities %3d units %4d  %s / %s%s" % (i, nm, pl.getNumCities(), pl.getNumUnits(), civ, ldr, ["", "  (human)"][pl.isHuman()]))''')

# 2. glyph legend at the end of the dump
rep('''	f.close()
	_w("DUMP done in %.1f s, %d errors" % (time.clock() - t0, nErr[0]))''',
    '''	# legend: which character the game font uses for each icon
	nSym = 0
	try:
		import CvPythonExtensions as CPE
		GAME = GC.getGame()
		for nm in dir(CPE.FontSymbols):
			if nm.endswith("_CHAR"):
				try:
					f.write("symbol\\t%d\\t%s\\n" % (GAME.getSymbolID(getattr(CPE.FontSymbols, nm)), nm))
					nSym += 1
				except:
					pass
		for i in xrange(CPE.YieldTypes.NUM_YIELD_TYPES):
			f.write("symbol\\t%d\\t%s\\n" % (GC.getYieldInfo(i).getChar(), GC.getYieldInfo(i).getType()))
			nSym += 1
		for i in xrange(CPE.CommerceTypes.NUM_COMMERCE_TYPES):
			f.write("symbol\\t%d\\t%s\\n" % (GC.getCommerceInfo(i).getChar(), GC.getCommerceInfo(i).getType()))
			nSym += 1
		for i in xrange(GC.getNumBonusInfos()):
			c = GC.getBonusInfo(i).getChar()
			if c > 0:
				f.write("symbol\\t%d\\t%s\\n" % (c, GC.getBonusInfo(i).getType()))
				nSym += 1
		for i in xrange(GC.getNumReligionInfos()):
			f.write("symbol\\t%d\\t%s\\n" % (GC.getReligionInfo(i).getChar(), GC.getReligionInfo(i).getType()))
			nSym += 1
	except:
		_fail("dump symbols")
	_w("DUMP symbols: %d" % nSym)
	f.close()
	_w("DUMP done in %.1f s, %d errors" % (time.clock() - t0, nErr[0]))''')
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok')
