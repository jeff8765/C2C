# Python 2.4 syntax check of every .py under content/r16/bench (driver and command files); run through run_py24.ps1
import nt
out = open(HZ_OUT, "w")
base = HZ_DIR + "/HorizonsDev/content/r16/bench"
names = []
for sub in ("", "/cmds"):
    d = base + sub
    try:
        lst = nt.listdir(d)
    except:
        continue
    for f in lst:
        if f.endswith(".py") and f != "py24b.py":
            names.append(d + "/" + f)
names.sort()
bad = 0
for p in names:
    src = open(p).read().replace("\r\n", "\n")
    if not src.endswith("\n"):
        src = src + "\n"
    try:
        compile(src, p, "exec")
        out.write("OK %s\n" % p[len(base) + 1:])
    except SyntaxError, e:
        bad = bad + 1
        out.write("SYNTAX ERROR %s: %s\n" % (p[len(base) + 1:], e))
out.write("files %d bad %d\n" % (len(names), bad))
out.close()
