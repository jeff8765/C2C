# -*- coding: utf-8 -*-
"""k_road - the game's own road pieces, to be laid ON a ground cover.

The engine draws terrain, roads, and only then features and improvements: a closed ground cover hides every road under it, whatever its height or
flags (stairs.py). So the covers of Venus have versions for tiles with a road that CARRY a copy of the road piece the engine draws there. Which piece
that is follows from the neighbours that have a road (table CIV4RouteModelInfos.xml): one answer for each of the 256 patterns, 94 different ones.

    R = Roads('maglev')                 or 'path'
    R.table[mask]  -> arms              what the engine draws for a pattern of neighbours; bit i = i * 45 degrees clockwise from north
    R.sets                              the 94 different sets of arms, in the order in which the models are numbered
    R.parts(arms, z)                    nifkit Parts of the piece, its lowest point of the lanes left as in the original, all moved by z
    R.texture                           (file name, image) of the piece
"""
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'tools'))
import meshkit as mk          # noqa: E402
import nifkit                 # noqa: E402

DIRS = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']
STEP = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]
MOD = os.path.dirname(os.path.dirname(HERE))
TABLE = os.path.join(MOD, 'Assets', 'Modules', 'Pepper2000', 'P2K_CIV4RouteModelInfos.xml')
KINDS = {'maglev': 'ROUTE_PLANETARY_MAGLEV', 'path': 'ROUTE_LUNAR_PATH'}


def mask(text):
    return sum(1 << DIRS.index(w) for w in text.split() if w in DIRS)


def turn(m, r):
    """r quarter turns clockwise"""
    m <<= 2 * r
    return (m | m >> 8) & 255


def arms_text(m):
    return ' '.join(d for i, d in enumerate(DIRS) if m >> i & 1) or 'none'


class Roads(object):
    def __init__(self, kind):
        import fpk_extract
        import texkit as tk
        self.kind = kind
        s = open(TABLE, encoding='utf-8', errors='replace').read()
        self.table, self.piece = {}, {}                     # mask -> arms; arms -> (file, quarter turns)
        for b in re.findall(r'<RouteModelInfo>(.*?)</RouteModelInfo>', s, re.S):
            g = lambda t: re.search('<%s>(.*?)</%s>' % (t, t), b, re.S).group(1).strip()
            if g('RouteType') != KINDS[kind]:
                continue
            c, mc = g('Connections'), g('ModelConnections')
            m = mask(c)
            k = m if mc == '-' else mask(mc)
            for r in range(4):
                a, q = turn(m, r), turn(k, r)
                assert self.table.get(a, q) == q, (kind, arms_text(a))
                self.table[a] = q
                self.piece.setdefault(q, (g('ModelFile').lower(), r))
        assert len(self.table) == 256
        self.sets = sorted(self.piece)
        self.idx = fpk_extract.index()
        self.cache = {}
        self.texture = None
        self.tk = tk

    def _bytes(self, name):
        a, size, off = self.idx[name]
        with open(a, 'rb') as f:
            f.seek(off)
            return f.read(size)

    def files(self, name):
        """a piece may have several random versions: <name>-000.nif ..."""
        if name in self.idx:
            return [name]
        n = sorted(x for x in self.idx if re.match(re.escape(name[:-4]) + r'-\d+\.nif$', x))
        assert n, name
        return n

    def shapes(self, name):
        if name not in self.cache:
            import tempfile
            d = tempfile.mkdtemp()
            p = os.path.join(d, 'a.nif')
            with open(p, 'wb') as f:
                f.write(self._bytes(name))
            m = nifkit.load(p)
            os.remove(p)
            os.rmdir(d)
            self.cache[name] = [s for s in m['shapes'] if not s['hidden']]
            for s in self.cache[name]:
                t = os.path.basename(s['props']['textures']['base'][0].replace('\\', '/'))
                if self.texture is None:
                    import tempfile as tf
                    q = os.path.join(tf.mkdtemp(), 't.dds')
                    with open(q, 'wb') as f:
                        f.write(self._bytes(os.path.dirname(name) + '/' + t.lower()))
                    img = np.asarray(self.tk.load_dds(q), np.float32) / 255
                    os.remove(q)
                    os.rmdir(os.path.dirname(q))
                    self.texture = (t.lower(), img)
                assert t.lower() == self.texture[0], (name, t)
        return self.cache[name]

    def geometry(self, arms, pick=0):
        """[(name, v, f, uv, n)] of the piece with these arms, turned into place"""
        name, r = self.piece[arms]
        fs = self.files(name)
        out = []
        for s in self.shapes(fs[pick % len(fs)]):
            v = np.array(s['v'], float)
            n = np.tile([0.0, 0.0, 1.0], (len(v), 1)) if s['n'] is None else np.array(s['n'], float)      # the path has none
            for _ in range(r):
                v = np.stack([v[:, 1], -v[:, 0], v[:, 2]], 1)
                n = np.stack([n[:, 1], -n[:, 0], n[:, 2]], 1)
            out.append((s['name'], v, s['f'], s['uv'], n))
        return out

    def parts(self, arms, z=0.0, fn=None, pick=0, kind='opaque', **k):
        out = []
        for i, (_, v, f, uv, n) in enumerate(self.geometry(arms, pick)):
            v = v + np.array([0.0, 0.0, z])
            out.append(nifkit.Part('road%d' % i if i else 'road', mk.Mesh(v, f, uv, n), fn or self.texture[0], kind=kind, **k))
        return out


def arms_at(table, roads, x, y):
    """what is drawn on plot x, y when `roads` = set of plots with a road: its own arms and those of its neighbours that point to it"""
    m = sum(1 << i for i, (a, b) in enumerate(STEP) if (x + a, y + b) in roads)
    return table[m]


if __name__ == '__main__':
    for k in KINDS:
        R = Roads(k)
        g = R.geometry(R.sets[-1])
        print(k, len(R.sets), 'sets of arms', arms_text(R.sets[-1]), [(q[0], len(q[2])) for q in g], R.texture[0], R.texture[1].shape)
