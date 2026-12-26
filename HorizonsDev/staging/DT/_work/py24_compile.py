# Compile every Python file of batch DT in the game's own interpreter (python24.dll): syntax only, nothing runs.
#   powershell (SysWOW64) -File run_py24.ps1 -Script <this> -Dir <HZ> -Out <HZ>\staging\DT\_work\py24_compile.txt
# HzHistory_patched_check.py = JK's HzHistory.py with patch_history_DT.md applied by tools\apply_core_patch_dt.py
# (apply --root on a scratch copy, 2026-12-05); wrappers_DT.py is compiled as the block it is.
DT = HZ_DIR + "/staging/DT"
files = ["/Python/Contrib/HzDeepTime.py", "/Python/Contrib/HzDeepTimeData.py", "/Python/wrappers_DT.py",
         "/_work/test_dt.py", "/_work/HzHistory_patched_check.py", "/_work/probes_dt.py"]
out = open(HZ_OUT, "w")
bad = 0
for f in files:
    src = open(DT + f).read().replace("\r\n", "\n")
    try:
        compile(src, f, "exec")
        out.write("OK   %s\n" % f)
    except SyntaxError:
        import sys
        out.write("FAIL %s %s\n" % (f, sys.exc_info()[1]))
        bad += 1
out.write("RESULT: %d of %d files do not compile in Python 2.4\n" % (bad, len(files)))
out.close()
