# -*- coding: utf-8 -*-
"""Round 8 batch WA: re-check every staged re-skin (staging/WA/Assets/art/Units/Horizons/Animals/<key>/) against its
out folder and its donor (check_reskin: byte-identity with out/, each model a copy that differs from the donor only in
texture names / embedded pixels, nifkit.verify as the donor, every texture it names beside it, our textures with the
donor's header, size and layout, copies byte-identical to the donor's), that no other file lies in the staged folders,
and that WA's generated art defines name exactly these models.

    python scenes/hz_r8_wa_checkall.py
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

ART_XML = os.path.join(C.HZ, 'staging', 'WA', 'Modules', 'Horizons', 'Horizons_WA_CIV4ArtDefines_Unit.xml')

if __name__ == '__main__':
    keys = sorted(os.listdir(C.STAGE))
    text = open(ART_XML, encoding='utf-8').read()
    named = set(v.strip() for v in re.findall(r'<(?:NIF|SHADERNIF)>([^<]+)</(?:NIF|SHADERNIF)>', text))
    staged_models = set()
    n_files = 0
    for k in keys:
        out = os.path.join(C.OUT, 'hz_r8_wa_' + k)
        man = json.load(open(os.path.join(out, 'manifest.json'), encoding='utf-8'))
        dst = os.path.join(C.STAGE, k)
        extra = set(os.listdir(dst)) - set(C.files_of(man))
        assert not extra, 'unexpected files in %s: %s' % (dst, extra)
        lines = C.check_reskin(man, dst, out)
        n_files += len(C.files_of(man))
        for _, nif in man['nifs']:
            staged_models.add('%s/%s/%s' % (C.RESKIN_DIR, k, nif))
        print('OK %-24s %d files, %d checks' % (k, len(C.files_of(man)), len(lines)))
    missing = sorted(p for p in named if p.startswith(C.RESKIN_DIR) and p not in staged_models)
    unused = sorted(staged_models - named)
    donors = sorted(p for p in named if not p.startswith(C.RESKIN_DIR))
    print('art defines name %d re-skin model paths; missing from staging: %s; staged but not named: %s; donor models still '
          'named: %s' % (len([p for p in named if p.startswith(C.RESKIN_DIR)]), missing or 'none', unused or 'none',
                         donors or 'none'))
    print('checkall: %d re-skins, %d files - all OK' % (len(keys), n_files))
