# Python 2.4 compile check of the installed governor files (run with run_py24.ps1, -Dir = HorizonsDev).
FILES = ["../Assets/Python/CvEventManager.py", "../Assets/Python/Screens/CvMainInterface.py",
	"../Assets/Python/Contrib/CityGovernor.py"]
out = open(HZ_OUT, "w")
for rel in FILES:
	p = HZ_DIR + "/" + rel
	try:
		src = open(p).read().replace("\r\n", "\n")
		if not src.endswith("\n"):
			src = src + "\n"
		compile(src, p, "exec")
		out.write("OK %s (%d governor marks)\n" % (rel, src.count("CITYGOVERNOR-")))
	except SyntaxError, e:
		out.write("SYNTAX ERROR %s: %s\n" % (rel, e))
	except Exception, e:
		out.write("ERROR %s: %s\n" % (rel, e))
out.close()
