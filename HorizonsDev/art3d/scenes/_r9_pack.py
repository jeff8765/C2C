# -*- coding: utf-8 -*-
"""Round 9 (batch BR): verify the 14 open-space resource models and copy them for packing.

    python scenes\_r9_pack.py verify
        nifkit.verify every out\hz_bn_<key>\hz_bn_<key>.nif (raises on any fault) + texkit.verify_dds every texture
        the nif names; prints one line per model and a final "ALL 14 OK".
    python scenes\_r9_pack.py copy <dest>
        <dest> is the folder that stands for Assets\art\Terrain\Horizons (e.g.
        HorizonsDev\staging\BR\Assets\art\Terrain\Horizons). Copies per model ONLY the .nif and the .dds files it
        references (no png, no button, no report) into <dest>\hz_bn_<key>\, then verifies the COPY (nifkit.verify,
        texkit.verify_dds, byte comparison with the source). BR's art defines expect
        Art/Terrain/Horizons/hz_bn_<key>/hz_bn_<key>.nif with fScale 1.0.
"""
import filecmp
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _r9_space_common as c  # noqa: E402
import nifkit  # noqa: E402
import texkit  # noqa: E402


def files_of(d, name):
    nif = os.path.join(d, name + '.nif')
    m = nifkit.load(nif)
    tex = sorted({s['props']['textures']['base'][0] for s in m['shapes']})
    return nif, [os.path.join(d, t) for t in tex]


def check(d, name):
    nif, texs = files_of(d, name)
    rep = nifkit.verify(nif)
    out = []
    for t in texs:
        v = texkit.verify_dds(t)
        out.append('%s %dx%d %d mips' % (os.path.basename(t), v['w'], v['h'], v['mips']) if 'w' in v else os.path.basename(t))
    return '%s: nif ok (%d bytes, %d blocks, %d tris); textures ok: %s' % (name, os.path.getsize(nif), rep['blocks'], rep['tris'], ', '.join(out))


def main():
    a = sys.argv[1:]
    mode = a[0] if a else 'verify'
    n = 0
    for key in c.RES:
        name = 'hz_bn_' + key
        src = os.path.join(c.OUT, name)
        if mode == 'copy':
            dest = os.path.join(a[1], name)
            os.makedirs(dest, exist_ok=True)
            nif, texs = files_of(src, name)
            for f in [nif] + texs:
                shutil.copyfile(f, os.path.join(dest, os.path.basename(f)))
                assert filecmp.cmp(f, os.path.join(dest, os.path.basename(f)), shallow=False), 'copy differs: ' + f
            print('COPY ' + check(dest, name))
        else:
            print(check(src, name))
        n += 1
    print('ALL %d OK' % n)


if __name__ == '__main__':
    main()
