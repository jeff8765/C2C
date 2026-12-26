# -*- coding: utf-8 -*-
"""tiles_test - fourth question about roads (the first three: stairs.py): does TILE ART bring roads out from under a ground cover?

The features of the original game that close up over many plots (forest, jungle, ice) are not one model per plot but one model per CORNER of
four plots: 15 models, one for every combination of the four plots NW NE SE SW that have the feature (<Connections> in the art defines).
    TILE_ART_TYPE_HALF_TILING   ice, asteroids, sea fungus
    TILE_ART_TYPE_TREES         forests, jungle, fungus: every model is a set of up to 63 "trees"; red of the vertex colour = number / 255, their places
                                stand in a text at the shape (OFFSETCOUNT / OFFSETn = x,y). The engine puts each at the height of its own spot (shader
                                ContourShader.fx) and can take single ones away

    python tiles_test.py put      LIVE folder only: the three covers of Venus become coloured test tiles (quarter NW red, NE green, SE blue, SW yellow;
                                  variety 1 and 2 carry one and two white bars)
        HZ_COOLING_CRUST      HALF_TILING, opaque; three steps from west to east in every quarter: 0.5 dark, 3 middle, 8 bright
        HZ_TEMPERATE_BASINS   HALF_TILING, material of the original ice and forests ('tree')
        HZ_CARBON_SNOWFIELDS  TREES, 8 flat blocks in every quarter, 4 high
    python tiles_test.py back     the real art define file comes back (from final/), the test models go
Always:   python tiles_test.py put && bash ../bench/art_look.sh RUN tiles; python tiles_test.py back

NEVER RUN: on 2026-12-24 another way was found that is certain to work and looks better, covers that carry their roads (scenes_v2/hz_ft_venus_roads.py). Kept for
whoever wants to know what the engine does with tile art.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
MOD = os.path.dirname(os.path.dirname(HERE))
XML = os.path.join('Assets', 'Modules', 'Horizons', 'Horizons_KS_CIV4ArtDefines_Feature.xml')
LIVE_XML, REAL_XML = os.path.join(MOD, XML), os.path.join(MOD, 'HorizonsDev', 'final', XML)
FOLDER = os.path.join(MOD, 'Assets', 'art', 'Terrain', 'Horizons', 'zz_tiles')
QUARTERS = [('NW', -90, 0, (225, 45, 40)), ('NE', 0, 0, (45, 185, 60)), ('SE', 0, -90, (60, 90, 235)), ('SW', -90, -90, (235, 210, 50))]
SHADES = (0.45, 0.72, 1.0)


def masks():
    return [[QUARTERS[i] for i in range(4) if m >> i & 1] for m in range(1, 16)]


class Plates(object):
    def __init__(self):
        self.V, self.F, self.U, self.C = [], [], [], []

    def box(self, x0, x1, y0, y1, z, u, red=0, skirt=-10.0, inset=0.0):
        """a plate at height z whose sides slope down to `skirt`"""
        n = len(self.V)
        i = inset
        self.V += [(x0 + i, y0 + i, z), (x1 - i, y0 + i, z), (x1 - i, y1 - i, z), (x0 + i, y1 - i, z),
                   (x0, y0, skirt), (x1, y0, skirt), (x1, y1, skirt), (x0, y1, skirt)]
        self.U += [u] * 8
        self.C += [(red / 255.0, 1.0, 1.0, 1.0)] * 8
        self.F += [(n, n + 1, n + 2), (n, n + 2, n + 3)]
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
            self.F += [(n + a, n + 4 + a, n + 4 + b), (n + a, n + 4 + b, n + b)]

    def mesh(self, colours):
        import meshkit as mk
        import numpy as np
        m = mk.Mesh(self.V, self.F, self.U, [(0, 0, 1)] * len(self.V))
        if colours:
            m.c = np.array(self.C, float)
        return m


def chip(q, s):
    return ((q * 3 + s + 0.5) / 16.0, 0.5)


def white():
    return (13.5 / 16.0, 0.5)


def piece(kind, mask, v):
    """kind 'half' or 'trees'"""
    P, off = Plates(), []
    for name, x, y, _ in mask:
        q = [r[0] for r in QUARTERS].index(name)
        if kind == 'half':
            for s, z in enumerate((0.5, 3.0, 8.0)):
                P.box(x + 30 * s, x + 30 * s + 30, y, y + 90, z, chip(q, s))
            for k in range(v):
                P.box(x + 38 + 8 * k, x + 42 + 8 * k, y + 30, y + 60, 9.0, white())
        else:
            for i in range(2):
                for j in range(4):
                    off.append((x + 45 * i + 22.5, y + 22.5 * j + 11.25))
                    n = len(off)
                    P.box(x + 45 * i, x + 45 * i + 45, y + 22.5 * j, y + 22.5 * j + 22.5, 4.0, chip(q, 1 + (i + j) % 2), n, -14.0, 2.0)
                    if (i, j) == (0, 1):
                        for k in range(v):
                            P.box(x + 14 + 8 * k, x + 18 + 8 * k, y + 27, y + 41, 5.0, white(), n)
    return P, off


def put():
    import numpy as np
    import install_v2
    import nifkit
    import texkit as tk
    if install_v2.running():
        sys.exit('Civ4BeyondSword.exe is running: nothing was changed')
    raw = open(REAL_XML, 'rb').read()
    if open(LIVE_XML, 'rb').read() != raw:
        sys.exit('the live art define file is not the recorded one: nothing was changed')
    os.makedirs(FOLDER, exist_ok=True)
    img = np.ones((64, 1024, 4), np.float32)
    for q, (_, _, _, c) in enumerate(QUARTERS):
        for s, k in enumerate(SHADES):
            img[:, (q * 3 + s) * 64:(q * 3 + s + 1) * 64, :3] = np.array(c, np.float32) / 255 * k
    tk.save(img, os.path.join(FOLDER, 'zz_tiles.dds'), 'dxt1', png=False)
    text = raw.decode('latin-1')
    nl = '\r\n' if '\r\n' in text else '\n'
    text = text.replace('\r\n', '\n')
    n = 0
    for t, kind, mat, art in (('HZ_COOLING_CRUST', 'half', 'opaque', 'TILE_ART_TYPE_HALF_TILING'),
                              ('HZ_TEMPERATE_BASINS', 'half', 'tree', 'TILE_ART_TYPE_HALF_TILING'),
                              ('HZ_CARBON_SNOWFIELDS', 'trees', 'tree', 'TILE_ART_TYPE_TREES')):
        vs = ''
        button = 'Art/Interface/Buttons/Horizons/%s.dds' % t.lower().replace('hz_', 'hz_feat_', 1)
        for v in range(3):
            ps = ''
            for k, mask in enumerate(masks()):
                P, off = piece(kind, mask, v)
                fn = 'zz_%s_v%d_%02d.nif' % (t.lower(), v, k + 1)
                prop = ''
                if kind == 'trees':
                    prop = 'OFFSETCOUNT = %d\r\n' % len(off) + ''.join('OFFSET%d = %g,%g\r\n' % (i + 1, x, y) for i, (x, y) in enumerate(off))
                nifkit.write(os.path.join(FOLDER, fn), [nifkit.Part('Trees' if kind == 'trees' else 'Ice', P.mesh(kind == 'trees'), 'zz_tiles.dds', kind=mat, prop=prop)])
                n += 1
                ps += ('\t\t\t\t\t<FeatureArtPiece>\n\t\t\t\t\t\t<ModelFile>Art/Terrain/Horizons/zz_tiles/%s</ModelFile>\n'
                       '\t\t\t\t\t\t<Connections>%s</Connections>\n\t\t\t\t\t</FeatureArtPiece>\n') % (fn, ' '.join(r[0] for r in mask))
            vs += ('\t\t\t<FeatureVariety>\n\t\t\t\t<FeatureArtPieces>\n%s\t\t\t\t</FeatureArtPieces>\n\t\t\t\t<FeatureDummyNodes />\n'
                   '\t\t\t\t<bGenerateRotations>0</bGenerateRotations>\n\t\t\t\t<VarietyButton>%s</VarietyButton>\n\t\t\t</FeatureVariety>\n') % (ps, button)
        a = text.index('<Type>ART_DEF_FEATURE_%s</Type>' % t)
        b = text.index('</FeatureArtInfo>', a)
        block = text[a:b]
        assert block.count('TILE_ART_TYPE_NONE') == 1
        block = block.replace('TILE_ART_TYPE_NONE', art)
        i, j = block.index('\t\t\t<FeatureVariety>'), block.rindex('</FeatureVariety>\n') + len('</FeatureVariety>\n')
        text = text[:a] + block[:i] + vs + block[j:] + text[b:]
    import xml.etree.ElementTree as ET
    ET.fromstring(text.encode('latin-1'))
    with open(LIVE_XML + '.tmp', 'wb') as f:
        f.write(text.replace('\n', nl).encode('latin-1'))
    os.replace(LIVE_XML + '.tmp', LIVE_XML)
    print('%d test tiles, live art define file changed. back: python tiles_test.py back' % n)


def back():
    shutil.copy2(REAL_XML, LIVE_XML + '.tmp')
    os.replace(LIVE_XML + '.tmp', LIVE_XML)
    assert open(LIVE_XML, 'rb').read() == open(REAL_XML, 'rb').read()
    n = 0
    if os.path.isdir(FOLDER):
        for f in os.listdir(FOLDER):
            assert f.startswith('zz_'), f
            os.remove(os.path.join(FOLDER, f))
            n += 1
        os.rmdir(FOLDER)
    print('the real art define file is back, %d test files gone' % n)


if __name__ == '__main__':
    if sys.argv[1:] in (['put'], ['back']):
        globals()[sys.argv[1]]()
    else:
        print(__doc__)
