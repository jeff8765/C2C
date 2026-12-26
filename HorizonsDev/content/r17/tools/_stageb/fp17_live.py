"""Round 17 Stage B (r17-tools, 2026-12-19; copy of round 16 fp17_live.py): fingerprint of the LIVE game - <mod>\\Assets and <mod>\\PrivateMaps (size:mtime
per file, keys "LIVE:Assets/..." / "LIVE:PrivateMaps/...", the method of fp_r14.py / look\\bench\\fp16.py) compared with the
reference content\\r15\\tools\\_stageb\\fp\\after_p152.json (its LIVE: keys only). Also counts .pyc files under Assets\\Python.
Read only for the game; writes content\\r17\\tools\\_stageb\\live\\fp_<name>.json.

    python -B fp17_live.py <name> [<reference json>]     exit 0 when 0 changed / 0 added / 0 removed and 0 .pyc
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
MOD = os.path.dirname(HZ)
REF = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HZ, 'content', 'r17', 'tools', '_stageb', 'live', 'fp_before_r17.json')
fp, pyc = {}, []
for top in ('Assets', 'PrivateMaps'):
    for dp, dns, fns in os.walk(os.path.join(MOD, top)):
        dns[:] = [d for d in dns if d not in ('__pycache__', '.packcache')]
        for f in fns:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, MOD).replace('\\', '/')
            fp['LIVE:' + rel] = '%d:%d' % (os.path.getsize(p), int(os.path.getmtime(p)))
            if f.lower().endswith('.pyc') and '/Python/' in rel:
                pyc.append(rel)
os.makedirs(os.path.join(HERE, 'live'), exist_ok=True)
json.dump(fp, open(os.path.join(HERE, 'live', 'fp_%s.json' % sys.argv[1]), 'w', encoding='utf-8'), indent=0, sort_keys=True)
A = dict((k, v) for k, v in json.load(open(REF, encoding='utf-8')).items() if k.startswith('LIVE:'))
ch = sorted(k for k in A if k in fp and A[k] != fp[k])
ad = sorted(k for k in fp if k not in A)
rm = sorted(k for k in A if k not in fp)
for tag, ks in (('CHANGED', ch), ('ADDED', ad), ('REMOVED', rm)):
    for k in ks[:20]:
        print(tag, k, A.get(k), fp.get(k))
print('pyc under Assets/Python: %d %s' % (len(pyc), pyc[:5]))
print('%s against %s (LIVE: Assets + PrivateMaps): %d changed, %d added, %d removed (of %d / %d)'
      % (sys.argv[1], os.path.basename(REF), len(ch), len(ad), len(rm), len(A), len(fp)))
sys.exit(1 if (ch or ad or rm or pyc) else 0)
