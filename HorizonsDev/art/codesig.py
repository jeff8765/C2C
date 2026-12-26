# -*- coding: utf-8 -*-
"""codesig - a fingerprint of all the code a scene can reach: its own function, the helpers it calls in any scene file or kit, and the constants
they read.  Two equal fingerprints mean the same picture; repaint.py uses it to find the pictures that are out of date after a change of the code.

    sig = Sig(); sig.scene(module.ICONS['hz_lion_man'])   -> dict {'module.function': short hash, ...}
    total(dict)                                           -> one short hash
Comments, line numbers and unused helpers do not count.  Names are followed generously (too many rather than too few)."""
import dis
import hashlib
import types

import numpy as np

OURS = ('icons_', 'kit', 'r11kit', 'paint', 'fb_', 'glyph')
MAXTABLE = 60                               # tables with more functions than this are registries (ICONS): not followed


def h(b):
    return hashlib.md5(b if isinstance(b, bytes) else str(b).encode('utf-8', 'replace')).hexdigest()[:12]


# The compiler writes np.clip(..) in two ways, depending on whether the file itself imports np or gets it from `import *`; both do the same.
_QUIET = {'CACHE', 'PRECALL', 'PUSH_NULL', 'RESUME', 'NOP', 'EXTENDED_ARG'}
_SAME = {'LOAD_METHOD': 'LOAD_ATTR', 'CALL_METHOD': 'CALL'}
_BYNAME = {'LOAD_GLOBAL', 'LOAD_ATTR', 'LOAD_METHOD', 'LOAD_NAME'}


def steps(c):
    """the instructions of a code object as text, without what does not change the result"""
    kept, at = [], {}
    for i in dis.get_instructions(c):
        at[i.offset] = len(kept)
        if i.opname not in _QUIET:
            kept.append(i)
    jumps = set(dis.hasjrel) | set(dis.hasjabs)
    return ';'.join('%s %s' % (_SAME.get(i.opname, i.opname), at.get(i.argval, -1) if i.opcode in jumps else i.argval if i.opname in _BYNAME else i.arg) for i in kept)


def ours(name):
    return bool(name) and name.split('.')[0].startswith(OURS)


class Sig:
    def __init__(self):
        self.memo = {}                      # id(function) -> (key, hash, [things it can reach])
        self.keep = []                      # keeps the objects alive, so an id stays theirs
        self.skipped = set()
        self.arrays = {}                    # id(array) -> text: the big tables of the painter are hashed only once

    # ---------------------------------------------------------------- values
    def value(self, v, depth=0):
        """(text for the hash, [functions and modules inside]) of a global, a default or a closure cell"""
        if v is None or isinstance(v, (bool, int, float, complex, str, bytes)):
            return repr(v), []
        if isinstance(v, np.ndarray):
            if id(v) not in self.arrays:
                self.keep.append(v)
                self.arrays[id(v)] = 'array%s%s' % (v.shape, h(v.tobytes()))
            return self.arrays[id(v)], []
        if isinstance(v, np.generic):
            return repr(v.item()), []
        if isinstance(v, (types.FunctionType, types.MethodType, type)):
            return 'f', [v]
        if isinstance(v, types.ModuleType):
            return 'm', []
        if depth > 5:
            return '...', []
        if isinstance(v, dict):
            fs = [q for q in v.values() if callable(q)]
            if len(fs) > MAXTABLE:
                self.skipped.add(', '.join(map(str, list(v)[:2])))
                return 'registry', []
            t, r = [], []
            for k in v:
                a, b = self.value(v[k], depth + 1)
                t.append('%r:%s' % (k, a))
                r += b
            return '{%s}' % ','.join(t), r
        if isinstance(v, (list, tuple, set, frozenset)):
            t, r = [], []
            for q in (sorted(v, key=repr) if isinstance(v, (set, frozenset)) else v):
                a, b = self.value(q, depth + 1)
                t.append(a)
                r += b
            return '(%s)' % ','.join(t), r
        f = getattr(v, 'func', None)                                     # functools.partial
        if f is not None and hasattr(v, 'keywords'):
            a, b = self.value((v.args, v.keywords), depth + 1)
            return 'partial' + a, [f] + b
        return type(v).__name__, []

    # ---------------------------------------------------------------- code
    def code(self, c, g):
        t = [steps(c), repr(c.co_varnames[:c.co_argcount + c.co_kwonlyargcount])]
        names = list(c.co_names)
        t.append(repr(c.co_names))
        r = []
        for k in c.co_consts:
            if isinstance(k, types.CodeType):
                a, b, n = self.code(k, g)
                t.append(a)
                r += b
                names += n
            else:                                                          # `in {...}` is kept as a frozenset, whose order changes from run to run
                t.append(repr(sorted(k, key=repr)) if isinstance(k, frozenset) else repr(k))
        return h('|'.join(t)), r, names

    def func(self, f):
        if isinstance(f, types.MethodType):
            f = f.__func__
        if id(f) in self.memo:
            return self.memo[id(f)]
        self.keep.append(f)
        if isinstance(f, type):
            key = f.__module__ + '.' + f.__qualname__
            fs = [q for q in vars(f).values() if isinstance(q, types.FunctionType)] if ours(f.__module__) else []
            self.memo[id(f)] = o = (key, 'class', fs)
            return o
        key = '%s.%s' % (f.__module__, f.__qualname__)
        self.memo[id(f)] = (key, '', [])                                   # against endless loops
        t, r, names = self.code(f.__code__, f.__globals__)
        t = [t]
        g = f.__globals__
        mods = []
        for n in dict.fromkeys(names):
            if n in g:
                v = g[n]
                if isinstance(v, types.ModuleType):
                    if ours(v.__name__):
                        mods.append(v)
                    continue
                a, b = self.value(v)
                if a not in ('f', 'm'):
                    t.append('%s=%s' % (n, h(a)))
                r += b
        for v in mods:
            for n in dict.fromkeys(names):
                q = vars(v).get(n)
                if q is not None and not isinstance(q, types.ModuleType):
                    a, b = self.value(q)
                    if a not in ('f', 'm'):
                        t.append('%s.%s=%s' % (v.__name__, n, h(a)))
                    r += b
        for v in [c.cell_contents for c in (f.__closure__ or ()) if c is not None and _full(c)] + [f.__defaults__, f.__kwdefaults__]:
            a, b = self.value(v)
            t.append(h(a))
            r += b
        w = getattr(f, '__wrapped__', None)
        if w is not None:
            r.append(w)
        self.memo[id(f)] = o = (key, h('|'.join(t)), r)
        return o

    def scene(self, f):
        out, todo, seen = {}, [f], set()
        while todo:
            q = todo.pop()
            if isinstance(q, types.MethodType):
                q = q.__func__
            if not isinstance(q, (types.FunctionType, type)) or id(q) in seen:
                continue
            seen.add(id(q))
            if not ours(getattr(q, '__module__', '')):
                continue
            key, hs, r = self.func(q)
            out[key] = h(out.get(key, '') + hs) if key in out else hs
            todo += r
        return out


def _full(c):
    try:
        c.cell_contents
        return True
    except ValueError:
        return False


def total(d):
    return h(';'.join('%s=%s' % k for k in sorted(d.items())))
