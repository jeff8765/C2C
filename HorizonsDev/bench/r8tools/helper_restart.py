# Round 8 bench owner: stop one of the background helpers (boost / loadlog / guard) by its stop file, wait until its
# log says it ended (at most 60 s), remove the stop file and start the helper again (its new version).
#   python helper_restart.py loadlog|boost|guard
import os, subprocess, sys, time
R = os.path.dirname(os.path.abspath(__file__))
name = sys.argv[1]
logs = {'loadlog': 'load.log', 'boost': 'boost.log', 'guard': 'guard.log'}
stop = os.path.join(R, 'runs', name + '.stop')
log = os.path.join(R, 'runs', logs[name])
n0 = open(log, encoding='latin-1').read().count('ended') if os.path.isfile(log) else 0
open(stop, 'w').close()
t0 = time.time()
while time.time() - t0 < 60:
    if os.path.isfile(log) and open(log, encoding='latin-1').read().count('ended') > n0:
        break
    time.sleep(1)
os.remove(stop)
# started through Start-Process (a direct Popen with DETACHED_PROCESS did not come up, 2026-11-15)
ps1 = os.path.join(R, name + '.ps1')
subprocess.run(['powershell', '-NoProfile', '-Command',
                "Start-Process -WindowStyle Hidden -FilePath powershell.exe -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', '\"%s\"')" % ps1.replace("'", "''")])
print('%s: stopped after %.0f s, started again' % (name, time.time() - t0))
# usage at the start of a stage, when the helpers were stopped at the end of the last one (their stop files exist):
#   python helper_restart.py boost ; python helper_restart.py loadlog ; python helper_restart.py guard
