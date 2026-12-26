# Python 2.4 syntax check of the in-game files of the bench (run inside the game's python24.dll, game NOT started):
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <mod>\HorizonsDev\staging\QP\py_check\run_py24.ps1
#       -Script <mod>\HorizonsDev\bench\py24_compile.py -Dir <mod> -Out <result file>
# HZ_DIR (the mod root) and HZ_OUT are set by run_py24.ps1.
FILES = [
	"Assets/Python/Contrib/HorizonsBench.py",
	"HorizonsDev/bench/shotlib.py",
	"HorizonsDev/bench/scenarios/shots_demo.py",
	"HorizonsDev/bench/scenarios/shots_probe.py",
	"HorizonsDev/bench/scenarios/atlas_check.py",
	"HorizonsDev/bench/scenarios/atlas_save_probe.py",
	"HorizonsDev/bench/scenarios/spike3d_check.py",
	"HorizonsDev/bench/scenarios/spike3d_ctl.py",
	"HorizonsDev/bench/scenarios/r6_measure.py",
	"HorizonsDev/bench/scenarios/stories_rank.py",
	"HorizonsDev/bench/scenarios/atlas_pictures.py",
	"HorizonsDev/bench/scenarios/art_pictures.py",
]
out = open(HZ_OUT, "w")
for rel in FILES:
	p = HZ_DIR + "/" + rel      # no os module in the bare interpreter
	try:
		src = open(p).read().replace("\r\n", "\n")
		if not src.endswith("\n"):
			src = src + "\n"
		compile(src, p, "exec")
		out.write("OK %s\n" % rel)
	except SyntaxError, e:
		out.write("SYNTAX ERROR %s: %s\n" % (rel, e))
	except Exception, e:
		out.write("ERROR %s: %s\n" % (rel, e))
out.close()

