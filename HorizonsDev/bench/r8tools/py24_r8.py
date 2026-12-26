# Python 2.4 syntax check of the round-8 bench scenarios (run inside the game's python24.dll, game NOT started).
FILES = [
	"HorizonsDev/bench/scenarios/crescendo_lib.py",
	"HorizonsDev/bench/scenarios/crescendo_s0.py",
	"HorizonsDev/bench/scenarios/crescendo_units.py",
	"HorizonsDev/bench/scenarios/crescendo_save.py",
	"HorizonsDev/bench/scenarios/crescendo_ai.py",
	"HorizonsDev/bench/scenarios/crescendo_f0pic.py",
	"HorizonsDev/bench/scenarios/crescendo_p1.py",
	"HorizonsDev/bench/scenarios/crescendo_r8save.py",
	"HorizonsDev/bench/scenarios/crescendo_p2.py",
	"HorizonsDev/bench/scenarios/crescendo_p2f.py",
	"HorizonsDev/bench/scenarios/crescendo_p2k.py",
	"HorizonsDev/bench/scenarios/crescendo_p3pic.py",
	"HorizonsDev/bench/scenarios/crescendo_stories.py",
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







