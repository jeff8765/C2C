"""S8c: the python24 import of the installed round-15 modules (INSTALL_R15 section 5), then a scan for .pyc under
Assets\\Python (r14-tools, decision 21).  python -B run_py24_live.py"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
R15 = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
HZ = os.path.dirname(os.path.dirname(R15))
MOD = os.path.dirname(HZ)
PS = r'C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe'
out = os.path.join(R15, 'tools', '_stageb', 'py24_live.txt')
r = subprocess.run([PS, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                    os.path.join(R15, 'staging', 'LV', '_work', 'py_check', 'run_py24.ps1'),
                    '-Script', os.path.join(R15, 'tools', '_stageb', 'py24_sbx_import.py'),
                    '-Dir', MOD, '-Out', out], capture_output=True, text=True)
print('exit', r.returncode, (r.stdout + r.stderr)[-300:].strip())
print(open(out, encoding='latin-1').read()[-1500:])
pyc = []
for dp, dns, fns in os.walk(os.path.join(MOD, 'Assets', 'Python')):
    pyc += [os.path.join(dp, f) for f in fns if f.lower().endswith('.pyc')]
print('pyc under Assets\\Python:', len(pyc), pyc[:5])
