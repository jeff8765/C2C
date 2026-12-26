# Runs test_sw.py inside python24 and writes the exception (type, value, line chain) if it raises.
import sys
try:
	execfile(HZ_DIR + '/_work/py_check/test_sw.py')
except:
	t, v, tb = sys.exc_info()
	f = open(HZ_OUT + '.err', 'w')
	f.write('%s: %s\n' % (t, v))
	while tb is not None:
		f.write('  %s line %d\n' % (tb.tb_frame.f_code.co_filename, tb.tb_lineno))
		tb = tb.tb_next
	f.close()
