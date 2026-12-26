# -*- coding: utf-8 -*-
"""Round 8 batch WA: copy finished, verified re-skins into staging and verify the COPIES.

    python scenes/hz_r8_wa_stage.py <key> [<key> ...]      e.g.  puma leopard

For key k: out/hz_r8_wa_<k>/manifest.json (written by the scene through _r8_gfx_animals_common.build_reskin) lists
the models, our textures and the donor textures copied unchanged. Those files only (no png, no manifest) are copied to
staging/WA/Assets/art/Units/Horizons/Animals/<k>/ - the folder gen_wa.py's RESKIN table names - after the sources
passed check_reskin(); then every COPY is checked again (byte-identical to its source, each model a copy of the
donor that differs only in its texture names / embedded pixels, nifkit.verify as the donor, every texture it names
beside it, our textures with the donor's header, size and layout). Prints the RESKIN table entry.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

if __name__ == '__main__':
    for k in sys.argv[1:]:
        out = os.path.join(C.OUT, 'hz_r8_wa_' + k)
        dst, lines = C.stage(out)
        man = json.load(open(os.path.join(out, 'manifest.json'), encoding='utf-8'))
        print('staged %s -> %s' % (k, dst))
        for l in lines:
            print('  ' + l)
        print('  RESKIN entry: "ART_DEF_UNIT_HZ_%s": %s' % (k.upper(), json.dumps(C.art_paths(man))))
