# -*- coding: utf-8 -*-
"""plot_layout - bring a newly generated plot layout file (CIV4PlotLSystem.xml) into the installed game (2026-12-23).

    python plot_layout.py check     is the game's file the recorded one (final/strata), and would the generator write the same today?
    python plot_layout.py update    generate it anew from the ORIGINAL file, put it into final/strata and into the game

For a change in content/r10/engine/gfx (ground_fields.tsv, layer_models.tsv, make_layer_lsystem.py) when nothing else of the pack changes.
integrate.py gather writes final/strata as well, but apply_core_patch_r10.py does not replace one generated file by another ("run revert
first", and revert would take out the option and the Python lines, too). Refuses while the game runs, and when the game's file is
neither the recorded one nor the original. Models (each one named must be in the game and in final/) and the KFM rule are checked BEFORE
anything changes. The original stays beside the game's file (.pre-horizons.bak) and is never written.
"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import apply_core_patch_r10 as AP  # noqa: E402
import strata_unit as SU  # noqa: E402

MOD = os.environ.get('HZ_MOD_ROOT') or SU.REAL_MOD
FINAL = os.environ.get('HZ_FINAL_ROOT') or os.path.join(SU.S, 'final')
STRATA = SU.strata_dir(os.path.join(FINAL, 'strata'))
LIVE = os.path.join(MOD, *SU.LSYS_REL.split('/'))


def generate(tmp):
    ok, lines = SU.generate_lsystem(MOD, tmp)
    if not ok:
        sys.exit('NOT generated: ' + '\n'.join(lines))
    print('\n'.join(lines))
    return SU.strata_data(tmp)


def problems(data):
    out = []
    for root in (os.path.join(MOD, 'Assets'), os.path.join(FINAL, 'Assets')):
        miss = [p for p in data['nifs'] if '/horizons/' in p and not os.path.isfile(os.path.join(root, *p.split('/')))]
        if miss:
            out.append('%d models of the layout file are not in %s: %s' % (len(miss), root, ', '.join(miss[:6])))
    ovr = os.path.join(FINAL, 'Assets', 'Modules', 'Horizons', SU.OVERRIDE_FILE)
    n, bad = SU.kfm_rule(data['file'], assets=os.path.join(MOD, 'Assets'), override_bytes=open(ovr, 'rb').read() if os.path.isfile(ovr) else None)
    print('KFM rule: %d entries checked, %d problems' % (n, len(bad)))
    return out + bad


def main(cmd):
    if cmd not in ('check', 'update'):
        print(__doc__)
        return 2
    old, live = SU.strata_data(STRATA), SU.sha256(LIVE)
    known = old is not None and SU.sha256(old['file']) == old['generated_sha256'] and live == old['generated_sha256']
    print('the game has %s (sha256 %s)' % ('the recorded file of final/strata' if known else 'ANOTHER file than final/strata', live[:12]))
    tmp = tempfile.mkdtemp(prefix='hz_layout_')
    try:
        new = generate(tmp)
        same = new['generated_sha256'] == live
        print('the generator writes %s today' % ('the same file' if same else 'another file (sha256 %s, %d bytes)' % (new['generated_sha256'][:12], new['generated_bytes'])))
        bad = problems(new)
        if bad:
            print('PROBLEMS:\n  ' + '\n  '.join(bad))
            return 1
        if cmd == 'check' or (same and known):
            return 0 if same and known else 1
        if not AP.guard(MOD):
            return 1
        if not known and live != new['source_sha256'] and not same:
            print('REFUSED: the game\'s file is neither the recorded one nor the original - look at it first')
            return 1
        shutil.copyfile(new['file'], LIVE + SU.TMP)
        shutil.rmtree(STRATA + '.new', ignore_errors=True)
        shutil.copytree(tmp, STRATA + '.new')
        if any(SU.sha256(p) != new['generated_sha256'] for p in (LIVE + SU.TMP, os.path.join(STRATA + '.new', *SU.LSYS_REL.split('/')))):
            os.remove(LIVE + SU.TMP)
            shutil.rmtree(STRATA + '.new', ignore_errors=True)
            print('COPY FAILED: nothing was changed')
            return 1
        if os.path.isdir(STRATA):
            shutil.rmtree(STRATA)
        os.rename(STRATA + '.new', STRATA)
        os.replace(LIVE + SU.TMP, LIVE)
        print('installed in the game and in final/strata: %s, %d bytes' % (SU.LSYS_REL, new['generated_bytes']))
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ''))
