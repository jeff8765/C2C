# -*- coding: utf-8 -*-
# exact-string edits: every OLD must occur exactly once, else nothing in that file is written. Keeps BOM / newlines.
import sys
ST = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\staging"


def apply(path, pairs):
    raw = open(path, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    s = (raw[3:] if bom else raw).decode('utf-8')
    nl = '\r\n' if '\r\n' in s else '\n'
    for old, new in pairs:
        old2, new2 = old.replace('\n', nl), new.replace('\n', nl)
        c = s.count(old2)
        if c != 1:
            print('FAIL %s: %d occurrences of %r' % (path.split('\\')[-1], c, old[:90]))
            sys.exit(1)
        s = s.replace(old2, new2)
    open(path, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + s.encode('utf-8'))
    print('ok %s: %d edits' % (path.split('\\')[-1], len(pairs)))
