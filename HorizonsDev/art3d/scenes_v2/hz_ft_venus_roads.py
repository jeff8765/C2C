# -*- coding: utf-8 -*-
"""Venus under terraforming, tiles with a road: the three closed covers of hz_ft_venus.py with the road lying ON them.

The engine draws terrain, roads, and only then features: a closed cover hides every road under it (stairs.py). So each cover has, besides its three
plain looks, one version for every shape in which the engine draws a road (k_road.py): the very same piece of road, copied onto the cover, with
its shadow or its worn edges. HzWorldwright.py picks the version (the feature's variety) from the roads of the plot and its neighbours.

    path      ROUTE_LUNAR_PATH: inlaid in the cover (k_inlay.py); in the basins it winds past ponds. Beside a plot without a cover the engine draws
              the path itself: there the fringe opens, and the strip runs on over the edge (reach, mouth, k_ground.corners)
    maglev    ROUTE_PLANETARY_MAGLEV and ROUTE_HZ_HOP_NETWORK (the same models): stands above the cover as in the open, with its shadow

Nothing here is bent over hills (the engine sets every model level at the height of the middle of its plot): the covers belong on flat ground, and
Venus has no other on the maps of C2C_Sol.

Sources and result are two folders:
    python scenes_v2/hz_ft_venus.py save                        the nine plain covers              -> out_v2/_hz_ft_venus/   (_ = never installed)
    python scenes_v2/hz_ft_venus_roads.py paint                 meadows without lakes, ponds       -> out_v2/_hz_ft_venus/   (after the line above)
    python scenes_v2/hz_ft_venus_roads.py save [part/parts]     ALL models of the game, textures   -> out_v2/hz_ft_venus/    (save 1/3, 2/3, 3/3 at the same time)
    python scenes_v2/hz_ft_venus_roads.py check [part/parts]    every model read again, nothing missing, nothing too much
    python scenes_v2/hz_ft_venus_roads.py table                 staging/KS/_work/venus_roads.tsv: number (= variety) of every version, for gen_ks.py (XML) and
                                                                gen_kp.py (tables of the script)
    python scenes_v2/hz_ft_venus_roads.py list                  the same for reading
Then: gen_ks.py, gen_kp.py, install_v2.py install hz_ft_venus.
"""
import math
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.dirname(HERE), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import numpy as np            # noqa: E402
import shapely                # noqa: E402
from shapely.geometry import Point, Polygon         # noqa: E402
from shapely.ops import unary_union                 # noqa: E402

import k_inlay as ki          # noqa: E402
import k_road                 # noqa: E402
import meshkit as mk          # noqa: E402
import nifkit                 # noqa: E402
import sculpt as sc           # noqa: E402
import texkit as tk           # noqa: E402

SRC, OUT = os.path.join(sc.OUT2, '_hz_ft_venus'), os.path.join(sc.OUT2, 'hz_ft_venus')
TABLE = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'staging', 'KS', '_work', 'venus_roads.tsv')
COVERS = ('hz_ft_cooling_crust', 'hz_ft_carbon_snowfields', 'hz_ft_temperate_basins')
PLAIN = 3
PLAIN_LOOKS = ('', '_v1', '_v2')
# more plain looks of one cover, numbered after all versions with a road: {cover: ((suffix of the model, picture), ...)}. Meadows without a lake, the
# grounds of the paths: a lake in every tile stood in rows like wallpaper (HzWorldwright.py mixes them, LOOK_TILE)
MORE = {'hz_ft_temperate_basins': (('_v3', '_p0'), ('_v4', '_p1'), ('_v5', '_p2'))}
KINDS = ('path', 'maglev')
# arms that often have the same arms beside them (long straight lines, dense nets): three grounds in turn
LONG = [k_road.mask(t) for t in ('N S', 'E W', 'NE SW', 'SE NW', 'NE SE SW NW')]
# maglev arms reach to the middle of the next plot. If the piece of that plot has no arm back (0.4 % of the plots), a cover there would hide the half
# of the arm that lies over it: so a cover shows the arms of its neighbours too. Four sets arise that the game has no piece for (found by `check`)
EXTRA = [k_road.mask(t) for t in ('N NE E', 'E SE S', 'S SW W', 'N W NW')]
POND = 'hz_ft_temperate_basins_w.dds'
ROAD_TEX = {'path': 'hz_ft_road_path.dds', 'maglev': 'hz_ft_road_maglev.dds'}             # the game's own pictures, beside the models
PONDS = [(25.0, 17.0, 62.0), (24.0, 20.0, 62.0)]                 # half length, half width of the water, side of the picture in units
#        ground near a path (dark, colours it takes: red, green, blue)   shadow of the maglev
SHADE = {'hz_ft_cooling_crust': ((0.42, (0.80, 1.0, 1.05)), (0.50, (0.62, 0.98, 1.10))),
         'hz_ft_carbon_snowfields': ((0.60, (1.0, 0.92, 0.80)), (0.58, (1.0, 0.90, 0.72))),
         'hz_ft_temperate_basins': ((0.55, (0.95, 1.0, 1.05)), (0.55, (1.0, 0.94, 0.90)))}
INNER = 46.0                 # maglev: this near the middle it writes no depth, so that units and improvements stand before it as on open ground


# ------------------------------------------------------------------------------------------------------------ which versions
def extra_sets(R):
    """the sets of arms that occur when a cover shows its neighbours' arms too (EXTRA), found by trying 2.5 million plots of random road nets"""
    T = np.array([R.table[m] for m in range(256)])
    rng = np.random.default_rng(1)
    seen = set(R.sets)
    for d in (0.1, 0.2, 0.35, 0.5, 0.65, 0.8, 0.9):
        g = rng.random((600, 600)) < d
        M = np.zeros(g.shape, int)
        for i, (a, b) in enumerate(k_road.STEP):
            M |= np.roll(np.roll(g, -a, 1), -b, 0).astype(int) << i
        A = T[M] * g
        U = A.copy()
        for i, (a, b) in enumerate(k_road.STEP):
            U |= ((np.roll(np.roll(A, -a, 1), -b, 0) >> ((i + 4) % 8)) & 1) << i
        seen |= set(U[g].tolist())
    return sorted(seen - set(R.sets))


def versions():
    """[(kind, arms, look)] in the order of their numbers: variety = PLAIN + index"""
    out = []
    for kind in KINDS:
        R = roads(kind)
        for a in (R.sets if kind == 'path' else sorted(R.sets + EXTRA)):
            for k in range(3 if a in LONG else 1):
                out.append((kind, a, k))
    return out


_roads = {}


def roads(kind):
    if kind not in _roads:
        _roads[kind] = k_road.Roads(kind)
    return _roads[kind]


def file_name(cover, kind, arms, look):
    return '%s_%s%02x%s' % (cover, kind[0], arms, 'abc'[look])


# ------------------------------------------------------------------------------------------------------------ what a version is made of
def as_part(s, name=None):
    """a shape read by nifkit.load -> Part"""
    p = s['props']
    key = (p['alpha_flags'], p['zflags'])
    kind = 'opaque' if key[0] is None else 'cutout_nb'
    m = mk.Mesh(s['v'], s['f'], s['uv'], s['n'], s['c'])
    return nifkit.Part(name or s['name'], m, s['props']['textures']['base'][0], kind=kind, double_sided=p['draw_mode'] == 3,
                       threshold=p['alpha_threshold'] if key[0] is not None else None)


_ground = {}


def ground(cover, look):
    """(texture name, alpha, [standing parts]) of picture `look` of a cover: '' _v1 _v2, or for the basins _p0 _p1 _p2 (no lakes)"""
    key = (cover, look)
    if key not in _ground:
        n = cover + look
        img = np.asarray(tk.load_dds(os.path.join(SRC, n + '.dds')), np.float32) / 255
        L = nifkit.load(os.path.join(SRC, n + '.nif'))
        P = [as_part(s) for s in L['shapes'] if s['name'] != 'ground']
        z = [s for s in L['shapes'] if s['name'] == 'ground'][0]['v']
        # bring trees and stones from the old level plate to the sloping plane: every thing as a whole
        old = z[:, 2].mean() if np.ptp(z[:, 2]) < 1e-3 else None
        _ground[key] = (n + '.dds', img[..., 3], [things(p, old) for p in P])
    return _ground[key]


def things(part, level):
    """(part, number of the thing of every triangle, outlines): connected pieces that overlap from above belong together"""
    v, f = part.v, part.f
    q = np.round(v * 50).astype(np.int64)
    _, w = np.unique(q, axis=0, return_inverse=True)
    w = w.reshape(-1)
    par = np.arange(w.max() + 1)

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    for a, b, c in w[f]:
        a, b, c = find(a), find(b), find(c)
        par[b] = a
        par[find(c)] = a
    lab = np.array([find(i) for i in w[f[:, 0]]])
    ids = np.unique(lab)
    hull = [shapely.MultiPoint(v[np.unique(f[lab == i])][:, :2]).convex_hull.buffer(0.2) for i in ids]
    # discs of one crown and its trunk: join what overlaps by more than a third of the smaller
    grp = list(range(len(ids)))
    for i in range(len(ids)):
        for j in range(i):
            if hull[i].intersects(hull[j]) and hull[i].intersection(hull[j]).area > 0.34 * min(hull[i].area, hull[j].area):
                a, b = grp[i], grp[j]
                grp = [b if g == a else g for g in grp]
    num = {g: k for k, g in enumerate(sorted(set(grp)))}
    of = np.array([num[grp[k]] for k in np.searchsorted(ids, lab)])
    out = [unary_union([hull[k] for k in range(len(ids)) if num[grp[k]] == n]) for n in range(len(num))]
    v = part.v.copy()
    if level is not None:
        for n, h in enumerate(out):
            c = h.centroid
            i = np.unique(f[of == n])
            v[i, 2] += ki.plane(c.x, c.y) - level
    part.v = v
    return part, of, out


def standing(items, zone):
    """trees and stones except those that touch the zone (a path, a pond)"""
    out = []
    for part, of, hull in items:
        keep = np.ones(len(of), bool)
        if zone is not None:
            for n, h in enumerate(hull):
                if h.intersects(zone):
                    keep[of == n] = False
        if not keep.any():
            continue
        import copy
        p = copy.copy(part)
        arr = [p.v, p.uv, p.n] + ([p.c] if p.c is not None else [])
        r = ki.compact(arr[0], part.f[keep], *arr[1:])
        p.v, p.f, p.uv, p.n = r[0], r[1], r[2], r[3]
        p.c = r[4] if p.c is not None else None
        out.append(p)
    return out


def geometry(R, arms, pick):
    """the piece; arms that no piece has: the largest piece inside them and single arms"""
    if arms in R.piece:
        return R.geometry(arms, pick)
    a = max((s for s in R.sets if s & ~arms == 0), key=lambda s: bin(s).count('1'))
    G = R.geometry(a, pick)
    for i in range(8):
        if (arms & ~a) >> i & 1:
            G = G + R.geometry(1 << i, 0)
    return G


def ponds_for(foot, seed, ponds=PONDS):
    """[(x, y, turn, size, which)] beside the path"""
    rng = np.random.default_rng(seed)
    free = Polygon([(-78, -78), (78, -78), (78, 78), (-78, 78)])
    g = np.linspace(-72, 72, 37)
    X, Y = [q.ravel() for q in np.meshgrid(g, g)]
    pts = shapely.points(X, Y)
    d = np.minimum(shapely.distance(pts, foot) - 5.5, shapely.distance(pts, free.exterior) + 4.0)
    out = []
    for k, (most, least) in enumerate(((1.0, 0.52), (0.62, 0.40))):
        s = d * (0.92 + 0.16 * rng.random(len(d)))
        i = int(np.argmax(np.where(d > 0, np.minimum(s, 31.0 * most) + 3.0 * rng.random(len(d)), -9)))
        w = int(rng.integers(len(ponds)))
        size = min(d[i] / (0.5 * ponds[w][2]) * 1.06, most)                          # the water is smaller than its picture: 1.06
        if size < least:
            break
        out.append((X[i], Y[i], rng.random() * 360, size, w))
        d = np.minimum(d, np.hypot(X - X[i], Y - Y[i]) - 0.5 * ponds[w][2] * size - 9.0)
    return out


def pond_mesh(p, ponds=PONDS):
    """octagon with the pond's picture: (v, f, uv, outline)"""
    x, y, a, s, w = p
    r = 0.5 * ponds[w][2] * s
    c, z = math.cos(math.radians(a)), math.sin(math.radians(a))
    q = [(-0.41, -1), (0.41, -1), (1, -0.41), (1, 0.41), (0.41, 1), (-0.41, 1), (-1, 0.41), (-1, -0.41)]
    v = np.array([(x + r * (px * c - py * z), y + r * (px * z + py * c), 0.0) for px, py in q])
    uv = np.array([((w + 0.5 + 0.5 * px) / len(ponds), 0.5 - 0.5 * py) for px, py in q])
    f = np.array([(0, i, i + 1) for i in range(1, 7)])
    return v, f, uv, Polygon(v[:, :2])


def number(R, arms):
    """of a set of arms: which picture of the cover and which of the game's random paths it gets"""
    sets = sorted(R.sets)
    return sets.index(arms) if arms in sets else 90 + bin(arms).count('1')


def shadows(G):
    """[outline of the shadow of straight lanes and hub, of diagonal lanes]. The shadow of a diagonal lane leaves the plot beside the corner and falls on
    a plot that knows nothing of it: it has to fade out before (from 45 to 90 units)"""
    S = [[], []]
    for _, v, f, uv, n in G:
        c = np.abs(v[f][:, :, :2]).min(axis=2).max(axis=1)                    # > 12: away from both axes = diagonal lane
        for k, m in enumerate((c <= 14, c > 14)):
            if m.any():
                S[k].append(ki.cast(v, f[m]))
    S = [ki.tidy(unary_union(q).buffer(-1.0)) if q else Polygon() for q in S]
    S[1] = S[1].difference(S[0].buffer(0.05)) if not S[1].is_empty else S[1]
    return S


def track(G, texture, inner='under_cut'):
    """the maglev as the engine draws it, 3 above the ground: [what is near the middle, without depth; the rest]"""
    near, far = [], []
    for _, v, f, uv, n in G:
        up = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        f = f[up[:, 2] > -0.5 * np.linalg.norm(up, axis=1)]                       # nobody sees it from below
        v = v + np.array([0.0, 0.0, 3.0 - ki.LIFT])                               # the engine draws roads 3 above the ground
        mid = (np.abs(v[f][:, :, :2]).max(axis=(1, 2)) <= INNER)
        for lst, m in ((near, mid), (far, ~mid)):
            if m.any():
                a, b, c, d = ki.compact(v, f[m], uv, n)
                lst.append(mk.Mesh(a, b, c, d))
    out = []
    if near:
        out.append(nifkit.Part('road_near', mk.merge(near), texture, kind=inner))
    if far:
        out.append(nifkit.Part('road', mk.merge(far), texture, kind='opaque'))
    return out


_arr = {}


def build(cover, kind, arms, look, inner='under_cut'):
    """[Part] of one version"""
    R = roads(kind)
    num = number(R, arms)
    pic = (num + look) % 3
    dark, tone = SHADE[cover][KINDS.index(kind)]
    if kind == 'path':
        pick = (num + look) % 7
        basin = cover.endswith('basins')
        tex, alpha, items = ground(cover, '_p%d' % pic if basin else ('', '_v1', '_v2')[pic])
        key = (kind, arms, look, basin)
        _, v, f, uv, n = geometry(R, arms, pick)[0]
        ways = [k_road.STEP[i] for i in range(8) if arms >> i & 1]
        v, f, uv = ki.reach(v, f, uv, ways)
        if key not in _arr:
            _arr.clear()
            foot = ki.tidy(ki.footprint(v, f))
            tris = [Polygon(q) for q in v[f][:, :, :2]]
            pools = ponds_for(foot, 100 * num + look) if basin else []
            pm = [pond_mesh(p) for p in pools]
            rng = np.random.default_rng(1000 + 100 * num + look)
            open_ = [ki.mouth(s, rng) for s in ways if 0 in s]
            lines = [foot, foot.buffer(4.5, quad_segs=1).simplify(0.6)] + [t for t in tris if t.area > 1e-3] + [m[3] for m in pm] + open_
            _arr[key] = (ki.Arrangement(lines), foot, pm, unary_union(open_))
        A, foot, pm, open_ = _arr[key]
        zone = unary_union([foot.buffer(1.0)] + [m[3].buffer(-2.0) for m in pm])
        out = [ki.plate(A, tex, alpha, foot, 4.5, dark, tone=tone, cut=open_)]
        if pm:
            q = [ki.ribbon(A, m[0], m[1], m[2], POND, up=0.25) for m in pm]
            w = mk.merge([mk.Mesh(p.v, p.f, p.uv, p.n) for p in q])
            out.append(nifkit.Part('pond', w, POND, kind='cutout_nb'))
        out += standing(items, zone)
        out.append(ki.ribbon(A, v, f, uv, ROAD_TEX[kind], kind='opaque'))
        return out
    tex, alpha, items = ground(cover, ('', '_v1', '_v2')[pic])
    G = geometry(R, arms, 0)
    key = (kind, arms)
    if key not in _arr:
        _arr.clear()
        S = shadows(G)
        al = unary_union(S)
        _arr[key] = (ki.Arrangement([al, al.buffer(4.0, quad_segs=1).simplify(0.6)], lines=ki.LINES + (68.0, -68.0)), S)
    A, S = _arr[key]

    def shadow(xy):
        e = np.abs(xy).max(1)
        a, b = ki.shade(xy, S[0], 4.0, dark), ki.shade(xy, S[1], 4.0, dark)
        return np.minimum(a, 1 - (1 - b) * np.clip((90.0 - e) / 45.0, 0, 1))
    return [ki.plate(A, tex, alpha, shadow, tone=tone)] + standing(items, None) + track(G, ROAD_TEX[kind], inner)


# ------------------------------------------------------------------------------------------------------------ pictures
def paint():
    import hz_ft_venus as S
    import k_ground as kg
    from sculpt import C, lerp, ramp, sstep, tint
    # meadows without lakes, more trees
    fields = [[(58, -20, 34, 26, 8), (-52, 58, 30, 24, -20)], [(-60, 14, 32, 28, -6), (48, 56, 28, 24, 12)], [(-18, 62, 32, 24, 4), (22, -58, 34, 26, -8)]]
    models = {}
    for i in range(3):
        n = 'hz_ft_temperate_basins_p%d' % i
        models[n] = S.basin(n, 3 + i, lakes=[], fields=fields[i], trees=(13, 14))
        print(n, 'painted')
    # ponds, one picture beside the other; painted on a field of their own and cut out
    ims = []
    for k, (rx, ry, side) in enumerate(PONDS):
        T = kg.Field('pond%d' % k, 1500 + 7 * k, n=512, half=side / 2, z=0.0, north=0.0)
        X, Y = T.X, T.Y
        q = np.hypot(X / rx, Y / ry)
        d = (1 - q) * min(rx, ry) + 5.0 * T.noise(24, 5, 1) + 1.2 * T.noise(6, 3, 2)
        d = np.minimum(d, side / 2 - 4.5 - np.hypot(X, Y) + 2.0 * T.noise(12, 3, 4) + 6.0)
        pond, depth = sstep(-0.5, 0.5, d), np.clip(d / 13.0, 0, 1)
        beach = sstep(-4.6, -2.2, d + 1.6 * T.noise(9, 3, 3)) * (1 - pond)
        sand = tint(lerp('#e8d3a0', '#cfae78', 0.5 + 0.8 * T.noise(12, 3, 14)), 1 + 0.12 * T.photo('sand', 36))
        lush = tint('#4c8436', 1 + 0.26 * T.photo('grass', 36))
        col = lerp(lush, sand, beach)
        col = lerp(col, '#a98a5c', 0.6 * np.exp(-((d + 0.9) / 1.0) ** 2) * (1 - pond))
        water = ramp(depth, [(0.0, '#8fd0c0'), (0.12, '#4fb3b4'), (0.45, '#2a86a0'), (0.85, '#1c5f86'), (1.0, '#174c74')])
        water = lerp(water, '#d8eef4', 0.30 * sstep(0.10, 0.60, sc.fbm(X / 40.0, Y / 10.0, 1.0, 4, 60 + k)))
        water = lerp(water, '#f2fbfa', 0.60 * np.exp(-((d - 0.9) / 0.5) ** 2) * sstep(-0.2, 0.3, T.noise(10, 3, 15)))
        col = lerp(col, water, pond)
        a = sstep(-6.8, -5.0, d + 1.6 * T.noise(7, 3, 5)) * sstep(side / 2 - 0.4, side / 2 - 1.6, np.maximum(np.abs(X), np.abs(Y)))
        import cv2
        im = np.concatenate([np.clip(col, 0, 1), a[..., None]], -1).astype(np.float32)
        ims.append(cv2.resize(im, (256, 256), interpolation=cv2.INTER_AREA))
    img = np.clip(np.concatenate(ims, 1), 0, 1)
    os.makedirs(SRC, exist_ok=True)
    for n, (parts, tex) in models.items():
        for fn, (im, fmt) in tex.items():
            if fn.endswith('_t.dds'):
                continue                                                          # the trees' picture is that of the plain covers
            tk.save(im, os.path.join(SRC, fn), fmt)
        nifkit.write(os.path.join(SRC, n + '.nif'), parts)
    tk.save(img, os.path.join(SRC, POND), 'dxt5')
    print('ponds', img.shape)


# ------------------------------------------------------------------------------------------------------------ all files
def plain(cover, look):
    """the cover without a road, on the common slope"""
    tex, alpha, items = ground(cover, look)
    return [ki.plate(ki.Arrangement(), tex, alpha)] + standing(items, None)


def names():
    """[[(model name, function that builds it)]], in groups that share their work"""
    out = [[(c + l, lambda c=c, l=l: plain(c, l)) for c in COVERS for l in PLAIN_LOOKS] +
           [(c + l, lambda c=c, p=p: plain(c, p)) for c in sorted(MORE) for l, p in MORE[c]]]
    last = None
    for kind, arms, look in versions():
        if (kind, arms) != last:
            out.append([])
            last = (kind, arms)
        out[-1] += [(file_name(c, kind, arms, look), lambda c=c, k=kind, a=arms, l=look: build(c, k, a, l)) for c in COVERS]
    return out


def textures():
    """the pictures that the models name: (file name, original bytes or None = from SRC)"""
    fs = [(f, None) for f in sorted(os.listdir(SRC)) if f.endswith('.dds')]
    for k in KINDS:
        R = roads(k)
        R.geometry(R.sets[0])
        d = os.path.dirname(R.files(R.piece[R.sets[0]][0])[0])
        fs.append((ROAD_TEX[k], R._bytes(d + '/' + R.texture[0])))
    return fs


def part(text):
    i, n = [int(x) for x in text.split('/')] if text else (1, 1)
    return i - 1, n


def save(which=''):
    i, n = part(which)
    os.makedirs(OUT, exist_ok=True)
    if i == 0:
        import shutil
        for fn, data in textures():
            if data is None:
                for e in ('.dds', '.png'):
                    if os.path.exists(os.path.join(SRC, fn[:-4] + e)):
                        shutil.copy2(os.path.join(SRC, fn[:-4] + e), os.path.join(OUT, fn[:-4] + e))
            else:
                with open(os.path.join(OUT, fn), 'wb') as f:
                    f.write(data)
    k = 0
    for g in names()[i::n]:
        for name, fn in g:
            nifkit.write(os.path.join(OUT, name + '.nif'), fn())
            k += 1
    print('part %d of %d: %d models' % (i + 1, n, k))


def check(which=''):
    i, n = part(which)
    want = [name for g in names() for name, _ in g]
    if i == 0:
        have = {f[:-4] for f in os.listdir(OUT) if f.endswith('.nif')}
        assert have == set(want), ('missing', sorted(set(want) - have)[:5], 'too much', sorted(have - set(want))[:5])
        t = {f for f, _ in textures()}
        assert {f for f in os.listdir(OUT) if f.endswith('.dds')} == t, 'textures: %s' % sorted({f for f in os.listdir(OUT) if f.endswith('.dds')} ^ t)
        assert extra_sets(roads('maglev')) == sorted(EXTRA), 'EXTRA: %s' % [k_road.arms_text(a) for a in extra_sets(roads('maglev'))]
    size, tris, most = 0, 0, (0, '')
    for name in want[i::n]:
        p = os.path.join(OUT, name + '.nif')
        r = nifkit.verify(p)
        lo, hi = r['bounds']
        assert lo[2] + ki.LIFT > -1.5 and max(abs(lo[0]), abs(lo[1]), hi[0], hi[1]) < 175, (name, lo, hi)             # -1.5: stones stick in the ground
        size += os.path.getsize(p)
        tris += r['tris']
        most = max(most, (r['tris'], name))
    print('part %d of %d: %d models good, %.1f MB, %d triangles each, most %d (%s)' % ((i + 1, n, len(want[i::n]), size / 1e6, tris // len(want[i::n])) + most))


def table():
    import hz_ft_soft_roads as S                         # Mars and the Moon: the same numbers
    T = roads('path').table
    assert T == roads('maglev').table
    more = dict([(c, [l for l, _ in MORE[c]]) for c in MORE], **S.MORE)
    L = ['# Roads on the ground covers of Mars, the Moon and Venus: one variety of a cover for every shape of road, the same numbers for all seven.',
         '# GENERATED by art3d/scenes_v2/hz_ft_venus_roads.py table.',
         '# V  variety  file suffix  kind of road  arms (bit i = i x 45 degrees clockwise from north)  look (straight lines have three)',
         '# P  cover  variety  file suffix: more plain looks that one cover alone has',
         '# A  neighbours with a road (0..255)  arms that the game draws then (CIV4RouteModelInfos)']
    for i, l in enumerate(PLAIN_LOOKS):
        L.append('V\t%d\t%s\tplain\t0\t%d' % (i, l or '-', i))
    for i, (kind, arms, look) in enumerate(versions()):
        L.append('V\t%d\t%s\t%s\t%d\t%d' % (PLAIN + i, file_name('', kind, arms, look), kind, arms, look))
    for c in sorted(more):
        L += ['P\t%s\t%d\t%s' % (c, PLAIN + len(versions()) + i, l) for i, l in enumerate(more[c])]
    L += ['A\t%d\t%d' % (m, T[m]) for m in range(256)]
    with open(TABLE, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(L) + '\n')
    print(TABLE, len(L))


if __name__ == '__main__':
    a = sys.argv[1:]
    t0 = time.time()
    if a[:1] == ['paint']:
        paint()
    elif a[:1] == ['save']:
        save(*a[1:2])
    elif a[:1] == ['check']:
        check(*a[1:2])
    elif a[:1] == ['table']:
        table()
    elif a[:1] == ['list']:
        V = versions()
        for i, (k, m, l) in enumerate(V):
            print(PLAIN + i, k, k_road.arms_text(m), l, file_name('*', k, m, l))
        print(len(V), 'versions for each cover')
    else:
        print(__doc__)
    print('%.0f s' % (time.time() - t0))
