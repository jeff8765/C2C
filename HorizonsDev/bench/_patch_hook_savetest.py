# -*- coding: utf-8 -*-
"""One-off: add the 'savetest' option to the benchmark hook (times how long the game takes to write a save).
Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if 'savetest' in t:
    raise SystemExit('already there')
a = '''		if kind == "LOAD" and _cfg.get("killhuman") == "1":'''
b = '''		if kind == "LOAD" and _cfg.get("savetest"):
			# how long does writing a save of this game take?  (twice: the second one has warm caches)
			for k in (1, 2):
				t0 = time.clock()
				GAME.saveGame(_cfg["savetest"])
				_w("SAVETEST %d: %.2f s, %d bytes" % (k, time.clock() - t0, os.path.getsize(_cfg["savetest"])))
		if kind == "LOAD" and _cfg.get("killhuman") == "1":'''
assert t.count(a) == 1
t = t.replace(a, b)
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok')
