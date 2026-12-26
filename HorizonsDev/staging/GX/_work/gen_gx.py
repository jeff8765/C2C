# -*- coding: ascii -*-
"""Batch GX (round 10 "Strata") generator: the layer tags, land-use marks and family edges of the LIVE improvements.

    python -I gen_gx.py

Source: HZ\\content\\r10\\LAYERS_R10.tsv version 2 (made by content\\r10\\stage4\\r10-wr-xs\\make_layers_v2.py from
version 1 + plan section 8 + decision 24). Rows whose column `entry` is GS are written by batch GS (Solar Panels,
Colony Solar Array, Solar Fuel Array) and skipped here. The live game is READ (Assets\\XML + Assets\\Modules in
module load order, through R10\\engine\\core2\\make_layer_merge.py's readers); nothing outside staging\\GX is written.

Writes (under HorizonsDev\\staging\\GX):
  Modules\\Horizons\\zDepend_Horizons_GX_CIV4ImprovementInfos.xml        sparse merge entries: Type, the live
        PropertyManipulators restated verbatim (an improvement merge drops them: memory c2c-merge-entry-losses), then
        bSecondaryLayer / LandUseMarks / RefusedLandUseMarks. INERT under rebuilt7g (it reads none of the three tags).
  Modules\\Horizons\\zDepend_Horizons_GX_Edges_CIV4ImprovementInfos.xml  the Types that GAIN an edge (Sea Mill ->
        Offshore Wind Farm of batch GW, Tide Mill -> Tidal Harness, Tidal Harness pillage -> Tide Mill): the same
        entry + iUpgradeTime / ImprovementPillage / ImprovementUpgrade. Needs rebuilt8 AND batch GW.
  Modules\\Horizons\\zDepend_Horizons_GX_CIV4UnitInfos.xml               BUILD_LISTENING_NODE (live, Pepper2000, no
        builder today) for the three space workers (decision 24 item 9). Needs rebuilt8 (under rebuilt7g the node is a
        primary and its build would replace a habitat).
  _work\\apply_core_patch_gx.py (hand-written, not generated)            the schema lines; integrate.py runs it.
  _work\\schema\\C2C_CIV4TerrainSchema.xml                               the live schema + the GX blocks
        (apply_core_patch_gx.py write), for a manual test install.
  _work\\gx_report.txt                                                   families, edges, checks
"""
import io, os, re, subprocess, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GX = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(GX))
R10 = os.path.join(HZ, 'content', 'r10')
sys.path.insert(0, os.path.join(R10, 'engine', 'core2'))
import make_layer_merge as M  # noqa: E402

TABLE = os.path.join(R10, 'LAYERS_R10.tsv')
CONTENT = os.path.join(R10, 'CONTENT_R10.tsv')
OUT = os.path.join(GX, 'Modules', 'Horizons')
SPACE_WORKERS = ['UNIT_SOLARSAIL_WORKER', 'UNIT_MAGSAIL_WORKER', 'UNIT_NANOWORKER']   # the BUILD_HZ_HABITAT_OUTPOST set
NODE_BUILD = 'BUILD_LISTENING_NODE'
I3 = '\t\t\t'


def content_layers():
    """Type -> layer (C / P) of the NEW Types of CONTENT_R10.tsv (edges may point at them)."""
    out = {}
    rows = io.open(CONTENT, encoding='utf-8').read().splitlines()
    head = rows[0].split('\t')
    for line in rows[1:]:
        c = dict(zip(head, line.split('\t')))
        if c.get('status', '').startswith('NEW'):
            out[c['type']] = c['layer']
    return out


def entry_xml(typ, ch, row, report, with_edges):
    eff = {}
    for (i, lab, b, raw) in ch:
        for t in M.PRIMARY_ONLY + ['ImprovementUpgrade', 'ImprovementPillage', 'iUpgradeTime']:
            v = M.tag(b, t)
            if v is not None:
                eff[t] = v
    last_i, last_lab, last_b, last_raw = ch[-1]
    pm = re.search(r'<PropertyManipulators>.*?</PropertyManipulators>', last_b, flags=re.S)
    pm_raw = last_raw[pm.start():pm.end()] if pm else None
    secondary = row['layer'] == 'C'
    bad = [t for t in M.PRIMARY_ONLY if eff.get(t) == '1']
    if secondary and bad:
        report.append('PRIMARY ONLY %s has %s: bSecondaryLayer left out (the DLL would clear it)' % (typ, ', '.join(bad)))
        secondary = False
    carries, refuses = row['carries'].split(), row['refuses'].split()
    for m in carries + refuses:
        if m not in M.MARKS:
            raise SystemExit('BAD MARK %s on %s (not one of the 16 DLL marks)' % (m, typ))
    lines = ['\t\t<!-- %s (%s; live entries: %s)%s -->' % (typ, 'complementary' if secondary else 'primary with marks',
             ', '.join(lab for (i, lab, b, raw) in ch), '; PropertyManipulators restated from ' + last_lab if pm_raw else ''),
             '\t\t<ImprovementInfo>', I3 + '<Type>%s</Type>' % typ]
    if with_edges:   # schema order: iUpgradeTime ... ImprovementPillage, ImprovementUpgrade ... PropertyManipulators
        if row['upgrade_time']:
            lines.append(I3 + '<iUpgradeTime>%d</iUpgradeTime>' % int(row['upgrade_time']))
        if row['pillage_to']:
            if eff.get('ImprovementPillage', 'NONE') not in ('NONE', 'IMPROVEMENT_' + row['pillage_to']):
                report.append('EDGE %s already pillages to %s; GX sets %s' % (typ, eff['ImprovementPillage'], row['pillage_to']))
            lines.append(I3 + '<ImprovementPillage>IMPROVEMENT_%s</ImprovementPillage>' % row['pillage_to'])
        if row['upgrade_to']:
            if eff.get('ImprovementUpgrade', 'NONE') not in ('NONE', 'IMPROVEMENT_' + row['upgrade_to']):
                report.append('EDGE %s already upgrades to %s; GX sets %s' % (typ, eff['ImprovementUpgrade'], row['upgrade_to']))
            lines.append(I3 + '<ImprovementUpgrade>IMPROVEMENT_%s</ImprovementUpgrade>' % row['upgrade_to'])
    if pm_raw:
        lines.append(I3 + pm_raw.strip())
    if secondary:
        lines.append(I3 + '<bSecondaryLayer>1</bSecondaryLayer>')
    for tagname, marks in (('LandUseMarks', carries), ('RefusedLandUseMarks', refuses)):
        if marks:
            lines.append(I3 + '<%s>' % tagname)
            lines += [I3 + '\t<LandUseMark>LANDUSE_%s</LandUseMark>' % m for m in marks]
            lines.append(I3 + '</%s>' % tagname)
    lines.append('\t\t</ImprovementInfo>')
    edges = [e for e in [eff.get('ImprovementUpgrade'), eff.get('ImprovementPillage')] if e and e != 'NONE']
    if with_edges:
        edges += ['IMPROVEMENT_' + x for x in (row['upgrade_to'], row['pillage_to']) if x]
    return lines, secondary, edges


HEAD = ('<?xml version="1.0"?>\n'
        '<!-- Horizons module, batch GX (round 10 "Strata", DLL rebuilt8): %s\n'
        '     Written by HorizonsDev\\staging\\GX\\_work\\gen_gx.py from content\\r10\\LAYERS_R10.tsv (version 2). Sparse MERGE\n'
        '     entries of live improvements: Type, the live PropertyManipulators restated verbatim where the improvement has\n'
        '     them (an improvement merge drops them otherwise), %sthen bSecondaryLayer / LandUseMarks / RefusedLandUseMarks\n'
        '     at the END (schema lines: _work\\apply_core_patch_gx.py). Every other tag comes back from the live entry. -->\n'
        '<Civ4ImprovementInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">\n\t<ImprovementInfos>\n')
TAIL = '\t</ImprovementInfos>\n</Civ4ImprovementInfos>\n'


def write(rel, text):
    p = os.path.join(GX, rel)
    if not os.path.isdir(os.path.dirname(p)):
        os.makedirs(os.path.dirname(p))
    old = io.open(p, encoding='utf-8').read() if os.path.isfile(p) else None
    if old != text:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(text)
    print('%s %s' % ('wrote' if old != text else 'unchanged', rel))


# The dig-site models of r10-art-e (E1, E2). The two LIVE Types keep their live art defines (ForestPreserve.nif); the
# new models reach the game only through the plot-art file, whose table content\r10\engine\gfx\layer_models.tsv names
# Art/Terrain/Horizons/<name>/<name>.nif - so GX ships the files at that path (decision 27; R10_TOOLS.md section 3).
# Copied as gen_gs.py stage_models() does (round 9's _r9_pack.py copy form): the NIF + the textures it names, only when
# the bytes differ, and the COPIES verified (byte comparison, nifkit.verify, texkit.verify_dds). One model each, no pieces.
A3D = os.path.join(HZ, 'art3d')
MODEL_SRC = os.path.join(A3D, 'out', 'r10')
MODEL_DEST = os.path.join(GX, 'Assets', 'art', 'Terrain', 'Horizons')
MODELS = [('E1', 'ARCHEOLOGICAL_SITE', 'hz_impr_archaeological_site'),
          ('E2', 'FOSSIL_DIG_SITE', 'hz_impr_fossil_dig_site'),
          # r10-art-a hand-back section 0.2 (decision 37): the Wind Turbine's complementary place (and the atomic-era
          # Windmill rows) and the Groundwater Well; their primary art defines stay live
          ('A0.2', 'MODERN_WINDMILL', 'hz_impr_wind_turbine'),
          ('A0.2', 'GROUNDWATER_WELL', 'hz_impr_groundwater_well')]
LAYER_MODELS = os.path.join(R10, 'engine', 'gfx', 'layer_models.tsv')


def stage_models(report):
    import filecmp
    import shutil
    sys.path.insert(0, A3D)
    import nifkit  # noqa: E402  (HZ\art3d: PyFFI vendored)
    import texkit  # noqa: E402
    table = io.open(LAYER_MODELS, encoding='utf-8').read() if os.path.isfile(LAYER_MODELS) else ''
    for mid, typ, name in MODELS:
        path = 'Art/Terrain/Horizons/%s/%s.nif' % (name, name)
        if path not in table:
            report.append('MODEL %s %s: layer_models.tsv does not name %s - check the table' % (mid, typ, path))
        nif = os.path.join(MODEL_SRC, name, name + '.nif')
        if not os.path.isfile(nif):
            raise SystemExit('MODEL %s %s: %s missing (the plot-art table names it; gather would refuse)' % (mid, typ, nif))
        tex = sorted(set(s['props']['textures']['base'][0] for s in nifkit.load(nif)['shapes']))
        files = [nif] + [os.path.join(MODEL_SRC, name, t) for t in tex]
        dest = os.path.join(MODEL_DEST, name)
        if not os.path.isdir(dest):
            os.makedirs(dest)
        copied = 0
        for f in files:
            d = os.path.join(dest, os.path.basename(f))
            if not (os.path.isfile(d) and filecmp.cmp(f, d, shallow=False)):
                shutil.copyfile(f, d)
                copied += 1
            assert filecmp.cmp(f, d, shallow=False), 'copy differs: ' + d
        d_nif = os.path.join(dest, name + '.nif')
        tris = nifkit.verify(d_nif)['tris']
        texinfo = []
        for t in tex:
            v = texkit.verify_dds(os.path.join(dest, t))
            texinfo.append('%s %dx%d' % (t, v.get('w', 0), v.get('h', 0)))
        extra = sorted(set(os.listdir(dest)) - set(os.path.basename(f) for f in files))
        report.append('MODEL %s %s -> %s: %d files staged (%d copied now), copies verified: %d tris, texture %s%s'
                      % (mid, typ, path, len(files), copied, tris, ', '.join(texinfo),
                         '; EXTRA files: ' + ', '.join(extra) if extra else ''))


def main():
    rows = M.read_table(TABLE, None)
    files = M.improvement_files()
    horizons_index = max([i for i, (p, lab) in enumerate(files) if os.sep + 'Horizons' + os.sep in p] or [len(files)])
    chain = {}
    for i, (p, lab) in enumerate(files):
        if os.path.isfile(p):
            for typ, b, raw in M.entries(p):
                chain.setdefault(typ, []).append((i, lab, b, raw))
    newc = content_layers()
    report, main_x, edge_x = [], [], []
    comp, edges_of = set(), {}
    n_main = n_edge = 0
    for r in rows:
        typ = 'IMPROVEMENT_' + r['type']
        if r['layer'] == 'C':
            comp.add(typ)
        if r.get('entry', 'GX') != 'GX':
            report.append('SKIP %s: entry written by batch %s' % (typ, r['entry']))
            if r['layer'] == 'C':
                edges_of[typ] = ['IMPROVEMENT_' + x for x in (r.get('upgrade_to'), r.get('pillage_to')) if x]
            continue
        if typ not in chain:
            raise SystemExit('NOT FOUND %s in the live game' % typ)
        ch = chain[typ]
        later = [lab for (i, lab, b, raw) in ch if i > horizons_index]
        if later:
            report.append('LOAD ORDER %s is also defined / merged after Horizons by %s: check before installing' % (typ, ', '.join(later)))
        with_edges = bool(r.get('upgrade_to') or r.get('pillage_to'))
        lines, secondary, edges = entry_xml(typ, ch, r, report, with_edges)
        if not secondary and not r['carries'] and not r['refuses']:
            continue
        if secondary:
            edges_of[typ] = edges
        if with_edges:
            edge_x += lines
            n_edge += 1
        else:
            main_x += lines
            n_main += 1
    # targets of the edges: live complementary, or a NEW Type of the content table
    for t, es in sorted(edges_of.items()):
        for e in es:
            if e in comp or newc.get(e) == 'C':
                continue
            if e in newc:
                report.append('ERROR CROSS-LAYER EDGE %s -> %s (a NEW primary Type)' % (t, e))
            elif e in chain:
                report.append('CROSS-LAYER EDGE %s -> %s (a primary type): the DLL logs it and does not follow it' % (t, e))
            else:
                report.append('ERROR EDGE TARGET %s of %s is neither live nor in CONTENT_R10.tsv' % (e, t))
    # families (union-find over the edges between complementary Types, new Types included)
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for t, es in edges_of.items():
        find(t)
        for e in es:
            if e in comp or newc.get(e) == 'C':
                a, b = find(t), find(e)
                if a != b:
                    parent[max(a, b)] = min(a, b)
    fam = {}
    for t in list(parent):
        fam.setdefault(find(t), []).append(t)
    intended = dict(('IMPROVEMENT_' + r['type'], r['family']) for r in rows if r['layer'] == 'C')
    for root, members in sorted(fam.items()):
        names = sorted(set(intended.get(m, '(new: %s)' % m[12:]) for m in members))
        report.append('FAMILY %s: %s (table: %s)' % (root, ', '.join(sorted(members)), ', '.join(names)))
    by_int = {}
    for m, f in intended.items():
        by_int.setdefault(f, set()).add(find(m))
    for f, roots in sorted(by_int.items()):
        if len(roots) > 1:
            report.append('FAMILY SPLIT table family "%s" is %d derived families: %s' % (f, len(roots), ', '.join(sorted(roots))))

    write(os.path.join('Modules', 'Horizons', 'zDepend_Horizons_GX_CIV4ImprovementInfos.xml'),
          HEAD % ('layer tags and land-use marks of %d live improvements. INERT under rebuilt7g (it reads none of the\n'
                  '     three tags).' % n_main, '') + '\n'.join(main_x) + '\n' + TAIL)
    write(os.path.join('Modules', 'Horizons', 'zDepend_Horizons_GX_Edges_CIV4ImprovementInfos.xml'),
          HEAD % ('the %d live improvements that gain a family edge (plan section 8). NEEDS rebuilt8 AND batch GW\n'
                  '     (IMPROVEMENT_HZ_OFFSHORE_WIND_FARM).' % n_edge,
                  'the added iUpgradeTime / ImprovementPillage /\n     ImprovementUpgrade (schema order), ')
          + '\n'.join(edge_x) + '\n' + TAIL)
    U = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch GX (round 10 "Strata", decision 24 item 9): the live BUILD_LISTENING_NODE (Pepper2000,',
         '     P2K_CIV4BuildInfos.xml 1540) had no builder. Given to the three space workers that carry BUILD_HZ_HABITAT_OUTPOST.',
         '     Each entry re-declares the unit with nothing but Builds (CvUnitInfo::copyNonDefaults unites the lists, as',
         '     batches OT, WI, BR do); FormationType restated on purpose (memory c2c-merge-entry-losses). Needs rebuilt8: under',
         '     rebuilt7g the node is a primary and the build would replace a habitat. -->',
         '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u in SPACE_WORKERS:
        U += ['\t\t<UnitInfo>', I3 + '<Type>%s</Type>' % u, I3 + '<Builds>', I3 + '\t<BuildType>%s</BuildType>' % NODE_BUILD,
              I3 + '</Builds>', I3 + '<FormationType>FORMATION_TYPE_DEFAULT</FormationType>', '\t\t</UnitInfo>']
    U += ['\t</UnitInfos>', '</Civ4UnitInfos>']
    write(os.path.join('Modules', 'Horizons', 'zDepend_Horizons_GX_CIV4UnitInfos.xml'), '\n'.join(U) + '\n')
    # the patched schema for a manual test install
    sch = os.path.join(HERE, 'schema')
    if not os.path.isdir(sch):
        os.makedirs(sch)
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'apply_core_patch_gx.py'), 'write',
                        os.path.join(sch, 'C2C_CIV4TerrainSchema.xml')], capture_output=True, text=True)
    report.append('SCHEMA ' + ' | '.join(l for l in (r.stdout + r.stderr).splitlines() if l.strip()))
    stage_models(report)
    write(os.path.join('_work', 'gx_report.txt'), '\n'.join(report) + '\n')
    print('GX: %d tag entries, %d edge entries, 3 unit entries; report %d lines (%d ERROR)'
          % (n_main, n_edge, len(report), sum(1 for l in report if 'ERROR' in l)))


if __name__ == '__main__':
    main()
