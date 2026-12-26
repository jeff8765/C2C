# -*- coding: ascii -*-
"""Batch VK ("wonder models wave 1" = the Act II probe): copy the verified models from art3d\\out\\r12\\hz_wm_<name>\\
to staging\\VK\\Assets\\art\\Terrain\\Horizons\\hz_wm_<name>\\ (nif + dds only), verify the COPY (nifkit.verify,
texkit.verify_dds), compare bytes, and write models_VK.tsv from each model's meta.json.

    python -I stage_VK.py          (from anywhere; writes stage_VK_out.txt beside itself)
"""
import json
import os
import shutil
import sys

WORK = os.path.dirname(os.path.abspath(__file__))
VK = os.path.dirname(WORK)
HZ = os.path.dirname(os.path.dirname(VK))
ART3D = os.path.join(HZ, 'art3d')
sys.path.insert(0, ART3D)
import nifkit  # noqa: E402
import texkit  # noqa: E402

NAMES = ['hz_wm_step_pyramid', 'hz_wm_stelae_of_aksum', 'hz_wm_pantheon',                          # probe (Djoser v2: 3x3)
         'hz_wm_colossus_of_djehutihotep', 'hz_wm_garden_of_thutmose', 'hz_wm_nabta_playa',          # wave 1: owned
         'hz_wm_tower_of_jericho', 'hz_wm_newgrange', 'hz_wm_valley_of_the_temples', 'hz_wm_tower_of_the_winds']
COLS = ['building_type', 'art_define', 'nif', 'lsystem', 'fscale', 'finterfacescale']


def check(p):
    try:
        if p.lower().endswith('.nif'):
            nifkit.verify(p)
        else:
            texkit.verify_dds(p)
        return 'verified'
    except AssertionError as e:
        return 'PROBLEM %s' % e


rep, rows, ok = [], [], True
for n in NAMES:
    src = os.path.join(ART3D, 'out', 'r12', n)
    meta = json.load(open(os.path.join(src, 'meta.json')))
    files = [n + '.nif', n + '.dds']
    dst = os.path.join(VK, 'Assets', 'art', 'Terrain', 'Horizons', n)
    os.makedirs(dst, exist_ok=True)
    for f in files:
        r = check(os.path.join(src, f))
        ok &= r == 'verified'
        rep.append('source %s/%s: %s' % (n, f, r))
    for f in files:                     # copy all first: the nif's verify looks for its texture beside it
        shutil.copyfile(os.path.join(src, f), os.path.join(dst, f))
    for f in files:
        p = os.path.join(dst, f)
        r = check(p)
        same = open(p, 'rb').read() == open(os.path.join(src, f), 'rb').read()
        ok &= r == 'verified' and same
        rep.append('staged %s: %s, identical bytes %s, %d bytes' % (os.path.relpath(p, VK), r, same, os.path.getsize(p)))
    extra = sorted(set(os.listdir(dst)) - set(files))
    if extra:
        rep.append('NOTE: other files in %s: %s' % (dst, extra))
    assert meta['nif'] == 'Art/Terrain/Horizons/%s/%s.nif' % (n, n), meta['nif']
    rows.append([meta['type'], meta['art_define'], meta['nif'], meta['LSystem'], '%.1f' % meta['fScale'], '%.2f' % meta['fInterfaceScale']])

with open(os.path.join(WORK, 'models_VK.tsv'), 'w', newline='\n') as f:
    f.write('\t'.join(COLS) + '\n')
    for r in rows:
        f.write('\t'.join(r) + '\n')
rep.append('models_VK.tsv: %d rows' % len(rows))
rep.append('ALL OK' if ok else 'PROBLEMS - do not install')
open(os.path.join(WORK, 'stage_VK_out.txt'), 'w').write('\n'.join(rep) + '\n')
print('\n'.join(rep))
sys.exit(0 if ok else 1)
