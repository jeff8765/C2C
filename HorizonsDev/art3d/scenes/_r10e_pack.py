# -*- coding: ascii -*-
"""Round 10, model group E (r10-art-e): verify the eight models and copy them for staging.

    python scenes\\_r10e_pack.py verify                 every out\\r10\\hz_impr_<key>\\: nifkit.verify (re-read, counts,
                                                       index ranges, degenerate triangles, unit normals, bounds,
                                                       textures beside the nif) + texkit.verify_dds on each texture
                                                       the nif names; triangle / texture table; ends ALL 8 OK
    python scenes\\_r10e_pack.py copy <batch staging>   e.g. HZ\\staging   -> per model only the .nif and its .dds into
                                                       <staging>\\<B>\\Assets\\art\\Terrain\\Horizons\\hz_impr_<key>\\
                                                       (B = GX for the dig sites, GS for E8, GL for the rest),
                                                       re-verifies the COPY and compares bytes; ends ALL 8 OK
No png, no button, no report is copied (the improvement buttons are painted elsewhere).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import nifkit  # noqa: E402
import texkit  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), 'out', 'r10')
MODELS = [  # id, key, batch, home
    ('E1', 'archaeological_site', 'GX', 'CN'), ('E2', 'fossil_dig_site', 'GX', 'CN'),
    ('E3', 'wayside_shrine', 'GL', 'CN'), ('E4', 'wayside_inn', 'GL', 'NW'), ('E5', 'pumpjack', 'GL', 'CE'),
    ('E6', 'seismic_survey', 'GL', 'CE'), ('E7', 'carbon_capture', 'GL', 'CE'), ('E8', 'airborne_wind', 'GS', 'NW')]


def files_of(nif):
    m = nifkit.load(nif)
    tex = sorted(set(s['props']['textures'].get('base', (None,))[0] for s in m['shapes']) - {None})
    return m, tex


def check(d, name):
    nif = os.path.join(d, name + '.nif')
    nifkit.verify(nif)
    m, tex = files_of(nif)
    info = []
    for t in tex:
        v = texkit.verify_dds(os.path.join(d, t))
        info.append('%s %dx%d %s' % (t, v['w'], v['h'], v['fmt']))
    tris = sum(len(s['f']) for s in m['shapes'])
    import numpy as np
    allv = np.vstack([s['v'] for s in m['shapes']])
    lo, hi = allv.min(0), allv.max(0)
    return tris, tex, lo, hi, info


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'verify'
    ok = 0
    for mid, key, batch, home in MODELS:
        name = 'hz_impr_' + key
        d = os.path.join(OUT, name)
        try:
            tris, tex, lo, hi, info = check(d, name)
            line = '%s %-32s %-2s %-4s tris %4d  tex %s  x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (
                mid, name, batch, home, tris, ','.join(info), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
            if mode == 'copy':
                dst = os.path.join(sys.argv[2], batch, 'Assets', 'art', 'Terrain', 'Horizons', name)
                os.makedirs(dst, exist_ok=True)
                for f in [name + '.nif'] + tex:
                    shutil.copyfile(os.path.join(d, f), os.path.join(dst, f))
                    assert open(os.path.join(d, f), 'rb').read() == open(os.path.join(dst, f), 'rb').read(), f
                check(dst, name)
                extra = sorted(set(os.listdir(dst)) - set([name + '.nif'] + tex))
                line += '  -> copied + re-verified %s%s' % (dst, ('  (other files there: %s)' % extra) if extra else '')
            print(line + '  OK')
            ok += 1
        except Exception as e:
            print('%s %s PROBLEM %s: %s' % (mid, name, type(e).__name__, e))
    print('ALL %d OK' % ok if ok == len(MODELS) else '%d of %d OK' % (ok, len(MODELS)))
    return 0 if ok == len(MODELS) else 1


if __name__ == '__main__':
    sys.exit(main())
