# -*- coding: ascii -*-
"""Batch FD: print the sentences of a fetched source that match a regex.
    python find_fd.py <file-part> <regex> [<regex> ...]     (file-part: a piece of the file name in _work/src)"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
part = sys.argv[1].lower()
files = [f for f in os.listdir(SRC) if part in f.lower()]
for f in files:
    t = open(os.path.join(SRC, f), encoding='utf-8').read()
    sents = re.split(r'(?<=[.!?])\s+', t)
    for rx in sys.argv[2:]:
        r = re.compile(rx, re.I)
        for s in sents:
            if r.search(s):
                out = ' '.join(s.split())[:420]
                print('[%s] %s' % (f[2:30], out.encode('ascii', 'replace').decode()))
