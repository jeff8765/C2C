# -*- coding: utf-8 -*-
# usage: python subst.py FILE OLD NEW [OLD NEW ...] -> exact replacement, each OLD must occur exactly once; keeps
# encoding / BOM / newline style. Strings may use \n for a newline (the file's own newline style is applied).
import sys
p = sys.argv[1]
raw = open(p, 'rb').read()
bom = raw.startswith(b'\xef\xbb\xbf')
s = raw[3:].decode('utf-8') if bom else raw.decode('utf-8')
nl = '\r\n' if '\r\n' in s else '\n'
pairs = sys.argv[2:]
for i in range(0, len(pairs), 2):
    old = pairs[i].replace('\\n', nl)
    new = pairs[i + 1].replace('\\n', nl)
    c = s.count(old)
    if c != 1:
        print('FAIL (%d occurrences): %r' % (c, old[:80]))
        sys.exit(1)
    s = s.replace(old, new)
out = s.encode('utf-8')
open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + out)
print('ok', p.split('\\')[-1], len(pairs) // 2, 'replacements')
