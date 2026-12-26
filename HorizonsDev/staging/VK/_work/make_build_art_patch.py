# -*- coding: ascii -*-
"""Makes the unified diff of build_art_patch.md: reads art\\build_art.py (READ ONLY), applies the change to a copy in
memory, compiles the copy, writes build_art_patch.diff beside itself. The real build_art.py is never written.

    python -I make_build_art_patch.py
"""
import difflib
import os

WORK = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(WORK)))
SRC = os.path.join(HZ, 'art', 'build_art.py')

FUNC = '''def skyline_models():
    """Round 12 Act II: buildings drawn as a 3D model in their city. For every batch named by --skyline=VK,VL (or
    HZ_SKYLINE=VK,VL) read staging/<B>/_work/models_<B>.tsv (building_type, art_define, nif, lsystem, fscale,
    finterfacescale); a row is used only when its NIF and the DDS beside it are staged in that batch. Returns
    ({building type: row}, [problems]). No batch named: no model, the generated file is unchanged."""
    arg = [a.split('=', 1)[1] for a in sys.argv if a.startswith('--skyline=')]
    names = [x.strip() for x in (arg[-1] if arg else os.environ.get('HZ_SKYLINE', '')).split(',') if x.strip()]
    out, bad = {}, []
    for bt in names:
        p = os.path.join(S, 'staging', bt, '_work', 'models_%s.tsv' % bt)
        if not os.path.isfile(p):
            bad.append('skyline %s: no table %s' % (bt, p))
            continue
        for r in csv.DictReader(open(p, encoding='ascii', newline=''), delimiter='\\t'):
            t, nif = r['building_type'], r['nif']
            f = os.path.join(S, 'staging', bt, 'Assets', *nif.split('/'))
            ok = (r['art_define'] == 'ART_DEF_' + t and r['lsystem'] in ('LSYSTEM_2x2', 'LSYSTEM_3x3', 'LSYSTEM_4x4')
                  and float(r['fscale']) > 0 and nif.startswith('Art/') and nif.endswith('.nif')
                  and os.path.isfile(f) and os.path.isfile(f[:-4] + '.dds'))
            if not ok or t in out:
                bad.append('skyline %s: row %s refused (art define, lot, scale, path, staged nif + dds, duplicate)' % (bt, t))
            else:
                out[t] = r
    return out, bad


def cmd_pack(out_assets):
'''

OLD_XML = """    # ---- art define xml
    b = [ART_HEAD % 'building buttons', '\\t<BuildingArtInfos>\\n']
    for it in items:
        if it['kind'] == 'building':
            b.append('\\t\\t<BuildingArtInfo>\\n\\t\\t\\t<Type>ART_DEF_%s</Type>\\n\\t\\t\\t<LSystem/>\\n\\t\\t\\t<bAnimated>0</bAnimated>\\n\\t\\t\\t<fScale>0</fScale>\\n'
                     '\\t\\t\\t<fInterfaceScale>0</fInterfaceScale>\\n\\t\\t\\t<NIF/>\\n\\t\\t\\t<KFM/>\\n\\t\\t\\t<Button>%s</Button>\\n\\t\\t</BuildingArtInfo>\\n'
                     % (it['type'], btn_path.get(it['id'], 'Art/Interface/Buttons/Horizons/%s.dds' % (out_stem(it, 'icon') or it['id']))))
    b.append('\\t</BuildingArtInfos>\\n</Civ4ArtDefines>\\n')
"""

NEW_XML = """    # ---- art define xml
    models, sky_bad = skyline_models()          # round 12 Act II: wonder models (staging/<B>/_work/models_<B>.tsv)
    bad += sky_bad
    b = [ART_HEAD % 'building buttons', '\\t<BuildingArtInfos>\\n']
    for it in items:
        if it['kind'] == 'building':
            mo = models.pop(it['type'], None)
            art = (('<LSystem>%s</LSystem>' % mo['lsystem'], mo['fscale'], mo['finterfacescale'], '<NIF>%s</NIF>' % mo['nif'])
                   if mo else ('<LSystem/>', '0', '0', '<NIF/>'))
            b.append('\\t\\t<BuildingArtInfo>\\n\\t\\t\\t<Type>ART_DEF_%s</Type>\\n\\t\\t\\t%s\\n\\t\\t\\t<bAnimated>0</bAnimated>\\n\\t\\t\\t<fScale>%s</fScale>\\n'
                     '\\t\\t\\t<fInterfaceScale>%s</fInterfaceScale>\\n\\t\\t\\t%s\\n\\t\\t\\t<KFM/>\\n\\t\\t\\t<Button>%s</Button>\\n\\t\\t</BuildingArtInfo>\\n'
                     % ((it['type'],) + art + (btn_path.get(it['id'], 'Art/Interface/Buttons/Horizons/%s.dds' % (out_stem(it, 'icon') or it['id'])),)))
    for t in sorted(models):
        bad.append('skyline model for %s: no such building in the manifest' % t)
    b.append('\\t</BuildingArtInfos>\\n</Civ4ArtDefines>\\n')
"""

old = open(SRC, encoding='utf-8').read()
assert old.count('def cmd_pack(out_assets):\n') == 1
assert old.count(OLD_XML) == 1, 'the art define block has changed since 2026-12-01 - redo the patch'
new = old.replace('def cmd_pack(out_assets):\n', FUNC, 1).replace(OLD_XML, NEW_XML, 1)
compile(new, 'build_art.py (patched copy)', 'exec')
diff = difflib.unified_diff(old.splitlines(True), new.splitlines(True), 'a/art/build_art.py', 'b/art/build_art.py', n=3)
txt = ''.join(diff)
open(os.path.join(WORK, 'build_art_patch.diff'), 'w', encoding='ascii', newline='\n').write(txt)
print(txt)
print('added %d, removed %d lines; patched copy compiles' % (
    sum(1 for l in txt.splitlines() if l.startswith('+') and not l.startswith('+++')),
    sum(1 for l in txt.splitlines() if l.startswith('-') and not l.startswith('---'))))
