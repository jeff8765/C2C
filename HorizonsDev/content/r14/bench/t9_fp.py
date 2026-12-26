"""T9 (r14-bench, 2026-12-06): fingerprint of the live <mod>\\Assets the way r14-tools' fp_r14.py takes it (size:mtime per
file, keys "LIVE:Assets/..."), compared with the installer's after_install.json.  Read only; writes into R14\\bench\\runs.

    python -I t9_fp.py <name>      -> runs/fp_<name>.json, prints the diff against tools/_stageb/fp/after_install.json
"""
import json
import os
import sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
MOD = os.path.dirname(HZ)
R14 = os.path.join(HZ, 'content', 'r14')
fp = {}
for dp, dns, fns in os.walk(os.path.join(MOD, 'Assets')):
    dns[:] = [d for d in dns if d not in ('__pycache__', '.packcache')]
    for f in fns:
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, MOD).replace('\\', '/')
        fp['LIVE:' + rel] = '%d:%d' % (os.path.getsize(p), int(os.path.getmtime(p)))
out = os.path.join(R14, 'bench', 'runs', 'fp_%s.json' % sys.argv[1])
json.dump(fp, open(out, 'w', encoding='utf-8'), indent=0, sort_keys=True)
A = {k: v for k, v in json.load(open(os.path.join(R14, 'tools', '_stageb', 'fp', 'after_install.json'), encoding='utf-8')).items()
     if k.startswith('LIVE:Assets/')}
ch = sorted(k for k in A if k in fp and A[k] != fp[k])
ad = sorted(k for k in fp if k not in A)
rm = sorted(k for k in A if k not in fp)
for tag, ks in (('CHANGED', ch), ('ADDED', ad), ('REMOVED', rm)):
    for k in ks[:20]:
        print(tag, k, A.get(k), fp.get(k))
print('%s against after_install (LIVE:Assets only): %d changed, %d added, %d removed (of %d / %d)' % (sys.argv[1], len(ch), len(ad), len(rm),
                                                                                                    len(A), len(fp)))
