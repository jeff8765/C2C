# mkvariant_g1.py: diagnostic variant G1 of the generated plot-art file (F8): the generated out_v2 file with ONLY the
# hunks that bring the three new KFM-less models (hz_impr_wind_turbine, hz_impr_offshore_turbine,
# hz_impr_groundwater_well) taken back to V1's text (live windmill_mod / OilWell models WITH their KFM).  Everything
# else (renamed band productions, scales, era split) stays generated.  (r10-bench, 2026-11-17)
import difflib, os, sys
G = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gfx'))
gen = open(os.path.join(G, 'out_v2', 'Assets', 'XML', 'Buildings', 'CIV4PlotLSystem.xml'), 'rb').read().decode('utf-8').splitlines(True)
v1 = open(os.path.join(G, 'variants', 'V1_generic_live', 'CIV4PlotLSystem.xml'), 'rb').read().decode('utf-8').splitlines(True)
KEYS = ('hz_impr_wind_turbine', 'hz_impr_offshore_turbine', 'hz_impr_groundwater_well')
out = []
n = 0
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, gen, v1, autojunk=False).get_opcodes():
    if tag != 'equal' and any(k in ''.join(gen[i1:i2]) for k in KEYS):
        out.extend(v1[j1:j2])
        n += 1
        sys.stdout.write('hunk gen %d-%d -> V1 %d-%d\n' % (i1 + 1, i2, j1 + 1, j2))
    else:
        out.extend(gen[i1:i2])
dst = os.path.join(G, 'variants', 'G1_gen_kfm_models_v1')
if not os.path.isdir(dst):
    os.makedirs(dst)
open(os.path.join(dst, 'CIV4PlotLSystem.xml'), 'wb').write(''.join(out).encode('utf-8'))
print('%d hunks taken from V1; written %s (%d bytes)' % (n, os.path.join(dst, 'CIV4PlotLSystem.xml'), len(''.join(out).encode('utf-8'))))
