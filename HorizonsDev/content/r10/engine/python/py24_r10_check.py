# Python 2.4 syntax check (run inside the game's python24.dll by HorizonsDev\staging\QP\py_check\run_py24.ps1; the game
# is NOT started): the three Assets Python files as strata_py_patch.py leaves them (patched COPIES in the scratchpad) and
# the round-10 engine scenarios.  Paths relative to HZ_DIR (the mod root) or absolute.
FILES = [
	"C:/Users/jeffr/AppData/Local/Temp/claude/7acef40f1dccca9d/c6da7ce4-0fa7-499f-a4cf-8a8d5673dea4/scratchpad/pytest/Assets/Python/CvGameUtils.py",
	"C:/Users/jeffr/AppData/Local/Temp/claude/7acef40f1dccca9d/c6da7ce4-0fa7-499f-a4cf-8a8d5673dea4/scratchpad/pytest/Assets/Python/EntryPoints/CvRandomEventInterface.py",
	"C:/Users/jeffr/AppData/Local/Temp/claude/7acef40f1dccca9d/c6da7ce4-0fa7-499f-a4cf-8a8d5673dea4/scratchpad/pytest/Assets/Python/Contrib/HzAtlas.py",
	"HorizonsDev/content/r10/engine/core1/strata_core1_layers.py",
	"HorizonsDev/content/r10/engine/core2/strata_core2_tests.py",
	"HorizonsDev/content/r10/engine/ai/strata_ai_tests.py",
	"HorizonsDev/content/r10/engine/gfx/strata_gfx_tests.py",
]
out = open(HZ_OUT, "w")
for rel in FILES:
	if rel[1:2] == ":":
		p = rel
	else:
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
		out.write("OK %s (%d lines)\n" % (rel, len(src.split("\n"))))
	except SyntaxError, e:
		out.write("SYNTAX ERROR %s: %s\n" % (rel, e))
	except Exception, e:
		out.write("ERROR %s: %s\n" % (rel, e))
out.close()
