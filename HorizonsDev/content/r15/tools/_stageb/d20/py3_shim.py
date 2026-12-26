"""Runs a python24 test harness of round 15 (LV / LO) under Python 3.11 without changing it (r14-tools, decision 20):
open(..., 'rb') returns text (latin-1, as Python 2's str), execfile exists. Nothing else is adapted - a Python-2-only
construct in a module under test fails the run, which is what this run is meant to show.
    python -B py3_shim.py <harness.py> <batch dir> <out file>"""
import builtins
import io
import sys
import traceback as _tb

_open = builtins.open


def _open2(f, mode='r', *a, **k):
    if 'b' in mode and 'r' in mode and not any(c in mode for c in 'wa+'):
        return io.StringIO(_open(f, 'rb').read().decode('latin-1'))
    if 'b' not in mode and not k.get('encoding'):
        k['encoding'] = 'latin-1'
    return _open(f, mode, *a, **k)


def execfile(path, g=None, l=None):
    g = g if g is not None else {}
    exec(compile(_open2(path, 'rb').read(), path, 'exec'), g, g if l is None else l)


builtins.open = _open2
builtins.execfile = execfile
script, sys.argv = sys.argv[1], [sys.argv[1], sys.argv[2], sys.argv[3]]
G = {'__name__': '__main__', 'HZ_DIR': sys.argv[1], 'HZ_OUT': sys.argv[2]}
try:
    execfile(script, G)
except BaseException:
    sys.__stdout__.write('HARNESS STOPPED: ' + _tb.format_exc())
    if 'ERR' in G:
        sys.__stdout__.write('module stderr: ' + ''.join(G['ERR'].lines[:20]))
sys.stdout, sys.stderr = sys.__stdout__, sys.__stderr__
