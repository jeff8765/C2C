# Reviewer's syntax check in the game's own python24.dll: the files the DT author's py24_compile.py does not cover.
files = ["/staging/DM/Python/Contrib/HzDeepTimeRules.py", "/mapfix/v4/C2C_Sol.py",
         "/staging/DT/Python/Contrib/HzDeepTime.py", "/staging/DT/Python/Contrib/HzDeepTimeData.py"]
out = open(HZ_OUT, "w")
bad = 0
for f in files:
    src = open(HZ_DIR + f).read().replace("\r\n", "\n")
    try:
        compile(src, f, "exec")
        out.write("OK   %s\n" % f)
    except SyntaxError:
        import sys
        out.write("FAIL %s %s\n" % (f, sys.exc_info()[1]))
        bad += 1
out.write("RESULT: %d of %d files do not compile in Python 2.4\n" % (bad, len(files)))
out.close()
