# nifcheck.py: art3d's nifkit.verify on every .nif the test stage created (tools\test_stage_manifest.json "created").
# Read only.  (r10-bench, 2026-11-17)
import json, os, sys
HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'art3d'))
import nifkit
m = json.load(open(os.path.join(HZ, 'tools', 'test_stage_manifest.json')))
bad = 0
for p in m['created']:
    if not p.lower().endswith('.nif'):
        continue
    try:
        r = nifkit.verify(p)
        print('OK  %s %d bytes %s' % (os.path.basename(p), os.path.getsize(p), str(r)[:120]))
    except Exception as e:
        bad += 1
        print('BAD %s %d bytes: %s' % (os.path.basename(p), os.path.getsize(p), str(e)[:200]))
print('bad: %d' % bad)
