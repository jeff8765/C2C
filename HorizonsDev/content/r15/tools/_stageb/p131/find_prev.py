"""Patch 13.1 take-back (r14-tools, 2026-12-06): find the PREVIOUS bytes of the six files (live sha1 before the install)
anywhere under HorizonsDev and C:\\Users\\jeffr\\HorizonsStore (by file name, then sha1) and copy one of each to
content\\r14\\tools\\_stageb\\p131_prev\\<live path>. Read only elsewhere."""
import hashlib
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
OUT = os.path.join(HZ, 'content', 'r14', 'tools', '_stageb', 'p131_prev')
WANT = {
    'Assets/Python/Contrib/HzDeepTime.py': 'eb2f03bfc0f3',
    'Assets/Python/Contrib/HzDeepTimeData.py': 'c9a5a9cb2995',
    'Assets/XML/GameText/Modules/Horizons/Horizons_DT_CIV4GameText.xml': 'b12f1c8272ab',
    'Assets/Modules/Horizons/Horizons_WA_CIV4UnitInfos.xml': 'ccd6ef78159f',
    'Assets/Python/Contrib/HzDeepTimeRules.py': '1f6cf5f34d14',
    'Assets/XML/GameText/Modules/Horizons/Horizons_DX_CIV4GameText.xml': 'e080b3be5225',
}
names = dict((os.path.basename(k).lower(), k) for k in WANT)
found = {}
for root in (HZ, r'C:\Users\jeffr\HorizonsStore'):
    for b, ds, fs in os.walk(root):
        ds[:] = [d for d in ds if d not in ('__pycache__', 'p131_prev')]
        for f in fs:
            k = names.get(f.lower()) or names.get(f.lower().rsplit('.bak', 1)[0])
            if not k or k in found:
                continue
            p = os.path.join(b, f)
            if hashlib.sha1(open(p, 'rb').read()).hexdigest()[:12] == WANT[k]:
                found[k] = p
for k in sorted(WANT):
    p = found.get(k)
    print('%-70s %s  %s' % (k, WANT[k], p or 'NOT FOUND'))
    if p:
        d = os.path.join(OUT, *k.split('/'))
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(p, d)
print('%d of 6 previous copies kept in %s' % (len(found), OUT))
