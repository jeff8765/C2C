# -*- coding: utf-8 -*-
"""One-off: the per-turn benchmark lines also carry a small fingerprint of the game state (total population, gold,
score), so that two runs with the same seeds can be compared turn by turn (same DLL behaviour = same numbers).
Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if 'pop=%d gold=%d' in t:
    raise SystemExit('already there')


def rep(a, b):
    global t
    assert t.count(a) == 1, (a[:60], t.count(a))
    t = t.replace(a, b)


rep('''			GAME, MAP, nAlive, nCities, nUnits = _gameInfo()
			_turns.append((iTurn - 1, dt))
			_w("T %d %.3f players=%d cities=%d units=%d" % (iTurn - 1, dt, nAlive, nCities, nUnits))''',
    '''			GAME, MAP, nAlive, nCities, nUnits = _gameInfo()
			_turns.append((iTurn - 1, dt))
			nPop = nGold = nScore = 0
			try:
				from CvPythonExtensions import CyGlobalContext
				GC2 = CyGlobalContext()
				for i in xrange(GC2.getMAX_PC_PLAYERS()):
					pl = GC2.getPlayer(i)
					if pl.isAlive():
						nPop += pl.getTotalPopulation()
						nGold += pl.getGold()
						nScore += GAME.getPlayerScore(i)
			except:
				pass
			_w("T %d %.3f players=%d cities=%d units=%d pop=%d gold=%d score=%d" % (iTurn - 1, dt, nAlive, nCities, nUnits, nPop, nGold, nScore))''')
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok')
