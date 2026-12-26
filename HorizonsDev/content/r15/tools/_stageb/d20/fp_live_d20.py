"""Decision 20: the live <mod>\\Assets against the reference after patch 13.1 (r14-tools, 2026-12-06), by the method of
content\\r15\\bench\\fp15.py (size:mtime per file, "LIVE:Assets/..." keys of after_patch_13_1.json). Read-only on Assets;
writes fp_live_d20.json beside this file.  python -B fp_live_d20.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
MOD = os.path.dirname(HZ)
REF = os.path.join(HZ, 'content', 'r14', 'tools', '_stageb', 'fp', 'after_patch_13_1.json')
fp, pyc = {}, []
for dp, dns, fns in os.walk(os.path.join(MOD, 'Assets')):
    dns[:] = [d for d in dns if d not in ('__pycache__', '.packcache')]
    for f in fns:
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, MOD).replace('\\', '/')
        fp['LIVE:' + rel] = '%d:%d' % (os.path.getsize(p), int(os.path.getmtime(p)))
        if f.lower().endswith('.pyc'):
            pyc.append(rel)
json.dump(fp, open(os.path.join(HERE, 'fp_live_d20.json'), 'w'), indent=0, sort_keys=True)
ref = json.load(open(REF))
ref = ref.get('files', ref) if isinstance(ref, dict) else ref
ref = dict((k, v if isinstance(v, str) else '%s:%s' % (v[0], v[1]) if isinstance(v, (list, tuple)) else str(v))
           for k, v in ref.items() if k.startswith('LIVE:Assets/'))
ch = [k for k in fp if k in ref and fp[k] != ref[k]]
ad = [k for k in fp if k not in ref]
rm = [k for k in ref if k not in fp]
print('live Assets %d files, reference %d: %d changed / %d added / %d removed; .pyc %d' % (len(fp), len(ref), len(ch), len(ad), len(rm), len(pyc)))
for k in (ch + ad + rm + pyc)[:20]:
    print('  ', k, fp.get(k), ref.get(k))
