"""Per team: at-war list and war plans.   python -I wars.py <save>"""
import collections
import struct
import sys
sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa
import save_rows  # noqa

path = sys.argv[1]
raw = c2csave.raw_body(path)
names = save_rows.all_names(path, raw)
u = struct.unpack_from
allnames = collections.Counter()
for start, end in save_rows.objects(raw, 'CvTeam::write'):
    tid = None
    out = {}
    for nm, t, off, n in save_rows.elements(raw, start, end, names):
        allnames[nm] += 1
        k = nm.split('::')[-1]
        if k == 'm_eID' and tid is None:
            tid = u('<i', raw, off)[0]
        if k in ('m_abAtWar', 'm_abPermanentWarPeace') and k not in out:
            cnt = u('<i', raw, off)[0]
            out[k] = [i for i, x in enumerate(raw[off + 4:off + 4 + cnt]) if x]
        if 'WarPlan' in k and k not in out:
            if t in (12, 13, 16, 17):
                cnt = u('<i', raw, off)[0]
                v = list(u('<%di' % cnt, raw, off + 4))
                out[k] = [(i, x) for i, x in enumerate(v) if x not in (-1, 0)]
            else:
                out[k] = (t, n, raw[off:off + 16].hex())
    if tid is not None and tid < 20:
        print(tid, out)
print([x for x in allnames if 'War' in x or 'war' in x])
