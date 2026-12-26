# -*- coding: utf-8 -*-
"""Print the printable strings of the game exe that contain any of the given substrings (case-insensitive).

    python exe_strings.py quicksave fxsload altroot
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE)))), 'Civ4BeyondSword.exe')
data = open(EXE, 'rb').read()
subs = [s.lower() for s in sys.argv[1:]]
seen = set()
for m in re.finditer(rb'[\x20-\x7e]{5,200}', data):
    s = m.group(0).decode('ascii')
    if any(x in s.lower() for x in subs) and s not in seen:
        seen.add(s)
        print('%08x  %s' % (m.start(), s[:180]))
for m in re.finditer(rb'(?:[\x20-\x7e]\x00){5,200}', data):
    s = m.group(0).decode('utf-16-le')
    if any(x in s.lower() for x in subs) and s not in seen:
        seen.add(s)
        print('%08x  W %s' % (m.start(), s[:180]))
