# -*- coding: utf-8 -*-
"""One-off: the help-text dump's glyph legend also lists the property icons (crime, disease, education ...).
Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
t = io.open(P, encoding='utf-8', newline='').read()
if 'getNumPropertyInfos' in t:
    raise SystemExit('already there')
a = '''	except:
		_fail("dump symbols")
	_w("DUMP symbols: %d" % nSym)'''
b = '''	except:
		_fail("dump symbols")
	try:
		for i in xrange(GC.getNumPropertyInfos()):
			f.write("symbol\\t%d\\t%s\\n" % (GC.getPropertyInfo(i).getChar(), GC.getPropertyInfo(i).getType()))
			nSym += 1
	except:
		_fail("dump property symbols")
	_w("DUMP symbols: %d" % nSym)'''
assert t.count(a) == 1
t = t.replace(a, b)
io.open(P, 'w', encoding='utf-8', newline='').write(t)
print('ok')
