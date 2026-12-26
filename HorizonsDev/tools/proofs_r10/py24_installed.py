# Python 2.4 syntax check of the Assets Python files round 10 changes, AS AN INSTALL LEAVES THEM in a mod root (HZ_DIR,
# e.g. a sandbox). Run inside the game's python24.dll by HorizonsDev\staging\QP\py_check\run_py24.ps1 (the game is NOT
# started; 32-bit Windows PowerShell):
#   powershell -File run_py24.ps1 -Script <this file> -Dir <mod root> -Out <result file>
FILES = [
	"Assets/Python/CvGameUtils.py",
	"Assets/Python/EntryPoints/CvRandomEventInterface.py",
	"Assets/Python/Contrib/HzAtlas.py",
	"Assets/Python/Contrib/HzTapestry.py",
	"Assets/Python/Contrib/HzFirmament.py",
]
out = open(HZ_OUT, "w")
for rel in FILES:
	p = HZ_DIR + "/" + rel
	try:
		src = open(p).read().replace("\r\n", "\n")
	except IOError, e:
		out.write("MISSING %s\n" % rel)
		continue
	try:
		if not src.endswith("\n"):
			src = src + "\n"
		compile(src, p, "exec")
		out.write("OK %s (%d lines, %d round-10 lines)\n" % (rel, len(src.split("\n")), src.count("# Horizons r10 Strata (was: ")))
	except SyntaxError, e:
		out.write("SYNTAX ERROR %s: %s\n" % (rel, e))
	except Exception, e:
		out.write("ERROR %s: %s\n" % (rel, e))
out.close()
