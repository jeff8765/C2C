"""Per plot: owner, area, terrain, plot type, revealed teams, cached found values per player.  Read only.
    python -I found_values.py <save> <out.json>
"""
import json
import struct
import sys
sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa
import save_rows  # noqa

path = sys.argv[1]
raw = c2csave.raw_body(path)
names = save_rows.all_names(path, raw)
u = struct.unpack_from
plots = []
types_seen = {}
for s, e in save_rows.objects(raw, 'CvPlot::write'):
    p = {}
    for nm, t, off, n in save_rows.elements(raw, s, e, names):
        k = nm.split('::')[-1]
        types_seen.setdefault(k, (t, n))
        if k in ('m_iX', 'm_iY') and k not in p:
            p[k] = u('<h', raw, off)[0]
        elif k == 'm_iArea' and k not in p:
            p[k] = u('<i', raw, off)[0]
        elif k == 'm_eOwner' and k not in p:
            p[k] = u('<b', raw, off)[0]
        elif k == 'm_ePlotType' and k not in p:
            p[k] = u('<h', raw, off)[0]
        elif k in ('m_eTerrainType', 'm_eFeatureType', 'm_eBonusType', 'm_eImprovementType') and k not in p:
            p[k] = u('<ii', raw, off)[1]
        elif k == 'm_aiFoundValue':
            p['fv_raw'] = (t, n, off)
        elif k == 'm_abRevealed':
            p['rev_raw'] = (t, n, off)
    for key in ('fv_raw', 'rev_raw'):
        if key in p:
            t, n, off = p.pop(key)
            # arrays: count-prefixed (t2/3/5 bytes, t12/13/16/17 ints)
            cnt = u('<i', raw, off)[0]
            if t in (12, 13, 16, 17):
                arr = list(u('<%dI' % cnt, raw, off + 4))
            else:
                arr = list(raw[off + 4:off + 4 + cnt])
            if key == 'fv_raw':
                p['fv'] = {i: v for i, v in enumerate(arr) if v}
            else:
                p['rev'] = [i for i, v in enumerate(arr) if v]
    plots.append(p)
json.dump({'plots': plots, 'types': types_seen}, open(sys.argv[2], 'w'))
print(len(plots), {k: types_seen.get(k) for k in ('m_aiFoundValue', 'm_abRevealed', 'm_eOwner')})
print(sum(1 for p in plots if 'fv' in p), sum(1 for p in plots if 'rev' in p))
