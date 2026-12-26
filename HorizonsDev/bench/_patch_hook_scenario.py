# -*- coding: utf-8 -*-
"""Adds the control key  scenario=<python file>  to the in-game hook (Assets\Python\Contrib\HorizonsBench.py).

The file is executed inside the game (Python 2.4) when a new game has started or a saved game has loaded, with the
names  log(text), cfg (the control dictionary), fail(where)  predefined.  If it defines onStart() that is called once;
if it defines onTurn(iTurn) that is called at the beginning of every game turn.  Used for functional tests that have
to build a situation the AI would need hundreds of turns to reach (found a city in orbit, give techs and buildings,
read yields).  Never edit the hook while the game runs.
"""
import io, os, sys
P = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
s = io.open(P, encoding='latin-1', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
if '_scenarioLoad' in s:
    print('already patched'); sys.exit(0)

def sub(old, new, count=1):
    global s
    old = old.replace('\n', nl); new = new.replace('\n', nl)
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)

sub('_loaded = [False]\n', '_loaded = [False]\n_scn = {}\n')
sub('def onGameStart(argsList):\n', '''def _scenarioLoad():
	p = _cfg.get("scenario")
	if not p:
		return
	try:
		ns = {"log": _w, "cfg": _cfg, "fail": _fail}
		execfile(p, ns)
		_scn.clear()
		_scn.update(ns)
		_w("SCENARIO loaded %s" % p)
		fn = ns.get("onStart")
		if fn is not None:
			t0 = time.clock()
			fn()
			_w("SCENARIO onStart done in %.2f s" % (time.clock() - t0))
	except:
		_fail("scenario")


def _scenarioTurn(iTurn):
	fn = _scn.get("onTurn")
	if fn is None:
		return
	try:
		fn(iTurn)
	except:
		_fail("scenario onTurn %d" % iTurn)


def onGameStart(argsList):
''')
sub('''	try:
		_dump()
	except:
		_fail("dump")
''', '''	try:
		_dump()
	except:
		_fail("dump")
	if not _cfg.get("loadfile"):
		_scenarioLoad()
''')
sub('''	_loaded[0] = True
	_w("LOADED @%.2f" % time.clock())
''', '''	_loaded[0] = True
	_w("LOADED @%.2f" % time.clock())
	_scenarioLoad()
''')
sub('''		_tTurn = now
		if _iStartTurn is not None and iTurn - _iStartTurn >= int(_cfg.get("turns", "20")):
''', '''		_scenarioTurn(iTurn)
		_tTurn = time.clock()
		if _iStartTurn is not None and iTurn - _iStartTurn >= int(_cfg.get("turns", "20")):
''')
io.open(P, 'w', encoding='latin-1', newline='').write(s)
print('patched', P)
