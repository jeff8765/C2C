# -*- coding: utf-8 -*-
"""Mars and Moon under terraforming, tiles with a road: the four soft covers of hz_ft_mars.py and hz_ft_moon.py with the road ON them.

The engine draws terrain, roads, and only then features: of a road under these covers only fragments showed, in the gaps (run v3final). As on Venus
(hz_ft_venus_roads.py: numbers, table of the game's road pieces, which arms) every cover has one version for each shape of road. But its ground stays the soft
picture with gaps, because six very different grounds of Mars and five of the Moon look through them. What makes that possible is the kind 'under'
(nifkit.KINDS): blended, yet drawn at once in the order of the file and before units and improvements. So the parts of a model are, in this order:

    ground      the cover, its own picture
    earth       only with a path: strip of the same picture without gaps. The engine draws one of up to six random paths of the same shape, nobody knows which;
                it has to vanish under this strip, and our own path lies on it
    ponds       only with a path: lakes and crater ponds, placed where the path leaves room (a path takes one of the pictures without water)
    gloom       shadow of lanes and halls, bed of the path: black, soft (alpha of the points), so it darkens the terrain in the gaps too
    buildings   stones, glass halls; trees
    road_near   maglev near the middle: without depth, so that units and improvements stand before it as on open ground
    road        the rest of the lanes, 25 units above; or the path

Glass halls (Roofed Vales) stand where their picture has a trench for them. Lanes pass over them, a path cannot: with a path the vales have a
plain ground (hz_ft_moon.floor), and the halls are placed beside the path, for every shape of path anew (halls).

    python scenes_v2/hz_ft_mars.py save; ... hz_ft_moon.py save         the plain covers             -> out_v2/_hz_ft_mars/, _hz_ft_moon/  (_ = never installed)
    python scenes_v2/hz_ft_soft_roads.py mars|moon paint                pictures without gaps        -> the same folders (after the line above)
    python scenes_v2/hz_ft_soft_roads.py mars|moon save [part/parts]    ALL models of the game       -> out_v2/hz_ft_mars/, hz_ft_moon/
    python scenes_v2/hz_ft_soft_roads.py mars|moon check [part/parts]   every model read again, nothing missing, nothing too much, no hall over the edge
The numbers of the versions are those of Venus: hz_ft_venus_roads.py table."""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.dirname(HERE), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import numpy as np            # noqa: E402
import shapely                # noqa: E402
from shapely.affinity import translate              # noqa: E402
from shapely.geometry import LineString, Point, Polygon, box       # noqa: E402
from shapely.ops import unary_union                 # noqa: E402

import hz_ft_venus_roads as V  # noqa: E402
import k_ground as kg         # noqa: E402
import k_inlay as ki          # noqa: E402
import k_road                 # noqa: E402
import meshkit as mk          # noqa: E402
import nifkit                 # noqa: E402
import sculpt as sc           # noqa: E402
import texkit as tk           # noqa: E402

WORLDS = {'mars': ('hz_ft_thaw_fields', 'hz_ft_lichen_fields'), 'moon': ('hz_ft_roofed_vales', 'hz_ft_lunar_heath')}
VALES = 'hz_ft_roofed_vales'
LOOKS = V.PLAIN_LOOKS                                   # pictures under a maglev: the three first plain ones
DRY = ('_v3', '_v4', '_v5')                             # under a path: pictures without water ...
PATHS = {'hz_ft_thaw_fields': DRY, 'hz_ft_lichen_fields': LOOKS, 'hz_ft_roofed_vales': ('_g0', '_g1', '_g2'), 'hz_ft_lunar_heath': DRY}
MORE = {'hz_ft_thaw_fields': DRY, 'hz_ft_lunar_heath': DRY}       # ... which are plain looks as well (HzWorldwright.py mixes all six, LOOK_TILE)
PONDS = {'hz_ft_thaw_fields': [(24.0, 15.0, 64.0)] * 2, 'hz_ft_lunar_heath': [(17.0, 17.0, 50.0)] * 2}     # half axes of the water, side of the picture
GRID = dict(lines=(-108.0, -90.0, -45.0, 0.0, 45.0, 90.0, 108.0), across=(-101.0, -90.0, -45.0, 0.0, 45.0, 90.0, 115.0))
PLOT = box(-90, -90, 90, 90)
# shadows end exactly on the edge of the plot: those of two neighbours would add up where they overlap (seen in the first preview as dark blocks)
INSIDE = dict(lines=(-90.0, -45.0, 0.0, 45.0, 90.0))
FINE = dict(lines=(-90.0, -68.0, -45.0, 0.0, 45.0, 68.0, 90.0))
#        how dark: bed of a path, shadow of the maglev
GLOOM = {'hz_ft_thaw_fields': (0.38, 0.40), 'hz_ft_lichen_fields': (0.42, 0.42), 'hz_ft_roofed_vales': (0.30, 0.36), 'hz_ft_lunar_heath': (0.42, 0.42)}


def src(world):
    return os.path.join(sc.OUT2, '_hz_ft_' + world)


def out(world):
    return os.path.join(sc.OUT2, 'hz_ft_' + world)


def world_of(cover):
    return [w for w in WORLDS if cover in WORLDS[w]][0]


# ------------------------------------------------------------------------------------------------------------ what a version is made of
_ground = {}


def ground(cover, look):
    """(texture name, alpha, mesh of the ground, [standing parts]) of a plain cover"""
    key = (cover, look)
    if key not in _ground:
        n = cover + look
        d = src(world_of(cover))
        img = np.asarray(tk.load_dds(os.path.join(d, n + '.dds')), np.float32) / 255
        L = nifkit.load(os.path.join(d, n + '.nif'))
        g = [s for s in L['shapes'] if s['name'] == 'ground'][0]
        assert np.ptp(g['v'][:, 2]) < 1e-3 and abs(g['v'][0, 2] - ki.LEVEL) < 1e-3, (n, g['v'][:, 2].min())
        _ground[key] = (n + '.dds', img[..., 3], mk.Mesh(g['v'], g['f'], g['uv'], g['n']),
                        [V.things(V.as_part(s), None) for s in L['shapes'] if s['name'] != 'ground'])
    return _ground[key]


def gloom(shades, texture, grid=FINE):
    """Shadows: [(polygon, how dark 0..1, width of the soft rim, function of the points or None)] -> one black part, cut at the edge of the plot. A polygon
    that goes on in the next plot has to reach over the edge, else its rim would be soft there"""
    P = [q for q in shades if not q[0].is_empty]
    if not P:
        return []
    A = ki.Arrangement([q for g, _, w, _ in P for q in (g, g.buffer(w, quad_segs=1).simplify(0.8))], **grid)
    t = np.zeros(len(A.v))
    for g, dark, w, fn in P:
        t = np.maximum(t, dark * ki.near(g, w)(A.v) * (1.0 if fn is None else fn(A.v)))
    keep = t[A.f].max(1) > 0.004
    v, f, t = ki.compact(A.v, A.f[keep], t)
    m = mk.Mesh(np.column_stack([v, np.full(len(v), ki.LEVEL + 0.05)]), f, np.full((len(v), 2), 0.5), np.tile([0.0, 0.0, 1.0], (len(v), 1)))
    m.c = np.column_stack([np.zeros((len(v), 3)), t])
    return [nifkit.Part('gloom', m, texture, kind='under')]


def lanes(R, arms, G):
    """[outline of the shadow of straight lanes and station, of diagonal lanes]. A shadow falls 23 units to the west and 18 to the north: the straight lanes of the
    neighbours in the east and in the south throw theirs on this plot"""
    a, b = V.shadows(G)
    more = [translate(V.shadows(V.geometry(R, k_road.mask(t), 0))[0], dx, dy) for bit, t, dx, dy in ((2, 'E W', 180, 0), (4, 'N S', 0, -180)) if arms >> bit & 1]
    if more:
        a = ki.tidy(unary_union([a] + more).buffer(1.6, join_style='mitre').buffer(-1.6, join_style='mitre'))
        b = b.difference(a.buffer(0.05)) if not b.is_empty else b
    return a, b


def fall(xy):
    """shadows of diagonal lanes fade out toward the edge of the plot (hz_ft_venus_roads.shadows)"""
    return np.clip((90.0 - np.abs(xy).max(1)) / 45.0, 0, 1)


def maglev(cover, arms, look, inner='under_cut'):
    R = V.roads('maglev')
    tex, alpha, mesh, items = ground(cover, LOOKS[(V.number(R, arms) + look) % 3])
    G = V.geometry(R, arms, 0)
    a, b = lanes(R, arms, G)
    dark = GLOOM[cover][1]
    return ([nifkit.Part('ground', mesh, tex, kind='under')] + gloom([(a, dark, 4.0, None), (b, dark, 4.0, fall)], V.ROAD_TEX['maglev']) +
            V.standing(items, None) + V.track(G, V.ROAD_TEX['maglev'], inner))


def pools(cover, foot, seed):
    """([Part], outline) of the lakes beside a path"""
    if cover not in PONDS:
        return [], Polygon()
    m = [V.pond_mesh(q, PONDS[cover]) for q in V.ponds_for(foot, seed, PONDS[cover])]
    if not m:
        return [], Polygon()
    q = [mk.Mesh(v + np.array([0.0, 0.0, ki.LEVEL + 0.03]), f, uv, np.tile([0.0, 0.0, 1.0], (len(v), 1))) for v, f, uv, _ in m]
    return [nifkit.Part('ponds', mk.merge(q), cover + '_w.dds', kind='under')], unary_union([g for _, _, _, g in m])


# ------------------------------------------------------------------------------------------------------------ glass halls beside a path
_kit = []


def kit():
    """an empty building kit with the picture that all roofs share"""
    import copy
    import hz_ft_moon as S
    if not _kit:
        B = kg.Build(kg.Field(VALES, 1, n=16), z=kg.Z)
        S.cells(B)
        _kit.append(B)
    B = copy.copy(_kit[0])
    B.solid, B.cut = [], []
    return B


_beside = []


def next_door():
    """where the path of a plot beside this one may come (any shape, any of the engine's random forms): up to 7 units over the edge, 13 in the corners"""
    if not _beside:
        R = V.roads('path')
        P = []
        for arms in sorted({a for k, a, _ in V.versions() if k == 'path'}):
            ways = [k_road.STEP[i] for i in range(8) if arms >> i & 1]
            for k in range(len(R.files(R.piece[arms][0]))):
                v, f, uv = ki.reach(*V.geometry(R, arms, k)[0][1:4], ways)
                g = ki.tidy(ki.footprint(v, f))
                P += [translate(g, 180 * dx, 180 * dy) for dx, dy in k_road.STEP]
        _beside.append(unary_union(P).buffer(1.5, quad_segs=2).intersection(box(-100, -100, 100, 100)))
    return _beside[0]


def halls(foot, seed):
    """([Part], outline of halls and domes, outline of their shadows, outline of the panels): as many as there is room for beside the path. The longest hall
    that fits first, then a shorter one, domes in what is left, panels last"""
    import hz_ft_moon as S
    B = kit()
    rng = np.random.default_rng(seed)
    room = box(-88, -88, 88, 88)
    way = foot.buffer(3.5, quad_segs=2)
    taken, bodies = [way, next_door()], []
    n = 0
    for w, h, least, tries in ((25.0, 9.0, 40.0, 900), (25.0, 9.0, 34.0, 600), (18.0, 7.0, 26.0, 600)):
        if n == 2 and w > 20:
            continue
        busy = unary_union(taken)
        best = None
        for _ in range(tries):
            L, a = rng.uniform(least, 104.0), rng.uniform(0, np.pi)
            if best is not None and L * 1.12 < best[0]:
                continue
            x, y = rng.uniform(-74, 74, 2)
            t = np.linspace(-0.5, 0.5, 9)
            bend, bow = rng.uniform(-1, 1) * L, rng.random() < 0.55              # from rib to rib 23 degrees at most: short halls stay nearly straight
            side = bend * (min(0.17, L / 380.0) * np.cos(np.pi * t) if bow else min(0.10, L / 1400.0) * np.sin(2 * np.pi * t))
            P = np.stack([x + L * t * np.cos(a) - side * np.sin(a), y + L * t * np.sin(a) + side * np.cos(a)], 1)
            g = LineString(P).buffer(w / 2 + 0.8, quad_segs=4)
            if not room.contains(g) or g.intersects(busy):
                continue
            q = L * (0.94 + 0.18 * rng.random())
            if best is None or q > best[0]:
                best = (q, P, g)
        if best is None:
            continue
        S.vault(B, [tuple(p) for p in best[1]], w, h)
        taken.append(best[2].buffer(5.0, quad_segs=2))
        bodies.append(best[2])
        n += 1
    g = np.linspace(-80, 80, 41)
    X, Y = [q.ravel() for q in np.meshgrid(g, g)]
    pts = shapely.points(X, Y)
    for k in range(3):
        d = np.minimum(shapely.distance(pts, unary_union(taken)), 88 - np.maximum(np.abs(X), np.abs(Y)))
        i = int(np.argmax(np.minimum(d, 15.0) + 2.5 * rng.random(len(d))))
        r = [q for q in ((14.0, 11.0, 7.5), (11.0, 7.5), (7.5,))[k] if q <= d[i]]
        if r:
            S.dome(B, X[i], Y[i], r[0], 0.72 * r[0])
            bodies.append(Point(X[i], Y[i]).buffer(r[0], 6))
            taken.append(bodies[-1].buffer(5.0, quad_segs=2))
    roofs = mk.merge(B.solid) if B.solid else None
    sun = []
    for _ in range(260):
        if len(sun) == 2:
            break
        x, y, a = rng.uniform(-76, 76), rng.uniform(-78, 78), rng.uniform(-18, 18)
        c, z = np.cos(np.radians(a)), np.sin(np.radians(a))
        q = Polygon([(x + u * c - v * z, y + u * z + v * c) for u, v in ((-14, -6), (14.5, -6), (14.5, 10), (-14, 10))])
        if room.contains(q) and not q.intersects(unary_union(taken)):
            S.rows(B, x, y, a)
            sun.append(q)
            taken.append(q.buffer(4.0, quad_segs=1))
    if not B.solid:
        return [], Polygon(), Polygon(), Polygon()
    dark = Polygon()
    if roofs is not None:
        v = roofs.v - np.array([0.0, 0.0, kg.Z])
        dark = ki.tidy(unary_union([ki.cast(v, roofs.f), unary_union(bodies)]), 1.2)
    return ([nifkit.Part('buildings', mk.merge(B.solid), VALES + '_b.dds', kind='opaque')], unary_union(bodies) if bodies else Polygon(), dark,
            unary_union(sun) if sun else Polygon())


def path(cover, arms, look):
    R = V.roads('path')
    num = V.number(R, arms)
    n = len(R.files(R.piece[arms][0]))
    pick = (num + look) % n
    tex, alpha, mesh, items = ground(cover, PATHS[cover][(num + look) % 3])
    ways = [k_road.STEP[i] for i in range(8) if arms >> i & 1]
    every = unary_union([ki.footprint(*V.geometry(R, arms, k)[0][1:3]) for k in range(n)])
    _, v, f, uv, _ = V.geometry(R, arms, pick)[0]
    v, f, uv = ki.reach(v, f, uv, ways)
    foot = ki.tidy(ki.footprint(v, f))
    seed = 100 * num + look
    ponds, wet = pools(cover, foot, seed)
    roofs, body, dark, sun = halls(foot, seed) if cover == VALES else ([], Polygon(), Polygon(), Polygon())
    rng = np.random.default_rng(1000 + seed)
    open_ = unary_union([ki.mouth(s, rng) for s in ways if 0 in s])
    ring = [open_, open_.buffer(3.0, quad_segs=1)] if not open_.is_empty else []
    P = [ki.plate(ki.Arrangement(ring, **GRID), tex, alpha, z=ki.level, kind='under', north=kg.NORTH, least=0.012,
                  fade=ki.away(open_, 3.0) if ring else None)]
    zone = ki.tidy(unary_union([every, foot, body.buffer(6.0, quad_segs=1), sun]).buffer(4.0, quad_segs=1).intersection(PLOT), 1.8, 90.0)
    P.append(ki.plate(ki.Arrangement([zone, zone.buffer(5.0, quad_segs=1).simplify(1.8)], **GRID), tex[:-4] + '_e.dds', np.ones(alpha.shape), z=ki.level,
                      kind='under', north=kg.NORTH, least=0.5, fade=ki.near(zone, 5.0), name='earth'))
    P += ponds
    P += gloom([(foot, GLOOM[cover][0], 4.5, None)], V.ROAD_TEX['path']) + gloom([(dark, 0.55, 4.5, None), (sun, 0.25, 3.0, None)], V.ROAD_TEX['path'], INSIDE)
    P += V.standing(items, unary_union([foot.buffer(1.0), wet.buffer(-2.0)])) + roofs
    tris = [q for q in (Polygon(t) for t in v[f][:, :, :2]) if q.area > 1e-3]
    P.append(ki.ribbon(ki.Arrangement([foot] + tris, **GRID), v, f, uv, V.ROAD_TEX['path'], kind='opaque', base=ki.deck))
    return P


def build(cover, kind, arms, look):
    if kind == 'maglev':
        return maglev(cover, arms, look)
    return path(cover, arms, look)


# ------------------------------------------------------------------------------------------------------------ pictures
def paint(world):
    """the pictures without gaps (colours of the plain covers, painted everywhere; DXT1), ponds, the ground of the vales without halls"""
    import importlib
    M = importlib.import_module('hz_ft_' + world)
    d = src(world)

    def dds(name, img, fmt):
        tk.save(img, os.path.join(d, name), fmt)
        print(name, img.shape[1], fmt)
    for key, (base, _, fn, *_n) in M.FEATURES.items():
        for v, look in enumerate(PATHS[base]):
            n = base + look
            if base == VALES:
                parts, tex = M.floor(n, 3 + v)
                dds(n + '.dds', tex[n + '.dds'][0], 'dxt5')
                nifkit.write(os.path.join(d, n + '.nif'), parts)
            else:
                _, tex = fn(n, int(look[2:] or 0))
            img = tex[n + '.dds'][0]
            dds(n + '_e.dds', np.concatenate([img[..., :3], np.ones(img.shape[:2] + (1,), img.dtype)], -1), 'dxt1')
        if base in PONDS:
            one = M.lake if world == 'mars' else M.crater
            dds(base + '_w.dds', np.clip(np.concatenate([one(k, *(PONDS[base][k][:1] if world == 'moon' else PONDS[base][k][:2]), side=PONDS[base][k][2])
                                                         for k in range(2)], 1), 0, 1), 'dxt5')


# ------------------------------------------------------------------------------------------------------------ all files
def plain(world):
    """[(model name, its file)]: the plain looks, just as hz_ft_mars.py / hz_ft_moon.py wrote them"""
    return [(c + l, os.path.join(src(world), c + l + '.nif')) for c in WORLDS[world] for l in LOOKS + MORE.get(c, ())]


def names(world):
    """[[(model name, function that builds it)]] of the versions with a road, in groups that share their work"""
    o, last = [], None
    for kind, arms, look in V.versions():
        if (kind, arms) != last:
            o.append([])
            last = (kind, arms)
        o[-1] += [(V.file_name(c, kind, arms, look), lambda c=c, k=kind, a=arms, l=look: build(c, k, a, l)) for c in WORLDS[world]]
    return o


def textures(world):
    """[(file name, original bytes or None = from src(world))]: all pictures that the models name"""
    d = src(world)
    return [(f, None) for f in sorted(os.listdir(d)) if f.endswith('.dds')] + [t for t in V.textures() if t[0] in V.ROAD_TEX.values()]


def save(world, which=''):
    i, n = V.part(which)
    d = out(world)
    os.makedirs(d, exist_ok=True)
    todo = []
    for f, data in textures(world):
        if data is None:
            p = [os.path.join(src(world), f[:-4] + e) for e in ('.dds', '.png')]
            todo += [(os.path.basename(x), open(x, 'rb').read()) for x in p if os.path.exists(x)]
        else:
            todo.append((f, data))
    todo += [(name + '.nif', open(p, 'rb').read()) for name, p in plain(world)]
    for f, data in todo:                                                          # every part does this: they start at the same time, and models need the pictures
        p = os.path.join(d, f)
        if not (os.path.exists(p) and open(p, 'rb').read() == data):
            with open('%s.%d' % (p, i), 'wb') as h:
                h.write(data)
            os.replace('%s.%d' % (p, i), p)
    k = 0
    for g in names(world)[i::n]:
        for name, fn in g:
            nifkit.write(os.path.join(d, name + '.nif'), fn())
            k += 1
    print('%s, part %d of %d: %d models with a road' % (world, i + 1, n, k))


def glass(shapes):
    """outline of the halls, domes and panels of a finished model, seen from above"""
    t = np.concatenate([s['v'][s['f']][:, :, :2] for s in shapes if s['name'] == 'buildings'] or [np.zeros((0, 3, 2))])
    a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    return unary_union(shapely.polygons(t[np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) > 1e-3]))


def check(world, which=''):
    i, n = V.part(which)
    d = out(world)
    want = [name for name, _ in plain(world)] + [name for g in names(world) for name, _ in g]
    if i == 0:
        have = {f[:-4] for f in os.listdir(d) if f.endswith('.nif')}
        assert have == set(want), ('missing', sorted(set(want) - have)[:5], 'too much', sorted(have - set(want))[:5])
        t = {f for f, _ in textures(world)}
        have = {f for f in os.listdir(d) if f.endswith('.dds')}
        assert have == t, 'textures: %s' % sorted(have ^ t)
    size, tris, most, used = 0, 0, (0, ''), set()
    for name in want[i::n]:
        p = os.path.join(d, name + '.nif')
        r = nifkit.verify(p)
        lo, hi = r['bounds']
        assert lo[2] + ki.LIFT > -1.5 and max(abs(lo[0]), abs(lo[1]), hi[0], hi[1]) < 175, (name, lo, hi)
        L = nifkit.load(p)['shapes']
        used |= {s['props']['textures']['base'][0].lower() for s in L}
        if name.startswith(VALES):
            q = glass(L)
            assert q.area > 500 and q.intersection(next_door().buffer(-1.5)).area < 1.0, (name, 'a hall stands where the path of the plot beside may come')
        if '_p' in name[-5:] or '_m' in name[-5:]:                                # a version with a road: ground first, shadows cut at the edge, road last
            o = [s['name'] for s in L]
            assert o[0] == 'ground' and o[-1] in ('road', 'road_near') and 'gloom' in o, (name, o)
            for s in L:
                if s['name'] == 'gloom':
                    assert np.abs(s['v'][:, :2]).max() < 90.01 and s['c'] is not None and s['c'][:, 3].max() < 0.99, (name, np.abs(s['v']).max(0))
        size += os.path.getsize(p)
        tris += r['tris']
        most = max(most, (r['tris'], name))
    m = len(want[i::n])
    print('%s, part %d of %d: %d models good, %.1f MB, %d triangles each, most %d (%s), %d pictures used' % (
        (world, i + 1, n, m, size / 1e6, tris // m) + most + (len(used),)))
    if n == 1:
        assert used == {f.lower() for f, _ in textures(world)}, 'pictures that no model names: %s' % sorted({f.lower() for f, _ in textures(world)} - used)


if __name__ == '__main__':
    a = sys.argv[1:]
    t0 = time.time()
    if len(a) > 1 and a[0] in WORLDS and a[1] == 'paint':
        paint(a[0])
    elif len(a) > 1 and a[0] in WORLDS and a[1] in ('save', 'check'):
        dict(save=save, check=check)[a[1]](a[0], *a[2:3])
    else:
        print(__doc__)
    print('%.0f s' % (time.time() - t0))
