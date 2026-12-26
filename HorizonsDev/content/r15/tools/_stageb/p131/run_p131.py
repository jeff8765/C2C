"""Patch 13.1 (decision 44, r14-tools, 2026-12-06): round 14's install procedure for the five staged files.
    python -B run_p131.py <steps> [--dll rebuilt18] [--live]
steps (any of, in order): fp0 asm check install deep again fp1
  without --live: the sandbox (HZ_MOD_ROOT = _stageb\\sbx\\game, cwd its HorizonsDev), logs in p131\\sbx_*
  with --live:    the live game (no HZ_MOD_ROOT, cwd HZ), logs in p131\\live_*; refuses while Civ4BeyondSword.exe runs
Each step: the exact command, exit code, seconds; the full output in p131\\<mode>_<step>.log."""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = '--live' in sys.argv
DLL = sys.argv[sys.argv.index('--dll') + 1] if '--dll' in sys.argv else 'rebuilt18'
HZ_LIVE = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
SG = os.path.normpath(os.path.join(HERE, '..', 'sbx', 'game'))
S = HZ_LIVE if LIVE else os.path.join(SG, 'HorizonsDev')
MODE = 'live' if LIVE else 'sbx'
FP_DIR = os.path.join(HERE, 'fp')


def T(*p):
    return os.path.join(S, *p)


STEPS = {
    'fp0': [T('tools', 'fingerprint.py'), 'take', os.path.join(FP_DIR, '%s_before.json' % MODE), '--art'],
    'asm': [T('tools', 'assemble.py'), '--no-pack-models', '--dll', DLL, '--r13-acts=I,II'],
    'check': [T('tools', 'integrate.py'), 'check', '--dll', DLL],
    'install': [T('tools', 'integrate.py'), 'install', '--dll', DLL],
    'deep': [T('tools', 'integrate.py'), 'check', '--deep', '--dll', DLL],
    'again': [T('tools', 'integrate.py'), 'install', '--dll', DLL],
    'fp1': [T('tools', 'fingerprint.py'), 'take', os.path.join(FP_DIR, '%s_after.json' % MODE), '--art'],
    'diff': [T('tools', 'fingerprint.py'), 'diff', os.path.join(FP_DIR, '%s_before.json' % MODE),
             os.path.join(FP_DIR, '%s_after.json' % MODE)],
}


def running():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'], capture_output=True,
                         text=True).stdout
    return 'civ4beyondsword.exe' in out.lower()


def main():
    steps = [a for a in sys.argv[1:] if a in STEPS]
    os.makedirs(FP_DIR, exist_ok=True)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    env.pop('HZ_MOD_ROOT', None)
    if not LIVE:
        env['HZ_MOD_ROOT'] = SG
    for s in steps:
        if LIVE and running():      # every live step (decision 46: the player may start the game)
            raise SystemExit('REFUSED before %s: Civ4BeyondSword.exe is running' % s)
        cmd = [sys.executable, '-B'] + STEPS[s]
        t0 = time.time()
        p = subprocess.run(cmd, cwd=S, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
        dt = time.time() - t0
        log = os.path.join(HERE, '%s_%s.log' % (MODE, s))
        with open(log, 'w', encoding='utf-8') as f:
            f.write(' '.join(cmd) + '\n' + p.stdout + p.stderr)
        print('=== %s %s: exit %d, %.1f s (%s)  %s' % (MODE, s, p.returncode, dt, time.strftime('%H:%M:%S'),
                                                    ' '.join(os.path.basename(c) if i == 0 else c for i, c in enumerate(STEPS[s]))))
        sys.stdout.flush()
        if p.returncode != 0:
            print('STOP: %s failed - see %s' % (s, log))
            return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
