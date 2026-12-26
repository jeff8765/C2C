# Python 2.4 (the game's python24.dll, through staging\SW\_work\py_check\run_py24.ps1): import round 16's three modules
# AS INSTALLED in the sandbox game (HZ_DIR = <sbx>\game), with stubs for the game API only, and compile the installed
# CvRandomEventInterface.py (SW's "sunward" block in it). r16-census, round 16 Stage B 2026-12-08 (round 15's py24_sbx_import.py).
# Writes only HZ_OUT.
import sys
ModuleType = type(sys)
G = HZ_DIR
CONTRIB = G + '/Assets/Python/Contrib'
STAGED = G + '/HorizonsDev/staging'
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
for f in ('HzSunward.py', 'HzSunwardData.py', 'HzSunwardScreen.py'):
	# the embedded python24.dll has no standard library (no re): a plain identifier scan
	word = []
	for ch in read(CONTRIB + '/' + f) + ' ':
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
# Python 2.4 cannot suppress bytecode: an import writes <module>.pyc beside the module (patch 13.1's live run
# 2026-12-06 15:43 left three in Assets\Python\Contrib). Remember which .pyc existed; remove the ones this run makes.
import nt
MODS = ('HzSunwardData', 'HzSunward', 'HzSunwardScreen')
PYC_BEFORE = {}
for m in MODS:
	try:
		nt.stat(CONTRIB + '/' + m + '.pyc')
		PYC_BEFORE[m] = 1
	except OSError:
		pass
err = Sink()
old = sys.stderr
sys.stderr = err
mods = {}
for m in ('HzSunwardData', 'HzSunward', 'HzSunwardScreen'):
	try:
		mods[m] = __import__(m)
		check('import %s from the sandbox game (%s)' % (m, mods[m].__file__.replace('\\', '/').split('/Assets/')[-1]), 1)
	except Exception, e:
		check('import %s' % m, 0, '%s: %s' % (e.__class__.__name__, e))
sys.stderr = old
for m in MODS:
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
for m, b in (('HzSunward', 'SW'), ('HzSunwardData', 'SW'), ('HzSunwardScreen', 'SU')):
	inst = read(CONTRIB + '/' + m + '.py')
	src = read(STAGED + '/' + b + '/Python/Contrib/' + m + '.py')
	check('%s.py installed = staging/%s copy (%d bytes)' % (m, b, len(inst)), inst == src)
rei = read(G + '/Assets/Python/EntryPoints/CvRandomEventInterface.py')
check('CvRandomEventInterface.py holds the sunward fence once', rei.count('# horizons-sunward begin') == 1 and rei.count('# horizons-sunward end') == 1)
try:
	compile(rei.replace('\r\n', '\n'), 'CvRandomEventInterface.py', 'exec')
	check('CvRandomEventInterface.py (with the sunward block) compiles under Python 2.4', 1)
except SyntaxError, e:
	check('CvRandomEventInterface.py compiles', 0, str(e))
ini = read(G + '/Assets/Config/init.xml')
check('init.xml loads HzSunward once', ini.count('module="HzSunward"') == 1 and ini.count('horizons-sunward begin') == 1)
check('round 15 untouched: the voyages fence still once in CvRandomEventInterface.py and in init.xml',
      rei.count('# horizons-voyages begin') == 1 and ini.count('horizons-voyages begin') == 1)
check('the sunward block comes after the voyages block in both files',
      rei.find('# horizons-voyages end') < rei.find('# horizons-sunward begin') and
      ini.find('horizons-voyages end') < ini.find('horizons-sunward begin'))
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
