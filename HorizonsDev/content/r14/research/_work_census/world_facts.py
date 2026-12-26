"""Round 13: game settings, cities per player and the Earth plot tally from a save COPY.  Read only.

    python -I world_facts.py <save copy> <out.json>
"""
import collections
import json
import struct
import sys

sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa: E402
import save_rows  # noqa: E402

path = sys.argv[1]
data = open(path, 'rb').read()
head = data[:c2csave._body_start(data)]


def class_maps():
    out = {}
    pos = 0
    while True:
        at = head.find(b'\xfd\xff\xff\xff', pos)
        if at < 0:
            return out
        ct, cnt = struct.unpack_from('<ii', head, at + 4)
        if 0 <= ct < 200 and 0 < cnt < 20000 and ct not in out:
            lst = []
            p = at + 12
            ok = True
            for _ in range(cnt):
                n = struct.unpack_from('<i', head, p)[0]
                if not 0 < n < 200:
                    ok = False
                    break
                lst.append(head[p + 4:p + 4 + n].decode('latin-1'))
                p += 4 + n
            if ok:
                out[ct] = lst
        pos = at + 4


CM = class_maps()
raw = c2csave.raw_body(path)
names = save_rows.all_names(path, raw)
u = struct.unpack_from


def cm_by_prefix(pfx):
    for ct, v in CM.items():
        if v and v[0].startswith(pfx):
            return ct, v
    return None, []


def val(t, off, n):
    if t == 32:
        ct, i = u('<ii', raw, off)
        return ('cls', ct, i)
    if t in (33, 34, 36):
        ct, cnt = u('<ii', raw, off)
        if t == 33:
            return ('arr', ct, list(u('<%di' % cnt, raw, off + 8)))
        if t == 34:
            return ('arr', ct, list(raw[off + 8:off + 8 + cnt]))
        return ('arr36', ct, cnt)
    if t in (26, 29):
        cnt = u('<i', raw, off)[0]
        return raw[off + 4:off + 4 + 2 * max(cnt, 0)].decode('utf-16-le', 'replace')
    if t in (27, 28):
        cnt = u('<i', raw, off)[0]
        return raw[off + 4:off + 4 + max(cnt, 0)].decode('latin-1')
    if n == 1:
        return u('<b', raw, off)[0]
    if n == 2:
        return u('<h', raw, off)[0]
    if n == 4:
        return u('<i', raw, off)[0]
    if t in (12, 13, 16, 17):
        cnt = u('<i', raw, off)[0]
        return list(u('<%di' % cnt, raw, off + 4))
    if t in (2, 3, 5):
        cnt = u('<i', raw, off)[0]
        return list(raw[off + 4:off + 4 + cnt])
    return '<t%d n%d>' % (t, n)


def name_of(v):
    if isinstance(v, tuple) and v[0] == 'cls':
        lst = CM.get(v[1], [])
        return lst[v[2]] if 0 <= v[2] < len(lst) else v[2]
    return v


out = {}
# ---- init core + map: top level elements before the first object
first_obj = raw.find(b'\xfe\xff\xff\xff\x01')
init = {}
for nm, t, off, n in save_rows.elements(raw, 0, len(raw), names):
    if nm.startswith('CvInitCore::') or nm.startswith('CvMap::'):
        k = nm.split('::')[1]
        if k in init:
            continue
        v = val(t, off, n)
        if isinstance(v, tuple) and v[0] == 'arr':
            lst = CM.get(v[1], [])
            if k in ('m_abOptions', 'm_abVictories', 'm_abMPOptions'):
                init[k] = [lst[i] if i < len(lst) else i for i, x in enumerate(v[2]) if x]
            elif k in ('m_aeHandicap', 'm_aeCiv', 'm_aeLeader', 'm_aeTeam', 'm_aeSlotStatus', 'm_aeCustomMapOptions'):
                init[k] = v[2]
            continue
        init[k] = name_of(v)
    if nm.startswith('CvGame::'):
        break
out['init'] = init
out['class_types'] = dict((ct, v[0]) for ct, v in CM.items())

# ---- cities per owner
cities = collections.Counter()
citypop = collections.Counter()
for start, end in save_rows.objects(raw, 'CvCity::write'):
    own = None
    pop = 0
    for nm, t, off, n in save_rows.elements(raw, start, end, names):
        if nm == 'CvCity::m_eOwner':
            own = val(t, off, n)
            own = own[2] if isinstance(own, tuple) else own
        elif nm == 'CvCity::m_iPopulation':
            pop = val(t, off, n)
    cities[own] += 1
    citypop[own] += pop or 0
out['cities'] = dict(cities)
out['citypop'] = dict(citypop)

# ---- plots
_, TERR = cm_by_prefix('TERRAIN_')
_, FEAT = cm_by_prefix('FEATURE_')
want = ('m_iX', 'm_iY', 'm_ePlotType', 'm_eTerrainType', 'm_eFeatureType', 'm_eOwner', 'm_iArea')
plots = []
for start, end in save_rows.objects(raw, 'CvPlot::write'):
    p = {}
    for nm, t, off, n in save_rows.elements(raw, start, end, names):
        k = nm.split('::')[-1]
        if k in want and k not in p:
            v = val(t, off, n)
            p[k] = v[2] if isinstance(v, tuple) and v[0] == 'cls' else v
    plots.append(p)
out['n_plots'] = len(plots)
out['plot_keys_seen'] = sorted(set(k for p in plots for k in p))
tt = collections.Counter()
ff = collections.Counter()
pt = collections.Counter()
tf = collections.Counter()
for p in plots:
    ter = p.get('m_eTerrainType', -1)
    tn = TERR[ter] if isinstance(ter, int) and 0 <= ter < len(TERR) else str(ter)
    fe = p.get('m_eFeatureType', -1)
    fn = FEAT[fe] if isinstance(fe, int) and 0 <= fe < len(FEAT) else 'NONE'
    pty = p.get('m_ePlotType', 1)  # default PLOT_HILLS? unknown -> record
    pt[(tn, pty)] += 1
    tt[tn] += 1
    ff[fn] += 1
    tf[(tn, fn)] += 1
out['terrain'] = tt.most_common()
out['feature'] = ff.most_common()
out['terrain_plottype'] = [(a, b, c) for (a, b), c in pt.most_common()]
out['terrain_feature'] = [(a, b, c) for (a, b), c in tf.most_common()]
# y-range of plots by terrain (Earth band detection)
yr = collections.defaultdict(lambda: [10 ** 9, -1, 10 ** 9, -1])
for p in plots:
    ter = p.get('m_eTerrainType', -1)
    tn = TERR[ter] if isinstance(ter, int) and 0 <= ter < len(TERR) else str(ter)
    x, y = p.get('m_iX', -1), p.get('m_iY', -1)
    r = yr[tn]
    r[0] = min(r[0], x)
    r[1] = max(r[1], x)
    r[2] = min(r[2], y)
    r[3] = max(r[3], y)
out['terrain_xy_range'] = dict(yr)
json.dump(out, open(sys.argv[2], 'w'), indent=1, default=str)
print('init', dict((k, v) for k, v in init.items() if not isinstance(v, list) or len(v) < 40))
print('cities', dict(cities))
print('plots', len(plots), out['plot_keys_seen'])
print('terrains', tt.most_common(40))
