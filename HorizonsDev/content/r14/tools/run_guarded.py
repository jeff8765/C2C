"""Run a Python script with every file WRITE outside the allowed roots refused (round 14, r14-tools).

    python -B run_guarded.py <allowed_root>[;<allowed_root>...] <script.py> [args...]

The script runs in its own folder (cwd = the script's folder) as __main__. open() / io.open() in a write mode,
os.makedirs / mkdir / replace / rename / remove / unlink / rmdir and shutil copy / move / rmtree raise
PermissionError when the target resolves outside the allowed roots. Byte code is never written. Child processes
are NOT guarded (read the script for subprocess calls first). Exit code = the script's.
"""
import builtins
import io
import os
import runpy
import shutil
import sys

sys.dont_write_bytecode = True

ROOTS = [os.path.normcase(os.path.abspath(r)) for r in sys.argv[1].split(';') if r]
SCRIPT = os.path.abspath(sys.argv[2])


def _ok(path):
    try:
        p = os.path.normcase(os.path.abspath(os.fspath(path)))
    except TypeError:
        return True  # a file descriptor
    return any(p == r or p.startswith(r + os.sep) for r in ROOTS)


def _guard(path, what):
    if not _ok(path):
        raise PermissionError('run_guarded: %s refused outside the allowed roots: %s' % (what, path))


_open = builtins.open


def g_open(file, mode='r', *a, **k):
    if any(c in mode for c in 'wax+'):
        _guard(file, 'open(%r)' % mode)
    return _open(file, mode, *a, **k)


builtins.open = g_open
io.open = g_open


def wrap(mod, name, idx=(0,)):
    f = getattr(mod, name)

    def w(*a, **k):
        for i in idx:
            if i < len(a):
                _guard(a[i], '%s.%s' % (mod.__name__, name))
        return f(*a, **k)
    setattr(mod, name, w)


for n in ('makedirs', 'mkdir', 'remove', 'unlink', 'rmdir'):
    wrap(os, n)
for n in ('replace', 'rename'):
    wrap(os, n, (0, 1))
for n in ('copy', 'copy2', 'copyfile', 'copytree'):
    wrap(shutil, n, (1,))        # the target only: reading the source is allowed
wrap(shutil, 'move', (0, 1))
wrap(shutil, 'rmtree')

sys.argv = [SCRIPT] + sys.argv[3:]
os.chdir(os.path.dirname(SCRIPT))
sys.path.insert(0, os.path.dirname(SCRIPT))
code = 0
try:
    runpy.run_path(SCRIPT, run_name='__main__')
except SystemExit as e:
    code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    if e.code not in (None, 0) and not isinstance(e.code, int):
        print(e.code, file=sys.stderr)
sys.exit(code)
