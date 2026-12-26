# Python 2.4 syntax check of the round-11 bench scenarios (run inside the game's python24.dll, game NOT started):
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <mod>\HorizonsDev\staging\QP\py_check\run_py24.ps1
#       -Script <mod>\HorizonsDev\bench\r11tools\py24_r11.py -Dir <mod> -Out <result file>
FILES = [
	"HorizonsDev/bench/shotlib.py",
	"HorizonsDev/bench/scenarios/grandeur_lib.py",
	"HorizonsDev/bench/scenarios/grandeur_mem.py",
	"HorizonsDev/bench/scenarios/grandeur_data.py",
	"HorizonsDev/bench/scenarios/grandeur_lg.py",
	"HorizonsDev/bench/scenarios/grandeur_stories.py",
	"HorizonsDev/bench/scenarios/grandeur_ai.py",
	"HorizonsDev/bench/scenarios/grandeur_save.py",
	"HorizonsDev/bench/scenarios/grandeur_pictures.py",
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
