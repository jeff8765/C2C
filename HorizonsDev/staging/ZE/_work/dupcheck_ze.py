# -*- coding: utf-8 -*-
"""dupcheck_ze.py - read-only keyword search over every game text of the live mod (Assets, all modules, enabled or
not) and of every staged batch (HorizonsDev/staging/*/XML/GameText), to find out whether a story subject is
already told somewhere.  Usage:  python dupcheck_ze.py word1 word2 ...   (case-insensitive regex per word)
Prints  <file>  <key>  <snippet around the hit>  for each hit, at most 12 hits per word."""
import os, re, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')

TEXT_RE = re.compile(r'<TEXT>\s*<Tag>([^<]+)</Tag>\s*<English>(.*?)</English>', re.S)
COMMENT_RE = re.compile(r'<!--.*?-->', re.S)


def files():
    out = []
    for base, dirs, fs in os.walk(ASSETS):
        for f in fs:
            if f.lower().endswith('.xml') and 'gametext' in (base + f).lower():
                out.append(os.path.join(base, f))
    for f in glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', '**', '*.xml'), recursive=True):
        if os.sep + 'ZE' + os.sep not in f:
            out.append(f)
    return out


def load():
    entries = []
    for f in files():
        try:
            src = open(f, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        src = COMMENT_RE.sub(lambda m: ' ' * len(m.group(0)), src)
        for m in TEXT_RE.finditer(src):
            entries.append((f, m.group(1).strip(), m.group(2)))
    return entries


if __name__ == '__main__':
    E = load()
    print('%d text entries' % len(E))
    for w in sys.argv[1:]:
        rx = re.compile(w, re.I)
        hits = [(f, k, t) for f, k, t in E if rx.search(t)]
        print('== %s: %d hits' % (w, len(hits)))
        for f, k, t in hits[:12]:
            m = rx.search(t)
            a, b = max(0, m.start() - 70), min(len(t), m.end() + 70)
            rel = os.path.relpath(f, MOD)
            print('   %s | %s | ...%s...' % (rel[-60:], k, ' '.join(t[a:b].split())))
