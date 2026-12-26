"""Round 15 bench (r14-bench, 2026-12-06): fingerprint of the live <mod>\\Assets (size:mtime per file, keys
"LIVE:Assets/...", as fp_r14.py / fingerprint.py take it), compared with the reference after patch 13.1
(content\\r14\\tools\\_stageb\\fp\\after_patch_13_1.json, LIVE:Assets keys only). Also lists .pyc files under
Assets\\Python (a Python 2.4 import against the live game leaves them; remove them before the fingerprint).

    python -I fp15.py <name>      -> runs/fp_<name>.json, prints the diff
"""
import json
import os
import sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
MOD = os.path.dirname(HZ)
REF = os.path.join(HZ, 'content', 'r14', 'tools', '_stageb', 'fp', 'after_patch_13_1.json')
if len(sys.argv) > 2:
    REF = sys.argv[2]
fp = {}
pyc = []
for dp, dns, fns in os.walk(os.path.join(MOD, 'Assets')):
    dns[:] = [d for d in dns if d not in ('__pycache__', '.packcache')]
    for f in fns:
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, MOD).replace('\\', '/')
        fp['LIVE:' + rel] = '%d:%d' % (os.path.getsize(p), int(os.path.getmtime(p)))
        if f.lower().endswith('.pyc') and '/Python/' in rel:
            pyc.append(rel)
out = os.path.join(HZ, 'content', 'r15', 'bench', 'runs', 'fp_%s.json' % sys.argv[1])
json.dump(fp, open(out, 'w', encoding='utf-8'), indent=0, sort_keys=True)
A = {k: v for k, v in json.load(open(REF, encoding='utf-8')).items() if k.startswith('LIVE:Assets/')}
ch = sorted(k for k in A if k in fp and A[k] != fp[k])
ad = sorted(k for k in fp if k not in A)
rm = sorted(k for k in A if k not in fp)
for tag, ks in (('CHANGED', ch), ('ADDED', ad), ('REMOVED', rm)):
    for k in ks[:20]:
        print(tag, k, A.get(k), fp.get(k))
print('pyc under Assets/Python: %d %s' % (len(pyc), pyc[:5]))
print('%s against %s (LIVE:Assets only): %d changed, %d added, %d removed (of %d / %d)' % (sys.argv[1], os.path.basename(REF), len(ch), len(ad), len(rm), len(A), len(fp)))
