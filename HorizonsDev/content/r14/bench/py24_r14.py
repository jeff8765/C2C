# Python 2.4 syntax check of the round-14 bench scenarios (copy of r13's py24_r13.py)
FILES = [
	"HorizonsDev/content/r14/bench/scenarios/r14_T23_census.py",
	"HorizonsDev/content/r14/bench/scenarios/r14_T4_save.py",
	"HorizonsDev/content/r14/bench/scenarios/r14_T6_soak.py",
	"HorizonsDev/content/r14/bench/scenarios/r14_T57_spot.py",
	"HorizonsDev/content/r14/bench/scenarios/r14_T10_aidiag.py",
	"HorizonsDev/content/r14/bench/scenarios/r14_T11_engine.py",
	"HorizonsDev/content/r14/bench/scenarios/r14_T11_save.py",
	"HorizonsDev/content/r14/bench/scenarios/r14_T12_values.py",
	"HorizonsDev/content/r14/bench/scenarios/r14_T12_game.py",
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

