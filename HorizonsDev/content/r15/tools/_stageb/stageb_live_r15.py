"""Round 15 Stage B proper on the LIVE HorizonsDev (r14-tools, 2026-12-06, decision 18 of DECISIONS_R15): the runbook
of STAGE_B_PREP.md section 5, steps S0-S7 (no S8: the test stage and the install belong to the bench and a later
decision). <dll> = rebuilt18. Every command: a process check first (stop if Civ4BeyondSword.exe runs - the player
may start the game), then the command from HZ with python -B; the first failing command stops the run.
    python -B stageb_live_r15.py <step> [<step> ...]     steps: s0 s1 s2 s3 s4 s5 s6 s7
Log: _stageb\\live_stageb.log (appended; every command with its exit code, seconds and full output)."""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LOG = os.path.join(HERE, 'live_stageb.log')
PY = sys.executable
DLL = 'rebuilt18'


def H(*p):
    return os.path.join(HZ, *p)


def env():
    e = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    for k in ('HZ_MOD_ROOT', 'HZ_FINAL_ROOT', 'HZ_NO_R12', 'HZ_NO_R13', 'HZ_NO_R14', 'HZ_NO_R15', 'HZ_R12_ACTS',
              'HZ_R13_ACTS', 'HZ_WEAVE_PROFILE', 'HZ_ART_PROD', 'HZ_R15_DIR', 'HZ_R14_DIR', 'HZ_TEST_KILL_AT',
              'HZ_R15_WEAVE_CHECK_OUT', 'PYTHONPATH'):
        e.pop(k, None)
    return e


def running():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'], capture_output=True,
                         text=True).stdout
    return 'civ4beyondsword.exe' in out.lower()


def run(label, args, cwd=HZ, extra=None, tail=12, ok=None):
    """ok: a function (exit code, output text) -> True for a command whose success is not exit 0 alone."""
    if running():
        print('STOP before %s: Civ4BeyondSword.exe is running' % label)
        sys.exit(3)
    e = env()
    e.update(extra or {})
    t = time.time()
    p = subprocess.run([PY, '-B'] + args, cwd=cwd, env=e, capture_output=True, text=True, encoding='utf-8',
                       errors='replace')
    dt = time.time() - t
    out = (p.stdout + p.stderr).rstrip().splitlines()
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write('\n=== %s  %s: exit %d, %.1f s, %d lines\n    %s\n' % (time.strftime('%H:%M:%S'), label, p.returncode, dt,
                                                                    len(out), ' '.join(args)))
        for l in out:
            f.write('  | ' + l + '\n')
    print('=== %s %s: exit %d, %.1f s' % (time.strftime('%H:%M:%S'), label, p.returncode, dt))
    for l in out[-tail:]:
        print('  | ' + l[:200])
    sys.stdout.flush()
    good = ok(p.returncode, '\n'.join(out)) if ok else p.returncode == 0
    if not good:
        print('STOP: %s failed (exit %d) - see %s' % (label, p.returncode, LOG))
        sys.exit(1)


W = H('content', 'r15', 'weave')
STEPS = {
    's0': lambda: (run('S0 integrate check (before)', [H('tools', 'integrate.py'), 'check', '--dll', DLL], tail=6),
                   run('S0 fingerprint take', [H('tools', 'fingerprint.py'), 'take', H('tools', 'fingerprint_before_install_r15.json')])),
    's1': lambda: (run('S1 patch_all check', [os.path.join(HERE, 'patches', 'patch_all_r15.py'), 'check'], cwd=os.path.join(HERE, 'patches')),
                   run('S1 patch_all apply --stage-b', [os.path.join(HERE, 'patches', 'patch_all_r15.py'), 'apply', '--stage-b'],
                       cwd=os.path.join(HERE, 'patches'), tail=20)),
    's2': lambda: (run('S2 mirror sync --stage-b', [H('content', 'r15', 'tools', 'sync_staging_r15.py'), 'sync', '--stage-b']),
                   run('S2 mirror check', [H('content', 'r15', 'tools', 'sync_staging_r15.py'), 'check'])),
    's3': lambda: (run('S3 make_weave_r15.py --real', [os.path.join(HERE, 'make_weave_r15.py'), '--real']),
                   run('S3 techweave build', [os.path.join(W, 'techweave.py'), 'build'], cwd=W),
                   run('S3 techweave layout', [os.path.join(W, 'techweave.py'), 'layout'], cwd=W),
                   run('S3 techweave check', [os.path.join(W, 'techweave.py'), 'check'], cwd=W)),
    's4': lambda: (run('S4 archive_r14_unit_r15.py', [H('tools', 'archive_r14_unit_r15.py')]),
                   run('S4 archive --check', [H('tools', 'archive_r14_unit_r15.py'), '--check'])),
    # promote --check exits 1 by design when copies are due ("exit 1 when a copy is due", build_art.py cmd_promote):
    # the proof is its line - every requested picture painted, none of the wrong size
    's5': lambda: (run('S5 promote --r15 --check', [H('art', 'build_art.py'), 'promote', '--r15', '--check'],
                       ok=lambda rc, o: rc in (0, 1) and ' 0 not painted' in o and 'wrong size' not in o),
                   run('S5 promote --r15', [H('art', 'build_art.py'), 'promote', '--r15']),
                   run('S5 status --r15', [H('art', 'build_art.py'), 'status', '--r15'], tail=30)),
    's6': lambda: run('S6 assemble', [H('tools', 'assemble.py'), '--no-pack-models', '--dll', DLL, '--r13-acts=I,II'], tail=30),
    's7': lambda: (run('S7 integrate check', [H('tools', 'integrate.py'), 'check', '--dll', DLL], tail=30),
                   run('S7 compare_weave_r15', [os.path.join(HERE, 'compare_weave_r15.py'), W], cwd=HERE, tail=4),
                   run('S7 weave_check_r15 (independent)', [os.path.join(HERE, 'weave_check_r15.py')], cwd=HERE,
                       extra={'HZ_R15_WEAVE_CHECK_OUT': os.path.join(W, 'out')}, tail=8)),
}

if __name__ == '__main__':
    for s in sys.argv[1:]:
        STEPS[s]()
