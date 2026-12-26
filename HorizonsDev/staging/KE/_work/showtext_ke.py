# -*- coding: utf-8 -*-
"""showtext_ke.py - print the English text of given text keys from the live game's Horizons GameText files.
Usage: python showtext_ke.py TXT_KEY_A [TXT_KEY_B ...]   (read-only)"""
import os, re, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
want = set(sys.argv[1:])
for p in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    s = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<Tag>([^<]+)</Tag>\s*<English>(.*?)</English>', s, re.S):
        if m.group(1) in want:
            print('%s (%s):\n  %s\n' % (m.group(1), os.path.basename(p), m.group(2).encode('ascii', 'replace').decode()))
