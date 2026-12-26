# Python 2.4 syntax check of the round-10 E1 scenario (run inside the game's python24.dll, game NOT started), plus a
# check that the modules it imports (md5) are built into python24.dll.  (r10-bench, 2026-11-16)
FILES = [
	"HorizonsDev/content/r10/engine/core1/strata_core1_layers.py",
	"HorizonsDev/content/r10/engine/core1/e1_candump.py",
	"HorizonsDev/content/r10/engine/core1/e1_detdump.py",
	"HorizonsDev/content/r10/engine/core1/e1_optpic.py",
	"HorizonsDev/content/r10/engine/core1/n2_stream.py",
	"HorizonsDev/content/r10/engine/core1/n2_stream2.py",
	"HorizonsDev/content/r10/engine/rc3run/strata_core2_tests_c7.py",
	"HorizonsDev/content/r10/engine/rc3run/strata_core2_tests_rc3.py",
	"HorizonsDev/content/r10/engine/rc3run/strata_core2_tests_rc3b.py",
	"HorizonsDev/content/r10/engine/rc3run/strata_core2_tests_rc3c.py",
	"HorizonsDev/content/r10/engine/ai/strata_ai_tests.py",
	"HorizonsDev/content/r10/engine/rc3run/strata_ai_tests_rc3.py",
	"HorizonsDev/content/r10/engine/rc3run/strata_ai_tests_f7.py",
	"HorizonsDev/content/r10/engine/rc3run/strata_ai_tests_soak.py",
	"HorizonsDev/content/r10/engine/rc3run/strata_gfx_tests_f8.py",
	"HorizonsDev/content/r10/engine/rc3run/strata_ai_tests_f9a.py",
	"HorizonsDev/content/r10/engine/rc3run/strata_gfx_tests_f9b.py",
	"HorizonsDev/content/r10/engine/rc3run/strata_ai_tests_soak2.py",
	"HorizonsDev/content/r10/engine/rc3run/valsave.py",
	"HorizonsDev/content/r10/engine/rc3run/strata_gfx_tests_s5.py",
	"HorizonsDev/bench/scenarios/strata_dump.py",
	"HorizonsDev/content/r10/engine/rc3run/s6_info.py",
	"HorizonsDev/content/r10/engine/rc3run/s8_sol.py",
	"HorizonsDev/content/r10/engine/rc3run/s9_sol.py",
	"HorizonsDev/content/r10/engine/rc3run/s10_sol.py",
	"HorizonsDev/content/r10/engine/rc3run/m1_measure.py",
	"HorizonsDev/content/r10/engine/gfx/strata_gfx_tests.py",
	"HorizonsDev/content/r10/engine/rc3run/strata_gfx_tests_rc3.py",
	"HorizonsDev/content/r10/engine/core2/strata_core2_tests.py",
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
		out.write("OK %s (%d lines)\n" % (rel, len(src.split("\n"))))
	except SyntaxError, e:
		out.write("SYNTAX ERROR %s: %s\n" % (rel, e))
	except Exception, e:
		out.write("ERROR %s: %s\n" % (rel, e))
try:
	import md5
	out.write("OK import md5: %s\n" % md5.new("a\n").hexdigest())
except Exception, e:
	out.write("ERROR import md5: %s\n" % e)
import sys
out.write("builtin modules: %s\n" % ",".join(sys.builtin_module_names))
out.close()
