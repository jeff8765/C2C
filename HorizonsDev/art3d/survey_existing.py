# -*- coding: utf-8 -*-
"""Measure the mod's existing natural-wonder models (the numbers in NIF_NOTES.md).

    python art3d/survey_existing.py [scratch dir]

Extracts art/terrain/natural_wonders from the FPK archives (tools/fpk_extract.py) into the scratch dir, reads every
ART_DEF_FEATURE_* of Assets/XML/Art/CIV4ArtDefines_Feature.xml that points into Natural_Wonders, and prints one markdown
table row per model: NIF version, blocks, shapes, triangles, size in model units, size in world units after fScale,
alpha / stencil / zbuffer use, textures with format and size.
"""
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nifkit  # noqa: E402

DEV = os.path.dirname(HERE)
MOD = os.path.dirname(DEV)


def main(out):
    os.makedirs(out, exist_ok=True)
    subprocess.run([sys.executable, os.path.join(DEV, 'tools', 'fpk_extract.py'), out, 'art/terrain/natural_wonders'],
                   check=True, capture_output=True)
    xml = open(os.path.join(MOD, 'Assets', 'XML', 'Art', 'CIV4ArtDefines_Feature.xml'), encoding='utf-8', errors='replace').read()
    rows = []
    for m in re.finditer(r'<FeatureArtInfo>(.*?)</FeatureArtInfo>', xml, re.S):
        e = m.group(1)
        mf = re.search(r'<ModelFile>([^<]*Natural_Wonders[^<]*)</ModelFile>', e, re.I)
        if not mf:
            continue
        typ = re.search(r'<Type>([^<]+)</Type>', e).group(1)
        sc = float(re.search(r'<fScale>([^<]+)</fScale>', e).group(1))
        anim = re.search(r'<bAnimated>([^<]+)</bAnimated>', e).group(1)
        key = mf.group(1).lower().replace('/', '__')
        path = os.path.join(out, key)
        if not os.path.exists(path):
            rows.append('| %s | %s | (file not found) |' % (typ, mf.group(1)))
            continue
        raw = open(path, 'rb').read(64)
        ver = raw.split(b'\n')[0].decode('latin1').split('Version ')[-1]
        try:
            md = nifkit.load(path)
        except Exception as ex:
            rows.append('| %s | %s | %s | %s | PyFFI cannot read it (%s) |' % (typ.replace('ART_DEF_FEATURE_', ''), os.path.basename(path).split('__')[-1], ver, sc, type(ex).__name__))
            continue
        sh = md['shapes']
        v = np.vstack([s['v'] for s in sh])
        lo, hi = v.min(0), v.max(0)
        tris = sum(len(s['f']) for s in sh)
        kinds = set()
        for s in sh:
            p = s['props']
            if p['alpha_flags'] is not None:
                kinds.add('alpha 0x%04X/%d' % (p['alpha_flags'], p['alpha_threshold']))
            if p['draw_mode'] == 3:
                kinds.add('2-sided')
            if p['zflags'] != 0xF:
                kinds.add('z 0x%X' % p['zflags'])
        tex = []
        for t in sorted({s['props']['textures'].get('base', ('?',))[0] for s in sh}):
            tp = nifkit.find_texture(path, t)
            if tp:
                i = nifkit.dds_info(tp)
                tex.append('%s %dx%d %s%s' % (os.path.basename(tp).split('__')[-1], i['w'], i['h'], i['fmt'], ' mips' if i['mips'] > 1 else ''))
            else:
                tex.append('%s (missing)' % t.replace('\\', '/').split('/')[-1])
        rows.append('| %s | %s | %s | %g | %s | %d | %d | %.0f x %.0f x %.0f | %.0f x %.0f, z %.0f..%.0f | %s | %s |' % (
            typ.replace('ART_DEF_FEATURE_', ''), os.path.basename(path).split('__')[-1], ver, sc, anim, len(sh), tris,
            hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], (hi[0] - lo[0]) * sc, (hi[1] - lo[1]) * sc, lo[2] * sc, hi[2] * sc,
            ', '.join(sorted(kinds)) or '-', '; '.join(tex)))
    print('| art define | model | NIF | fScale | anim | shapes | tris | model units (x y z) | world units after fScale (x y, z range) | alpha / sides / z | textures |')
    print('|---|---|---|---|---|---|---|---|---|---|---|')
    print('\n'.join(rows))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), 'art3d_survey'))
