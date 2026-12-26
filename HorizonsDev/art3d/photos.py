# -*- coding: utf-8 -*-
"""photos - photographic grain for sculpted landmarks, taken from the game's own terrain detail textures.

    python photos.py build        extract and prepare every source once -> photo/<name>.npz
    photos.sample('crag', P, N, size=60, seed=0)      triplanar: P (...,3) world units, N (...,3) normals
                                                      -> (lum (...), chroma (...,3)); lum about -1..1, mean 0

Each source is high-passed (its large light and dark patches would betray the tiling) and scaled to unit contrast, so a
scene decides the colour and takes only the grit from the photograph: col * (1 + 0.25 * lum).
"""
import io
import math
import os
import sys

import numpy as np
from numba import njit, prange

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'photo')
T = 'art/terrain/textures/'
SRC = {
    'rock': T + 'peakdetail.dds',                      # cracked blocks
    'crag': T + 'lunar/lunarhighlandsdetail.dds',      # fine broken rock face
    'relief': T + 'tundradetail.dds',                  # branching mountain relief
    'fold': T + 'lunar/lunarregolithdetail.dds',       # folded ground
    'basalt': T + 'lunar/lunarbasaltdetail.dds',
    'pebble': T + 'coastdetail.dds',
    'crackle': T + 'land/rockydetail.dds',             # dry cracked ground
    'cliff': 'art/terrain/features/peak/mountaincraggy01.dds',
    'bark': T + 'land/hilldetail.dds',
    'sand': T + 'land/desertdetail.dds',
    'dune': T + 'land/dunesdetail.dds',
    'earth': T + 'land/barrendetail.dds',
    'plain': T + 'land/plainsdetail.dds',
    'grass': T + 'land/grassdetail.dds',
    'lush': T + 'land/lushdetail.dds',
    'scrub': T + 'land/scrubdetail.dds',
    'moss': T + 'land/taigadetail.dds',
    'ice': T + 'land/icedetail.dds',
    'frost': T + 'land/permafrostdetail.dds',
    'salt': T + 'land/saltdetail.dds',
}


def build():
    import terrains
    from PIL import Image
    from scipy import ndimage as ndi
    os.makedirs(OUT, exist_ok=True)
    idx = {k.lower(): k for k in terrains._archives()}
    for name, path in SRC.items():
        p = path
        if p not in idx and terrains.fetch(p)[0] is None:
            tail = p.rsplit('/', 1)[-1]
            c = [k for k in idx if k.endswith('/' + tail)]
            if not c:
                print('%-8s MISSING %s' % (name, p))
                continue
            p = c[0]
        b, where = terrains.fetch(p)
        a = np.asarray(Image.open(io.BytesIO(b)).convert('RGB'), np.float32) / 255.0
        n = 512
        if a.shape[0] != n:
            a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((n, n), Image.LANCZOS), np.float32) / 255.0
        L = a @ np.array([0.3, 0.59, 0.11], np.float32)
        l = np.log(L + 0.06)
        l = l - ndi.gaussian_filter(l, 40, mode='wrap')
        l = l / max(l.std(), 1e-6)
        l = np.tanh(l / 2.6) * 1.3
        l -= l.mean()
        ch = a / np.maximum(L, 0.05)[..., None]
        ch = np.stack([ch[..., k] - ndi.gaussian_filter(ch[..., k], 60, mode='wrap') for k in range(3)], -1)
        np.savez_compressed(os.path.join(OUT, name + '.npz'), l=l.astype(np.float32), c=np.clip(ch, -1, 1).astype(np.float32))
        print('%-8s %s  %s' % (name, p, where))


_C = {}


def get(name):
    if name not in _C:
        p = os.path.join(OUT, name + '.npz')
        if not os.path.exists(p):
            build()
        z = np.load(p)
        _C[name] = (z['l'], z['c'])
    return _C[name]


@njit(cache=True, fastmath=True, parallel=True)
def _tri(l, P, W, sizes, cs, off, mix, out):
    n = l.shape[0]
    for i in prange(P.shape[0]):
        acc = 0.0
        for q in range(2):
            m = mix[i] if q == 0 else 1.0 - mix[i]
            for ax in range(3):
                w = W[i, ax] * m
                if w < 0.004:
                    continue
                a = P[i, 1 if ax == 0 else 0] / sizes[q]
                b = P[i, 2 if ax < 2 else 1] / sizes[q]
                if ax == 2:
                    a, b = a * cs[q, 0] - b * cs[q, 1], a * cs[q, 1] + b * cs[q, 0]
                x, y = (a + off[q, ax]) * n, (b + off[q, ax + 3]) * n
                x0, y0 = math.floor(x), math.floor(y)
                fx, fy = x - x0, y - y0
                j0, i0 = int(x0) % n, int(y0) % n
                j1, i1 = (j0 + 1) % n, (i0 + 1) % n
                acc += w * ((l[i0, j0] * (1 - fx) + l[i0, j1] * fx) * (1 - fy) + (l[i1, j0] * (1 - fx) + l[i1, j1] * fx) * fy)
        out[i] = acc


def sample(name, P, N, size=60.0, seed=0, chroma=False, sharp=4.0):
    """Triplanar lookup. size = world units covered by one tile. Two copies at different scale and angle are mixed by
    slow noise, which hides the repeat."""
    l, c = get(name)
    rng = np.random.default_rng(seed + 11)
    P, N = np.asarray(P, np.float64), np.asarray(N, np.float64)
    shp = P.shape[:-1]
    w = np.abs(N) ** sharp
    w = np.ascontiguousarray((w / np.maximum(w.sum(-1, keepdims=True), 1e-9)).reshape(-1, 3))
    p = np.ascontiguousarray(P.reshape(-1, 3))
    mix = 0.5 + 0.5 * np.sin(p[:, 0] / (size * 0.31) + 1.7 * np.sin(p[:, 1] / (size * 0.27)) + p[:, 2] / (size * 0.4))
    sizes = np.array([size, size * 0.63])
    cs = np.array([[math.cos(0.35), math.sin(0.35)], [math.cos(2.1), math.sin(2.1)]])
    off = rng.random((2, 6))
    out = np.empty(len(p))
    _tri(l, p, w, sizes, cs, off, mix, out)
    if not chroma:
        return out.reshape(shp)
    col = np.empty((len(p), 3))
    for t in range(3):
        o = np.empty(len(p))
        _tri(np.ascontiguousarray(c[..., t]), p, w, sizes, cs, off, mix, o)
        col[:, t] = o
    return out.reshape(shp), col.reshape(shp + (3,))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'build':
        build()
    else:
        print(__doc__)
