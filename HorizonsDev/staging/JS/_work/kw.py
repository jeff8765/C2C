# -*- coding: ascii -*-
"""print sentences of fetched source files that match a regex (reading aid; r14-th6)
    python -I kw.py FILE_OR_DIR REGEX [maxlen]"""
import sys, os, re

path, rx = sys.argv[1], re.compile(sys.argv[2], re.I)
mx = int(sys.argv[3]) if len(sys.argv) > 3 else 500
files = [os.path.join(path, f) for f in sorted(os.listdir(path))] if os.path.isdir(path) else [path]
for f in files:
    t = open(f, encoding='utf-8').read()
    for s in re.split(r'(?<=[.!?])\s+|\n+', t):
        if rx.search(s):
            s = s.strip()
            out = '%s: %s' % (os.path.basename(f)[:28], s[:mx])
            sys.stdout.buffer.write(out.encode('ascii', 'replace') + b'\n')
