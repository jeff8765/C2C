"""Comment-blanked grep over MOD Assets XML.
usage: python cgrep.py REGEX [subdir-glob-filter] [-c ctx]
Prints file:line: text for matches in comment-stripped XML (comments replaced by spaces, line numbers preserved).
"""
import os, re, sys

MOD = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/Assets"
_cache = {}

def blank(text):
    def rep(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    return re.sub(r"<!--.*?-->", rep, text, flags=re.S)

def files(filt=None):
    for root, dirs, fs in os.walk(MOD):
        for f in fs:
            if not f.lower().endswith('.xml'):
                continue
            p = os.path.join(root, f)
            if filt and not re.search(filt, p, re.I):
                continue
            yield p

def load(p):
    if p not in _cache:
        with open(p, 'rb') as fh:
            raw = fh.read()
        try:
            t = raw.decode('utf-8')
        except UnicodeDecodeError:
            t = raw.decode('latin-1')
        _cache[p] = blank(t)
    return _cache[p]

if __name__ == '__main__':
    rx = re.compile(sys.argv[1])
    filt = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else None
    ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    for p in files(filt):
        lines = load(p).split('\n')
        for i, l in enumerate(lines):
            if rx.search(l):
                rel = os.path.relpath(p, MOD)
                if ctx:
                    for j in range(max(0, i - ctx), min(len(lines), i + ctx + 1)):
                        print("%s:%d:%s" % (rel, j + 1, lines[j].rstrip()))
                    print('--')
                else:
                    print("%s:%d:%s" % (rel, i + 1, l.strip()))
