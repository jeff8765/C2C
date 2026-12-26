# -*- coding: utf-8 -*-
# usage: python runall.py TAG [B ...] -> runs (optionally gen,) verify and validate for each batch, writes log_<TAG>.txt
# with the last lines of each tool. "gen" as first batch arg also runs the generator first.
import os, sys, subprocess
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
OUT = os.path.dirname(os.path.abspath(__file__))
tag = sys.argv[1]
args = sys.argv[2:]
gen = False
if args and args[0] == 'gen':
    gen = True
    args = args[1:]
ALL = 'TL TH TN TC TK TQ TM TS TJ TP TA TF TG TW TU TB TE TO TD TR'.split()
batches = args or ALL
log = []


def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return p.returncode, (p.stdout + p.stderr)


for b in batches:
    d = os.path.join(HZ, 'staging', b)
    w = os.path.join(d, '_work')
    lb = b.lower()
    log.append('===== %s' % b)
    steps = []
    if gen:
        g = os.path.join(w, 'gen_%s.py' % lb)
        steps.append(('gen', ['python', g]))
    v = os.path.join(w, 'verify_%s.py' % lb)
    if os.path.isfile(v):
        steps.append(('verify', ['python', v]))
    steps.append(('validate', ['python', os.path.join(HZ, 'tools', 'hz_validate.py'), d]))
    for name, cmd in steps:
        rc, out = run(cmd, w)
        lines = [l for l in out.strip().splitlines() if l.strip()]
        log.append('-- %s rc=%s' % (name, rc))
        for l in lines[-4:]:
            log.append('   ' + l[:300])
open(os.path.join(OUT, 'log_%s.txt' % tag), 'w', encoding='utf-8').write('\n'.join(log) + '\n')
print('\n'.join(log))
