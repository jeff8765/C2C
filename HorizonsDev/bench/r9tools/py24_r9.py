# Python 2.4 syntax check of the round-9 bench scenarios (run inside the game's python24.dll, game NOT started).
FILES = [
	"HorizonsDev/bench/scenarios/firmament_lib.py",
	"HorizonsDev/bench/scenarios/firmament_check.py",
	"HorizonsDev/bench/scenarios/firmament_buildings.py",
	"HorizonsDev/bench/scenarios/firmament_extra.py",
	"HorizonsDev/bench/scenarios/firmament_dump.py",
	"HorizonsDev/bench/scenarios/firmament_mega.py",
	"HorizonsDev/bench/scenarios/firmament_map.py",
	"HorizonsDev/bench/scenarios/firmament_save.py",
	"HorizonsDev/bench/scenarios/firmament_ai.py",
	"HorizonsDev/bench/scenarios/firmament_aidiag.py",
	"HorizonsDev/bench/scenarios/firmament_aibr.py",
	"HorizonsDev/bench/scenarios/firmament_pictures.py",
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







