# Proof (a) of batch LG: every Python file LG delivers or patches COMPILES in the game's own interpreter.
# Runs under python24.dll (run_py24.ps1 -Script compile_lg.py -Dir <scratch dir> -Out <result>) and under Python 3
# (python compile_lg.py <dir> <result>). HZ_DIR = a folder prepared by prepare_compile.py: the batch's two modules,
# the wrappers, and the three core files AFTER apply_core_patch_lg.py, listed one name per line in files.txt (the
# embedded interpreter has no standard library: no os.listdir). Each file is compiled with the builtin compile() -
# nothing is imported or run.
import sys

if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]


def read(path):
	f = open(path, 'rb')
	data = f.read()
	f.close()
	if not isinstance(data, str):
		data = data.decode('latin-1')
	return data.replace('\r\n', '\n')


lines = []
lines.append('interpreter: Python %s' % sys.version.split()[0])
n = 0
bad = 0
for name in read(HZ_DIR + '/files.txt').split('\n'):
	name = name.strip()
	if not name:
		continue
	src = read(HZ_DIR + '/' + name)
	if not src.endswith('\n'):
		src = src + '\n'
	n = n + 1
	try:
		compile(src, name, 'exec')
		lines.append('OK       %s (%d lines)' % (name, src.count('\n')))
	except SyntaxError:
		bad = bad + 1
		e = sys.exc_info()[1]
		lines.append('SYNTAX   %s: %s' % (name, e))
lines.append('RESULT: %d files compiled, %d failed' % (n, bad))
out = open(HZ_OUT, 'w')
out.write('\n'.join(lines) + '\n')
out.close()
