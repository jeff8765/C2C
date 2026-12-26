# -*- coding: utf-8 -*-
"""One-off: the savetest of the test hook can wait first (savedelay=N seconds, so that the profiler has time to attach)
and writes its second save to "<file>.2nd" (to see whether the second save is a real one).
Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if 'savedelay' in t:
    raise SystemExit('already there')
NL = '\r\n' if '\r\n' in t else '\n'
old = t
a = '''			for k in (1, 2):
				t0 = time.clock()
				GAME.saveGame(_cfg["savetest"])
				_w("SAVETEST %d: %.2f s, %d bytes" % (k, time.clock() - t0, os.path.getsize(_cfg["savetest"])))
'''
b = '''			if _cfg.get("savedelay"):
				_w("SAVEDELAY %s s" % _cfg["savedelay"])
				time.sleep(float(_cfg["savedelay"]))
			for k in (1, 2):
				sp = _cfg["savetest"]
				if k == 2:
					sp = sp + ".2nd"
				t0 = time.clock()
				GAME.saveGame(sp)
				dt = time.clock() - t0
				try:
					sz = os.path.getsize(sp)
				except:
					sz = -1
				_w("SAVETEST %d: %.2f s, %d bytes" % (k, dt, sz))
'''
a = a.replace('\r\n', '\n').replace('\n', NL)
b = b.replace('\r\n', '\n').replace('\n', NL)
assert '\t\t\tfor k' in a and t.count(a) == 1, t.count(a)
t = t.replace(a, b)
compile(t.replace('\r\n', '\n'), P, 'exec')
for i, line in enumerate(t.replace('\r\n', '\n').split('\n')):
    assert not line.startswith(' '), 'space-indented line %d' % (i + 1)
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok, %d -> %d lines' % (old.count('\n'), t.count('\n')))
