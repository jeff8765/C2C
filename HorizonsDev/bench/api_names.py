# -*- coding: utf-8 -*-
"""Check that every method name a bench scenario calls (".name(") exists somewhere in the game's Python API (a .def in
the DLL source's Cy* / CvPython* loaders, or an exe-side class: CyInterface, CyCamera, CyGInterfaceScreen ...), in
Python itself, or in the scenario / shotlib.  Catches typos and names that this build does not have (e.g. isNone).

    python api_names.py <scenario.py> [...]
Names it cannot place are printed with their line numbers; exe-side classes are only checked against exe_strings."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), 'engine', 'c2c', 'Sources')
EXE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE)))), 'Civ4BeyondSword.exe')

api = set()
for f in os.listdir(SRC):
    if (f.startswith('Cy') or f.startswith('CvPython')) and f.endswith('.cpp'):
        api.update(re.findall(r'\.def\("(\w+)"', open(os.path.join(SRC, f), encoding='latin-1').read()))
exe = set(re.findall(rb'[A-Za-z_][A-Za-z0-9_]{2,60}', open(EXE, 'rb').read()))
py = set(dir(str) + dir(list) + dir(dict) + dir(tuple) + dir(int)) | {
    'has_key', 'iteritems', 'encode', 'decode', 'keys', 'values', 'items', 'sort', 'pop', 'setdefault', 'append',
    'path', 'join', 'isfile', 'isdir', 'dirname', 'makedirs', 'rename', 'read', 'write', 'close', 'split', 'clock', 'time',
    'format_exc', 'getText'}
for path in sys.argv[1:]:
    src = open(path, encoding='latin-1').read()
    own = set(re.findall(r'^def (\w+)', src, re.M))
    lib = os.path.join(HERE, 'shotlib.py')
    own |= set(re.findall(r'^def (\w+)', open(lib, encoding='latin-1').read(), re.M))
    bad = {}
    for n, line in enumerate(src.split('\n'), 1):
        code = line.split('#', 1)[0]
        code = re.sub(r'"[^"]*"', '""', code)
        for name in re.findall(r'\.(\w+)\(', code):
            if name in api or name in py or name in own:
                continue
            tag = 'exe only' if name.encode() in exe else 'UNKNOWN'
            bad.setdefault((tag, name), []).append(n)
    print('%s: %d names not in the DLL API' % (os.path.basename(path), len(bad)))
    for (tag, name), ns in sorted(bad.items()):
        print('  %-9s %-32s lines %s' % (tag, name, ns[:8]))
