"""Give the sandbox game the core files tools\\proofs_r12\\sbx12.py leaves out (r14-tools, round 15 Stage B preparation):
every file of the live Assets\\XML, Assets\\Python, Assets\\Modules and Assets\\res that the sandbox lacks (missing files
only, never an overwrite). The assembly's generators read core XML through HZ_MOD_ROOT (gen_xy.py: CIV4CivilizationInfos).
Reads the live game, writes only sbx\\game\\Assets."""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..', 'Assets'))
DST = os.path.join(HERE, 'sbx', 'game', 'Assets')
n = 0
for top in ('XML', 'Python', 'Modules', 'res'):
    for b, ds, fs in os.walk(os.path.join(LIVE, top)):
        ds[:] = [d for d in ds if d != '__pycache__']
        for f in fs:
            s = os.path.join(b, f)
            d = os.path.join(DST, os.path.relpath(s, LIVE))
            if not os.path.exists(d):
                os.makedirs(os.path.dirname(d), exist_ok=True)
                shutil.copy2(s, d)
                n += 1
print('copied %d missing core files into %s' % (n, DST))
