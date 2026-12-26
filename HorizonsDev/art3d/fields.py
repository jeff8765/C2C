# -*- coding: utf-8 -*-
"""fields - improvements that are a picture of the whole tile, in two pieces, so that roads and rivers run ACROSS the picture.

    python fields.py make  [name ...]     <name>_top.nif + <name>_field.nif from <name>.nif, in out_v2 (install_v2.py does it by itself)
    python fields.py check [name ...]     are the two pieces those of the present model? (out_v2 and the game)

Why two pieces (tried in the game 2026-12-23, runs v2ord1, v2lay2, v2lay3, v2lay4; SCULPT_GUIDE.md, "Improvements that are a picture"): the
engine draws rivers and roads BEFORE improvements, so a ground picture that is part of the model hides them, whatever its height and flags
are. The plot layout file (Assets/XML/Buildings/CIV4PlotLSystem.xml) can hand the engine a ground piece of its own (bForceGround +
bZMode_Ground, as the crops of the original farm): that one is drawn before rivers and roads. It lies level, as houses and trees of
the model do, and without depth: neither uneven ground nor hills poke through it, and it hides nothing that is drawn later.
    <name>.nif          the whole model: Civilopedia, and the game when the layout file has no entry
    <name>_top.nif      houses, trees, animals: everything but the part 'ground'
    <name>_field.nif    the part 'ground' alone: HEIGHT above the ground, material KIND, a grid of CELLS x CELLS
Which improvements: content/r10/engine/gfx/ground_fields.tsv, the table from which make_layer_lsystem.py writes the entries. The layout file
names the pieces of every model in that table, and without them a tile is empty at best: so install_v2.py makes them anew at every install, also
from the first version of a model when it goes back (revert).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TABLE = os.path.join(os.path.dirname(HERE), 'content', 'r10', 'engine', 'gfx', 'ground_fields.tsv')
OUT2 = os.path.join(HERE, 'out_v2')
HEIGHT = 1.5
KIND = 'under'              # nifkit.KINDS: needs a depth property of its OWN; with an inherited one ('contour' of v2lay2) grass shows through in patches
CELLS = 12                  # quads along each side; only a piece with szBatchGroup is bent over the relief (then painted shadows leave their trees)


def names():
    """model folders of the table"""
    out = []
    for line in open(TABLE, encoding='ascii'):
        if line.strip() and not line.startswith(('#', 'type\t')):
            d = line.rstrip('\n').split('\t')[1]
            if d not in out:
                out.append(d)
    return out


def pieces(path, height=HEIGHT, kind=KIND, cells=CELLS):
    """(bytes of the model without its part 'ground', Part of the ground piece)"""
    import meshkit as mk
    import nifkit
    data = nifkit._read_data(path)
    root = data.roots[0]
    kids = [k for k in root.children if k is not None]
    g = [k for k in kids if nifkit._name(k) == 'ground']
    assert len(g) == 1 and len(kids) > 1, '%s: needs one part called ground, and others' % path
    p = [q for q in nifkit._parts_from(path)[1] if q.name == 'ground'][0]
    rest = [k for k in kids if k is not g[0]]
    root.num_children = len(rest)
    root.children.update_size()
    for i, k in enumerate(rest):
        root.children[i] = k
    A = np.c_[p.v[:, :2], np.ones(len(p.v))]
    fit = np.linalg.lstsq(A, p.uv, rcond=None)[0]
    assert np.abs(A @ fit - p.uv).max() < 1e-4, '%s: the picture does not lie straight on the ground' % path
    n = cells + 1
    x, y = [np.linspace(p.v[:, k].min(), p.v[:, k].max(), n) for k in (0, 1)]
    V = np.array([(a, b, height) for b in y for a in x])
    F = [t for r in range(n - 1) for c in range(n - 1) for i in [r * n + c] for t in ((i, i + 1, i + n + 1), (i, i + n + 1, i + n))]
    mesh = mk.Mesh(V, F, np.c_[V[:, :2], np.ones(len(V))] @ fit, [(0, 0, 1)] * len(V))
    return nifkit.to_bytes(data), nifkit.Part('ground', mesh, p.texture, kind=kind)


def make(folder, name):
    """Write the two pieces beside <folder>/<name>.nif and verify them. Returns the paths."""
    import nifkit
    top, part = pieces(os.path.join(folder, name + '.nif'))
    a, b = [os.path.join(folder, name + s) for s in ('_top.nif', '_field.nif')]
    with open(a + '.tmp', 'wb') as f:
        f.write(top)
    os.replace(a + '.tmp', a)
    nifkit.verify(a)
    nifkit.write(b, [part])
    return a, b


def problems(folder, name):
    """[] when both pieces are there and belong to the present <name>.nif"""
    import nifkit
    top, part = pieces(os.path.join(folder, name + '.nif'))
    out = []
    for s, want in (('_top.nif', top), ('_field.nif', nifkit.to_bytes(nifkit.build([part])))):
        p = os.path.join(folder, name + s)
        if not os.path.isfile(p):
            out.append('%s is missing' % (name + s))
        elif open(p, 'rb').read() != want:
            out.append('%s does not belong to the present %s.nif' % (name + s, name))
    return out


if __name__ == '__main__':
    cmd, todo = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:] or names()
    if cmd == 'make':
        for n in todo:
            make(os.path.join(OUT2, n), n)
            print('made', n)
    elif cmd == 'check':
        live = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'art', 'Terrain', 'Horizons')
        bad = [q for n in todo for r in (OUT2, live) for q in problems(os.path.join(r, n), n)]
        print('\n'.join(bad) or '%d models: both pieces there and up to date, in out_v2 and in the game' % len(todo))
        sys.exit(1 if bad else 0)
    else:
        print(__doc__)
