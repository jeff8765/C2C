# -*- coding: utf-8 -*-
"""Sandbox proof of round 16's patches of the shared tools (r16-census, Stage B preparation 2026-12-07). Copies the
LIVE tools' Python files (HZ/tools/*.py, HZ/art/build_art.py) into content/r16/tools/_stageb/sbx/HZ, then runs there:
patch_all_r16 check -> apply (+ compile) -> the functional probes below -> a second apply refused -> revert -> every file
byte-equal to its copy, no .bak_r16 left, the new tools gone. Nothing under HZ/tools, HZ/art or the game is written.

    python -B sbx_tools_r16.py       -> last line "TOOLS: PASS" or "TOOLS: FAIL (...)"

Functional probes on the PATCHED sandbox tools (registries read from the real content/rNN by HZ_RNN_DIR):
  * core_units.is_tech_file: DY's zDepend_Horizons_DY_CIV4TechInfos.xml is NOT a tech-unit file, TX's and the core
    file still are;
  * hz_r16 (by path, as the shared tools load it): UNIT = SW SU ST MF DY SF, SP never staged; lacking() of a part;
    override_problems() on a good and a bad sparse file;
  * integrate imports with round 16 registered after round 15 (BATCHES, R16_UNIT, PACK_FILES, TOOL_PATCHES,
    r16_wanted / r16_installed, the remove refusal text).
"""
import glob
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
SBX = os.path.join(HERE, 'sbx', 'HZ')
PATCH_ALL = os.path.join(HERE, 'patches', 'patch_all_r16.py')
FILES = ['tools/core_units.py', 'tools/integrate.py', 'tools/assemble.py', 'tools/test_stage.py', 'art/build_art.py']

PROBE = r'''
import os, sys, importlib.util
sys.path.insert(0, os.path.join(SBX, 'tools'))
import core_units as CU
assert CU.is_tech_file('zDepend_Horizons_DY_CIV4TechInfos.xml') is False, 'DY override counted as a tech-unit file'
assert CU.is_tech_file('Horizons_TX_CIV4TechInfos.xml') is True
assert CU.is_tech_file('CIV4TechInfos.xml') is True
print('probe core_units: DY override no tech-unit file; TX and core still are')
sp = importlib.util.spec_from_file_location('hz_r16_tools', os.path.join(SBX, 'tools', 'hz_r16.py'))
m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
assert m.UNIT == ['SW', 'SU', 'ST', 'MF', 'DY', 'SF'], m.UNIT
assert 'SP' in m.RESERVED and not m.staged('SP')
assert m.lacking(['SW', 'ST']) and not m.lacking(m.UNIT)
good = os.path.join(SBX, 'good.xml'); bad = os.path.join(SBX, 'bad.xml')
open(good, 'w').write('<Civ4TechInfos><TechInfos><TechInfo><Type>TECH_KARDASHEV_ASCENSION</Type><iCost>650000</iCost></TechInfo></TechInfos></Civ4TechInfos>')
open(bad, 'w').write('<Civ4TechInfos><TechInfos><TechInfo><Type>TECH_HZ_X</Type><iCost>1</iCost><iGridX>3</iGridX></TechInfo></TechInfos></Civ4TechInfos>')
assert m.override_problems(good) == [], m.override_problems(good)
assert len(m.override_problems(bad)) == 2, m.override_problems(bad)
print('probe hz_r16: unit %s, SP never staged, lacking / override_problems as expected' % ' '.join(m.UNIT))
import integrate as I
assert I.R16_BATCHES == [c for c in m.CODES], I.R16_BATCHES
assert I.BATCHES[-len(I.R16_BATCHES):] == I.R16_BATCHES and I.BATCHES.index('SW') > I.BATCHES.index('LP')
assert I.R16_UNIT == m.UNIT
assert I.PACK_FILES.get('Python/Contrib/HzSunward.py') == 'SW' and I.PACK_FILES.get('Python/Contrib/HzSunwardScreen.py') == 'SU'
assert I.TOOL_PATCHES.get('SW') == ('apply_core_patch_sw.py',) and I.PATCH_PAYLOAD.get('SW') == ('blocks_SW.md',)
assert callable(I.r16_wanted) and callable(I.r16_installed) and callable(I.no_r16)
src = open(os.path.join(SBX, 'tools', 'integrate.py'), encoding='utf-8').read()
assert "remove REFUSED: round 16 is installed" in src and "b not in R16_BATCHES" in src
print('probe integrate: round 16 registered after round 15 (%d codes), pack files, SW core patch, wanted / installed' % len(I.R16_BATCHES))
'''


def run(args, env=None):
    r = subprocess.run([sys.executable, '-B'] + args, capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def main():
    if os.path.isdir(SBX):
        shutil.rmtree(SBX)
    os.makedirs(os.path.join(SBX, 'tools'))
    os.makedirs(os.path.join(SBX, 'art'))
    for p in glob.glob(os.path.join(HZ, 'tools', '*.py')):
        shutil.copy2(p, os.path.join(SBX, 'tools'))
    shutil.copy2(os.path.join(HZ, 'art', 'build_art.py'), os.path.join(SBX, 'art'))
    orig = dict((rel, open(os.path.join(SBX, *rel.split('/')), 'rb').read()) for rel in FILES)
    fails = []
    for mode in ('check', 'apply'):
        rc, out = run([PATCH_ALL, mode, '--root', SBX])
        print(out.rstrip())
        if rc:
            fails.append(mode)
    if not fails:
        env = dict(os.environ)
        for n in range(11, 17):
            env['HZ_R%d_DIR' % n] = os.path.join(HZ, 'content', 'r%d' % n)
        env['PYTHONDONTWRITEBYTECODE'] = '1'
        code = 'SBX = %r\n' % SBX + PROBE
        r = subprocess.run([sys.executable, '-B', '-c', code], capture_output=True, text=True, env=env,
                           cwd=os.path.join(SBX, 'tools'))
        print((r.stdout + r.stderr).rstrip()[-3000:])
        if r.returncode:
            fails.append('probes')
        rc, out = run([PATCH_ALL, 'apply', '--root', SBX])
        if rc == 0:
            fails.append('second apply was not refused')
        print('second apply refused: %s' % (rc != 0))
    rc, out = run([PATCH_ALL, 'revert', '--root', SBX])
    print(out.rstrip()[-1500:])
    same = all(open(os.path.join(SBX, *rel.split('/')), 'rb').read() == orig[rel] for rel in FILES)
    left = glob.glob(os.path.join(SBX, '*', '*.bak_r16')) + [p for p in (os.path.join(SBX, 'tools', 'hz_r16.py'),
                                                                        os.path.join(SBX, 'tools', 'apply_core_patch_sw.py'))
                                                            if os.path.exists(p)]
    print('after revert: byte-equal %s; left behind %s' % (same, [os.path.basename(p) for p in left] or 'nothing'))
    if not same or left:
        fails.append('revert')
    shutil.rmtree(os.path.join(HERE, 'sbx'))
    print('TOOLS: %s' % ('PASS' if not fails else 'FAIL (%s)' % '; '.join(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
