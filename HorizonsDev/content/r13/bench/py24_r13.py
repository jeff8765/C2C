# Python 2.4 syntax check of the round-13 bench scenarios (run inside the game's python24.dll, game NOT started):
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <mod>\HorizonsDev\staging\QP\py_check\run_py24.ps1
#       -Script <mod>\HorizonsDev\content\r13\bench\py24_r13.py -Dir <mod> -Out <result file>
FILES = [
	"HorizonsDev/content/r13/bench/scenarios/r13_A2_stage.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_A3_order.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_A1_rivals.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_A2b_split.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_A1_testA.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_B_shelf.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_C1_world.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_C23_drive.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_R_rivals.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_R3_quit.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_C0_world.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_C2p_road.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_M2_units.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_C5_save.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_C7_inv.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_M2d_direct.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_C8d_names.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_C8a_main.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_C8b_story.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_D2_world.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_P_lib.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_P_A.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_P_B.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_P_C.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_P_6.py",
	"HorizonsDev/content/r13/bench/scenarios/r13_P_7.py",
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
