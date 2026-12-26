"""Patch 15.1 after the install: python24 import of the voyages modules (py24_sbx_import.py) + python24 compile of the
four files, then a scan for .pyc under Assets (r14-tools).  python -B after_install_p151.py"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SB = os.path.dirname(HERE)
R15 = os.path.abspath(os.path.join(SB, '..', '..'))
HZ = os.path.dirname(os.path.dirname(R15))
MOD = os.path.dirname(HZ)
PS = r'C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe'
RUN = os.path.join(R15, 'staging', 'LV', '_work', 'py_check', 'run_py24.ps1')
for script, out in ((os.path.join(SB, 'py24_sbx_import.py'), os.path.join(HERE.replace('p151','p152'), 'py24_live_import.txt')),
                    (os.path.join(HERE, 'py24_compile_p151.py'), os.path.join(HERE.replace('p151','p152'), 'py24_live_compile.txt'))):
    r = subprocess.run([PS, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', RUN, '-Script', script, '-Dir', MOD,
                        '-Out', out], capture_output=True, text=True)
    txt = open(out, encoding='latin-1').read()
    print('exit %d  %s' % (r.returncode, [l for l in txt.splitlines() if l.startswith(('RESULT', 'FAIL'))]))
pyc = []
for dp, dns, fns in os.walk(os.path.join(MOD, 'Assets')):
    pyc += [os.path.join(dp, f) for f in fns if f.lower().endswith('.pyc')]
print('.pyc under Assets: %d %s' % (len(pyc), pyc[:4]))
