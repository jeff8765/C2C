"""Run every round-17 patch of the shared tools in order (r17-tools, Stage B 2026-12-19; round 16's form).

    python -B patch_all_r17.py check|apply|revert [--root <HZ>] [--stage-b]

apply stops at the first failure (the ones before it stay applied: revert takes them back); after apply every patched
file is compiled (in memory only - no .pyc written). revert runs in the reverse order. Round 17 patches no validator,
no refs builder and not core_units (no technology, no tech file)."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = ['integrate', 'assemble', 'test_stage', 'build_art']
FILES = {'integrate': 'tools/integrate.py', 'assemble': 'tools/assemble.py',
         'test_stage': 'tools/test_stage.py', 'build_art': 'art/build_art.py'}
NEW = ['tools/hz_r17.py']


def main(argv):
    mode = argv[0] if argv and not argv[0].startswith('--') else 'check'
    rest = [a for a in argv[1:]] if argv and not argv[0].startswith('--') else list(argv)
    order = list(reversed(ORDER)) if mode == 'revert' else ORDER
    bad = 0
    for n in order:
        r = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'patch_%s_r17.py' % n), mode] + rest)
        if r.returncode:
            bad += 1
            if mode == 'apply':
                print('STOPPED at %s (exit %d)' % (n, r.returncode))
                return 1
    if mode == 'apply':
        root = rest[rest.index('--root') + 1] if '--root' in rest else os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
        for rel in list(FILES.values()) + NEW:
            src = open(os.path.join(root, *rel.split('/')), encoding='utf-8').read()
            try:
                compile(src, rel, 'exec')
            except SyntaxError as e:
                print('COMPILE FAILED %s: %s' % (rel, e))
                bad += 1
        print('compiled: %d files, %d failed' % (len(FILES) + len(NEW), bad))
    print('%s: %d of %d patch scripts failed' % (mode, bad, len(ORDER)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
