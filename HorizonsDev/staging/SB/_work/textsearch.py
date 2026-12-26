# -*- coding: utf-8 -*-
"""Search English game text (live mod incl. modules + every staged batch) for keywords.
usage: python textsearch.py [--keys-only] [--staged-only] word1 word2 ...   (case-insensitive regex alternatives)
Prints key, source, and a snippet around the hit."""
import os, re, sys, glob
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


args = [a for a in sys.argv[1:] if not a.startswith('--')]
keys_only = '--keys-only' in sys.argv
staged_only = '--staged-only' in sys.argv
pat = re.compile('|'.join(args), re.I)
files = []
if not staged_only:
    files += glob.glob(os.path.join(MOD, 'Assets', 'XML', 'GameText', '**', '*.xml'), recursive=True)
    files += glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*GameText*.xml'), recursive=True)
files += glob.glob(os.path.join(HZ, 'staging', '*', 'XML', 'GameText', '**', '*.xml'), recursive=True)
seen = set()
for f in files:
    try:
        root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True, recover=True)).getroot()
    except Exception:
        continue
    if root is None:
        continue
    src = os.path.relpath(f, MOD)
    for t in root.iter():
        if ln(t) != 'TEXT':
            continue
        k, e = None, ''
        for c in t:
            if ln(c) == 'Tag':
                k = (c.text or '').strip()
            elif ln(c) == 'English':
                e = (c.text or '') if len(c) == 0 else ' '.join(x.text or '' for x in c.iter())
        if not k:
            continue
        hay = k if keys_only else (k + ' ' + e)
        m = pat.search(hay)
        if m and (k, src) not in seen:
            seen.add((k, src))
            i = max(0, m.start() - len(k) - 60)
            snippet = e[max(0, m.start() - len(k) - 1 - 60): m.start() - len(k) - 1 + 100] if m.start() > len(k) else e[:140]
            print('%s | %s | %s' % (k, src.replace('Assets' + os.sep, '').replace('HorizonsDev' + os.sep + 'staging' + os.sep, 'STG:')[:70],
                                    re.sub(r'\s+', ' ', snippet).strip()))
