# Python 2.4 syntax check of the round-11 timing scenario (r11-timing, 2026-11-29; run inside the game's python24.dll,
# game NOT started):
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <mod>\HorizonsDev\staging\QP\py_check\run_py24.ps1
#       -Script <mod>\HorizonsDev\bench\r11tools\py24_timing.py -Dir <mod> -Out <result file>
FILES = [
	"HorizonsDev/bench/scenarios/timing_r11.py",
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
		nsp = 0
		for line in src.split("\n"):
			if line.startswith(" "):
				nsp += 1
		out.write("OK %s (%d lines; %d begin with a space)\n" % (rel, len(src.split("\n")), nsp))
	except SyntaxError, e:
		out.write("SYNTAX ERROR %s: %s\n" % (rel, e))
	except Exception, e:
		out.write("ERROR %s: %s\n" % (rel, e))
out.close()
