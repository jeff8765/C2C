# Patch 15.1: the four installed Python files compile under the game's Python 2.4 (compile() only: nothing is imported,
# no .pyc is written). Run by run_py24.ps1 with HZ_DIR = the mod folder.
lines = []
bad = 0
for name in ('HzHistory.py', 'HzDeepTime.py', 'HzVoyages.py', 'HzVoyagesScreen.py'):
	p = HZ_DIR + '/Assets/Python/Contrib/' + name
	f = open(p, 'rb')
	src = f.read().replace('\r\n', '\n')
	f.close()
	try:
		compile(src, p, 'exec')
		lines.append('PASS  %s compiles under Python 2.4 (%d bytes)' % (name, len(src)))
	except SyntaxError, e:
		bad = bad + 1
		lines.append('FAIL  %s: %s' % (name, e))
lines.append('RESULT: 4 checks, %d failed' % bad)
o = open(HZ_OUT, 'w')
o.write('\n'.join(lines) + '\n')
o.close()
