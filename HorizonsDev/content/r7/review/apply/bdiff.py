# usage: python bdiff.py B [maxlines] -> unified diff of every snapshot file of batch B against the current staged file
import os, sys, difflib, glob
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
HERE = os.path.dirname(os.path.abspath(__file__))
b = sys.argv[1]
mx = int(sys.argv[2]) if len(sys.argv) > 2 else 200
cur = {}
for p in glob.glob(os.path.join(HZ, 'staging', b, '**', '*'), recursive=True):
    if os.path.isfile(p):
        cur.setdefault(os.path.basename(p), p)
n = 0
for s in sorted(glob.glob(os.path.join(HERE, 'before', b, '*'))):
    name = os.path.basename(s)
    c = cur.get(name)
    if not c:
        print('MISSING NOW', name)
        continue
    a = open(s, encoding='utf-8', errors='replace').read().splitlines()
    z = open(c, encoding='utf-8', errors='replace').read().splitlines()
    if a == z:
        continue
    for line in difflib.unified_diff(a, z, name, name, n=0, lineterm=''):
        if n < mx:
            print(line[:260])
        n += 1
print('diff lines:', n)
