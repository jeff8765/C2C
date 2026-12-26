# Compile every Python file of batch KP in the game's own interpreter (python24.dll): syntax only, nothing runs.
#   powershell (SysWOW64) -File run_py24.ps1 -Script <this> -Dir <HZ> -Out <HZ>\staging\KP\_work\py24_compile.txt
KP = HZ_DIR + "/staging/KP"
files = ["/Python/Contrib/HzWorldwright.py", "/Python/Contrib/HzWorldwrightData.py", "/Python/wrappers_KP.py",
         "/_work/worldwright_probe.py", "/_work/test_worldwright.py"]
out = open(HZ_OUT, "w")
bad = 0
for f in files:
    src = open(KP + f).read().replace("\r\n", "\n")
    try:
        compile(src, f, "exec")
        out.write("OK   %s\n" % f)
    except SyntaxError:
        import sys
        out.write("FAIL %s %s\n" % (f, sys.exc_info()[1]))
        bad += 1
out.write("RESULT: %d of %d files do not compile in Python 2.4\n" % (bad, len(files)))
out.close()
