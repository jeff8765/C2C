# k1_offline.py: the K1 check of strata_gfx_tests.py (decision 40) run outside the game on the INSTALLED files (run it
# while the stage is installed): the art defines the game loads (core file, then every module file in folder order, a
# later definition replaces an earlier one) must give each type of gfx\artdefine_overrides.tsv NO KFM and the
# override's model.  Same parsing as the scenario.  (r10-bench, 2026-11-17, F9b-1: the picture run's copy skipped K1
# because it looked for the TSV beside the copy.)
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
gfx = os.path.normpath(os.path.join(HERE, '..', 'gfx'))
mod = os.path.normpath(os.path.join(gfx, '..', '..', '..', '..', '..'))
lines = open(os.path.join(gfx, 'artdefine_overrides.tsv'), encoding='utf-8').readlines()
files = [os.path.join(mod, 'Assets', 'XML', 'Art', 'CIV4ArtDefines_Improvement.xml')]
for root, dirs, names in os.walk(os.path.join(mod, 'Assets', 'Modules')):
    dirs.sort()
    names.sort()
    for n in names:
        if n.endswith('ArtDefines_Improvement.xml'):
            files.append(os.path.join(root, n))
defs = {}
for fp in files:
    raw = open(fp, encoding='latin-1').read()
    raw = re.sub(r'(?s)<!--.*?-->', '', raw)
    for m in re.finditer(r'(?s)<ImprovementArtInfo>(.*?)</ImprovementArtInfo>', raw):
        body = m.group(1)
        ty = re.search(r'<Type>\s*([^<\s]+)\s*</Type>', body)
        if not ty:
            continue
        nif = re.search(r'<NIF>([^<]*)</NIF>', body)
        kfm = re.search(r'<KFM>([^<]*)</KFM>', body)
        defs[ty.group(1)] = ((nif and nif.group(1).strip()) or '', (kfm and kfm.group(1).strip()) or '', fp)
ok = bad = 0
for line in lines:
    p = line.rstrip('\r\n').split('\t')
    if line.startswith('#') or len(p) < 3 or p[0] == 'art_define_type':
        continue
    tag, types, nif = p[0], p[1], p[2]
    d = defs.get(tag)
    good = d is not None and d[1] == '' and d[0].replace('\\', '/').lower() == nif.replace('\\', '/').lower()
    ok += good
    bad += not good
    print('%s K1 %s: %s' % ('OK  ' if good else 'FAIL', tag, d and ('NIF %s, KFM %r from %s' % (d[0], d[1], os.path.relpath(d[2], mod))) or 'not defined'))
print('K1 offline: ok %d fail %d (%d art-define files read)' % (ok, bad, len(files)))
