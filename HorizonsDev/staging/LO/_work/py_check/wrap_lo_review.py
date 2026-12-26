# wrap_lo_review.py - runs test_lo_review.py under python24 and, if it stops with an exception, writes the exception and the line
# numbers of the traceback into the output file (python24.dll has no traceback module on its path).
import sys
G = {"HZ_DIR": HZ_DIR, "HZ_OUT": HZ_OUT, "__name__": "__main__"}
try:
	execfile(HZ_DIR + "/_work/py_check/test_lo_review.py", G)
except:
	t, v, tb = sys.exc_info()
	where = []
	while tb is not None:
		where.append("%s:%d" % (tb.tb_frame.f_code.co_filename.split("/")[-1], tb.tb_lineno))
		tb = tb.tb_next
	f = open(HZ_OUT, "w")
	f.write("STOPPED: %s: %s\n%s\n" % (t, v, " <- ".join(where)))
	f.close()
