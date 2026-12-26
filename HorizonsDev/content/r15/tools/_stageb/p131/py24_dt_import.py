# Python 2.4 (the game's python24.dll, through content\r15\staging\LV\_work\py_check\run_py24.ps1): patch 13.1 - import
# HzDeepTimeData, HzDeepTime and HzDeepTimeRules AS INSTALLED in a game folder (HZ_DIR = the sandbox game or the mod
# folder), with stubs for the game API only; each installed file = its staged copy; the World tab registration (round
# 13's note c). r14-tools 2026-12-06. Writes only HZ_OUT. The embedded python24.dll has no standard library.
import sys
ModuleType = type(sys)
G = HZ_DIR
CONTRIB = G + '/Assets/Python/Contrib'
STAGED = G + '/HorizonsDev/staging'
FILES = (('HzDeepTimeData', 'DT'), ('HzDeepTime', 'DT'), ('HzDeepTimeRules', 'DM'))
RES = []


def check(name, ok, detail=''):
	RES.append((name, bool(ok), str(detail)))


def read(p):
	f = open(p, 'rb')
	d = f.read()
	f.close()
	return d


class Dummy(object):
	def __init__(self, *a, **k):
		pass

	def __call__(self, *a, **k):
		return Dummy()

	def __getattr__(self, n):
		if n.startswith('__'):
			raise AttributeError(n)
		return Dummy()

	def __int__(self):
		return 0

	def __nonzero__(self):
		return False


class Sink:
	def __init__(self):
		self.lines = []

	def write(self, s):
		self.lines.append(s)


names = {}
WORDCH = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_'
for m, b in FILES:
	word = []
	for ch in read(CONTRIB + '/' + m + '.py') + ' ':
		if ch in WORDCH:
			word.append(ch)
			continue
		w = ''.join(word)
		word = []
		if w[:2] == 'Cy' and w[2:3].isalpha() or (w[:1].isupper() and (w[-4:] == 'Type' or w[-5:] == 'Types') and w.replace('_', '').isalpha()):
			names[w] = 1
ext = ModuleType('CvPythonExtensions')
for n in names.keys():
	setattr(ext, n, Dummy())
ext.CyGlobalContext = Dummy
sys.modules['CvPythonExtensions'] = ext
sys.path.insert(0, CONTRIB)
# Python 2.4 cannot suppress bytecode: an import writes <module>.pyc beside the module (live run 2026-12-06 15:43 left
# three in Assets\Python\Contrib, deleted at once). Remember which .pyc existed; remove the ones this run makes.
import nt
PYC_BEFORE = {}
for m, b in FILES:
	try:
		nt.stat(CONTRIB + '/' + m + '.pyc')
		PYC_BEFORE[m] = 1
	except OSError:
		pass
err = Sink()
old = sys.stderr
sys.stderr = err
for m, b in FILES:
	try:
		mod = __import__(m)
		check('import %s from the installed game (%s)' % (m, mod.__file__.replace('\\', '/').split('/Assets/')[-1]), 1)
	except Exception, e:
		check('import %s' % m, 0, '%s: %s' % (e.__class__.__name__, e))
sys.stderr = old
for m, b in FILES:
	inst = read(CONTRIB + '/' + m + '.py')
	src = read(STAGED + '/' + b + '/Python/Contrib/' + m + '.py')
	check('%s.py installed = staging/%s copy (%d bytes)' % (m, b, len(inst)), inst == src)
for m, b in FILES:
	if not PYC_BEFORE.has_key(m):
		try:
			nt.remove(CONTRIB + '/' + m + '.pyc')
		except OSError:
			pass
	try:
		nt.stat(CONTRIB + '/' + m + '.pyc')
		left = PYC_BEFORE.has_key(m)
	except OSError:
		left = 1
	check('%s.pyc: none left behind by this run' % m, left)
dt = read(CONTRIB + '/HzDeepTime.py')
check('HzDeepTime registers its World tab (registerTab(2, "HzHistTabWorld", ...))', dt.find('registerTab(2, "HzHistTabWorld"') >= 0)
out = open(HZ_OUT, 'w')
out.write('interpreter: Python %s\n' % sys.version.split()[0])
bad = 0
for n, ok, d in RES:
	out.write('%s  %s%s\n' % ((ok and 'PASS') or 'FAIL', n, (d and (' - ' + d)) or ''))
	if not ok:
		bad = bad + 1
out.write('RESULT: %d checks, %d failed\n' % (len(RES), bad))
out.write('--- stderr while importing (first 20 lines) ---\n' + ''.join(err.lines[:20]))
out.close()
