# Python 2.4 syntax check of the round-15 bench scenarios (copy of py24_r14.py)
FILES = [
	"HorizonsDev/content/r15/bench/scenarios/r15_pics.py",
	"HorizonsDev/content/r15/bench/scenarios/r15_U12_census.py",
	"HorizonsDev/content/r15/bench/scenarios/r15_U3_save.py",
	"HorizonsDev/content/r15/bench/scenarios/r15_U4_lapse.py",
	"HorizonsDev/content/r15/bench/scenarios/r15_lib.py",
	"HorizonsDev/content/r15/bench/scenarios/r15_U5_seed.py",
	"HorizonsDev/content/r15/bench/scenarios/r15_U6_rivals.py",
	"HorizonsDev/content/r15/bench/scenarios/r15_U78_tab.py",
	"HorizonsDev/content/r15/bench/scenarios/r15_U9_return.py",
	"HorizonsDev/content/r15/bench/scenarios/r15_U6b_reserve.py",
	"HorizonsDev/content/r15/bench/scenarios/r15_U11_rivals.py",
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

