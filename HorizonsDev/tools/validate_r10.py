# -*- coding: utf-8 -*-
"""Round 10 "Strata" validator (r10-tools, 2026-11-17): what the round-9 validator covered, taught round 10, plus
the round's own layer checks.

    python validate_r10.py HZ\\staging\\<B> [HZ\\staging\\<B2> ...]     (assemble.py passes every staged round-10 batch)
    python validate_r10.py --rules

Last line: "ERRORS: n  WARNINGS: m"; exit code 1 on any ERROR.

Part A - tools\\validate_r9.py (which runs hz_validate.py with everything rounds 7-9 taught it), imported read-only and
run in this process, judged against the installed game (hz_refs_r9_installed.json, rebuilt after the round-9
install), with the round-10 knowledge below (nothing under HZ\\tools is changed; validate_r9.py alone still reports
the round-10 tags as unknown):
  R10-T1  ImprovementInfo may carry bSecondaryLayer, LandUseMarks/LandUseMark, RefusedLandUseMarks/LandUseMark (rebuilt8
          reads them: content\\r10\\engine\\apply_patches8core1.py; schema: staging\\GX\\_work\\apply_core_patch_gx.py);
          bForceOverwrite on ImprovementInfo and BuildInfo (the module loader reads it for every info class,
          CvXMLLoadUtilitySet.cpp 1583-1584); IrrigatedYieldChange (CvImprovementInfo.cpp 699) and bNoFreshWater
          (CvImprovementInfo.cpp 715), each used once in the live XML (the base rule wants two uses)
  R10-T2  the 16 LANDUSE_* names of decision 14 are identifiers the DLL registers itself (no XML defines them)
  R10-F1  a file under a batch's _work folder is no game file (gather never takes _work): no "file name does not
          match any known kind" warning for it
  R10-F2  the texts the DLL asks for (batch GE: TXT_KEY_STRATA_*, TXT_KEY_LANDUSE_*, the option's two) are referenced
          by the DLL, not by XML: no "text key is not referenced" warning
Part B - tools\\validate_r10_layers.py (moved from content\\r10\\stage4\\r10-wr-xs\\validate_r10.py): C1 edge targets
complementary, C2 same-home pairs against plan section 2, C3 marks among the 16, C4 features a new build removes,
plus well-formedness, names and text keys - run as its own process on the same folders.
Part C - R10-K1 (decision 40, 2026-11-17, the F8 drawing crash): the plot-art file generated now from every staged
round-10 batch and the original live file; every ArtRef of its round-10 productions carries a KFM exactly when the
improvement's effective art define (core + modules + staged files + the art-define overrides of
content/r10/engine/gfx/artdefine_overrides.tsv, else tools/artdefine_overrides_r10.fallback.tsv) has one.
"""
import io, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
MARKS = ['CROPLAND', 'PASTURE', 'WOODLAND', 'PRESERVE', 'SOLAR', 'WIND', 'WIND_SEA', 'WATERWORKS', 'MINING',
         'INDUSTRY', 'SETTLEMENT', 'MILITARY', 'WATER_SURFACE', 'SEABED', 'AIRSPACE', 'SPACE_COLLECTOR']
LAYER_PATHS = ('bSecondaryLayer', 'LandUseMarks', 'LandUseMarks/LandUseMark', 'RefusedLandUseMarks',
               'RefusedLandUseMarks/LandUseMark')
RULES = [
    ('R10-T1', 'INFO', 'layer tags, bForceOverwrite, IrrigatedYieldChange, bNoFreshWater are read by the DLL (sources in the docstring)'),
    ('R10-T2', 'INFO', 'the 16 LANDUSE_* names are the DLL\'s own (decision 14)'),
    ('R10-F1', 'INFO', 'files under _work are not game files'),
    ('R10-F2', 'INFO', 'the DLL\'s texts (GE) are referenced by the DLL'),
    ('R10-L', 'ERROR/WARN', 'the layer checks C1-C4 of tools/validate_r10_layers.py'),
    ('R10-N1', 'ERROR', 'every <UniqueName> of the given batches has a name text and a _PEDIA text (installed or staged; tools/gen_xb.py)'),
    ('R10-K1', 'ERROR', 'decision 40: every ArtRef of the generated plot-art file has a KFM exactly when the art define of the improvement (after the overrides) has one'),
]
DLL_TEXT = re.compile(r'^TXT_KEY_(STRATA_|LANDUSE_|GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS)')
DROPPED = {'R10-F1': 0, 'R10-F2': 0}


def teach():
    """Import the round-9 validator and give it round 10's knowledge (in this process only)."""
    import validate_r9 as V9
    HV = V9.HV
    HV.ENGINE_OK.setdefault('ImprovementInfo', set()).update(set(LAYER_PATHS) | {
        'bForceOverwrite', 'IrrigatedYieldChange', 'IrrigatedYieldChange/iYield', 'bNoFreshWater'})
    HV.ENGINE_OK.setdefault('BuildInfo', set()).add('bForceOverwrite')
    HV.ENGINE_TYPES.update('LANDUSE_' + m for m in MARKS)
    base = HV.Report

    class Report10(base):
        def _keep(self, level, f, entry, msg):
            k = super(Report10, self)._keep(level, f, entry, msg)
            if k is None:
                return None
            lv, ms = k
            ff = (f or '').replace('\\', '/')
            if ms.startswith('file name does not match any known kind') and '/_work/' in '/' + ff:
                DROPPED['R10-F1'] += 1
                return None
            if ms.startswith('text key is not referenced') and DLL_TEXT.match(entry or ''):
                DROPPED['R10-F2'] += 1
                return None
            return lv, ms
    HV.Report = Report10
    return V9


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if '--rules' in argv:
        for r in RULES:
            print('%-7s %-10s %s' % r)
        return 0
    roots = [a for a in argv if not a.startswith('--')]
    if not roots:
        print(__doc__)
        return 2
    for r in roots:
        if not os.path.isdir(r):
            print('no such folder: %s' % r)
            return 2
    if len(set(os.path.isabs(r) for r in roots)) > 1:
        roots = [os.path.abspath(r) for r in roots]     # hz_validate cannot mix absolute and relative folders
    # ---- part A: the round-9 validator, taught round 10
    # (validate_r9.main wraps sys.stdout.buffer itself: the capture must have a byte buffer)
    class Keep(io.BytesIO):
        def close(self):            # a wrapper that is dropped closes its buffer: keep the bytes readable
            pass
    raw = Keep()
    cap = io.TextIOWrapper(raw, encoding='utf-8', errors='replace')
    old = sys.stdout
    sys.stdout = cap
    try:
        V9 = teach()
        V9.main(roots)
    finally:
        try:
            sys.stdout.flush()
        except ValueError:
            pass
        cap.flush()
        sys.stdout = old
    text = raw.getvalue().decode('utf-8', 'replace')
    m = re.search(r'ERRORS: (\d+)\s+WARNINGS: (\d+)\s*$', text.strip())
    ea, wa = (int(m.group(1)), int(m.group(2))) if m else (1, 0)
    print('== part A: tools/validate_r9.py with the round-10 rules R10-T1, R10-T2, R10-F1, R10-F2')
    for l in text.rstrip().splitlines():
        if not l.startswith('ERRORS:'):
            print(l)
    print('part A: ERRORS %d, WARNINGS %d (filtered by R10-F1: %d, R10-F2: %d)' % (ea, wa, DROPPED['R10-F1'], DROPPED['R10-F2']))
    # ---- part B: the layer checks
    print('\n== part B: tools/validate_r10_layers.py (C1-C4)')
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'validate_r10_layers.py')] + [os.path.abspath(x) for x in roots],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = (r.stdout or '') + (r.stderr or '')
    print(out.rstrip())
    m = re.search(r'ERRORS: (\d+), WARNINGS: (\d+)', out)
    eb, wb = (int(m.group(1)), int(m.group(2))) if m else (1, 0)
    print('part B: ERRORS %d, WARNINGS %d' % (eb, wb))
    # ---- part C: decision 40, the KFM rule (R10-K1)
    print('\n== part C: R10-K1 the KFM rule of decision 40 (the plot-art file generated now, the art-define overrides applied)')
    ec = part_c()
    ec += part_n(roots)
    print('ERRORS: %d  WARNINGS: %d' % (ea + eb + ec, wa + wb))
    return 1 if (ea + eb + ec) else 0


def part_n(roots):
    """R10-N1: great-person names of the given batches need their name text and their _PEDIA text. -> errors."""
    import glob
    import gen_xb as X
    keys = X.unique_keys([os.path.join(r, 'Modules', 'Horizons') for r in roots])
    tx = X.texts([os.path.join(X.MOD, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons')] +
                 sorted(glob.glob(os.path.join(X.STAGING, '*', 'XML', 'GameText', 'Modules', 'Horizons'))))
    bad = 0
    for k, f in keys.items():
        for need in (k, k + '_PEDIA'):
            if need not in tx:
                bad += 1
                print('  ERROR R10-N1 %s (%s): no text %s' % (k, f, need))
    print('\n== R10-N1: %d great-person names in the given batches, ERRORS %d' % (len(keys), bad))
    return bad


def part_c():
    """R10-K1: the plot-art file is generated into a temporary folder (tools/strata_unit.generate_lsystem, against the
    ORIGINAL live file of the game beside HorizonsDev and every staged round-10 batch), the art-define overrides are
    built (strata_unit.read_overrides / override_xml), and every ArtRef of the round-10 productions must carry a KFM
    exactly when the improvement's effective art define has one. -> number of errors."""
    import shutil, tempfile
    import strata_unit as SU
    tmp = tempfile.mkdtemp(prefix='hz_v10_')
    try:
        ok, lines = SU.generate_lsystem(os.path.dirname(SU.S), os.path.join(tmp, 'strata'))
        for l in lines:
            print(l)
        if not ok:
            print('  ERROR R10-K1 the plot-art file could not be generated')
            return 1
        rows, src, fb = SU.read_overrides()
        ovr = None
        if rows:
            try:
                ovr = SU.override_xml(SU.override_core_path(os.path.dirname(SU.S)), rows)
            except ValueError as e:
                print('  ERROR R10-K1 art-define override: %s' % e)
                return 1
            print('art-define overrides: %d from %s%s' % (len(rows), src, ' (HAND-WRITTEN FALLBACK)' if fb else ''))
        n, probs = SU.kfm_rule(SU.strata_data(os.path.join(tmp, 'strata'))['file'], override_bytes=ovr)
        for p in probs:
            print('  ERROR R10-K1 ' + p)
        print('part C: %d ArtRefs checked, ERRORS %d' % (n, len(probs)))
        return len(probs)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
