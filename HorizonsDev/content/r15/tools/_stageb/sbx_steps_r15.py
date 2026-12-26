"""Stage B rehearsal on the sandbox (r14-tools, round 15 Stage B preparation 2026-12-06). Every step runs the SANDBOX
copies of the tools (sbx\\game\\HorizonsDev = SH, the patched tools) with HZ_MOD_ROOT = sbx\\game (SG), cwd SH, exactly
as the runbook runs the live ones. Nothing outside sbx is written by these steps' own code (the tools derive every
path from their own place or HZ_MOD_ROOT; reads of the live game are read only).

    python -B sbx_steps_r15.py <step> [<step> ...]        steps: fp0 sync weave archive art status asm check prove py24
Log: _stageb\\sbx_steps.log (appended; every step with its exit code and seconds).
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SG = os.path.join(HERE, 'sbx', 'game')
SH = os.path.join(SG, 'HorizonsDev')
LOG = os.path.join(HERE, 'sbx_steps.log')
PY = sys.executable
UNIT = ['LV', 'LO', 'LT', 'LH', 'LW', 'LK', 'LS', 'LP']


def env(**kw):
    e = dict(os.environ, HZ_MOD_ROOT=SG, PYTHONDONTWRITEBYTECODE='1')
    for k in ('HZ_FINAL_ROOT', 'HZ_NO_R12', 'HZ_NO_R13', 'HZ_NO_R14', 'HZ_NO_R15', 'HZ_R12_ACTS', 'HZ_R13_ACTS',
              'HZ_WEAVE_PROFILE', 'HZ_ART_PROD', 'HZ_R15_DIR', 'HZ_R14_DIR', 'HZ_TEST_KILL_AT'):
        e.pop(k, None)
    e.update(kw)
    return e


def run(label, args, cwd=SH, e=None, tail=25):
    t = time.time()
    p = subprocess.run([PY, '-B'] + args, cwd=cwd, env=e or env(), capture_output=True, text=True, encoding='utf-8',
                       errors='replace')
    dt = time.time() - t
    out = (p.stdout + p.stderr).rstrip().splitlines()
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write('\n=== %s  %s: exit %d, %.1f s, %d lines\n' % (time.strftime('%H:%M:%S'), label, p.returncode, dt, len(out)))
        for l in out:
            f.write('  | ' + l + '\n')
    print('=== %s: exit %d, %.1f s' % (label, p.returncode, dt))
    for l in out[-tail:]:
        print('  | ' + l[:220])
    return p.returncode


T = lambda *p: os.path.join(SH, *p)     # noqa: E731
STEPS = {
    'fp0': lambda: run('B0 fingerprint before (tools/fingerprint.py take)',
                       [T('tools', 'fingerprint.py'), 'take', T('tools', 'fingerprint_before_install_r15.json')]),
    'sync': lambda: (run('B1 mirror check (sandbox copy of sync_staging_r15.py)', [T('content', 'r15', 'tools', 'sync_staging_r15.py'), 'check'])
                     , run('B1 mirror sync --stage-b', [T('content', 'r15', 'tools', 'sync_staging_r15.py'), 'sync', '--stage-b'])
                     , run('B1 mirror check again', [T('content', 'r15', 'tools', 'sync_staging_r15.py'), 'check'])),
    'weave': lambda: (run('B2 make_weave_r15.py --real', [T('content', 'r15', 'tools', '_stageb', 'make_weave_r15.py'), '--real'])
                      , run('B2 techweave build', [T('content', 'r15', 'weave', 'techweave.py'), 'build'], cwd=T('content', 'r15', 'weave'))
                      , run('B2 techweave layout', [T('content', 'r15', 'weave', 'techweave.py'), 'layout'], cwd=T('content', 'r15', 'weave'))
                      , run('B2 techweave check', [T('content', 'r15', 'weave', 'techweave.py'), 'check'], cwd=T('content', 'r15', 'weave'))),
    'archive': lambda: (run('B3 archive_r14_unit_r15.py', [T('tools', 'archive_r14_unit_r15.py')])
                        , run('B3 archive --check', [T('tools', 'archive_r14_unit_r15.py'), '--check'])),
    'art': lambda: (run('B4 promote --r15 --check', [T('art', 'build_art.py'), 'promote', '--r15', '--check'])
                    , run('B4 promote --r15', [T('art', 'build_art.py'), 'promote', '--r15'])
                    , run('B4 status --r15', [T('art', 'build_art.py'), 'status', '--r15'], tail=40)),
    'asm': lambda: run('B5 assemble', [T('tools', 'assemble.py'), '--no-pack-models', '--dll', 'rebuilt16', '--r13-acts=I,II'], tail=60),
    'check': lambda: run('B6 integrate check', [T('tools', 'integrate.py'), 'check', '--dll', 'rebuilt16'], tail=40),
}

if __name__ == '__main__':
    for s in sys.argv[1:]:
        STEPS[s]()
