# Python 2.4 syntax check of skyline_probe.py in the game's own python24.dll (the game is NOT started):
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <mod>\HorizonsDev\staging\QP\py_check\run_py24.ps1
#       -Script <mod>\HorizonsDev\staging\VK\_work\py24_check_skyline.py -Dir <mod> -Out <result file>
FILES = ["HorizonsDev/staging/VK/_work/skyline_probe.py"]
out = open(HZ_OUT, "w")
for rel in FILES:
	p = HZ_DIR + "/" + rel
	try:
		src = open(p).read().replace("\r\n", "\n")
		if not src.endswith("\n"):
			src = src + "\n"
		compile(src, p, "exec")
		out.write("OK %s\n" % rel)
	except SyntaxError, e:
		out.write("SYNTAX %s: %s line %s\n" % (rel, e.msg, e.lineno))
out.close()
