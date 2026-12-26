# Compile check in the game's own interpreter (python24.dll) of batch JK's Python and of the patched main interface
# copies that proof_blocks_jk.py wrote (read only). Run:
#   C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File <HZ>\staging\BA\_work\py_check\run_py24.ps1
#       -Script <HZ>\staging\JK\_work\proof_compile_py24.py -Dir <HZ> -Out <HZ>\staging\JK\_work\proof_compile_py24.txt
import sys
if 'HZ_DIR' not in globals():
	HZ_DIR = sys.argv[1]
	HZ_OUT = sys.argv[2]
JK = HZ_DIR + '/staging/JK'
FILES = [JK + '/Assets/Python/Contrib/HzHistory.py', JK + '/Assets/Python/Contrib/HzHistoryText.py',
	JK + '/Assets/Python/Contrib/HzHistoryData.py', JK + '/_work/history_probe.py',
	JK + '/_work/proof/CvMainInterface_jk_only.py', JK + '/_work/proof/CvMainInterface_jk_then_gov.py',
	JK + '/_work/proof/CvMainInterface_live_plus_jk.py']
out = ['python ' + sys.version.split()[0]]
bad = 0
for p in FILES:
	try:
		f = open(p, 'rb')
		src = f.read().replace('\r\n', '\n')
		f.close()
		compile(src, p, 'exec')
		out.append('OK    %s (%d bytes)' % (p[len(JK) + 1:], len(src)))
	except:
		bad += 1
		t, v = sys.exc_info()[:2]
		out.append('FAIL  %s: %s %s' % (p[len(JK) + 1:], t, v))
out.append('%d files, %d failed' % (len(FILES), bad))
f = open(HZ_OUT, 'w')
f.write('\n'.join(out) + '\n')
f.close()
