"""Put the sandbox HZ copy where the live layout has it: sbx\\HZ -> sbx\\game\\HorizonsDev (r14-tools, round 15 Stage B
preparation). Then every tool's own relative paths hold as in the live game (MOD\\HorizonsDev = the tools' HZ, the weave's
MOD = the sandbox game). Existing sbx\\game\\HorizonsDev\\{engine\\dll, governor} (from sbx12.py make) are merged: a file
present on both sides must be byte-identical (else stop). Writes only under sbx."""
import filecmp
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sbx', 'HZ')
DST = os.path.join(HERE, 'sbx', 'game', 'HorizonsDev')
moved = merged = same = 0
for name in sorted(os.listdir(SRC)):
    s, d = os.path.join(SRC, name), os.path.join(DST, name)
    if not os.path.exists(d):
        shutil.move(s, d)
        moved += 1
        continue
    for base, dirs, files in os.walk(s):
        rel = os.path.relpath(base, s)
        for f in files:
            a, b = os.path.join(base, f), os.path.join(d, rel, f)
            if os.path.exists(b):
                if not filecmp.cmp(a, b, shallow=False):
                    raise SystemExit('differs on both sides: %s' % os.path.join(name, rel, f))
                same += 1
                continue
            os.makedirs(os.path.dirname(b), exist_ok=True)
            shutil.move(a, b)
            merged += 1
    shutil.rmtree(s)
os.rmdir(SRC)
print('sbx\\HZ -> sbx\\game\\HorizonsDev: %d top-level entries moved, %d files merged, %d identical on both sides'
      % (moved, merged, same))
